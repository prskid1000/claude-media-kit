---
id: keeper/history
roles: keeper, reader
formats: all
steps: all
when: It worked last week, a change in the kit must be taken back, or a script was overwritten
gist: A saved state can nearly always be brought back, an unsaved one only by luck; save one matter at a time and let a test find the change that broke it.
words: git, history, bisect, blame, commit, undo, revert, reset, reflog, lost change, last good version, overwritten script
see: keeper/repair, keeper/incident, reader/tests, keeper/versions
---
## Do
1. Before any risky step: is the present state saved? If not, copy the changed files aside first.
2. One save = one matter. Title: short, says what it does; below it why, and what was there before.
3. Repair and tidying never in the same save.
4. Search the breaking change by halves: last good, first bad, one test that answers yes or no. `git bisect run <test>` does it alone; a hundred saves take seven tries.
5. Do that in a separate worktree. In the live kit it would switch scripts under running agents.
6. A line looks odd? Ask who changed it and why (`git blame`, `git log -p -- <file>`) before removing it. Odd lines are often old repairs.
7. Take back by a new save that undoes the old one (`git revert`). History stays true.
8. Something saved seems lost: `git reflog`, then `git fsck --lost-found`. Do it soon; loose states are swept away after weeks to months.
9. Never saved, but once shown by `care.py change` or read by a reader? That command stores the whole kit as a loose state. `.state/reviews.jsonl` holds the ids of read ones: `git -C D:/Media/.claude show <state>:kitlib/<file>` prints the file. Look with `show`, copy it out, compare.
10. The bug itself is not steady? Run the test several times at each half, or bisect will name an innocent save.
## Decide
| Want | Way |
|---|---|
| see an old file | `git show <save>:<file>`; changes nothing |
| undo a saved change | `git revert` |
| undo unsaved work | only after a look at the difference and a copy aside; only step 9 may still help |
| hand-written file of a production | `care.py old <file>`; the kit's git does not hold it |
| old asset | its version in the library |
## Avoid
- `reset --hard`, `checkout -- <file>`, `restore`, `clean -f` while anything is unsaved. They ask nothing.
- Films, models or pictures in git: once in, they stay in the history and weigh for ever.
- Rewriting history to look tidy.
- Saving "various fixes".
## With our tools
`care.py change` shows the difference and its state id; `care.py reviewed` notes the reader's answer to that id; `care.py save "<title>" "<more>"` keeps it only if exactly this state was read clean and the tests pass. Uploads nothing.
## Checks
- Could you take back this one matter without losing another?
- Does the title tell a stranger what changed, and the text why?
- Did the test really fail on the bad and pass on the good state?
## Sources
- [Pro Git, 2nd ed. (Chacon, Straub)](https://git-scm.com/book/en/v2): 2 Undoing Things; 5 Commit Guidelines; 7 Reset Demystified and Debugging with Git; 10 Maintenance and Data Recovery
- Site Reliability Engineering (Google, 2017), ch. 8 Release engineering, 9 Simplicity: small single changes
- [ours] loose states of `care.py` (tried); worktree rule for a kit in use
