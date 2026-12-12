"""Which archive files' pictures are in a video memory dump (to find the file behind a screen).

    python -X utf8 -I tools/vrammatch.py DUMP.vram [min pixels]
"""
import glob
import os
import struct
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main():
    v = open(sys.argv[1], "rb").read()[:1 << 20]
    least = int(sys.argv[2]) if len(sys.argv) > 2 else 100

    def vram(x, y, w, h):
        return b"".join(v[((y + r) * 1024 + x) * 2:((y + r) * 1024 + x + w) * 2] for r in range(h))

    for f in sorted(glob.glob(os.path.join(ROOT, "work", "files", "*.bin"))):
        b = open(f, "rb").read()
        hits, o = [], 0
        while True:
            o = b.find(b"\x10\0\0\0", o)
            if o < 0:
                break
            if o % 4 == 0 and o + 20 < len(b) and b[o + 4] in (0, 1, 2, 3, 8, 9) and b[o + 5:o + 8] == b"\0\0\0":
                try:
                    p = o + 8
                    if b[o + 4] & 8:
                        p += struct.unpack_from("<I", b, p)[0]
                    il, ix, iy, iw, ih = struct.unpack_from("<IHHHH", b, p)
                    if (0 < iw <= 1024 and 0 < ih <= 512 and ix + iw <= 1024 and iy + ih <= 512
                            and il == 12 + iw * ih * 2 and iw * ih >= least
                            and b[p + 12:p + 12 + iw * ih * 2] == vram(ix, iy, iw, ih)):
                        hits.append((o, ix, iy, iw, ih))
                except struct.error:
                    pass
            o += 4
        if hits:
            print(os.path.basename(f), len(hits), hits[:4])


if __name__ == "__main__":
    main()
