---
id: reader/look-for
roles: reader, keeper
formats: all
steps: review
when: You read a change of scripts or instructions line by line
gist: Hunt for results that look right and are not: a check that did not run, an empty list that passes, a default that says yes.
words: checklist, what to look for, bug, silent failure, edge case, wrong result, design, complexity, naming, instructions, false pass
see: reader/tests, reader/risk, reader/flow, reader/python-traps, reader/instructions
---
## Do
Ask in this order:
1. Need: is it the simplest thing that solves today's problem? Building for imagined cases is a fault, too.
2. Truth of messages: can it print "ok", "0 faults", "approved" without having looked? Try: empty folder, missing file, tool not found, crash in the middle.
3. Numbers: frames or seconds, 0 or 1 at the start, rounding, 23.976 against 24, wide and high exchanged.
4. Text: Bengali or Japanese names, blanks, quotes, long paths, `\` and `/`, encoding on Windows.
5. Files: written half when interrupted? Overwritten without a copy? Path outside of D:/Media?
6. At once: two processes write one file; the queue is running.
7. Errors: is something swallowed? Does it stop where it can no longer be right, and does the exit code tell the truth? Python cases: `reader/python-traps`.
8. What is absent: no test, no help text, no line in the instruction, no case for old files. Absence is harder to see than a wrong line; use this list.
9. Words: names tell what the thing does; comments tell why.
10. Instructions, help and messages: `reader/instructions`. Do they still describe what the code now does?
11. "Cannot happen" branches: they must stop loudly, not fall through.
## Avoid
- Trusting a green test before you know what it asks.
- Skipping the dull file. Settings changes caused more big failures at Google than code did.
## Example
`faults = check(clips)`; `if not faults: print("clean")`. With a wrong folder `clips` is empty, so are the faults, and the film is "clean". Cure: refuse when nothing was checked, and print how many were.
## Decide
Wrong result in silence is worse than a crash: bad data gets stored and fails days later, far from its cause. Put it on top, also when it is rare.
## With our tools
`care.py lint` finds dead names, sizes, secrets. It cannot see meaning.
## Checks
- Was the empty case tried?
- Does each message about success count what was looked at?
- Were absent things listed?
## Sources
- [Google, What to look for in a code review](https://google.github.io/eng-practices/review/reviewer/looking-for.html): design, function, complexity, tests, names, comments, docs (read)
- [Zeller, Asserting Expectations](https://www.debuggingbook.org/html/Assertions.html): stop early, bad data as a time bomb, "cannot happen" (read)
- [OWASP Code Review Guide 2.0](https://owasp.org/www-project-code-review-guide/), ch. 20: fail into a safe state; not every error is an exception (read)
- [Software Engineering at Google](https://abseil.io/resources/swe-book/html/ch14.html), ch. 14: settings (read)
- [SmartBear, Best practices for peer code review](https://smartbear.com/learn/code-review/best-practices-for-peer-code-review/): lists catch what is left out (read)
- [ours] empty input that prints "clean", Windows and script cases
