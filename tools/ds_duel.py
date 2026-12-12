"""DuckStation: power-on into a Duel (same presses as tools/redux/plans/boottitle.lua + bvoice.lua), then stop at
each battle voice subtitle start (breakpoint on BS_S, tools/voicesubs.py) and take window pictures shortly after,
to check the battle voice hooks outside Redux. Timed by wall clock (60 frames = 1 s).

    python -X utf8 -I tools/ds_duel.py DISC.cue OUTDIR BS_S_HEX [STOPS]
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ds_gdb


def plan():
    t = 2480                                     # the title screen (frames from power-on)
    ev = [(2200, "start"), (t + 10, "start"), (t + 360, "down"), (t + 480, "circle")]
    ev += [(t + 700 + i * 120, "circle") for i in range(13)]
    return ev, t + 2150                          # then the stage intro (its first voice at about t + 2196)


def main():
    disc, out, bs = sys.argv[1], sys.argv[2], int(sys.argv[3], 16)
    stops = int(sys.argv[4]) if len(sys.argv) > 4 else 3
    os.makedirs(out, exist_ok=True)
    now = 0
    ev, intro = plan()
    with ds_gdb.Session(disc=disc) as g:
        for f, key in ev:
            if f > now:
                g.cont((f - now) / 60)
                now = f
            g.pad(key)
            now += 8
        if intro > now:
            g.cont((intro - now) / 60)
        g.shot(os.path.join(out, "intro.png"))
        g.bp(bs)
        for k in range(stops):
            r = g.cont(40)
            print("stop %d:" % k, ds_gdb.fmt(r) if r else "none (40 s)", flush=True)
            if not r:
                break
            g.unbp(bs)
            for j in range(3):
                g.cont(0.25)
                g.shot(os.path.join(out, "v%d_%d.png" % (k, j)))
            if k == 1:                           # into the fight: press attack buttons for the shouts
                for i in range(30):
                    g.pad("square")
                    g.cont(0.3)
            g.bp(bs)
        g.unbp(bs)
        print("done", flush=True)


if __name__ == "__main__":
    main()
