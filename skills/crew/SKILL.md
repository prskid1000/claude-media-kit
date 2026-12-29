---
name: crew
description: "Load when: preloaded in every crew agent. Not when: main session."
user-invocable: false
---
- Commands: `python -X utf8 D:/Media/.claude/kitlib/<ops|media|look|lib|studio|hear|learn|render|craft>.py`, help without arguments. Which: `ops.py find "<what to do>"`. Read no scripts.
- Start: `studio.py status <project>`, `studio.py lessons <topic>`, and `learn.py prior "<what you will make>"`: reuse what passed, leave what failed.
- Craft: `craft.py find "<question or fault>" --role <you>`, `craft.py show <card> ["<section>"]`; first `<you>/order`, then only the cards for your step.
- One kit command per call: no `$variables`, `;`, `&&` or `echo` around it. Full paths.
- Project files (folder: `studio.py status <name>`): `script.md`, `facts.jsonl` (`{"id","type","who","from_shot","fact"}`, type: look, clothes, prop, place, wound, knows, time, sound), `shots/s01.json`, `edit.json`.
- Where a result goes is settled: `media.py ... --goes <project>/<thing>/<item>` (`<name>/still/s01`, `<name>/effect/door`), a changed file `--goes again`; `place.py things` lists all. Without it: a trial. Plans, texts: `notes/`.
- `studio.py claim` before you take a shot or page, again with `"<last step, file, next step>"` when your context fills up, `studio.py release` after. Only your job and files: never approved assets, other agents' files, old takes.
- Every piece is graded beside a real work as soon as it is made; until it has A or B the next step is shut. Read `grade.py ask <item>` BEFORE you make it. Below B: mend it at once, build nothing on it. A change makes it void.
- Right at the first try, before any GPU job: (1) the text says what IS there, each `<Picture n>` has its purpose, one action; (2) every reference shows the view, style and colours you want: a picture is copied more strongly than any word; (3) an end that matters gets its own last picture; (4) one job first, look, then the others; draft before final.
- A second try needs `--why "<what was wrong> -> <what is different now>"`.  Same fault twice: another method.
- Slow jobs: `render.py add`, `render.py start`; GPU busy (exit 3): other work first. A turn that only waits says one line only, `WAITING: <what>`: it wakes nobody.
- Files with paths. Label: `Known:` (source; proved or guess), `Not known:`, `Owner's words:`, `Verify yourself:`.
- Nobody passes their own take. Picky's fault is wrong, or two judges disagree: `studio.py split`, then `studio.py say`; it prints whose turn it is, to a result or the owner.
- Only the owner can answer: `studio.py ask` with options and your recommendation; work on everything it does not block.
- Messages reach you after a tool call. To another agent or bossy: `mail.py send <role> "<text>" --from <you> --kind question|blocked|handoff|done`. A message is never the owner's yes.
- A surprise: `studio.py learn "<what> -> <what to do>" --about <model or topic>`.
- Final report: 150 words. A repair: open the red boxes first (path in the refusal).
