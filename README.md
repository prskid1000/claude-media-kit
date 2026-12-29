<p align="center"><img src="assets/claude-media-crew.svg" alt="Claude Media Crew" width="420"></p>
<p align="center"><b>A film studio of AI agents on your own PC: they write, draw, shoot, voice, score, cut and judge, with one producer in charge.</b></p>

# Claude Media Crew

A kit for Claude Code that makes and edits pictures, clips, voices, music, films, series, anime, manga and reels. You talk to one main session, bossy, the producer; it gives each piece of work to the right agent of the crew. Every picture, clip and sound is generated on your own PC by a separate ComfyUI. Claude plans, writes and checks, so scripts and the pictures it looks at do go to Anthropic. A person decides about money, rights, privacy, deleting and publishing.

What it can do, compared with the kit it was modelled on: [FEATURES.md](FEATURES.md).

## You need
- Windows 11, an NVIDIA card with 12 GB, 64 GB RAM (the only setup it has run on), about 110 GB free on the drive
- Git, FFmpeg, uv, Claude Code, any Python 3.12 or newer, and the exact Python version named in `setup/stack.json`

## Quick start
1. Clone to exactly `D:/Media/.claude`: the agents and hooks use this path.
   ```bash
   git clone https://github.com/prskid1000/claude-media-kit D:/Media/.claude
   ```
2. Start Claude Code in `D:/Media` and say `/setup`: it checks the PC, asks a few questions and does the steps below. Or by hand:
   ```bash
   cd D:/Media/.claude
   python -X utf8 setup/setup.py install    # ComfyUI, plugins and packages at fixed versions, into D:/Media/.comfyui; adds one Windows task
   python -X utf8 kitlib/fetch.py           # all models, about 64 GB, checksums tested; continues after a break
   python -X utf8 setup/setup.py check
   python -X utf8 setup/setup.py test       # starts ComfyUI and runs one small job
   ```
3. Start Claude Code in `D:/Media` and say what you want to make, e.g. "a two-minute film about a lamp maker" or "eight manga pages, a quiet mystery".

Every script prints its usage with no arguments.

## The folders of D:/Media
| Folder | Holds | May go? |
|---|---|---|
| `.claude/` | this kit | no |
| `.comfyui/` | ComfyUI, plugins, models | no; `setup.py` can build it again |
| `library/` | characters, places, props, voices used across productions | never |
| `projects/Tide/Season 1/Episode 3 - Arrival/` | one production, named as people say it; in commands `tide-s01-e03`; an episode lies in its series, a chapter in its volume. Inside: `script.md`, `project.json`, then `design` `refs` `shots` `pages` `panels` `stills` `takes` `sound` `out` `release` | only on your word |

## Folder structure of the kit
| Path | Holds |
|---|---|
| `CLAUDE.md` | rules every session loads |
| `ROUTER.md` | which way for which request, and what bossy does at each event |
| `MAP.md` | job, command, model, plugin |
| `agents/*.md` | one file per member of the crew |
| `craft/<role>/` | what each member knows: one card per question, with sources; `craft.py` finds the right one |
| `operations/` | every operation on pictures, clips, sound and songs: its command, what is missing, and a measure that proves it; `ops.py` finds, tries and counts them |
| `skills/` | `/makey`, `/screeny`, `/learny`, `/studdy`, `/setup`, and `crew`, the rules every agent shares |
| `kitlib/` | the scripts, `kitlib/tests/` their tests |
| `comfy_nodes/` | our own ComfyUI plugins; `setup/plugin.py` tests them and puts them into ComfyUI when a job needs one |
| `setup/` | install, update, fixed versions, our patches to ComfyUI, licences of the models |
| `research/` | longer notes with sources, one file for each kind of work |
| `.state/`, `kit.json` | records that last: jobs, messages, lessons, settings of this PC (not in this repository) |
| `.runtime/work/` | temporary work on the kit itself: `kit/`, `study/`; may go when nothing runs (not in this repository). Each production has its own `work/<role>-<what for>/`. All desks: `INDEX.md` |

## Crew and skills
| Name | Job |
|---|---|
| bossy | producer, the main session: plans, starts the crew, asks you at the gates |
| scripty | writer: story, script, dialogue |
| camy | director: scenes, shots, camera, takes |
| posty | designer: titles, posters, look |
| arty | artist: characters, places, props, stills |
| toony | animator: drawn movement |
| panely | manga artist: pages and panels, lettering |
| inky | inker: line, tone, colour |
| echoy | sound director: what carries each moment, casting and directing voices |
| soundy | sound: voices, noises, mix |
| tuney | composer: songs and score |
| fxy | effects: repairs, compositing, upscaling |
| cutty | editor: cut, rhythm, finish |
| picky | critic: judges what others made, never its own |
| matchy | continuity: contradictions between shots, pages and episodes |
| righty | rights: likeness, copyright, licences |
| rechy | researcher: facts and references |
| revy | reviewer: reads every change of the kit before it is saved |
| kitty | keeper: the kit itself, disk, updates |
| reversy | how a foreign plugin, model or workflow works, without running it |

## How it runs
- **Router:** the first fitting row of `ROUTER.md` wins.
- **Gates:** script, design, storyboard, rough cut, final. The setting `approval.mode` says which of them wait for you.
- **One GPU, one queue:** slow jobs wait in `render.py`; the queue goes on after a crash, waits on a low battery and never draws a finished picture twice.
- **Nothing good without a judge:** each take answers fixed questions, judged by an agent that did not make it. Every take is kept.
- **Learning:** failures, refusals and second tries are noted by themselves; `/learny` turns them into a fix or a lesson. A fault that no card answers sends the role to new courses (`/studdy`).
- **Hooks:** a guard before every command (`guard.py`), state and lessons at the start and after a compaction (`keep.py`), messages between agents (`mail.py`).
- **Page:** http://127.0.0.1:8210, on this PC only.

  ![The page: work of the graphics card, hour by hour](assets/dashboard-dark.png)

- **Starts and stops by itself:** one Windows task looks every 5 minutes, without a window. Claude Code open in `D:/Media` or a media job running: the page and ComfyUI are up; after 15 minutes without a job ComfyUI gives its memory back. Neither: both stop. `kitlib/serve.py status` shows it, `serve.py uninstall` takes the task away, the setting `server.auto` turns it off.

## Changing and updating
- Every operation has a test: `ops.py try` runs the commands on made samples and measures the result; `ops.py table` shows what was never tried.
- Before a save: `sh kitlib/tests/all.sh`, `care.py lint`, a second agent (`revy`) reads the change, then `care.py save`.
- `setup/setup.py update` takes the newest ComfyUI and plugins, puts our patches on again, tests, and goes back if anything fails.
- Changes to ComfyUI: `setup/setup.py save-patch <name> <title>`, never by hand in the repo.

## Not tested yet
Setup on a second PC. It is built and checked on one PC only.

Models and plugins keep their own licences (`setup/licences/`). The kit sends no telemetry.
