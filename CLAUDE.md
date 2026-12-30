# Cosmowarrior Zero PSX translation - project guide

English fan translation of the Japanese PlayStation game *Cosmowarrior Zero* (コスモウォーリアー零, Taito 1999/2000,
SLPM-86484). Translation only, not a port: it stays a PlayStation game, released as an xdelta patch. Done the same
way as the finished projects `..\Macross VFX1\` (closest model: picture text + voice subtitles, newest tools),
`..\Yamato PSX\` (Leiji Matsumoto, Battle Analyzer lines, Shift-JIS text rewrite, staff credits on a black box) and
`..\Gatchaman\PS1\`. Do NOT modify those projects; copy what we need.

## The user
- Not a programmer. Plain English, no jargon unless explained. Short reports; say clearly what you need from them.
- Decisions: give the options, what each means for the game, and a recommendation with reasons.
- Never claim something works without proof: check in the emulator (screenshots, recordings, memory checks),
  say how it was checked, and what is confirmed vs assumed. Check new drawing hooks in DuckStation too, not only
  PCSX-Redux.
- Ask before deleting or discarding anything, except: once a new test disc is confirmed good, delete the older
  test discs (test_*/) it replaces.

## Ground rules
- Never modify the original .bin/.cue (in this folder). Every test disc is a new copy.
- Only translation-related changes to the game (no gameplay changes, no added features).
- GPU packets we make (display list, DrawOTag): never more than 16 words each, or a real console loses the rest (black
  box without letters, 1.0). Our emulators do not show this fault.
- Must work on a real PlayStation and at different CD speeds: no emulator-only tricks; respect timing and memory
  limits.
- Names: official English spellings where they exist, else our romanization (user, 2026-12-09). One name per
  thing everywhere, listed in docs/GLOSSARY.md; ask the user before settling an unclear one.
- Battle Analyzer's katakana lines in ALL CAPS, as in Yamato (user, 2026-12-09).
- "Translation by shadwolf-labs" on the title screen.
- Subtitle all voiced speech (cutscenes, battle voices, movies), not song lyrics, no title card for theme songs.
  If our text overlaps the game's own text, put a black box behind ours rather than moving it. Staff credits
  burned into the opening movie: English on a black box, as in Yamato.
- Whole script in script/CWZ_script.xlsx (Japanese, English, where it's used) - not in git (holds game text).
- Git: NOT used until the translation is finished (user, 2026-12-09); then init, commit and push as user
  shadwolf-labs, email 344594856+shadwolf-labs@users.noreply.github.com. Disc files and anything extracted from
  them (work/, captures/, test discs, states) stay out of git.
- Release: xdelta patch against the Redump .bin, public repo github.com/shadwolf-labs/cwzero-psx1-en, README
  with title-screen screenshots, v1.0 - only when the user says the game is done.
- Reviews: at most two scenes at a time; a whole group's pending changes reviewed together; jumps or save states
  (test builds only) for each scene; cutscenes first, then gameplay; log feedback in REVIEW_LOG.md.

## Every task
- At the end of every task, update docs/progress.md (finished, learned, didn't work, next step) without being asked.
- Working unattended: don't stop to ask. Take the option most consistent with docs/PLAN.md and the user's
  decisions, log it in docs/DECISIONS.md with how to reverse it, note anything only the user can decide in
  docs/progress.md, and move on.

## Folder layout
- `NOTES.md` - technical findings (formats, addresses, how things work). Read first.
- `docs/PLAN.md` phases and decisions; `docs/GLOSSARY.md`; `docs/progress.md`; `docs/DECISIONS.md`; `REVIEW_LOG.md`.
- `tools/` - our tools (Python 3 + Lua), copied from Macross VFX1 and adapted. `tools/paths.py`: emulators etc.
  (shared from ..\Space Griffon\tools\ext) and the disc. `tools/disc.py` extract, `tools/redux.py` +
  `tools/redux/` scripted PCSX-Redux runs, `tools/timscan.py` picture survey, `tools/sjisscan.py` text search.
  Copied tools may still hold VF-X addresses: check before use.
- Not in git: `work/disc` (all disc files), `work/tims`, `work/audio`, `captures/` (screenshots, dumps, states),
  test discs.
- Run Python as `python -X utf8 -I tools/X.py`; tools that use Pillow/openpyxl run without -I. Redux needs
  `--bios us` (JP BIOS hangs in Redux).

## Release patches: keep the game's own data out (rule from the user, 2026-12-24)
**Why:** the old `tools/vcdiff.py` / `tools/release.py` only recognised unchanged data at the same offset or in whole
2048-byte sectors. When a file inside a packed archive changes size, everything after it shifts by a few bytes, nothing
lines up any more, and the patch carries the rest of the archive. Battle Orchestra's patch was 212 MB for 4.6 MB of
real changes. That hands out the game's original data, so it must not be released.

- **Make every release patch with `tools/smallpatch.py`** (Python 3 + numpy; its header explains it), not with the old
  matching in vcdiff.py / release.py. If release.py is used for the README and checksums, make it call smallpatch.py.
  `python -X utf8 tools/smallpatch.py make ORIGINAL TRANSLATED PATCH`
- **It needs the xdelta3 program to make the smallest patch** (on the PATH, or `xdelta3.exe` next to smallpatch.py). Without
  it the built-in search is used: also correct, but on some discs far bigger (Yamato PS2 game 1: one file 53 MB instead
  of 4 MB). Version 3.0.11 (github.com/jmacd/xdelta-gpl) was put in tools/ on 2026-12-24 with the user's OK. Never commit
  xdelta3.exe to the repo (it is listed in .git/info/exclude).
- It rebuilds the disc from the patch, compares it, and lists which disc files the new bytes are in. **Read that list.**
  Release only if it says YES, there is no WARNING, and the size makes sense for what was translated.
- **Never re-encode a movie** or put movie data in a patch. English over a movie is drawn by the game while the original
  movie plays; the movie files stay byte-identical. If that isn't possible, stop and ask the user.
- If a patch is much bigger than the text and pictures that changed, find out why before releasing. (Repacking an
  archive: keep every unchanged file's packed bytes exactly as they were.)
- Also apply the finished patch once with Delta Patcher to a copy of the original image and compare the checksum.
- If this game's patch is in `Downloads\claude\Small patches\` (`plan.json` or `plan2.json`): the file on GitHub was replaced on 2026-12-24 with
  a small one of the same name and version (the translated disc and its checksums did not change). The bigger patch
  in this game's own release folder is out of date: don't upload it.
- READMEs on GitHub were edited directly on 2026-12-24 (an "Also known as" line): `git pull` before the next push.
