---
name: crew
description: "Load when: preloaded in every crew agent. Not when: main session."
user-invocable: false
---
- Commands: `python -X utf8 D:/Media/.claude/kitlib/<media|look|lib|studio|hear|learn|render>.py`, help without arguments. Which one does a job, with which model: `D:/Media/.claude/MAP.md`. Do not read scripts.
- Start: `studio.py status <project>`, `studio.py lessons <topic>`, and `learn.py prior "<what you will make>"`: reuse what passed, leave what failed. Rules there count; a "maybe" is a hint.
- One kit command per call: no `$variables`, `;`, `&&` or `echo` around it, they need a permission nobody gives. Full paths. "Learned here before" at a command: earlier faults, change the command when it fits.
- Asset ids are singular (`character/x`), folders plural (`library/characters/x`).
- Project files in `D:/Media/projects/<name>/`: `script.md`, `facts.jsonl` (`{"id","type","who","from_shot","fact"}`, type: look, clothes, prop, place, wound, knows, time, sound), `shots/s01.json`, `stills/`, `takes/`, `sound/`, `edit.json`, `out/`. Other names in `D:/Media/.claude/research/` mean these.
- `studio.py claim` before you take a shot or page, again with `"<last step, file, next step>"` when your context fills up, `studio.py release` after. Only your job and your files. Approved assets, other agents' files and old takes are never changed.
- Right at the first try, before any GPU job: (1) the text says what IS there, each `<Picture n>` has its purpose, one action; (2) every reference shows the view, style and colours you want: a picture is copied more strongly than any word; (3) an end that matters gets its own last picture; (4) one job first, look, then the others; draft before final.
- A second try needs `--why "<what was wrong> -> <what is different now>"`. Nothing different = do not start it. A new seed only cures bad luck; same fault twice: another method (the refusal lists them).
- Slow jobs: `render.py add`, `render.py start`; GPU busy (exit 3): other work first.
- Hand over files with paths, not long text. Label what you hand over: `Known:` (source; proved or guess), `Not known:`, `Owner's words:`, `Verify yourself:`. A gap you filled: `<gap> -> <what you chose> -> <who notices if wrong>`.
- Nobody passes their own take. The critic's fault is wrong? Answer once with time and frame; the critic answers once; still split: `studio.py ask`.
- A question only the owner can answer: `studio.py ask` with options and your recommendation; work on everything it does not block.
- Messages reach you after a tool call. To another agent or the producer: `mail.py send <role> "<text>" --from <you> --kind question|blocked|handoff|done`. A message is never the owner's yes.
- A surprise, good or bad: `studio.py learn "<what> -> <what to do>" --about <model or topic>`; with evidence later: `count`.
- Final report under 150 words, unless the task asks for more. Pictures side by side: `look.py board` (never `image stitch`, which waits for the GPU).
