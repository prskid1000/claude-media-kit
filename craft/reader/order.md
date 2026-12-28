---
id: reader/order
roles: reader, keeper, producer
formats: all
steps: review
when: A change of the kit is ready and you are the second reader
gist: First ask whether the change should exist and does its aim, then the risky callers, then every line, then the tests; end with one clear verdict.
words: code review, order, steps, second reader, check change, diff, review workflow, kit code, scripts, start
see: reader/look-for, reader/tests, reader/risk, reader/verdict, reader/faults
---
## Do
1. Read the aim in one or two sentences. Unclear aim = send it back; you could only check spelling.
2. `care.py change`: names, number of lines, state. Is it one thing? If it mixes repair, new feature and clean-up, ask for parts. Readers lose sharpness after about an hour and above some hundred lines.
3. Main place first: is the design right? If not, stop here and say it; details would be wasted.
4. Who calls this? Search each changed function, field, word and file name in scripts, agents, skills.
5. Now each line that people wrote. What you cannot follow, the next agent cannot either.
6. Go through the list of `reader/look-for` and the special dangers of `reader/risk`.
7. Tests: `reader/tests`. Run them; then try one bad input on a throwaway copy.
8. Read the instructions like an agent who knows nothing: can it be done wrong while obeying?
9. Verdict and what you did not check: `reader/verdict`.
10. After the repair read the new state again, not only the repaired line.
## Avoid
- Reading the explanation of the writer first; it makes you see what he meant.
- Testing on real productions, queue or models.
- Repairing it yourself: then nobody has read the repair.
## With our tools
`care.py change`, `care.py lint`, `sh kitlib/tests/all.sh`, `care.py reviewed`.
MISSING: the change file has no list of callers; you must search for them.
## Checks
- Can you say the aim without the writer's words?
- Did you open at least the direct callers of what changed?
- Did you name parts you did not read?
## Sources
- [Google, What to look for in a code review](https://google.github.io/eng-practices/review/reviewer/looking-for.html): what to look at, every line, say which parts were read (read)
- [Google, Small changes](https://google.github.io/eng-practices/review/developer/small-cls.html): small, one-purpose changes (read in part)
- [SmartBear, Best practices for peer code review](https://smartbear.com/learn/code-review/best-practices-for-peer-code-review/): 200 to 400 lines, about 60 minutes (read; one company's team, sold as advice by a toolmaker)
- [Google, The standard of code review](https://google.github.io/eng-practices/review/reviewer/standard.html): aim of the review (read)
