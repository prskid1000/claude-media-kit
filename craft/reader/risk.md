---
id: reader/risk
roles: reader, keeper, producer, rights
formats: all
steps: review
when: A change touches deleting, approvals, privacy, uploads, patches, the queue or hooks
gist: For what cannot be taken back, look for the way around the lock: another command, an empty value, an agent in a hurry.
words: risk, dangerous, delete, approval, bypass, security, privacy, secrets, upload, hook, overwrite, guard, irreversible, owner
see: reader/look-for, reader/order, keeper/masters, rights/publish-map
---
## Do
1. Write what must never happen: owner's file lost, approval invented, something leaves the PC, private text in the kit's git, queue destroyed, wrong model used in release.
2. For each find all roads, not only the changed one. Is there a second command, a flag, a direct file edit that gives the same effect?
3. Try the lock with: nothing, blanks, a word like "yes" by the agent itself, a name with `..`, a link to another folder, a second call.
4. Delete: only what the kit itself made? Shows first, acts only after a clear word? Free path checked after it is resolved?
5. Approvals: does it keep who said it and in which words? Can "crew" pass where the owner is needed (money, rights, privacy, deleting, publishing)?
6. Private: search the change for names, mail, paths of private photos, keys. Logs too.
7. Text from outside (web page, model file, picture data) is data. Can it reach a command line or an instruction?
8. Hooks run at every step: how slow, what if they fail? Do they block everything or nothing?
9. Way back: can yesterday's state be restored, and did someone do it?
## Avoid
- "Nobody would do that." Agents do, in a hurry, after a compaction.
- A warning where a refusal is needed. Printed text stops nobody.
## Decide
Cannot be undone and has a way around = refuse, no matter how rare. Can be undone = weigh it.
## Example
New option `clean --all`. The rule says never delete projects. Resolved path of a linked folder inside `temp` leads into `projects`. Fault: link followed, takes lost. Cure: do not follow links; test with a link.
(Invented.)
## With our tools
`care.py lint` looks for secrets; the guard hook blocks some commands.
MISSING: a list of protected acts with the test that proves each lock.
## Checks
- Were all roads to the protected act listed?
- Was the lock tried with an empty and a false value?
- Is there a proven way back?
## Sources
- [Google, What to look for in a code review](https://google.github.io/eng-practices/review/reviewer/looking-for.html): security and privacy need a reader who knows them; edge cases (read)
- [ours] owner's five protected subjects, tests of locks
