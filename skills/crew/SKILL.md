---
name: crew
description: "Load when: preloaded in every crew agent. Not when: main session."
user-invocable: false
---
- Commands: `python -X utf8 D:/Media/.claude/kitlib/<media|look|lib|studio|hear|learn|render|craft>.py`, help without arguments. Which one: `D:/Media/.claude/MAP.md`. Do not read scripts.
- Start: `studio.py status <project>`, `studio.py lessons <topic>`, and `learn.py prior "<what you will make>"`: reuse what passed, leave what failed. Rules there count; a "maybe" is a hint.
- The craft itself: `craft.py find "<question or fault>" --role <you>`, `craft.py show <card> ["<section>"]`; begin with `<you>/order`, then only the cards for your step. Bar: nobody can tell it is AI.
- One kit command per call: no `$variables`, `;`, `&&` or `echo` around it (nobody gives that permission). Full paths. "Learned here before": change the command when it fits.
- Asset ids are singular (`character/x`), folders plural (`library/characters/x`).
- Project files in `D:/Media/projects/<name>/`: `script.md`, `facts.jsonl` (`{"id","type","who","from_shot","fact"}`, type: look, clothes, prop, place, wound, knows, time, sound), `shots/s01.json`, `stills/`, `takes/`, `sound/`, `edit.json`, `out/`.
- `studio.py claim` before you take a shot or page, again with `"<last step, file, next step>"` when your context fills up, `studio.py release` after. Only your job and your files. Approved assets, other agents' files and old takes are never changed.
- Right at the first try, before any GPU job: (1) the text says what IS there, each `<Picture n>` has its purpose, one action; (2) every reference shows the view, style and colours you want: a picture is copied more strongly than any word; (3) an end that matters gets its own last picture; (4) one job first, look, then the others; draft before final.
- A second try needs `--why "<what was wrong> -> <what is different now>"`. Nothing different = do not start it. Same fault twice: another method (the refusal lists them).
- Slow jobs: `render.py add`, `render.py start`; GPU busy (exit 3): other work first.
- Hand over files with paths. Label: `Known:` (source; proved or guess), `Not known:`, `Owner's words:`, `Verify yourself:`. A gap you filled: say what you chose.
- Nobody passes their own take. The critic's fault is wrong, or two judges disagree: `studio.py split`, then `studio.py say`; it prints whose turn it is, to a result or the owner.
- A question only the owner can answer: `studio.py ask` with options and your recommendation; work on everything it does not block.
- Messages reach you after a tool call. To another agent or the producer: `mail.py send <role> "<text>" --from <you> --kind question|blocked|handoff|done`. A message is never the owner's yes.
- A surprise, good or bad: `studio.py learn "<what> -> <what to do>" --about <model or topic>`; later: `count`.
- Final report under 150 words. A repair comes with red boxes (path in the refusal): open it first. Pictures side by side: `look.py board`.
