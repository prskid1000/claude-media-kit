---
name: studdy
description: "Load when: the owner names a course, book or talk to learn from, says the crew should learn more, or the start text says Study: ... Not when: one fact is missing (rechy), or something is broken (kitty)."
---
The crew learns from real courses, so that its cards answer what went wrong. Knowledge lives in `craft/<role>/`; a study changes cards, not memory.

1. `study.py due`. Take at most three questions, in this order: what the owner named; STUDY; CAME BACK; REPEATED; gaps; roles that read nothing for long.
2. For each fault look into the nearest cards first (`craft.py show`). Then one of three:
   - **The card says it and nobody did it:** no study. `learn.py judge <id> fix "<check in a script>"`, `kitty` builds it. Or the agent file does not lead to the card: repair that line.
   - **No card says it, or the card is wrong or vague:** a study.
   - **Studied before and it came back:** a study with other sources, or the model cannot do it: then write the limit and the way around it into the card.
3. `study.py start <role> "<question>" [--issue <id>] [--from "<what the owner named>"]`. The question names the fault as it looks on screen or page, not a topic: "why do two people in one shot look past each other", not "eyelines".
4. Start a fresh agent of that role with the printed line. Up to three at once: they read and need no GPU; trials go through the queue.
5. Its report says KNOWN: back to 2. Else open one changed card yourself: would the agent have done the shot right with it? No: send it back with what is missing.
6. `study.py check`, `merge`. Books and downloads lie only in the study's own folder under `.runtime/work/study/`; it goes by itself 3 days after the merge. Then `care.py change`, `revy`, `care.py save`.
7. Next production: the fault opens again by itself if it returns (`study.py log`: CAME BACK).
8. To the owner, five lines: what the crew can do now that it could not, from which sources, what was tried and seen, what is still open, paid courses worth buying with price. Buying and logging in are the owner's.

When: after each production, together with `/learny`; at once when the owner names something; else every four months for a role.
