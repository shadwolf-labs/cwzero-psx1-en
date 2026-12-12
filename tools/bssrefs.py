"""Addresses in a RAM range that code builds (lui + addiu/ori/load/store), over GAME.EXE and the overlays.
python -X utf8 -I tools/bssrefs.py VER LO HI MINKB -> gaps with no reference (and how many refs)."""
import sys, struct, glob, os
ver, lo, hi, mink = sys.argv[1], int(sys.argv[2], 16), int(sys.argv[3], 16), int(sys.argv[4])
d = "work/disc" if ver == "rev0" else "work/disc_rev1"
blobs = [open(os.path.join(d, "GAME.EXE"), "rb").read()[0x800:]] + [open(f, "rb").read() for f in glob.glob(os.path.join(d, "OVERLAY", "*.BIN"))]
refs = set()
LS = {9, 13, 0x20, 0x21, 0x23, 0x24, 0x25, 0x28, 0x29, 0x2B, 0x22, 0x26, 0x2A, 0x2E, 0x32, 0x3A}  # addiu ori loads stores lwc2 swc2
for b in blobs:
    n = len(b) // 4
    W = struct.unpack_from("<%dI" % n, b)
    hi_of = {}
    for i, w in enumerate(W):
        op = w >> 26
        if op == 0xF:
            hi_of[(w >> 16) & 31] = (i, (w & 0xFFFF) << 16)
        elif op in LS:
            rs = (w >> 21) & 31
            if rs in hi_of and i - hi_of[rs][0] < 24:
                imm = w & 0xFFFF
                a = (hi_of[rs][1] + (imm if op == 13 else (imm ^ 0x8000) - 0x8000)) & 0xFFFFFFFF
                if lo <= a < hi:
                    refs.add(a)
        # also full 32-bit pointers in data
        if lo <= w < hi:
            refs.add(w)
r = sorted(refs)
print(len(r), "referenced addresses in range")
prev = lo
for a in r + [hi]:
    if a - prev >= mink * 1024:
        print("  gap $%08X-$%08X %6.1f KB (after ref $%08X)" % (prev, a, (a - prev) / 1024, prev))
    prev = a
