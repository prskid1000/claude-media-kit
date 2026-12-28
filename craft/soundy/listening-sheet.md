---
id: soundy/listening-sheet
roles: soundy, picky, bossy, tuney
formats: all
steps: review, release
when: A person with ears, mostly the owner, can give some minutes, or somebody must choose between two versions of a sound.
gist: No agent hears; so prepare a short sheet with second, question and answer box, ask one thing at a time, and test differences blind at equal loudness.
words: listening test, blind test, ABX, compare, A B, which is better, owner listens, ear, judge sound, quality control, artefacts, headphones, approve mix
see: soundy/clean-joins, soundy/tells, soundy/faults, picky/order
---
## Why
Numbers find silence, clipping and lost words. They do not find a false tone or a dull reading. The only ears are borrowed ones, and they tire and adapt within minutes: what they are asked, and in which order, decides what they find.
## Do
1. First run: whole piece, no sheet, no pausing. One question only: where did you stop believing it?
2. Second run: at most eight places, each with second, what to listen for, and yes or no.
3. Same volume all the time, set once with a known film. Phone speaker for one run, headphones for the other.
4. Ask about what is heard ("do the steps belong to her?"), not about the cause ("too much 400 Hz?").
5. Note the first answer. Changes of taste the next morning count more than those after an hour.
6. Mark in the hand-over: heard by whom, on what, when. Everything else stays "measured, not heard".
## Decide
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
| dropout | a hole of a blink |
| bad join | the room changes in mid-sentence |
| pumping | background breathes with the voice |
| hum | steady low tone, 50 Hz in India and Europe, 60 in America |
| lossy or model sound | watery, swirling top |
| sharp s, thump on p | bite and wind |
| too near a microphone | too much bass |
## Avoid
- "How do you like it?" Ten versions at once. Telling which one is new or was dear.
- Asking for an hour. Three good minutes twice are more.
## Example
Sheet for a tea stall scene: 0:07 is the kettle in the same place as the voices? 0:15 does he sound as if he hides something? 0:22 do you hear the cut? 0:31 was a word lost? Then: which sound do you still remember?
## With our tools
- Two versions: `media.py audio loudness F --lufs -16` on both, named A and B. X = a copy of one of them.
- Only sound of a film: `media.py audio convert F --to wav`.
- Machine first: `look.py check`, `look.py seams`, Whisper. Nobody's ears for what a number finds.
- Left and right equal? Subtract them: silence means the file is mono in two channels. MISSING as a command.
## Checks
- Is each question answerable by yes, no or one word?
- Were versions equally loud and unnamed?
- Is it written who heard it, and on what?
## Sources
- [MIT 21M.380 Recording Techniques, Hollerweger, 2016](https://ocw.mit.edu/courses/21m-380-music-and-technology-recording-techniques-and-audio-production-fall-2016/), session 22 and its listening exercises, 25 (read in full): test kinds, naming the quality, faults to train on, first impression, habit.
- Order of runs, the tea stall sheet and time limits are [ours].
