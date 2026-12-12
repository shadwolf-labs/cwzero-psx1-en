# Plan

Each phase ends with something you can see in the emulator (a test disc plus jumps or save states). Test discs are
always new copies; the original .bin/.cue are never changed. Method copied from Macross VF-X (pictures + voice
subtitles) and Yamato PSX (Shift-JIS text rewrite, Battle Analyzer, staff credits).

## Phases
1. **Survey + tooling** (survey started 2026-12-09): find the archive's file table; rebuilt disc identical to the
   original; first English picture and first English battle line on screen.
2. **Script dump**: every Shift-JIS line (battle dialogue, gallery, menus) with where it is used; every picture with
   Japanese cut into lines; voice (CDXAINF8.XA, 8 channels) and opening movie transcribed with three Whisper models
   and merged, as in Macross VF-X. All into script/CWZ_script.xlsx; translation brief; glossary.
3. **Text in English**: battle dialogue box and speaker labels (font check: BIOS kanji font or own font; longer
   English lines need room: text moved, pointers fixed, as in Yamato), gallery captions, menus.
4. **Picture text**: title menu, prologue scroll, story select, options/config, memory card, anything else found.
5. **Jumps for review** (test discs only): each story chapter and battle opens from a list.
6. **Voice subtitles**: story cutscenes (pictures with voice, no text) and in-battle voices, drawn by the game
   while the voice plays (hook on the XA player, as in Macross VF-X).
7. **Opening movie**: speech subtitles if any; Japanese staff credits in English on a black box.
8. **Title credit** "Translation by shadwolf-labs"; memory-card save name.
9. **Whole-game checks**: memory, CD speed, real-hardware rules, play-through of every character's story.
10. **Release**: disc checked against Redump, xdelta patch, README with title-screen screenshots, v1.0 - when you
    say the game is done.

## Decisions made by the user
1. Names: official English spellings where they exist (as Macross VF-X), otherwise our romanization (2026-12-09).
2. Battle Analyzer's katakana lines in ALL CAPS, as in Yamato (2026-12-09).
3. No git until the translation is finished; then init, commit and push to the release repository (2026-12-09).
4. Release repository: https://github.com/shadwolf-labs/cwzero-psx1-en (2026-12-09; publish only when told).
