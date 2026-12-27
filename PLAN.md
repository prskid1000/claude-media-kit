# Media kit plan

Goal: one kit on this PC that makes and edits any image, video, audio, manga or series, start to finish, with local models only.
Based on about 190 sources in `research/*.md`. Status words: done, building, next, later.

## 1. How it fits together
| Layer | What | Status |
|---|---|---|
| Setup | `setup/setup.py`: install, check, patch, update with roll back, test. Pins in `stack.json`, our ComfyUI changes in `patches/<repo>/*.patch` | done |
| Engine | `kitlib/engine.py`: ComfyUI on this PC only, one GPU job at a time, time and memory of each job recorded | done |
| Blocks | `media.py`: make, edit, inpaint, outpaint, mask, cut out, crop, upscale, voice, song, sound, transcribe, cut, mix | done: cut out, crop, voice, sound effects, transcribe, audio and video edits; waiting for models: make, edit, mask, upscale, video, song |
| Eyes and ears | `look.py`: planted-fault tests pass; identity of faces and voices still to add | done, part 1 |
| Library | `lib.py`: characters, costumes, places, props, voices, music, styles; versions, approval, where-used, what a change affects | done |
| Products | `film.py`, `series.py`, `short.py`, `manga.py`, `song.py`; anime is film plus `cadence`, `camera`, `fx` | later, in the order of part 5 |
| Crew | 16 agents, `/produce`, `/screening`, `/learny` | written, not tried |
| Memory | lessons with evidence, estimates, hooks for start, compaction and guard | done |

## 2. One asset library for everything
- A character, place or voice is made once, approved by the owner, then locked. Films, episodes, shorts and manga use the exact version.
- A change makes a new version and lists the shots it affects; nothing is replaced silently.
- Styles are assets too: live action, 3D cartoon, 2D cartoon, anime, stop motion, comic, painted.
- Clothes, wounds, props, places and who knows what are kept as events, so episode 5 remembers episode 1.
- Every shot gets the approved pictures again; no shot learns a face from the shot before it.

## 3. Crew
| Agent | Job | May not |
|---|---|---|
| main session = producer | plan, start agents, ask the owner at the gates | generate in bulk |
| writer | series bible, script, dialogue, lyrics, manga script, reel hooks | approve its own story |
| artist | designs, sheets, places, stills, backgrounds | change a locked asset |
| director | shot list, prompts, video takes | skip the storyboard gate |
| inker | clean lines, flats, shading, tones, palettes | redesign a drawing |
| designer | titles, logos, posters, thumbnails, signs and screens in scenes | let the model write words |
| mangaka | page storyboard, panels, bubbles, lettering, pages | invent character designs |
| animator | anime and cartoon: key poses, timing, takes, layers | skip the storyboard gate |
| music | songs, score, themes | aim at a real artist or song |
| effects | masks, remove, replace, backgrounds, extend, upscale | overwrite a source |
| continuity | people, clothes, props, facts agree between shots, pages, episodes | change anything |
| sound | voices, sound effects, mix | clone a voice without consent on record |
| editor | cut, captions, colour, export | regenerate shots |
| critic | judges work it did not make, against yes/no questions fixed before | edit anything |
| rights | originality and licence check of ideas, designs, songs, names; can block | declare anything legally safe |
| keeper | kit faults, lessons, updates | touch projects |

Thinking work runs in parallel. GPU jobs queue one by one. Agents hand over files, not long messages.

## 4. Learning, context, compaction
- Every try is logged (prompt, seed, settings, time, faults, verdict). A lesson becomes a rule only when tries with it pass more often than tries without it, or when the owner says so.
- Time and memory estimates come from this laptop's own log.
- Notes load by role and topic. Scripts print a short result; numbers stay on disk; one contact sheet per clip.
- Before compaction: project, stage, approvals, running jobs, open faults. After it: `status` rebuilds the rest from disk.

## 5. Build order (each step ends with a real test)
1. Blocks and review, each tested on real files. Compare the H3 variants and keep the winner.
2. Library, crew and memory, with rights checks.
3. Film: 30 seconds, one place, two people, four lines. Settles speed, lip sync and model quality.
4. Shorts and captions. Then five anime cuts, an 8-panel manga test, a 60-second song.
5. Series: 60-second scene and two shorts from the same library, then change a costume and see that only its shots are listed.
6. Explainers, audiobooks, podcasts, dubbing, photo films. Later: visual novels, game assets.

## 6. Owner gates
Script. Characters and places. Storyboard with voices (the main one, before the slow video work). Rough cut. Final. Each can be switched off per project.

## 7. Limits on tries
Still: 4 seeds and 2 edits. Video: 3. Speech: 4, then reword. Song: 8. The same fault twice: change the method. At the limit: best try, fault named, never marked as passed.

## 8. Models
Chosen: H3 video, H3-Image, SAM 3.1, RMBG 2.0, SeedVR2, YuE2, Stable Audio 3 small, OmniVoice, Whisper.
Small additions to consider at their step: YuNet + SFace (39 MB, same face?), WeSpeaker (27 MB, same voice?), CCIP (150 MB, same drawn character?), Demucs (84 MB, stems), Beat This (8 MB, beats), SheetSage2 (1.39 GB, needed for song covers).
Only if a test shows the need: H3 FL2VA (12.5 GB, exact first and last frame), Anima (5.6 GB, anime stills), manga text reading (0.63 GB, translation).

## 9. Known open points
- H3 speed and quality on this laptop: not measured. Estimate from other PCs: about 13 GPU hours for a 3-minute film.
- H3-Image has no official mask inpainting yet: crop, edit, paste back only the masked part.
- The community 4-bit H3 Ref2VA file may be weaker than the official one: compare before the first film.
- The H3 licence excludes the EU, UK, South Korea and the US, outputs included. OmniVoice weights are non-commercial. Fine for private use, a stop sign for publishing.

## 10. What we take from the dev kit
| Dev kit | Media kit |
|---|---|
| ROUTER.md, first matching row wins | same: film, series, short, manga, song, single edit, kit fault |
| agents with "load first", "never", "finish" | the crew of part 3 |
| `crew` skill: messages, handover, decisions, waits | same, shorter |
| `/buildy` (build, review, fix, close) | `/produce`: plan, make, critic, fix (limited tries), owner gate |
| `/testy` | `/screening`: full review of a finished film, episode or book |
| `/learny` and `learn` | same, fed by the attempts log |
| `params` (learned timings) | times and memory per model and size |
| notes by role and topic | same system, own folder |
| guard hook | blocks: changing locked assets, a second GPU job, deleting takes, uploads, cloning a voice without consent |
| PreCompact and after-compaction hooks | same, holding the production's state |
| context check, big results saved to a file | same, plus one contact sheet in place of many pictures |
| board, checkpoints, resume after a crash | a render queue and project status rebuilt from disk |
| decisions asked once and recorded | owner gates with a record of what was approved |
| lint and tests of the kit itself | same: `kitlib/tests/` |
| setup and health check at start | `setup.py check` in the SessionStart hook |
| Not taken | merge requests, deploys, trackers, phones, databases |

## Test productions (asked for by the owner; in this order)
1. Film: 30 s, one place, two people, four spoken lines. Full chain with real agents.
2. Reels: 3 vertical 9:16 of 10-20 s: one cut from the film, one made new, one anime or cartoon. Captions, hook in the first 2 s, music.
3. Editing, on the test film and on a clip of the owner's if they give one:
   - image: change an object, inpaint, outpaint, mask, cutout and new background, upscale
   - video: trim, join, speed, reframe 16:9 to 9:16, captions, replace an object or background, extend, upscale
   - audio: replace one spoken line in the same voice, clean, mix, loudness, new music under speech
4. Series: 2 episodes of about 20 s, same characters.
5. Manga: 2 pages, about 8 panels, same characters.
6. Song: about 1 min, reused in a reel or the film.
7. Drawing and design: a sketch to clean lines, flats, shaded and black and white; a Hindi and an English title; a poster and thumbnail for the film.
Each: planted mistakes for the critic, a stop and restart of the queue, time and memory per job, rights check, a list of worked / failed / fixed. Edits also: the part outside the mask must stay the same (measured).
