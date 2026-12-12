"""Design Archive (gallery) and memory card text in archive file 6 (overlay loaded at $800AF000), rewritten in place.

The overlay's text routine ($800B3424) reads: 0x0A = new line (1 byte); 0x20 = a blank 16-pixel cell (1 byte); any
other byte starts a 2-byte character code for Krom2RawAdd ($800634C8), which our English font hook (exepatch.py) draws
as two 8-pixel ASCII letters when the code is below $8000. So English goes in as plain ASCII, with one rule this tool
enforces: a letter must never pair with a 0x0A or the 0 terminator (a space is added before them when needed).
Each string keeps its address (the program points at it): the English must fit the string's slot (its bytes plus the
zero padding after it). Lines are centred with leading spaces like the Japanese (16 px per leading space).

script/en/gallery.tsv: offset (hex), Japanese ("\\n" = new line), English ("\\n" = new line; "" = keep Japanese).

    python -X utf8 -I tools/galtext.py dump        writes the table (keeps English already there)
    python -X utf8 -I tools/galtext.py check       English fit / width report
As a library: apply(data) -> changed file 6
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import scriptpath  # noqa: E402
FILE = 6
TSV = scriptpath.path("gallery.tsv")
REGIONS = [(0x38, 0x10A0), (0x1134, 0x1560)]


def is_text(b, o, end):
    """A string at o: Shift-JIS pairs, 0x0A and 0x20 up to a 0. -> its length or None."""
    i = o
    while i < end and b[i]:
        c = b[i]
        if c in (0x0A, 0x20):
            i += 1
        elif 0x81 <= c <= 0x9F or 0xE0 <= c <= 0xEF:
            i += 2
        else:
            return None
    return i - o if i > o else None


def strings(b):
    out = []
    for s, e in REGIONS:
        o = s
        while o < e:
            if b[o] == 0:
                o += 1
                continue
            n = is_text(b, o, e)
            if n is None:
                o += 1
                continue
            nxt = o + n
            while nxt < e and b[nxt] == 0:
                nxt += 1
            out.append((o, b[o:o + n], nxt - o - 1))
            o = o + n
    return out


def cells(text):
    """Walk like the game: -> list of lines, each a width in pixels."""
    widths, w, i = [], 0, 0
    while i < len(text):
        c = text[i]
        if c == 0x0A:
            widths.append(w)
            w, i = 0, i + 1
        elif c == 0x20:
            w, i = w + 16, i + 1
        else:
            w, i = w + 16, i + 2
    widths.append(w)
    return widths


def encode(en):
    """English -> bytes for the game's walker: pad a lone letter before a new line / the end with a space."""
    out = bytearray()
    lines = en.split("\\n")
    for k, line in enumerate(lines):
        i = 0
        b = line.encode("ascii")
        seg = bytearray()
        while i < len(b):
            if b[i] == 0x20:
                seg.append(0x20)
                i += 1
            elif i + 1 < len(b):
                seg += b[i:i + 2]
                i += 2
            else:
                seg += bytes([b[i], 0x20])
                i += 1
        out += seg
        if k < len(lines) - 1:
            out.append(0x0A)
    return bytes(out)


def load():
    rows = {}
    if os.path.exists(TSV):
        for ln in open(TSV, encoding="utf8"):
            if ln.startswith("#") or not ln.strip():
                continue
            f = ln.rstrip("\n").split("\t")
            rows[int(f[0], 16)] = (f[1], f[2] if len(f) > 2 else "")
    return rows


def apply(data):
    b = bytearray(data)
    rows = load()
    for o, raw, cap in strings(data):
        en = rows.get(o, ("", ""))[1]
        if not en:
            continue
        e = encode(en)
        if len(e) > cap:
            raise SystemExit("gallery text %X: %d bytes, room %d: %s" % (o, len(e), cap, en))
        b[o:o + cap + 1] = e + bytes(cap + 1 - len(e))
    return bytes(b)


def main():
    data = open(os.path.join(ROOT, "work", "files", "%04d.bin" % FILE), "rb").read()
    rows = load()
    if sys.argv[1] == "dump":
        with open(TSV, "w", encoding="utf8") as f:
            f.write("# Design Archive + memory card text, archive file 6 (tools/galtext.py). offset, Japanese, English;"
                    " \\n = new line;\n# a leading space = 16 px (centring), letters are 8 px. Empty English = kept.\n")
            for o, raw, cap in strings(data):
                ja = raw.decode("cp932").replace("\n", "\\n")
                f.write("%04X\t%s\t%s\n" % (o, ja, rows.get(o, ("", ""))[1]))
        print(TSV, len(strings(data)), "strings")
        return
    for o, raw, cap in strings(data):
        en = rows.get(o, ("", ""))[1]
        e = encode(en) if en else b""
        jw = max(cells(raw))
        ew = max(len(x) * 8 for x in en.split("\\n")) if en else 0
        flag = "TOO LONG" if len(e) > cap else ("WIDE" if ew > max(jw, 160) else "")
        print("%04X room %3d used %3d  width ja %3d en %3d %s %s" % (o, cap, len(e), jw, ew, flag, en))


if __name__ == "__main__":
    main()
