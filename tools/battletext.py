"""Battle text box: Japanese lines in the stage overlays (and file 8) -> English from script/en/battle.json.

  python -X utf8 -I tools/battletext.py dump      every line: key (file:offset), speaker, Japanese
  python -X utf8 -I tools/battletext.py check     encode everything, report fit / overflow

As a library: files() -> {file number: new bytes}; labels(slpm) -> slpm with English speaker names.

Encoding (NOTES.md "English font"): 2-digit speaker code kept, then plain ASCII, two letters per character cell.
The box shows 16 cells = 32 letters a line, wraps by itself after 32, 2 lines a page (button), 0x0A = new line.
A line ends with 0x0A only if shorter than 32, and must then have an even length (padded with a space).
Lines of one file are re-packed (4-aligned) inside that file's text area; every reference is updated: data words
(pointer tables) and lui/addiu pairs (only the low half changes; the high half must stay the same).
"""
import json
import os
import re
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths

FILES = {8: 0x800AF000, 34: 0x800BE000, 36: 0x800BE000, 38: 0x800BE000, 40: 0x800BE000, 42: 0x800BE000,
         44: 0x800BE000, 46: 0x800BE000}
WIDTH = 32
EN = os.path.join(paths.ROOT, "script", "en", "battle.json")

# speaker labels in SLPM (pointer table $80078414): English, each must fit its Japanese slot
LABEL_TABLE = 0x80078414
LABELS = ["Harlock:", "Tochiro:", "Sylviana:", "Zero:", "Grenadier:", "Emeraldas:", "Analyzer:", "Kunoichi:",
          "WARNING:"]
SLPM_BASE = 0x80010000 - 0x800


def raw(n):
    return open(os.path.join(paths.ROOT, "work", "files", f"{n:04d}.bin"), "rb").read()


def slots(n):
    """[(offset, end_of_free_space, bytes)] of every text line at the start of file n"""
    d = raw(n)
    out = []
    for m in re.finditer(rb"[0-9][0-9][\x81-\x9f\xe0-\xef]", d[:0x1000]):
        e = d.index(b"\0", m.start())
        t = d[m.start():e]
        try:
            t.decode("cp932")
        except UnicodeDecodeError:
            continue
        z = e
        while z < len(d) and d[z] == 0:
            z += 1
        out.append((m.start(), z, t))
    return out


def wrap(text, width=WIDTH):
    lines = []
    for para in text.split("|"):
        cur = ""
        for w in para.split():
            if not cur:
                cur = w
            elif len(cur) + 1 + len(w) <= width:
                cur += " " + w
            else:
                lines.append(cur)
                cur = w
        lines.append(cur)
    for ln in lines:
        if len(ln) > width:
            raise ValueError(f"word too long for a line: {ln!r}")
    return lines


def encode(text):
    lines = wrap(text)
    out = b""
    for i, ln in enumerate(lines):
        b = ln.encode("ascii")
        if len(b) % 2:
            b += b" "
        if i < len(lines) - 1 and len(b) < WIDTH:
            b += b"\n"
        out += b
    return out


def refs(d, addr):
    """data words equal to addr, and (lui index, low index) pairs building it"""
    w = struct.unpack_from(f"<{len(d) // 4}I", d)
    words = [4 * i for i, x in enumerate(w) if x == addr]
    pairs, hi = [], {}
    for i, x in enumerate(w):
        op, rs, rt, imm = x >> 26, (x >> 21) & 31, (x >> 16) & 31, x & 0xFFFF
        if op == 0x0F:
            hi[rt] = (i, imm << 16)
            continue
        if rs in hi and i - hi[rs][0] < 32 and op in (0x09, 0x0D):
            v = (hi[rs][1] + (imm if op == 0x0D else (imm - 0x10000 if imm & 0x8000 else imm))) & 0xFFFFFFFF
            if v == addr:
                pairs.append((4 * hi[rs][0], 4 * i))
    return words, pairs


def build_file(n, en, log=print):
    d = bytearray(raw(n))
    base = FILES[n]
    sl = slots(n)
    new = []
    for off, z, jp in sl:
        key = f"{n:04d}:{off:04X}"
        if key in en:
            new.append(jp[:2] + encode(en[key]) + b"\0")
        else:
            new.append(jp + b"\0")
    # lines are re-packed inside groups of slots not separated by other (non-zero) bytes
    groups, cur = [], [0]
    for i in range(1, len(sl)):
        if any(d[sl[i - 1][1]:sl[i][0]]):
            groups.append(cur)
            cur = []
        cur.append(i)
    groups.append(cur)
    place, used, room = [None] * len(sl), 0, 0
    for g in groups:
        g0, g1 = sl[g[0]][0], sl[g[-1]][1]
        pos = g0
        for i in g:
            pos = (pos + 3) & ~3
            place[i] = pos
            pos += len(new[i])
        if pos > g1:
            raise SystemExit(f"file {n}: lines {[hex(sl[i][0]) for i in g]} need {pos - g0} bytes, room {g1 - g0}")
        used += pos - g0
        room += g1 - g0
    allrefs = [refs(bytes(d), base + off) for off, z, jp in sl]
    for off, z, jp in sl:
        d[off:z] = bytes(z - off)
    for (off, z, jp), p, b, (words, pairs) in zip(sl, place, new, allrefs):
        d[p:p + len(b)] = b
        a = base + p
        for wo in words:
            struct.pack_into("<I", d, wo, a)
        for li, lo in pairs:
            lui = struct.unpack_from("<I", d, li)[0]
            low = struct.unpack_from("<I", d, lo)[0]
            if (lui & 0xFFFF) != ((a + 0x8000) >> 16) & 0xFFFF or (low >> 26) != 0x09:
                raise SystemExit(f"file {n}: line {off:#x} moved out of its lui range")
            struct.pack_into("<I", d, lo, (low & 0xFFFF0000) | (a & 0xFFFF))
        if not words and not pairs:
            raise SystemExit(f"file {n}: no reference to line {off:#x}")
    log(f"file {n}: {len(sl)} lines, {used}/{room} bytes")
    return bytes(d)


def load_en():
    return {k: v for k, v in json.load(open(EN, encoding="utf8")).items() if not k.startswith("_")}


def files(log=print):
    en = load_en()
    return {n: build_file(n, en, log) for n in FILES}


def labels(slpm):
    d = bytearray(slpm)
    for i, name in enumerate(LABELS):
        p = struct.unpack_from("<I", d, LABEL_TABLE - SLPM_BASE + 4 * i)[0]
        o = p - SLPM_BASE
        old = d.index(b"\0", o) - o
        b = name.encode("ascii")
        if len(b) % 2:
            b += b" "
        if len(b) > old:
            raise SystemExit(f"label {name!r} longer than its slot ({old})")
        d[o:o + old] = b + bytes(old - len(b))
    return bytes(d)


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "check"
    if cmd == "dump":
        for n in FILES:
            for off, z, jp in slots(n):
                print(f"{n:04d}:{off:04X}\t{jp[:2].decode()}\t{jp[2:].decode('cp932')!r}\tslot {z - off}")
    elif cmd == "check":
        en = load_en()
        for n in FILES:
            build_file(n, en)
        for k, v in en.items():
            print(k, "|".join(x.decode() for x in encode(v).split(b"\n")))


if __name__ == "__main__":
    main()
