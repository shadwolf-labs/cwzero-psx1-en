"""The "now unlocked" messages (archive file 56, overlay at $800BE000), rewritten in place.

Three lines drawn at fixed places by the game's printer $800305E8 with the 2-byte routine ($8002F720: always reads 2
bytes, 16 px each), so English goes in as ASCII pairs drawn by our font hook (8 px a letter). Each line is centred on
the Japanese it replaces with leading spaces (8 px each) and padded to an even length (the routine checks the 0 only
at the start of a pair). Same slots, same addresses.

script/en/unlock.tsv: offset (hex), Japanese, English.

    python -X utf8 -I tools/unlocktext.py dump | check
As a library: apply(data) -> changed file 56
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import galtext  # noqa: E402

ROOT = os.path.dirname(HERE)
FILE = 56
TSV = galtext.scriptpath.path("unlock.tsv")
REGION = (0, 0x1C0)


def strings(b):
    old = galtext.REGIONS
    galtext.REGIONS = [REGION]
    try:
        return galtext.strings(b)
    finally:
        galtext.REGIONS = old


def encode(en, ja_px):
    pad = max(0, (ja_px - 8 * len(en)) // 16)
    s = (" " * pad + en).encode("ascii")
    if len(s) % 2:
        s += b" "
    return s


def load():
    rows = {}
    if os.path.exists(TSV):
        for ln in open(TSV, encoding="utf8"):
            if ln.startswith("#") or not ln.strip():
                continue
            f = ln.rstrip("\n").split("\t")
            rows[int(f[0], 16)] = f[2] if len(f) > 2 else ""
    return rows


def apply(data):
    b = bytearray(data)
    rows = load()
    for o, raw, cap in strings(data):
        en = rows.get(o, "")
        if not en:
            continue
        e = encode(en, len(raw) * 8)
        if len(e) > cap:
            raise SystemExit("unlock text %X: %d bytes, room %d: %s" % (o, len(e), cap, en))
        b[o:o + cap + 1] = e + bytes(cap + 1 - len(e))
    return bytes(b)


def main():
    data = open(os.path.join(ROOT, "work", "files", "%04d.bin" % FILE), "rb").read()
    rows = load()
    if sys.argv[1] == "dump":
        with open(TSV, "w", encoding="utf8") as f:
            f.write("# Unlock messages, archive file 56 (tools/unlocktext.py): offset, Japanese, English. Shown as 3 lines:\n"
                    "# mode / name or picture numbers / what happened.\n")
            for o, raw, cap in strings(data):
                f.write("%04X\t%s\t%s\n" % (o, raw.decode("cp932"), rows.get(o, "")))
        print(TSV)
        return
    for o, raw, cap in strings(data):
        en = rows.get(o, "")
        e = encode(en, len(raw) * 8) if en else b""
        print("%04X room %2d used %2d %s %r" % (o, cap, len(e), "TOO LONG" if len(e) > cap else "", e.decode()))


if __name__ == "__main__":
    main()
