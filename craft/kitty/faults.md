---
id: kitty/faults
roles: kitty, bossy, revy
formats: all
steps: review
when: Files are lost, versions mixed or the same technical fault returns
gist: Most losses come from our own hands and scripts and are found weeks later; look for what touched the thing last, and close the cause, not the sign.
words: faults, lost file, corrupt, wrong version, comes back, deleted, chaos, disk full, broken after update, archive problems, metadata leak
see: kitty/masters, kitty/versions, kitty/repair, kitty/naming, kitty/models, kitty/integrity, kitty/comfyui, kitty/history, kitty/intake, kitty/order, kitty/disk, kitty/nodes
---
## Do
| How it looks | Cause | Cure | Card |
|---|---|---|---|
| Delivered film carries prompt and model names inside | ComfyUI writes them, copying takes them along | take the recipe out, keep the AI notice, search the file | `kitty/masters` |
| Many files gone at once | a clean-up whose filter was empty: "nothing" was read as "all" | empty choice must refuse; list before delete | `kitty/integrity` |
| File is there but does not open | damaged long ago, nobody looked | sums and a read test on fixed days | `kitty/integrity` |
| "Error while deserializing header" | model file cut short or damaged | compare size and sum, fetch again | `kitty/comfyui` |
| "Value not in list" | model or file has another name or place | correct name; do not take a similar one | `kitty/comfyui` |
| Node missing after a start that looked fine | import failed, start went on | read the start log | `kitty/comfyui` |
| Shot 12 has the old jacket | "newest" used, not a version | pins | `kitty/versions` |
| Fault returns after an update | patch not saved | `setup.py save-patch`, test | `kitty/models` |
| Three repairs, still broken | guessed, changed several things | repeat first, one change | `kitty/repair` |
| Nobody knows which change broke it | many matters in one save | halve the history; one matter each | `kitty/history` |
| Sound or picture of unknown origin | came in without a note | hold it back until known | `kitty/intake` |
| File name breaks a tool | signs or gaps in names | plain names, title in the data | `kitty/naming` |
| Disk full in the night | tries of six months | clean leftovers, ask owner for the rest | `kitty/disk` |
| "mat1 and mat2 shapes cannot be multiplied" | text encoder or control model of another family | the partner the model page names | `kitty/comfyui` |
| Node repaired, result the same | stored result, or `IS_CHANGED` answers the same each time | change the seed, then read that function | `kitty/nodes` |
| Fault "solved" and back next week | it came only sometimes, one good run was taken as proof | count: how often in ten before, how often after | `kitty/repair` |
| Rule written, nobody follows | only text | let a script refuse | `kitty/repair` |
## Avoid
- Taking two things that happen together for cause and effect.
- Naming a person as the cause. Ask what made the wrong step easy.
- Deleting "old" takes: they are the owner's and our proof of making.
- Repairing at the place where it shows, not where it begins.
## Decide
Can it be made again from recipe and versions? Then losing it costs hours. Can it not (a person's voice, an approved face, a script)? Then nothing may delete or overwrite it without the owner's word.
## Checks
- Has the same fault been closed twice?
- Is there any folder nobody can explain?
- Would today's check have found this fault the day it began?
## Sources
- Site Reliability Engineering (Google, 2017), ch. 7 and 13 (empty filter), 12, 17 Testing, 15 Postmortem culture, 26 Data integrity: late discovery, cause without blame
- Digital Preservation Handbook (DPC, 2015), Fixity and checksums; Risk and change management
- [ComfyUI documentation](https://docs.comfy.org), Troubleshooting: model issues, custom node issues; Workflow metadata
- [ours] rows on jacket, disk and rules, from our issues; first row measured on our own delivery, 2026-12-28
