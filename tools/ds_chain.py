"""Play a disc in DuckStation from power-on to the first battle with the same presses as tools/chain.sh (Redux plans
story1 -> story2 -> battle1), timed by wall clock (60 frames = 1 s), with window screenshots along the way.

    python -X utf8 -I tools/ds_chain.py DISC.cue OUTDIR
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ds_gdb

PAD_FRAMES = 8          # pad() takes 8 frames (4 held + 4 released)


def plan():
    ev = [(1300, "start"), (1400, "circle")] + [(1460 + i * 120, "circle") for i in range(1, 49)]
    s2 = 7310
    ev += [(s2 + 30, "start")] + [(s2 + 50 + i * 100, "circle") for i in range(1, 61)]
    b1 = s2 + 6060
    ev += [(b1 + 50 + i * 100, "circle") for i in range(1, 75)]
    shots = [(f, "shot") for f in range(1200, b1 + 7500, 300)]
    return sorted(ev + shots) + [(b1 + 7500, "text")]


def main():
    disc, out = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    now = 0
    with ds_gdb.Session(disc=disc) as g:
        for f, what in plan():
            if f > now:
                g.cont((f - now) / 60)
                now = f
            if what == "text":     # battle: stop when the text box fetches its first letter, then pictures
                g.bp(0x800634C8)
                r = g.cont(240)
                g.unbp(0x800634C8)
                print("glyph stop", ds_gdb.fmt(r) if r else "none", flush=True)
                for k in range(8):
                    g.cont(0.5)
                    g.shot(os.path.join(out, "text%d.png" % k))
                continue
            if what == "shot":
                g.shot(os.path.join(out, "f%05d.png" % f))
            else:
                g.pad(what)
                now += PAD_FRAMES
            print(f, what, flush=True)
        g.dump(os.path.join(out, "end.ram"))


if __name__ == "__main__":
    main()
