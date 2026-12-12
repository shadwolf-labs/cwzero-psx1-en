"""English for signs drawn in stage textures (raw 4-bit pictures in TIL containers, palettes elsewhere in VRAM).

The palettes of these textures run dark (low index) to light (high index), so a picture's index can be treated as
brightness: the old letters are painted over with board pixels from the same column (keeps the wood grain), then the
English is drawn in the ink index, blended into the board with its anti-aliasing.

Jobs in script/en/signs.json: "FILE.PICTURE": [{box [x0,y0,x1,y1], lines [..], mode dark|light, thr, ink, size}, ...]
  mode dark: letters are dark (index < thr) on a light board; light: letters are light (index >= thr) on a dark board.

    python -X utf8 tools/signs.py preview [OUT.png]
As a library: files(), apply(n, data)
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
FONT = os.path.join(HERE, "fonts", "CabinCondensed-Bold.ttf")
SS = 8


def load():
    t = json.load(open(os.path.join(ROOT, "script", "en", "signs.json"), encoding="utf8"))
    return {k: v for k, v in t.items() if not k.startswith("_")}


def files():
    return sorted({int(k.split(".")[0]) for k in load()})


class Raw4:
    def __init__(self, b, off):
        self.b = b
        _, _, w, h = struct.unpack_from("<4H", b, off + 12)
        self.p, self.w, self.h = off + 20, w * 4, h
        a = np.frombuffer(bytes(b[self.p:self.p + self.w * h // 2]), np.uint8).reshape(h, self.w // 2)
        self.px = np.zeros((h, self.w), np.uint8)
        self.px[:, 0::2], self.px[:, 1::2] = a & 15, a >> 4

    def save(self):
        self.b[self.p:self.p + self.w * self.h // 2] = (self.px[:, 0::2] | (self.px[:, 1::2] << 4)).astype(np.uint8).tobytes()


def text_mask(lines, w, h, size, gap=1):
    """Anti-aliased lines (0..1) centred in w x h; narrowed, then shrunk until they fit."""
    xs = 1.0
    while True:
        f = ImageFont.truetype(FONT, size * SS)
        top, capb = f.getbbox("H")[1], f.getbbox("H")[3]
        cap = capb - top
        lh = cap + gap * SS
        th = lh * len(lines) - gap * SS
        tw = max(int(f.getlength(t)) for t in lines)
        im = Image.new("L", (tw + 4 * SS, th + 4 * SS), 0)
        d = ImageDraw.Draw(im)
        for i, t in enumerate(lines):
            d.text(((im.width - f.getlength(t)) / 2, 2 * SS + i * lh - top), t, font=f, fill=255)
        m = np.asarray(im.resize((max(1, round(im.width / SS * xs)), round(im.height / SS)), Image.BOX), float) / 255
        cols, rows = np.where(m.max(0) > 0.03)[0], np.where(m.max(1) > 0.03)[0]
        m = m[rows[0]:rows[-1] + 1, cols[0]:cols[-1] + 1]
        if m.shape[1] <= w and m.shape[0] <= h:
            out = np.zeros((h, w))
            y, x = (h - m.shape[0]) // 2, (w - m.shape[1]) // 2
            out[y:y + m.shape[0], x:x + m.shape[1]] = m
            return out
        if m.shape[1] > w and xs > 0.75:
            xs = max(0.75, xs * w / m.shape[1])
        elif size > 6:
            size -= 1
        else:
            raise SystemExit("signs: %r does not fit %dx%d" % (lines, w, h))


def grow(m):
    g = m.copy()
    g[1:] |= m[:-1]; g[:-1] |= m[1:]; g[:, 1:] |= m[:, :-1]; g[:, :-1] |= m[:, 1:]
    return g


def job(px, j, rng):
    x0, y0, x1, y1 = j["box"]
    sub = px[y0:y1, x0:x1].astype(float)
    thr = j["thr"]
    letters = sub < thr if j.get("mode", "dark") == "dark" else sub >= thr
    letters = grow(letters)
    board = ~letters
    fill = sub.copy()
    for x in range(sub.shape[1]):
        src = sub[board[:, x], x]
        if len(src) < 3:
            src = sub[board]
        n = int(letters[:, x].sum())
        if n:
            fill[letters[:, x], x] = rng.choice(src, n)
    m = text_mask(j["lines"], x1 - x0 - 2 * j.get("pad", 1), y1 - y0 - 2 * j.get("pad", 1), j.get("size", 12),
                  j.get("gap", 1))
    p = j.get("pad", 1)
    a = np.zeros_like(fill)
    a[p:p + m.shape[0], p:p + m.shape[1]] = m
    if "edge" in j:   # a contrasting ring around the letters
        ring = grow(a > 0.4) & ~(a > 0.4)
        fill[ring] = j["edge"]
    new = fill + (j["ink"] - fill) * np.clip(a * 1.25, 0, 1)
    px[y0:y1, x0:x1] = np.clip(np.rint(new), 0, 15).astype(np.uint8)


def apply(n, data):
    b = bytearray(data)
    offs = tilsheet.offsets(b)
    rng = np.random.default_rng(n)
    for key, jobs in load().items():
        f, i = (int(v) for v in key.split("."))
        if f != n:
            continue
        pic = Raw4(b, offs[i])
        for j in jobs:
            job(pic.px, j, rng)
        pic.save()
    return bytes(b)


def main():
    out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.environ.get("TEMP", "."), "signs.png")
    tiles = []
    for key, jobs in load().items():
        f, i = (int(v) for v in key.split("."))
        src = open(os.path.join(ROOT, "work", "files", "%04d.bin" % f), "rb").read()
        new = apply(f, src)
        a, e = Raw4(bytearray(src), tilsheet.offsets(src)[i]).px, Raw4(bytearray(new), tilsheet.offsets(new)[i]).px
        for j in jobs:
            x0, y0, x1, y1 = j["box"]
            x0, y0, x1, y1 = max(0, x0 - 4), max(0, y0 - 4), min(a.shape[1], x1 + 4), min(a.shape[0], y1 + 4)
            tiles.append(np.concatenate([a[y0:y1, x0:x1], np.full((y1 - y0, 3), 8, np.uint8), e[y0:y1, x0:x1]], 1))
    W = max(t.shape[1] for t in tiles)
    im = np.concatenate([np.pad(t, ((0, 3), (0, W - t.shape[1])), constant_values=8) for t in tiles])
    Image.fromarray((im * 17).astype(np.uint8)).resize((W * 4, im.shape[0] * 4), Image.NEAREST).save(out)
    print(out)


if __name__ == "__main__":
    main()
