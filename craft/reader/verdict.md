---
id: reader/verdict
roles: reader, keeper, producer
formats: all
steps: review
when: You have read a change and must answer
gist: Say clean or list faults with file, line, input and effect, worst first; and say in one line what you did not check.
words: verdict, report, comments, severity, blocker, nit, approve, refuse, how to write review, clean, findings
see: reader/faults, reader/order, reader/bad-inputs, producer/notes
---
## Do
1. One of two words first: clean, or faults.
2. Fault = file and line, how to make it happen, what came (with the error text), what should come. One fault, one number. In a survey of 872 developers, steps to repeat helped most (83 %), then the error trace (57 %), then a test case (51 %). Give the smallest input that still fails.
3. Order: data loss and false approval, wrong result in silence, crash, confusing instruction.
4. Name the weight: Must / Better / For your knowledge. Only Must stops the change.
5. All faults in one answer. Only exception: the design of the main place is wrong; say this at once and stop. A second round brings only what the repair made new.
6. Speak about the code, never about the writer. Give the reason. Point to the problem; the writer finds the repair, unless a hint saves a round.
7. It looks wrong but may be meant: ask why before calling it a fault. The answer belongs in the code or its comment, not only in the talk.
8. Doubts apart: "could not build an input for it".
9. Something done well: say it if others should copy it.
10. Close with what you tried and what was not read or not tried.
11. If the writer disagrees: a try, the kit's written rule or facts decide. Two equal ways: the writer's stays. If still open, the producer. Do not trade.
## Example
Faults.
1. Must. `film.py` 212: `cut` with an empty `picked` list writes a 0 s file and prints ok; should refuse.
2. Must. `skills/x` line 30 says `--fast`, the command does not know it.
Better: message in line 80 could name the shot.
Tried: empty list, old edit.json, tests. Not checked: behaviour while the queue runs.
(Invented.)
## Avoid
- "Looks good to me" alone.
- "Maybe consider perhaps ...": the writer cannot tell whether it stops him.
- Holding back a clear improvement for polish. But never pass what makes the kit worse, also not under pressure.
- Clean with a hidden "but". Always finding something: then nobody listens any more.
## Decide
| State | Verdict |
|---|---|
| any wrong result, loss, false yes | faults |
| only wishes | clean, wishes below |
| part not understood | faults: "cannot be followed", ask for simpler code, not for an explanation to you alone |
| edited since you read | read again |
| fault is older than this change | clean for the change, the old fault as an issue of its own |
## With our tools
`care.py reviewed clean|"<faults>" --by reader --state <state>`. Separate faults by plain sentences; the state must be the one you read, not a newer one. It keeps only the words; what you tried and did not check goes into your answer to the producer.
## Checks
- Can the writer repeat each fault from the text alone?
- Is it clear what stops the change?
- Are there a "tried" and a "not checked" line?
## Sources
- [Google, Engineering Practices](https://google.github.io/eng-practices/review/reviewer/comments.html): How to write comments, The standard, Pushback, Speed: reasons, labels, equal ways, better not perfect (read)
- [Software Engineering at Google](https://abseil.io/resources/swe-book/html/ch09.html), ch. 9: all at once, ask why first (read)
- [Zeller, Tracking Bugs](https://www.debuggingbook.org/html/Tracking.html): the survey (2008), one fault a report (read)
- [OWASP Code Review Guide 2.0](https://owasp.org/www-project-code-review-guide/), 6.2 and Do's: what a report holds, tests done; no invented faults (read)
