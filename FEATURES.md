# Features: dev kit against media kit
Checked 2026-12-27, second pass: all agents, skills, workflows and script headers; the inside of the learning, guard, storage, stop, wake and budget scripts. Third pass the same day: the inside of work, recovery, waiting, sessions, compaction, practice, documents and settings (29 scripts, in full). Read by header only: usage and supervise pages, deploy, tracker, environment, phone and test-bench scripts. Status: have, new (built with this list), later, no (does not fit media).

| Dev kit feature | Media kit | Status |
|---|---|---|
| **Coordination** | | |
| Router, first row wins | `ROUTER.md` | have |
| Coordinator and crew with contracts | producer and 17 agents | have |
| Research agent (`rechy`) | `researcher` | new |
| Brief before a build (`briefy`) | brief step of `/produce`, `writer` | have |
| Mechanical steps by a cheap model (`steppy`) | scripts do them | no |
| Video reader (`vidy`) | `look.py`, `hear.py`, `critic` | have |
| Board: who works on what, one holder | `studio.py claim`, `release` | new |
| Messages between agents, inbox, handoff | `mail.py`, delivered after the next tool call | new |
| Events table, wake the coordinator | events from queue, assets, settings, downloads; `mail.py wait`; `ROUTER.md` Events | new |
| Stop word, start word | `studio.py stop`, `go` for everything or one production, reaches running agents; `render.py stop` | new |
| Ask once after a crash | start hook tells that the queue was cut, the owner decides | new |
| Work record, resume from checkpoints | `project.json`, queue states, `studio.py stage` | have |
| Decisions asked once and kept | `studio.py ask`, `answer`: only the named shots wait; gates and assets with the owner's words | new |
| A correction reaches every sibling | `studio.py rule`, shown to every agent; `ROUTER.md` event | new |
| Standing rules from repeated answers | `learn.py habits`: said on 2 days or more, asked once, at most 5 a day | new |
| Debate before a split question | `studio.py split`, `say`: two blind answers, one reply each, a third voice; taste and rights go to the owner | new |
| Modes manual, semi-auto, autonomous | `studio.py mode` full, main, final | new |
| Agents on a local model | not needed now | later |
| Heartbeat and supervise | the queue runs alone; dashboard shows it; `serve.py`: a Windows task every 5 minutes starts dashboard and ComfyUI for an open media session, frees the memory after 15 idle minutes, stops both when nobody needs them | new |
| Approval bound to the content, only a plain yes counts | `studio.py approve`, `lib.py approve`: hashes, "CHANGED since the owner's yes"; approval.mode crew: a critic in place of the owner, never for a real voice or unclear rights | new |
| Owner's stop and crash question hold until their word | `render.py start --owner-said` | new |
| A wait has a waker, one wait at a time, dead worker reported | Stop hook, `mail.py wait` | new |
| Work of a dead agent handed over | `studio.py handover` | new |
| A job that outlives its worker is not made twice | `render.py` | new |
| Settings history, extra tries on the owner's word | `conf.py log`, `--owner-said` | new |
| Keys masked in the kit's own files | `lib.mask` | new |
| **Context** | | |
| Load by role, sections, run scripts and not read them | `crew` skill, short files, script help | have |
| Context check at a token limit | after-tool hook | new |
| Big results to a file, part shown | Claude Code does it by itself now | have |
| Before and after compaction | hooks with state and the owner's last messages | have, messages new |
| Search the own transcript after a compaction | `studio.py find` | new |
| Token budget and cost pages | Claude Code shows its own | no |
| **Learning** | | |
| Signals noted by themselves, retro when due (`/learny`) | `learn.py`: failures, refusals, blocks, defects, second tries, crashed commands | new |
| Issues grouped and weighed, opened again when a fix did not hold | `learn.py digest`, `judge`, `fixed` | new |
| Look at earlier work first | `learn.py prior` | new |
| Owner turns captured | prompt hook | new |
| Notes by cue, merged, contradicted, expired | lessons with `cue` shown before the matching command, `tidy`, `retire` | new |
| Notes by role, path, level | agent files, project rules, `research/` by section | have, simpler: one owner, one folder |
| Outcomes per task | `jobs.jsonl` with verdicts | new |
| Learned tunables | time limits with spikes, drift, small steps and roll back (`learn.py limits`); best settings (`tune.py`) | new |
| Predicted minutes | `studio.py estimate`, `film.py plan` (range with real tries) | new |
| **Quality** | | |
| Independent review with evidence | `critic`, `look.py` | have |
| Second check of each failure | a second `critic` before a costly remake (`/screening`) | new |
| Control sample for the checkers | `tune.py checkers`: look.py against the critic on real takes; `tune.py control`: planted faults and clean copies | new |
| Proof per goal | one answer per question with its second, by someone who did not make it: `film.py pick`, `manga.py pick` | new |
| Checks before the costly step (precheck) | `media.ready`, `film.py lint`, `manga.py lint`: before any GPU time | new |
| Second try needs a cause, method ladder | `render.py add --why`, first-try share `render.py tries` | new |
| Disputes: maker answers once, reviewer once, then the owner | `crew` skill | new |
| Slow-job notice, silent agents | events from `engine.py` and `mail.py wait` | new |
| Spec against result | story match: spoken and lettered lines word for word against `script.md` (lint), each story beat has a shot (`continuity`), a viewer who never saw the script retells the film (`/screening`) | new |
| First pictures judged before the costly step | `film.py pick ... first/last`, no clip before it | new |
| What is where, one map | `MAP.md`, kept complete by the lint | new |
| Work waits on low battery | `render.py`, settings `power.pause`, `power.resume` | new |
| Test plan by risk | gates and `/screening` | have |
| **Editing, new against film and reel programs** | | |
| Animatic, moves on stills, cards, dissolve, wipe, dip, slow motion, sound before its picture | `film.py animatic`, `cutting.py` | new |
| Captions word by word, sung lines, titles, credits, inside the safe part of a phone picture | `words.py` | new |
| Colours of all shots alike, looks, grain, glow; music down under speech | `cutting.py` | new |
| Cuts on the beat, music to an exact length | `beats.py` | new |
| Lyric video from a song and pictures | `words.py lyrics` | new |
| A finished take goes on after its end; one thing in it changes and the acting stays; new lips for a dub | `media.py video extend`, `edit` | new |
| Shorter pauses, steady or hand-held picture, voice or song in another pitch | `media.py video tight`, `steady`, `shake`, `audio tight`, `pitch` | new |
| **Manga, new against manga programs** | | |
| Leaning, borderless, inset panels, bleed, figures over the frame, joined bubbles, small readings, cover titles | `manga.py` page file | new |
| Printed dots, speed and focus lines, gloom, mood marks | `manga.py` | new |
| Webtoon scroll with slices, print size, reel from pages | `manga.py slices`, `reel` | new |
| **Series, anime, languages** | | |
| Facts per episode, story threads, season board, breaks between episodes, recap, teaser, joining with intro and end card | `series.py` | new |
| Drawn faces that talk and blink, loops, depth from layers, animation on twos and threes | `anime.py`, `cutting.py` | new |
| Nobody jumps over the line between two shots | `sides` in shots, `film.py lint` | new |
| Subtitles and dubbing in other languages with the same voices | `film.py subs`, `dub` | new |
| Captions parted where the sense parts: two lines of 42 letters, time to read, never over each other | `words.py phrases`, `film.py cut`, `subs` | new |
| Files to hand out: web, phone, a master without letters, voice, music and effects as separate files | `film.py deliver` | new |
| Sighs, laughs and surprise in a spoken line; a voice on the phone, on the radio, in a room, a hall, a cave, behind a wall, far away | `"say"` in a shot's line, `media.py audio through` | new |
| Twelve page layouts with their use, page numbers, the same book in another language | `manga.py plan`, `words`, `--lang` | new |
| Heads in a drawn panel found by themselves, for bubbles and tails | `manga.py heads` | new |
| Face sheet (six feelings) and turned views from one master, with a board to judge them | `media.py image set` | new |
| Script breakdown: every line, planned shot, person and thing of the script is in the shots, in the assets and in the cut | `film.py covered` | new |
| The whole film upright, square or 4:5, the frame follows who speaks; two people it cannot tell apart are named | `film.py shape` | new |
| Storyboard to print, with the colours of the film from first to last shot | `film.py board` | new |
| Is it the same person: every face of a clip against the character's picture | `look.py same` | new |
| A new clip that moves like another one: body pose or outlines | `media.py video make --guide` | new |
| Karaoke, voice alone, drums and bass alone from a finished song | `media.py audio stems` | new |
| Logo, picture in picture, split screen, round or half clear | `"overlays"` in edit.json | new |
| A mask that goes along with a person through a clip; everything around them blurred, grey, dark or another place | `media.py video mask`, `apart` | new |
| Covers with a phone view, a vertical frame that follows a person | `words.py cover`, `cutting.py follow` | new |
| **Guard** | | |
| Protected files, deletes, uploads | guard hook, every delete in a command | have, repaired |
| Work kept before it is overwritten (wip snapshots) | `care.py old`, every 10 minutes | new |
| State that survives a power cut or a damaged line | `lib.save`, `lib.lines`, queue | new |
| Kill only your own processes | guard hook | new |
| Private files masked | guard hook refuses login files | new |
| One GPU, memory and named locks | engine lock, file locks, notice when other programs hold the card | have |
| Disk check before heavy work | queue and downloads stop below 25 GB | new |
| **Kit upkeep** | | |
| Setup, check, repair, versions | `setup.py` with patches and roll back | have |
| Kit lint and tests | `care.py lint`, `kitlib/tests` | new |
| Cleanup and disk care | `care.py disk`, `clean` | new |
| Dashboard on this PC only | `dash.py`, with queue buttons and settings | new |
| Settings with checked values, also on the dashboard | `conf.py`, every switch in one list | new |
| Kit in git | private GitHub repository, kit files only; `README.md` has the setup steps | have |
| A second reader for each change | `reader` agent, `care.py change`, `reviewed`, `save`: git keeps only a state the reader found clean | new |
| Marked fault pictures (red boxes) | place in the critic's answer, or `look.py mark` | new |
| Setup questions for a new user | `/setup`, `setup.py questions` | new |
| Backup | library and projects to another drive | later |
| **Only for code** | | |
| Merge requests, CI, trackers, tags, deploys, worktrees, land train | | no |
| Test environments, databases, phones, browser tests | | no |
| Org layers, teams, git hosts, report adapters | | no |
| Reverse engineering, log watching | | no |
