---
id: keeper/order
roles: keeper, producer
formats: all
steps: all
when: Something in the kit is broken, missing, full or must be handed over
gist: Stop the damage first, keep the evidence, one cause, one change, one test, a second reader; look after files on fixed days, not when they are missed.
words: order, steps, maintenance, kit, archive, assets, library, repair, storage, daily work, keeper, start
see: keeper/incident, keeper/repair, keeper/history, keeper/comfyui, keeper/intake, keeper/naming, keeper/versions, keeper/integrity, keeper/models, keeper/masters, keeper/faults, keeper/disk, keeper/nodes
---
## Do
Something fails:
1. Is damage still going on (files vanish, wrong results in many shots, disk filling)? `keeper/incident`: stop, save evidence, then search.
2. Repeat, find cause, change, test: `keeper/repair`. A picture job: `keeper/comfyui`. It worked before: `keeper/history`.
3. A `reader` who did not write it, then one save for one matter.
Something comes in:
4. File from outside: hold it apart, look, note origin and rights: `keeper/intake`. Name: `keeper/naming`.
5. Model or node: `keeper/models`.
Something changes:
6. Approved asset: who uses it, then a new version: `keeper/versions`.
Fixed days:
7. Each day of making: free space, stuck jobs, leftovers: `keeper/disk`. Below 25 GB nothing big starts.
8. At each delivery: complete, our prompts out, AI notice in, opened and watched: `keeper/masters`.
9. Each month `lib.py check`; each six months, and after a crash, power cut or full disk, also the sums of models and deliveries: `keeper/integrity`. Write the day down: the next one sees what is overdue.
10. Between productions: updates, one at a time.
11. Work done by hand for the third time, the same each time: a script. A rule that a script can hold goes into the script; its text is then deleted. Code nobody calls goes too: the history keeps it.
Handover:
12. Write state, last good version, open faults, next command. The next one repeats it back before you leave.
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
`care.py disk`, `clean`, `lint`. For a kit change: `care.py change` shows it and its state id, the reader answers with `care.py reviewed clean --by reader --state <id>` (or his faults in place of `clean`), then `care.py save "<title>"`. Any later edit needs a new reading. Also `lib.py check`, `setup.py check`, `learn.py digest`.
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
