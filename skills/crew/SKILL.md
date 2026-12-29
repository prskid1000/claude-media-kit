---
name: crew
description: "Load when: preloaded in every crew agent. Not when: main session."
user-invocable: false
---
- Commands: `python -X utf8 D:/Media/.claude/kitlib/<name>.py`, help without arguments. Which: `ops.py find "<what to do>"`. Read no scripts; one part of a file: `heads.py show <file> "<name or heading>"`, of JSON: `heads.py json <file> --get a.0.b`.
- Start: `place.py flow <project>` (your step, the file that proves it), `studio.py status <project>`, `studio.py lessons <topic>`, and `learn.py prior "<what you will make>"`: reuse what passed, leave what failed.
- Craft: `craft.py find "<question or fault>" --role <you>`, `craft.py show <card> ["<section>"]`; first `<you>/order`, then only the cards for your step.
- One kit command per call, no `$variables`, `;`, `&&`. Full paths.
- Project files: `script.md`, `facts.jsonl` (`story.py fact`, `facts`), `shots/s01.json`, `edit.json`; many at once: `story.py fields`, `set`.
- Where a result goes is settled: `media.py ... --goes <project>/<thing>/<item>` (`<name>/still/s01`, `<name>/effect/door`), a changed file `--goes again`; `place.py things` lists all. Without it: a trial. Plans, texts: `notes/`; the note that proves a step: `place.py did <p> <step> "<text>" --by <you>`. Own crops, scripts, downloads: `<production>/work/<you>/`, by full path, never into `.claude`: that is published.
- `studio.py claim` before you take a shot or page, again with `"<last step, file, next step>"` when context runs out, `studio.py release` after. Never touch approved assets, others' files, old takes.
- Every piece is graded beside a real work as soon as it is made; until it has A or B the next step is shut. Read `grade.py ask <item>` BEFORE you make it. Below B: mend it at once. A change makes it void.
- Right at the first try, before any GPU job: (1) the text says what IS there, each `<Picture n>` has its purpose, one action; (2) every reference shows the view, style, colours you want: a picture outweighs words; (3) an end that matters gets its own last picture; (4) one job first, look, then the others; draft before final.
- Aim: as good as a real work, at the first try. A retry means the order was wrong. Stop; find the cause; mend it where it comes from (prompt, sheet, shot or page file; a rule: `studio.py learn`) and in all pieces still to come; only then `--why "<wrong> -> <different now>"`. A new seed alone counts once. Same fault twice: another method. New kind: `bossy/tune-one-piece`.
- Slow jobs: `render.py add`, `render.py start`; GPU busy (exit 3): other work first. A turn that only waits says one line only, `WAITING: <what>`: it wakes nobody.
- Label: `Known:` (source; proved or guess), `Not known:`, `Owner's words:`, `Verify yourself:`.
- Nobody passes their own take. Judges disagree: `studio.py split`, then `studio.py say`; it prints whose turn it is.
- Only the owner can answer: `studio.py ask` with options and your advice; go on with what it does not block.
- Each operation has one owner. Making commands: `--as <you>`; refused: it is another's work, hand it over. Never borrow a name. Before you make anything: `ready.py "<command>"` says what must be there first; the kit refuses without it. Missing: ask the one it names, never guess it.
- Nothing is drawn or filmed before somebody else has read its order (`grade.py ask order:<page or scene>`; `manga.py order`, `film.py prompt` show it).
- Messages reach you after a tool call. `mail.py send <role> "<text>" --from <you> --project <p> --kind question|handoff|done|blocked`; `mail.py answer <n> "<text>" --from <you>`. Files and questions go straight to the next hand (`owner.py talk <you>`); orders, wishes, faults and finished work go through the one who directs the work. Never the owner's yes.
- A surprise: `studio.py learn "<what> -> <what to do>" --about <topic>`.
- Report: 150 words. Repair: red boxes first.
