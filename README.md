# Cosmowarrior Zero (PlayStation) — English Translation

An English fan translation of *Cosmowarrior Zero* (コスモウォーリアー零, Taito, 2000, SLPM-86484) for the Sony
PlayStation, by **shadwolf-labs**.

**Also known as:** Cosmo Warrior Zero (Captain Harlock series, Leiji Matsumoto). **Platform:** PlayStation (PS1 / PSX).

**Current version: 1.0.1** (29 December 2026). Download it from [Releases](../../releases/latest).

## Screenshots

![The title screen](screenshots/title.png)
![The title menu](screenshots/title_menu.png)

![Story mode: choosing a warrior](screenshots/story_select.png)
![The story opening, subtitled](screenshots/story_subtitles.png)

![Duel: a warrior's opening line, subtitled](screenshots/duel_intro.png)
![A battle shout, subtitled](screenshots/battle_voice.png)

![The pause menu](screenshots/pause_menu.png)
![A stage sign redrawn in English](screenshots/bar_sign.png)

![The Design Archive](screenshots/design_archive.png)

## Translated

- English subtitles for all the spoken story scenes (the original game shows no text for them), for the warriors'
  shouts and lines during fights, and for the Great Master's speech; songs are not subtitled
- The battle text box (including the Battle Analyzer, in capitals), the opening prologue, the title menu and
  options, story select, Duel mode screens, item and pause messages, unlock messages, battle words
- The Design Archive: menus, picture captions and name bars, and the memory card messages
- Story chapter banners, the ending staff roll, the opening movie's credit card, wanted posters and shop signs
  in the 3D stages
- A credit line on the title screen

Names use their official English spellings where they exist (the anime's English releases), then our own
romanization.

## Patching

The patch is for the Redump dump `Cosmowarrior Zero (Japan).bin` (one track). Apply
`Cosmowarrior.Zero.Japan.English.1.0.1.xdelta` to the `.bin` with
[Delta Patcher](https://github.com/marco-calautti/DeltaPatcher) or xdelta3. Keep the patched file's name as it was
(or edit the `.cue` to match), next to the original `.cue`. The patch refuses a file that is not the right dump.
Tested with Delta Patcher.

Checksums before patching (Redump):

| File | Size | CRC32 | MD5 | SHA-1 |
|---|---|---|---|---|
| Cosmowarrior Zero (Japan).bin | 579,737,424 | 9CFF4EF7 | adbc77f70364e8fbeb768d03476744a0 | 8a9b4a9fab2f674c0e618cb5f38516d8cf5b8e5b |

After patching (English 1.0.1):

| File | Size | CRC32 | MD5 | SHA-1 |
|---|---|---|---|---|
| Cosmowarrior Zero (Japan).bin | 579,812,688 | FE4BA26A | 41bfdc6eda1842f02c29d79833e7ec74 | 076392e6d365323f879a503b1d1884afe3143878 |

The patched game is meant to run on a real PlayStation; it was tested in PCSX-Redux and DuckStation.

## Known limitations

- The voices were transcribed with speech recognition and checked against each other; a few short battle shouts
  were hard to make out and their English is our best reading. Wordless shouts, and lines already spoken in
  English (the fight announcer), have no subtitles.
- Drawn sound effects in the art and a few tiny one-character labels in the 3D stages are left as they are.
- Some staff-roll name readings are our best guesses.

Reports are welcome in [Issues](../../issues).

## Building from source

The tools in [`tools/`](tools/) rebuild the translation from your own copy of the game (Python 3, Pillow, numpy).
No game data is included in this repository. Put the Redump `.bin`/`.cue` in the project folder, extract the disc
with `python tools/disc.py extract "Cosmowarrior Zero (Japan).bin" work/disc` and its archive with
`python -X utf8 tools/cwzfs.py extract`, then `python -X utf8 tools/build.py NAME` writes `test_NAME/`, and
`python -X utf8 tools/release.py VERSION` makes the patch. The English script is in [`script/en/`](script/en/)
(the Japanese column is left empty: it is the game's own text). [`NOTES.md`](NOTES.md) describes the game's
formats and the techniques used.

## Credits

Translation and hacking: shadwolf-labs.
Fonts: Cabin Condensed (SIL Open Font License, `tools/fonts/LICENSE_CABIN_OFL.txt`), Roboto (Apache License 2.0,
`tools/fonts/LICENSE_ROBOTO.txt`) and DejaVu (`tools/fonts/LICENSE_DEJAVU`).
*Cosmowarrior Zero* © Taito Corp. 1999, 2000 / © Leiji Matsumoto. This is an unofficial fan project, not
affiliated with the rights holders. Please own the original game.

## Version history

- **1.0.1** (2026-12-29): fixes story-scene and battle voice subtitles that could show only a black
  box with missing text on an original PlayStation. Apply this patch to the original Japanese disc, not to a disc
  already patched with 1.0.
- **1.0** (2026-12-12): first release.
