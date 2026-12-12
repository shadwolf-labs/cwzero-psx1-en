"""Build an English test disc: python -X utf8 tools/build.py NAME  -> test_NAME/CWZ_NAME.cue  (Pillow: no -I)

Main program: tools/exepatch.py (English font, voice subtitles from tools/voicetable.py + tools/voicesubs.py)
+ English speaker names (tools/battletext.py labels).
Archive: battle text box lines (tools/battletext.py, script/en/battle.json); title credit and title/prologue/options
word pictures (tools/titlecredit.py, tools/titlepics.py, file 982);
story select word pictures (tools/selpics.py, file 980); gallery and battle screen
word pictures (tools/wordpics.py, files 1046, 57); gallery captions + memory card messages
(tools/galtext.py, file 6); unlock messages (tools/unlocktext.py, file 56);
Duel select + VS screens (tools/duelpics.py, files 981, 983-1038); opening movie credit hooks
(tools/moviecredit.py, file 5).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths
import battletext
import build_cwz
import exepatch
import titlecredit
import titlepics
import selpics
import wordpics
import galtext
import unlocktext
import duelpics
import moviecredit
import lzredraw
import msgsheet
import signs


def build(name, log=print):
    slpm = open(os.path.join(paths.DISCDIR, "SLPM_864.84"), "rb").read()
    slpm = battletext.labels(slpm)
    labels = {}
    slpm = exepatch.patch(slpm, labels)
    files = battletext.files(log)
    files[titlecredit.FILE] = titlepics.apply(titlecredit.file982())
    files[selpics.FILE] = selpics.apply(open(os.path.join(selpics.ROOT, "work", "files", "%04d.bin" % selpics.FILE), "rb").read())
    files[galtext.FILE] = galtext.apply(open(os.path.join(selpics.ROOT, "work", "files", "%04d.bin" % galtext.FILE), "rb").read())
    files[unlocktext.FILE] = unlocktext.apply(open(os.path.join(selpics.ROOT, "work", "files", "%04d.bin" % unlocktext.FILE), "rb").read())
    files[moviecredit.FILE] = moviecredit.patch_overlay(
        open(os.path.join(selpics.ROOT, "work", "files", "%04d.bin" % moviecredit.FILE), "rb").read(), labels)
    for n in duelpics.FILES:
        files[n] = duelpics.apply(n, open(os.path.join(selpics.ROOT, "work", "files", "%04d.bin" % n), "rb").read())
    for n in lzredraw.files():
        files[n] = lzredraw.apply(n, open(os.path.join(selpics.ROOT, "work", "files", "%04d.bin" % n), "rb").read())
    for n in msgsheet.FILES:
        files[n] = msgsheet.apply(n, open(os.path.join(selpics.ROOT, "work", "files", "%04d.bin" % n), "rb").read())
    for n in signs.files():
        files[n] = signs.apply(n, open(os.path.join(selpics.ROOT, "work", "files", "%04d.bin" % n), "rb").read())
    for n in wordpics.FILES:
        files[n] = wordpics.apply(n, open(os.path.join(selpics.ROOT, "work", "files", "%04d.bin" % n), "rb").read())
    return build_cwz.build(name, slpm, files, log=log)


if __name__ == "__main__":
    build(sys.argv[1])
