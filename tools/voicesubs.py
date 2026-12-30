r"""Voice subtitles (all voiced XA tracks; text from work/build/voices_all.tsv, made by tools/voicetable.py from
script/en/voices.tsv). The code and data join the resident block of tools/exepatch.py (at the bottom of the
game's memory pool).

How it works (NOTES.md "Voice subtitles"):
- Timing: the game's XA player keeps its state at gp+$22C ($80087770, 10 = playing), the track at gp+$230
  ($80087774, negative = looping), the start sector at gp+$238 and the disc position at gp+$234 (updated every
  frame while playing). Elapsed time = (position - start) / 150 s, so the subtitles follow the voice itself
  (disc delays included). Card times are stored in sectors (150 a second).
- Drawing: hook at the start of libgpu DrawOTag ($80060978, `j SUBDRAW`). For the game's two display lists (heads
  $8008AF7C / $8008D3EC; entry 0 = head - $1FFC), while a card is due, our packet chain is linked in front of the
  list's end packet ($80080DD4, set by ClearOTagR), so it is drawn last, on top of everything.
- The letters are solid rectangles (tools/subfont.py): no picture in video memory (the game uses all of it). The
  chain (black box + letter rectangles, up to 84 per packet) is rebuilt only when the card or screen mode changes
  (after DrawSync, so the GPU is not reading it).
- Screen mode from libgpu's DISPENV copy ($80080D80): width >= 400 -> wide font (512-wide cutscenes); height >= 400
  -> y doubled (480-line interlaced cutscenes).
"""
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import subfont
import scriptpath

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TABLE = scriptpath.path("voices_all.tsv")   # all tracks (tools/voicetable.py)
NTRACK = 177
RATE = 150               # sectors a second
LH = 12                  # line height (240-line screen)
BOTTOM = 230             # bottom of the last line's box area (240-line screen)
PADX, PADT, PADB = 6, 2, 3
WIDE_MAX, NORMAL_MAX = 480, 304
MAXLINES = 3
PKTSIZE = 0x3400         # packet chain space (13 KB: about 1080 rectangles)
GAP = 0.6                # a gap shorter than this between two cards: keep the first until the next

ADDR = dict(DRAWOTAG=0x80060978, DRAWSYNC=0x80060384, DISPENV=0x80080D80, TERM=0x80080DD4,
            HEAD0=0x8008AF7C, HEAD1=0x8008D3EC, XASTATE=0x80087770, VSYNC=0x80080C84,
            SEPLAY1=0x80044108, SEPLAY2=0x80044234, SOUNDS=0x8007AA08, SLOTS=0x80088DB8)
NSOUND = 0x257           # entries in the game's sound table (bank slot, program, volume, voice)

CODE = r"""
SUBDRAW:                    # libgpu DrawOTag(a0 = list head); its first two instructions are redone at the end
    addiu sp, sp, -48
    sw ra, 16(sp)
    sw a0, 20(sp)
    sw s0, 24(sp)
    sw s1, 28(sp)
    sw s2, 32(sp)
    sw s3, 36(sp)
    la s0, VARS
    li t0, HEAD0
    beq a0, t0, SD_OT
    nop
    li t0, HEAD1
    bne a0, t0, SD_OUT
    nop
SD_OT:
    addiu s1, a0, -0x1ffc   # s1 = the list's entry 0
    lui t0, 0x8008
    lbu t1, 0x7770(t0)      # XA state
    addiu t2, zero, 10
    bne t1, t2, SD_BV       # no voice track: perhaps a battle voice
    nop
    lh t3, 0x7774(t0)       # track (negative: looping)
    lw t4, 0x7778(t0)       # disc position
    lw t5, 0x777c(t0)       # track start
    bgez t3, SD_POS
    subu t4, t4, t5         # sectors since the start
    subu t3, zero, t3
SD_POS:
    bltz t4, SD_BV
    sltiu t1, t3, NTRACK
    beq t1, zero, SD_BV
    sll t3, t3, 1
    la t1, TRACKS
    addu t1, t1, t3
    lhu t2, 0(t1)           # its card list (offset from BASE; 0 = none)
    nop
    beq t2, zero, SD_BV
    nop
    la t1, BASE
    addu t2, t2, t1
    ori t9, zero, 0xffff
SD_CARD:
    lhu t6, 0(t2)           # card start
    lhu t7, 2(t2)           # card end
    beq t6, t9, SD_BV
    sltu t8, t4, t6
    bne t8, zero, SD_BV     # before this card (cards are in order)
    sltu t8, t4, t7
    bne t8, zero, SD_SHOW
    nop
    b SD_CARD
    addiu t2, t2, 6
SD_BV:                      # battle voice (sound chip sample, tools/battlesubs.py): BVST = its card list, start
    la t0, BVST
    lw t2, 0(t0)            # card list (0 = none)
    lw t3, 4(t0)            # VSync count when it started
    beq t2, zero, SD_OUT
    lui t1, %hi(VSYNC)
    lw t4, %lo(VSYNC)(t1)
    ori t9, zero, 0xffff
    subu t4, t4, t3         # frames since
BV_CARD:
    lhu t6, 0(t2)
    lhu t7, 2(t2)
    beq t6, t9, BV_DONE
    sltu t8, t4, t6
    bne t8, zero, SD_OUT
    sltu t8, t4, t7
    bne t8, zero, SD_SHOW
    nop
    b BV_CARD
    addiu t2, t2, 6
BV_DONE:
    b SD_OUT
    sw zero, 0(t0)          # over
SD_SHOW:
    lhu s2, 4(t2)           # its text (offset from BASE)
    lui t0, %hi(DISPENV)
    lh t1, %lo(DISPENV+4)(t0)
    lh t2, %lo(DISPENV+6)(t0)
    slti t1, t1, 400
    xori t1, t1, 1          # 1: wide screen
    slti t2, t2, 400
    xori t2, t2, 1
    sll t2, t2, 1           # 2: 480 lines
    or s3, t1, t2           # mode
    lw t1, 0(s0)            # text in the chain now
    lw t2, 4(s0)            # its mode
    bne t1, s2, SD_NEW
    nop
    beq t2, s3, SD_LINK
    nop
SD_NEW:
    jal DRAWSYNC            # the GPU may still be reading the chain
    move a0, zero
    sw s2, 0(s0)
    sw s3, 4(s0)
    la a0, BASE
    addu a0, a0, s2
    jal RENDER
    move a1, s3
SD_LINK:                    # find the item that links to the end packet, starting from entry 0
    lui t5, 0x00ff
    ori t5, t5, 0xffff
    li t9, TERM
    and t9, t9, t5
    lw t7, 8(s0)            # our last packet
    move t0, s1
    ori t8, zero, 4096
SD_WALK:
    beq t0, t7, SD_OUT      # already linked (list drawn again without being cleared)
    nop
    lw t1, 0(t0)
    nop
    and t2, t1, t5
    beq t2, t9, SD_INS
    lui t3, 0x8000
    or t0, t2, t3
    addiu t8, t8, -1
    bne t8, zero, SD_WALK
    nop
    b SD_OUT
    nop
SD_INS:                     # t0 -> our chain -> end packet
    lw t4, 0(t7)
    lui t6, 0xff00
    and t4, t4, t6
    or t4, t4, t9
    sw t4, 0(t7)
    la t3, PKT
    and t3, t3, t5
    and t1, t1, t6
    or t1, t1, t3
    sw t1, 0(t0)
SD_OUT:
    lw ra, 16(sp)
    lw a0, 20(sp)
    lw s0, 24(sp)
    lw s1, 28(sp)
    lw s2, 32(sp)
    lw s3, 36(sp)
    addiu sp, sp, 48
    lui v0, 0x8008          # DrawOTag's own first two instructions
    j DRAWOTAG+8
    lbu v0, 0xd16(v0)

RENDER:                     # a0 = packed text, a1 = mode -> packet chain at PKT; VARS+8 = its last packet
    addiu sp, sp, -64
    sw ra, 16(sp)
    sw s0, 20(sp)
    sw s1, 24(sp)
    sw s2, 28(sp)
    sw s3, 32(sp)
    sw s4, 36(sp)
    sw s5, 40(sp)
    sw s6, 44(sp)
    sw s7, 48(sp)
    srl t0, a1, 1
    la t1, YSH
    sw t0, 0(t1)            # y shift (1 on 480-line screens)
    la s6, FONTN
    andi t0, a1, 1
    beq t0, zero, R_FONT
    addiu s4, zero, 320
    la s6, FONTW
    addiu s4, zero, 512
R_FONT:
    la a1, TXT              # unpack the text (byte pairs, codes 128-255) into TXT
    la t2, DSTK
    move t3, t2
D_NEXT:
    beq t3, t2, D_SRC
    nop
    addiu t3, t3, -1
    lbu t0, 0(t3)
    b D_C
    nop
D_SRC:
    lbu t0, 0(a0)
    addiu a0, a0, 1
D_C:
    sltiu t1, t0, 128
    bne t1, zero, D_LIT
    addiu t1, t0, -128
    sll t1, t1, 1
    la t4, PAIRS
    addu t1, t1, t4
    lbu t0, 0(t1)
    lbu t4, 1(t1)
    nop
    sb t4, 0(t3)            # push the second half, go on with the first
    b D_C
    addiu t3, t3, 1
D_LIT:
    sb t0, 0(a1)
    bne t0, zero, D_NEXT
    addiu a1, a1, 1
    la t0, TXT              # line widths -> LWID, lines -> s5, widest -> t5
    la t1, LWID
    move s5, zero
    move t2, zero
    move t5, zero
R_W:
    lbu t3, 0(t0)
    addiu t0, t0, 1
    beq t3, zero, R_WL
    addiu t4, t3, -10
    beq t4, zero, R_WL
    addiu t3, t3, -32
    sltiu t4, t3, 95
    bne t4, zero, R_WC
    nop
    move t3, zero
R_WC:
    addu t4, s6, t3
    lbu t4, 0(t4)
    b R_W
    addu t2, t2, t4
R_WL:                       # end of a line (t3 = 0 at the end of the text, else -22 or more)
    sh t2, 0(t1)
    addiu t1, t1, 2
    addiu s5, s5, 1
    sltu t4, t5, t2
    beq t4, zero, R_WN
    nop
    move t5, t2
R_WN:
    bne t3, zero, R_W
    move t2, zero
    sll t0, s5, 3           # lines * LH (12)
    sll t1, s5, 2
    addu t6, t0, t1
    addiu s3, zero, BOTPB
    subu s3, s3, t6         # s3 = top of the first line
    la s0, PKT              # chain: s0 = write pointer, s1 = current packet, s2 = words in it
    move s1, s0
    addiu s0, s0, 4
    move s2, zero
    subu t0, s4, t5         # box
    sra t0, t0, 1
    addiu a0, t0, MPADX
    addiu a2, t5, PADX2
    addiu a1, s3, MPADT
    addiu a3, t6, PADTB
    jal EMIT
    lui v1, 0x6000          # black
    la s7, LWID
    la s5, TXT
R_LINE:
    lhu t0, 0(s7)
    addiu s7, s7, 2
    subu t0, s4, t0
    sra t0, t0, 1
    sw t0, 52(sp)           # pen x
R_CH:
    lbu t0, 0(s5)
    addiu s5, s5, 1
    beq t0, zero, R_END
    addiu t1, t0, -10
    bne t1, zero, R_GL
    nop
    b R_LINE
    addiu s3, s3, LH
R_GL:
    addiu t0, t0, -32
    sltiu t1, t0, 95
    bne t1, zero, R_G2
    nop
    move t0, zero
R_G2:
    sll t1, t0, 1
    addu t1, t1, s6
    lhu t2, 96(t1)          # its first rectangle
    lhu t3, 98(t1)          # the next glyph's first
    addu t4, s6, t0
    lbu t4, 0(t4)           # advance
    nop
    sw t4, 56(sp)
R_R:
    beq t2, t3, R_ADV
    sll t5, t2, 2
    addu t5, t5, s6
    lb a0, 288(t5)          # x (signed), y, w, h
    lbu a1, 289(t5)
    lbu a2, 290(t5)
    lbu a3, 291(t5)
    lw t4, 52(sp)
    addu a1, a1, s3
    addu a0, a0, t4
    lui v1, 0x60e8
    jal EMIT
    ori v1, v1, 0xe8e8      # near white
    b R_R
    addiu t2, t2, 1
R_ADV:
    lw t4, 56(sp)
    lw t0, 52(sp)
    nop
    addu t0, t0, t4
    b R_CH
    sw t0, 52(sp)
R_END:
    sll t0, s2, 24          # last packet: its length (the link is set when it is linked)
    sw t0, 0(s1)
    la t1, VARS
    sw s1, 8(t1)
    lw ra, 16(sp)
    lw s0, 20(sp)
    lw s1, 24(sp)
    lw s2, 28(sp)
    lw s3, 32(sp)
    lw s4, 36(sp)
    lw s5, 40(sp)
    lw s6, 44(sp)
    lw s7, 48(sp)
    jr ra
    addiu sp, sp, 64

EMIT:                       # rectangle a0 = x, a1 = y, a2 = w, a3 = h, v1 = command + colour (keeps t0-t5)
    la t6, PKTEND
    sltu t6, s0, t6
    beq t6, zero, EM_R      # chain space full: drop it
    addiu t6, zero, 15      # (a real GPU loses words of a packet longer than its 16-word command buffer)
    bne s2, t6, EM_1
    lui t7, 0x0f00          # packet full (15 words = 5 rectangles): close it, start the next
    lui t8, 0x00ff
    ori t8, t8, 0xffff
    and t9, s0, t8
    or t7, t7, t9
    sw t7, 0(s1)
    move s1, s0
    addiu s0, s0, 4
    move s2, zero
EM_1:
    la t6, YSH
    lw t6, 0(t6)
    nop
    sllv t7, a1, t6
    sllv t8, a3, t6
    sw v1, 0(s0)
    sll t7, t7, 16
    andi t9, a0, 0xffff
    or t7, t7, t9
    sw t7, 4(s0)
    sll t8, t8, 16
    or t8, t8, a2
    sw t8, 8(s0)
    addiu s0, s0, 12
    addiu s2, s2, 3
EM_R:
    jr ra
    nop

SEHOOK1:                    # the game's sound-effect play routines ($80044108, $80044234): their first instruction
    move t9, ra             # becomes `j SEHOOKn`, the second (sll a0, a0, 2) runs in its delay slot
    jal BVSTART
    addiu sp, sp, -0x28     # the replaced instruction
    j SEPLAY1+8
    move ra, t9
SEHOOK2:
    move t9, ra
    jal BVSTART
    addiu sp, sp, -0x28
    j SEPLAY2+8
    move ra, t9

BVSTART:                    # a0 = sound number * 4. If it is a voice clip with subtitles: BVST = its cards, now.
    sltiu v0, a0, NSOUND4   # uses only v0, v1, t3-t8 (free at this point of the routine)
    beq v0, zero, BS_R
    lui v1, %hi(SOUNDS)
    addu v1, v1, a0
    lbu t3, %lo(SOUNDS)(v1)     # bank slot
    lbu t4, %lo(SOUNDS+1)(v1)   # program in the bank
    sltiu v0, t3, 16
    beq v0, zero, BS_R
    sll t3, t3, 3
    lui v1, %hi(SLOTS)
    addu v1, v1, t3
    lh v0, %lo(SLOTS)(v1)       # VAB id (-1 = no bank in this slot)
    lw t5, %lo(SLOTS+4)(v1)     # its header in RAM
    bltz v0, BS_R
    nop
    beq t5, zero, BS_R
    nop
    lw t6, 12(t5)           # bank fingerprint: size, programs/tones/samples
    lw t7, 20(t5)
    la t8, BANKS
BS_B:
    lw v0, 0(t8)
    nop
    beq v0, zero, BS_R
    nop
    bne v0, t6, BS_N
    lw v0, 4(t8)
    nop
    beq v0, t7, BS_F
    nop
BS_N:
    b BS_B
    addiu t8, t8, 12
BS_F:
    lhu t8, 8(t8)           # its clip list (offset from BASE): program, cards
    la v1, BASE
    addu t8, t8, v1
BS_C:
    lhu v0, 0(t8)
    lhu t5, 2(t8)
    beq v0, t4, BS_S
    ori t6, zero, 0xffff
    beq v0, t6, BS_R
    nop
    b BS_C
    addiu t8, t8, 4
BS_S:
    addu t5, t5, v1
    la t6, BVST
    lui t7, %hi(VSYNC)
    lw t7, %lo(VSYNC)(t7)
    sw t5, 0(t6)
    sw t7, 4(t6)
BS_R:
    jr ra
    nop

    .align 2
BVST:
    .word 0                 # battle voice: card list (0 = none)
    .word 0                 # VSync count at its start
VARS:
    .word -1                # 0 text in the chain (-1 = none yet)
    .word 0                 # 4 its mode
    .word 0                 # 8 last packet of the chain
YSH:
    .word 0
"""


def wrap(text):
    """English card text -> lines that fit both fonts (balanced: the longest line as short as possible)."""
    words = text.replace(" / ", " ").split()

    def fits(line):
        return subfont.width(line, True) <= WIDE_MAX and subfont.width(line, False) <= NORMAL_MAX

    one = " ".join(words)
    if fits(one):
        return [one]
    best = None
    for n in (2, 3):
        # try every split into n lines, keep the one with the narrowest widest line
        def splits(ws, k):
            if k == 1:
                yield [" ".join(ws)]
                return
            for i in range(1, len(ws) - k + 2):
                for rest in splits(ws[i:], k - 1):
                    yield [" ".join(ws[:i])] + rest
        for cand in splits(words, n):
            if all(fits(c) for c in cand):
                w = max(subfont.width(c, True) for c in cand)
                if best is None or w < best[0]:
                    best = (w, cand)
        if best:
            return best[1]
    raise SystemExit("does not fit in %d lines: %s" % (MAXLINES, text))


def pairs_pack(texts):
    """Byte-pair packing: codes 128-255 stand for two codes. -> (pair table 256 bytes, packed texts)."""
    seqs = [list(t) for t in texts]
    table = []
    for code in range(128, 256):
        cnt = {}
        for s in seqs:
            for a, b in zip(s, s[1:]):
                cnt[(a, b)] = cnt.get((a, b), 0) + 1
        if not cnt:
            break
        (a, b), n = max(cnt.items(), key=lambda kv: kv[1])
        if n < 3:
            break
        table.append((a, b))
        for i, s in enumerate(seqs):
            out, j = [], 0
            while j < len(s):
                if j + 1 < len(s) and s[j] == a and s[j + 1] == b:
                    out.append(code)
                    j += 2
                else:
                    out.append(s[j])
                    j += 1
            seqs[i] = out
    pt = bytearray(256)
    for k, (a, b) in enumerate(table):
        pt[2 * k], pt[2 * k + 1] = a, b
    return bytes(pt), [bytes(s) + b"\0" for s in seqs]


def cards():
    """{track: [(start_s, end_s, lines)]} from the table; overlaps trimmed, short gaps closed."""
    out = {}
    for ln in open(TABLE, encoding="utf8"):
        if ln.startswith("#") or not ln.strip():
            continue
        t, s, e, ja, en = ln.rstrip("\n").split("\t")
        en = en.split(" [CHECK")[0].strip()
        out.setdefault(int(t[1:]), []).append([float(s), float(e), wrap(en)])
    for t, lst in out.items():
        lst.sort(key=lambda c: c[0])
        for a, b in zip(lst, lst[1:]):
            if a[1] > b[0] or b[0] - a[1] < GAP:
                a[1] = b[0]
    return out


def build(base):
    """Assemble code + data at `base` (the resident block start). -> (bytes, labels, bss_size)"""
    from mipsasm import assemble
    import battlesubs
    cs = cards()
    bc = battlesubs.cards()      # {bank: {program: [(start frame, end frame, english)]}}
    texts, index = [], {}

    def add(lines):
        key = "\n".join(lines)
        if key not in index:
            index[key] = len(texts)
            texts.append(key.encode("ascii"))
        return key
    for t in sorted(cs):
        for c in cs[t]:
            add(c[2])
    bkeys = {(b, p, i): add(wrap(c[2])) for b in bc for p in bc[b] for i, c in enumerate(bc[b][p])}
    ptab, packed = pairs_pack(texts)
    fps = battlesubs.all_banks()

    def battle(at, toff):
        """BANKS (size, ts|vs, clip list) + 0; per bank: (program, cards) ... ffff; cards (start, end, text) ... ffff"""
        banks = sorted(bc)
        head = bytearray()
        body = bytearray()
        body_at = at + 12 * len(banks) + 4
        for b in banks:
            clips_at = body_at + len(body)
            progs = sorted(bc[b])
            cards_at = clips_at + 4 * len(progs) + 2
            cl, cd = bytearray(), bytearray()
            for p in progs:
                cl += struct.pack("<HH", p, cards_at + len(cd) - base)
                for i, (f0, f1, en) in enumerate(bc[b][p]):
                    cd += struct.pack("<HHH", f0, f1, toff[index[bkeys[(b, p, i)]]])
                cd += b"\xff\xff"
            body += cl + b"\xff\xff" + cd
            head += struct.pack("<IIH2x", fps[b][0], fps[b][1], clips_at - base)
        head += bytes(4)
        return bytes(head + body)

    def layout(code_len):
        a = base + code_len
        lab = {}
        a += -a % 4
        lab["PAIRS"] = a; a += 256
        fn, fw = subfont.blob(False), subfont.blob(True)
        lab["FONTN"] = a; a += len(fn); a += -a % 4
        lab["FONTW"] = a; a += len(fw); a += -a % 4
        lab["TRACKS"] = a; a += 2 * NTRACK; a += -a % 4
        lab["CARDS"] = a
        a += sum(6 * len(cs[t]) + 2 for t in cs)
        a += -a % 4
        lab["BANKS"] = a
        a += 12 * len(bc) + 4 + sum(4 * len(bc[b]) + 2 + sum(6 * len(v) + 2 for v in bc[b].values()) for b in bc)
        lab["TEXTS"] = a; a += sum(len(p) for p in packed); a += -a % 4
        lab["END"] = a
        lab["TXT"] = a; a += 256
        lab["DSTK"] = a; a += 128
        lab["LWID"] = a; a += 16
        lab["PKT"] = a; a += PKTSIZE
        lab["PKTEND"] = a - 16
        lab["BSSEND"] = a
        return lab, fn, fw

    ext = dict(ADDR, BASE=base, NTRACK=NTRACK, NSOUND4=4 * NSOUND, BOTPB=BOTTOM - PADB, MPADX=-PADX, PADX2=2 * PADX, MPADT=-PADT,
               PADTB=PADT + PADB, LH=LH)
    code, sym = assemble(CODE, base, dict(ext, **layout(0)[0]))      # pass 1: code size
    lab, fn, fw = layout(len(code))
    code, sym = assemble(CODE, base, dict(ext, **lab))
    out = bytearray(code)
    out += bytes(lab["PAIRS"] - base - len(out))
    out += ptab
    out += fn + bytes(lab["FONTW"] - lab["FONTN"] - len(fn))
    out += fw + bytes(lab["TRACKS"] - lab["FONTW"] - len(fw))
    toff = []
    a = lab["TEXTS"]
    for p in packed:
        toff.append(a - base)
        a += len(p)
    tracks = [0] * NTRACK
    cl = bytearray()
    for t in sorted(cs):
        tracks[t] = lab["CARDS"] + len(cl) - base
        for s, e, lines in cs[t]:
            cl += struct.pack("<HHH", round(s * RATE), round(e * RATE), toff[index["\n".join(lines)]])
        cl += b"\xff\xff"
    out += struct.pack("<%dH" % NTRACK, *tracks)
    out += bytes(lab["CARDS"] - base - len(out))
    out += cl
    out += bytes(lab["BANKS"] - base - len(out))
    out += battle(lab["BANKS"], toff)
    assert base + len(out) == lab["TEXTS"]
    for p in packed:
        out += p
    out += bytes(lab["END"] - base - len(out))
    assert max(toff) < 0x10000 and lab["END"] - base < 0x10000
    sym.update(lab)
    stats = dict(cards=sum(len(v) for v in cs.values()), texts=len(texts), raw=sum(len(t) + 1 for t in texts),
                 packed=sum(len(p) for p in packed), maxrects=max(
                     sum(subfont.count(l, True) for l in t.decode().split("\n")) for t in texts))
    return bytes(out), sym, lab["BSSEND"] - lab["END"], stats


if __name__ == "__main__":
    b, s, bss, st = build(0x800D6800)
    print(len(b), "bytes +", bss, "bss;", st)
    lines = [l for t in sorted(cards().items()) for c in t[1] for l in c[2]]
    print(max(lines, key=lambda l: subfont.width(l, True)))
