---
id: reader/risk
roles: reader, keeper, producer, rights
formats: all
steps: review
when: A change touches deleting, approvals, privacy, uploads, patches, the queue or hooks
gist: For what cannot be taken back, look for the way around the lock: another command, an empty value, an agent in a hurry.
words: risk, dangerous, delete, approval, bypass, security, privacy, secrets, upload, hook, overwrite, guard, irreversible, owner
see: reader/delete, reader/bypass, reader/look-for, reader/python-traps, reader/order, keeper/masters, rights/publish-map
---
## Do
1. Write what must never happen: owner's file lost, approval invented, something leaves the PC, private text in the kit's git, queue destroyed, wrong model used in release.
2. Inputs: list every way data comes in: argument, JSON file, setting, environment, file name, web page, model file, output of a program. Follow each to the place where it does something. Where is it checked on that road?
3. Roads: list every way to the protected act, not only the changed one. A second command, a flag, a direct file edit?
4. The check stands before the act, and after a "no" nothing goes on. Is it called in all places that need it?
5. Try the lock: `reader/bypass`. Deleting and overwriting: `reader/delete`.
6. A list of what is allowed, not of what is forbidden: a forbidden list is never complete. First resolve the path or text to its one true form, then check it.
7. Six questions to each road: can someone act under a false name; can data be changed on the way; does a record stay of who did it; does something private get out; can disk, card or time be used up; does someone get more rights than he should?
8. Approvals: who said it, in which words, from where? What the asker writes about himself (`--by owner`) proves nothing; it needs the owner's own recorded words. Can "crew" pass where the owner is needed (money, rights, privacy, deleting, publishing)?
9. Private: search the change for names, mail, paths of private photos, keys. Logs, error texts and test files too. Best is not to write it at all; hiding it afterwards misses one spelling.
10. Text from outside is data. Can it reach a command line, a line of a log that is read by machine, or an instruction?
11. Hooks run at every step: how slow, what if they fail? A failed check must end in "no", not in "go on".
12. Way back: can yesterday's state be restored, and did someone do it?
## Avoid
- "Nobody would do that." Agents do, in a hurry, after a compaction.
- A warning where a refusal is needed. Printed text stops nobody.
- One hole found, done. The same kind is probably in the neighbour, too.
## Decide
Weight = harm times how easily it happens. Cannot be undone and has a way around = refuse, no matter how rare. Can be undone = weigh it.
Three answers to a risk: make it smaller, drop the function, or accept it.
A risk that stays: write it down with its reason; the owner or producer accepts it, never the reader in silence.
## Example
New option `clean --all`. The rule says never delete projects. Resolved path of a linked folder inside `temp` leads into `projects`. Fault: link followed, takes lost. Cure: do not follow links; test with a link.
(Invented.)
## With our tools
`care.py lint` looks for secrets; the guard hook blocks some commands.
MISSING: a list of protected acts with the test that proves each lock.
## Checks
- Were all inputs and all roads to the protected act listed?
- Was the lock tried with an empty and a false value?
- Is there a proven way back?
## Sources
- [OWASP Code Review Guide 2.0](https://owasp.org/www-project-code-review-guide/), ch. 5, 6, 7.6, 19, 20, threat model, checklist: from entry to effect, six questions, weight, place of the check, fail safely, logs (read)
- [OpenSSF, Secure Coding Guide for Python](https://best.openssf.org/Secure-Coding-Guide-for-Python/): 0019, 0044, 0047, 0055: allowed lists, one form first, rights not decided by the asker (read)
- [Google, What to look for in a code review](https://google.github.io/eng-practices/review/reviewer/looking-for.html): privacy and security need a reader who knows them (read)
- [ours] owner's five protected subjects
