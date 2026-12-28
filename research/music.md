# Song and music production with an AI agent and local open models

Research date: 2026-12-27. Nothing was downloaded, installed or generated for this report, so every quality, speed and VRAM figure comes from the source named beside it, not from this laptop.

Marks: **[S#]** = source in the table. **[local]** = read in the ComfyUI 0.48.0 code or the environment on this laptop. **[inference]** = my conclusion, not stated by a source. **[unverified]** = seen only in a search summary, or claimed by one party and not checked.

## Short answer

- YuE2 can carry the whole song job because it writes an editable score (ABC) before it sings. Claude edits text (lyrics, style, score); YuE2 sings it again.
- YuE2 **cannot repair a few seconds of finished audio**. Every edit of words, notes or style is a new full recording [S1, S3]. Plan around takes, not around patching.
- Two model files are needed: **SheetSage2** (1.39 GB, part of the YuE2 family, needed for covers and very useful as a checker) and **Demucs htdemucs** (84 MB, stems). Neither is in `models.json` today.
- One small library is needed (`demucs`) and one is useful (`matchering`). ffmpeg, librosa and Whisper, all already here, do the rest.
- Own-voice singing is the only real hole. OmniVoice is a speech model; its docs do not mention singing. Add a voice converter only when that is actually wanted.

---

## 1. Sources

32 web sources were opened, plus the local code. S7 and S23 were read only as abstract/introduction. S2, S11 and S24 are large and were read in the parts named.

| # | Title | URL | Date | What it shows | What we take |
|---|---|---|---|---|---|
| S1 | YuE2 README | https://github.com/multimodal-art-projection/YuE | news to 2026-10-06 | Modes full/melody/off, cover and edit flow, benchmark table of 17 systems, licence | Main engine; edits regenerate the whole song; creators may monetise songs |
| S2 | YuE2 technical report (abstract, sections 1-3 and 5.1-5.2, Tables 1-4, appendix A.3) | https://arxiv.org/abs/2609.33757 | 2026-09-27 | Score is followed closely: melody 0.946, chords 0.925, tempo within 8% for 98.7%; edit accuracy; best-of-N rule | Score-first work; how to choose between takes |
| S3 | yue2-music agent skill (SKILL, abc-editing, editing-workflows, generation-and-covers, listening-and-evaluation) | https://github.com/multimodal-art-projection/YuE/tree/main/skills/yue2-music | v1.2.0, 2026-09-25 | Official way for an agent to drive YuE2; exact ABC dialect; what each check proves | Copy its rules; reuse `abc_tools.py` (Apache 2.0, standard library only) |
| S4 | yue2-instrumental skill (Chinese) | same repo, `skills/yue2-music/instrumental/SKILL.md` | 2026-09 | Instrumental = plan a song, move Vocal notes to the Ins voice, render | `score instrumental` verb |
| S5 | YuE2 hardware guide | same repo, `docs/hardware.md` | 2026 | 24 GB is the supported size; an 8 GB RTX 5060 laptop finished two songs in low-VRAM mode with a 6,000-token cap | 12 GB is plausible, length limit not measured |
| S6 | YuE2 issues 172, 183, 193, 208, 210, 258, 261 | https://github.com/multimodal-art-projection/YuE/issues | Sep-Dec 2026 | Voices leak into instrumentals; triplets/swing lost; same seed changes after an update; score-only best-of-N | Section 6 |
| S7 | SheetSage2 paper (abstract) | https://arxiv.org/abs/2610.05336 | 2026-10-04 | One model for melody, chords, key, beat, form; best on 12 of 15 measures | One analyser instead of separate key/chord/melody tools |
| S8 | YuE2 in ComfyUI | https://docs.comfy.org/tutorials/audio/yue2/yue2 | read 2026-12-27 | Native nodes, 25 tokens per second, truncation warnings, cover flow | Settings and truncation check |
| S9 | ACE-Step 1.5 tutorial, by its developer | https://github.com/ACE-Music/ACE-Step-1.5/blob/main/docs/en/Tutorial.md | read 2026-12-27 | Repaint 3-90 s, cover, lego, extract; lyric craft; reference vs source audio | Lyric rules; the fallback if true repainting is needed |
| S10 | ACE Music V1 Flash model card | https://huggingface.co/ACE-Music/ACE-Music-V1-Flash | Dec 2026 | 30 languages including Hindi; writes ABC too; authors claim a small lead over YuE2 | The one credible replacement for YuE2 |
| S11 | Flash results and `acemusic` skill (first parts) | https://github.com/ACE-Music/ACE-Music-V1-Flash | Dec 2026 | At best-of-8, Flash and YuE2 tie (6.744 each) | No quality reason to switch |
| S12 | Demucs README, Windows page, PyPI | https://github.com/adefossez/demucs | v4.1.0, 2026-07-11 | Maintained by its author, lighter dependencies, 4 stems, 9.0 dB; piano stem poor | Stem tool |
| S13 | Kijai MelBandRoFormer node, and Comfy-Org template | https://github.com/kijai/ComfyUI-MelBandRoFormer | weights 2025-08 | 2 stems (vocals, rest); used by an official ComfyUI template; custom node, not core | Upgrade path for cleaner vocals |
| S14 | audio-separator on PyPI | https://pypi.org/project/audio-separator/ | v0.49.2, 2026-12-23 | Many models; heavy, tightly pinned dependencies; excludes Python 3.14.1 only | Not chosen |
| S15 | BS/Mel-RoFormer production guide | https://tomodahinata.com/en/blog/bs-roformer-mel-band-roformer-vocal-separation-guide | 2026-07-23 | RoFormer 9.80 dB vs Demucs 9.00-9.20 dB; slowest and heaviest | Size of the gain from upgrading |
| S16 | Beat This! README and abstract | https://github.com/CPJKU/beat_this | v1.1.0, 2026-04 | Beats and downbeats; small model 8.1 MB, main 78 MB | Backup beat tracker |
| S17 | Matchering README | https://github.com/sergree/matchering | v2.1.0, 2026-12-26 | Matches loudness, tone and width to a reference; a 5-minute mix took 3.2 s on Windows 11 | Reference mastering |
| S18 | Pedalboard README | https://github.com/spotify/pedalboard | v0.9.26, 2026-10-07 | EQ, compressor, reverb, limiter, VST3; Python 3.14 Windows wheel | Only if ffmpeg effects are not enough |
| S19 | Spotify loudness normalization | https://support.spotify.com/us/artists/article/loudness-normalization/ | read 2026-12-27 | -14 LUFS; true peak below -1 dB, or -2 dB if the master is louder than -14 | Master targets |
| S20 | A Record Label on One GPU | https://chsami.com/posts/comfyui-local-ai-music-artists.html | 2026 | Practitioner pipeline; clean vocal stem gives better lip-sync; a YuE2 + H3 video made on an RTX 5060 Ti took days of rendering | Stems before lip-sync; the video is the slow part |
| S21 | Music source separation for lyrics transcription with Whisper | https://arxiv.org/abs/2506.15514 | 2025-06-18 | Even the best open setup gets about 20% word errors on real songs; cutting at vocal pauses reduces invented text | Sung-lyrics check and its limits |
| S22 | SoulX-Singer README | https://github.com/Soul-AILab/SoulX-Singer | 2026-12-25 | Own-voice conversion without training, Apache 2.0, needs Python 3.10; new 4-8 step weights | Candidate for own voice |
| S23 | YingMusic-SVC paper (abstract, intro) | https://arxiv.org/abs/2512.04793 | 2025-12-04 | Harmonies left in the vocal and pitch errors break conversion | Convert a clean lead vocal only |
| S24 | claude-ai-music-skills (README, check-take, mix-engineer, lyric-writer, mastering guide and checklist) | https://github.com/bitwize-music-studio/claude-ai-music-skills | read 2026-12-27 | A working Claude Code album pipeline built around Suno, with gates | Gates, file layout, lyric checks, mix rules |
| S25 | SongEval README | https://github.com/ASLP-lab/SongEval | 2025 | 5 aesthetic scores; pins torch 2.7.0; non-commercial | Not added |
| S26 | SongBench README | https://github.com/Tencent/SongBench | 2026 | 7 quality scores; research licence; built on MuQ | Not added |
| S27 | MiniMax H3 native-audio music video workflow | https://github.com/Shrek3OnVH5/MiniMax-H3-NativeAudio-MusicVideo-Workflow | 2026 | Trim the song to each clip's exact start and length; say "lips closed" when nobody sings | Shot rules |
| S28 | MiniMax H3 model card and licence | https://huggingface.co/MiniMaxAI/MiniMax-H3 | 2026 | 4-15 s clips, 24 fps, 32 kHz audio, at most 3 audio references of 2-15 s; region-limited licence | Clip limits; keep our own master audio |
| S29 | MiniMax music-video-subtitle skill (first part) | https://github.com/MiniMax-AI/MiniMax-H3/tree/main/skills/music-video-subtitle-generator | 2026 | One locked master track; 2-5 s shots on beats; locked lyrics | Shot-list format |
| S30 | Music and Picture Lock | https://www.toolsforfilm.com/blog/music-picture-lock-sync | 2026-02-05 | Frames per beat = fps x 60 / BPM; flag hits more than 2 frames off; 48 kHz/24-bit cue files | Score-to-picture maths and check |
| S31 | Logic Pro film scoring | https://logicpros.net/logic-pro-film-scoring/ | 2026-12-22 | Hard and soft sync points; plan large phrases before local hits | Spotting fields |
| S32 | yue2-cover | https://github.com/Ornn8/yue2-cover | 2026 | Tested rules for re-singing; about 1 render in 4 stopped early; 8.5 GB peak on an RTX 3090 | Early-stop retry; lyric block rules |

Also checked: PyPI records for Python 3.14 Windows wheels, Hugging Face file sizes, and local code (`nodes_yue2.py`, `nodes_audio_encoder.py`, `nodes_minimax_h3.py`, `model_base.py`, `whisper/timing.py`).

### Song generators compared

From S2/S1 (YuE2 authors' own test, 192 prompts). PER = share of sung sounds that were wrong.

| Model | Quality (SongBench) | PER | ComfyUI files | Verdict |
|---|---|---|---|---|
| YuE2, pick 1 of 2 | 6.73 | 8.4% | 3.96 GB int8 | **Keep** |
| YuE2, pick 1 of 8 | 6.96 | 9.8% | same | For the final song |
| ACE Music V1 Flash | not in this test; its authors measure 6.58 vs 6.49 for YuE2 [S10] | 9.5% [S10] | 6.92 GB int8 | Swap candidate |
| LeVo 2 | 6.32 | 26.1% | not checked | No |
| MiniMax Music 3 | 6.28 | 6.3% | 11.9 GB int8 set | No: 3x the size, lower quality |
| HeartMuLa | 6.25 | 10.7% | custom nodes [S20] | No |
| ACE-Step 1.5 | 6.01 | 7.5% | about 6.3 GB with the smallest text model | Only for repaint |
| DiffRhythm 2 | 5.24 | 18.4% | custom node [S20] | No |
| SongBloom | 4.24 | 19.2% | not checked | No |

Each author group ranks its own model well. No independent listening test was found.

### Editing abilities

| Need | YuE2 | Alternative |
|---|---|---|
| Change lyrics | New full take, same score and seed | ACE-Step 1.5 repaint, 3-90 s [S9] |
| Fix one section | New take; splice at a bar line (see comping) | ACE-Step 1.5 repaint |
| Extend | Add bars and lyrics to the score, sing again | ACE-Step 1.5 repaint at the end |
| Cover | SheetSage2, then `melody` mode with chords removed | ACE-Step 1.5 cover |
| Change chords, key, tempo | Edit the ABC. Accuracy: key 90.6, tempo 95.7, melody 84.2, chords 79.5, rhythm 73.4 (of 100) [S2] | none better found |

ACE-Step's repaint is documented for its own program. The native ComfyUI ACE-Step nodes have no repaint input [local], so adding it means more than a file download.

---

## 2. Pipeline

**Rules for every stage**

- One folder per song. Each stage writes new files and never overwrites; the state file records what is approved.
- One GPU job at a time; unload the model before the next one.
- Work in 48 kHz/24-bit WAV or FLAC. MP3 only for previews.
- Automatic checks **flag**; the user's ears **decide**. Several sources insist on this [S3, S24].
- Thresholds below marked (start) are my starting values. Calibrate them on the first five songs.

### 2A. Song with vocals

| # | Stage | Input | Output | Tool | Automatic check | Retry rule | User |
|---|---|---|---|---|---|---|---|
| 1 | Brief | conversation | `song.json` | Claude | Required fields present; language supported | ask one question at a time | **Approve** with stage 3 |
| 2 | Reference (optional) | audio file | `ref/analysis.json`, `ref/score.abc` | SheetSage2 node, librosa, ffmpeg | ABC parses; tempo agrees with librosa at 1x, 0.5x or 2x | rerun once, then Claude fixes the ABC | - |
| 3 | Lyrics | brief | `lyrics.txt` | Claude | `lyrics check` (below) | fix until clean, max 3 passes | **Approve words** |
| 4 | Score | style, lyrics | `score/v01.abc` | `YuE2GenerateABC`, mode `full` | parses; bars add up; sections match lyrics; length within 15% of target (start) | make 4 scores with new seeds, keep the best; this is cheap because no audio is made [S6 #193] | - |
| 5 | Score edit | ABC, change note | `score/v02.abc`, `preview.wav`, `.mid` | Claude, `score` verbs | compare: only the permitted notes changed | repair the smallest span | **Optional**: hear the plain-tone preview |
| 6 | Takes | style, lyrics, ABC | `takes/t01.flac` and json | `YuE2GenerateMusic`, KSampler 32 steps `dpm_2`/`sgm_uniform` (template values [local]), VAE decode | not truncated; not under half the planned length | early stop: new seed, max 3. Truncated: raise `max_duration`; if the budget was reduced, shorten the prompt | - |
| 7 | Take check | takes | `takes/t01.qc.json` | `hear qc` | section 2D | flagged take: new seed. Same line wrong in 3 takes: rewrite the line | - |
| 8 | Choose | 2 takes for a draft, up to 8 for the final | `picked` in state | Claude shortlists 2-3 | rule adapted from S2: drop failures, then best score match, then fewest lyric errors | none good after 8: change style or score, not only the seed | **Approve the take** |
| 9 | Comping (optional) | aligned takes | `comp.wav` | ffmpeg crossfade at bar lines | no click; loudness jump at joins under 1 LU (start) | move the join to the next bar line | hear the joins |
| 10 | Stems | take or comp | `stems/*.wav` | Demucs `htdemucs` | the stems add back up close to the original | try RoFormer for the vocal | - |
| 11 | Mix | stems, `mix.json` | `mix/v01.wav` | ffmpeg filters | no clipping; true peak under -3 dB (start); mono fold-down keeps the vocal | undo the last change | - |
| 12 | Master | mix | `master/v01.wav` | ffmpeg, or Matchering with a reference and then a true-peak limiter | -14 LUFS +/-0.5; true peak at or below -1 dB | peak too high: lower the ceiling to -1.5 dB. Over 3 dB of limiting: return to the mix | **Approve the master** (level-matched A/B against the raw take) |
| 13 | Versions | master chain, stems | `release/` | `mix export` | section 2E | per version | final yes |

**Lyrics and prosody** (S9, S24): 6-10 syllables per line; lines in the same position within 1-2 syllables; stressed syllables on strong beats; an open vowel on long notes; room to breathe; no rhyming a word with itself; the verse must not give away the chorus hook; one main image per song. Spell risky names the way they sound. Keep style words out of the lyrics and use short section tags only.

**Lyric blocks**: one `[Verse]` or `[Chorus]` block per score section, in the same order, with an empty block for instrumental sections. All words in one block drift after the first section [S32].

**Score rules** (S3): two single-note voices, `Vocal` and `Ins`; chords only from the native list (major, m, dim, aug, 7, maj7, m7, dim7, m7b5, sus4, sus2, 6, m6, 7sus4, m(maj7)); no tuplets, repeats, slurs or `w:` lyric lines; one tempo throughout. `score_v01.abc` is never edited in place.

**Style text**: language, voice, genre, BPM, instruments, mood. Example from S8: "English, warm female vocal, contemporary pop, 96 BPM, piano, rounded electric bass, restrained drums, clear diction". The BPM must agree with `Q:` in the score.

**Two kinds of new take** [local + inference]. There are two seeds:
- `YuE2GenerateMusic` seed changes the performance: timing, phrasing, singer.
- `KSampler` seed changes only the final sound of the same performance. Those takes should line up in time, so they are the safe ones to comp. **Not tested.**

Comping across different performance seeds is risky: singer and sound may differ, and tempo is only close to the target, not exact.

**Mix from generated stems**: use stems for balance (level, pan, broad EQ), not surgery, because each stem contains leakage from the others [S24]. If the raw take already sounds right, skip stages 10-11 and master the untouched take: separation always costs some quality.

**Mix start point** [inference; ordinary practice]: vocal high-pass 80 Hz; -2 dB near 300 Hz if muddy; gentle 2-3 dB compression; de-ess only if harsh; bass and kick centred. ffmpeg has all of it: `equalizer`, `acompressor`, `deesser`, `alimiter`, `rubberband` [local].

**Cover**: stage 2 in `melody` mode, correct mistakes, then stage 6 in `melody` mode with chord symbols removed. New words should keep close to the original syllable count [S8]. YuE2 never hears the original singer, only the notes.

**Own voice**: only the user's own recording, with a written consent line in `song.json`. Extract the lead vocal, remove harmonies, convert, put it back over the instrumental. Needs the optional model in section 5.

### 2B. Instrumentals and film scores

| # | Stage | Input | Output | Tool | Check | Retry | User |
|---|---|---|---|---|---|---|---|
| 1 | Spotting | locked video | `cues.json` | Claude + ffmpeg scene cuts | real fps read from the file; video hash saved | hash changed: recheck all later cues | **Approve the cue list** |
| 2 | Tempo plan | hit points | tempo and bars per cue | `film tempo` | each hard hit within 2 frames of a beat [S30] | search BPM near the target, then move the cue start | - |
| 3 | Score | cue brief | `score.abc` | YuE2 plan, then move Vocal notes to Ins | no notes left in Vocal | - | - |
| 4 | Render | score, no words | takes | YuE2, style says "instrumental, no vocals" | **voice-leak check**: Demucs vocal stem level and Whisper words | 3 seeds, then use the Demucs no-vocals mix | **Pick the take** |
| 5 | Fit | take | `cue_M01.wav` | beat detection, small time-stretch (within 3%, start), trim at bars | hard hits within 2 frames | other take, or cut at a different bar | watch against picture |
| 6 | Mix under dialogue | cue, dialogue | film mix | ffmpeg `sidechaincompress` | speech clear; no clipping | thin the music, lower the cue; duck 3 to 4 dB | **Approve** |

- Maths: frames per beat = fps x 60 / BPM. At 24 fps, 120 BPM gives 12 frames and 90 BPM gives 16.
- Separate **hard** hits (exact frame) from **soft** ones (mood turns). Do not force every cut onto a beat [S31].
- YuE2 cannot promise an exact length or exact hits. Exactness comes from choosing, trimming and stretching after generation.
- Textures, drones, risers and impacts: Stable Audio 3 small sfx. If YuE2 fails on ambient music, Stable Audio 3 small **music** (2.27 GB) reuses the text encoder already chosen.

### 2C. Music video and lyric video

| # | Stage | Input | Output | Tool | Check | Retry | User |
|---|---|---|---|---|---|---|---|
| 1 | Timing map | approved master, vocal stem, lyrics | `timing.json` | librosa beats; Whisper alignment of the **known** words | every line timed, in order; beat grid stable | align section by section; small Beat This! model if beats are wrong | - |
| 2 | Shot list | timing, idea | `shots.json` | Claude | covers the song without gaps; each clip 4-15 s to generate; cuts on beats | - | **Approve the storyboard** |
| 3 | Character and first frames | shot list | images | the kit's image model | same face | per shot | **Approve the look** |
| 4 | Clips | frame, trimmed audio | `clips/s01.mp4` | H3 reference-to-video | frame count right; mouth moves only on sung lines | 2 seeds, then turn it into a no-lips shot | spot check |
| 5 | Edit | clips, master | `mv.mp4` | ffmpeg | cuts within 1 frame of the beat; length equals the master within 1 frame | re-trim | - |
| 6 | Words | timing | `lyrics.ass` | own script, burned in by ffmpeg `ass` | text equals the lyrics exactly; inside the safe area | - | **Approve the video** |

- **Always lay the approved 48 kHz master over the final video.** H3 output audio is 32 kHz [S28].
- For lip-sync feed the **vocal stem**, not the full mix; drums make the mouth twitch [S20].
- `Add Guide for MiniMax H3` accepts a soundtrack fixed at a frame, and `MiniMax H3 Reference to Video` accepts audio references [local]. Try the native guide first; the third-party audio-lock node [S27] is probably unnecessary **[inference]**.
- H3 frame counts must be 17k+5 (124 frames = about 5.2 s) [local]. Generate slightly long, then trim.
- Calculate each cut from the song start: `frame = round(seconds x 24)`. Adding clip lengths together makes errors grow.
- Do not cut on every beat. Use downbeats and section changes, faster in choruses.
- Prompts say either "sings the exact supplied vocal" or "lips stay closed" [S27].
- **Lyric video** needs stages 1, 5 and 6 only, over a still or slow background. It is cheap and should be the first video product.

### 2D. Automatic checks

| Check | Method | Flag when |
|---|---|---|
| Truncated or early end | ComfyUI log warnings; length vs plan | any warning; under half the plan |
| Clipping | ffmpeg `astats`, `ebur128=peak=true` | true peak above 0 dB; runs of full-scale samples |
| Silence, dropouts | `silencedetect` | over 1 s inside a section (start) |
| Sung words | Whisper on mix **and** vocal stem; keep the better result per line | a line missing; word errors over 30% (start) |
| Invented words | 10 or more inserted words in a row [S21] | ignore that stretch and listen again |
| Tune and chords | SheetSage2 on the take, compared with our score | melody match under 0.85 (start; the paper's average is 0.95) |
| Tempo | librosa vs `Q:` | more than 8% off |
| Voice in an instrumental | vocal stem level, Whisper words | either found |
| Stereo | left/right correlation, mono fold-down | negative correlation |
| Loudness | `ebur128` | outside target |
| Artefacts | no trustworthy small detector found | Claude marks times; the user listens |

- Whisper is wrong on roughly one word in five on real songs even in the best open setup [S21]. A flag means "listen here", not "bad take".
- Cut the song into pieces of up to 30 s at vocal pauses and switch off previous-text conditioning; this reduces looping and invented text [S21, S32].
- Claude cannot hear. Reports must say "measured" and never "sounds good".

### 2E. Release versions

| Version | How | Note |
|---|---|---|
| Main | approved master, 24-bit WAV + MP3 | -14 LUFS, true peak -1 dB. If deliberately louder, keep the peak under -2 dB [S19] |
| Instrumental | master chain on the no-vocals mix | second choice: re-render the score as an instrumental (different performance) |
| Stems | vocals, drums, bass, other at full length | same start point and length |
| Clean | mute the word in the vocal stem using its timing; or change the word and re-sing | re-singing changes the whole take |
| Loop | cut on downbeats over whole bars, short crossfade | play it 3 times to check the seam |
| Video | master over picture | one frame tolerance |

---

## 3. Data files that let work resume

```
songs/<slug>/
  song.json  lyrics.txt  mix.json  timing.json  shots.json  cues.json
  ref/  score/  takes/  stems/  mix/  master/  release/  clips/
```

Resume rule: every step stores the hash of its inputs. Same hash and the output exists: skip. Changed hash: mark that step **and everything after it** stale; delete nothing.

**song.json** - brief, sections, state
- `id, title, kind` (song | instrumental | score | cover), `language, mood, audience, use`
- `style, bpm, key, meter, length_s, voice, avoid[]`
- `reference: {file, what_to_take}`
- `consent: {voice_owner, statement, date}` (own-voice work only)
- `sections[]: {id, tag, bars, lyric_lines[], energy 1-5, note, start_s, end_s}`
- `score: {current, versions[]: {file, parent, change, invariants, hash}}`
- `approvals: {lyrics, score, take, master, video}: {file, hash, date, words the user used}`
- `stage, next_step`

**takes/tNN.json**
- `id, file, hash, score, lyrics_hash, style`
- `perform_seed, render_seed, mode, temperature, top_p, top_k, steps, sampler`
- `model_file, model_hash, comfyui_version, torch_version`
- `length_s, truncated, seconds_to_make`
- `qc: {lyric_errors, missing_lines[], melody_match, bpm, lufs, true_peak, flags[]: {time_s, what}}`
- `status` (new | failed | shortlisted | picked | rejected), `user_note`

Keep the audio of the picked take and, if practical, its latent. A seed alone does not reproduce a song after an update [S6 #210].

**mix.json**
- `source_take, comp[]: {take, from_bar, to_bar, crossfade_ms}`
- `stems[]: {name, file, gain_db, pan, chain[]: {effect, settings}, automation[]: {time_s, gain_db}}`
- `master: {method, reference, target_lufs, ceiling_db, chain[], measured_lufs, measured_peak}`
- `versions[]: {name, file, hash}`

**timing.json**: `beats[], downbeats[], sections[], lines[]: {text, start, end, words[]: {text, start, end, confidence}}, offset_ms`

**shots.json**: `id, start_s, end_s, start_frame, frames, lyric, sings (yes/no), prompt, refs[], audio_slice, seed, clip, status`

**cues.json**: `picture_hash, fps, cues[]: {id, in, out, purpose, hits[]: {frame, type hard|soft, what}, bpm, take, offset_frames}`

---

## 4. Scripts and verbs

Five small scripts sharing one ComfyUI client. Each verb prints one short JSON result and is safe to run twice.

| Script | Verbs | Uses |
|---|---|---|
| `song.py` | `new`, `status`, `plan` (N scores), `sing` (N takes), `cover`, `pick`, `approve` | YuE2 and SheetSage2 nodes |
| `score.py` | `check`, `compare`, `strip-chords`, `instrumental`, `preview`, `midi` | start from the official `abc_tools.py` and `instrumentalize.py`; no GPU |
| `hear.py` | `lyrics` (check text), `analyse`, `qc`, `align`, `compare` (local A/B page) | librosa, Whisper, SheetSage2, ffmpeg |
| `mix.py` | `stems`, `comp`, `mix`, `master`, `export` | Demucs, ffmpeg, Matchering |
| `picture.py` | `spot`, `tempo`, `shots`, `clips`, `subs`, `cut` | ffmpeg, H3 nodes |

Build order: `song` + `hear qc`, then `mix master/export`, then `score`, then `mix stems`, then `picture subs/cut` (lyric video), then H3 clips, then film scoring.

Implementation notes
- **Alignment needs no new model.** The installed `openai-whisper` has `whisper.timing.find_alignment`, which times words we already know [local]. Run it per section on the vocal stem. One project found sung word times about 0.4 s early [S32], so measure and store an offset. Not tested on this laptop.
- **Score preview needs no soundfont.** A plain numpy tone for melody and chords is enough to judge a tune. MIDI export is a short script because the ABC has only two single-note voices.
- **Beat times**: SheetSage2 works out time-stamped beats internally, but its ComfyUI node returns only ABC text [local]. Use librosa for times and SheetSage2 for key, chords, tune and form.
- The A/B page must match loudness, or the louder version always wins.
- Read the ComfyUI log for the exact texts "reached its token budget before the end token" and "music budget reduced".

---

## 5. Gaps and recommended additions

### Add now

| Gap | Add | Size | VRAM | Source | Why |
|---|---|---|---|---|---|
| Covers; checking tune, key, chords, form | **SheetSage2** `sheetsage2_bf16.safetensors` in `models/audio_encoders` | 1.39 GB | not published; model is small | https://huggingface.co/Comfy-Org/YuE2 | The native cover workflow requires it. Replaces separate key, chord and melody tools. Non-commercial licence (CC BY-NC 4.0) |
| Stems, instrumental, karaoke, lip-sync vocal, voice-leak check | **Demucs 4.1.0**, model `htdemucs` | 84 MB | "more than 2 GB" card [S12] | https://github.com/adefossez/demucs , https://huggingface.co/adefossez/HTDemucs | Official, 4 stems. Its compiled dependencies `sphn` and `lameenc` have Python 3.14 Windows wheels. Install not tested |
| Match a reference master | **matchering 2.1.0** (library) | small, no model | CPU | https://github.com/sergree/matchering | Pure Python, 3.11+. Skippable: ffmpeg alone masters without a reference |

### Add only if a real need appears

| Trigger | Add | Size | VRAM | Source | Caution |
|---|---|---|---|---|---|
| User wants songs in their own voice | **SoulX-Singer-SVC** `model-svc-mf.pt` | 2.80 GB plus helpers (pitch 0.18, dereverb 0.91, lead-vocal split 1.72 GB) | 4.8 GB **[unverified]** | https://huggingface.co/Soul-AILab/SoulX-Singer | Apache 2.0. Needs its own Python 3.10 environment |
| Same, smaller | YingMusic-SVC | 0.73 GB plus helper models | not found | https://huggingface.co/GiantAILab/YingMusic-SVC | CC BY-NC; very low use |
| Demucs vocals not clean enough | MelBandRoFormer fp16 + Kijai node | 456 MB | not found | https://huggingface.co/Kijai/MelBandRoFormer_comfy | Vocals/rest only; needs a custom node |
| Beats wrong in librosa | Beat This! `small0` | 8.1 MB | runs on CPU | https://github.com/CPJKU/beat_this | Pure Python wheel |
| Singing in a language YuE2 does badly, such as Hindi | ACE Music V1 Flash, **instead of** YuE2 | 6.92 GB | from 8 GB [S10] | https://huggingface.co/Comfy-Org/ACE-Music-V1-Flash | Native nodes already present [local]; own licence |
| Must repaint seconds of a finished song | ACE-Step 1.5 turbo | about 6.3 GB | 4.7 GB for the main weights | https://huggingface.co/Comfy-Org/ACE-Step-1.5 | Repaint not exposed in the native nodes |
| YuE2 poor at ambient or loops | Stable Audio 3 small music | 2.27 GB | not checked | https://huggingface.co/Comfy-Org/stable-audio-3 | Text encoder already chosen |
| Studio effects or VST plug-ins | pedalboard | 3.8 MB | CPU | https://github.com/spotify/pedalboard | GPL v3; fine for personal use |

### No addition

- **MIDI/soundfont rendering**: none. YuE2 performs the score. (If ever needed: FluidSynth 2.6.4 Windows build, 2.7 MB, plus a soundfont. `tinysoundfont` has no Python 3.14 wheel.)
- **Full multi-instrument audio-to-MIDI**: none. SheetSage2 gives melody and chords, which is all YuE2 accepts.
- **Lyric alignment**: none. `whisperx` declares Python below 3.14, and Whisper already covers it.
- **Loudness meter**: none. ffmpeg measures LUFS and true peak.
- **Quality scoring model**: none. SongEval pins an old torch, both scorers carry non-commercial or research terms, and neither replaces listening.
- **audio-separator**: none. Heavy pinned dependencies for models we do not need.
- **madmom**: none. Its PyPI release is from 2018.

---

## 6. Known failures and how to avoid them

| Failure | Evidence | Avoid it by |
|---|---|---|
| One edit changes the whole recording | S1, S3 | Finish words and score before final takes; keep every take; never promise a small patch |
| Singing stops after a few seconds | about 1 in 4 renders in one cover project that uses a voice prefix [S32]; rate for plain YuE2 unknown | Length check, new seed, max 3 tries |
| Song cut off at the end | S8 | Raise `max_duration`; shorten the prompt if the budget was reduced |
| Voices appear in an instrumental | issues 172, 208; maintainers say it is not solved | Move notes to Ins, no words, leak check, 3 seeds, then Demucs |
| Triplets, swing, shuffle lost | issues 183, 258: the note grid divides each beat by 4 | Avoid pieces that depend on them; ask for the feel in the style text; choose by ear |
| Same seed sounds different after an update | issue 210 | Record versions; keep audio; do not update ComfyUI mid-project |
| Last syllable sung twice in a cover | S32 | Tie the split final note, only where notes outnumber syllables |
| Words drift between sections | S32 | One lyric block per score section |
| Whisper invents or skips lines | S21, S32 | Language set, pieces up to 30 s, compare mix and stem, refill gaps |
| Good metrics, dull song | S3 | User chooses the take; metrics only remove failures |
| Over-processed mix | S24 | Compare with the untouched take at equal loudness; skip stems if not better |
| Matchering copies a bad reference | S24 | Reference in the same genre, lossless, with similar instruments; then true-peak check |
| Peaks distort after streaming conversion | S19 | -1 dB true peak, or -2 dB for louder masters |
| Mouth moves to drums or in instrumental gaps | S20, S27 | Vocal stem only; say when lips are closed |
| Video drifts from the song | frame rounding [inference] | Cut from absolute song time |
| Picture changes after scoring | S30 | Save the video hash; recheck all later cues |
| Audio references use much more video memory | user report in S20 | Short clips; use audio only on lip-sync shots |
| Installing audio packages breaks ComfyUI | risk [inference]: the shared environment holds torch 2.14.0+cu132 with torchaudio 2.11.0+cpu [local] | Dry-run every install; use a separate environment if torch would change |

---

## 7. Licences

- **YuE2**: free for individuals, who may also earn from the songs; companies need a licence [S1]. S20 says outputs cannot be sold, which contradicts the official README; the README is the better source.
- **SheetSage2**: CC BY-NC 4.0.
- **MiniMax H3**: the licence excludes the EU, UK, South Korea and USA, including use of outputs there [S28]. Check before sharing videos publicly.
- **Covers of other people's songs**: the tune and words stay theirs. Private use only unless cleared.
- **Voices**: only one's own, or with written consent.

## 8. Open doubts

1. YuE2 int8 speed, peak memory and longest safe song on 12 GB: no source measured this setup.
2. Whether takes that differ only in the KSampler seed line up well enough to comp.
3. How well turbo Whisper times sung words, and the size of the offset. S21 tested large-v2, not turbo.
4. Whether H3's native audio guide gives good lip-sync at 12 GB.
5. YuE2's singing quality outside English, Chinese and Japanese.
6. Demucs 4.1.0 on Python 3.14.7: the wheels exist; the install was not run.
7. Comparisons between generators all come from model authors.

**First test to run** (answers 1, 2 and 6): one 60 s song, one score, two performance seeds and two render seeds; log time and memory; then Demucs, word check and master.
