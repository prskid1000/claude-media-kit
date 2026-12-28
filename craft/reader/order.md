---
id: reader/order
roles: reader, keeper, producer
formats: all
steps: review
when: A change of the kit is ready and you are the second reader
gist: First ask whether the change should exist and does its aim, then the risky callers, then every line, then the tests; end with one clear verdict.
words: code review, order, steps, second reader, check change, diff, review workflow, kit code, scripts, start
see: reader/look-for, reader/repair-review, reader/instructions, reader/python-traps, reader/tests, reader/risk, reader/flow, reader/verdict, reader/faults
---
## Do
1. Aim in one or two sentences: what and why. Unclear = send it back. Should this exist at all? Each line must be kept alive for ever.
2. `care.py change`: names, lines, state. Which kind is it? See Decide. Several kinds at once = ask for parts.
3. `care.py lint` and the tests first: a person does not look for what a machine finds. Red = back, unread.
4. Main place first. Is the design wrong, say it now and stop; the details would be wasted.
5. Who calls this? Search each changed function, field, word and file name in scripts, agents, skills. Read the whole function around the change: `reader/look-for`, `reader/flow`.
6. Each line that people wrote. What you cannot follow, the next agent cannot either.
7. Touches deleting, approvals, privacy, outside data: `reader/risk`. Python: `reader/python-traps`.
8. Tests: `reader/tests`. Then one bad input on a throwaway copy.
9. Instructions: `reader/instructions`.
10. Verdict, all faults at once, with what you tried and did not check: `reader/verdict`.
11. After the repair read the new state whole. Does the description still fit?
## Decide
| Kind | Read above all |
|---|---|
| repair | `reader/repair-review`; only the repair and its test, nothing else |
| new command | is it needed, help text, refusal, a real use in the same change |
| clean-up | nothing may behave differently; an edited old test is a warning |
| setting, model list, patch | try it with the real file: such lines break more than code does |
| taking back | is the old state complete, also data written since |
| emergency | does it stop the harm? Pass quickly, then read it in full afterwards |

Size: about 100 lines are easy, 200 good, 1000 too many. The same lines over many files count as more; a deleted file or machine output as less.
## Avoid
- The writer's explanation of the code before the code; it makes you see what he meant.
- Testing on real productions, queue or models.
- Repairing it yourself: then nobody has read the repair.
- "I'll clean it up later" as an answer. Now, or an issue with a number.
## With our tools
`care.py change`, `care.py lint`, `sh kitlib/tests/all.sh`, `care.py reviewed`.
MISSING: the change file has no list of callers; you must search for them.
## Checks
- Can you say the aim without the writer's words?
- Did you open the direct callers of what changed?
- Did you name parts you did not read?
## Sources
- [Google, Engineering Practices](https://google.github.io/eng-practices/): Navigating a CL, Looking for, Small CLs, Emergencies: order, size, main place first (read in full)
- [Software Engineering at Google](https://abseil.io/resources/swe-book/html/ch09.html), ch. 9 and 14: kinds of change, code as a burden, machines first, settings as main cause of big failures (read)
- [SmartBear, Best practices for peer code review](https://smartbear.com/learn/code-review/best-practices-for-peer-code-review/): at most about 60 minutes at a time (read; advice of a toolmaker)
- [ours] step 1 before the writer's explanation; no repair by the reader
