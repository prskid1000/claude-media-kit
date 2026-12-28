---
id: reader/look-for
roles: reader, keeper
formats: all
steps: review
when: You read a change of scripts or instructions line by line
gist: Hunt for results that look right and are not: a check that did not run, an empty list that passes, a default that says yes.
words: checklist, what to look for, bug, silent failure, edge case, wrong result, design, complexity, naming, instructions, false pass
see: reader/tests, reader/bad-inputs, reader/risk, reader/bypass, reader/flow, reader/python-traps, reader/instructions
---
## Do
Ask in this order:
1. Need: is it the simplest thing that solves today's problem? Building for imagined cases is a fault, too.
2. Truth of messages: can it print "ok", "0 faults", "approved" without having looked? Try: empty folder, missing file, tool not found, crash in the middle, half of the work done. A new error must also reach the status line, else the old "all right" stays there.
3. Numbers: frames or seconds, 0 or 1 at the start, rounding, 23.976 against 24, wide and high exchanged.
4. Text: Bengali or Japanese names, blanks, quotes, long paths, `\` and `/`, encoding on Windows.
5. Files: written half when interrupted? Overwritten without a copy? Path outside of D:/Media?
6. At once: two processes write one file; the queue is running.
7. Errors: is something swallowed? Does it stop where it can no longer be right, and does the exit code tell the truth? Python cases: `reader/python-traps`.
8. What is absent: no test, no help text, no line in the instruction, no case for old files. Absence is harder to see than a wrong line; use this list.
9. Words: names tell what the thing does; comments tell why.
10. Instructions, help and messages: `reader/instructions`. Do they still describe what the code now does?
11. "Cannot happen" branches: they must stop loudly, not fall through.
12. New library or model: does the kit already hold one that can do it? Licence, size, source, is it in the setup list?
13. A comment that explains WHAT a tangled line does: ask for a simpler line. A strange but needed line: ask for the WHY beside it.
## Avoid
- Trusting a green test before you know what it asks.
- Skipping the dull file. Google counts changed settings as the first cause of its large outages.
## Example
`faults = check(clips)`; `if not faults: print("clean")`. With a wrong folder `clips` is empty, so are the faults, and the film is "clean". Cure: refuse when nothing was checked, and print how many were.
## Decide
Wrong result in silence is worse than a crash: bad data gets stored and fails days later, far from its cause. Put it on top, also when it is rare.
Too tangled? Count the decisions in a function (`if`, `for`, `while`, `except`, `and`, `or`) plus 1. Up to 10 fine; 11 to 15 look twice; 16 to 20 needs a reason; above, ask for parts. Estimated chance that a repair there brings a new fault: 5 % up to 10, 20 % from 20, 40 % above 50.
## With our tools
`care.py lint` finds dead names, sizes, secrets. It cannot see meaning.
## Checks
- Was the empty case tried?
- Does each message about success count what was looked at?
- Were absent things listed?
## Sources
- [Google, What to look for in a code review](https://google.github.io/eng-practices/review/reviewer/looking-for.html): design, function, complexity, tests, names, comments, docs (read)
- [Zeller, Asserting Expectations](https://www.debuggingbook.org/html/Assertions.html): stop early, bad data as a time bomb, "cannot happen" (read)
- [OWASP Code Review Guide 2.0](https://owasp.org/www-project-code-review-guide/), ch. 6, 20: counting decisions with the estimates, fail into a safe state (read)
- [Software Engineering at Google](https://abseil.io/resources/swe-book/html/ch14.html), ch. 14: settings (read)
- [SmartBear, Best practices for peer code review](https://smartbear.com/learn/code-review/best-practices-for-peer-code-review/): lists catch what is left out (read)
- [ours] empty input that prints "clean", Windows and script cases, status line, new library
