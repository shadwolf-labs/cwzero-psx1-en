"""English for the word pictures of the title container (archive file 982): prologue lines, title menu, options.

Each word is its own small 4-bit TIM (fixed size and VRAM place: the English is drawn at the same size). Styles:
- "pro": prologue lines, palette 0 (transparent) .. 7 (white): white anti-aliased letters.
- "menu": title menu items, palette 0 (dark red ink) .. 15 (parchment): dark red letters on parchment.
- "opt": option screen labels, palette 0 (transparent) .. 7 (bright green): green letters; "head": the same,
  larger, for the headings (HEAD).
The screen is 512 wide here, so letters are drawn XS times wider than tall to look normal on a TV.
Text: script/en/titlepics.json {"index": "English"}; missing = left Japanese.

    python -X utf8 tools/titlepics.py preview [OUT.png]    all pictures, Japanese and English (Pillow: no -I)
    python -X utf8 tools/titlepics.py fit                 width check of every English text
As a library: apply(data982) -> changed file 982
"""
import json
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
TEXT = os.path.join(ROOT, "script", "en", "titlepics.json")
FONTS = {"sans": os.path.join(HERE, "fonts", "DejaVuSans-Bold.ttf"),
         "cond": os.path.join(HERE, "fonts", "CabinCondensed-Bold.ttf")}
SS = 8
# style: (font, size px, xs, ink index, background index)
STYLE = {"pro": ("cond", 12, 1.45, 7, 0), "menu": ("cond", 14, 1.45, 0, 15), "opt": ("cond", 12, 1.45, 7, 0),
         "head": ("cond", 15, 1.35, 7, 0)}
PRO = list(range(14))
MENU = [15, 22, 23, 25]


HEAD = [46, 71, 77, 80, 87, 89, 93, 95]


def style_of(i, h=12):
    return "pro" if i in PRO else "menu" if i in MENU else "head" if i in HEAD else "opt"


def entries(b):
    n = struct.unpack_from("<I", b, 4)[0]
    return [struct.unpack_from("<I", b, 8 + 4 * i)[0] for i in range(n)]


def tim(b, o):
    """-> (pixel offset, width px, height) of a 4-bit TIM at o."""
    assert struct.unpack_from("<II", b, o) == (0x10, 8)
    cl = struct.unpack_from("<I", b, o + 8)[0]
    p = o + 8 + cl
    _, ix, iy, iw, ih = struct.unpack_from("<IHHHH", b, p)
    return p + 12, iw * 4, ih


def mask(text, w, h, st, xs=None):
    """Anti-aliased letters (0..1), centred in w x h; -> (array, text width). Too wide at the style's stretch: the
    stretch is reduced (down to 1.0, plain letters) until it fits."""
    import numpy as np
    from PIL import Image, ImageDraw, ImageFont
    fname, size, sxs, _, _ = STYLE[st]
    if xs is None:
        m, tw = mask(text, w, h, st, sxs)
        if tw <= w:
            return m, tw
        xs = max(1.0, sxs * (w - 1) / tw)
        return mask(text, w, h, st, xs)
    f = ImageFont.truetype(FONTS[fname], size * SS)
    tw = int(f.getlength(text))
    asc = f.getbbox("H")[1]
    capb = f.getbbox("H")[3]
    im = Image.new("L", (tw + 4 * SS, h * SS), 0)
    # cap height centred in the picture
    top = (h * SS - (capb - asc)) // 2 - asc
    ImageDraw.Draw(im).text((2 * SS, top), text, font=f, fill=255)
    W = round(im.width / SS * xs)
    m = np.asarray(im.resize((W, h), Image.BOX), float) / 255
    cols = np.where(m.max(0) > 0.02)[0]
    m = m[:, cols[0]:cols[-1] + 1] if len(cols) else m[:, :0]
    out = np.zeros((h, w))
    x0 = max(0, (w - m.shape[1]) // 2)
    out[:, x0:x0 + min(w, m.shape[1])] = m[:, :w]
    return out, m.shape[1]


def draw(b, i, text):
    import numpy as np
    o = entries(b)[i]
    p, w, h = tim(b, o)
    st = style_of(i, h)
    _, _, _, ink, bg = STYLE[st]
    m, tw = mask(text, w, h, st)
    if tw > w:
        raise SystemExit("picture %d: %r is %d px, room %d" % (i, text, tw, w))
    idx = np.rint(bg + (ink - bg) * m).astype(np.uint8)
    packed = (idx[:, 0::2] | (idx[:, 1::2] << 4)).astype(np.uint8)
    b[p:p + w * h // 2] = packed.tobytes()


def apply(data):
    b = bytearray(data)
    text = json.load(open(TEXT, encoding="utf8")) if os.path.exists(TEXT) else {}
    for k, t in text.items():
        if not k.startswith("_"):
            draw(b, int(k), t)
    return bytes(b)


def render(b, i):
    import numpy as np
    o = entries(b)[i]
    cl, cx, cy, cw, ch = struct.unpack_from("<IHHHH", b, o + 8)
    c = np.frombuffer(bytes(b[o + 20:o + 8 + cl]), np.uint16)
    pal = np.stack([(c & 31) << 3, ((c >> 5) & 31) << 3, ((c >> 10) & 31) << 3], 1).astype(np.uint8)
    p, w, h = tim(b, o)
    a = np.frombuffer(bytes(b[p:p + w * h // 2]), np.uint8).reshape(h, w // 2)
    px = np.zeros((h, w), np.uint8)
    px[:, 0::2] = a & 15
    px[:, 1::2] = a >> 4
    return pal[px]


def main():
    from PIL import Image, ImageDraw
    src = open(os.path.join(ROOT, "work", "files", "0982.bin"), "rb").read()
    text = json.load(open(TEXT, encoding="utf8")) if os.path.exists(TEXT) else {}
    if sys.argv[1] == "fit":
        b = bytearray(src)
        for k, t in text.items():
            if k.startswith("_"):
                continue
            i = int(k)
            p, w, h = tim(b, entries(b)[i])
            tw = mask(t, w, h, style_of(i, h))[1]
            print("%3d %-5s %3d/%3d %s %s" % (i, style_of(i, h), tw, w, "OK " if tw <= w else "TOO LONG", t))
        return
    out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.environ.get("TEMP", "."), "titlepics.png")
    new = apply(src)
    ks = sorted(int(k) for k in text if not k.startswith("_"))
    rows = []
    for i in ks:
        a, e = Image.fromarray(render(src, i)), Image.fromarray(render(new, i))
        rows.append((i, a, e))
    W = max(r[1].width for r in rows) * 2 + 60
    H = sum(r[1].height * 2 + 6 for r in rows) + 10
    sheet = Image.new("RGB", (W * 2 // 2, H), (60, 0, 60))
    d = ImageDraw.Draw(sheet)
    y = 5
    for i, a, e in rows:
        d.text((2, y), str(i), fill=(255, 255, 0))
        sheet.paste(a.resize((a.width, a.height * 2), Image.NEAREST), (30, y))
        sheet.paste(e.resize((e.width, e.height * 2), Image.NEAREST), (40 + a.width, y))
        y += a.height * 2 + 6
    sheet.save(out)
    print(out)


if __name__ == "__main__":
    main()
