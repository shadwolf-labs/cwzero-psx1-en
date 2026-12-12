"""English redraws of pictures inside the compressed packs (tools/lzpics.py).

Jobs (text in script/en/lzpics.json):
- banners: story chapter title scrolls (320x80, 8-bit; 18 copies in files 775-866).
- staff: the ending staff roll (file 1117: rows of names/roles, 'スタッフ' under the logo).
- posters: the red title line of the wanted posters in two cutscene pictures.
- gallery: the green name bar of the 70 Design Archive pictures (files 1047-1116, 512x480 16-bit).
More jobs are added below as they are done.

    python -X utf8 tools/lzredraw.py preview [OUTDIR]      every redrawn picture as PNG (default %TEMP%/cwz/lz)
    apply(n, data) -> file n with its pictures redrawn (tools/build.py)
"""
import json
import os
import struct
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import lzpics  # noqa: E402

ROOT = os.path.dirname(HERE)
EN = os.path.join(ROOT, "script", "en", "lzpics.json")
FONT = os.path.join(HERE, "fonts", "CabinCondensed-Bold.ttf")


class Tim:
    """An 8-bit or 4-bit TIM with its palette: idx (h x w indices), pal (n x 3 RGB)."""

    def __init__(self, b):
        self.b = bytearray(b)
        flags = struct.unpack_from("<I", b, 4)[0]
        assert flags & 8, "no palette"
        self.bpp = 8 if flags & 3 == 1 else 4
        L = struct.unpack_from("<I", b, 8)[0]
        cw, ch = struct.unpack_from("<HH", b, 16)
        self.pal16 = np.frombuffer(b, "<u2", cw * ch, 20)[: 256 if self.bpp == 8 else 16].copy()
        p = self.pal16.astype(int)
        self.pal = np.stack([(p & 31) << 3, (p >> 5 & 31) << 3, (p >> 10 & 31) << 3], 1)
        self.po = 8 + L + 12
        _, _, _, w, h = struct.unpack_from("<I4H", b, 8 + L)
        raw = np.frombuffer(b, np.uint8, w * 2 * h, self.po).reshape(h, w * 2)
        if self.bpp == 8:
            self.idx = raw.copy()
        else:
            self.idx = np.stack([raw & 15, raw >> 4], 2).reshape(h, w * 4).copy()

    def rgb(self):
        return self.pal[self.idx].astype(np.uint8)

    def set_rgb(self, rgb, mask):
        """Pixels under mask take the nearest palette colour (not black 0x0000 = see-through)."""
        usable = np.array([v != 0 for v in self.pal16])
        pal = self.pal.astype(int)
        ys, xs = np.nonzero(mask)
        want = rgb[ys, xs].astype(int)
        d = ((want[:, None, :] - pal[None, :, :]) ** 2).sum(2)
        d[:, ~usable] = 1 << 30
        self.idx[ys, xs] = d.argmin(1)

    def bytes(self):
        if self.bpp == 8:
            raw = self.idx.astype(np.uint8)
        else:
            i = self.idx.astype(np.uint8)
            raw = i[:, 0::2] | i[:, 1::2] << 4
        b = bytearray(self.b)
        b[self.po:self.po + raw.size] = raw.tobytes()
        return bytes(b)


def text_layer(size, text, px, xs=1.0, box=None):
    """Grey 0-255 text mask (supersampled), centred in box (x0, y0, x1, y1)."""
    ss = 4
    w, h = size
    f = ImageFont.truetype(FONT, px * ss)
    x0, y0, x1, y1 = box
    tw = f.getlength(text)
    im = Image.new("L", (int(tw + 8 * ss), h * ss), 0)
    d = ImageDraw.Draw(im)
    top, bot = f.getbbox("Hg")[1], f.getbbox("H")[3]
    d.text((4 * ss, ((y0 + y1) / 2) * ss - (bot + top) / 2), text, font=f, fill=255)
    nw = max(1, int(im.width * xs / ss))
    im = im.resize((nw, h), Image.BOX)
    out = Image.new("L", (w, h), 0)
    out.paste(im, (int((x0 + x1) / 2 - nw / 2), 0))
    return np.asarray(out, float) / 255, nw - 8 * xs


def fit(size, text, px, box, xs=1.0):
    """Narrow, then shrink, until the text fits the box width."""
    while True:
        m, tw = text_layer(size, text, px, xs, box)
        if tw <= box[2] - box[0] or px <= 8:
            return m
        if xs > 0.8:
            xs -= 0.05
        else:
            px -= 1


def banner(tim, text):
    """Story chapter scroll: the parchment between the scroll's edges refilled row by row with the median of its
    light pixels (the letters removed), then dark brown letters with a pale glow."""
    rgb = tim.rgb().astype(float)
    h, w, _ = rgb.shape
    y0, y1 = 7, 62
    lum = rgb.sum(2)
    out = rgb.copy()
    mask = np.zeros((h, w), bool)
    lefts, rights = [], []
    for y in range(y0, y1):
        light = np.nonzero(lum[y, 30:290] > 420)[0] + 30
        if len(light) < 20:
            continue
        L, R = light.min() + 1, light.max() - 1
        col = np.median(rgb[y, light], 0)
        out[y, L:R] = col
        mask[y, L:R] = True
        lefts.append(L)
        rights.append(R)
    x0, x1 = int(np.median(lefts)), int(np.median(rights))
    m = fit((w, h), text, 26, (x0 + 6, y0, x1 - 6, y1))
    glow = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5)), float) / 255
    ink = np.array([60, 30, 16.0])
    pale = np.array([250, 240, 210.0])
    out = out * (1 - glow[..., None] * 0.7) + pale * (glow[..., None] * 0.7)
    out = out * (1 - m[..., None]) + ink * m[..., None]
    tim.set_rgb(np.clip(out, 0, 255), mask)


class Tim16:
    """A 16-bit TIM (no palette): rgb() / set_rgb() write the pixels directly."""

    def __init__(self, b):
        self.b = bytearray(b)
        L, x, y, w, h = struct.unpack_from("<I4H", b, 8)
        self.po, self.w, self.h = 20, w, h
        self.px = np.frombuffer(b, "<u2", w * h, 20).reshape(h, w).copy()

    def rgb(self):
        c = self.px.astype(int)
        return np.stack([(c & 31) << 3, (c >> 5 & 31) << 3, (c >> 10 & 31) << 3], 2).astype(np.uint8)

    def set_rgb(self, rgb, mask):
        c = np.clip(rgb, 0, 255).astype(int) >> 3
        v = c[..., 0] | c[..., 1] << 5 | c[..., 2] << 10
        v = np.where(v == 0, 0x8000, v) | (self.px & 0x8000)
        self.px[mask] = v[mask]

    def bytes(self):
        b = bytearray(self.b)
        b[self.po:self.po + self.px.size * 2] = self.px.astype("<u2").tobytes()
        return bytes(b)


GAL_REF = None


def gal_ref():
    """Clean bar background (rows 404-437) from picture No.01, the name area refilled from its own empty grid
    (the grid repeats every 29 pixels)."""
    global GAL_REF
    if GAL_REF is None:
        d = open(os.path.join(ROOT, "work", "files", "1047.bin"), "rb").read()
        o, u, p = lzpics.pack_entries(d)[0]
        a = Tim16(lzpics.unlz(d[o:o + p], u)).rgb().astype(float)
        for x in range(96, 450):
            a[:, x] = a[:, 300 + (x - 300) % 29]
        GAL_REF = a
    return GAL_REF


def glow_text(out, m, ink, glow_col, glow_px=3, strength=0.85):
    g = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(glow_px)), float) / 255
    g = np.clip(g * 2.2, 0, 1) * strength
    out[:] = out * (1 - g[..., None]) + np.array(glow_col, float) * g[..., None]
    out[:] = out * (1 - m[..., None]) + np.array(ink, float) * m[..., None]


def galbar(tim, name, tag):
    """Design Archive picture: the green name bar - tag (2 small lines), name, and 戻る -> Back."""
    rgb = tim.rgb().astype(float)
    h, w, _ = rgb.shape
    ref = gal_ref()
    out = rgb.copy()
    y0, y1 = 405, 437
    mask = np.zeros((h, w), bool)
    mask[y0:y1, 100:348] = True          # tag + name
    mask[y0:y1, 391:421] = True          # 戻る
    if tag:                              # the Japanese tag reaches onto the frame
        mask[398:444, 100:160] = True
    # the old letters' green glow spills onto the frame above and below: only those greenish pixels
    green = (rgb[..., 1] - rgb[..., 0] > 40) & (rgb[..., 1] - rgb[..., 2] > 20)
    for ya, yb in ((396, y0), (y1, 447)):
        for xa, xb in ((100, 348), (391, 421)):
            mask[ya:yb, xa:xb] |= green[ya:yb, xa:xb]
    out[mask] = ref[mask]
    ink, glow = (236, 255, 236), (40, 210, 90)
    x = 104
    if tag:
        lines = tag.split("\n")
        for i, t in enumerate(lines):
            ly0 = y0 + 2 + i * 15 if len(lines) > 1 else y0 + 9
            m = fit((w, h), t, 13, (x, ly0, x + 54, ly0 + 13))
            glow_text(out, m, ink, glow, 2, 0.7)
        x += 60
    m = fit((w, h), name, 24, (x, y0 + 2, 344, y1 - 2))
    # left-align the name (fit centres it)
    cols = np.nonzero(m.max(0) > 0.05)[0]
    if len(cols):
        m = np.roll(m, x + 2 - cols.min(), axis=1)
    glow_text(out, m, ink, glow, 3, 0.8)
    m = fit((w, h), "Back", 15, (392, y0 + 6, 420, y1 - 6))
    glow_text(out, m, ink, glow, 2, 0.7)
    tim.set_rgb(out, mask)


def staff_rows(tim, rows, right):
    """Ending staff roll picture: one text per 16-pixel row, white greys 1-7 on 0 (see-through); names stay
    right-aligned (pictures 0-6) and roles left-aligned (7-11), as in the Japanese."""
    h, w = tim.idx.shape
    for r, text in enumerate(rows):
        if text is None:
            continue
        m = fit((w, 16), text, 15, (2, 0, w - 2, 15))
        mc = np.nonzero(m.max(0) > 0.05)[0]
        if len(mc):
            shift = (w - 2 - mc.max()) if right else (1 - mc.min())
            m = np.roll(m, shift, axis=1)
        tim.idx[r * 16:r * 16 + 16] = np.clip(np.rint(m * 7), 0, 7).astype(tim.idx.dtype)


def staff_logo(tim, text):
    """"スタッフ" under the title logo (rows 46-80) -> English, white."""
    h, w = tim.idx.shape
    rgb = tim.rgb().astype(float)
    y0 = 46
    out = rgb.copy()
    out[y0:] = 0
    m = fit((w, h), text, 26, (60, y0 + 2, 196, h - 4))
    out = out * (1 - m[..., None]) + 248 * m[..., None]
    mask = np.zeros((h, w), bool)
    mask[y0:, 40:216] = True
    black = int(np.nonzero((tim.pal == 0).all(1))[0][0])
    tim.idx[mask] = black
    tim.set_rgb(out, mask & (m > 0.04))


def poster(tim, box, text, px, align):
    """Wanted poster: the red Japanese line in box (x0, y0, x1, y1) painted out with the paper around it, then
    the English in the same red; align left/right/centre (lines cut by the picture edge keep their visible end)."""
    rgb = tim.rgb().astype(float)
    h, w, _ = rgb.shape
    x0, y0, x1, y1 = box
    red = np.zeros((h, w), bool)
    sub = rgb[y0:y1, x0:x1]
    red[y0:y1, x0:x1] = (sub[..., 0] - sub[..., 1] > 50) & (sub[..., 0] > 110)
    ink = np.median(rgb[red], 0)
    hole = red.copy()
    hole = np.asarray(Image.fromarray(hole.astype(np.uint8) * 255).filter(ImageFilter.MaxFilter(3))) > 0
    out = rgb.copy()
    todo = hole.copy()
    while todo.any():
        ys, xs = np.nonzero(todo)
        done = []
        for y, x in zip(ys, xs):
            ya, yb, xa, xb = max(0, y - 2), min(h, y + 3), max(0, x - 2), min(w, x + 3)
            ok = ~todo[ya:yb, xa:xb]
            if ok.sum() >= 3:
                out[y, x] = out[ya:yb, xa:xb][ok].mean(0)
                done.append((y, x))
        if not done:
            break
        for y, x in done:
            todo[y, x] = False
    m = fit((w, h), text, px, (max(x0, 1), y0, min(x1, w - 1), y1))
    mc = np.nonzero(m.max(0) > 0.05)[0]
    if len(mc) and align == "right":
        m = np.roll(m, x1 - 1 - mc.max(), axis=1)
    elif len(mc) and align == "left":
        m = np.roll(m, x0 + 1 - mc.min(), axis=1)
    out = out * (1 - m[..., None]) + ink * m[..., None]
    mask = hole | (m > 0.04)
    tim.set_rgb(out, mask)


def load_en():
    return json.load(open(EN, encoding="utf8"))


def redraw(n, d, en=None):
    """-> {entry: new unpacked bytes} for file n."""
    en = en or load_en()
    ents = lzpics.pack_entries(d)
    new = {}
    for key, places in en["banners"]["places"].items():
        for place in places:
            f, k = map(int, place.split("_"))
            if f != n:
                continue
            o, u, p = ents[k]
            t = Tim(lzpics.unlz(d[o:o + p], u))
            banner(t, en["banners"]["text"][key])
            new[k] = t.bytes()
    if n == 1117:
        for key, rows in en["staff"].items():
            if key.startswith("_"):
                continue
            k = int(key)
            o, u, p = ents[k]
            t = Tim(lzpics.unlz(d[o:o + p], u))
            if isinstance(rows, list):
                staff_rows(t, rows, k <= 6)
            else:
                staff_logo(t, rows)
            new[k] = t.bytes()
    for key, lines in en["posters"].items():
        if key.startswith("_"):
            continue
        f, k = map(int, key.split("_"))
        if f != n:
            continue
        o, u, p = ents[k]
        t = Tim(lzpics.unlz(d[o:o + p], u))
        for text, px, align, box in lines:
            poster(t, box, text, px, align)
        new[k] = t.bytes()
    g = en["gallery"]
    if 1047 <= n < 1047 + len(g["names"]):
        no = n - 1046
        o, u, p = ents[0]
        t = Tim16(lzpics.unlz(d[o:o + p], u))
        tag = next((v for k, v in g["tags"].items() if int(k.split("-")[0]) <= no <= int(k.split("-")[1])), "")
        galbar(t, g["names"][no - 1], tag)
        new[0] = t.bytes()
    return new


def files(en=None):
    en = en or load_en()
    return sorted({int(p.split("_")[0]) for ps in en["banners"]["places"].values() for p in ps} |
                  set(range(1047, 1047 + len(en["gallery"]["names"]))) | {1117} |
                  {int(k.split("_")[0]) for k in en["posters"] if not k.startswith("_")})


def apply(n, d):
    new = redraw(n, d)
    return lzpics.repack(d, new) if new else d


def main():
    out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.environ.get("TEMP", "."), "cwz", "lz")
    os.makedirs(out, exist_ok=True)
    for n in files():
        d = open(os.path.join(ROOT, "work", "files", "%04d.bin" % n), "rb").read()
        nd = apply(n, d)
        ents = lzpics.pack_entries(nd)
        for k in redraw(n, d):
            o, u, p = ents[k]
            rgb, _ = lzpics.tim_rgb(lzpics.unlz(nd[o:o + p], u))
            Image.fromarray(rgb).save(os.path.join(out, "%04d_%02d.png" % (n, k)))
        print(n, len(d), "->", len(nd))


if __name__ == "__main__":
    main()
