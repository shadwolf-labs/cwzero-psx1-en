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
