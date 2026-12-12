"""English for word pictures in TIL containers (4-bit TIMs), any archive file: a table of areas per file and a few
drawing styles matching the originals. Built on tools/selpics.py (letters, fitting, Pic).

Files and their text (script/en/pics_NNNN.json, {"key": "English"}; key = picture or picture.part):
- 1046 Design Archive (gallery): menu words, header bars, OK/Back.
- 57 battle screen: big words (FIGHT!/FINISH/WIN/LOSE), item labels (Key Item, Life Up, ...).
Styles:
- "small": white (7) anti-aliased with greys 2-6 on transparent (0).
- "glow": big menu words: bright core (15) anti-aliased down the palette's ramp (1-15) with a dark ring (2-4).
- "bar": header bar labels: index 0 is the bar colour; bright letters (15) with a darker ring (3).
- "metal": big battle words: grey ramp, light (15) at the top to darker (8) at the bottom, dark outline (1).
- "hud": 4-colour labels: white (3), grey edge (2), dark outline (1), transparent (0).

    python -X utf8 tools/wordpics.py preview FILE [OUT.png]     (Pillow + numpy: no -I)
    python -X utf8 tools/wordpics.py fit FILE
As a library: apply(n, data) -> changed file n; FILES = the files it changes
"""
import json
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import selpics  # noqa: E402
import tilsheet  # noqa: E402

ROOT = os.path.dirname(HERE)

# file -> key -> (picture, style, x0, x1, y0, y1, align, size)
AREAS = {
    1046: {
        "21": (21, "small", 16, 48, 0, 12, "l", 11),      # 戻る (after the X button icon)
        "22": (22, "small", 16, 48, 0, 12, "l", 11),      # 決定 (after the O button icon)
        "33": (33, "glow", 0, 208, 0, 24, "c", 20),       # メカ設定
        "34": (34, "glow", 0, 208, 0, 24, "c", 20),       # ステージ設定
        "35": (35, "glow", 0, 208, 0, 24, "c", 20),       # 初期設定
        "36": (36, "glow", 0, 208, 0, 24, "c", 20),       # ストーリー鑑賞
        "42": (42, "glow", 0, 208, 0, 24, "c", 20),       # キャラクター設定
        "37": (37, "bar", 0, 144, 0, 16, "c", 13),        # キャラクター設定 (header)
        "38": (38, "bar", 0, 144, 0, 16, "c", 13),        # メカ設定
        "39": (39, "bar", 0, 144, 0, 16, "c", 13),        # ステージ設定
        "40": (40, "bar", 0, 144, 0, 16, "c", 13),        # 初期設定
        "41": (41, "bar", 0, 144, 0, 16, "c", 13),        # ストーリー鑑賞
    },
    57: {
        "0.start": (0, "metal", 0, 78, 0, 32, "c", 28),   # 始め! (each word in its own Japanese word's box:
        "0.end": (0, "metal", 79, 144, 0, 32, "c", 28),   # 決着   how the game cuts the picture is not known)
        "0.win": (0, "metal", 0, 64, 32, 64, "c", 28),    # 勝利
        "0.lose": (0, "metal", 64, 128, 32, 64, "c", 28), # 負け
        "16": (16, "hud", 0, 48, 0, 12, "c", 11),         # キーアイテム
        "17": (17, "hud", 0, 40, 0, 12, "c", 11),         # ライフUP
        "18": (18, "hud", 0, 56, 0, 12, "c", 11),         # ステージマップ
        "19": (19, "hud", 0, 48, 0, 12, "c", 11),         # SPストック
        "20": (20, "hud", 0, 48, 0, 12, "c", 11),         # サブウェポン
    },
}
FILES = sorted(AREAS)


def text_path(n):
    return os.path.join(ROOT, "script", "en", "pics_%04d.json" % n)


def load(n):
    p = text_path(n)
    t = json.load(open(p, encoding="utf8")) if os.path.exists(p) else {}
    return {k: v for k, v in t.items() if not k.startswith("_")}


def ring(solid, r):
    g = solid.copy()
    for _ in range(r):
        h = g.copy()
        for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            h |= np.roll(np.roll(g, dy, 0), dx, 1)
        g = h
    return g


def draw(pic, area, text):
    i, st, x0, x1, y0, y1, align, size = area
    w, h = x1 - x0, y1 - y0
    pad = 6 if st == "glow" else 2
    m, ok = selpics.fitted(text, w - pad + 2, h, size)
    if not ok:
        raise SystemExit("wordpics picture %d: %r does not fit %d px" % (i, text, w))
    box = np.zeros((h, w))
    x = pad // 2 if align == "l" else (w - m.shape[1]) // 2
    box[:, x:x + m.shape[1]] = m[:, :w - x]
    solid = box > 0.45
    sub = np.zeros((h, w), np.uint8)
    if st == "small":
        lv = np.clip(np.rint(box * 7), 0, 7).astype(np.uint8)
        lv[lv < 2] = 0
        sub = lv
    elif st == "glow":
        sub[ring(solid, 3)] = 2
        sub[ring(solid, 2)] = 3
        sub[ring(solid, 1)] = 5
        core = np.clip(np.rint(6 + box * 9), 6, 15).astype(np.uint8)
        sub[box > 0.25] = core[box > 0.25]
    elif st == "bar":
        sub[ring(solid, 1)] = 3
        core = np.clip(np.rint(4 + box * 11), 4, 15).astype(np.uint8)
        sub[box > 0.3] = core[box > 0.3]
    elif st == "metal":
        sub[ring(solid, 1)] = 1
        sub[(box > 0.15) & ~solid] = 4
        rows = np.where(solid.any(1))[0]
        top, bot = (rows.min(), rows.max()) if len(rows) else (0, h - 1)
        for r in range(h):
            t = (r - top) / max(1, bot - top)
            sub[r][solid[r]] = 15 - int(round(t * 7))
    elif st == "hud":
        sub[ring(solid, 1)] = 1
        sub[(box > 0.2) & ~solid] = 2
        sub[solid] = 3
    pic.px[y0:y1, x0:x1] = sub


def apply(n, data):
    b = bytearray(data)
    offs = tilsheet.offsets(b)
    pics = {}
    for key, t in load(n).items():
        area = AREAS[n][key]
        pics.setdefault(area[0], selpics.Pic(b, offs[area[0]]))
        draw(pics[area[0]], area, t)
    for p in pics.values():
        p.save()
    return bytes(b)


def main():
    n = int(sys.argv[2])
    src = open(os.path.join(ROOT, "work", "files", "%04d.bin" % n), "rb").read()
    if sys.argv[1] == "fit":
        for key, t in load(n).items():
            i, st, x0, x1, y0, y1, align, size = AREAS[n][key]
            m, ok = selpics.fitted(t, x1 - x0, y1 - y0, size)
            print("%-5s %3d/%3d %s %s" % (key, m.shape[1], x1 - x0 - 2, "OK " if ok else "TOO LONG", t))
        return
    out = sys.argv[3] if len(sys.argv) > 3 else os.path.join(os.environ.get("TEMP", "."), "pics_%04d.png" % n)
    new = apply(n, src)
    oo, on = tilsheet.offsets(src), tilsheet.offsets(new)
    idx = sorted({AREAS[n][k][0] for k in load(n)})
    ims = [(Image.fromarray(tilsheet.decode(src, oo[i])[1], "RGBA"),
            Image.fromarray(tilsheet.decode(new, on[i])[1], "RGBA")) for i in idx]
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
