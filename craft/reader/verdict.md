---
id: reader/verdict
roles: reader, keeper, producer
formats: all
steps: review
when: You have read a change and must answer
gist: Say clean or list faults with file, line, input and effect, worst first; and say in one line what you did not check.
words: verdict, report, comments, severity, blocker, nit, approve, refuse, how to write review, clean, findings
see: reader/faults, reader/order, producer/notes
---
## Do
1. One of two words first: clean, or faults.
2. Fault = file and line, input or situation, what happens, what should happen. One sentence each.
3. Order: data loss and false approval, wrong result in silence, crash, confusing instruction.
4. Name the weight: must be repaired / better, not needed. Only the first kind stops the change.
5. Speak about the code, never about the writer. Give the reason. Point to the problem; the writer finds the repair, unless a hint saves a round.
6. Doubts apart: "could not build an input for it".
7. Something done well: say it if others should copy it.
8. Close with what was not read or not tried.
9. If the writer disagrees: facts, a try, or the kit's written rule decide. If still open, the producer. Do not trade.
## Example
Faults.
1. `film.py` 212: with an empty `picked` list `cut` writes a 0 s file and prints ok; should refuse. Must.
2. `skills/x` line 30 says `--fast`, the command does not know it. Must.
Better: message in line 80 could name the shot.
Not checked: behaviour while the queue runs.
(Invented.)
## Avoid
- "Looks good to me" alone.
- "Maybe consider perhaps ...": the writer cannot tell whether it stops him.
- Holding back a clear improvement for polish.
- Clean with a hidden "but".
## Decide
| State | Verdict |
|---|---|
| any wrong result, loss, false yes | faults |
| only wishes | clean, wishes below |
| part not understood | faults: "cannot be followed", ask for simpler code, not for an explanation to you alone |
| edited since you read | read again |
## With our tools
`care.py reviewed clean|"<faults>" --by reader --state <state>`.
## Checks
- Can the writer repeat each fault from the text alone?
- Is it clear what stops the change?
- Is there a "not checked" line?
## Sources
- [Google, How to write review comments](https://google.github.io/eng-practices/review/reviewer/comments.html): kind, reasons, weight of remarks, simpler code instead of an answer in the review (read)
- [Google, The standard of code review](https://google.github.io/eng-practices/review/reviewer/standard.html): approve when it surely improves the whole; how to end a quarrel (read)
