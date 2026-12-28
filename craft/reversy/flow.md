---
id: reversy/flow
roles: reversy, keeper, reader, producer
formats: all
steps: all
when: A finding is on its way to becoming a tool of ours, or you do not know who does the next step
gist: Four hands: one understands, one builds, one reads, one says whether we may. Who has read closed code does not write ours.
words: flow, handover, plan, clean room, licence, who builds, plugin, from idea to tool, crew, chain
see: reversy/order, keeper/plugins, keeper/repair, reader/order
---
## Flow
1. Someone cannot do a job, or a result is worse than elsewhere: message to the producer with the example.
2. `reversy` answers: exists already (then only a line in the map), a graph of core nodes, a patch, a script, or a plugin of our own.
3. `rights` looks at the licence of what it was learned from, before anybody writes.
4. `keeper` builds from the plan: `plugin.py new`, node, check, `plugin.py test`. The three tests of the plan become the check.
5. `reader` reads plan and code. He tries one input that the plan does not name.
6. A command in `media.py`, a row in `MAP.md`, then a real job on a real take, judged by a `critic`: better than before?
7. No better: `plugin.py remove`, the plan stays with the reason. An unused tool is a cost.
## Decide
| Licence of the original | What may be done |
|---|---|
| MIT, BSD, Apache 2.0 | parts may be taken; its notice comes along, origin names it |
| GPL, AGPL | only the idea; whoever read the code writes the plan, another writes ours |
| none, or "no commercial use" | only the idea, same two hands |
| a paper with formulas | build from the paper, name it |
## Avoid
- One agent for all steps: he believes his own guess twice.
- A handoff that says "see their file, line 200".
- Building before the critic has said what "better" would look like.
## With our tools
The origin stands in `plugin.json`: "own", or from and licence; `plugin.py lint` asks for it. Messages: `mail.py send keeper ... --kind handoff`.
## Checks
- Does the plan stand without the original?
- Was the licence read, not remembered?
- Did a real take get better, seen by someone who did not build it?
## Sources
- [Choose a License](https://choosealicense.com/licenses/): what MIT, Apache and GPL ask for; without a licence nobody may copy
- [ours] four hands, the way back in step 7
