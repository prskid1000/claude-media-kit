# Anime with an agent and local models: what the media kit needs

Written 2026-12-27. Research only: nothing was downloaded, installed or generated.

**How to read this**
- `[S#]` points to the sources table. A claim with no tag is my design advice, not a finding.
- **UNVERIFIED** means I could not confirm it. Every numeric check limit is a starting value to tune on this laptop; none comes from a source unless tagged.
- Pages were read through a page-extraction tool. Very long pages were read in part (marked "part").
- Machine facts were checked locally: ComfyUI 0.48.0, 12,227 MiB VRAM, ffmpeg 8.0.1, `kitlib/models.json`, and the ComfyUI node code.

## Short answer

1. **Work like an anime director, not like a video prompter.** Lock designs, board every cut, draw the start frame (and the end frame where the pose matters), then let H3 do only the in-betweens [S32].
2. **Anime looks wrong mainly because of timing.** H3 tends to change the picture every frame. The biggest quality gain is a small script that holds drawings on 2s or 3s, not another model [S29, S30, S33].
3. **Many cuts need no video model.** Held drawings, pans over a painted background, speed lines and title cards are ffmpeg/Pillow work. This is authentic limited animation and saves most of the GPU time.
4. **One real model gap: the H3 FL2VA file.** `models.json` has only the reference version (Ref2VA and FastH3 OmniRef). In one community test Ref2VA only drifted toward a supplied frame (16 dB), while FL2VA landed on it (26 dB) [S49].
5. **Do not add an anime image model yet.** Test H3-Image first. Add Anima only if it fails the style test in section 5.
6. **Start with an opening or a 1-3 minute short.** A one-person 21-minute episode took about 400 shots and 75 hours, using paid cloud models [S33].

## 1. Sources

51 pages opened and read; 2 of them (S24, S27) were abstract pages only.

| # | Title and URL | Date | What it shows | What we take |
|---|---|---|---|---|
| S1 | [MiniMax H3 in ComfyUI](https://docs.comfy.org/tutorials/video/minimax/minimax-h3) | 2026 | 24 fps, 17k+5 frame grid, trained range 124-362 frames, 768 px short edge; speech needs 12+ steps; reference shots about 25 steps; chained clips degrade | Generation limits, draft/final settings |
| S2 | [H3 Multiframe](https://docs.comfy.org/tutorials/video/minimax/minimax-h3-multiframe) | 2026 | Add Guide places images and audio at a chosen frame | Mid-shot key poses |
| S3 | [H3 reference prompt guide](https://huggingface.co/MiniMaxAI/MiniMax-H3/blob/main/docs/VIDEO_PROMPT_WRITING_GUIDE_ref_en.md) | 2026 | Six fixed sections, `<Subject N>`, `(S1)` speakers, `<d>[Japanese] ...</d>` | Prompt compiler |
| S4 | [H3 base prompt guide](https://huggingface.co/MiniMaxAI/MiniMax-H3/blob/main/docs/VIDEO_PROMPT_WRITING_GUIDE_base_en.md) | 2026 | Three fields; first/last-frame rules; `2D-animated` is a named style; camera words | Prompt compiler |
| S5 | [H3 model card](https://huggingface.co/MiniMaxAI/MiniMax-H3) and its LICENSE | 2026 | Japanese and English among 11 stable languages; licence excludes EU, UK, South Korea, USA | Language and licence limits |
| S6 | [MiniMax-H3-Image](https://github.com/MiniMax-AI/MiniMax-H3-Image) | Nov 2026 | Up to 16 references, 6 steps, no negatives, no mask inpainting; character-sheet examples; anime not named | Design and keyframe tool |
| S7 | [Awesome H3 integrations](https://github.com/MiniMax-AI/awesome-minimax-h3-integration) | 2026 | Index of LoRAs, trainers, continuity tools | Checked for ready-made anime tools |
| S8 | [H3 local film workflows](https://gachoki.com/minimax-h3-free-local-ai-film-workflows/) | 2026-10-29 | How the anime short *Shibuwaka* was made with H3 only; generated music mostly missed | Proof the model family can do it |
| S9 | [Mickmumpitz anime workflow pack](https://mickmumpitz.ai/posts/make-your-own-ai-173637693?synced=1) | Oct 2026 | Sheets, turnaround, environments, voice, video, upscale; voice line made once and reused | Stage order |
| S10 | [H3-Image anime test on 12 GB](https://note.com/sepiablue/n/ne1c8f2a8afe0?hl=en) | 2026-11-12 | RTX 4070: 18 s per new image, 34 s per edit at 1664x2432; faces held in edits; plain text-to-image style "a bit subtle" | H3-Image is practical here |
| S11 | [Three-view sheet to 3 scenes](https://note.com/sepiablue/n/nc8f22535aa52?hl=en) | 2026-09-27 | Each keyframe edited from the master, not from the previous one; sheet text and borders leak; audio breaks at joins | Keyframe rule, clean sheets |
| S12 | [H3 reference LoRA on 12 GB](https://note.com/sepiablue/n/n67e809a90956?hl=en) | 2026-08-16 | 1,000 steps in 2 h 51 min, 7.4 GB VRAM; almost no gain over references | No character LoRA |
| S13 | [H3 text-to-video LoRA, musubi-tuner](https://note.com/sepiablue/n/nc1ce412d6ea2?hl=en) | 2026 | 1,000 steps in 2 h 45 min, 6.5 GB VRAM; weak for video identity | Same |
| S14 | [Anima LoRA on 12 GB](https://note.com/sepiablue/n/nf6cb2520d2a2?hl=en) | 2026-05-17 | About 20 images, 4,000 steps, 3 h, 8.5 GB; style carried over; 512 px data gave flat results | LoRA fallback is feasible |
| S15 | [Anima model card](https://huggingface.co/circlestone-labs/Anima) | updated 2026-12-02 | Base, Aesthetic, Turbo; tags plus sentences; non-commercial; train on Base | Optional model |
| S16 | [Anima in ComfyUI](https://docs.comfy.org/tutorials/image/anima/anima) | 2026 | Native support, text-to-image only | Optional model |
| S17 | [sd-scripts Anima training](https://raw.githubusercontent.com/kohya-ss/sd-scripts/main/docs/anima_train_network.md) | 2026 | 6.5-9.6 GB at 1 MP; Windows worker fix | LoRA settings |
| S18 | [H3-Image against WAI-Anima and WAI-Illustrious](https://lilting.ch/en/articles/minimax-h3-image-gguf-m1-max) | Nov 2026 | H3-Image: better palette control and face-preserving edits, good hands at 4 MP, bad at 1 MP; style wanders by seed | Use 4 MP, fix style with references |
| S19 | [Anima or Illustrious?](https://note.com/iolite377/n/ncb7371e6128c?hl=en) | Dec 2026 | Anima 4/5 on two characters, Illustrious 5/5 on running poses; 5 images each | Neither wins outright |
| S20 | [Anima IP-Adapter and line-art control](https://note.com/ai_on_desk/n/n95177c63c942?hl=en) | 2026 | Works on 8 GB, but line art carries hair and accessories over | Extra parts H3-Image does not need |
| S21 | [Index-AniSora](https://github.com/bilibili/Index-anisora) | last update 2025-10-31 | V3.2 on Wan2.2, 8 steps; V3.1 12 GB build | Older, silent; not added |
| S22 | [AniSora paper](https://arxiv.org/html/2412.10255) | Dec 2024 | General video scores fail on animation; mask-based character score; high motion can hide distortion | Check design |
| S23 | [AniMatrix](https://arxiv.org/html/2605.03652) (part) | May 2026 | Four control axes: style, motion, camera, effects; physics-trained models flatten exaggeration; no weights found | Shot fields, review scorecard |
| S24 | [ToonComposer](https://arxiv.org/abs/2508.10881) (abstract) | 2025-08-14 | Merges in-betweening and colouring from sparse sketches | Supports merging those stages |
| S25 | [Iroha](https://arxiv.org/html/2612.19348) (part) | Dec 2026 | Paint-bucket colouring, 95.1% of regions right on production cuts | Only for hand-drawn line art |
| S26 | [ToonCrafter](https://github.com/ToonCrafter/ToonCrafter) | May 2024 | 512x320, 16 frames | Obsolete for us |
| S27 | [AniME agents](https://arxiv.org/abs/2508.18781) (abstract) | Aug-Oct 2025 | Director agent with global memory plus specialist agents | One project state file |
| S28 | [H3 keyframe-animation adapters](https://huggingface.co/alvdansen/h3-keyframe-animation) | Aug-Sep 2026 | Three 1.88 GB LoRAs; need the unpruned model; warns against turbo for linework | Too large here; keep the lesson |
| S29 | [Animating on Twos](https://alvdansen.github.io/animating-on-twos/) | Aug 2026 | Cadence drifts between styles; how to measure held-frame runs; silent failures | Cadence check |
| S30 | [H3-AnimeCadence](https://github.com/tazmannner/ComfyUI-H3-AnimeCadence) and `cadence_analyze.py` | 2026 | Auto 2s/3s hold, camera problem, H3 VAE preserves twos; 20 stars, judged by eye | Method, reimplemented small |
| S31 | [Looping Sketch Anime LoRA](https://huggingface.co/Inner-Reflections/MiniMax-H3-Looping-Sketch-Anime) | 2026-08-11 | 0.6 GB sketch look, no licence stated | Optional look, not needed |
| S32 | [AI anime pipeline](https://www.screenweaver.ai/blog/ai-anime-production-pipeline) (vendor) | 2026-09-24 | Studio stage to AI stage mapping; 12 fps action, 8 fps dialogue; plates reused | Pipeline shape |
| S33 | [How to make anime with AI](https://www.screenweaver.ai/ja/blog/how-to-make-anime-with-ai) (vendor, Japanese) | 2026 | *Lost Garden* ep. 2: 21 min, about 400 shots, 75 h, 2.4 board tries per frame | Planning numbers |
| S34 | [Anime opening guide](https://www.screenweaver.ai/blog/how-to-make-an-anime-opening-with-ai) (vendor) | 2026-11-26 | 90 s map, 25-35 cuts, bar-length arithmetic | Opening template |
| S35 | [15-second storyboard case](https://mkanime.ai/guides/15-second-ai-anime-storyboard-case-study) (vendor) | 2026-08-09 | Fix errors on the board; video still departs from panels | Approval gate |
| S36 | [minmaxh3 experiments](https://github.com/umeki0428/minmaxh3) | 2026 | Manga page to 10 s, 7-cut board; loop prompts | Board format, loops |
| S37 | [h3-storyboard-skill](https://github.com/phileiny/h3-storyboard-skill) | 2026 | One beat per 2-3 s shot; last 1.2-1.7 s of a clip degrades; too many face orders are dropped | Shot limits, tail trim |
| S38 | [H3 Reddit roundup](https://astorie.ai/blog/minimaxh3-reddit-review) | 2026 | One user: H3 references help anime, Wan crisper on mecha | Mecha is a risk |
| S39 | [Lip sync to existing audio](https://note.com/gakushiai/n/n05b95dff9dfe) (Japanese) | 2026 | Add Guide audio at frame 0 drives an anime mouth; 141 frames took about 12 min at 4 steps | Voice-first method |
| S40 | [Improving Japanese lines in H3](https://www.hkmc-ailab.com/minimax-h3-naturalpronunciation/) (Japanese) | 2026 | Kana respelling mostly failed; exact-line audio worked | Do not let H3 invent key lines |
| S41 | [H3 examples: anime and MV](https://hintor.dev/minimax-h3-video-examples/) (Japanese) | Oct 2026 | Sung lyrics did not match; label text broke | Text and lyrics are added in edit |
| S42 | [OmniVoice card](https://huggingface.co/k2-fsa/OmniVoice), [README](https://raw.githubusercontent.com/k2-fsa/OmniVoice/master/README.md), [languages](https://raw.githubusercontent.com/k2-fsa/OmniVoice/master/docs/languages.md) | updated 2026-11-20 | Japanese 36,914 h, English 206,061 h; 3-10 s reference; exact `duration`; cross-language accent; weights CC-BY-NC | Voice rules |
| S43 | [Beat This!](https://github.com/CPJKU/beat_this) | 2024+ | Beats and downbeats; 8.1 or 78 MB; MIT; runs on CPU | Beat map |
| S44 | [Real-ESRGAN anime video model](https://github.com/xinntao/Real-ESRGAN/blob/master/docs/anime_video_model.md) | 2022 | Official anime video upscaler, x1-x4 | Tiny upscale alternative |
| S45 | [Upscaling anime](https://seedvr2.net/blog/upscale-anime-and-game-recordings) (vendor) | 2026-12-11 | Halos on ink lines; stop at 2x | Upscale cap |
| S46 | [SeedVR2 "anime" workflow](https://www.floyo.ai/workflows/seedvr2-video-upscaler-for-anime-qv0fa8y62lvd) (vendor) | 2026 | Oversharpens clean clips; small batches flicker | Upscale settings |
| S47 | [SeedVR2 in ComfyUI](https://www.ainvfx.com/blog/one-step-4k-video-upscaling-and-beyond-for-free-in-comfyui-with-seedvr2/) | Jul 2025, updated Nov 2026 | Use native nodes; soften with a smaller step plus resize | Upscale settings |
| S48 | [Anime production overview](https://animeanalytica.com/crafting-worlds-the-intricate-art-industry-of-anime-production/) | undated | Fifteen studio stages and who checks | Real pipeline |
| S49 | [H3 multishot workflow notes](https://huggingface.co/joeygambino/MiniMax-H3-Multishot-Workflow) (part) | Aug 2026 | FL2VA 26.35 dB, Ref2VA 16.15 dB against the same frame | FL2VA is needed |
| S50 | [FastH3 Omni card](https://huggingface.co/FastVideo/FastH3-Omni-NVFP4-QAD-Comfy) | 2026 | 8 steps; text and reference tasks; first/last frame not mentioned | Draft model |
| S51 | [Anime, Wikipedia](https://en.wikipedia.org/wiki/Anime#Production) (part) | live | Picture normally comes before voice; limited animation is an artistic choice | Background |

File sizes in section 5 come from the Hugging Face file API and the GitHub download header, read on 2026-12-27.

## 2. Pipeline

### Which studio stages still matter

| Studio stage | With H3 | Why |
|---|---|---|
| Series composition, script | **Keep** | Claude's main job |
| Character, prop, background design | **Keep, more important** | References are the only identity lock |
| Colour design | **Keep as data** | Allows an automatic colour check |
| E-konte (storyboard) | **Keep, most important** | Cheapest place to fix mistakes |
| Layout | **Merge with the first key frame** | One start frame fixes camera, pose and background |
| Key animation | **Keep as start/end/mid frames** | You control poses; the model only fills |
| Animation-director correction | **Keep as an edit pass** | H3-Image pulls a frame back to the sheet |
| In-betweens, paint | **Handed to H3** | Its real contribution |
| Compositing | **Keep** | Camera, effects, holds, text, grain |
| Voice | **Move before animation** | Studios usually record after picture [S51], but H3 follows supplied audio [S39] |
| Music, effects, edit | **Keep** | Openings start from the song |

### Stages in order

Suggested file names. "User" marks an approval.

| # | Stage | Input | Output | Tool | Automatic check | Retry | User |
|---|---|---|---|---|---|---|---|
| 0 | Style test | 3 sample prompts, references | `style/style.json`, `style/plate_*.png` | H3-Image at about 4 MP | Palette within limits; Claude reads line weight and shading against the brief | 4 seeds, then change references | **Yes: the look** |
| 1 | Series and script | Idea | `story/series.md`, `story/ep01.json` | Claude | Every scene has cast, place, time, purpose; reading time fits | Rewrite | **Yes: script** |
| 2 | Design sheets | Script, style plate | `design/<id>/` front, 3/4, side, back, face crop, expressions; `sheet.json` | H3-Image edits from one master | No text or borders; SAM finds one figure; colours match key | 3 tries per view, always from the master | **Yes: cast** |
| 3 | Background plates | Script, style | `design/bg/<place>_<time>.png`, wider than frame | H3-Image | No people; right size; palette | 3 tries | With stage 2 |
| 4 | Song (openings, endings, inserts) | Lyrics, mood | `music/song.wav`, `music/beats.json` | YuE2, beat tracker | Length, no clipping, steady bars; Whisper compares lyrics | 4 seeds | **Yes: song** |
| 5 | E-konte | Script, sheets, beats | `board/shots.json`, `board/ekonte.html`, `board/c###.png` | Claude, H3-Image at low size | Schema; one beat per shot; durations sum; bar grid for openings | 2-3 tries per panel | |
| 6 | Voice | Script lines | `voice/<line>.wav`, `voice/lines.json` | OmniVoice | Whisper text match; length within the cut; peak level | 4 takes, then reword | **Yes: one sample per character** |
| 7 | Animatic | Panels, temp voice, song | `edit/animatic.mp4` | ffmpeg | Exact frame total; no gaps | Edit `shots.json` | **Yes: the main gate** |
| 8 | Layout and key frames | Panel, sheet, plate | `keys/c###_a.png`, `_b.png`, optional `_m.png` | H3-Image edit | Colour difference by region; pose; correct cast count | 3 tries, then simplify the shot | Contact sheet |
| 9 | Animation | Keys, references, voice | `takes/c###_t##.mp4` | H3 (route below) | First/last frame match; frame count; identity; flicker; speech; tail | 2 drafts, 2 finals, then change the plan | |
| 10 | Cadence | Best take | `held/c###.mkv` plus `held/c###.json` | `cadence` script | Share of 2s/3s; no lost impact frame | Change 2/3 or phase | |
| 11 | Upscale | Unique drawings | `up/c###/` | SeedVR2 or anime upscaler | Halo, colour shift, flicker against source | Lower scale | |
| 12 | Compositing | Layers, plates, effects | `comp/c###.mkv` | ffmpeg, Pillow/NumPy, SAM, BiRefNet | Edge fringe; camera is smooth at 24 fps | Fix the layer only | |
| 13 | Sound | Edit, voice, song | `sound/*.wav`, `mix.wav` | Stable Audio 3, ffmpeg | Loudness, peak, voice above music | 3 takes per effect | |
| 14 | Edit and delivery | All of it | `out/<title>.mp4` | ffmpeg | Exact frames, loudness, black/freeze list compared with planned holds, spelling | Regenerate only failed cuts | **Yes: final** |

**General retry rule:** never repeat an identical job. First change the seed, then the references, then simplify the shot, then use a still-based route. One practitioner says a shot needing 6-8 tries usually lacks a reference or should not exist [S33].

### Choose the cheapest route for each cut

| Route | Use for | How |
|---|---|---|
| `still` | Reaction, scenery, title, impact | One drawing, held, optional blink overlay. No video model |
| `pan` | Establishing shot, reveal, slow push | Large still moved in ffmpeg at 24 fps |
| `cel` | Character moves, camera moves | H3 with a locked camera, character cut out, held on 2s/3s, plate moved at 24 fps |
| `loop` | Hair, breathing, walking, rain | H3 with the same first and last frame, as in S36 |
| `talk` | Spoken close-up | Voice first, audio placed at frame 0 with Add Guide [S39] |
| `full` | Fights, camera turning around a character | H3 full frame; keep these few |

For a talk cut, a still head with a separate mouth layer is the traditional alternative [S32]. It would need its own mouth-placement tool, so do not build it first.

### Which H3 mode

| Need | Mode |
|---|---|
| Must begin or end exactly on my drawing | `--first`, `--last` with FastH3 OmniRef, the only model here (8 fixed steps) |
| Same character in a new angle or cut | the same model with face crop, body view, costume, plate as `<Picture n>` |
| Exact voice timing | Add Guide audio at frame 0. `--say` does it |
| Cheap movement test | 864x480 |
| Final with clean lines | 1344x768 with the seed of the passed draft; no other steps, no LoRA |

- H3 was trained on about 5-15 s, but anime cuts often last 2-3 s [S33]. Generate 124 frames and trim; several cuts in one clip only in a draft (`toony/order`).
- Plan the useful action before the last 1.5 s, because the end tends to degrade [S37].
- Valid frame counts are 124, 141, 158, 175 and so on. Pad voice with silence to the chosen length.

### Timing rules

| Content | Hold | Drawings per second |
|---|---|---|
| Fast action, effects | 2s (1s for the few fastest moments) | 12 |
| Talking, walking | 3s | 8 |
| Reaction, pose | Held drawing | 0, with a blink or hair loop |
| Camera and background move | Always 1s | 24 |
| Impact | 1-3 frame flash or smear, then a hold | listed by hand |

The 12 and 8 values are from S32. Frame interpolation (RIFE/FILM) does the opposite of what we want, so it is not part of the anime route.

**How `cadence` should work** (method from S29 and S30, short enough to write ourselves):
1. Split at cuts; never hold across a cut.
2. Measure change between frames, with a limit relative to that clip's own motion. The S30 tool uses 25% of the clip's 90th percentile, with a small floor.
3. Try 2s and 3s at each start position and choose the best fit.
4. Keep the sharpest frame of each group, except listed impact frames.
5. Write the unique drawings and an exposure list.

**Order:** hold, upscale only the unique drawings, repeat them, then add camera, bloom and grain. This makes held frames truly identical and cuts upscale work to a half or a third. How well SeedVR2 handles a 12 or 8 fps drawing sequence is **UNVERIFIED**; compare with upscaling first.

### Effects and camera

- Make speed lines, focus lines, impact flashes, shake, light rays, bloom, letterbox and title cards in code. Prompted effects tend to look photographic [S32].
- Reuse one plate for all cuts in the same place [S32].
- H3 at 1344x768 upscaled 2x gives 2688x1536: room for a 1.4x move inside 1080p.
- Generated titles and logos are unreliable [S34, S41]; draw them with a font.

### Openings and endings

1. Approve the song first. Cut a 90 s version (2,160 frames). An 89 s broadcast length was only seen in a search result: **UNVERIFIED**, and irrelevant for personal use.
2. Run the beat tracker and correct bar 1 by ear if needed.
3. Bar length = 240 / BPM seconds in 4/4 [S34].
4. Plan 25-35 cuts: one per bar in the verse, one per half bar in the chorus [S34].
5. Convert each cut to a whole frame from the song start, never by adding rounded lengths. This prevents drift.
6. Put the *hit* on the beat (`hit_frame`), not only the cut.
7. Mute H3 audio. Do not show close-up singing unless the vocal is fed in as audio; H3 did not follow written lyrics [S41].
8. An ending can be a few stills, one long pan, one loop and scrolling credits.

### Voice

- **OmniVoice speaks, H3 animates.** Use a 3-10 s reference in the *same language* as the line; otherwise the accent carries over [S42]. Each character therefore needs separate Japanese and English references.
- `duration` sets an exact length, useful for dubbing [S42]. Mild changes only; squeezing sounds wrong.
- No emotion tags beyond sounds such as `[laughter]` and `[sigh]` were documented [S42]. Keep separate calm, angry, sad and shouting references per character. That emotion transfers from the reference is **UNVERIFIED**.
- For the final mix, replace H3's speech with the original OmniVoice file, aligned at frame 0. Reference audio alone changed pitch and timbre in one test [S37].
- Whisper can catch wrong words, not wrong Japanese pitch accent. For Japanese, compare readings instead of kanji. A Japanese speaker must judge accent.
- Clone only voices the user may use. Licences and model terms forbid impersonation [S5, S42].

### Realistic time

S39 measured about 12 minutes for a 5.9 s, 768x1344, 4-step clip on an RTX 5060 Ti 16 GB. This laptop is **not measured**. Using that rate only to show scale:

| Project | H3 clips | Tries | GPU time |
|---|---|---|---|
| 90 s opening | 15 | 2.5 | about 7.5 h |
| 3 min short | 25 | 2.5 | about 12.5 h |
| 21 min episode | 200 | 2.5 | about 100 h |

Quality runs with 20-25 steps take longer. The kit needs a resumable overnight queue, and at least half of episode cuts should use `still` or `pan`.

## 3. Data files beyond a normal film project

| File | Holds |
|---|---|
| `style/style.json` | Line colour and weight, shadow steps, highlight rule, palette, approved plates, fixed style sentence |
| `design/<id>/sheet.json` | Name, height ratio, views, hair-clump names, accessories with side (left/right), forbidden changes, voice ids |
| `design/<id>/colors.json` | Colour key by region: skin, hair, eyes, each garment; base and shadow; day, sunset, night |
| `design/<id>/expressions/` | Neutral, happy, angry, sad, surprised, eyes closed, mouth shapes |
| `design/heights.png` | Cast line-up for scale |
| `design/bg/bg.json` | Plate, time of day, light direction, horizon, safe camera area |
| `board/shots.json` | Main file; example below |
| `timing/c###.json` | Exposure sheet: which drawing appears on which frame |
| `music/beats.json` | Beats, bars, sections, BPM |
| `takes/log.jsonl` | Model, seed, steps, prompt, references with hashes, checks, chosen or rejected |

```json
{"id":"c012","scene":"s03","start_frame":864,"frames":60,"route":"cel",
 "size":"close-up","angle":"low","beat":"Aki notices the letter",
 "cast":["aki"],"costume":{"aki":"school"},"bg":"classroom_sunset",
 "key_a":"keys/c012_a.png","key_b":"keys/c012_b.png",
 "hold":3,"hold_scope":"character","impact_frames":[],
 "camera":{"type":"push","from":1.0,"to":1.08,"ease":"inout"},
 "fx":["dust"],"line":"aki_007","sfx":["paper rustle"],
 "hit_frame":null,"mode":"fl2va","gen_frames":124,"status":"keys_ok"}
```

- Keep `start_frame` and `frames` as whole numbers; seconds are derived.
- Sheet pictures passed to a model must have no labels, borders or colour chips, because these leak into the result [S11]. Keep chips in JSON.
- Each character's reference pack: 3/4 view, face close-up, full body, and a back view when needed. A face crop as a second reference helps [S8].

## 4. Scripts and verbs

Shared with normal film work: `image`, `edit`, `video`, `voice`, `song`, `sfx`, `mask`, `cutout`, `upscale`, `transcribe`, `mix`, `assemble`, `queue`, `status`.

**Anime-specific:**

| Verb | Does | New dependency | Priority |
|---|---|---|---|
| `sheet` | Master image to views, expressions, colour key | None | 1 |
| `board` | Validates `shots.json`, builds e-konte page and animatic | None | 1 |
| `prompt` | Builds exact H3 prompt sections from shot data | None | 1 |
| `cadence` | Measures and applies 2s/3s; writes exposure sheet | NumPy, ffmpeg | 1 |
| `camera` | Pan, push, shake, parallax over stills or cels at 24 fps | ffmpeg | 1 |
| `check` | All automatic checks below; JSON pass/fail plus contact sheet | NumPy, SAM | 1 |
| `beats` | Song to `beats.json`; snaps cuts to frames | Beat tracker | 2 |
| `fx` | Speed lines, focus lines, flash, rays, bloom, grain, titles | Pillow, NumPy | 2 |
| `comp` | Character over plate, light match, holds | ffmpeg, NumPy | 2 |

These can be a few files. `camera`, `fx` and `comp` can share one, and `beats` can live with the music tool. Do not install the custom node packs: the useful part of S30 is small, and the project is young.

### Checks

| Check | Method | Starting limit |
|---|---|---|
| Key-frame match | PSNR of first/last frame against the key | At least 22 dB for FL2VA; S49 measured 26 |
| Colour drift | SAM region median, Lab difference from the scene's key | At most 8 |
| Identity | Claude compares a crop grid with the sheet using a fixed list | No failed item |
| Cadence | Share of held runs at the planned count; character tiles only on camera moves | At least 85% |
| Flicker | Change in regions meant to be still | Under the clip's noise level x2 |
| Smear | Line sharpness in fast frames against calm frames | Below 0.5 means look at it |
| Tail | Same checks on the last 36 frames | Trim or retry |
| Speech | Whisper text against script | 90% characters (JA), 90% words (EN) |
| Halo | Bright overshoot beside dark lines, before and after upscale | No more than 10% increase |
| Beat hit | Planned hit against `beats.json` | Within 1 frame |

Generic video scores are poor judges: some ranked weak animation above real animation [S22], and one paper dropped FVD and CLIP because they ran opposite to human opinion on anime [S23]. Also, a freeze detector will flag good anime. It must read the planned holds.

## 5. Model gaps

| Gap | Recommendation | Size and VRAM | Source |
|---|---|---|---|
| Exact start/end frames | **Add H3 FL2VA** (same family, no new pipeline) | NVFP4 12.53 GB, same size as the chosen Ref2VA file; needs offload on 12 GB. Official but larger: 15.98 GB `w6a8` | [Abiray](https://huggingface.co/Abiray/Minimax-H3-nvfp4-INT4-INT8-Convrot) (repo already in `models.json`) or [Comfy-Org](https://huggingface.co/Comfy-Org/MiniMax-H3) |
| Bars and downbeats | **Add Beat This! small** when openings start | 8.1 MB (full 78 MB), CPU | [CPJKU/beat_this](https://github.com/CPJKU/beat_this) |
| Clean anime upscale | **Test `realesr-animevideov3`** beside SeedVR2 | 2.5 MB; VRAM not published, expected small | [xinntao/Real-ESRGAN](https://github.com/xinntao/Real-ESRGAN/blob/master/docs/anime_video_model.md) |
| Anime still images | **None now.** Fallback: Anima Aesthetic or Turbo | 4.18 GB + 1.19 GB encoder + 0.25 GB VAE = 5.6 GB; about 6.5-7.6 GB rise seen on a 5090 [S19] | [circlestone-labs/Anima](https://huggingface.co/circlestone-labs/Anima) |
| Illustrious / NoobAI type | **None** | - | [S19] |
| Anime video model (AniSora) | **None.** No audio listed, last release 2025 | - | [S21] |
| In-between model (ToonCrafter) | **None.** 512x320, 16 frames | - | [S26] |
| On-twos LoRA | **None.** Needs the unpruned model (34.04 GB int8), non-turbo | 1.88 GB each | [S28] |
| Colouring | **None.** Look at Iroha only if the user draws line art | - | [S25] |
| Line-art or pose control | Start frames cover most of it; exact movement: `media.py video make --guide` (H3 Fun ControlNet 2.0, 4.53 GB), not yet tried on drawn figures | - | [Comfy-Org](https://huggingface.co/Comfy-Org/MiniMax-H3) |
| Anime voice | **None.** Test OmniVoice first | - | [S42] |

**FL2VA in detail.** H3's Add Guide node can also place frames with the Ref2VA file [S2], so the gap is precision, not a missing function. The dB figures come from one author and one frame. If disk space is tight, first test Ref2VA with Add Guide on five cuts.

**H3-Image and anime.** The evidence is good for editing and identity, mixed for style:
- It kept faces across nine edits [S10] and kept palette and accessories better than Anima variants [S18].
- Its style wanders between flat cel and painterly by seed [S18]. Always attach the approved style plate.
- Use about 4 MP. Hands broke at 832x1216 [S18].

**When to add Anima.** Run 20 H3-Image pictures: 5 characters, 5 two-person shots, 5 action poses, 5 night scenes. Add Anima only if fewer than 14 pass the user's eye with style references attached. Use it only to invent the look, then edit in H3-Image. Its licence is non-commercial for the model.

**LoRA training on 12 GB**

| LoRA | Practical? | Worth it? |
|---|---|---|
| H3 character | Yes, about 2 h 50 min, 6.5-7.4 GB VRAM [S12, S13] | **No.** References were about as good |
| H3 style from stills | Probably, by the same method | Changes look, not timing [S30] |
| H3 timing from video clips | **UNVERIFIED** on 12 GB | One author got about 98% twos [S30]; hardware not given |
| H3-Image style | **UNVERIFIED** on 12 GB | Only after references fail |
| Anima style | Yes, about 3 h, 8.5 GB [S14] | Only if Anima is added |

Recommendation: no training in version 1. A trainer also brings its own environment and, for H3, about 40 GB of files.

**SeedVR2 or an anime upscaler?** I found no fair test on anime video. Vendor pages warn that SeedVR2 can put halos on ink lines and oversharpen clean clips [S45, S46]. The anime model works frame by frame, so shimmer is its risk. Test both on three held clips at 2x; choose one by eye. Never go to 4x for anime from 768p.

## 6. Known failures

| Failure | Avoid it by |
|---|---|
| Too smooth, looks traced | Hold on 2s/3s after generation [S32, S33] |
| Holding makes the camera stutter | Hold only the character; move plate at 24 fps [S30] |
| An impact flash disappears | List impact frames; use first-frame pick there [S30] |
| Character drifts through a chain | Edit every key from the master, never the previous result [S11]; prefer hard cuts to continuation [S1] |
| Costume or accessory swaps side | Back view, left/right notes, checklist |
| Sheet labels appear in the scene | Clean single views, no text or borders [S11] |
| Anime figure on photographic background | Painted plate as reference; separate layers [S11, S32] |
| Several actions in one shot, some ignored | One beat per shot [S33, S37] |
| Face morphs like rubber between emotions | Close eyes, change, reopen; or cut [S37] |
| End of clip melts | Trim the last 1.5 s [S37] |
| Turbo damages lines or voice | Turbo for drafts; normal steps for finals [S1, S28] |
| Japanese line mispronounced | Exact voice file first; kana respelling mostly failed [S40] |
| Written lyrics not sung | Song from YuE2; avoid singing close-ups [S41] |
| Music changes at each cut | Ask for no music; score the finished edit [S33] |
| Text or logo misspelled | Add text in edit [S34, S41] |
| Rain, leaves or hair frozen | Say how each moves [S11] |
| Reference silently ignored | Use the reference workflow only; run once without references and confirm the result changes [S1, S29] |
| LoRA loads but does nothing | Same-seed on/off comparison; pruned and full files differ [S1, S29] |
| Mecha or complex machines wobble | Stills, pans, short cuts; weak evidence [S38] |
| Upscale halos | Stop at 2x, compare edges, blend with plain resize [S45, S47] |
| GPU hang between large models | One job at a time, watchdog, resume log; one such hang was reported [S39] |
| User approves too late | Main gate is the animatic, before any H3 final |

**Licences:** the H3 licence excludes the EU, UK, South Korea and USA and asks for clear disclosure when generated content is published [S5]. ComfyUI's page says commercial use of local output needs a paid licence [S1]. OmniVoice weights are CC-BY-NC [S42]. Private personal work is the safe case; check again before publishing or earning.

## Build order

1. `prompt`, `cadence`, `camera`, `check`, plus the `shots.json` schema.
2. Five-cut test: one still, one pan, one cel, one talk, one action. Record time, VRAM and pass rate.
3. Decide FL2VA, upscaler and Anima from that test.
4. A 90 s opening. Then a 1-3 minute short. An episode only after both work.

## Open doubts

- H3 speed and memory on this laptop.
- How often H3 already holds on 2s: S30 says its nodes changed little with a locked camera, while S29 and S33 describe drift or smoothness. Measure before applying holds.
- FL2VA against Ref2VA accuracy on anime (one test only).
- SeedVR2 on anime lines, and on 8-12 fps drawing sequences.
- OmniVoice emotion and Japanese accent for acted lines.
- YuE2 for Japanese songs was not researched here.
- I found no working studio's published account of a fully local pipeline. Several workflow sources are tool vendors.
- `realesr-animevideov3` loading in ComfyUI's upscale-model loader is expected but was not run.
