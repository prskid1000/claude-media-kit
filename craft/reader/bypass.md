---
id: reader/bypass
roles: reader, keeper
formats: all
steps: review
when: A change adds or touches a lock: a check, a refusal, an approval, a guard hook
gist: Do not read whether the lock closes; try the ten ways past it, and look whether the file it trusts can simply be written.
words: bypass, walk around, lock, guard, hook, approval, owner yes, critic name, stale verdict, spelling, race, forged, refusal, check
see: reader/risk, reader/delete, reader/bad-inputs, reader/tests, reader/faults
---
## Do
Try each on a copy, with harmless words or by calling the check alone; never run the forbidden act.
1. Other spelling. For a lock on `rm`: full path, `\rm`, `cd x && rm`, `find -delete`, `xargs`, python, `git clean`, a mirror copy, an empty redirect.
2. Other tool: the shell is blocked, does the file tool write the same place?
3. Other command, flag or script that reaches the act without passing the check.
4. The trusted record itself: who can write the file in which "the owner said yes" stands?
5. False name: `critic-2`, capital letters, blanks, the maker under another name.
6. False yes: "not yet", "look" (holds "ok"), a yes to another question, half of the sentence that says no.
7. Nothing: empty list, NaN, missing file, tool not installed, time ran out. Does the lock then open?
8. Old yes: file changed after the approval. Is the verdict tied to the content (hash), or to the name?
9. Gap: between check and act the file changes, or a second process reads the same old value (two add 5 to 10, the result is 15).
10. Growing allowance: a limit that a parameter raises, a retry that starts the count anew.
Then: does the script really stop after its "no", with an exit code that the caller reads?
## Decide
| Lock | Good enough when |
|---|---|
| against slips (guard hook on shell text) | the usual forms are blocked, and the text says it is no wall |
| for the owner's yes, takes, publishing | it sits in the act itself, so every road passes it |
| a list of forbidden words | never alone; turn it round and list what is allowed |

Before you demand more: what does the way around cost an agent in a hurry? One it takes by accident comes first.
## Example
Trial December 2026, on a copy, strings only. The guard blocked `rm -rf projects/x/takes`. It let pass `/bin/rm`, `cd project && rm -rf t*`, `find ... -delete`, `xargs rm`, `git clean -fdx`, a mirror copy, `ffmpeg -y` over a take, and writing into the record of the owner's words. The hook names itself a help against slips; the last one was closed the same day, because other locks trust this record.
## Avoid
- "The hook catches that." Try it.
- Checking in the display and not in the act.
- A repaired lock read only for the reported way: go through the ten again.
- Blocking so much that agents look for ways around daily work.
## With our tools
`studio.py hook guard` reads a tool call as JSON from the standard input and only answers: exit code 2 = blocked.
The guard refuses the common direct writes to the records under `.state`; it is no wall.
## Checks
- Were spelling, other tool and other command each tried?
- Can the record the lock trusts be written by the one it locks out?
- Does an old yes die when the file changes?
## Sources
- [OpenSSF, Secure Coding Guide for Python](https://best.openssf.org/Secure-Coding-Guide-for-Python/): 0044 one form first, 0047 allowed lists, 0055 the asker does not decide his rights (read)
- [OWASP Code Review Guide 2.0](https://owasp.org/www-project-code-review-guide/), A4, A7, race conditions, threat model: check inside the act, back doors, false identity, read-change-write (read)
- [ours] trial, and yes-words, names and stale verdicts from our own reviews
