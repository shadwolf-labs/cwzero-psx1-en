"""English for the in-game message sheet: item pickups, PAUSE menu, GAME OVER / quit questions, screen-position help.

The sheet is a raw 4-bit picture (no palette of its own) at VRAM (448,0), 256x248 px, one identical copy in each
stage file (881 891 901 911 924 934 944 954). The game cuts it into pieces with two tables in SLPM:
  $8007BF54.. (16-px rows: pickups)  and  $8007D3DC.. (12-px rows: pause / quit / screen position)
each piece = u, v, w-1, h-1, tpage 7, clut (448,254) normal / (448,252) highlighted.
Palette: 0 transparent, 1 dark outline, 2..7 grey ramp dark->light (red ramp when highlighted), 8.. icons.
Each English phrase is drawn inside its piece, in the same metal style (light-dark-light ramp, dark outline).

    python -X utf8 tools/msgsheet.py preview [OUT.png]
As a library: FILES, apply(n, data)
"""
import json
import os
import struct
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import selpics  # noqa: E402
import tilsheet  # noqa: E402

ROOT = os.path.dirname(HERE)
FILES = [881, 891, 901, 911, 924, 934, 944, 954]
VRAM = (448, 0, 64, 248)

# key -> (u, v, w, h, align, size, keep_x)   keep_x: columns [0, keep_x) of the piece are kept (button icon)
PIECES = {
    "life_big":   (0, 0, 88, 16, "c", 13, 0),       # ライフUP 大
    "life_small": (168, 0, 88, 16, "c", 13, 0),     # ライフUP 小
    "sp_stock":   (0, 16, 112, 16, "c", 13, 0),     # SPストック+1
    "art_no":     (112, 16, 96, 16, "r", 13, 0),    # 設定原画No.   (then 2 digits from u 88..167)
    "get":        (208, 16, 48, 16, "l", 13, 0),    # 取得!
    "sub_weapon": (0, 32, 112, 16, "c", 13, 0),     # サブウェポン+3
    "key_item":   (112, 32, 120, 16, "r", 13, 0),   # キーアイテムNo.
    "continue":   (0, 60, 120, 12, "c", 11, 0),     # ゲームを続けますか?
    "quit1":      (120, 48, 136, 12, "c", 11, 0),   # ゲームを終了して
    "quit2":      (120, 60, 136, 12, "c", 11, 0),   # タイトル画面に戻ります
    "sure":       (120, 72, 136, 12, "c", 11, 0),   # よろしいですか?
    "yes":        (0, 72, 120, 12, "c", 11, 0),     # はい
    "no":         (0, 84, 120, 12, "c", 11, 0),     # いいえ
    "resume":     (168, 96, 80, 12, "c", 11, 0),    # ゲーム再開
    "screen":     (168, 108, 80, 12, "c", 11, 0),   # 画面位置調整
    "quit":       (168, 120, 80, 12, "c", 11, 0),   # ゲーム終了
    "dpad":       (0, 96, 168, 12, "c", 11, 0),     # 方向キーで画面位置を調整して
    "circle":     (0, 108, 168, 12, "l", 11, 37),   # ○ボタンで決定します
    "triangle":   (0, 120, 168, 12, "l", 11, 21),   # △ボタンで初期値に戻ります
}
RAMP = [5, 6, 7, 6, 5, 4, 3, 4, 5]   # 12-px rows (clut 448,254): interior shade by row, as the GAME OVER letters
RAMP16 = [8, 11, 13, 15, 13, 11, 8, 6, 4, 6, 8, 11]   # 16-px pickup rows (clut 448,255: 2..15 = grey ramp)


def text_path():
    return os.path.join(ROOT, "script", "en", "msgsheet.json")


def load():
    t = json.load(open(text_path(), encoding="utf8"))
    return {k: v for k, v in t.items() if not k.startswith("_")}


def find(b):
    for i, o in enumerate(tilsheet.offsets(b)):
        flags = struct.unpack_from("<I", b, o + 4)[0]
        if not flags & 8 and struct.unpack_from("<4H", b, o + 12) == VRAM:
            return o + 20
    raise SystemExit("msgsheet: sheet not found")


def ring(solid):
    g = solid.copy()
    for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        g |= np.roll(np.roll(solid, dy, 0), dx, 1)
    return g


def draw(px, key, text):
    u, v, w, h, align, size, keep = PIECES[key]
    x0, tw = u + keep, w - keep
    m, ok = selpics.fitted(text, tw - 2, h, size)
    if not ok:
        raise SystemExit("msgsheet %s: %r does not fit %d px" % (key, text, tw))
    box = np.zeros((h, tw))
    x = {"l": 2, "r": tw - 2 - m.shape[1], "c": (tw - m.shape[1]) // 2}[align]
    box[:, x:x + m.shape[1]] = m
    solid = box > 0.45
    sub = np.zeros((h, tw), np.uint8)
    sub[ring(solid)] = 1
    sub[(box > 0.15) & ~solid] = 2
    ramp = RAMP16 if h == 16 else RAMP
    rows = np.where(solid.any(1))[0]
    top, bot = (rows.min(), rows.max()) if len(rows) else (0, h - 1)
    for r in range(h):
        t = (r - top) / max(1, bot - top)
        sub[r][solid[r]] = ramp[min(len(ramp) - 1, max(0, int(round(t * (len(ramp) - 1)))))]
    px[v:v + h, x0:x0 + tw] = sub


def unpack(b, p):
    a = np.frombuffer(bytes(b[p:p + 128 * 248]), np.uint8).reshape(248, 128)
    px = np.zeros((248, 256), np.uint8)
    px[:, 0::2], px[:, 1::2] = a & 15, a >> 4
    return px


def apply(n, data):
    b = bytearray(data)
    p = find(b)
    px = unpack(b, p)
    for k, t in load().items():
        draw(px, k, t)
    b[p:p + 128 * 248] = (px[:, 0::2] | (px[:, 1::2] << 4)).astype(np.uint8).tobytes()
    return bytes(b)


def palette(top=False):
    """The sheet's palettes as seen in VRAM (448,254) / (448,255 for the pickup rows), for previews."""
    if top:
        return np.array([(0, 0, 0), (48, 48, 72)] + [(c, c, c) for c in
                         (112, 136, 144, 152, 160, 168, 176, 184, 192, 208, 216, 232, 240, 248)], np.uint8)
    g = [(0, 0, 0), (32, 32, 56), (88, 88, 104), (160, 160, 168), (176, 176, 176), (208, 208, 208), (232, 232, 232),
         (248, 248, 248), (32, 32, 32), (72, 72, 72), (128, 24, 40), (176, 48, 64), (216, 64, 80), (24, 96, 64),
         (40, 176, 104), (56, 224, 120)]
    return np.array(g, np.uint8)


def main():
    out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.environ.get("TEMP", "."), "msgsheet.png")
    src = open(os.path.join(ROOT, "work", "files", "%04d.bin" % FILES[0]), "rb").read()
    new = apply(FILES[0], src)
    a, e = unpack(src, find(src))[:136], unpack(new, find(new))[:136]
    pal, pt = palette(), palette(True)
    col = lambda p: np.concatenate([pt[p[:48]], pal[p[48:]]])  # noqa: E731
    im = np.concatenate([col(a), np.full((4, 256, 3), 90, np.uint8), col(e)])
    Image.fromarray(im).resize((256 * 3, im.shape[0] * 3), Image.NEAREST).save(out)
    print(out)


if __name__ == "__main__":
    main()
