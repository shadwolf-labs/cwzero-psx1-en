# Coverage audit (2026-12-11/12): every voice and every picture with Japanese text

## Audio
| Source | What | Status |
|---|---|---|
| XA tracks (177, CDXAINF8.XA) | story/cutscene voices, music | 126 voiced tracks + repeats subtitled. 38 left out: songs (t002, t001 from 94 s), t040 (prologue narration, scroll is English), 36 music tracks: CONFIRMED no speech by a second pass with the vocals separated out (faster-whisper mdx_kim2 + voice detection, work/audio/music_voc: only the usual phantom phrases). |
| Sound banks (90 VAB: files 58-237, header file + body file) | sound effects AND battle voices | DONE: spoken clips subtitled (tools/battlesubs.py, script/en/battlevoices.tsv; 77 cards). Heard by two speech models (Whisper large-v3: work/audio/vab_asr, repeated in vab_asr_v3 with the same result; large-v2: vab_asr_v2); the rest are sound effects (the models only "heard" their usual phantom phrases). |
| OPG.STR sound | theme song | no speech found (song only); not subtitled (rule: no lyrics) |

Spoken lines in sound banks (all in script/en/battlevoices.tsv, with the warrior names):
- 174-236: each warrior's fight shouts and intro lines (4 banks each). Subtitled; wordless shouts not shown.
- 142 (Helmatia), 160 (Tochiro's stage), 162 (the Great Master's speech, 4 long lines): subtitled.
- 172: the announcer, in English (Ready / Go / You win / You lose): not subtitled.
Seen on screen: the Duel intro lines and Zero's "There!" (Redux and DuckStation). Not yet seen: the story-stage
clips (142, 160, 162) - same code, other banks.

## Pictures
Plain TIMs (2,207, tools/timscan.py) were surveyed before. NEW: compressed picture packs (LZSS, tools/lzpics.py,
182 packs in files 768-879 and 1047-1117, 1,050 pictures; contact sheets work/lzpics/sheets). All looked at.
Japanese text found:
| Pictures | What | Plan |
|---|---|---|
| 320x80 scroll banners, 18 copies (e.g. 0775_04, 0782_02, 0785_04, 0792_02, 0833_04) | story chapter titles: 惑星ヘビーメルダー, 惑星エルアラメイン, 球状星団サルマタケ, 惑星大テクノロジア, 惑星黒い都, 地球 | DONE (tools/lzredraw.py), seen: to check in story mode |
| 1047-1116 (70, 512x480 16-bit) | Design Archive pictures: green name bar (number, 初期設定案 tag, name, "◀L ◎戻る R▶") | DONE; seen in Redux (captures/t13gal3) |
| 1117_00-11, 1117_12 | ending staff roll (roles and names, Japanese) + "スタッフ" under the logo | DONE (not seen on screen: needs the ending) |
| 0800_01, 0844_07 (also small in 0800_02, 0844_06, 0844_12) | wanted posters: 宇宙海賊 エメラルダス / ハーロック, 生死を問わず, reward | DONE (big copies; tools/lzredraw.py posters), not yet seen on screen; the tiny copies are left (unreadable at that size) |
| 0825_13, 0825_14; 525 picture 1 | sound effects drawn in the art: ボキ, ドッシャ (saloon brawl cutscene), ボク (stage texture) | left as art (user OK 2026-12-12) |
| 318 pictures 10 + 43 (Gun Frontier town) | bar sign 宇宙一番格安酒場 (big and small copy) | DONE "CHEAPEST BAR / IN SPACE" (tools/signs.py); seen in Redux (captures/t15pause/intro2.png) |
| 318 picture 25 | sign 蜃氣樓 | DONE "MIRAGE"; not yet seen on screen |
| 546 pictures 9, 15 | oden stall panels お/で/ん | DONE "O"/"DE"/"N"; not yet seen on screen |
| 546 picture 5 | cup-ramen prop カップラーメン (lid and side) | DONE "CUP / RAMEN"; not yet seen on screen |
| 546 picture 9 | 酒 lantern by the oden stall | DONE "SAKE" (user OK 2026-12-12); not yet seen on screen |
| 546 picture 17; 525 picture 1 | tiny 酒 copy, tiny 美酒 bottle label | left: unreadable size (user OK 2026-12-12) |
| 281 picture 19 | "町 Town" sign (already bilingual) | left |
| message sheet at VRAM (448,0) in stage files 881 891 901 911 924 934 944 954 | item pickups (ライフUP, SPストック+1, 設定原画No.取得!, サブウェポン+3, キーアイテムNo.), pause menu, quit question, はい/いいえ, screen-position help, ゲームを続けますか? | DONE (tools/msgsheet.py); pause menu, quit question, YES/NO and screen-position help seen in Redux (captures/t15pause, t15pos); pickups not yet seen |

How the stage textures were surveyed: all 392 raw 4-bit textures (x >= 320 in VRAM) in the stage files 238-767
were put on contact sheets (work/stagetex/tex_00..08.png) and looked at; the list above is everything with
Japanese.

### Staff roll names: readings to check (best guesses)
藤田允 Makoto Fujita, 安河内寿男 Toshio Yasukouchi, 大谷諭司 Satoshi Otani, 角田織枝 Orie Tsunoda, ラララ〜流人
Lalala~Ryujin, 西尾公伯 Kimitaka Nishio, 松本丈寛 Takehiro Matsumoto, 吉野満純 Masumi Yoshino, 菅綾香 Ayaka Suga,
森出剛 Tsuyoshi Moride, 馬場貴和 Takakazu Baba, 田中唯己朗 Ikiro Tanaka, 香宗我部恭信 Yasunobu Kosokabe, 遠野ピロシキ
Piroshiki Tono, つっちぃ Tsucchii. Voice cast and well-known staff (Morikawa, Yamadera, Yajima, Genda, Katsuki,
Tatsuta, Geki Katsumata, Katsumi Itabashi) are certain.

### Battle voices: how they play
See NOTES.md "Battle voices".
