# Claude media kit

Makes and edits images, video, voices, music, films, series, anime, manga and reels with Claude Code. Every picture, clip and sound is generated on your own PC by a separate ComfyUI. Claude plans, writes and checks, so scripts and the pictures it looks at do go to Anthropic.

## You need
- Windows 11, an NVIDIA card with 12 GB, 64 GB RAM (the only setup it has run on), about 110 GB free on the drive
- Git, FFmpeg, uv, Claude Code, any Python 3.12 or newer, and the exact Python version named in `setup/stack.json`

## Set up
Clone to exactly `D:/Media/.claude`. The agents and hooks use this path.

```
git clone https://github.com/prskid1000/claude-media-kit D:/Media/.claude
cd D:/Media/.claude
python -X utf8 setup/setup.py install    # ComfyUI, plugins and packages at fixed versions, into D:/Media/.comfyui; adds the Windows task below
python -X utf8 kitlib/fetch.py           # all models, about 64 GB, checksums tested; continues after a break
python -X utf8 setup/setup.py check
python -X utf8 setup/setup.py test       # starts ComfyUI and runs one small job
```

Or, after the clone, start Claude Code in `D:/Media` and say `/setup`: it checks the PC, asks a few questions and does the steps above.

Then start Claude Code in `D:/Media` and say what you want to make.

## Starts and stops by itself
`setup.py install` adds one Windows task, `claude-media-kit`. Every 5 minutes, without a window, it looks whether Claude Code is open in `D:/Media` (or another session has started a media job):
- open: the live page (http://127.0.0.1:8210) and ComfyUI are up; after 15 minutes without a job ComfyUI gives its memory back
- not open and no job running: both stop

`kitlib/serve.py status` shows it, `kitlib/serve.py uninstall` takes the task away, the setting `server.auto` turns it off.

## Later
- `setup/setup.py update` takes the newest ComfyUI and plugins, puts our patches on again, tests, and goes back if anything fails.
- Changes to ComfyUI: `setup/setup.py save-patch <name> <title>`, never by hand in the repo.

## Where things are
- `CLAUDE.md` rules, `ROUTER.md` which way for which request, `MAP.md` job to command to model
- `agents/` the crew, `skills/`, `kitlib/` scripts and tests (`sh kitlib/tests/all.sh`), `research/` notes with sources
- Not in this repository: productions, characters, models, `.state/` (messages and jobs) and `kit.json` (settings of one PC)

## Not tested yet
Setup on a second PC. It is built and checked on one PC only.

Models and plugins keep their own licences.
