---
id: revy/order
roles: revy, kitty, bossy
formats: all
steps: review
when: A change of the kit is ready and you are the second reader
gist: First ask whether the change should exist and does its aim, then the risky callers, then every line, then the tests; end with one clear verdict.
words: code review, order, steps, second reader, check change, diff, review workflow, kit code, scripts, start
see: revy/look-for, revy/repair-review, revy/instructions, revy/python-traps, revy/tests, revy/bad-inputs, revy/risk, revy/delete, revy/bypass, revy/flow, revy/verdict, revy/faults
---
## Do
1. Aim in one or two sentences: what and why. Unclear = send it back. Should this exist at all? Each line must be kept alive for ever.
2. `care.py change`: names, lines, state. Which kind is it? See Decide. Several kinds at once = ask for parts.
3. `care.py lint` and the tests first: a person does not look for what a machine finds. Red = back, unread.
4. Main place first. Is the design wrong, say it now and stop; the details would be wasted.
5. History: `git log --oneline -- <file>` in the kit. A file repaired often will need it again; read it harder.
6. Who calls this? Search each changed function, field, word and file name in scripts, agents, skills. Read the whole function around the change: `revy/look-for`, `revy/flow`.
7. Each line that people wrote. What you cannot follow, the next agent cannot either.
8. Deletes or overwrites: `revy/delete`. A lock or approval: `revy/bypass`. Privacy, outside data: `revy/risk`. Python: `revy/python-traps`.
9. Tests: `revy/tests`. Then two bad inputs on a throwaway copy: `revy/bad-inputs`.
10. Instructions: `revy/instructions`.
11. Verdict, all faults at once, with what you tried and did not check: `revy/verdict`.
12. After the repair read the new state whole: a repair is a change like any other and often brings its own fault. Hard changes here took 3 to 6 rounds. Does the description still fit?
Each point you proved goes into the kit's own list: `learn.py todo add "<wrong -> smallest repair>" --where <file> --from revy [--must]`. Repaired by another: try it, then `todo proved <n>` or `todo again <n>`.
## Decide
| Kind | Read above all |
|---|---|
| repair | `revy/repair-review`; only the repair, nothing else; no test for a single bug |
| new command | is it needed, help text, refusal, a test, a real use in the same change |
| clean-up | nothing may behave differently; an edited old test is a warning |
| setting, model list, patch | try it with the real file: one wrong value stops everything, and no test reads it |
| taking back | is the old state complete, also data written since |
| emergency | must be small. Try one thing at once: does it really stop the harm? Pass, then read it in full the same day |

Size: about 100 lines are easy, 200 good, 1000 too many. The same lines over many files count as more; a deleted file counts about one line, machine output little.
Pace: 250 lines an hour is a fair plan for careful reading; twice as fast means you skim. After an hour, pause or split.
No emergency: somebody waits, the day ends, much work went into it, a wished date. Emergency: work or data is being harmed now.
## Avoid
- The writer's explanation of the code before the code; it makes you see what he meant.
- Testing on real productions, queue or models.
- Repairing it yourself: then nobody has read the repair.
- "I'll clean it up later" as an answer. Now, or an issue with a number.
## With our tools
`care.py change`, `care.py lint`, `sh kitlib/tests/all.sh`, `care.py reviewed`.
Who calls a function: `craft/revy/_tools/revy_callers.py`.
## Checks
- Can you say the aim without the writer's words?
- Did you open the direct callers of what changed?
- Did you name parts you did not read?
## Sources
- [Google, Engineering Practices](https://google.github.io/eng-practices/): Navigating a CL, Looking for, Small CLs, Emergencies: order, size, main place first (read in full)
- [Software Engineering at Google](https://abseil.io/resources/swe-book/html/ch09.html), ch. 9 and 14: kinds of change, code as a burden, machines first, settings as first cause of large outages (read)
- [Zeller, Where the Bugs are](https://www.debuggingbook.org/html/ChangeCounter.html): often repaired files (read)
- [OWASP Code Review Guide 2.0](https://owasp.org/www-project-code-review-guide/), 6: 250 lines an hour for planning (read)
- [SmartBear, Best practices for peer code review](https://smartbear.com/learn/code-review/best-practices-for-peer-code-review/): at most about 60 minutes at a time (read; advice of a toolmaker)
- [ours] number of rounds; step 1 before the writer's explanation; no repair by revy
