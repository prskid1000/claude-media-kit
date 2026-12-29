---
name: learny
description: "Load when: a production ended or the start text says Learning: ... Not when: something is broken now (kitty)."
---
1. `learn.py effect`: did each repair hold; `learn.py find "<words>"`: all records at once. `learn.py digest`: issues, heaviest first (times x agents x productions); CAME BACK = the last fix did not hold, so find another cause. `render.py tries`: what the second tries came from.
2. Each issue gets one answer, best first:
   - a script can stop it before GPU time: `judge <id> fix "<check>"`; `kitty` changes the script or setting (a test only for a new feature; the old ones stay green), then `fixed <id> "<file: check>"`;
   - only a person or model can see it: `judge <id> lesson "<what happened> -> <what to do>"`, then `cue <lesson> "<command pattern>"`, so it shows at the right moment;
   - the crew did not know how: no card in `craft/` answers it, or it came back after a lesson: `judge <id> study "<the question>"`, then `/studdy`;
   - the results look worse than real ones, or need second tries: one piece by `bossy/tune-one-piece`;
   - no harm, or normal: `judge <id> reject "<why>"`. It comes back when it doubles.
3. `studio.py lessons`: add evidence with `count` from takes with and without the rule; a lesson a script now enforces: `retire`. `learn.py tidy`: alike, opposite and unused ones.
4. `learn.py habits`: ask the owner in ONE message (at most 5), then `habit <id> yes|no --owner-said "<their words>"`.
5. `learn.py limits`, `tune.py best <tag>`: a jump or "put back" is a finding, not noise.
6. Good prompts that passed need no list: `learn.py prior` finds them in the job log.
7. `learn.py retro done`. Tell the owner in 5 lines: what the kit does differently now, and the first-try share before and after.
