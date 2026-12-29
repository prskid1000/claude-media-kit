# Making films with an agent and local models: what the media kit needs

Researched 2026-12-27. Target: Windows 11 laptop, RTX 5070 Ti Laptop 12 GB, 64 GB RAM, ComfyUI 0.48.0 (version read from the local install). Nothing was generated, downloaded or installed for this report.

How claims are marked:
- **[S#]** = read in source # of the table below.
- **[local]** = read in the ComfyUI code or ffmpeg build on this laptop.
- **[mine]** = my own design choice or arithmetic, not a published finding.
- **[unverified]** = seen only in a search summary, or reported by one person and not checked.

## Short answer

1. The film is a folder of small JSON files. Every script reads and writes those files, so any step can stop and resume.
2. Work in this order: script, voices, pictures of cast and places, one still per shot, timed rough cut from stills, then video. Video is the slow step, so everything cheap is approved first.
3. H3 does the hard parts already: references, several shots in one clip, speech with lips. No extra video, lip-sync or voice model is needed to start.
4. One small addition is worth it: a 39 MB face checker (YuNet + SFace), so identity drift is measured and not guessed.
5. Test the chosen NVFP4 H3 file before the first film. One experienced user reports that 4-bit NVFP4 video files drift or collapse [S10]; its own publisher calls it experimental [S9].

---

## 1. Sources

"Part" means I read the relevant sections, not the whole text.

| # | Title | URL | Date | What it shows | What we take |
|---|---|---|---|---|---|
| S1 | MiniMax H3 model card (official) | https://huggingface.co/MiniMaxAI/MiniMax-H3 | 2026 | 4-15 s, 24 fps, 768 px short side, 32 kHz stereo; 9 images / 3 videos / 3 audio, 12 files total; 11 stable languages. The hosted prompt rewriter and 2K stage are not released | The agent must do the prompt rewriting itself; plan for 768p plus our own upscale |
| S2 | H3 reference-mode prompt guide (official skill) | https://github.com/MiniMax-AI/MiniMax-H3/blob/main/.claude/skills/h3-prompt-writing/references/ref-en.txt | 2026 | Six fixed sections, labels for subjects/pictures/videos/audio, "keep how much" markers | The exact format our prompt builder writes and checks |
| S3 | H3 base prompt guide (official skill) | https://github.com/MiniMax-AI/MiniMax-H3/blob/main/.claude/skills/h3-prompt-writing/references/base-en.txt | 2026 | Cut times, camera words, speaker IDs, `<d>` dialogue, voice-over, lines that cross a cut | Same; fixed vocabulary for camera moves |
| S4 | ComfyUI: H3 overview | https://docs.comfy.org/tutorials/video/minimax/minimax-h3.md | 2026 | Frame grid 17k+5, trained range 124-362 frames, step advice, chaining errors add up | Frame maths, step counts, limits |
| S5 | ComfyUI: H3 native workflows | https://docs.comfy.org/tutorials/video/minimax/minimax-h3-native.md | 2026 | Reference wiring, guides at any frame, sound-first method, context windows | Join method, audio pinning, "4 steps can barely apply references" |
| S6 | ComfyUI: H3 multiframe | https://docs.comfy.org/tutorials/video/minimax/minimax-h3-multiframe.md | 2026 | Pin stills at chosen seconds | Approved stills can hold each cut inside a clip |
| S7 | ComfyUI: H3 prompt guide | https://docs.comfy.org/tutorials/video/minimax/minimax-h3-prompt-guide.md | 2026 | No negatives; one cut time, not a range; canvas size changes the dialogue; wrong speaker can happen | Prompt linter rules |
| S8 | ComfyUI: FastH3, and the FastH3 Omni NVFP4 card | https://docs.comfy.org/tutorials/video/minimax/minimax-h3-fastvideo.md , https://huggingface.co/FastVideo/FastH3-Omni-NVFP4-QAD-Comfy | 2026 | Exactly 8 steps, shifts 12/3, `vsa` at 10%; for drafts; gives up some motion and audio quality | Draft engine and its fixed settings |
| S9 | Abiray H3 quantised files (card) | https://huggingface.co/Abiray/Minimax-H3-nvfp4-INT4-INT8-Convrot | 2026 | Ref2VA pruned NVFP4 is 12.5 GB and labelled experimental | Our "quality" file needs a test |
| S10 | Darksidewalker H3 usage guide (most of it) | https://civitai.com/articles/40487/darksidewalkers-minimax-h3-usage-guide-open-weights-native-audio | 2026-12-03, updated later | Measured file/decoder comparisons, faults and fixes, one beat per clip, joins, texture burn | Failure list; NVFP4 warning; 0.2 MP floor |
| S11 | MiniMax H3 Seamless Chain, README (part) and PROMPTING.md | https://huggingface.co/joeygambino/MiniMax-H3-Multishot-Workflow | 2026, v2.7.0 | Rules written after failed renders: word budgets, settle time, repeat descriptions word for word, one seed per shot | Joined-shot rules and dialogue budget |
| S12 | MinimaxStoryBuilder (most of README) | https://github.com/lumosai8/MinimaxStoryBuilder | 2026 | Story to film with H3; references resent every shot; face size decides identity; plan and trims kept in separate files | Framing rule, file split, 22-frame join |
| S13 | Better Call CineCrew | https://arxiv.org/html/2609.07720v1 | 2026-09-07 | One structured film file, still first, reviewer that edits fields and retries. Removing the film file hurt most | Core design |
| S14 | GIVER: Verify What Matters (part) | https://arxiv.org/html/2611.39307 | 2026-11-29 | Fixed yes/no checks per shot, repair only what failed. 2.18 video operations per shot against 2.86-2.91, with better quality | Check and retry design |
| S15 | ViMax paper | https://arxiv.org/html/2606.07649 | 2026-06 | Camera dependency graph; best-of-2 stills beat best-of-3 and 4; portraits alone do not hold a scene together | Two candidates, not more; reuse earlier views of a set |
| S16 | ViMax repository README (part) | https://github.com/HKUDS/ViMax | v1.5.0, 2026-12-24 | Resume, lock a shot, regenerate one shot; fixes for half-written files | Write to a temp name, then rename; lock flag |
| S17 | GroundShot (part) | https://arxiv.org/html/2606.20799 | 2026-06 | One protected master reference per person/object/place; make the clearest shots first | Master references never overwritten; render order differs from story order |
| S18 | FilMaster (part) | https://arxiv.org/html/2506.18899 | 2025-06 | Rough cut, audience-style review, fine cut, layered sound, editable timeline | Review the whole cut, not only shots |
| S19 | AniMaker (part) | https://arxiv.org/html/2506.10540 | 2025-06 | Fixed clip lengths feel broken; several takes help but cost a lot; ordinary face tools fail on anime | Free shot lengths; no face score on cartoon styles |
| S20 | Short film "Shibuwaka" write-up (second-hand) | https://gachoki.com/minimax-h3-free-local-ai-film-workflows/ | 2026-10-29 | Full anime short with H3; stills cut together early; pin video to a voice line; H3 music mostly poor; about 15 min per shot for H3 upscale on RTX 5080 | Stage order; music from another model |
| S21 | H3 Reddit roundup (second-hand, vendor blog) | https://leadde.ai/blog/mini-max-h3-reddit-review | 2026-11-06 | Stray speech, wrong speaker, soft distant faces; low-size preview does not reliably predict the final | Checks for those faults; full settings logged |
| S22 | H3 lip-sync tests on a 16 GB card | https://note.com/ultracrab/n/nc7b49bc99ea1?hl=en | 2026-08-06, later update | `fully_copy` wording works; audio can still change slightly; 0.5 s lead-in and tail; 21 min against 4 min 11 s with turbo | Lip-sync recipe; put the clean voice back afterwards |
| S23 | Local Lab H3 lip-sync workflow | https://www.locallabdigest.com/free-workflows/minimax-h3-lip-sync-comfyui-workflow | 2026 | Reference build plus audio gives a match its author calls almost perfect; clean voice and frontal face matter | Input rules |
| S24 | H3 performance report (part) | https://github.com/wildminder/awesome-minimax-H3/blob/main/guides/minimax-h3-performance.md | 2026-08-16 | Times on 12 GB cards; turbo hurts quiet voices and can turn cuts into dissolves | Time estimates, settings |
| S25 | H3 times from 20 threads | https://dev.to/lee_315dd1e13420e63e2b813/minimax-h3-vram-requirements-and-real-render-times-consolidated-from-20-threads-3k1n | 2026-08-25 | Same card can differ 4x by settings | Measure on this laptop before promising times |
| S26 | EBU R 128 and supplement 2, streaming (parts) | https://tech.ebu.ch/docs/r/r128.pdf , https://tech.ebu.ch/docs/r/r128s2.pdf | s2: 2023-11 | -23 LUFS broadcast; -20 to -16 LUFS allowed for streaming; true peak at most -1 dBTP | Loudness targets |
| S27 | Netflix English (USA) subtitle guide (part) | https://partnerhelp.netflixstudios.com/hc/en-us/articles/217350977 | undated page | 42 characters per line, 2 lines, 20 characters per second for adults, 17 for children | Subtitle checks |
| S28 | Cutting et al., act structure and shot lengths (part) | https://filmoterapia.pl/wp-content/uploads/2015/07/How-Act-Structure-Sculpts-Shot-Lengths-and-Shot-Transitions-in-Hollywood-Film.pdf | 2011 | 150 films: longer shots at quarter boundaries, shorter in the middle; film averages run from under 3 s to over 20 s | Pacing report, not a hard rule |
| S29 | 180-degree rule, 30-degree rule, eyeline match, shot/reverse shot, coverage, J cut, L cut | https://en.wikipedia.org/wiki/180-degree_rule and the matching pages | read 2026-12-27 | Definitions of continuity editing | Fields and checks on the shot list |
| S30 | Fountain syntax (part) | https://fountain.io/syntax/ | undated | Plain-text screenplay format with scene numbers | Script file format |
| S31 | LatentSync and MuseTalk READMEs (parts) | https://github.com/bytedance/LatentSync , https://github.com/TMElyralab/MuseTalk | 2025 | 8 GB VRAM for LatentSync 1.5, 18 GB for 1.6; MuseTalk edits a 256x256 face area | Fallback only |
| S32 | OpenCV Zoo: SFace and YuNet | https://github.com/opencv/opencv_zoo/tree/main/models/face_recognition_sface | 2021-2026 | Small Apache 2.0 face matcher (99.4% on its own test) and detector | The one recommended addition |
| S33 | ComfyUI video upscaling guide | https://docs.comfy.org/tutorials/utility/video-upscale.md | 2026 | SeedVR2 is conservative; about 312 s for a 10 s 720p clip to 1080p on an RTX 5090; fix faults before upscaling | Upscale last, approved shots only |

Tried and could not read: Stable Diffusion Art's H3 pages (blocked) and Netflix's general timing page (needs a browser). Callirra and aigen.tw were read too, but both describe their own hosted services, so I did not build on them.

---

## 2. Pipeline, stage by stage

**Words used here.** A *shot* is what the viewer sees between two cuts. A *take* is one H3 run, which may hold one or several shots.

General retry rule for every generated item [mine, based on S14 and S15]:
1. Write the yes/no checks before generating, and never edit them to make a result pass.
2. Make up to 2 candidates.
3. If both fail, change only the field that caused the failure, and re-check everything.
4. After 2 repair rounds, stop. Simplify the shot (closer framing, less action, split in two) or show the best result to the user with its faults listed. Never mark it as passed.

| # | Stage | Input | Output file | Tool / model | Automatic check | Retry rule | User approves |
|---|---|---|---|---|---|---|---|
| 0 | Brief | User's idea | `film.json` | Agent | Length, shape, style, language, rating filled in | Ask only for what is missing | Yes, in one message |
| 1 | Beats and script | `film.json` | `beats.json`, `script.fountain` | Agent | Each beat changes something; scenes have headings; speaking names exist in the cast; spoken words fit the length | Rewrite the failing scene only | **Gate 1: script** |
| 2 | Cast, places, props, look | Script | `cast/*.json`, `places/*.json`, `look.json`, pictures | H3-Image; SAM 3.1 or RMBG for clean cut-outs | One face per portrait; front, side, back and full body agree; no people in place pictures | 2 candidates, then edit the picture instead of a fresh one | **Gate 2: cast and places** |
| 3 | Voices | Cast | `voices/<id>.wav`, line files | OmniVoice (voice design or clone) | Whisper text matches; no clipping; clean start and end | New seed, then reword the direction | With gate 2: hear one line per character |
| 4 | Shot list and coverage | Script, cast, places | `shots/*.json` | Agent | Craft linter (section 2.1) | Fix the listed fields | No |
| 5 | Stills (one per shot) | Shots, master pictures | `stills/<shot>.png` | H3-Image with references | Right people, count, sides, props, looking direction; face score | Best of 2, then edit | No |
| 6 | Timed rough cut from stills (animatic) | Stills, voice lines | `cuts/animatic.mp4`, `edit.json` | ffmpeg | Total length; no line cut off; pacing report | Change durations | **Gate 3: the film as stills with voices.** The most important gate |
| 7 | Draft video | Shots, stills, pictures, voices | `takes/<id>/vNN.mp4` + `.json` | FastH3 Omni, 8 steps, 0.4 MP | Section 2.2 | General rule | Optional: scene contact sheet |
| 8 | Final video | Shots that passed as draft | Same folder | FastH3 Omni, 8 steps (fixed), 1344x768 | All draft checks again, because a new size is a new performance [S7, S21] | General rule; may keep a good draft and upscale it | No |
| 9 | Picture edit | Takes | `edit.json`, `cuts/rough.mp4` | ffmpeg | No black, frozen or doubled frames; join frames trimmed; no jump cuts | Move the cut points before remaking a shot | **Gate 4: rough cut** |
| 10 | Colour match and upscale | Locked edit | `finish/<take>.mp4` | ffmpeg; SeedVR2 3B | Brightness and colour jump inside a scene; before/after face score | Lower strength; keep the original if worse | No |
| 11 | Sound | Locked edit | `audio/` stems, `mix.wav` | Clean voice lines, Stable Audio 3 small, YuE2, ffmpeg | Loudness, true peak, speech readable by Whisper with music on | Lower the music first | Music choice |
| 12 | Titles, subtitles, export | Edit, script | `out/<name>.mp4`, `.srt` | ffmpeg, script text timed by Whisper | Subtitle limits; full decode without errors; sound and picture lengths match | Re-time or split subtitles | **Gate 5: final** |

Changing the script after gate 3 is allowed, but the tool must list which takes become out of date first.

### 2.1 Film craft turned into checks

These run on data, before anything is generated.

| Craft rule | Stored as | Check |
|---|---|---|
| Script format | Fountain with scene numbers [S30] | Parses; every scene has a place and time of day |
| Beats | `beats.json`: goal, obstacle, change | Every scene serves a beat; no scene leaves things unchanged |
| Coverage [S29] | Purpose per shot: master, single, over-shoulder, insert, reaction | Each new place gets one establishing view; each dialogue scene has at least one reaction or insert to hide a cut |
| 180-degree rule [S29] | Per scene: two ends of the line and `camera_side` A or B | All shots keep one side unless `crosses_line: true` names a moving or neutral shot |
| Eyelines [S29] | `looks`: left, right, camera, or a target | Two people in facing singles look in opposite directions |
| Movement direction [S29] | `enters`, `exits` | Leaves frame left, so enters next from the right |
| 30-degree rule [S29] | Shot size and angle | Two neighbouring shots of one person must differ clearly in size or by 30 degrees |
| Shot length [S28] | `edit_s` | Report the average per quarter; warn when 4 shots in a row have the same length. No fixed target |
| Continuity | `state_in` and `state_out`: clothes, wounds, held props, light, weather | `state_in` equals the previous `state_out` in story time |
| J and L cuts [S29] | `audio_lead_s`, `audio_tail_s` | Applied by the edit; the default for a dialogue exchange is a small overlap of 0.2-0.5 s [mine] |
| Colour | One look per scene | Jump between neighbouring shots reported |

Dialogue budget: S11's tests give roughly 27 spoken words in a 15 s joined shot, 15 words in 10 s, and say a 5 s joined shot does not work for a line. That includes about 4 s of quiet for the join. For hard-cut shots I would start at 2.5 words per second plus 0.5 s before and after [mine; the 0.5 s is from S22].

### 2.2 Checks on a finished take

| Check | How | Fails when |
|---|---|---|
| File | ffprobe | Wrong size, not 24 fps, frame count not 17k+5, no sound |
| Broken picture | `blackdetect`, `freezedetect` [local] | Black or frozen stretch that was not asked for |
| Cuts happen where planned | `scdet` [local] | Missing, extra or badly timed cut |
| Identity | YuNet + SFace against the master portrait, several frames | Low score on faces big enough to judge. Tune the limit on our own portraits first |
| People, props, sides, action | Agent reads a contact sheet and enlarged crops against the fixed yes/no list | Any critical "no". "Cannot tell" counts as not proven, not as a pass [S14] |
| Hands, objects passing through each other, sudden changes | Denser frames around the action | Any obvious fault |
| Words | Whisper against the script | Missing, changed or extra words |
| Stray speech | Whisper on takes that should be silent | Any clear speech |
| Right speaker | Agent looks at mouths during each line | Wrong mouth moves |
| Voice | Ear at the gate; optional voice score | Sounds like someone else |

A contact sheet cannot show everything. In S14, 3 of 50 clips that passed a stronger video check still had visible faults. So the user's viewing at gate 4 stays.

---

## 3. Best use of H3 for multi-shot stories

**Reference mode is the default.** Ref2VA carries people, places, props and voices into every take. It can also pin stills at exact frames [S5, S6], so the separate first/last-frame model is not needed.

**Resend the master pictures in every take.** Do not chain identity from the last frame alone. Errors build up in chains and faces go first [S4]. S12 resends everything each time for this reason.

**What to put in the 9 picture slots** [mine, from S6, S12, S15]:
1. Close portrait per visible character (up to 3 characters).
2. Clothes or full-body picture, only when the framing shows it.
3. Place picture seen from the same camera side.
4. The approved still for the shot.
5. A key prop, only if it matters.

Fewer is better. References cost time at every step.

**Keep faces large.** In wide shots the face gets too few pixels to hold identity [S12]. Use medium to close framing for anyone recognisable. In wide shots show people small, from behind or in outline.

**One take, how many shots?**
- Dialogue exchange, draft only (28 Dec 2026: the later shots of such takes invented rooms and faces; for the film each shot is its own take from its own still): one take of 8-15 s with 2-3 written cuts. Voices and background sound stay together. S11 finds cuts inside a take work natively.
- Action, contact between people, or a difficult prop: one shot per take, one action only.
- Shots shorter than about 5 s: render 5 s and trim (inside a multi-shot take only in a draft). H3's trained range starts near 5 s [S4].

**Three ways to go from one take to the next:**
1. *Hard cut*: normal choice. Separate takes with the same references.
2. *Joined*: pin the last 22 frames and their sound at frame 0 of the next take, then trim those frames [S5, S12]. Use for one continuous moment. Keep to about 4 joins or fewer; texture sharpens a little each time [S11].
3. *Context windows* for clips over 15 s: only for a locked camera and a calm scene [S5].

**Prompt rules the builder must enforce** [S2, S3, S7]:
- Six sections in the official order, in English. Dialogue stays in its own language inside `<d>[Language] ...</d>`.
- `[Shot 1]` has no time. Later shots start `At 00:05.000`.
- Every reference is defined once, given a "keep" marker, and named again in the shot where it appears.
- Same character text, word for word, in every take [S11].
- Say what is there. Never write "no" or "without": there is no negative channel, so the word itself is drawn.
- `non_diegetic_music: N/A` always. Music that changes at every cut cannot be edited. Fill the sound field on purpose, because empty sound fields invite stray speech.
- Camera moves only from the official word list.

**Settings**

| Use | Model | Size | Steps | Notes |
|---|---|---|---|---|
| Draft | FastH3 Omni NVFP4 | 864x480 | 8, fixed | Shifts 12/3, `vsa` 10%. Do not add the turbo LoRA |
| Final | the same FastH3 Omni, the only one installed | 1344x768 | 8, fixed | the seed of the passed draft; `media.py` sets steps and shifts |

New seed for each take, recorded. One seed reused across all takes made face and voice drift [S11].

**Time on this laptop.** No source tested this exact card. On a desktop RTX 4070 12 GB, a 5 s clip at 576x832 took 273 s at 20 steps and 131 s at 8 steps. A separate 12 GB guide took 1006 s at 1280x736 and 20 steps [S24]. For a 3-minute film made of 36 five-second takes, that suggests about 3 hours of drafts (2.2 tries each) and about 10 hours of finals with no retries [mine]. A laptop card may be slower. The kit should measure its own times and show an estimate before each batch.

---

## 4. Dialogue and lip sync: is H3 enough?

**Yes, as the starting point.** H3 makes face and voice together and accepts a voice recording. Sources agree it can speak and match lips. They disagree on how exactly it follows a given recording, and I found no independent measurement.

| Method | How | Good for | Risk |
|---|---|---|---|
| A. Voice sample only | Character's sample as `reference`; H3 speaks the written line | Natural acting | Voice and timing vary per take |
| B. Finished line pinned | OmniVoice line wired as timed audio with `MiniMaxH3AddGuide` (it accepts audio at a frame [local]), or as a reference marked `fully_copy` | Same voice through the film; timing known before video | Flat acting if the line is flat; one scene sound must be added later |
| C. Off-screen | Write the line as voice-over or play it over a reaction shot | Narration, long lines, difficult faces | None for lips |

Recommendation [mine]: **use B as the default, A for shouting, crying or laughing, C whenever the face is not needed.** B lets the animatic use the real voice timing. Then lay the original OmniVoice file over the finished picture, because H3 may alter it slightly [S22].

S12 argues the opposite: a voice made by H3 from the character's face fits that face better. So test A against B on two lines before the first film.

For good lips: clean voice without music, face large and near-frontal, about 0.5 s of silence before the line, take about 0.5 s longer than the line, 12 or more steps, one voice file per speaker, and each line tied to a visible action. If two people get mixed up, render one speaker per take.

---

## 5. Project folder and data files

```
films/<slug>/
  film.json            settings, look, approvals
  beats.json
  script.fountain
  look.json            style text, colours, lens feel
  cast/<id>.json       + master/ (protected) + extra/
  places/<id>.json     + master/ + extra/
  props/<id>.json
  voices/<id>.wav      sample per character
  lines/<line_id>.wav  finished dialogue
  shots/<scene>-<nn>.json
  stills/<shot_id>/v01.png ...
  takes/<take_id>/v01.mp4 + v01.json   (never overwritten)
  edit.json            cut order, trims, sound overlaps
  audio/ music/ fx/ ambience/  mix.json
  cuts/  finish/  out/
  log.jsonl            one line per action
```

**`film.json`**: `title, logline, length_s, aspect, fps:24, language, style_ref, audience, loudness_target, approvals:{script, cast, animatic, rough, final: {at, hash}}`

**`beats.json`**: `id, act, purpose, what_changes, emotion, target_s, scenes[]`

**`script.fountain`**: scene numbers `#12#`; each dialogue line gets a stable `line_id` in a note.

**`cast/<id>.json`**: `id, name, look_text` (used word for word), `clothes:[{id, text, picture}], master_pictures:{face, side, back, full}, height_note, manner` (how they move and react), `voice:{sample, sample_text, description, language, speed}, face_vector_file, locked`

**`places/<id>.json`**: `id, name, look_text, time_versions:{day, night}, master_pictures:{side_A, side_B, details[]}, layout` (what is left, right, front, back), `sound_bed, locked`

**`shots/<id>.json`**

```json
{
  "id": "03-04", "scene": 3, "beat": "b07", "take": "03-T2", "order_in_take": 2,
  "purpose": "reaction", "edit_s": 2.4, "size": "MCU", "angle": "eye",
  "camera": {"move": "Static Shot"},
  "line": {"end_a": "mara", "end_b": "door", "camera_side": "A", "crosses_line": false},
  "people": [{"id": "mara", "clothes": "coat", "side": "left", "looks": "right"}],
  "place": "shop", "props": ["letter"], "action": "She folds the letter once.",
  "state_in": {"letter": "open"}, "state_out": {"letter": "folded"},
  "dialogue": [{"line_id": "L021", "method": "pinned"}],
  "sound": "paper, distant rain", "join": "cut", "audio_lead_s": 0.0, "audio_tail_s": 0.3,
  "checks": [{"id": "c1", "ask": "Is exactly one person visible?", "critical": true, "needs": []},
             {"id": "c2", "ask": "Is the letter folded by the end?", "critical": true, "needs": ["c1"]}],
  "status": "still_ok", "chosen": null, "locked": false, "tries": 0, "faults": []
}
```

**`takes/<id>/vNN.json`** (needed to repeat or explain a result): `shots[], prompt, refs:[{file, hash, label, keep}], seed, model_file, model_hash, loras, steps, shifts, sampler, width, height, frames, comfy_version, node_versions, started, seconds, check_results[], parent_version, changed_fields[]`

**`edit.json`**: `[{take, version, shot, in_frame, out_frame, audio_lead_s, audio_tail_s, transition, gain_db, colour_fix}]`

**Resume rules**
1. Status comes from files on disk, not from the agent's memory. `film status` rebuilds the picture at the start of any session.
2. Write to a temporary name, check the file opens, then rename. ViMax had to fix half-written clips [S16].
3. Each output stores the hash of its inputs. A changed input marks the output "out of date" and does not delete it.
4. Trims live in `edit.json`, never in shot files. Otherwise a small trim would mark a slow render as out of date [S12].
5. `locked: true` means no script may replace it without the user asking.
6. One GPU job at a time, with a lock file and a queue that can restart.

---

## 6. Scripts and verbs

One command, `film`, with small verbs. Shared generation verbs should be usable outside films too.

| Verb | Does |
|---|---|
| `film new`, `film status`, `film next` | Make the folder; rebuild state; say the next step |
| `film lint` | All data checks in 2.1, prompt rules, word budget. No GPU |
| `film approve <gate>` | Record the user's yes with a hash |
| `film sheet <cast or place>` | Make master pictures |
| `film still <shot>` | Best of 2 stills |
| `film animatic` | Stills plus voices as a video |
| `film shoot <take> [--draft or --final]` | Build the prompt, choose references, run H3, save version and settings |
| `film check <take>` | Run 2.2, write results, make the contact sheet |
| `film retry <take> --change <field>` | New version with one named change; enforces the try limit |
| `film cut` | Assemble from `edit.json`, including J and L cuts and join trimming |
| `film grade`, `film finish` | Colour match; upscale approved shots |
| `film mix` | Build stems, duck music, set loudness |
| `film subs`, `film export` | Subtitles, titles, final file, last checks |
| `film estimate` | Remaining GPU time from this laptop's own log |

Shared verbs underneath: `image` (make, edit), `video` (H3), `voice` (OmniVoice), `song` (YuE2), `sfx` (Stable Audio), `mask` (SAM 3.1, RMBG), `upscale` (SeedVR2), `hear` (Whisper), `look` (contact sheets and crops), `face` (score).

Order to build [mine]: `status`, `lint`, `shoot`, `check`, `cut` first. That is enough for a 30-second test film.

**Sound recipe**
- Stems: dialogue, effects, room sound, music. Keep them separate until `mix`.
- H3 delivers one mixed track. Use it for effects and room sound tied to the action. Where the clean voice replaces H3's voice, that stretch loses its H3 sound, so refill it with room sound and effects.
- Loudness profiles: `home` -16 LUFS, `broadcast` -23 LUFS, both at most -1 dBTP [levels from S26; choosing -16 for home viewing is mine]. YouTube is commonly quoted at -14 LUFS, but I found no official figure [unverified].
- Music under speech: start 6 to 10 dB below the voice (`soundy/mix-and-loudness`). Then confirm Whisper still reads the words.
- Measure first, then apply one steady gain where possible. `loudnorm`, `ebur128` and `sidechaincompress` are in the installed ffmpeg [local].

**Subtitles**: words from the script, timing from Whisper. At most 42 characters per line, 2 lines, 20 characters per second [S27]. On screen for about 0.83 to 7 s with a gap of 2 frames [unverified: the page would not load]. Make titles and captions in ffmpeg, not in H3, so text is always correct.

**Colour**: first use the same place picture and light words in every shot of a scene. Then match brightness and colour to the scene's chosen master shot, never to the previous shot, because neighbour matching drifts [S11].

---

## 7. Gaps and model additions

| Need | Can current models do it? | Recommendation | Size | VRAM | Source |
|---|---|---|---|---|---|
| Measure whether a face is the same person | No | **Add YuNet + SFace** (Apache 2.0). Runs through OpenCV, already in the kit's package list | 0.2 MB + 38.7 MB | 0 (CPU) | https://huggingface.co/opencv/face_recognition_sface , https://github.com/opencv/opencv_zoo/tree/main/models/face_detection_yunet |
| Measure whether a voice is the same | Partly, by ear | **None now.** If drift is heard, WeSpeaker ResNet34-LM (CC-BY 4.0) runs on ONNX Runtime, already listed. More popular: SpeechBrain ECAPA (Apache 2.0), which needs an extra package | 26.5 MB / 83 MB | 0 (CPU) | https://huggingface.co/Wespeaker/wespeaker-voxceleb-resnet34-LM , https://huggingface.co/speechbrain/spkrec-ecapa-voxceleb |
| Lip sync | Yes, H3 | **None.** Only if our test fails: LatentSync 1.5 | 5.07 GB + small helpers | 8 GB | https://huggingface.co/ByteDance/LatentSync-1.5 |
| First and last frame | Yes, guides in Ref2VA | None | - | - | S5, S6 |
| Pose or depth control | Mostly, with a reference video | **In the kit since December 2026:** `media.py video make --guide`, H3 Fun ControlNet 2.0, strength 0.6 with the fast model | 4.53 GB | about 2.5 min for 5 s at 864x480 here | https://huggingface.co/Comfy-Org/MiniMax-H3 |
| Upscale | Yes, SeedVR2 | None. H3's own latent upscaler is a small option | 0.69 GB | not published; does not lower peak use | https://huggingface.co/Comfy-Org/MiniMax-H3 |
| Judging pictures | Yes, the agent reads frames | None | - | - | - |
| Splitting voice from H3's mixed track | No | None. Avoid the need: music off in H3, voice pinned and replaced | - | - | - |
| Film score | YuE2 is a song model; quality for quiet score is untested | None yet. Test it first | - | - | - |

SFace details: OpenCV Zoo says the 2026 YuNet file is the one that suits OpenCV 5, and the kit lists OpenCV 5.0. Skip the score for cartoon faces, because ordinary face tools struggle there [S19].

**A possible swap, not an addition.** The kit's quality file is `MiniMax_H3_Ref2VA_pruned_nvfp4` (12.53 GB, community, "experimental"). The official ComfyUI repo has no NVFP4 video file. Its choices are `pruned_w6a8` (15.98 GB) and `pruned_int8_convrot` (20.97 GB, the default). Compare NVFP4 with one of these on the same three takes before the first film. The FastH3 NVFP4 file (13.77 GB) is a different case: its makers trained it for that format, so the warning may not apply. Still include it in the test.

Licence note: H3 has its own community licence. ComfyUI's page says commercial use of local results needs a paid licence, and MiniMax's page has a separate application form for the USA, EU, UK and South Korea [S1, S4]. I did not read the licence text. H3-Image has a different licence.

---

## 8. Known failures and how to avoid them

| Failure | Cause | Avoid it by |
|---|---|---|
| Face changes between shots | No fixed reference, reworded description, or face too small | Protected master picture, same text every time, closer framing, face score [S11, S12, S17] |
| Place rearranges itself | Every view invented separately | Picture per camera side; reuse an earlier approved view [S15] |
| Weak first shot becomes the reference | Shots made in story order | Render the clearest shot of each person and place first [S17] |
| Faces turn waxy or over-sharp in chains | Errors add up | Hard cuts, about 4 joins at most, references every take [S4, S11] |
| Reference ignored | Reference not named in the text, or more than one thing for one picture | Say what each `<Picture n>` is for; `film.py prompt` shows what is sent |
| Reference background copied too | Prompt did not say what to keep | Clean cut-outs and a "keep" line per picture [S10] |
| Two actions, one dropped or rushed | Too much in one clip | One action per shot [S10] |
| Shot repeats the previous one | Nearly the same action text | Each shot leaves something physically changed [S11] |
| Scene freezes | Prompt asks for stillness | Give a small movement: breath, look, weight shift [S11] |
| Extra people or doubled props at a join | New shot starts in a different arrangement | Joined shots open exactly as the last one ended [S11] |
| Unwanted thing appears | It was named in a "no ..." phrase | Positive wording only [S7] |
| Stray talking or gibberish | Empty sound fields, or long silence in the voice file | Fill both sound fields; trim silence; Whisper check [S7, S21, S22] |
| Wrong person speaks | Loose speaker links | IDs, one voice file each, line tied to an action, or one speaker per take [S7] |
| Voice changes | No voice reference | Method A or B on every speaking take [S12] |
| Metallic or mushy voice | Speech made by the model itself | give the recording with `--say`; replace with the clean line [S4] |
| Final differs from the approved draft | A new size gives a new performance | Check finals from scratch, or upscale the approved draft [S7, S21] |
| Cuts melt into dissolves | Turbo model | Cut check; render as separate takes [S24] |
| Black, drifting or broken video | Wrong shift, or poor 4-bit file | Fixed settings per model file; the file test above [S10] |
| Slow or random render times | VRAM almost full on Windows | Leave a few GB free; one job at a time [S11] |
| Endless retries | No stop rule, or checks changed to pass | Fixed checks, limited tries, honest "not passed" status [S14] |
| More candidates made it worse | Judge picks attractive but inconsistent ones | Two candidates only [S15] |
| Every shot is good, the film is dull | Only shots were reviewed | Animatic gate and whole-cut review for pace and clarity [S18] |
| Laptop heat | Hours of full load; one user reported a failed laptop GPU | Cooling, temperature limit, pauses between jobs [S24] |

---

## 9. Open doubts and the tests that settle them

1. **Is the NVFP4 quality file good enough?** Three takes (talking close-up, walking wide, hands with a prop), same seed, NVFP4 against w6a8 or int8.
2. **Pinned voice against H3's own voice.** Two lines, both methods. Look at lips, listen to acting.
3. **Does pinned audio stay unchanged in H3's output?** Compare the output with the input file. Either way we lay the original back on top.
4. **Real times on this laptop.** Log one draft and one final at each size.
5. **Face score limit.** Score known same and different portraits, then set the limit. Published limits vary widely.
6. **Is YuE2 usable for quiet score?** Unknown.
7. **Can the agent spot motion faults from stills?** The papers used models that watch the whole clip. Expect some misses.

Suggested first film: 30 seconds, one place, two people, 6-8 shots, 4 lines. It exercises every stage and answers doubts 1 to 4.
