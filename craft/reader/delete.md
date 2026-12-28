---
id: reader/delete
roles: reader, keeper
formats: all
steps: review
when: A change deletes, moves, replaces or overwrites files
gist: Ask what it does with an empty list, a linked folder, a second run and an output equal to its input; then see it on a copy.
words: delete, rmtree, unlink, clean, cleanup, overwrite, move, replace, truncate, empty list, link, output is input, lost file, half written
see: reader/risk, reader/bypass, reader/bad-inputs, keeper/incident
---
## Why
At Google a clean-up was started a second time. Its list of machines was rightly empty, "empty" was read as "all", and nearly every machine of that kind was wiped. The code had worked for years.
## Do
1. Find the places: search the change for `unlink`, `rmtree`, `replace`, `rename`, `move`, `copy`, `write_text`, `open(..., "w")`, and `-y` of ffmpeg. The last ones delete too: the old content is gone.
2. Empty list, empty name, missing setting: must mean "nothing", never "everything". `folder / ""` is the folder itself.
3. Border: resolve the path first, then ask whether it lies below the one folder the kit made itself. The border folder itself is not allowed either.
4. Link or junction inside the folder: is it followed? Test with one that leads to a dummy file outside.
5. Choice by age or name: age comes from the file's clock, and a copied file may bring an old date. A pattern like `*-v1*` also takes `-v10`.
6. Shown first, done only after a clear word? Is the shown list the one that is deleted, or is it made anew?
7. How much at most? Ten times more than usual = stop and ask.
8. Second run, and a run broken off in the middle: what is there, what does the next start believe?
9. Output equal to input, to a guide file or to an approved take: must refuse. Compare resolved paths, not text.
10. Replacing: write beside it, check the new file, then `os.replace` within one disk. Failed = the old one is untouched and the temporary file goes.
11. Way back: undo, git, or a delay before the real deletion. Was the way back walked once?
## Decide
| What is it | Allowed |
|---|---|
| the kit's own temporary file, can be made again | delete, list shown |
| takes, masters, owner's files | no command deletes them; at most set aside, on the owner's word |
| record that says who approved what | never deleted, only added to |
| big and may be needed | delay: web services keep deleted data mostly 15 to 60 days; here disk space decides, ask the owner |
## Avoid
- `ignore_errors=True` where the message then says "deleted". It hides what stayed.
- Trusting a safety copy nobody has restored. The restoring counts, not the copy.
- A new helper that deletes "whatever it is given": the border belongs inside the helper.
## Example
Tests for `clean`: one old file inside, one new inside, one old outside. After the show run all three exist; after `--yes` only the first is gone. Add: nothing to delete; a link inside to a folder outside; second run.
## With our tools
`care.py clean` shows, `--yes` deletes; it goes through a list of single files, so an empty list deletes nothing, and the first three cases above are tested. The link case is not.
MISSING: one common helper for deleting with the border inside; each script deletes in its own way.
## Checks
- Was the empty list tried?
- Was a link to outside tried?
- Is output equal to input refused?
- Does a broken-off run leave the old file whole?
## Sources
- [Site Reliability Engineering, Google](https://sre.google/sre-book/automation-at-google/), ch. 7 Automation: the wiped machines, sanity checks, safe to run twice (read)
- [The same, ch. 26 Data Integrity](https://sre.google/sre-book/data-integrity/): delay before deletion, restoring counts (read)
- [OpenSSF, Secure Coding Guide for Python](https://best.openssf.org/Secure-Coding-Guide-for-Python/): one true path first, clean up through `with` (read)
- [ours] output equal to input (has happened here), age and patterns, table
