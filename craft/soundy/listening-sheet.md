---
id: soundy/listening-sheet
roles: soundy, echoy, picky, bossy, tuney
formats: all
steps: review, release
when: A person with ears, mostly the owner, can give some minutes, or somebody must choose between two versions of a sound.
gist: No agent hears; so prepare a short sheet with second, question and answer box, ask one thing at a time, and test differences blind at equal loudness.
words: listening test, blind test, ABX, compare, A B, which is better, owner listens, ear, judge sound, quality control, artefacts, headphones, approve mix
see: soundy/measure-or-ear, soundy/grading, soundy/clean-joins, soundy/tells, picky/blind-test
---
## Why
Numbers find silence, clipping and lost words. They do not find a false tone or a dull reading. The only ears are borrowed ones, and they tire and adapt within minutes: what they are asked, and in which order, decides what they find.
## Do
1. First run: whole piece, no sheet. One question: where did you stop believing it?
2. Second run: at most five places, each with second, what to listen for, and yes or no.
3. Same volume all the time, set once with a known film. Phone speaker for one run, headphones for the other.
4. Ask about what is heard ("do the steps belong to her?"), not about the cause ("too much 400 Hz?").
5. Note the first answer. Changes of taste the next morning count more than those after an hour.
6. Mark in the hand-over: heard by whom, on what, when. Everything else stays "measured, not heard".
## Decide
### What to ask the owner, and how much [ours, not tried]
| For | Clips | Blind | Question |
|---|---|---|---|
| casting | 3 voices, each the same calm and cruel line, 10 s; one comes twice: 4 clips, 40 s | yes, letters | "Which of them is a woman of 27 you would fear?" |
| radio scene | 1, whole, 30 to 60 s, eyes shut | no | "Stop it where you no longer believe them." |
| real or made | 4 of 20 s, 3 of them real, in his language, lines he never read | yes | "Which is made, or none?" |
| song | whole once; then the same 15 s chorus of 2 takes | takes yes | "Which again?" Next day: "Hum it." |
| mix | 2 versions of the busiest 10 s, on the phone | yes | "Which words did you lose?" |

- One matter a day, 3 minutes, one question a clip. Standards: 10 to 12 s for comparing, 20 at most.
- He knows our scripts, so he knows what is ours: "real or made" only with new lines.
- The clip that comes twice is the check: two different answers = no answer, ask another day. Pairs: play again with sides changed; the same winner twice counts, else take the simpler one (a guesser agrees with himself half the time).
- One listener decides taste; he proves nothing about people (tests take 10 trained or 20 others). Write "the owner chose", not "listeners prefer".
- Company changes the mark: a made voice after a real one sounds worse. Keep the same company for versions you compare.
### Which test
| Question | Test |
|---|---|
| Is there any difference? | A, B, and X which is one of them; name X, ten times. Nine or ten right: yes; five: guessing |
| the same, only two versions at hand | three in a row, two alike: which is the odd one? |
| Which is better? | A and B in changing order; name the quality first ("clearer words"), then ask for it |
| Is it real? | ours among real scenes of the same kind, sound only |

- Louder wins by itself: bring both to equal loudness first. Change one thing between them.
- No difference found: take the simpler one, drop the treatment.
### What to have on the list
| Fault | Heard as |
|---|---|
| comb colour | hollow, like through a pipe: two copies some milliseconds apart |
| clipping | crackle on loud words |
| click, thump | tick at a join; a dull knock at a start |
| bad join | the room changes in mid-sentence |
| pumping | background breathes with the voice |
| hum | steady low tone, 50 Hz in India and Europe, 60 in America |
| lossy or model sound | watery, swirling top |
## Avoid
- "How do you like it?" Ten versions at once. Telling which one is new.
## Example
Message to the owner: "4 clips, 40 s, headphones. Who is a woman of 27 you would fear? One letter." Sheet for a tea stall scene: 0:07 is the kettle where the voices are? 0:15 does he hide something? 0:31 was a word lost?
## With our tools
- Two versions: `media.py audio loudness F --lufs -16` on both, named A and B. X = a copy of one of them.
- Only sound of a film: `media.py audio convert F --to wav`.
- Machine first: `look.py check`, `look.py seams`, Whisper. Nobody's ears for what a number finds.
- Left and right equal? `media.py audio phase F`; it also says what one speaker loses. Phone: `audio small-speaker F` as a test copy.
## Checks
- Is each question answerable by yes, no or one word?
- Were versions equally loud and unnamed?
- Is it written who heard it, and on what?
## Sources
- [MIT 21M.380 Recording Techniques, Hollerweger, 2016](https://ocw.mit.edu/courses/21m-380-music-and-technology-recording-techniques-and-audio-production-fall-2016/), session 22 and its listening exercises, 25 (read in full): test kinds, naming the quality, faults to train on, first impression, habit.
- ITU-R BS.1534-3 (link: _sources, 8), 3 to 7, and BS.1284-1 (link: _sources, 9), 3 to 6 (read): length, one attribute, hidden repeats, panel, sessions. ITU-T P.800 (link: _sources, 10), annex B, F (read): fresh listeners, forced choice, both orders. [Clark and others, 2019](https://www.isca-archive.org/ssw_2019/clark19_ssw.pdf) (read): company.
- Order of runs, minutes: [ours].
