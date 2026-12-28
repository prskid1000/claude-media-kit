---
name: setup
description: "Load when: the kit is new on this PC, or the start text says it is not set up. Not when: one part broke later (keeper)."
---
1. `setup.py questions`: what this PC has, what is missing, what to ask.
2. A MISSING line: say in plain words what it means. A smaller card or less memory was never tried: tell the owner, they decide. Missing programs: give the owner the install command, install nothing outside this folder without their yes.
3. Ask the listed questions in ONE message, each with its present value as the recommendation. Only the answers that differ: `conf.py set <key> <value> --owner-said "<their words>"`.
4. Tell the owner the size of the download (about 64 GB of models), then after their yes: `setup.py install`, `python -X utf8 D:/Media/.claude/kitlib/fetch.py` in the background, `setup.py check`, `setup.py test`. The install also adds the Windows task that starts ComfyUI and the live page with a media session and stops them after (`serve.py status`): say so; no wish for it: `server.auto` false in step 3.
5. One small real picture with `media.py image make`, then `look.py check`. Show it.
6. Tell the owner: what works, what was not tried, and three things they can say next.

`setup.py` stands for `python -X utf8 D:/Media/.claude/setup/setup.py`.
