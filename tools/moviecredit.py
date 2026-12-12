"""English staff credit on a black box in the opening movie (OPG.STR), as in Yamato.

The movie is played by Sony's standard player in archive file 5 (overlay at $800AF000): 24-bit MDEC frames,
320x240, decoded in 16-pixel strips; the DecDCTout callback uploads each strip with LoadImage (`jal` at $800B03CC,
a0 = RECT (x in 16-bit units: 24 per strip, 0 = first strip of a frame), a1 = the strip's pixels, 3 bytes each,
48 bytes a row). The graphics chip can't draw on a 24-bit picture, so the credit is written into the strip's pixels
just before the upload:
  MOVSTART  (replaces `jal $800B1560` at $800AFEC8, start of the movie): frame number = 0.
  MOVNEXT   (replaces `jal StGetNext` at $800B08B4, the player's frame fetch): keeps the fetched frame's number from
            its STR header (+8), so the timing follows the movie itself even when frames are dropped.
  MOVSLICE  (replaces `jal LoadImage` at $800B03CC): during frames F0..F1 every box in MCRECTS that meets this
            strip is copied in (2 bits a pixel: 0 = black box, 1-3 = grey to white letters), then on to LoadImage.
The only credit card: 原作 総設定 監修 / 松本零士, fully shown from movie frame 47 to 133 (15 a second, ffmpeg).
The boxes and text are drawn here with Pillow and stored in the resident block (tools/exepatch.py).

    python -X utf8 tools/moviecredit.py preview [OUT.png]      the credit over the movie frame 100
"""
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from mipsasm import assemble  # noqa: E402

ROOT = os.path.dirname(HERE)
FILE = 5
OVL = 0x800AF000
LOADIMAGE = 0x80060630
MOVPLAY = 0x800B1560
SITE_START = 0x800AFEC8          # jal MOVPLAY
SITE_SLICE = 0x800B03CC          # jal LOADIMAGE
STGETNEXT = 0x800B23A0
SITE_NEXT = 0x800B08B4           # jal STGETNEXT (the player's frame fetch; it then checks header->frame number)
F0, F1 = 46, 134                 # counter values (1 = the movie's first frame): ffmpeg frames 45..133
FONT = os.path.join(HERE, "fonts", "CabinCondensed-Bold.ttf")
# boxes: (x, y, w, h, text, font size) in movie pixels; must cover the Japanese (top line x 31-172 y 41-56,
# name x 131-296 y 157-207)
BOXES = [
    (14, 34, 292, 30, "Original Story, Concept Design, Supervision", 15),
    (124, 152, 180, 60, "Leiji Matsumoto", 27),
]

ASM = r"""
MOVSTART:
    la t0, MCFRAME
    sw zero, 0(t0)
    j MOVPLAY
    nop

MOVNEXT:                    # StGetNext(&addr, &header) for the player; on success keep the frame's number
    addiu sp, sp, -24
    sw ra, 16(sp)
    sw a1, 20(sp)
    jal STGETNEXT
    nop
    bne v0, zero, MN1
    nop
    lw t0, 20(sp)
    nop
    lw t0, 0(t0)            # the frame's header
    nop
    lw t0, 8(t0)            # its frame number (1 = first)
    la t1, MCFRAME
    sw t0, 0(t1)
MN1:
    lw ra, 16(sp)
    addiu sp, sp, 24
    jr ra
    nop

MOVSLICE:                   # a0 = RECT, a1 = pixels: keep both for LoadImage
    lhu t0, 0(a0)
    la t1, MCFRAME
    lw t2, 0(t1)
    nop
    sltiu t3, t2, F0
    bne t3, zero, MS_DONE
    nop
    sltiu t3, t2, F1P1
    beq t3, zero, MS_DONE
    nop
    addiu sp, sp, -40
    sw s0, 0(sp)
    sw s1, 4(sp)
    sw s2, 8(sp)
    sw s3, 12(sp)
    sw s4, 16(sp)
    sw s5, 20(sp)
    sw s6, 24(sp)
    sw s7, 28(sp)
    move s0, a1
    li t3, 683              # strip's first pixel column = x * 2 / 3 (x a multiple of 24)
    mult t0, t3
    mflo s1
    srl s1, s1, 10
    la s2, MCRECTS
MS_R:
    lhu t6, 0(s2)           # box x (0xffff = end)
    ori t3, zero, 0xffff
    beq t6, t3, MS_END
    nop
    lhu t8, 2(s2)           # box y
    lhu t7, 4(s2)           # box w
    lhu s6, 6(s2)           # box h
    lw s7, 8(s2)            # its 2-bit pixels
    addu t9, t6, t7         # box x + w
    move s3, s1             # first column = max(strip x, box x)
    slt t3, s3, t6
    beq t3, zero, MS2
    nop
    move s3, t6
MS2:
    addiu s4, s1, 16        # end column = min(strip x + 16, box x + w)
    slt t3, t9, s4
    beq t3, zero, MS3
    nop
    move s4, t9
MS3:
    slt t3, s3, s4
    beq t3, zero, MS_NEXT
    nop
    move s5, zero           # row in the box
MS_ROW:
    addu t0, t8, s5         # strip row
    sll t1, t0, 5
    sll t0, t0, 4
    addu t0, t0, t1         # * 48 bytes
    subu t1, s3, s1
    sll t2, t1, 1
    addu t1, t1, t2         # column in the strip * 3
    addu t0, t0, t1
    addu t0, s0, t0         # where the first pixel goes
    mult s5, t7
    mflo t1
    subu t2, s3, t6
    addu t1, t1, t2         # pixel number in the box
    move t5, s3
MS_COL:
    srl t2, t1, 2
    addu t2, s7, t2
    lbu t2, 0(t2)
    andi t3, t1, 3
    sll t3, t3, 1
    srlv t2, t2, t3
    andi t2, t2, 3
    sll t3, t2, 6
    sll t4, t2, 4
    addu t3, t3, t4
    sll t4, t2, 2
    addu t3, t3, t4
    addu t3, t3, t2         # 0..3 -> 0, 85, 170, 255
    sb t3, 0(t0)
    sb t3, 1(t0)
    sb t3, 2(t0)
    addiu t0, t0, 3
    addiu t1, t1, 1
    addiu t5, t5, 1
    bne t5, s4, MS_COL
    nop
    addiu s5, s5, 1
    bne s5, s6, MS_ROW
    nop
MS_NEXT:
    addiu s2, s2, 12
    b MS_R
    nop
MS_END:
    lw s0, 0(sp)
    lw s1, 4(sp)
    lw s2, 8(sp)
    lw s3, 12(sp)
    lw s4, 16(sp)
    lw s5, 20(sp)
    lw s6, 24(sp)
    lw s7, 28(sp)
    addiu sp, sp, 40
MS_DONE:
    j LOADIMAGE
    nop
    .align 2
MCFRAME:
    .word 0
"""


def render():
    """-> list of (x, y, w, h, 2-bit levels as a list of rows)."""
    import numpy as np
    from PIL import Image, ImageDraw, ImageFont
    out = []
    ss = 8
    for x, y, w, h, text, size in BOXES:
        f = ImageFont.truetype(FONT, size * ss)
        im = Image.new("L", (w * ss, h * ss), 0)
        d = ImageDraw.Draw(im)
        tw = d.textlength(text, font=f)
        asc, capb = f.getbbox("H")[1], f.getbbox("H")[3]
        d.text(((w * ss - tw) / 2, (h * ss - (capb - asc)) / 2 - asc), text, font=f, fill=255)
        a = np.asarray(im.resize((w, h), Image.BOX), float) / 255
        assert a[:, 0].max() == 0 and a[:, -1].max() == 0, "credit text wider than its box: %s" % text
        out.append((x, y, w, h, np.clip(np.rint(a * 3), 0, 3).astype(np.uint8)))
    return out


def pack(lv):
    flat = lv.ravel()
    flat = list(flat) + [0] * (-len(flat) % 4)
    return bytes(flat[i] | flat[i + 1] << 2 | flat[i + 2] << 4 | flat[i + 3] << 6 for i in range(0, len(flat), 4))


def build(base):
    """-> (bytes to append to the resident block at `base`, labels)."""
    code, sym = assemble(ASM, base, {"MOVPLAY": MOVPLAY, "LOADIMAGE": LOADIMAGE, "STGETNEXT": STGETNEXT, "F0": F0, "F1P1": F1 + 1,
                                      "MCRECTS": 0})
    boxes = render()
    table_at = base + len(code)
    data_at = table_at + 12 * len(boxes) + 4
    table, data = b"", b""
    for x, y, w, h, lv in boxes:
        assert y + h <= 240 and x + w <= 320
        table += struct.pack("<4HI", x, y, w, h, data_at + len(data))
        p = pack(lv)
        data += p + bytes(-len(p) % 4)
    table += struct.pack("<HHI", 0xFFFF, 0, 0)[:4]
    code, sym = assemble(ASM, base, {"MOVPLAY": MOVPLAY, "LOADIMAGE": LOADIMAGE, "STGETNEXT": STGETNEXT, "F0": F0, "F1P1": F1 + 1,
                                      "MCRECTS": table_at})
    assert base + len(code) == table_at
    sym["MCRECTS"] = table_at
    return code + table + data, sym


def patch_overlay(data, labels):
    """File 5 with the two calls pointed at our code."""
    d = bytearray(data)

    def jal(t):
        return 3 << 26 | (t >> 2) & 0x3FFFFFF
    for site, old, new in ((SITE_START, MOVPLAY, labels["MOVSTART"]), (SITE_SLICE, LOADIMAGE, labels["MOVSLICE"]),
                           (SITE_NEXT, STGETNEXT, labels["MOVNEXT"])):
        o = site - OVL
        assert struct.unpack_from("<I", d, o)[0] == jal(old), "unexpected movie player code at %08X" % site
        struct.pack_into("<I", d, o, jal(new))
    return bytes(d)


def main():
    import numpy as np
    from PIL import Image
    out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.environ.get("TEMP", "."), "moviecredit.png")
    fr = np.asarray(Image.open(os.path.join(ROOT, "captures", "opg15", "f100.png")).convert("RGB")).copy()
    for x, y, w, h, lv in render():
        fr[y:y + h, x:x + w] = (lv * 85)[..., None]
    Image.fromarray(fr).resize((640, 480), Image.NEAREST).save(out)
    print(out, len(build(0x800E0000)[0]), "bytes")


if __name__ == "__main__":
    main()
