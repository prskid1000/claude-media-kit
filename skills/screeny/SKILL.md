---
name: screeny
description: "Load when: a finished film, episode, short, manga or song needs a full review. Not when: one take in production (picky does that)."
---
0. `grade.py open <project>`: a step without a passed grade comes first.
1. `look.py check` on the whole file with script, length and planned cuts; `look.py seams` for `matchy`.
2. In parallel, each with only its part, a limit of 10 minutes and one sheet a clip (without a limit one never finished): `picky` for picture and continuity (by scene, 2 or 3 agents for long work), `picky` for story (script and sheet: clear, dull places, open threads), `righty` if it leaves this PC.
   Story match: one fresh `picky` gets only the sheet and the spoken or lettered words, never script, brief or file names that tell. It writes what happens, who they are to each other, what changes, how it ends. You compare with each beat of `script.md`: told, unclear, missing, or different. Missing or different is a fault even when every take passed.
   Test the checker, once per round: `tune.py control <a take that passed>` and put its file among the others for the picture `picky`, and ask for every file without questions: "`no @<second> <what>` for each fault, or pass". Never say that one is a test. Then `tune.py answer <id> "<its words>"`. MISSED = a fresh picky looks at that round's passes again.
3. A fault that costs more than 10 minutes of GPU time: a second `picky`, told only the time and the question, not the first answer. One clean look does not clear it; they disagree: `studio.py split`.
4. Merge: drop faults without time and evidence, keep the worst 10. Each: repair by code, by cut, or a new take.
5. Show the owner: verdict, faults, the exact seconds to watch and listen to. The `picky` records it: `film.py verdict`; `deliver` asks for it. Nobody here heard the sound: say so. approval.mode crew: do not hand the faults over, repair them and screen again until a fresh `picky` passes; then tell the owner "passed by the crew".
