"""Title screen credit "Translation by shadwolf-labs", painted into the title background.

The title background (also the prologue's and the main menu's) is an 8-bit 512x360 picture (TIM, palette at VRAM
0,496) inside archive file 982 at offset 99980; the screen shows its rows 120-359 (sprites at y = -120). The
credit goes under the copyright line (screen rows 212-222), on screen rows 226-235, centered, white with a dark
shadow like the copyright line; every changed pixel takes the nearest of the picture's own 256 colours.

    python -X utf8 tools/titlecredit.py [OUT.png]     preview of the title area (Pillow: no -I)
As a library: file982() -> the changed archive file (same size)
"""
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
FILE, OFF = 982, 99980
TEXT = "Translation by shadwolf-labs"
TTF = os.path.join(HERE, "fonts", "DejaVuSans-Bold.ttf")
SIZE = 9
XS = 1.6                 # 512-wide screen: letters 1.6 x wider to look normal
TOP = 120                # first picture row on screen
Y = 226                  # screen row of the text's top


def load():
    import numpy as np
    b = bytearray(open(os.path.join(ROOT, "work", "files", "%04d.bin" % FILE), "rb").read())
    assert struct.unpack_from("<II", b, OFF) == (0x10, 9), "not the 8-bit TIM"
    clen, cx, cy, cw, ch = struct.unpack_from("<IHHHH", b, OFF + 8)
    clut = np.frombuffer(bytes(b[OFF + 20:OFF + 8 + clen]), np.uint16)[:256]
    io = OFF + 8 + clen
    ilen, ix, iy, iw, ih = struct.unpack_from("<IHHHH", b, io)
    assert (iw, ih) == (256, 360)
    return b, clut, io + 12, iw * 2, ih


def render():
    import numpy as np
    from PIL import Image, ImageDraw, ImageFont
    b, clut, po, w, h = load()
    pal = np.stack([(clut & 31) << 3, ((clut >> 5) & 31) << 3, ((clut >> 10) & 31) << 3], 1).astype(float)
    pix = np.frombuffer(bytes(b[po:po + w * h]), np.uint8).reshape(h, w).copy()
    img = pal[pix]
    ss = 8
    f = ImageFont.truetype(TTF, SIZE * ss)
    tw = int(f.getlength(TEXT)) + 4 * ss
    mask = Image.new("L", (tw, 16 * ss), 0)
    ImageDraw.Draw(mask).text((2 * ss, 0), TEXT, font=f, fill=255)
    W = round(tw / ss * XS)
    m = np.asarray(mask.resize((W, 16), Image.BOX), float) / 255
    rows = np.where(m.max(1) > 0.05)[0]
    m = m[rows[0]:rows[-1] + 1]
    x0 = (w - m.shape[1]) // 2
    y0 = Y + TOP
    out = img.copy()
    # shadow one pixel right/down, then the letters
    for dy, dx, col, k in ((1, 1, (0, 0, 0), 0.8), (0, 0, (235, 235, 235), 1.0)):
        a = (m * k)[..., None]
        sub = out[y0 + dy:y0 + dy + m.shape[0], x0 + dx:x0 + dx + m.shape[1]]
        sub[:] = sub * (1 - a) + np.array(col, float) * a
    changed = np.abs(out - img).sum(2) > 1
    ys, xs = np.nonzero(changed)
    for y, x in zip(ys, xs):
        pix[y, x] = int(((pal - out[y, x]) ** 2).sum(1).argmin())
    b[po:po + w * h] = pix.tobytes()
    return bytes(b), pal[pix].astype("uint8")


def file982():
    return render()[0]


if __name__ == "__main__":
    from PIL import Image
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.environ.get("TEMP", "."), "titlecredit.png")
    _, img = render()
    Image.fromarray(img[TOP:TOP + 240]).resize((640, 480), Image.NEAREST).save(out)
    print(out)
