"""DuckStation: power-on, leave the title alone until the opening movie plays, window screenshots every 0.5 s from
95 s to 125 s (the movie's credit), to check the movie credit hooks (tools/moviecredit.py) outside Redux.

    python -X utf8 -I tools/ds_movie.py DISC.cue OUTDIR
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ds_gdb


def main():
    disc, out = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    with ds_gdb.Session(disc=disc) as g:
        g.cont(95)
        for k in range(60):
            g.shot(os.path.join(out, "m%02d.png" % k))
            g.cont(0.5)
        print("done", flush=True)


if __name__ == "__main__":
    main()
