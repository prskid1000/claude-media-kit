# Features: dev kit against media kit
Checked 2026-12-27, second pass: all agents, skills, workflows and script headers; the inside of the learning, guard, storage, stop, wake and budget scripts. Third pass the same day: the inside of work, recovery, waiting, sessions, compaction, practice, documents and settings (29 scripts, in full). Read by header only: usage and supervise pages, deploy, tracker, environment, phone and test-bench scripts. Status: have, new (built with this list), later, no (does not fit media).

| Dev kit feature | Media kit | Status |
|---|---|---|
| **Coordination** | | |
| Router, first row wins | `ROUTER.md` | have |
| Coordinator and crew with contracts | producer and 18 agents | have |
| Research agent (`rechy`) | `researcher` | new |
| Reverse engineer (`reversy`) | `reversy` agent and `xray.py`: plugins, model files, workflows, never run; its plan becomes our own plugin | new |
| List of all operations with proof (`apis`, coverage) | `operations/`, `ops.py find`, `try`, `table` | new |
| Own plugins for ComfyUI | `comfy_nodes/`, `setup/plugin.py`: written, tested in a ComfyUI of their own, put in when a job needs them | new |
| Brief before a build (`briefy`) | brief step of `/produce`, `writer` | have |
| Mechanical steps by a cheap model (`steppy`) | scripts do them | no |
| Video reader (`vidy`) | `scan.py`: shots, words, key pictures of a long film, read by time; `look.py`, `hear.py`, `critic` | new |
| Board: who works on what, one holder | `studio.py claim`, `release`; the hook stores which agent holds a shot and refuses a second one that claims or queues it | new |
| Messages between agents, inbox, handoff | `mail.py`, delivered after the next tool call; to a role nobody plays now: the sender and the producer are told | new |
| Events table, wake the coordinator | events from queue, assets, settings, downloads; `mail.py wait`; `ROUTER.md` Events | new |
| Stop word, start word | `studio.py stop`, `go` for everything or one production, reaches the agents that claimed a shot or queued a job there; `render.py stop` | new |
| Ask once after a crash | start hook tells that the queue was cut, the owner decides | new |
| Work record, resume from checkpoints | `project.json`, queue states, `studio.py stage`; an old claim shows as LEFT OFF for 7 days; a job whose file was finished before a crash is not drawn again | have |
| Decisions asked once and kept | `studio.py ask`, `answer`: the same question is not saved twice; only the named shots wait; gates and assets with the owner's words | new |
| A correction reaches every sibling | `studio.py rule`: to agents at work after their next step, to later ones with `status`; `ROUTER.md` event | new |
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
| Before and after a compaction | `keep.py`: what the summary must hold for each role; after it the order and every later message, exact names the summary lost, lessons again | new |
| Notices of agents that only wait | an agent's line `WAITING: <what>` costs the producer no turn | new |
| What the context is spent on | `keep.py spend`: share by kind and by role; long files open in part, large pictures as a smaller copy except for those who judge | new |
| Waiting without looking again | `render.py wait <job>`; a long sleep in the foreground is refused with the right command | new |
| Search the own transcript after a compaction | `studio.py find` | new |
| Token budget and cost pages | Claude Code shows its own | no |
| **Learning** | | |
| Signals noted by themselves, retro when due (`/learny`) | `learn.py`: failures, refusals, blocks, defects, second tries, crashed commands; the same agent counts once an hour; no retro ends with a heavy issue open | new |
| Issues grouped and weighed, opened again when a fix did not hold | `learn.py digest`, `judge`, `fixed` | new |
| Look at earlier work first | `learn.py prior` | new |
| Owner turns captured | prompt hook | new |
| New courses when faults show a gap | `/study`, `study.py`: due, order for the student, check for copied text and sources, merge, log with "came back" | new |
| Every file has its place | `care.py desk`, `tree`; the guard refuses strays | new |
| Notes by cue, merged, contradicted, expired | lessons with `cue`: before a command, a file (`file:`) or for an order (`task:`), again after a compaction; a new number replaces the old; `tidy`, `retire` | new |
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
| Slow-job notice, silent agents, agents cut by a usage limit | events from `engine.py` and `mail.py wait` | new |
| Spec against result | story match: spoken and lettered lines word for word against `script.md` (lint), each story beat has a shot (`continuity`), a viewer who never saw the script retells the film (`/screening`) | new |
| First pictures judged before the costly step | `film.py pick ... first/last`, no clip before it | new |
| What is where, one map | `MAP.md`, kept complete by the lint | new |
| Work waits on low battery | `render.py`, settings `power.pause`, `power.resume` | new |
| Test plan by risk | gates and `/screening` | have |
| Release gate: only the reviewed state leaves | `gate.py`: open faults, questions, rules, promises of the script, takes nobody passed or passed for another shot; for films, books, songs, posters | new |
| A pass is bound to what was judged | a take, picture or panel keeps a number of what it was judged for; changed since = named by lint, cut and gate | new |
| A repair is closed by somebody else, with proof | `studio.py fixed ... --by critic` | new |
| Impact of a change | `story.py touches` | new |
| Decision log with reasons, assumptions | `story.py decide`, shown by `brief` | new |
| History, hours, next step of a work | `story.py line`, `time`, `next`, `table` | new |
| Marks and restore | `story.py mark`, `back`: plans only; takes and the owner's words stay | new |
| Spec with numbered statements | `S1: ...` in script.md, `"proves"` in shots, `story.py covered` | new |
| Compare two versions | `gate.py changes` | new |
| Fixed test set before and after an update | `tune.py bench` | new |
| Known misses kept as tests | `tune.py miss`, `misses` | new |
| Pass rate before a batch | `film.py trial` | new |
| Real answers of the engine for the tests | `kitlib/tests/recorded.json`, written by `setup.py test` | new |
| Named setting sets, limit of hours | `conf.py keep`, `use`, `limits.hours` | new |
| The owner's own steps | `gate.py step`, `did` | new |
| The same refusal three times | the guard says STOP and tells the producer | new |
| Private pictures | opened only after `studio.py photo ... --owner-said` | new |
| Agents end cleanly | asked once when they still hold a shot; a shot file they wrote is linted at once | new |
| Jobs in an order, like jobs together | `render.py add --after`, `next_job` | new |
| On the real phone | `gate.py phone` | new |
| Kit lint for all texts | dead commands and links, twins, what a role reads before it starts: `care.py lint` | new |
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
| Captions parted where the sense parts: two lines of 42 letters, time to read, never over each other | `film.py cut`, `subs` (inside: `words.py`) | new |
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
| Protected files, deletes, uploads | `guard.py`: what a command would touch, also inside `bash -c`, loops, `xargs`, `find`, Python; a take is never written over; a guard that fails blocks | new |
| Work kept before it is overwritten (wip snapshots) | `care.py old`, every 10 minutes | new |
| State that survives a power cut or a damaged line | `lib.save`, `lib.lines`, queue; a damaged `project.json` hides nothing else, `studio.py mend` puts its last good copy back | new |
| Kill only your own processes | `guard.py`: not by name, not the kit's engine, queue or page | new |
| Login files stay closed | `guard.py` refuses to open them, it does not mask | new |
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
| Backup | the owner decided against a second copy | left out |
| **Only for code** | | |
| Merge requests, CI, trackers, tags, deploys, worktrees, land train | | no |
| Test environments, databases, phones, browser tests | | no |
| Org layers, teams, git hosts, report adapters | | no |
| Reverse engineering, log watching | | no |
