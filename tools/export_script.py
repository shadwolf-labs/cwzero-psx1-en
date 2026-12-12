"""Write script/CWZ_script.xlsx (not in git: holds the game's Japanese text), from our text files in script/en.
  python -X utf8 tools/export_script.py          (needs openpyxl)

Sheets:
- Voices: subtitles of voiced speech (script/full/ or script/en/voices.tsv): track, times, Japanese, English; commented-out lines
  (not shown, e.g. the prologue narration) marked "not shown".
- Battle voices: voice clips in the sound banks (script/full/ or script/en/battlevoices.tsv): bank, clip, speaker, Japanese,
  English; clips without words or already in English marked "not shown".
- Battle text: the in-battle text box (script/full/ or script/en/battle.json): file:offset, speaker, Japanese (read from the disc
  files), English.
- Design Archive: captions and memory card messages (script/full/ or script/en/gallery.tsv).
- Unlock: unlock messages (script/full/ or script/en/unlock.tsv).
- Pictures: word pictures redrawn in English (script/full/ or script/en/*pics*.json): file, picture, English. The Japanese is in the
  picture itself (see the screenshots), so it is not repeated here.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import battletext
import scriptpath
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EN = os.path.join(ROOT, "script", "en")
OUT = os.path.join(ROOT, "script", "CWZ_script.xlsx")
SPEAKERS = {"00": "Harlock", "01": "Tochiro", "02": "Sylviana", "03": "Zero", "04": "Grenadier", "05": "Emeraldas",
            "06": "Battle Analyzer", "07": "Kunoichi", "08": "(system)", "09": "(system)"}
PICS = [("titlepics.json", "982", "Title: prologue scroll, menu, options"),
        ("selpics.json", "980", "Story select"),
        ("duelpics.json", "981, 983-1038", "Duel select and VS screens"),
        ("pics_1046.json", "1046", "Design Archive menu"),
        ("pics_0057.json", "57", "Battle: item labels, fight words"),
        ("msgsheet.json", "881 891 901 911 924 934 944 954", "In-game messages: pickups, pause, quit, screen position"),
        ("signs.json", "318, 546", "Stage signs (3D textures)")]


def flat(v):
    """English strings of a picture entry: a string, a list of strings, or sign jobs {lines: [...]}."""
    if isinstance(v, dict):
        return [" / ".join(v["lines"])] if "lines" in v else [str(x) for x in v.values()]
    if isinstance(v, list):
        return [t for x in v for t in flat(x)]
    return [v]


def lzpics_rows():
    """script/en/lzpics.json (compressed pictures): banners, Design Archive bars, staff roll, posters."""
    d = json.load(open(os.path.join(EN, "lzpics.json"), encoding="utf8"))
    for k, t in d.get("banners", {}).get("text", {}).items():
        yield "768-879", "Story chapter banners", k, t
    g = d.get("gallery", {})
    for i, t in enumerate(g.get("names", []), 1):
        yield str(1046 + i), "Design Archive picture bars", "picture %d" % i, t
    for k, t in g.get("tags", {}).items():
        yield "1047-1116", "Design Archive picture bars", "tag " + k, t.replace("\n", " ")
    for k, t in d.get("staff", {}).items():
        if not k.startswith("_"):
            yield "1117", "Ending staff roll", k, " / ".join(flat(t))
    for k, t in d.get("posters", {}).items():
        if not k.startswith("_"):
            yield k.split("_")[0], "Wanted posters", k, " / ".join(str(x[0]) for x in t)


def sheet(wb, title, head, widths):
    ws = wb.create_sheet(title)
    ws.append(head)
    for c, w in zip("ABCDEFGH", widths):
        ws.column_dimensions[c].width = w
    for cell in ws[1]:
        cell.font = Font(bold=True)
        cell.fill = PatternFill("solid", fgColor="DDDDDD")
    ws.freeze_panes = "A2"
    return ws


def wrap(ws):
    for row in ws.iter_rows(min_row=2):
        for cell in row:
            cell.alignment = Alignment(wrap_text=True, vertical="top")


def tsv(name):
    for ln in open(scriptpath.path(name), encoding="utf8"):
        if ln.strip() and not ln.startswith("#"):
            yield ln.rstrip("\n").split("\t")


def main():
    wb = Workbook()
    wb.remove(wb.active)

    ws = sheet(wb, "Voices", ["Track", "Start", "End", "Japanese", "English", "Note"], [7, 7, 7, 60, 60, 12])
    for ln in open(scriptpath.path("voices.tsv"), encoding="utf8"):
        note = ""
        if ln.startswith("#"):
            body = ln[1:].strip()
            if not body.startswith("t") or body.count("\t") < 4:
                continue
            ln, note = body, "not shown"
        f = ln.rstrip("\n").split("\t")
        if len(f) < 5:
            continue
        ws.append([f[0], float(f[1]), float(f[2]), f[3], f[4].replace(" / ", "\n"), note])
    wrap(ws)

    ws = sheet(wb, "Battle voices", ["Bank", "Clip", "Start", "End", "Speaker", "Japanese", "English", "Note"],
               [10, 5, 6, 6, 20, 50, 50, 30])
    who = ""
    for ln in open(scriptpath.path("battlevoices.tsv"), encoding="utf8"):
        if ln.startswith("# ") and not ln.startswith("# bank") and "(" in ln or ln.startswith("# Announcer"):
            who = ln[2:].split("(")[0].split(",")[0].strip()
            if ln.startswith("# Announcer"):
                ws.append(["0172", "1-4", "", "", "Announcer", "", "", ln[2:].strip()])
            continue
        if ln.startswith("#") or not ln.strip():
            continue
        f = ln.rstrip("\n").split("\t") + [""] * 6
        en, note = f[5], ""
        if "[" in en:
            en, note = en.split("[", 1)[0].strip(), "[" + en.split("[", 1)[1]
        ws.append([f[0], int(f[1]), f[2], f[3], who, f[4], en.replace(" / ", "\n"),
                   (note + ("" if en else " not shown")).strip()])
    wrap(ws)

    ws = sheet(wb, "Battle text", ["File:offset", "Speaker", "Japanese", "English"], [12, 16, 60, 60])
    en = json.load(open(os.path.join(EN, "battle.json"), encoding="utf8"))
    ja = {}
    for k in en:
        if k.startswith("_"):
            continue
        n, off = k.split(":")
        n = int(n)
        if n not in ja:
            ja[n] = {o: t for o, z, t in battletext.slots(n)}
        t = ja[n].get(int(off, 16), b"")
        ws.append([k, SPEAKERS.get(t[:2].decode("ascii", "replace"), ""), t[2:].decode("cp932", "replace"),
                   en[k].replace("|", "\n")])
    wrap(ws)

    ws = sheet(wb, "Design Archive", ["Offset", "Japanese", "English"], [8, 50, 50])
    for f in tsv("gallery.tsv"):
        f += [""] * (3 - len(f))
        ws.append([f[0], f[1].replace("\\n", "\n"), f[2].replace("\\n", "\n").strip()])
    wrap(ws)

    ws = sheet(wb, "Unlock", ["Offset", "Japanese", "English"], [8, 40, 40])
    for f in tsv("unlock.tsv"):
        ws.append(f[:3])
    wrap(ws)

    ws = sheet(wb, "Pictures", ["File", "Screen", "Picture", "English"], [14, 34, 14, 60])
    for name, files, screen in PICS:
        for k, v in json.load(open(os.path.join(EN, name), encoding="utf8")).items():
            if k.startswith("_"):
                continue
            ts = flat(v)
            for i, t in enumerate(ts):
                ws.append([files, screen, k if len(ts) == 1 else "%s.%d" % (k, i), t])
    for row in lzpics_rows():
        ws.append(list(row))
    wrap(ws)
    wb.save(OUT)
    print(OUT, ", ".join("%s %d" % (w.title, w.max_row - 1) for w in wb.worksheets))


if __name__ == "__main__":
    main()
