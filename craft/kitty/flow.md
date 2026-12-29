---
id: kitty/flow
roles: kitty, bossy, matchy
formats: all
steps: all
when: Work crosses many days, agents and versions and must not lose its thread
gist: One place for the truth, results apart from work files, and each change tells those who build on it; then a production can stop and go on anywhere.
words: flow, continuity of files, single source of truth, handover, versions, sync, state, resume, work files, results, dependencies
see: kitty/versions, bossy/tracking, revy/flow
---
## Do
1. One truth per fact: shot length in the shot file, look in the asset, order in the edit file. If two places hold it, one must be made from the other.
2. Keep apart: source (script, shot files, designs), work (tries), result (picked take, cut, master). Only results are passed on, by a clear act (pick, approve), after a check by script.
3. The cut is the measure. New results go into it at once, rough beside finished, and a changed length goes back into the shot file. An export carries the number of the cut it came from. A tried alternative scene stays beside it for two or three versions, then it goes.
4. A picked thing points to an exact version. "The newest" changes under your hands in the middle of a scene.
5. A change to a shared thing has three parts: new version, list of who uses it, decision for each: stay, move, make again.
6. Change shared things between scenes, never inside one. A face that gets better in shot 7 of 12 is a fault.
7. Every step can be stopped: after a crash the state on disk is enough.
8. Each result names what made it: job, seed, model, version of the kit. Without that it is a find, not a result.
9. A step may run twice without harm: it sees what is done and goes on. If it cannot tell, it skips and says so.
10. Hand over with a short file: done, doing, next, blocked, and the good versions.
## Why
In one studio's own report a late change of an asset broke shots linked to it, names typed by hand went wrong, and the way of working was very hard to carry beyond fifty shots. Our films reach that number.
## Example
New costume button in the middle of episode 2. `lib.py impact` names eleven shots. Six show the button small: stay. Two close: make again. Three not made yet: new version. The scene border is after shot 8, so the change starts there and a line in the script explains it: he sews it on.
## Avoid
- "final_new2".
- A fact in a chat only.
- Repairing the result file by hand while its source stays wrong.
## With our tools
`lib.py impact`, `where`, pins in `project.json`; `studio.py handover`; `care.py old`.
The job log keeps job, seed and settings.
MISSING: version of kit, ComfyUI and model in that log; a border "from this scene on" for an asset version; a pin is for the whole project.
## Checks
- Can each result be made again from sources and log?
- Does every picked file name an exact version?
- Was anything shared changed inside a running scene?
## Sources
- [Blender Studio, Pipeline proposal 2019](https://studio.blender.org/tools/archive/pipeline-proposal-2019/introduction): faults of a studio's own pipeline (read)
- [IDA, DIY Digital Preservation (Linda Tadic, 2025)](https://www.documentary.org/sites/default/files/2025-09/DIY%20Digital%20Preservation%20Tips%20for%20Independent%20Producers%20.pdf): keep what is needed to finish again: project files, stems, clean pictures (read)
- [Blender Studio Pipeline](https://studio.blender.org/tools/), Workflow; Design principles; Asset publishing; Editorial: the cut as measure, results apart, check before publishing
- Site Reliability Engineering (Google, 2017), ch. 8: each output names its build; ch. 14: handover; ch. 24: steps that may run twice
- [ours] example, border rule
