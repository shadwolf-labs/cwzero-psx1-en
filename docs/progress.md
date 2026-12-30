# Progress

## 2026-12-09 - Start: read the other projects, first survey
Finished:
- Read the docs of Yamato PSX, Macross VF-X, Gatchaman PS1 (and Harlock PS2's glossary); set up this project the
  same way (CLAUDE.md, NOTES.md, docs/, REVIEW_LOG.md); copied tools from Macross VF-X; tools/paths.py for this disc.
- Extracted the disc (work/disc): main program, one 75 MB archive, 390 MB XA audio (8 channels), opening movie.
- Played to the first battle in PCSX-Redux (captures/boot, story1-3, battle1; save states there).
- Found: battle dialogue is plain Shift-JIS in the archive (rewritable as in Yamato); menus, prologue and story
  select are uncompressed pictures (redrawable as in Macross VF-X); story cutscenes are voice only, no text
  (need voice subtitles as in Macross VF-X); opening movie has Japanese staff credits burned in.
Learned: no file names anywhere; the game reads by sector number. The archive's table is not found yet.
Next: find the archive's file table (log CD reads in Redux); rebuild-identical disc; measure all Shift-JIS text;
survey the XA channels (voice vs music) and transcribe.

## 2026-12-09 - User decisions recorded
- Names: official English spellings, else romanization. Battle Analyzer in ALL CAPS. No git until finished;
  repo https://github.com/shadwolf-labs/cwzero-psx1-en. Recorded in docs/PLAN.md, CLAUDE.md, docs/GLOSSARY.md.
- On hold: the user asked not to start the project work yet. Next step when they say go: find the archive's
  file table (log CD reads in Redux).

## 2026-12-10/11 - Working unattended: disc rebuilding, English battle text, voice script, voice subtitles
Finished:
- Found the archive's file table and the XA track table in the main program (tools/cwzfs.py, tools/xatracks.py);
  disc builder tools/build_cwz.py (identical rebuild checked; files may grow, everything after moves and the
  tables follow; a disc with everything moved 112 sectors played the same in Redux).
- English battle text box: font hook (two letters per Japanese cell, Yamato's font), English speaker labels, all
  31 battle lines translated (script/en/battle.json; 11 shortened to fit). Test disc test_t1 played from power-on
  to the first battle: English box shown in Redux AND DuckStation (screenshots captures/t1/battle1,
  captures/ds_t1b/text*.png).
- Voice script: all 177 XA tracks transcribed (3 Whisper models merged), songs and noise dropped, duplicate tracks
  grouped: 708 different lines in 127 scenes, all translated (first draft) in script/en/voices.tsv.
- Voice subtitle engine (tools/voicesubs.py, tools/subfont.py): timed from the voice's own disc position, drawn
  as rectangles on top of every frame (no video memory needed), black box at the bottom. Test disc test_t2.
Learned: video memory is completely used in cutscenes (no room for a subtitle picture); the pool's bottom ~90 KB
is unused; the XA player's disc position gives exact subtitle timing. Details in NOTES.md.
Didn't work: static search for unused code (unreliable); screenshots at fixed times in DuckStation missed the
text box (fixed by stopping where the box fetches a letter).
For the user to decide (see also docs/GLOSSARY.md "to check"):
- Names: Battlizer, Sylviana, Heavy Grenader, Cutter Venus, Great Technologia, Black City (惑星黒い都), Helmatia /
  Helmazaria, Machiners, Rurbais.
- The voice translation is a first draft from speech recognition: needs review (scene by scene, as usual).
- Subtitle look (font, box, position) - see the review screenshots.

## 2026-12-11 (later) - Unattended: subtitles checked, title credit, English menus and pictures, gallery text
Finished (current test disc: test_t8; older test discs deleted after t5/t6 were confirmed):
- Voice subtitles confirmed in both emulators: Redux (prologue, the 480-line story scenes e.g. "Warrius Zero,
  coming in.") and DuckStation (whole run power-on -> first battle, captures/ds_t5).
- "Translation by shadwolf-labs" on the title screen, under the copyright line (tools/titlecredit.py; painted into
  the title background, so it also shows at the end of the prologue). Redux screenshots captures/t3title.
- English word pictures (same sizes and places; checked in Redux screenshots):
  title menu (Space Saga / Duel / Design Archive / Options), prologue scroll, options + key config
  (tools/titlepics.py); story select ("Wheel of Fate", names, OK/Back) (tools/selpics.py); Design Archive menu,
  headers, OK/Back (tools/wordpics.py); battle item labels (Key Item, Life Up, Stage Map, SP Stock, Sub Weapon:
  built, not yet seen on screen).
- Design Archive captions and all memory card messages in English (tools/galtext.py, script/en/gallery.tsv),
  shown with our font: "No.02 / Warrius Zero / Final design" (captures/t8gal).
- The prologue narration is no longer subtitled: the scroll itself is English now (logged in DECISIONS.md).
Learned: Redux runs from power-on are not repeatable to the frame (menu timing varies); save states and short plans
from them are (tools/redux/plans/tostate, skipstate, options, keycfg, storysel, gallery2). Word pictures are small
4-bit TIMs in "TIL" containers (tools/tilsheet.py makes a contact sheet of any file).
Not yet seen on screen (built blind, to check): story select planet/round list (file 980 #19/#20, used when a save
has progress), battle item labels, memory card messages, gallery pages other than Warrius Zero.
Next: battle words picture "始め!/決着/勝利/負け" (file 57 #0: how the game cuts it up is still unknown), unlock
messages (file 56), opening movie staff credits (English on a black box), Duel mode screens, then the spreadsheet.
For the user to decide: names still marked "to check" (Re Sylviana, Heavy Grenader, Cutter Venus, Pre-Force, Das
Gramas, Black City...); menu wording (Space Saga / Duel / Design Archive / Story Viewer / Early Designs); title
credit look (a little dimmer than the copyright line).

## 2026-12-11 (evening) - Unattended: Duel screens, unlock messages, battle words, opening movie credit
Finished (current test disc: test_t11; t6-t10 deleted once t11 was confirmed):
- Duel mode in English: "Choose a Warrior", names, OK/Back, VS screen "1st ROUND" (tools/duelpics.py, files 981 and
  983-1038). Checked in Redux (captures/t9duel); the fight starts normally.
- Unlock messages (file 56, tools/unlocktext.py) and the battle words FIGHT!/FINISH/WIN/LOSE (file 57): built, not
  yet seen on screen.
- Opening movie staff credit: "Original Story, Concept Design, Supervision / Leiji Matsumoto" on black boxes over
  the Japanese card (tools/moviecredit.py: written into the movie picture just before it is shown, timed by the
  movie's own frame numbers so it can't drift at any CD speed). Checked in Redux (captures/t11mov) and DuckStation
  (captures/ds_t11mov, tools/ds_movie.py): the boxes appear with the Japanese card and go when it goes; no Japanese
  shows round the edges.
- The script spreadsheet script/CWZ_script.xlsx (tools/export_script.py; rerun after any text change): sheets
  Voices (699 lines), Battle text (31), Design Archive (134), Unlock (21), Pictures (107 English labels; the
  Japanese is in the pictures themselves).
- The Duel fight start shows no word picture (checked in Redux, captures/t8duel3), so FIGHT!/FINISH/WIN/LOSE only
  appear at the end of a round or in Space Saga: still to see.
Learned: counting picture strips was wrong (the player skips/repeats frames, so the box stayed too long); the frame
number in each movie frame's header is reliable. The resident code block is now 52 KB ($800D6000-$800E3000).
Didn't work: first box position was measured on stars, not letters; re-measured against a frame without text.
Next: see the screens built blind (unlock messages, battle words, planet list, item labels, memory card messages),
which need play to reach (winning rounds, unlocking, a save with progress); then the review of the voice
translation, scene by scene.
For the user to decide: as before (names "to check", menu wording, title credit look), plus the movie credit
wording and look (captures/t11mov/m18.png).

## 2026-12-11 (night) - User: names, menu wording; coverage audit
- User: names fine, check online sources; menu wording fine. Online: anime English cast has "Heavy Grenadier",
  "Battlizer", "Sylviana"; the game's staff credits "Le Silviana". Changed Heavy Grenader -> Heavy Grenadier and
  Re Sylviana -> Le Sylviana everywhere. Test disc test_t12 (t11 deleted): checked in Redux - story select, Duel VS
  screen "Le Sylviana", opening movie credit (captures/t12sel, t12duel, t12mov).
- Coverage, honestly: all 177 XA tracks were transcribed; 126 voiced tracks (+ repeats) are subtitled; the other 38
  are music/songs/noise judged by speech recognition only (it heard nothing or its usual music phantoms), not by
  listening. NOT yet surveyed: the 90 sound banks (VAB) in the archive - in-battle voice shouts and the announcer
  (the game credits a "Battle Announcer") are likely there; the movie's sound beyond the song. Pictures: 2,207
  plain TIMs + TIL containers found by scan; ~630 archive files of unknown format not yet checked for compressed
  pictures; 3D stage textures hold Japanese signs (e.g. the Gun Frontier buildings).
Next: the audit above (sound banks, music tracks, unknown files, stage textures), then fix what it finds.

## 2026-12-12 - Unattended: audit continued; in-game messages and stage signs in English
Finished (current test disc: test_t15; t12-t14 deleted):
- Audit of all pictures done (docs/AUDIT.md): compressed packs, plain pictures and now all 392 stage textures.
- In-game message sheet in English (tools/msgsheet.py, script/en/msgsheet.json): pause menu, quit question,
  YES/NO, screen-position help, item pickups, "Continue?". The game cuts the sheet into pieces with tables in the
  main program; each English phrase sits inside its piece. Checked in Redux in a Duel (captures/t15pause,
  t15pos): pause menu, quit question and screen-position help all show the English. Pickup messages not yet seen.
- Stage signs (tools/signs.py, script/en/signs.json): bar sign "CHEAPEST BAR / IN SPACE" (seen in Redux in the
  Gun Frontier intro, captures/t15pause/intro2.png), "MIRAGE", oden stall "O DE N", cup-ramen "CUP / RAMEN"
  (built and previewed, not yet seen in game).
- Includes the wanted posters from t14 (not yet seen on screen).
Learned: stage textures have no palette of their own, but their colour numbers run dark to light, so the old letters
can be painted over with wood from the same column and new letters drawn in. The message sheet has a copy in each
stage file (8 files; the Gun Frontier one, 911, was first missed - found by searching for the sheet as shown in VRAM).
Not checked in DuckStation: these are picture changes only (no new drawing code).
Next: battle voice subtitles (the in-fight shouts and announcer live in the sound banks; need the play call found),
see the story chapter banner, posters and pickups in play, then the scene-by-scene review.
For the user to decide: staff-name readings marked as guesses (docs/AUDIT.md); drawn sound effects; the small
single-kanji 酒 signs (left as decor).

## 2026-12-12 (later) - Unattended: battle voice subtitles
Finished (current test disc: test_t17; t15 and t16 deleted):
- Battle voices now have subtitles: each warrior's fight shouts and intro lines, Helmatia's and Tochiro's story-
  stage lines and the Great Master's speech (script/en/battlevoices.tsv, 77 cards; spreadsheet sheet "Battle
  voices"). How: the game's "play sound number N" routine now also tells our subtitle code which clip started
  (NOTES.md "Battle voices").
- Checked in a Duel (Zero vs Le Sylviana, Gun Frontier): Redux (captures/t17bv: intro lines "I'll beat you to a
  pulp!", "This is how I fight!", and Zero's "There!" during his special attack) and DuckStation
  (captures/ds_t17duel: both intro lines).
- The cutscene subtitles share the drawing code: checked they still show (Redux, story opening, captures/t17story2).
Learned: the warrior voices are in the sound banks, 4 per warrior; the announcer speaks English. Redux write
breakpoints do not fire here (exec breakpoints do).
Not yet seen on screen: the other warriors' lines and the story-stage clips (same code, other banks).
Next: see the screens built blind (chapter banners, posters, pickups, MIRAGE/oden/ramen, story-stage voices) in
play; then the scene-by-scene review of the voice translation.
For the user to decide / check by ear: the battle-voice lines marked [CHECK] in script/en/battlevoices.tsv (best
guesses where the speech models disagree), plus the earlier list (staff-name readings, drawn sound effects,
single-kanji 酒 signs).

## 2026-12-12 - User: sound effects and 酒 signs
- User: drawn sound effects stay as art; the big 酒 lantern becomes "SAKE" (done, script/en/signs.json; preview
  checked; test_t18 boots to the title in Redux; t17 deleted). Not yet seen on screen in play. Found that ボク
  (file 525) is a drawn sound effect, not a sign.
Next: as before - see the screens built blind in play, then the scene-by-scene review.

## 2026-12-12 - User: release 1.0
- User played test_t18 and said to publish as 1.0.
- Found before release: t18 still had "Heavy Grenader" in 3 cutscene subtitles (the voice table had not been
  regenerated after the name change). Fixed: tools/release.py now regenerates it. Release disc = test_t19, checked
  in Redux (title, story opening subtitles, Duel voice subtitles: captures/t19, t19story, t19bv).
- Disc matches Redump (libretro-database DAT). Patch: work/release/Cosmowarrior Zero (Japan) [English 1.0].xdelta
  (18.8 MB), checked by applying it in Python and with the real Delta Patcher (result identical to test_t19).
- Git: script/full/ (with Japanese, not in git) + script/en/ English-only copies (tools/strip_script.py); a build
  from the English-only files gives the identical disc. README with screenshots; repo
  github.com/shadwolf-labs/cwzero-psx1-en, release v1.0.
Next: fixes from player reports; the [CHECK] battle lines by ear.

## 2026-12-29 - 1.0.1: subtitles on an original PlayStation (user: good; released 2026-12-29)
- Same fault as a player reported for Macross VF-X 1.0 (black bar, letters missing). Cause and fix: NOTES.md "GPU packet size".
  Changed: tools/voicesubs.py. On the disc: 1 disc sector (265, the program); everything else is byte-identical to 1.0.
- Checked: the old and new drawing code give the same rectangles for 701 texts in both screen widths, and nothing is dropped.
- Played in Beetle PSX changed to lose overflowing words as a console does (story scenes: 160 screens): 1.0 lost 6.4 million
  words and 64 screens differed; 1.0.1 lost none and every screen is identical to 1.0 in a normal emulator.
- Not checked: a real console; PCSX-Redux with 1.0.1.
- New: test_101/ (disc), work/release/Cosmowarrior.Zero.Japan.English.1.0.1.xdelta.
- User tried test_101 in DuckStation: good.
