---
id: continuity/triage
roles: continuity, critic, editor
formats: film, series, anime, manga
steps: edit, review
when: You have a list of mismatches and must say which ones to repair
gist: Repair what breaks story, person, place and time, or changes inside a shot; let go side details across a cut.
words: which faults matter, serious, small mistake, severity, accept, repair, fix or leave, noticeable, priority, goof
see: continuity/seams, continuity/attention, editor/priorities, continuity/flow, continuity/faults
---
## Why
Watching for the story, viewers rarely compare how things look before and after a cut. They notice at once when the main person or thing is not where, or when, they expect it. So a jump in place outranks a changed button. For us one more class counts: faults that only machines make.
## Do
Sort by asking:
1. STORY: does it change what happened, who knows, when? Always repair.
2. PERSON: other face, age, body, voice? Always repair.
3. MACHINE FAULT inside a running shot: a thing changes shape or number, melts, appears? Repair before release: no cut hides it, and viewers begin to search for more.
4. PLACE, TIME, FLOW: main person jumps side, movement is repeated or missing, the seam stops the scene? Repair.
5. ORDINARY SLIP, such as real films have: repair if the eye is on it or the scene is about it; else note and leave.
Then for each: second, what, class, who sees it, cheapest repair.
## Avoid
- Class 5 before class 4. Lists without order.
- Leaving a drifting main face because "viewers miss such things": they know this person.
- "Probably fine" for something you could not see: say "not seen".
## Decide
Cheapest first: other seconds; another picture between (a listener, an insert: when the thing returns, the change is seldom seen); crop; cover by an insert; inpaint; new first picture; new take; change the script.
Who repairs [adapted from the retake list of anime crews]:
| Fault | To |
|---|---|
| timing, order, speech against lips, cover by another picture | editor |
| design, proportions, missing act or person | artist, animator; a new take |
| paint, flicker, small thing to remove | effects |
| wrong background | artist |
| story, knowledge, dates | writer, director |
| sound of the room | sound |

## Example
Found: (a) cup moves by a hand's width; (b) three buttons, then four, across the cut; (c) she mentions the letter before she has it; (d) finger count at 7.2 s. Order: c (story), d (machine), b (near her face, so if cheap), a (leave, note).
## With our tools
The output line of the role note, with class in front: `[3] s04 -> s05 ...`. `look.py zoom` for proof; `look.py mark` for the person who repairs.
## Checks
- Has each fault a class, a second and a repair?
- Are all of class 1 to 3 closed?
- Is what could not be seen named?
## Sources
- 日本動画協会, 制作進行のマニュアル (2020), https://aja.gr.jp/jigyou/ikusei: retakes, who is in charge (read)
- Smith, An Attentional Theory of Continuity Editing (2006), https://era.ed.ac.uk/handle/1842/1076: ch. 5.1.1 with note 90 (a shot between), 5.2, 5.5: place and time before looks (read)
- [Lowerated, Continuity in film](https://www.lowerated.com/post/continuity-in-film): performance over match, the famous breakfast slip (read)
- [Murch, Rule of Six, excerpt on a UC Berkeley course page](https://blogs.ischool.berkeley.edu/i290-viznarr-s12/the-rule-of-six-walter-murch/): upper criteria hide lower faults (read)
- [SI or Not, How to tell if a video is SI (reports Davodi et al. 2026, Shi et al. 2026)](https://siornot.com/blog/how-to-tell-if-a-video-is-si/): people search for violations, objects that change (read; the studies themselves: only summary seen)
- [ours] classes 1 to 3 as such; the rank of 4 over 5 follows from Smith
