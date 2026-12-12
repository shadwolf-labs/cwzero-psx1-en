"""English for the story select screen's word pictures (archive file 980, a TIL container of 4-bit TIMs).

Styles (palette indices of the original pictures):
- "name": character names and the round/planet labels: white top half (index 7, greys 2-6 at the edges), gold
  lower half (indices e..9, brighter at the top), dark outline (index f), transparent background (0).
- "small": 決定/戻る: plain white (7) anti-aliased with greys 2-6.
- "banner": the "Wheel of Fate" scroll banner: the letters area of the parchment is repainted from the band's own
  edge colours, then dark red letters (1) with a white outline (f).
Fixed size and VRAM place: English is drawn in the same area as the Japanese it replaces (see AREAS), left-aligned
where the Japanese was (the game may cut these pictures up), centred for whole-picture labels.
Text: script/en/selpics.json {"index" or "index.part": "English"}.

    python -X utf8 tools/selpics.py preview [OUT.png]    (Pillow + numpy: no -I)
    python -X utf8 tools/selpics.py fit
As a library: apply(data980) -> changed file 980
"""
import json
import os
import struct
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import tilsheet  # noqa: E402

ROOT = os.path.dirname(HERE)
FILE = 980
TEXT = os.path.join(ROOT, "script", "en", "selpics.json")
FONT = os.path.join(HERE, "fonts", "CabinCondensed-Bold.ttf")
SS = 8
XS = 1.25           # 512-wide screen: letters a little wider than tall

# key -> (picture, style, x0, x1, y0, y1, align, size): the box the English goes in (the Japanese's own area).
AREAS = {
    "0": (0, "name", 0, 136, 0, 24, "c", 16),        # バトルアナライザー
    "9": (9, "name", 0, 152, 0, 24, "c", 16),        # レディ・エメラルダス
    "11": (11, "name", 0, 136, 0, 24, "c", 16),      # ヤング・ハーロック
    "12": (12, "name", 0, 120, 0, 24, "c", 16),      # レ・シルビアーナ
    "13": (13, "name", 0, 200, 0, 24, "c", 16),      # グレートサムライ・トチロー
    "15": (15, "name", 0, 136, 0, 24, "c", 16),      # ウォーリアス・ゼロ
    "1": (1, "small", 0, 32, 0, 12, "c", 11),        # 決定
    "7": (7, "small", 0, 32, 0, 12, "c", 11),        # 戻る
    "2": (2, "banner", 8, 248, 3, 29, "c", 27),      # 運命の輪の選択
    "19": (19, "name", 0, 63, 0, 16, "l", 14),       # ラウンド (the digits after it are kept)
    "20.0": (20, "name", 1, 136, 0, 16, "l", 13),    # 惑星ヘビーメルダー
    "20.1": (20, "name", 1, 136, 16, 32, "l", 13),   # 惑星エルアラメイン
    "20.2": (20, "name", 1, 136, 32, 48, "l", 13),   # 球状星団サルマタケ
    "20.3": (20, "name", 1, 136, 48, 64, "l", 13),   # 大テクノロジア
    "20.4": (20, "name", 1, 136, 64, 80, "l", 13),   # メタノイド城
    "20.5": (20, "name", 1, 65, 80, 96, "l", 13),    # 戦艦火龍
    "20.6": (20, "name", 66, 136, 80, 96, "l", 13),  # 銀河鉄道
    "20.7": (20, "name", 1, 80, 96, 112, "l", 13),   # 惑星黒い都
    "20.8": (20, "name", 81, 136, 96, 112, "l", 13), # 地球
}


def letters(text, w, h, size, xs):
    """Anti-aliased letters 0..1, cropped to the ink; the cap height centred in h rows. -> array (h, width)."""
    f = ImageFont.truetype(FONT, size * SS)
    asc, capb = f.getbbox("H")[1], f.getbbox("H")[3]
    tw = int(f.getlength(text))
    im = Image.new("L", (tw + 4 * SS, h * SS), 0)
    ImageDraw.Draw(im).text((2 * SS, (h * SS - (capb - asc)) // 2 - asc), text, font=f, fill=255)
    m = np.asarray(im.resize((max(1, round(im.width / SS * xs)), h), Image.BOX), float) / 255
    cols = np.where(m.max(0) > 0.03)[0]
    return m[:, cols[0]:cols[-1] + 1] if len(cols) else m[:, :0]


def fitted(text, w, h, size):
    """Letters that fit w (leaving 2 px for the outline): narrower first (down to 1.0), then smaller."""
    xs = XS
    while True:
        m = letters(text, w, h, size, xs)
        if m.shape[1] <= w - 2:
            return m, True
        if xs > 1.0:
            xs = max(1.0, xs * (w - 2) / m.shape[1])
        elif size > 9:
            size -= 1
        else:
            return m, False


class Pic:
    def __init__(self, b, off):
        self.b = b
        cl = struct.unpack_from("<I", b, off + 8)[0]
        p = off + 8 + cl
        _, _, _, iw, self.h = struct.unpack_from("<IHHHH", b, p)
        self.p, self.w = p + 12, iw * 4
        a = np.frombuffer(bytes(b[self.p:self.p + self.w * self.h // 2]), np.uint8).reshape(self.h, self.w // 2)
        self.px = np.zeros((self.h, self.w), np.uint8)
        self.px[:, 0::2], self.px[:, 1::2] = a & 15, a >> 4

    def save(self):
        packed = (self.px[:, 0::2] | (self.px[:, 1::2] << 4)).astype(np.uint8)
        self.b[self.p:self.p + self.w * self.h // 2] = packed.tobytes()


def draw(pic, key, text):
    draw_area(pic, AREAS[key], text, key)


def draw_area(pic, area, text, key=""):
    i, st, x0, x1, y0, y1, align, size = area
    w, h = x1 - x0, y1 - y0
    m, ok = fitted(text, w, h, size)
    if not ok:
        raise SystemExit("selpics %s: %r does not fit %d px" % (key, text, w))
    box = np.zeros((h, w))
    x = 1 if align == "l" else (w - m.shape[1]) // 2
    box[:, x:x + m.shape[1]] = m
    sub = pic.px[y0:y1, x0:x1]
    solid = box > 0.45
    edge = (box > 0.12) & ~solid
    grow = np.zeros_like(solid)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            grow |= np.roll(np.roll(solid, dy, 0), dx, 1)
    rows = np.where(solid.any(1))[0]
    if st == "name":
        sub[:] = 0
        sub[(grow | edge) & ~solid] = 15
        top, bot = rows.min(), rows.max()
        for r in range(h):
            t = (r - top) / max(1, bot - top)
            if t < 0.42:
                v = 7 if t > 0.08 else 5
            else:
                v = 14 - int(round((t - 0.42) / 0.58 * 5))
            sub[r][solid[r]] = v
    elif st == "small":
        sub[:] = 0
        lv = np.clip(np.rint(box * 7), 0, 7).astype(np.uint8)
        lv[(lv > 0) & (lv < 2)] = 0
        sub[:] = lv
    elif st == "banner":
        # parchment: each row from its left-edge colours (columns 0-11 of the whole picture), mirrored on the right,
        # the middle filled with the row's colour at column 11
        full = pic.px
        for r in range(y0, y1):
            left = full[r, :12].copy()
            mid = left[-1]
            full[r, 12:pic.w - 12] = mid
            full[r, pic.w - 12:] = left[::-1]
        sub = pic.px[y0:y1, x0:x1]
        sub[(grow | edge) & ~solid] = 15
        sub[solid] = 1
    pic.px[y0:y1, x0:x1] = sub


def apply(data):
    b = bytearray(data)
    text = load()
    offs = tilsheet.offsets(b)
    pics = {}
    for key, t in text.items():
        i = AREAS[key][0]
        pics.setdefault(i, Pic(b, offs[i]))
        draw(pics[i], key, t)
    for p in pics.values():
        p.save()
    return bytes(b)


def load():
    t = json.load(open(TEXT, encoding="utf8")) if os.path.exists(TEXT) else {}
    return {k: v for k, v in t.items() if not k.startswith("_")}


def main():
    src = open(os.path.join(ROOT, "work", "files", "%04d.bin" % FILE), "rb").read()
    if sys.argv[1] == "fit":
        for key, t in load().items():
            i, st, x0, x1, y0, y1, align, size = AREAS[key]
            m, ok = fitted(t, x1 - x0, y1 - y0, size)
            print("%-5s %3d/%3d %s %s" % (key, m.shape[1], x1 - x0 - 2, "OK " if ok else "TOO LONG", t))
        return
    out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.environ.get("TEMP", "."), "selpics.png")
    new = apply(src)
    oo, on = tilsheet.offsets(src), tilsheet.offsets(new)
    idx = sorted({AREAS[k][0] for k in load()})
    ims = [(Image.fromarray(tilsheet.decode(src, oo[i])[1], "RGBA"), Image.fromarray(tilsheet.decode(new, on[i])[1], "RGBA"))
           for i in idx]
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
