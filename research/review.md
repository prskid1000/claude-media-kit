# Review loop and extra products for the local media kit

Date: 2026-12-27. Research only; no models downloaded, nothing installed.

**How sources were read.** 35 pages were opened. Papers marked (F) were read as raw text, main sections; (P) means only the relevant passages were read; (S) means the page was read through a summarising fetch tool, so exact wording was not seen. Search snippets are not in the table.

**Confidence labels for thresholds**
- **Official**: published by the maker or platform.
- **Study**: measured in a paper, on other data than ours.
- **Tested**: I ran it here on synthetic clips with a known fault.
- **Start value**: my judgement. Calibrate before letting it reject anything on its own.

## Main conclusions

1. **Machines measure, Claude looks, the owner decides taste.** Code is dependable for freezes, black frames, flashes, clicks, silence, loudness and wrong words. It cannot judge meaning.
2. **An AI judge is weak at finding video errors and raises many false alarms.** A clean verdict from Claude is not proof. Every fault it reports needs a second, closer look.
3. **Three attempts per item is the evidence-backed ceiling.** After that, change the method, not the seed.
4. **Keep the best attempt, not the last one.**
5. **No video-judging model should be added.** The strong ones do not fit; the small ones make refinement worse or no better.
6. **Self-written lessons can do harm.** Store measured outcomes, not opinions.

## 1. Sources

| # | Title | URL | Date | What it shows | What we take |
|---|---|---|---|---|---|
| 1 | VBench repository (S) | https://github.com/Vchitect/VBench | news to 03/2026 | 16 dimensions; six work on your own videos: subject and background consistency, motion smoothness, dynamic degree, aesthetic and imaging quality | Copy the cheap ideas, do not install the suite |
| 2 | VBench paper (S, first two thirds) | https://arxiv.org/html/2311.17982 | 11/2023, CVPR 2024 | Flicker is mean pixel difference and is used only on static videos; smoothness is dropped frames compared with interpolated ones; dynamic degree is the top 5% of optical flow | A plain pixel-difference flicker score is misleading on moving shots |
| 3 | VBench-2.0 (S) | https://arxiv.org/html/2503.21755 | 03/2025 | Anatomy uses trained detectors, identity uses ArcFace; the authors say general VLMs are unreliable for anatomy and motion rationality | Identity by face embedding; hands need close crops |
| 4 | Optimising VLM Harnesses to Localise Errors in Generated Videos (F, about 40%) | https://arxiv.org/abs/2611.30673 | v2 24/11/2026 | Best workflow reaches 0.23 F1 (0.34 with a larger budget); zero-shot frontier models 0.17-0.20. Fixed prompts flag 72-100% of real clips as faulty. Best design: scan 2.5 s windows at 4 fps, recheck at 8 fps, drop vague reports, keep the top three | The review procedure in section 2.3 |
| 5 | Spotlight, ECCV 2026 (F) | https://arxiv.org/abs/2511.18102 | v2 20/12/2026 | 600 clips, 1,604 errors. Gemini 2.5 Pro matches 12.6%, humans 26.8%. Of 50 sampled Gemini outputs, 78% were wrong. Raising 2 fps to 8 fps did not help (0.250 to 0.238). Appearing/disappearing objects and anatomy are missed most | More frames is not the fix. Look closer at fewer moments |
| 6 | How Should We Scale Visual Generation at Test Time? (F) | https://arxiv.org/abs/2612.11710 | 07/12/2026 | Images only. More seeds suits simple prompts, colour and texture; targeted edits suit counts, positions and shapes. Seeds share the same mistake. Repeated edits drift. Weak critics such as Qwen3-VL-8B can make results worse | Choose reseed or edit by fault type |
| 7 | CollabVR (S, first 100k characters) | https://arxiv.org/html/2605.08735 | 05/2026 | Second attempt +4.89%, third +1.59%, later under 1% each. Gemini 2.5 Pro catches 65.6% of bad clips; open Qwen models 40-45% | Three attempts, then route to regenerate / split / fall back |
| 8 | VQQA (P) | https://arxiv.org/abs/2603.12310 | 03/2026 | Most gain within four rounds. Picking the best of all rounds beats taking the last by 1.02%. Specific questions beat free critique. A stronger generator passed 80% of prompts first time | Checklist questions; keep best of all; exit early |
| 9 | DiRev (P) | https://arxiv.org/abs/2612.03782 | 12/2026 | Score 86.45 after 3 rounds, 86.52 after 4, 86.55 after 5. Keeping refinement history: 88% success against 84% without | Stop at three; show the agent its earlier attempts |
| 10 | TRAVL / ImplausiBench (P) | https://arxiv.org/abs/2510.07550 | 08/10/2025 | On physically impossible clips, human-scored accuracy was 32.7% for GPT-4o and 41.3% for Gemini 2.5 Pro, against 84.7% and 100% on real ones | Models default to "looks fine" |
| 11 | PhyProbe, NVIDIA (P, abstract and introduction) | https://arxiv.org/abs/2609.38377 | v2 05/11/2026 | A small head on a frozen video encoder beats most earlier physics evaluators | Watch; not adopted. Weights and size not checked |
| 12 | Audio-Visual Speech Representation Expert (P) | https://arxiv.org/html/2405.04327 | 05/2024 | SyncNet lip-sync scores move when the face merely shifts or the crop margin changes | Lip-sync score only for comparing like with like |
| 13 | Reliable Neural-Codec TTS by ASR Self-Verification (F, main results) | https://arxiv.org/html/2606.18323 | 06/2026 | Severe speech failures fell from 5.8% to none seen with 2 takes on ordinary text, and from 26.9% to none seen with 4 on hard text. Rare words the voice cannot say are never fixed by retries. Digits against words distort the error rate | Two takes normally, four if hard, then respell |
| 14 | Best-of-N TTS Evaluation is Confounded by ASR Family (F, first part) | https://arxiv.org/abs/2607.08256 | 07/2026 | Choosing and scoring with the same speech recogniser family overstates the gain | Whisper is a gate, not proof of quality |
| 15 | Reliable Memory from Unstable Growth (F, first half) | https://arxiv.org/html/2610.18427v1 | 10/2026 | A self-written playbook helped in 5 settings and harmed in 4 of 11, by up to 69.6 points. The agent tagged a harmful rule "helpful" 123 times | Keep lessons few, scoped and tested |
| 16 | 3R, ICLR 2026 workshop (P) | https://arxiv.org/abs/2603.01509 | 03/2026 | Retrieving proven prompt parts raised the total score by 7 points | A small library of prompts that worked |
| 17 | Claude vision documentation (P) | https://platform.claude.com/docs/en/build-with-claude/vision | live, 12/2026 | Cost is ceil(w/28) x ceil(h/28). Limits: 2,576 px and 4,784 tokens on newer models, 1,568 and 1,568 on others. Errors rise under 200 px; counting and positions are approximate; it cannot tell whether an image is AI-made | Sheet and crop sizes |
| 18 | framewatch (S) | https://github.com/ayoolasf/framewatch | undated | One timestamped 16-frame sheet, sized in 28 px steps, cached with a short brief; follow-ups reuse the brief | Same pattern |
| 19 | video-watch (S) | https://github.com/ridelink0/video-watch | undated | Even spacing by default; says openly when scene detection found nothing | Report what was not checked |
| 20 | CCIP documentation (S) | https://dghs-imgutils.deepghs.org/main/api_doc/metrics/ccip.html | v0.19.0 | Drawn-character difference score; default threshold 0.178; one character per image | Drawn identity check |
| 21 | OpenCV face tutorial (F) | https://docs.opencv.org/4.x/d0/dd4/tutorial_dnn_face.html (read from the GitHub source; the site returned 403) | live | YuNet and SFace; cosine threshold 0.363 on LFW, but 0.212-0.340 on harder sets | Photoreal identity check |
| 22 | PySceneDetect detectors (S) | https://www.scenedetect.com/docs/latest/api/detectors.html | v0.7.4 | Content threshold 27, adaptive 3.0 | Not needed; ffmpeg does enough |
| 23 | ffmpeg freezedetect (S) | https://ayosec.github.io/ffmpeg-filters-docs/8.0/Filters/Video/freezedetect.html | ffmpeg 8.0 | Defaults: -60 dB and 2 seconds | Default is too slow for short clips |
| 24 | syncnet_python (S) | https://github.com/joonson/syncnet_python | undated | Gives offset, distance and confidence; MIT | Optional lip-sync tool |
| 25 | Netflix English timed text (S) | https://partnerhelp.netflixstudios.com/hc/en-us/articles/217350977-English-USA-Timed-Text-Style-Guide | live | 42 characters a line; 20 characters/s adult, 17 children | Subtitle limits |
| 26 | Netflix general timed text (S) | https://partnerhelp.netflixstudios.com/hc/en-us/articles/215758617-Timed-Text-Style-Guide-General-Requirements | live | 5/6 s minimum, 7 s maximum, two lines | Subtitle limits |
| 27 | Spotify loudness (S) | https://support.spotify.com/us/artists/article/loudness-normalization/ | live | -14 LUFS; true peak under -1 dB, or -2 dB if louder | Music target |
| 28 | Apple Podcasts audio requirements (S) | https://podcasters.apple.com/support/893-audio-requirements | live | -16 LKFS +/-1; peak no higher than -1 dB | Podcast target |
| 29 | ACX requirements, third-party page quoting ACX (S) | https://narratorcheck.com/acx-audio-requirements/ | 2026 | RMS -23 to -18 dB, peak under -3 dB, noise under -60 dB. ACX's own page would not load | Audiobook target |
| 30 | pyVideoTrans (S) | https://github.com/jianchang512/pyvideotrans | live | Recognise, translate, speak, rebuild; supports OmniVoice; GPL-3.0 | Confirms the dubbing chain |
| 31 | VideoLingo (S) | https://github.com/Huanshere/VideoLingo | live | Numbers lack reliable word timing; speed change does not guarantee sync | Dubbing risks |
| 32 | OpenMontage (S) | https://github.com/OpenMontageInc/OpenMontage | live | 11 pipelines; checks before and after rendering; a "slideshow risk" score | Product list and gate order |
| 33 | Awesome AI video for creators (S) | https://github.com/sasateguh/awesome-ai-video-for-creators | 12/2026 | Star counts by type: captions, shorts, dubbing, explainers. Maintainer promotes own services | Weak popularity signal |
| 34 | LAION CLAP model card (S) | https://huggingface.co/laion/clap-htsat-fused | updated 01/2026 | Scores a sound against text labels; Apache-2.0 | Optional sound-effect check |
| 35 | MiniMax H3 on Comfy (S) | https://comfy.org/minimax-h3/ | 2026 | 5-15 s clips, stereo sound, conditions on input audio | Avatars and dubbing may need no extra model |

## 2. Checks

### 2.1 Order

Run cheapest first and stop at the first hard failure: **file, picture code, sound code, small models, Claude's eyes, owner.** Do not spend image tokens on a clip that code has already rejected.

### 2.2 Check table

"Hard" rejects automatically. "Flag" only tells Claude where to look.

| Checked | Method | Library / model | Threshold | Confidence | Cost | On failure |
|---|---|---|---|---|---|---|
| **File is right**: size, fps, length, sound present | Compare with the brief | ffprobe | Exact; length within 1 frame, sound within 40 ms | Start value | Instant | Hard. Re-export, do not regenerate |
| **Black frames** | `blackdetect=d=0.1` | ffmpeg | Any not planned | Start value | Seconds | Hard. Trim or regenerate |
| **Frozen frames** | `freezedetect=n=-60dB:d=0.25` | ffmpeg | Any not planned | Tested: the 2 s default missed a 0.5 s freeze; 0.25 found it, and a clean clip gave none | Seconds | Hard for live action. Flag for anime and slides, where holds are normal |
| **Flash or flicker** | Brightness of a frame against the average of its two neighbours | numpy | Over 6x the clip's own median **and** over 2 of 255 levels | Tested on one flash (38.0 against 0.4 at most in the clean clip); limit is a start value | Seconds | Flag. One frame: repair from neighbours. Many: regenerate |
| **Almost no motion** | Top 5% of optical flow, as in VBench | OpenCV DIS flow | Compare with planned motion | Start value | Seconds | Flag. Strengthen the action in the prompt |
| **Warping** | Move the previous frame by flow, measure what does not match | OpenCV DIS flow | No fixed limit; look at the 3 worst moments | Not validated; occlusion and fast motion raise it too | Seconds | Flag only |
| **Unplanned cut inside a shot** | `scdet=t=10` | ffmpeg | Score over 10 where no cut is planned | Tested: planned cut scored 17.9 | Seconds | Hard after one look. Regenerate |
| **Joins between shots** | Last frame of A against first frame of B: colour shift, SSIM; motion speed and direction either side | OpenCV | Continuous joins only: change under 1.5x normal frame-to-frame change | Start value | Instant | Colour-match, trim 1-3 frames, or use A's last frame to start B |
| **Loop seam** | Last frame against first, same measure; same for the sound wave | numpy | Under 1.5x the normal change | Start value | Instant | Crossfade, or generate with same first and last frame |
| **Sharpness and blocking** | Laplacian variance; `blurdetect`, `blockdetect` | OpenCV, ffmpeg | Compare takes of the same shot only | Start value | Instant | Rank only |
| **Face identity, photoreal** | Face embedding, median over 5-8 sharp frames against 3+ reference pictures | YuNet + SFace in OpenCV | Cosine at least 0.363 same; 0.21-0.36 look; below 0.21 different | Official for photos; side views score lower | Under a second a frame, CPU | Below: stronger reference, closer framing, or regenerate |
| **Character identity, drawn** | Crop one character with SAM 3.1, then CCIP difference | CCIP ONNX | At most 0.178 for the default model | Official for that model; our art styles untested | CPU possible | Same as above. Costume needs Claude |
| **Wrong or missing words** | Whisper transcript against script, both normalised | Whisper turbo + 20 lines of code | WER over 0.5: hard. Over 0.05, or any lost name, number or "not": listen again | 0.5 from study; 0.05 is a start value | Seconds | Next take. Same word fails twice: respell or reword |
| **Repeats and skips** | Insertions and deletions listed separately | Same | Any run of 2+ words | Start value | None extra | Next take |
| **Voice match** | Speaker embedding against reference | WeSpeaker ONNX | None published for this use. Calibrate: 10 good clips, 10 other voices, set the midpoint | Unknown until calibrated | CPU | Shorter lines or a better reference |
| **Loudness** | `ebur128=peak=true` | ffmpeg | Music -14, podcast -16 +/-1 LUFS. Shorts/video -14 is a convention I did not verify | Official for Spotify and Apple | Seconds | Two-pass `loudnorm`; never regenerate |
| **True peak** | Same | ffmpeg | At most -1 dBTP | Official | None extra | Limiter |
| **Audiobook levels** | RMS, peak, noise in pauses | ffmpeg `astats` | -23 to -18 dB; under -3; under -60 | ACX, by third-party quote | Seconds | Gain, limiter, light noise removal |
| **Silence** | `silencedetect=n=-50dB:d=0.5` | ffmpeg | Unplanned gap over 0.5 s; speech 1.5 s | Tested: found a 0.8 s gap; limits are start values | Seconds | Trim, or regenerate if words are missing |
| **Clicks** | Second difference of the wave, peak against median | numpy | Over 25x median | Tested on a plain tone only (8x clean, 19,916x click). Drums will trigger it | Instant | Flag. `adeclick`, or crossfade 10 ms at the join |
| **Clipping** | Runs of 3+ samples at full scale | numpy | Any | Start value | Instant | Lower gain at source and render again |
| **Hiss or hum** | Level in pauses; spectrogram picture | ffmpeg `showspectrumpic` | Over -50 dB general | Start value | One image | `afftdn` lightly, or regenerate |
| **Subtitles** | Count characters, seconds, lines | Plain code | 42 a line, 2 lines, 20 characters/s (17 children), 0.83-7 s | Official (Netflix) | Instant | Reflow or shorten |
| **Lip-sync** | Offset and confidence between takes of the **same** framing | SyncNet, optional | Rank only. Start value: offset within 3 frames | Weak; shifts with face position | GPU, seconds | Regenerate with the voice as input, or cut away from the mouth |
| **Hands, faces, on-screen text** | Full-resolution crops, at least 400 px on the short side | Claude; SAM 3.1 finds the areas | Read text letter by letter against the brief | Judgement | 200-800 tokens a crop | Text: remove it from the prompt and draw it with code. Hands: edit the still, reframe, or cut around |
| **Follows the brief** | Yes/no checklist written **before** generation | Claude, sheet | Every "must" item | Judgement; see 2.3 | About 2,700 tokens a sheet | See section 3 |
| **Physics, objects appearing or vanishing** | Ask about each object: present, same count, same shape? | Claude, sheet then 8 fps close-up | Visible evidence required | Weakest check of all | 1-2 extra sheets | Simplify the action or split the shot |
| **Music or effect is the right kind** | Spectrogram, beat and section energy; CLAP labels if added | numpy; CLAP optional | Ranking only | Weak | CPU | Owner listens |

### 2.3 How Claude should look

1. **Overview sheet.** 16 frames, 4x4, time printed on each. Tested here: 1916 x 1084 px, 2,691 tokens, clearly readable, 0.12 s to make. That is 4 fps for a 4 s clip; for longer clips use 2.5-4 s windows. On a smaller-limit model use 1456 x 819 px (1,560 tokens).
2. **Always include** the first and last frame and every moment code flagged.
3. **Ask narrow questions**, one group at a time: brief, objects, body, text, continuity. Do not ask "is it good?". Evidence is mixed: narrow questions found more errors in Spotlight but also more false ones in source 4.
4. **Second look.** For each suspected fault, open a close-up strip at 8 fps around that moment. Not visible there: drop it.
5. **Report at most three faults**, each with time, object and what is visible. Drop vague reports such as "slight morphing".
6. **Compare takes in both orders** (A/B, then B/A). If the winner changes, it is a tie; use the code scores.
7. **Judge without the story of how it was made.** Show the brief and the picture, not the prompt history. Source 4 cites work where judges accepted most failures when told the run had succeeded.
8. **Control test.** Now and then include a known good clip. If Claude finds "faults" there, its reports are too eager.

**Limit:** none of these papers tested Claude itself. The error rates above come from other models, so treat them as a warning, not a measurement.

Tested sheet command:

```
ffmpeg -i in.mp4 -vf "fps=4,scale=476:-2,drawtext=fontfile='C\:/Windows/Fonts/arial.ttf':text='%{pts\:flt}':x=6:y=6:fontsize=24:fontcolor=white:box=1:boxcolor=black,tile=4x4:padding=4" -frames:v 1 -update 1 sheet.png
```

## 3. Retry and selection rule

**Before generating:** write 3-8 yes/no "must" items. Approve the still picture before animating it; fixing a still is far cheaper than fixing video.

| Item | First batch | Then | Hard limit |
|---|---|---|---|
| Still image | 4 seeds | Best one: up to 2 targeted edits | 4 seeds + 2 edits |
| Video shot | 1 | Fix the named fault, try again | 3 attempts |
| Speech line | 2 takes | 4 if long, or full of names and numbers | 4 takes, then change the words |
| Music | 2 | 1 more with a changed prompt | 3, then the owner chooses |
| Sound effect | 3 | None | 3, then layer or use another prompt |

Image, music and effect counts are my judgement. Video and speech limits come from sources 7, 9 and 13.

**Which fix**

- **Bad luck** (colour, texture, one odd frame): same prompt, new seed.
- **Wrong content** (count, position, shape, missing object): edit, or change one thing in the prompt. New seeds repeat this mistake.
- **Same fault in two attempts**: treat as something the model cannot do this way. Do not spend the third attempt on another seed.
- **Technical** (loudness, peak, black tail, subtitles): repair with code, never regenerate.

**Stop when any is true**

1. All "must" items pass and no hard check fails. Stop at once; do not chase polish.
2. The limit is reached.
3. Two attempts in a row bring no improvement.

**After the limit, choose one:** split into simpler shots; use fixed first and last frames; keep the good part and regenerate only the rest; hide it with framing or a cut; or give the owner the best take with its known fault. Never loop silently.

**Choosing the winner:** remove hard failures; compare all remaining attempts, including the first, against the **original** brief; prefer the most "must" items passed; break ties with identity, then code scores. Do not add everything into one number: in source 8, averaging small scores chose worse than one overall comparison.

## 4. Review report format

One small file per attempt, about 150-250 tokens. Raw numbers stay in a separate file that the agent opens only if needed.

```
shot: s03  try: 2/3  verdict: FIX        # PASS | FIX | REJECT | ASK
must: 4/5  failed: [cup stays in left hand]
hard: ok
flags: flash@2.08s  join s02>s03 1.9x
identity: Mira 0.41 ok
faults:
 - 1.75-2.25s | cup | jumps from left to right hand | seen: closeup_1.png | sure: high
better_than_try_1: yes
fix: start frame with cup on table; remove "passes the cup"
not_checked: lip-sync, physics
sheet: s03_t2.png
```

Rules:
- `not_checked` is compulsory, so silence is never read as a pass.
- Healthy values are omitted.
- A fault without time, object and evidence is not written.
- For a whole project, one line per shot: `s03 t2 FIX cup jumps hands`.

**Keeping context small:** code writes numbers to disk and prints only failures; one sheet per clip, close-ups on demand; after judging, keep the report and drop the pictures; never reopen a passed shot unless a neighbour changes; when many shots need review, let a separate agent look and return only these reports.

## 5. Learning records

**A. Attempts log** (automatic, one JSON line each, never loaded whole):
`date, project, product, model+version, workflow, prompt, seed, settings, references, seconds, checks, faults, verdict, chosen, owner_said`

Record failures as well as wins; otherwise success rates cannot be worked out.

**B. Prompt library** (only for approved results): short prompt pattern, model version, settings, thumbnail, tries needed. Fetch at most 3 close matches.

**C. Lessons** (short, about 30 per model at most):
`rule | applies to | model version | tried with n / worked | tried without n / worked | last checked`

- Start as "unproven". Promote only when attempts **with** the rule pass more often than attempts **without** it, at least 5 each. That number is small and my choice; the paper needed hundreds of runs and tested groups of lessons, so read the result as a hint.
- Never promote because the agent believes it helped.
- An owner correction is a decision, not a guess: apply at once, limited to its project or style unless the owner says otherwise.
- Recheck when a model version changes. Edit single lines; do not rewrite the whole list in one go.

**D. Calibration set:** 10 good and 10 bad examples per product, marked by the owner. Every start value in section 2 should be set from this. **This is the most valuable record to build first.**

## 6. Other products

Ranked by usefulness against extra work. The ranking is my judgement; source 33 is only a weak sign of popularity. "None" means no new model.

| Rank | Product | Existing blocks reused | Extra work | Main risk to check |
|---|---|---|---|---|
| 1 | **Subtitles and transcripts** | Whisper, Claude translation, ffmpeg | Small. None | Names, numbers, reading speed |
| 2 | **Shorts and reels**, new or cut from long video | H3, SAM 3.1 to follow the subject, Whisper, subtitles | Small: vertical reframe, first-3-seconds check | Subject cropped out, captions under app buttons |
| 3 | **Slideshow and photo films** | ffmpeg pan and zoom, SeedVR2, YuE2 or Stable Audio | Small. None | Faces cut off, cuts off the beat |
| 4 | **Thumbnails, posters, covers** | H3-Image, BiRefNet, text drawn by code | Small. None | Spelling; still readable at 200 px |
| 5 | **Explainers** | Claude script, OmniVoice, drawn diagrams, H3-Image, subtitles | Medium: diagram and timing templates | Wrong facts, picture not matching voice |
| 6 | **Audiobooks** | OmniVoice, Whisper check, ffmpeg | Medium: chapters, pronunciation list, resume | Skipped lines, voice drift over hours |
| 7 | **Podcasts**, made or cleaned up | OmniVoice, Whisper, Stable Audio, loudness | Small after audiobooks | Flat delivery, unnatural turn-taking |
| 8 | **Seamless loops** | H3 with matched ends, Stable Audio, seam check | Small. None | Visible or audible seam |
| 9 | **Picture books** | Character references, H3-Image, page layout from manga, PDF | Small after manga | Character drift, text over busy art |
| 10 | **Dubbing and translation** | Whisper, Claude, OmniVoice, H3 for new mouths | Medium-large. Voice/background splitter when no clean track exists | Length mismatch, wrong speaker |
| 11 | **Photo and video restoration** | SeedVR2, SAM 3.1, H3-Image, SFace | Medium: before/after view, faithful mode | **Invented faces.** Always keep the original and compare identity |
| 12 | **Documentaries** | Explainer + photo film + film editing | Medium: source list and claim checks | Generated pictures mistaken for real footage; label them |
| 13 | **Talking avatars** | H3 with voice input, OmniVoice, SFace | Medium. SyncNet optional | Lip-sync, stiff face |
| 14 | **Visual novels** | Character sheets, BiRefNet, voices, music | Large: branching script and game engine | Expressions not matching, story dead ends |
| 15 | **Game assets** | H3-Image, BiRefNet, Stable Audio, tiling code | Large: sheets, exact sizes, engine export | Inconsistent size and angle between frames |

**Build order:** 1, 2, 3, 4 and 8 share one "assemble" tool (timeline, captions, music, export). Next 5, 6 and 7 share one narration tool. Dubbing then mostly combines tools already built.

**Dubbing timing:** first ask Claude for a shorter or longer translation, then change speed by at most about 10% (my judgement), then move the cut. Assign voices per speaker by hand; Whisper does not identify speakers.

**Leave out for now:** visual novels and game assets, until there is a real project. Each is close to a separate product.

**Consent:** clone a voice or animate a real face only with that person's permission.

## 7. Additions

Already on this machine: ffmpeg 8.0.1 with every filter named above, and, in the system Python, OpenCV 5.0.0 with the face classes, NumPy 2.5.3 and onnxruntime 1.30.0.

**Recommended now: 66 MB, or 216 MB with drawn characters**

| Addition | Size | Why code plus Claude is not enough | Licence | Source |
|---|---|---|---|---|
| YuNet face finder | 0.23 MB | Needed to align faces for SFace | Not confirmed; check the repository | https://huggingface.co/opencv/face_detection_yunet |
| SFace identity | 38.7 MB | Small face drift across shots is hard to see and needs a number | Not confirmed; check the repository | https://huggingface.co/opencv/face_recognition_sface |
| WeSpeaker ResNet34 ONNX | 26.5 MB | Claude cannot hear voice drift | CC-BY-4.0 | https://huggingface.co/Wespeaker/wespeaker-voxceleb-resnet34-LM |
| CCIP ONNX, when anime or manga starts | 150.2 MB | Photo face models are not made for drawn faces | OpenRAIL | https://huggingface.co/deepghs/ccip_onnx |

Run CCIP straight from its ONNX file. Its helper package `dghs-imgutils` requires NumPy below 2, which conflicts with the installed 2.5.3. The preprocessing must then be copied exactly from its source code. WeSpeaker likewise needs a matching audio feature step.

**Only when the product is built**

| Addition | Size | For | Source |
|---|---|---|---|
| Demucs htdemucs | 84.1 MB, plus PyTorch | Dubbing over music, and restoring old sound. The repository is no longer actively maintained | https://github.com/adefossez/demucs |
| SyncNet v2 | 54.6 MB, plus face tracking | Ranking avatar or dubbing takes | https://github.com/joonson/syncnet_python |
| CLAP | 614.5 MB | Checking many sound effects against labels | https://huggingface.co/laion/clap-htsat-fused |

**Rejected**

| Option | Reason |
|---|---|
| Qwen3-VL-4B as local judge (8.9 GB) | Similar small models catch only 40-45% of bad clips or worsen refinement; Claude can already look |
| Qwen3-Omni-30B audio describer (about 70 GB) | Far beyond 12 GB VRAM at a useful speed |
| Full VBench suite | Many models, made to rank generators rather than to accept one clip |
| PySceneDetect | ffmpeg `scdet` is enough because planned cuts are already known |

## 8. Open doubts

1. **No threshold is calibrated on this kit's output.** My tests used synthetic patterns, one fault each.
2. **Claude's own hit and false-alarm rates here are unknown.** Measure on the calibration set.
3. **The three-attempt limit** comes from other video models, not H3.
4. **Physics and vanishing objects** remain largely uncheckable. Owner viewing stays necessary for final videos.
5. **Music quality** has no trustworthy automatic score in what I read. Owner listening stays necessary.
6. **H3 lip-sync quality and speed on 12 GB** were not verified. Comfy's page confirms audio conditioning but does not promise lip-sync. Search snippets, not opened, mentioned regional limits in H3's licence; read the licence before publishing anything.
7. **H3-Image editing ability** was assumed for the "edit" step and for restoration; not verified.
8. **SFace on generated or heavily stylised faces** is untested; its own threshold falls to 0.212 on frontal-to-profile pairs.
9. **Whisper invents words on silence or music** (from a search summary, not opened). Run the silence check first.
10. **ACX numbers** should be confirmed on ACX's own page before any submission.

## Crew compared with the industry (2026-12-27, from search excerpts, not full pages)
| Industry role | Ours |
|---|---|
| Producer, showrunner, line producer, post supervisor | main session with `studio.py`, `render.py` |
| Writer, story editor, lyricist | `writer`; second opinion `critic` |
| Script supervisor, script coordinator | `continuity` |
| Director, camera, lighting, storyboard | `director` |
| Production, costume, make-up, character, prop and background design | `artist` |
| Penciller, inker, clean-up, flatter, colourist, colour stylist | `artist` draws, `inker` finishes |
| Title, logo, poster, cover and in-scene graphics | `designer` |
| Animation director, key animator, compositing | `animator` |
| Mangaka, assistants, letterer | `mangaka`; the manga editor's part: `critic` and the owner |
| Casting, voice director, sound designer, mix, mastering | `sound` |
| Composer, arranger, music producer | `music` |
| VFX supervisor, retouch | `effects` |
| Editor, colourist, titles, reels, trailer | `editor` |
| Music supervisor (licences), clearance | `rights` |
Design sources: animationclub.school (pipeline), versedb.com/blog/who-makes-comic-books-creator-roles-explained, en.wikipedia.org/wiki/Letterer, endcredits.pro/film-crew-roles/title-designer, clipstudio.net/how-to-draw/archives/164740 (model sheet views).
Sources: kinter.media/blog/film-crew-roles, weclickk.com/learn/film-crew-roles, kanzenshuu.com/animation-production/positions-and-roles, blog.sakugabooru.com, tsumino-blog.com/what-is-a-tantou-manga-editor, bookriot.com/10-questions-manga-editor-viz-media, originalmachine.com/knowledge/music-credits-glossary, filmdaft.com/what-is-a-writers-room-definition-and-examples, arxiv.org/html/2501.12909 (FilmAgent: 4 roles).
