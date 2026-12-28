---
id: keeper/order
roles: keeper, producer
formats: all
steps: all
when: Something in the kit is broken, missing, full or must be handed over
gist: Safe copy first, then repeat the fault, one cause, one change, one test, second reader; and leave the shelf so that a stranger finds things.
words: order, steps, maintenance, kit, archive, assets, library, repair, storage, daily work, keeper, start
see: keeper/repair, keeper/versions, keeper/masters, keeper/naming, keeper/models, keeper/faults
---
## Do
Repair:
1. Is anything in danger (disk, queue, owner's file)? Stop the queue, save the state.
2. Repeat, find cause, change, test: `keeper/repair`. Then a `reader`.
Library:
3. New asset: name and roles right, source and maker noted, rights answer there: `keeper/naming`.
4. Changed asset: what uses it? `keeper/versions`.
Regular:
5. Each day of making: free space, stuck jobs, leftovers. Below 25 GB the queue waits.
6. After each production: master folder, second copy, proof that it opens: `keeper/masters`.
7. Each month: read test of masters and copies, list of models not used, updates in one go and only between productions: `keeper/models`.
8. Lessons into tools: a rule that a script can hold belongs into the script, and its text is deleted.
Handover:
9. Write state, last good version, open faults, next command. Test it: can a fresh agent go on with it alone?
## Decide
| Question | Answer |
|---|---|
| repair or work around in a running production? | work around, note it, repair after the scene, unless results are wrong |
| delete to gain space? | only own leftovers; rest: owner |
| new tool or repair the old one? | repair, unless a job cannot be done at all |
## Avoid
- Updating on the day of a render.
- Tidying by moving files that productions point to.
- Growing instructions. Each new line costs every agent.
## With our tools
`care.py disk`, `clean`, `lint`, `change`, `save`; `lib.py check`; `setup.py check`; `learn.py`.
MISSING: a calendar for the monthly things; today nothing reminds us.
## Checks
- Is there a second copy of everything that cannot be made again?
- Could a fresh agent continue from the written state?
- Was the change read by someone else?
## Sources
- [IDA, DIY Digital Preservation (Linda Tadic, 2025)](https://www.documentary.org/sites/default/files/2025-09/DIY%20Digital%20Preservation%20Tips%20for%20Independent%20Producers%20.pdf): inventory, copies, checks at fixed times (read)
- [Blender Studio, Pipeline proposal 2019](https://studio.blender.org/tools/archive/pipeline-proposal-2019/introduction): clear duty per task, work files apart from results (read)
- [ours] order and table
