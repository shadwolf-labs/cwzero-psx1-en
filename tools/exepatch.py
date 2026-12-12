"""Patch the main program SLPM_864.84 for English text (NOTES.md "English font").

  python -X utf8 -I tools/exepatch.py OUT.EXE        write the patched program (for tools/build_cwz.py --slpm)
As a library: patch(slpm_bytes, labels=None) -> patched bytes.

What it does:
- English font: every Japanese character goes through the libgpu font lookup $800634C8 (battle text box, gallery)
  or the BIOS font call stub $8005D918 (other texts). Both return a pointer to a 16x15 one-bit glyph (2 bytes a
  row, left byte = left 8 pixels). Our ENG routine handles codes below $8000 (never Shift-JIS): the two bytes are
  two ASCII letters, drawn side by side from the 8x15 font (tools/font8.py, same as Yamato). So English text is
  written as plain ASCII, two letters per Japanese character cell.
- Voice subtitles (tools/voicesubs.py): DrawOTag's first instruction becomes `j SUBDRAW`; battle voices
  (tools/battlesubs.py): the first instruction of the sound routines $80044108 / $80044234 becomes `j SEHOOKn`.
- Opening movie credit (tools/moviecredit.py): MOVSTART/MOVSLICE, called from the movie overlay (file 5).
- Where the code lives: the bottom of the game's memory pool ($800D6000 on, HOME_SIZE bytes: the block, the
  subtitle data and the subtitle work space, ~48 KB); the pool (InitHeap, 3 calls) starts after it and is that
  much smaller (about 1.11 MB left; the pool's bottom ~90 KB was never used in 78 memory dumps of story scenes and
  the first battle). The block is appended to the program file
  (loaded at $80087800, inside the zeroed variables area); the program's first instructions jump to INIT, which
  copies the block to $800D6000 and goes back to the normal start (which then zeroes the variables, INIT
  included).
"""
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths
from mipsasm import assemble
import font8
import voicesubs
import moviecredit

BASE = 0x80010000 - 0x800          # RAM address of file offset 0
HOME = 0x800D6000                  # where the block runs
HOME_SIZE = None                   # set by patch(): block + subtitle data + its work space, in 2 KB steps
HEAP0, HEAPSZ0 = 0x800D6000, 0x129800
KROM = 0x800634C8                  # libgpu Krom2RawAdd(sjis) -> glyph pointer
BIOS51 = 0x8005D918                # BIOS B(51h) Krom2RawAdd stub
CRT0 = 0x80010000
DRAWOTAG = 0x80060978              # libgpu DrawOTag: voice subtitles (tools/voicesubs.py)

BLOCK = """
GLYPHK:                     # libgpu font lookup: a0 = 16-bit code
    srl  t0, a0, 15
    bne  t0, zero, JAPK
    nop
    j    ENG
    nop
JAPK:
    addiu sp, sp, -0x20     # the two instructions our jump replaced
    j    KROM+8
    sw   s1, 0x14(sp)
GLYPHB:                     # BIOS font call
    srl  t0, a0, 15
    bne  t0, zero, JAPB
    nop
    j    ENG
    nop
JAPB:
    addiu t2, zero, 0xb0
    jr   t2
    addiu t1, zero, 0x51
ENG:                        # a0 = (c1 << 8) | c2 -> v0 = 30-byte glyph (c1 left, c2 right)
    srl  t0, a0, 8
    andi t0, t0, 0xff
    andi t1, a0, 0xff
    addiu t0, t0, -0x20
    sltiu t2, t0, 95
    bne  t2, zero, OK1
    nop
    move t0, zero
OK1:
    addiu t1, t1, -0x20
    sltiu t2, t1, 95
    bne  t2, zero, OK2
    nop
    move t1, zero
OK2:
    sll  t2, t0, 4
    subu t0, t2, t0
    sll  t2, t1, 4
    subu t1, t2, t1
    la   t2, FONT
    addu t0, t0, t2
    addu t1, t1, t2
    la   v0, BUF
    move t3, v0
    addiu t4, zero, 15
LOOP:
    lbu  t5, 0(t0)
    lbu  t6, 0(t1)
    addiu t0, t0, 1
    addiu t1, t1, 1
    sb   t5, 0(t3)
    sb   t6, 1(t3)
    addiu t4, t4, -1
    bne  t4, zero, LOOP
    addiu t3, t3, 2
    jr   ra
    nop
BUF:
    .space 32
FONT:
"""

INIT = """
INIT:                       # runs at its load address: copy the block to HOME, then the normal start
    la   t0, SRC
    la   t1, HOME
    li   t2, LEN
COPY:
    lw   t3, 0(t0)
    addiu t0, t0, 4
    addiu t2, t2, -4
    sw   t3, 0(t1)
    bne  t2, zero, COPY
    addiu t1, t1, 4
    lui  v0, 0x8008         # the two instructions our jump replaced
    j    0x80010008
    addiu v0, v0, 0x7668
    .align 4
SRC:
"""


def jump(target):
    return struct.pack("<II", 2 << 26 | (target >> 2) & 0x3FFFFFF, 0)


def patch(slpm, labels=None, home=HOME, subs=True):
    global HOME_SIZE
    d = bytearray(slpm)
    old_end = BASE + len(d)                   # $80087800
    code, sym = assemble(BLOCK, home, {"KROM": KROM})
    block = code + font8.font_bytes()
    block += bytes(-len(block) % 4)
    bss = 0
    if subs:
        sub, ssym, bss, stats = voicesubs.build(home + len(block))
        block += sub
        sym.update(ssym)
    block += bytes(-len(block) % 4)
    mc, msym = moviecredit.build(home + len(block))      # opening movie credit (file 5 is pointed at it)
    block += mc
    sym.update(msym)
    HOME_SIZE = (len(block) + bss + 0x7FF) & ~0x7FF
    init, isym = assemble(INIT, old_end, {"HOME": home, "LEN": len(block)})
    # check the original instructions we replace
    def word(a):
        return struct.unpack_from("<I", d, a - BASE)[0]
    assert word(CRT0) == 0x3C028008 and word(CRT0 + 4) == 0x24427668, "unexpected program start"
    assert word(KROM) == 0x27BDFFE0 and word(KROM + 4) == 0xAFB10014, "unexpected font lookup"
    assert word(BIOS51) == 0x240A00B0, "unexpected BIOS stub"
    assert word(DRAWOTAG) == 0x3C028008 and word(DRAWOTAG + 4) == 0x90420D16, "unexpected DrawOTag"
    if subs:
        d[DRAWOTAG - BASE:DRAWOTAG - BASE + 8] = jump(sym["SUBDRAW"])
        for n, a in ((1, voicesubs.ADDR["SEPLAY1"]), (2, voicesubs.ADDR["SEPLAY2"])):   # battle voices
            assert word(a) == 0x27BDFFD8 and word(a + 4) == 0x00042080, "unexpected sound routine"
            d[a - BASE:a - BASE + 4] = jump(sym["SEHOOK%d" % n])[:4]     # keeps its 2nd instruction (delay slot)
    d[CRT0 - BASE:CRT0 - BASE + 8] = jump(isym["INIT"])
    d[KROM - BASE:KROM - BASE + 8] = jump(sym["GLYPHK"])
    d[BIOS51 - BASE:BIOS51 - BASE + 8] = jump(sym["GLYPHB"])
    # memory pool: 3 x (lui a0,0x800d; ori a0,a0,0x6000; lui a1,0x12; jal InitHeap; ori a1,a1,0x9800)
    start, size = HEAP0 + HOME_SIZE, HEAPSZ0 - HOME_SIZE
    n = 0
    for off in range(4, len(d) - 16, 4):
        if struct.unpack_from("<5I", d, off - 4) [:3] == (0x3C04800D, 0x34846000, 0x3C050012) and \
                struct.unpack_from("<I", d, off + 12)[0] == 0x34A59800:
            struct.pack_into("<3I", d, off - 4, 0x3C040000 | start >> 16, 0x34840000 | start & 0xFFFF,
                             0x3C050000 | size >> 16)
            struct.pack_into("<I", d, off + 12, 0x34A50000 | size & 0xFFFF)
            n += 1
    assert n == 3, "memory pool calls: %d" % n
    d += init + block
    d += bytes(-len(d) % 2048)
    struct.pack_into("<I", d, 0x1C, len(d) - 0x800)       # t_size
    if labels is not None:
        labels.update(sym)
        labels.update(isym)
    return bytes(d)


def main():
    src = open(os.path.join(paths.DISCDIR, "SLPM_864.84"), "rb").read()
    lab = {}
    out = patch(src, lab)
    open(sys.argv[1], "wb").write(out)
    print(sys.argv[1], len(out), "bytes; HOME_SIZE %X;" % HOME_SIZE, ", ".join(f"{k}={v:08X}" for k, v in sorted(lab.items(), key=lambda t: t[1])))


if __name__ == "__main__":
    main()
