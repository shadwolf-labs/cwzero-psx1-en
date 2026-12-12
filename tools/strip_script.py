"""English-only copies for git: script/full/*.tsv (with the game's Japanese) -> script/en/*.tsv with the Japanese
column emptied. Run before committing (tools/release.py runs it).

    python -X utf8 -I tools/strip_script.py
"""
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JA_COLUMN = {"voices.tsv": 3, "battlevoices.tsv": 4, "gallery.tsv": 1, "unlock.tsv": 1, "voices_all.tsv": 3}
JA = re.compile(r"[　-ヿ一-鿿＀-￯]")


def main():
    for name, col in JA_COLUMN.items():
        src = os.path.join(ROOT, "script", "full", name)
        if not os.path.exists(src):
            continue
        out = ["# English-only copy of script/full/%s (the Japanese column is left empty: it is the game's text)\n" % name]
        for ln in open(src, encoding="utf8"):
            if not ln.startswith("#") and ln.strip():
                f = ln.rstrip("\n").split("\t")
                if len(f) > col:
                    f[col] = ""
                f = [JA.sub("?", x) for x in f]       # e.g. what was heard, in [CHECK ...] notes
                ln = "\t".join(f) + "\n"
            elif JA.search(ln):
                ln = JA.sub("?", ln)
            out.append(ln)
        text = "".join(out)
        assert not JA.search(text), name
        open(os.path.join(ROOT, "script", "en", name), "w", encoding="utf8", newline="\n").write(text)
        print("script/en/" + name)


if __name__ == "__main__":
    main()
