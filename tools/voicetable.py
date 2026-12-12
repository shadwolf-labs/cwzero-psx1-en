"""Voice subtitle table: script/en/voices.tsv (our translation, one copy per scene) expanded to every XA track.

Several scenes are stored more than once on the disc (one copy per story route). DUPES maps a translated track to
its copies; for each copy, every line takes the timing of the copy's own Whisper line (work/audio/voice_ja.tsv)
with the most similar Japanese text, shifted by the same amount (copies start at slightly different times).

    python -X utf8 -I tools/voicetable.py        -> work/build/voices_all.tsv, and a coverage report
"""
import collections
import difflib
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scriptpath

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DUPES = {"t013": ["t014"], "t049": ["t053", "t061"], "t050": ["t064", "t065"], "t058": ["t088"],
         "t089": ["t090", "t091"], "t107": ["t109", "t111", "t115"], "t114": ["t122"], "t140": ["t141"]}


def norm(s):
    return re.sub(r"[\s、。!?！？…・.,ー~〜]", "", s)


def load(path):
    rows = []
    for ln in open(path, encoding="utf8"):
        if ln.startswith("#") or not ln.strip():
            continue
        rows.append(ln.rstrip("\n").split("\t"))
    return rows


def main():
    tr = collections.defaultdict(list)
    for t, s, e, ja, en in load(scriptpath.path("voices.tsv")):
        tr[t].append((float(s), float(e), ja, en))
    asr = collections.defaultdict(list)
    for t, s, e, ag, tag, ja in load(os.path.join(ROOT, "work", "audio", "voice_ja.tsv")):
        asr[t].append((float(s), float(e), ja))
    out = {t: sorted(v) for t, v in tr.items()}
    for master, copies in DUPES.items():
        for c in copies:
            lines = []
            for s, e, ja, en in out[master]:
                # the master's own Whisper line for this text, and the copy's best match
                best = max(asr[c], key=lambda r: difflib.SequenceMatcher(None, norm(r[2]), norm(ja)).ratio())
                mine = max(asr[master], key=lambda r: difflib.SequenceMatcher(None, norm(r[2]), norm(ja)).ratio())
                d = best[0] - mine[0]
                lines.append((round(s + d, 2), round(e + d, 2), ja, en))
            out[c] = lines
    path = os.path.join(ROOT, "work", "build", "voices_all.tsv")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf8") as f:
        for t in sorted(out):
            for s, e, ja, en in out[t]:
                f.write(f"{t}\t{s:.2f}\t{e:.2f}\t{ja}\t{en}\n")
    import shutil
    os.makedirs(os.path.join(ROOT, "script", "full"), exist_ok=True)
    shutil.copyfile(path, os.path.join(ROOT, "script", "full", "voices_all.tsv"))   # strip_script -> script/en
    spoken = sorted(set(asr))
    missing = [t for t in spoken if t not in out]
    print(len(out), "tracks,", sum(len(v) for v in out.values()), "lines ->", path)
    print("tracks with recognized speech but no subtitles:", " ".join(missing))
    long = [(t, en) for t, v in out.items() for s, e, ja, en in v
            if any(len(p) > 52 for p in en.split(" / "))]
    print("lines over 52 letters:", len(long))
    for t, en in long:
        print(" ", t, en)


if __name__ == "__main__":
    main()
