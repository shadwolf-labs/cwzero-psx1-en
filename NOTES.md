# Cosmowarrior Zero (PS1, Japan, SLPM-86484) - technical notes

Taito 1999/2000 (title screen: "(C) TAITO CORP. 1999,2000", (C) Leiji Matsumoto). Findings from the first survey
(2026-12-09); everything here was checked on the disc or in PCSX-Redux unless marked "guess".

## The dump (read-only, never modified)
- `Cosmowarrior Zero (Japan).bin/.cue`: one MODE2/2352 data track, 579,737,424 bytes (246,487 sectors).
  MD5 adbc77f70364e8fbeb768d03476744a0. To check against Redump before release.

## Disc files (tools/disc.py extract -> work/disc)
| File | LBA | Size | What |
|---|---|---|---|
| SYSTEM.CNF | 23 | 69 | BOOT = SLPM_864.84 |
| SLPM_864.84 | 24 | 480 KB | main program, loads at $80010000 |
| CDROMINF.BIN | 264 | 75.2 MB | one big archive: program overlays + pictures + data, no file names |
| CDXAINF8.XA | 36969 | 390 MB in the directory (447 MB extracted) | XA audio, 8 interleaved channels, 37.8 kHz stereo (coding 0x01) |
| OPG.STR | 227337 | 38.9 MB | opening movie (Japanese staff credits burned into the picture) |

- The game reads by sector number. **Archive table** (2026-12-11): SLPM RAM $80076284 (file offset 0x66A84),
  1118 entries (u16 start sector, u16 sector count), absolute sectors, contiguous from 264 to 36969; entry 1118 =
  (36969, 0) end marker. Loader $80043630(file, dest; dest 0 = malloc). tools/cwzfs.py lists/extracts
  (work/files/NNNN.bin, work/files.txt, work/files_summary.txt).
- **XA table**: SLPM RAM $800773FC, 177 entries of 8 bytes: u32 absolute sector, u16 interleaved length, 0x10,
  channel. Track play routine around $800431A8 (number -> table -> CdIntToPos $800710D8 -> SeekL, filter).
  tools/xatracks.py -> work/audio/tracks/tNNN.wav (168.5 min in all; 37.8 kHz stereo).
- OPG.STR is found by name (an overlay calls CdSearchFile on the directory: CdIntToPos(16..24, 264, 36969, 227337)).
- **Disc builder** tools/build_cwz.py: rebuild with nothing changed = identical (MD5 checked). If files grow, the
  archive, XA and movie move later and all tables/directory follow. Tested 2026-12-11 (test_move, +112 sectors):
  movie plays, story cutscene voices ask for the shifted sectors at the same frames, screens identical (Redux).
- Memory map: program $80010000-$80087800, zeroed variables $80087668-$800AEC80, mode overlays loaded at fixed
  addresses $800AF000.. (e.g. files 0/5/6 at $800AF000, stage files at $800BE000), memory pool (InitHeap, 3 calls)
  $800D6000 + $129800 up to the 2 KB stack below $80200000. $800AEC80-$800AF000 unused (896 bytes).
- The XA file is ~23,700 sectors per channel = roughly 2.8 hours of audio in total (voice and/or music: to survey).

## Text
- Very little on-screen text (tools/textscan.py strict scan -> work/text_strict.txt): battle lines in stage
  overlays 34-46 (40-ish lines), system messages (file 8 "ここで武器は使えません", 38/46 key-item messages),
  unlock messages (file 56), gallery captions (file 6, ~7000 characters), speaker labels in SLPM. The story is voice.
- Stage overlay = text first, then code; file 40 loads at $800BE000 and its text pointers are words inside it
  ($800C0DE8..: pointers to $800BE0A4, $800BE084, $800BE044), some texts reached by lui/addiu instead.
- **Battle dialogue is plain Shift-JIS inside CDROMINF.BIN**, in program overlay sections. Example: archive offset
  0xD28A6 "クッ！この危険地帯を通らなければならないのか・・・・", loaded to RAM $800BE0A6 during the first battle.
  Each line: 2 ASCII digits (speaker/face code, e.g. "03", "05", "00") then text, 0-terminated, 2-byte aligned.
- The Battle Analyzer speaks in katakana (コノ先ニエネルギー反応アリ！...), as in Yamato.
- Speaker labels ("ハーロック：", "シルビアーナ：", "エメラルダス：", "グレネーダー：", "バトライザー：", "ゼロ：") are in
  the main program at SLPM 0x68B98-.
- Gallery (設定大資料集) captions and names are plain Shift-JIS in CDROMINF.BIN around 0x5A800-0x5BA00.
- Full scan: work/sjis_cdrom.txt (sjisscan --min 3). Volume looks modest (~10K characters); to measure exactly.
- Font: the BIOS kanji font (16x15). Text box walker $80025044 (state at $80078218: +0 pointer, +6 column,
  +7 line): 2 bytes per character, 0x0A = new line (1 byte), auto wrap after 16 characters, 2 lines a page, then
  waits for a button and clears. draw_char $80024D5C(ptr, ., x, y) -> libgpu Krom2RawAdd $800634C8 -> 16x15
  1-bit glyph (2 bytes a row) -> 4-bit LoadImage into a VRAM canvas (x=$3C0.., y=$D0 speaker / $E0, $F0 lines).
  Speaker label: table of pointers $80078414 indexed by speaker number. Other font users: gallery overlay (file 6)
  calls $800634C8; $8002F53C calls the BIOS stub $8005D918 directly.
- **English font** (tools/exepatch.py, 2026-12-11): hooks on $800634C8 and $8005D918; codes below $8000 = two ASCII
  letters drawn from the Yamato 8x15 font (tools/font8.py) -> 32 letters a line. The code + font (1.7 KB) run at
  $800D6000 (with the voice subtitles the reserved block is 46 KB, the pool starts at $800E1800); appended to the
  program file and copied there by INIT at start. Checked on a booted test disc in Redux and DuckStation
  (2026-12-11, test_t1): "Zero: / Tch! So I have to cross this danger zone..." typed out letter by letter. Checked in Redux on the battle1 state (block at a test address): "Tch! So I have to get through..."
  drawn correctly. Rule: a line must have an even number of letters before 0x0A; a full 32-letter line wraps by
  itself (no 0x0A after it).

## Pictures with text
- tools/timscan.py: 2,207 plain TIM pictures in CDROMINF.BIN (work/tims/sheet_*.png).
- Title menu (大宇宙叙事詩 / 大決闘 / 設定大資料集 / オプション), the scrolling prologue text, option/config words
  and the story-select screen (運命の輪の選択, character names) are pictures. Their pixel rows are stored
  uncompressed in CDROMINF.BIN (prologue strip rows at ~0x3419914-0x345E4AC, menu at ~0x345F690-0x34651F0), so they
  can be redrawn in place as in Macross VF-X.

## Game flow (Redux --bios us, captures/boot, story1-3, battle1)
- Boot: Sony, PlayStation, Taito logo, title ("Press START button").
- Idle on title: scrolling Japanese prologue on a galaxy picture, then OPG.STR (credits "原作 総設定 監修 松本零士" ...).
- Title menu: 大宇宙叙事詩 (story mode) / 大決闘 (versus battle) / 設定大資料集 (art gallery) / オプション.
  Confirm = CIRCLE.
- Story mode: 運命の輪の選択 (choose a character, first = ウォーリアス・ゼロ), "Now Loading...", an in-engine intro
  (space, Moon, Earth), then cutscenes of full-screen anime pictures with voices and NO text on screen, then a
  3D battle with a scroll-shaped text box at the bottom for dialogue ("ゼロ：クッ！この...").
- Save states: captures/story2/story2_end.sstate (cutscenes), captures/battle1/battle1.sstate (first battle).

## Memory and video memory (2026-12-11, 78 RAM + 78 VRAM dumps: tools/redux/plans/survey2.lua, surveyb.lua)
- Program $80010000-$80087800; variables (zeroed by the program's start) $80087668-$800AEC80; overlays at fixed
  addresses ($800AF000, $800BB800, $800BE000, $800BE800); memory pool InitHeap($800D6000, $129800) at 3 places
  ($8002E11C, $8002E584, $80043E7C), allocated from the top down; stack 2 KB under $80200000.
- The pool's bottom: never written above its 32-byte header up to $800EC6D8 (~90 KB) in all dumps (story scenes and
  the first battle). Our block takes $800D6000-$800E1800.
- Video memory: all of it in use during cutscenes (512x480 interlaced picture at 0,0 with black letterbox bars,
  textures everywhere else); in battle (320x240, two buffers at y 0 and 256) also nearly full. No free spot
  for a subtitle picture -> subtitles drawn as rectangles.
- Frame counter (libetc VSync count): $80080C84. libgpu copies: DRAWENV $80080D24, DISPENV $80080D80 (+4 width,
  +6 height: 512 x 480 in cutscenes, 320 x 240 in battle).
- Controller: Sony libpad, PadInitDirect($80088C18, $80088C3A) at $80042DBC; per-port routine $800428DC(port) reads
  the buffer (status, type, 2 button bytes, 0 = pressed). tools/ds_gdb.py writes buttons there to drive
  DuckStation (tools/ds_chain.py = the Redux chain story1 -> story2 -> battle1).

## Drawing (2026-12-11)
- Every frame: PutDrawEnv (packet $800ABE5C) then DrawOTag ($80060978) with one of two fixed display lists (reverse
  ordering tables, 2048 entries): heads $8008AF7C / $8008D3EC, entry 0 = head - $1FFC ($80088F80 / $8008B3F0).
  Same lists in cutscenes and battle. ClearOTagR ($80060870) links entry 0 to libgpu's end packet $80080DD4
  (-> $80080DC0, the terminator). DrawSync = $80060384.

## Voice playback and voice subtitles (2026-12-11)
- XA player: xa_play(track) $800430E0 (negative track = loop); a per-frame state machine. Variables at gp ($80087544)
  +$22C state (10 = playing), +$230 track (signed half), +$234 disc position (CdlGetlocP each frame while playing),
  +$238 start sector, +$23C end sector. XA table $800773FC (177 x 8 bytes: LBA, length, $10, channel); 8 channels
  interleaved, so a track advances 150 sectors a second (checked: 375-376 sectors per 150 frames).
- tools/voicesubs.py: hook `j SUBDRAW` on DrawOTag. While state = 10 and the track has cards, the card due at
  (position - start) sectors is drawn: black box + letters as GPU rectangles (cmd $60), chained in packets of up to
  84, linked in front of the end packet (walk from entry 0), so on top of everything. Rebuilt (after DrawSync)
  only when the card or the screen mode changes. Wide font on 512-wide screens, y doubled on 480-line screens.
- Data: script/en/voices.tsv (one copy per scene) -> tools/voicetable.py -> work/build/voices_all.tsv (all 140
  voiced tracks, 789 cards) -> byte-pair packed (654 texts, 31.9 KB -> 18.5 KB).
- Speech recognition: work/audio/merge3.tsv (3 Whisper models), cleaned list work/audio/voice_ja.tsv. Duplicate
  tracks (same scene for several routes): t013=t014, t049=t053=t061, t050=t064=t065, t058=t088,
  t089=t090=t091, t107=t109=t111=t115, t114=t122, t140=t141. Songs: t002 (theme), t001 after 94 s.

## Opening movie (OPG.STR, file 5 player, 2026-12-11)
Sony's standard player, overlay $800AF000: 24-bit MDEC, 320x240, 15 fps, 16-px strips. The strip callback ends with
`jal LoadImage` at $800B03CC (a0 = RECT, x in 16-bit units, 24 per strip; a1 = pixels, 48 bytes a row). The frame
fetch calls StGetNext $800B23A0 at $800B08B4; header+8 = frame number (1 = first). The movie start calls $800B1560
at $800AFEC8. Only credit card: frames 47-133 (top line x 31-172 y 41-56; name x 131-296 y 157-207). The player
drops/repeats frames, so time by the header's frame number, not by counting strips. tools/moviecredit.py.

## In-game message sheet and stage textures (2026-12-12)
- Message sheet: raw 4-bit picture (TIL entry without palette, flags 2) at VRAM (448,0) 64x248 units (256x248 px),
  identical in stage files 881 891 901 911 924 934 944 954. Palettes in VRAM: (448,254) normal, (448,252)
  highlighted (red), (448,255) pickup rows. Index 0 clear, 1 outline, 2..7 grey ramp (12-px rows); 2..15 grey ramp
  (16-px pickup rows).
- Pieces cut by tables in SLPM, 12-byte records (u, v, w-1, h-1, tpage u16, clut u16, ...):
  $8007BF54.. pickups (16-px rows: ライフUP大/小 at u 0/168 v 0, digits u 88+8n, SPストック v16, 設定原画No. u112 v16,
  取得! u208 v16, サブウェポン v32, キーアイテムNo. u112 v32); $8007D3DC.. pause/quit/position (12-px rows from v 48:
  GAME OVER, ゲームを終了して/タイトル画面に戻ります/よろしいですか? u120 w136, はい v72 / いいえ v84 w120, PAUSE u120 v84,
  ゲーム再開/画面位置調整/ゲーム終了 u168 v96/108/120 w80, help lines u0 v96/108/120 w168). ゲームを続けますか? (u0 v60) is
  in no table found (perhaps unused).
- Stage textures: raw 4-bit TIL entries (flags 2) in the stage files 238-767, palettes loaded separately; their
  colour numbers run dark to light, so index = brightness for redrawing (tools/signs.py). Gun Frontier town = 318.

## Battle voices (sound chip samples, 2026-12-12)
- The game's sound-effect routines: se_play(n) $80044108 and se_play_pan(n, l, r) $80044234 (all calls from
  $800399E0). Sound table $8007AA08, 4 bytes per number (0x257 numbers): bank slot, program, volume, voice
  (negative: libsnd SsUtKeyOn $800693A8, else SsUtKeyOnV $80069858 on that voice; note 60, tone 0). Slot table
  $80088DB8, 8 bytes: VAB id (-1 = empty), address of the bank header (VH) in RAM. Key-on bits $800A9F98 are
  set by $8006B5xx and sent by the sound timer tick $8006A120 (SpuSetKey $8006EA48).
- Fights: slot 11 = player 1's warrior bank (full set, 10 programs), 12 = player 2's (subset, 7 programs), 13/14
  = the intro line of player 1 / 2. Warrior banks in files 174-236, 4 per warrior (full, subset, intro A, intro
  B): Zero 174, Harlock 182, Tochiro 190, Helmatia 198, Sylviana 206, Grenadier 214, Battlizer 222, Emeraldas 230.
  Sound numbers 0x1B8 + 0x13 * warrior. Other voice banks: 142 (Helmatia, story), 160 (Tochiro's stage), 162
  (the Great Master), 172 (announcer, English). Program = sample number in all of them.
- Subtitles (tools/battlesubs.py + tools/voicesubs.py): the first instruction of both routines becomes
  `j SEHOOKn` (the second, sll a0,a0,2, runs in the delay slot); BVSTART finds the bank by its header (size word
  +12 and ts|vs word +20 compared with our list) and the program's cards, and stores them with the VSync count
  ($80080C84). The DrawOTag hook shows them when no XA card is due. Checked in Redux (captures/t17bv) and
  DuckStation (captures/ds_t17duel, tools/ds_duel.py).
- Redux write breakpoints (kind "Write") never fired in this setup; exec breakpoints on the store instructions work.

## GPU packet size (1.0.1, 2026-12-29)
- A display-list packet may hold at most 16 words, the GPU's command buffer. While the GPU is busy (our black box) a real
  console loses the words beyond it; PCSX-Redux and DuckStation forgive this. 1.0 packed up to 252 words (84 rectangles)
  into one packet, so on an original PlayStation much of the text could be missing. EMIT now closes a packet after 15 words
  (5 rectangles). That needs one more word per 5 rectangles; EMIT silently drops letters when the packet space is full, so
  check the busiest text after any change.
