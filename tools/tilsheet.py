"""Contact sheet of every picture (TIM) in an archive file: TIL containers ("TIL\\0", count, offsets) or any file
with TIMs inside (found by scanning). Each picture labelled with its number (and VRAM place in the list printed).

    python -X utf8 tools/tilsheet.py FILE_NUMBER [OUT.png]      (Pillow + numpy: no -I)
"""
import os
import struct
import sys

import numpy as np
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def offsets(b):
    if b[:4] == b"TIL\0":
        n = struct.unpack_from("<I", b, 4)[0]
        return [struct.unpack_from("<I", b, 8 + 4 * i)[0] for i in range(n)]
    out, o = [], 0
    while True:
        o = b.find(b"\x10\0\0\0", o)
        if o < 0:
            return out
        if o % 4 == 0 and decode(b, o) is not None:
            out.append(o)
        o += 4


def decode(b, o):
    """-> (info, RGBA array) or None."""
    try:
        mg, fl = struct.unpack_from("<II", b, o)
        if mg != 0x10 or fl not in (0, 1, 2, 3, 8, 9):
            return None
        bpp = {0: 4, 1: 8, 2: 16, 3: 24}[fl & 3]
        p, pal, info = o + 8, None, {}
        if fl & 8:
            cl, cx, cy, cw, ch = struct.unpack_from("<IHHHH", b, p)
            c = np.frombuffer(b[p + 12:p + cl], np.uint16)
            pal = np.stack([(c & 31) << 3, (c >> 5 & 31) << 3, (c >> 10 & 31) << 3, np.where(c == 0, 0, 255)], 1)
            pal = pal.astype(np.uint8)
            info["clut"] = (cx, cy, cw, ch)
            p += cl
        il, ix, iy, iw, ih = struct.unpack_from("<IHHHH", b, p)
        if il != 12 + iw * ih * 2 or not (0 < iw <= 1024 and 0 < ih <= 512):
            return None
        d = b[p + 12:p + il]
        info.update(vram=(ix, iy), bpp=bpp)
        if bpp == 4:
            a = np.frombuffer(d, np.uint8).reshape(ih, iw * 2)
            px = np.zeros((ih, iw * 4), np.uint8)
            px[:, 0::2], px[:, 1::2] = a & 15, a >> 4
            img = pal[px]
        elif bpp == 8:
            img = pal[np.frombuffer(d, np.uint8).reshape(ih, iw * 2)]
        elif bpp == 16:
            c = np.frombuffer(d, np.uint16).reshape(ih, iw)
            img = np.stack([(c & 31) << 3, (c >> 5 & 31) << 3, (c >> 10 & 31) << 3, np.full(c.shape, 255)], 2)
            img = img.astype(np.uint8)
        else:
            return None
        info["size"] = (img.shape[1], img.shape[0])
        return info, img
    except (struct.error, ValueError, IndexError):
        return None


def main():
    n = int(sys.argv[1])
    out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.environ.get("TEMP", "."), "til%04d.png" % n)
    b = open(os.path.join(ROOT, "work", "files", "%04d.bin" % n), "rb").read()
    W, x, y, rowh = 1024, 0, 0, 0
    sheet = Image.new("RGB", (W, 4000), (60, 0, 60))
    d = ImageDraw.Draw(sheet)
    for i, o in enumerate(offsets(b)):
        r = decode(b, o)
        if r is None:
            print(i, o, "not a picture")
            continue
        info, img = r
        print(i, o, info)
        im = Image.fromarray(img, "RGBA")
        if x + im.width > W:
            x, y, rowh = 0, y + rowh + 12, 0
        sheet.paste(im, (x, y + 10), im)
        d.text((x, y), str(i), fill=(255, 255, 0))
        x += max(im.width, 16) + 4
        rowh = max(rowh, im.height + 10)
    sheet.crop((0, 0, W, min(4000, y + rowh + 12))).save(out)
    print(out)


if __name__ == "__main__":
    main()
