---
id: kitty/repair
roles: kitty, revy, bossy
formats: all
steps: all
when: A command fails, gives wrong results, or an old fault is back
gist: Make the fault happen on purpose, change one thing, and leave the kit changed so that it cannot come back unseen.
words: bug, fix, error, traceback, reproduce, root cause, comfyui error, out of memory, crash, regression, debug, issue
see: kitty/incident, kitty/history, kitty/comfyui, revy/tests, kitty/models, kitty/faults, revy/risk
---
## Do
1. Harm still going on? `kitty/incident` first. Save the exact command, input, output, versions, free memory, and in one line: expected, got instead.
2. Repeat it, smaller and smaller: fewer frames, dummy picture, without model. A long chain: look in the middle, then in the bad half. If you cannot repeat it, do not repair; add a message that will tell more next time.
3. When did it last work? What changed since: update, patch, setting, battery, full disk, another job? `kitty/history` finds the change. Try the likely and cheap causes first, and tests whose answer rules one cause out.
4. Write the cause as one sentence: "because X, at Y happens Z". Predict something else that must then also fail, and try it. If the prediction is wrong, so is the cause. A true cause is wrong by itself (code or data breaks its own rule) and brings the fault about: take it away and the fault goes, put it back and it returns.
5. Change the place where it begins. One change at a time.
6. Same cause elsewhere? Search the pattern in all scripts.
7. Try it by hand: the fault comes on the old code and not on the new. A fault that comes only sometimes: count in ten runs before and ten after; one good run proves nothing. All old tests stay green. Then `revy`.
8. The repair is the guard: no test for a single bug, tests are for features. Should a script refuse this from now on, or do it right by itself? Else a line in the guide of the agent who does the work, with a cue. A rule in text is the weaker lock.
9. Note cause and change at the issue, not only "fixed". Tries that did not help are noted too: they save the next one the same hour.
## Decide
| Sign | Look first at |
|---|---|
| slow, no error | power, other job, memory moved to disk |
| out of memory at a size that worked | something still loaded, other program |
| picture broken only for some sizes | multiples of 16 or 32, frames count |
| worked yesterday | update, patch lost |
| good on one shot, bad on the next | input, not kit: tell camy |
## Avoid
- Taking two things that happen together for cause and effect.
- "Try again" as a repair. If it passes the second time, the cause is still there.
- `except: pass`.
- Repairing taste: a dull take is no bug.
- Trying on the owner's production.
## With our tools
`render.py list`, `render.py log <id>` (last 15 lines; all of it in `.state/queue/`), `studio.py` faults, `learn.py fixed <issue> "<check>"`, `setup.py save-patch`, tests of the touched areas: `sh kitlib/tests/all.sh`, everything once at the end: `all.sh full`.
MISSING: a small package made at each failure (command, input, log, versions), so that step 1 is done already.
## Checks
- Was the fault seen before and not seen after?
- Is the cause one sentence with a "because"?
- Did other places with the same pattern get repaired?
## Sources
- [Google, What to look for in a code review](https://google.github.io/eng-practices/review/reviewer/looking-for.html): tests that fail when the code breaks (read)
- [Google, Small changes](https://google.github.io/eng-practices/review/developer/small-cls.html): one thing per change (read in part)
- Site Reliability Engineering (Google, 2017), ch. 12 Effective troubleshooting: report, halving, what changed, order of tests, notes, failed tries; ch. 17 Testing: old faults as tests, faults that come sometimes
- [The Debugging Book (Andreas Zeller), Introduction to Debugging](https://www.debuggingbook.org/html/Intro_Debugging.html): steps 2, 4, 5, 6: guess, predict, test; what makes a cause
- [ours] table from our issues
