---
id: kitty/order
roles: kitty, bossy
formats: all
steps: all
when: Something in the kit is broken, missing, full or must be handed over
gist: Stop the damage first, keep the evidence, one cause, one change, one test, a second reader; look after files on fixed days, not when they are missed.
words: order, steps, maintenance, kit, archive, assets, library, repair, storage, daily work, keeper, start
see: kitty/incident, kitty/repair, kitty/history, kitty/comfyui, kitty/intake, kitty/naming, kitty/versions, kitty/integrity, kitty/models, kitty/releases, kitty/masters, kitty/faults, kitty/disk, kitty/nodes
---
## Do
Something fails:
1. Is damage still going on (files vanish, wrong results in many shots, disk filling)? `kitty/incident`: stop, save evidence, then search.
2. Repeat, find cause, change, test: `kitty/repair`. A picture job: `kitty/comfyui`. It worked before: `kitty/history`.
3. A `revy` who did not write it, then one save for one matter.
   Open points of reviews: `learn.py todo`, Must first; `todo fixed <n>`, then somebody else proves it.
Something comes in:
4. File from outside: hold it apart, look, note origin and rights: `kitty/intake`. Name: `kitty/naming`.
5. Model or node: `kitty/models`.
Something changes:
6. Approved asset: who uses it, then a new version: `kitty/versions`.
Fixed days:
7. Each day of making: free space, stuck jobs, leftovers: `kitty/disk`. Below 25 GB nothing big starts.
8. At each delivery: complete, our prompts out, AI notice in, opened and watched: `kitty/masters`.
9. Each month `lib.py check`; each six months, and after a crash, power cut or full disk, also the sums of models and deliveries: `kitty/integrity`. Write the day down: the next one sees what is overdue.
   After a large change, and each month, a deep review of the whole kit by fresh agents: whole way, scripts, what reaches the models, links; each point into `learn.py todo`.
10. Between productions: updates, one at a time. Who changes the words `film.py` sends: `research/h3-prompt-format.md`.
11. Work done by hand for the third time, the same each time: a script. A rule that a script can hold goes into the script; its text is then deleted. Code nobody calls goes too: the history keeps it.
Handover:
12. Write state, last good version, open faults, next command. The next one repeats it back before you leave.
By need: `kitty/flow` (work crosses many days) · `kitty/releases` (somebody asks whether a newer ComfyUI is worth it) · `kitty/speed-tried` (someone wants pictures)
## Decide
| Question | Answer |
|---|---|
| repair or work around in a running production? | work around, note it, repair after the scene; wrong results: stop and repair now |
| delete to gain space? | only own leftovers; rest: owner |
| new tool or repair the old one? | repair, unless a job cannot be done at all |
| two things wrong | first what destroys, then what blocks, then what annoys |
## Avoid
- Updating on the day of a render.
- Moving files that productions point to.
- Growing instructions: each line costs every agent.
- Proposing a second store: the owner decided against it. Care goes into the one we have.
## With our tools
`care.py health` first (is all of it well, each fault with its cure), `disk`, `grew [days]` (what filled it), `clean`, `lint`. For a kit change: `care.py change` shows it and its state id, revy answers with `care.py reviewed clean --by revy --state <id>` (or his faults in place of `clean`), then `care.py save "<title>"`. Any later edit needs a new reading. Also `lib.py check`, `setup.py check`, `learn.py digest`.
Before you change a thing: `links.py reach <name>` (who uses it, which tests); `heads.py show <file> "<name>"` instead of opening the file. `heads.py map <script>` lists its parts. After: `heads.py fix`; `care.py lint` also refuses what hangs on nothing. A new refusal: `care.py spoil` shows whether a test would notice it gone. What lies in the wrong place of a production: `place.py check <name>`. Operations: `ops.py list`, `ops.py table`, `ops.py try <id>`. ComfyUI and the queue: `engine.py status`, `render.py log`. Own node: `plugin.py install`. Settings, on the owner's word: `conf.py sets`, `keep`, `use`, `reset`, `log`.
MISSING: a calendar for the monthly things.
## Checks
- Is the damage stopped, or only explained?
- Could a fresh agent continue from the written state?
- Was the change read by someone else?
## Sources
- Site Reliability Engineering (Google, 2017), ch. 5 Eliminating toil, 9 Simplicity, 12 Effective troubleshooting, 14 Managing incidents: stop first, dead code, spoken handover
- Digital Preservation Handbook (DPC, 2015), Acquisition and appraisal, Fixity and checksums: intake, checks at fixed times and after events
- [Blender Studio Pipeline](https://studio.blender.org/tools/), Workflow: check before each publish
- [ours] 25 GB, monthly and half-yearly rhythm (the DPC names six months for hard disks), order of two faults
