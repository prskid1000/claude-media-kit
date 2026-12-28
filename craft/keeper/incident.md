---
id: keeper/incident
roles: keeper, producer
formats: all
steps: all
when: Files vanish, many results are wrong at once, the disk fills, or a fault resists for an hour
gist: First stop the harm, then save the evidence, then search; one hand on the system, one written state, and afterwards an honest page without blame.
words: emergency, incident, data loss, stop, outage, crash, postmortem, evidence, urgent, rollback, disaster, many shots wrong
see: keeper/repair, keeper/integrity, keeper/history, reader/flow
---
## Do
1. Stop what does harm: `render.py stop --now`. (`studio.py stop` is the owner's switch: only on his word, and only his word starts it again.) An understood fault that still eats files is worse than an unknown one that sleeps.
2. After a deletion write nothing more to that disk: no clean, no update, no render.
3. Save evidence before any restart: command, log, time, versions, free space, list of files hit. A restart empties the memory, and ComfyUI keeps only one older log: the second restart destroys the evidence. Copy `.state/logs/comfyui.log` aside first.
4. One hand changes the system. Others look and report. Two helpers with good will make a second fault.
5. One note, always current: summary in one line, what is hit, who does what, when it counts as over ("twenty jobs without the fault"), to do, times with newest on top.
6. Go back to the last good state if that is quicker than understanding. The way back must have been tried on a quiet day.
7. Tell the owner early and plainly: what is hit, what is safe, what he must decide.
8. Only now the cause: `keeper/repair`.
Afterwards, while it is fresh, one page:
9. Summary; what was hit; cause and what set it off; how it was noticed; how it ended; went well, went badly, only lucky; times; actions, each with kind (prevent, notice, repair), who, state.
10. Not the first idea in the fright: such repairs are often too large. Someone else reads the page. A page nobody read changes nothing. Its actions become issues with a check.
## Decide
| Sign | Call it an incident? |
|---|---|
| something lost that cannot be made again | yes, at once |
| wrong results in more than one shot, cause unknown | yes, stop the queue |
| over an hour without progress | yes: fresh eyes, written state |
| one job fails, message clear | no: `keeper/repair` |
Calling too early costs minutes; calling late costs the evidence.
## Example
Eleven takes come out black. Queue stopped, log saved, note begun. Last change: an update that morning. `setup.py update` back to the old pin, one hard shot tested: good. Queue goes on. Then in peace: the new version runs the picture decoder in half precision. The page names the test that will now run after each update.
## Avoid
- Repairing live without a note, because "it is only one line".
- "Human error" as the cause. Why did the tool allow it?
- Hiding a near miss: it is the cheapest lesson there is.
## With our tools
`render.py stop --now`, `render.py log <id>`, `care.py old`, `setup.py update <name> --to <commit>`, `learn.py signal`.
MISSING: one command that packs the evidence.
## Checks
- Has the harm stopped, proven by looking?
- Is the log from before the restart kept?
- Does each action name a script or test, not a good intention?
## Sources
- Site Reliability Engineering (Google, 2017), ch. 12 Effective troubleshooting, 13 Emergency response, 14 Managing incidents, 15 Postmortem culture; app. B to D: go back first, examples of note and page
- Digital Preservation Handbook (DPC, 2015), Risk and change management
- [ours] table for our size, invented example
