---
id: continuity/triage
roles: continuity, critic, editor
formats: film, series, anime, manga
steps: edit, review
when: You have a list of mismatches and must say which ones to repair
gist: Repair what breaks story, identity or the belief that it is real; let go what nobody inside the story sees.
words: which faults matter, serious, small mistake, severity, accept, repair, fix or leave, noticeable, priority, goof
see: editor/priorities, continuity/flow, continuity/faults
---
## Why
Viewers seldom see a moved cup while the feeling holds; they do see a missing wound or a wrong time of day. For us a third class counts: faults that only machines make.
## Do
Sort by asking:
1. STORY: does it change what happened, who knows, when? Always repair.
2. PERSON: other face, age, body, voice? Always repair.
3. MACHINE FAULT: a thing changes shape or number, melts, appears? Repair before release: one is enough to make viewers search for more.
4. FLOW: does the seam stop the scene? Repair.
5. ORDINARY SLIP, such as real films have: repair if where the eye is; else note and leave.
Then for each: second, what, class, who sees it, cheapest repair.
## Avoid
- Class 5 before class 4. Lists without order.
- "Probably fine" for something you could not see: say "not seen".
## Decide
Cheapest first: other seconds; cut away to a listener; crop; cover by an insert; inpaint; new first picture; new take; change the script.
## Example
Found: (a) cup moves by a hand's width; (b) three buttons, then four; (c) she mentions the letter before she has it; (d) finger count at 7.2 s. Order: c (story), d (machine), b (near her face, so maybe), a (leave, note).
## With our tools
The output line of the role note, with class in front: `[3] s04 -> s05 ...`. `look.py zoom` for proof; `look.py mark` for the person who repairs.
## Checks
- Has each fault a class, a second and a repair?
- Are all of class 1 to 3 closed?
- Is what could not be seen named?
## Sources
- [Lowerated, Continuity in film](https://www.lowerated.com/post/continuity-in-film): performance over match, story logic noticed, the famous breakfast slip (read)
- [Murch, Rule of Six, excerpt on a UC Berkeley course page](https://blogs.ischool.berkeley.edu/i290-viznarr-s12/the-rule-of-six-walter-murch/): upper criteria hide lower faults (read)
- [SI or Not, How to tell if a video is SI (reports Davodi et al. 2026, Shi et al. 2026)](https://siornot.com/blog/how-to-tell-if-a-video-is-si/): people search for violations, objects that change (read; the studies themselves: only summary seen)
- [ours] the classes and their order
