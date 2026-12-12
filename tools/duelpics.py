"""English for the Duel mode pictures: the warrior select screen (archive file 981) and the 56 VS screens (files
983-1038, one per pairing). Pictures are found by their place in video memory, so the same table serves every file:
- names (white/gold, as on the story select screen), banner 大戦士選択, OK/Back: drawn like tools/selpics.py;
- the round label strip "12345678回戦" (two pictures, the top and bottom 16 rows of one 32-row strip; the game puts a
  digit cell (32 px) before the 回戦 cell (96 px)): the digit cells become ordinals "1st".."8th" (big number, small
  suffix) and 回戦 becomes "ROUND", so the screen reads "1st ROUND".
Text: script/en/duelpics.json.

    python -X utf8 tools/duelpics.py preview [OUT.png]     (Pillow + numpy: no -I)
As a library: apply(n, data) -> changed file n; FILES
"""
import json
import os
import struct
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import selpics  # noqa: E402
import tilsheet  # noqa: E402

ROOT = os.path.dirname(HERE)
FILES = [981] + list(range(983, 1039))
TEXT = os.path.join(ROOT, "script", "en", "duelpics.json")
FONT = selpics.FONT
STRIP = ((576, 240), (704, 240))          # top half, bottom half (352 x 16 each)
# VRAM place -> (key, style, x0, x1, y0, y1, align, size), same meaning as selpics.AREAS
PLACES = {
    (768, 96): ("name.ba", "name", 0, 136, 0, 24, "c", 16),
    (768, 0): ("name.emeraldas", "name", 0, 152, 0, 24, "c", 16),
    (768, 176): ("name.grenader", "name", 0, 152, 0, 24, "c", 16),
    (768, 48): ("name.harlock", "name", 0, 136, 0, 24, "c", 16),
    (806, 0): ("name.helmatia", "name", 0, 96, 0, 24, "c", 16),
    (768, 120): ("name.sylviana", "name", 0, 120, 0, 24, "c", 16),
    (768, 24): ("name.tochiro", "name", 0, 200, 0, 24, "c", 16),
    (768, 72): ("name.zero", "name", 0, 136, 0, 24, "c", 16),
    (768, 144): ("banner", "banner", 8, 176, 3, 29, "c", 27),
    (512, 240): ("back", "small", 0, 32, 0, 12, "c", 11),
    (528, 240): ("ok", "small", 0, 32, 0, 12, "c", 11),
}


def load():
    t = json.load(open(TEXT, encoding="utf8")) if os.path.exists(TEXT) else {}
    return {k: v for k, v in t.items() if not k.startswith("_")}


def tims(b):
    """-> {(vram x, y): (offset, width px, height)} for the file's 4-bit pictures."""
    out = {}
    for o in tilsheet.offsets(b):
        r = tilsheet.decode(b, o)
        if r and r[0]["bpp"] == 4:
            out[r[0]["vram"]] = (o, r[0]["size"][0], r[0]["size"][1])
    return out


def strip(text):
    """The 32 x 352 round strip as palette indices (0 transparent .. 15 white)."""
    ss = 8
    img = np.zeros((32, 352))
    big = ImageFont.truetype(FONT, 30 * ss)
    small = ImageFont.truetype(FONT, 13 * ss)

    def ink(s, f, w, h, y):
        im = Image.new("L", ((w + 8) * ss, h * ss), 0)
        ImageDraw.Draw(im).text((0, y * ss), s, font=f, fill=255)
        a = np.asarray(im.resize((w + 8, h), Image.BOX), float) / 255
        cols = np.where(a.max(0) > 0.03)[0]
        return a[:, cols[0]:cols[-1] + 1]

    for k in range(8):
        n, suf = text["ordinals"][k][:1], text["ordinals"][k][1:]
        dn = ink(n, big, 40, 32, -4)
        ds = ink(suf, small, 24, 32, 1)
        w = dn.shape[1] + 1 + ds.shape[1]
        x = k * 32 + max(0, (32 - w) // 2)
        img[:, x:x + dn.shape[1]] = np.maximum(img[:, x:x + dn.shape[1]], dn)
        x2 = min(k * 32 + 32 - ds.shape[1], x + dn.shape[1] + 1)
        img[:, x2:x2 + ds.shape[1]] = np.maximum(img[:, x2:x2 + ds.shape[1]], ds)
    m, ok = selpics.fitted(text["round"], 96, 32, 30)
    x = 256 + (96 - m.shape[1]) // 2
    img[:, x:x + m.shape[1]] = np.maximum(img[:, x:x + m.shape[1]], m[:, :352 - x])
    return np.clip(np.rint(img * 15), 0, 15).astype(np.uint8)


def apply(n, data):
    b = bytearray(data)
    text = load()
    places = tims(b)
    for (vx, vy), area in PLACES.items():
        if (vx, vy) in places and area[0] in text:
            pic = selpics.Pic(b, places[(vx, vy)][0])
            if pic.w != (184 if area[1] == "banner" else area[3]):
                continue                                   # same place, other picture: leave it
            selpics.draw_area(pic, (0,) + area[1:], text[area[0]], area[0])
            pic.save()
    if all(p in places for p in STRIP) and "ordinals" in text:
        s = strip(text)
        for half, p in enumerate(STRIP):
            pic = selpics.Pic(b, places[p][0])
            pic.px[:] = s[half * 16:half * 16 + 16]
            pic.save()
    return bytes(b)


def main():
    out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.environ.get("TEMP", "."), "duelpics.png")
    src = open(os.path.join(ROOT, "work", "files", "0981.bin"), "rb").read()
    new = apply(981, src)
    ims = []
    for o_old, o_new in zip(tilsheet.offsets(src), tilsheet.offsets(new)):
        a, e = tilsheet.decode(src, o_old), tilsheet.decode(new, o_new)
        if a and e and a[1].tobytes() != e[1].tobytes():
            ims.append((Image.fromarray(a[1], "RGBA"), Image.fromarray(e[1], "RGBA")))
    W = max(a.width for a, _ in ims) * 4 + 30
    H = sum(a.height * 2 + 8 for a, _ in ims)
    sheet = Image.new("RGB", (W, H), (20, 20, 60))
    y = 0
    for a, e in ims:
        for k, im in enumerate((a, e)):
            big = im.resize((im.width * 2, im.height * 2), Image.NEAREST)
            sheet.paste(big, (k * (a.width * 2 + 20), y), big)
        y += a.height * 2 + 8
    sheet.save(out)
    print(out)


if __name__ == "__main__":
    main()
