"""Battle voice subtitles: voice clips in the sound banks (VAB), played by the sound chip, not the XA player.

Data: script/en/battlevoices.tsv - bank (the VH file number; several joined by "/" when the same lines sit in
two banks, e.g. "0174/0176": the full set for player 1 and a subset for player 2), clip (program = sample number),
start, end (seconds from the clip start; empty = the whole clip), Japanese, English (empty = not subtitled:
shouts and grunts without words).

How it is shown (code in tools/voicesubs.py): the game's sound-effect routines ($80044108 / $80044234, a0 = sound
number) look the number up in its sound table ($8007AA08: bank slot, program, ...); the slot table ($80088DB8, 8
bytes each: VAB id, header address) says which bank sits in that slot. Our hook compares the header's size and
counts with the BANKS list below to know the bank file, then the program gives the clip. Its cards are timed in
frames (VSync count) from the moment the sound starts.

    python -X utf8 -I tools/battlesubs.py     list what would be built
"""
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILES = os.path.join(ROOT, "work", "files")
import scriptpath  # noqa: E402
TSV = scriptpath.path("battlevoices.tsv")
FPS = 60                 # VSync count: NTSC
MIN_S = 1.3              # a card stays at least this long (short shouts)
TAIL_S = 0.4             # and this long after the clip ends


def fingerprint(n):
    """(size word at +12, ts|vs word at +20) of the VH in file n: what the hook compares in RAM."""
    h = open(os.path.join(FILES, "%04d.bin" % n), "rb").read(0x20)
    assert h[:4] == b"pBAV", n
    return struct.unpack_from("<I", h, 12)[0], struct.unpack_from("<I", h, 20)[0]


def all_banks():
    out = {}
    for n in range(1118):
        p = os.path.join(FILES, "%04d.bin" % n)
        if os.path.exists(p) and open(p, "rb").read(4) == b"pBAV":
            out[n] = fingerprint(n)
    return out


def clip_seconds(n, v):
    """length of sample v of bank n as the game plays it (note 60), as tools/vabdump.py computes it."""
    import vabdump
    for k, rate, s in vabdump.bank(n):
        if k == v:
            return len(s) / rate
    raise KeyError((n, v))


def program_sample(n):
    """{program: sample} for bank n (checks that each program has one tone)."""
    h = open(os.path.join(FILES, "%04d.bin" % n), "rb").read()
    used = [p for p in range(128) if h[0x20 + p * 16]]
    out = {}
    for k, p in enumerate(used):
        assert h[0x20 + p * 16] == 1, (n, p)
        out[p] = struct.unpack_from("<H", h, 0x820 + k * 0x200 + 0x16)[0]
    return out


def rows():
    out = []
    for ln in open(TSV, encoding="utf8"):
        if ln.startswith("#") or not ln.strip():
            continue
        f = ln.rstrip("\n").split("\t")
        f += [""] * (6 - len(f))
        banks, clip, s, e, ja, en = f[:6]
        en = en.split("[CHECK")[0].split("[spoken")[0].strip()
        out.append(([int(b) for b in banks.split("/")], int(clip), s, e, ja, en))
    return out


def cards():
    """{bank: {program: [(start_frame, end_frame, english)]}} for the subtitled clips."""
    import sys
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    out = {}
    for banks, clip, s, e, ja, en in rows():
        if not en:
            continue
        for b in banks:
            ps = program_sample(b)
            prog = [p for p, v in ps.items() if v == clip]
            assert len(prog) == 1, (b, clip)
            ln = clip_seconds(b, clip)
            t0 = float(s) if s else 0.0
            t1 = float(e) if e else ln
            out.setdefault(b, {}).setdefault(prog[0], []).append([t0, t1, en])
    for b in out:
        for p, lst in out[b].items():
            lst.sort()
            for a, c in zip(lst, lst[1:]):
                a[1] = c[0]
            lst[-1][1] = max(lst[-1][1] + TAIL_S, lst[-1][0] + MIN_S)
            out[b][p] = [(round(a * FPS), round(c * FPS), t) for a, c, t in lst]
    fps = all_banks()
    for b in out:
        same = [n for n, f in fps.items() if f == fps[b] and n != b]
        assert not same, "bank %d looks like %s in memory" % (b, same)
    return out


if __name__ == "__main__":
    import sys
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    cs = cards()
    for b in sorted(cs):
        for p in sorted(cs[b]):
            for c in cs[b][p]:
                print("%04d p%02d %4d-%4d %s" % (b, p, c[0], c[1], c[2]))
    print(sum(len(v) for b in cs.values() for v in b.values()), "cards in", len(cs), "banks")
