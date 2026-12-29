---
id: picky/looking
roles: picky, matchy, camy, toony
formats: film, series, reel, anime
steps: make, edit, review
when: you look for faults in a clip through sheets and close strips
gist: Overview sheet first, then narrow questions, then a close strip of each suspicion; what is not visible there is dropped; at most three faults, each with time and object.
words: look, sheet, overview, close-up, second look, false alarm, suspicion, faults, retry, seed, which fix, narrow questions
see: picky/order, picky/blind-spots, picky/grading, picky/verdict
---
## Why
Models that judge video miss most faults and invent others: in one study the best way of working found few of the real ones, and up to all real clips were called faulty. So a clean result is no proof, and a found fault needs a second look.

## Do
1. **Overview**: `look.py sheet`, 16 frames for 4 seconds; longer clips in pieces. Always with the first and last frame and every moment `look.py check` names.
2. **Narrow questions**, one group at a time: order, objects and their number, body, letters, neighbours. Never "is it good?".
3. **Second look**: `look.py close` at 8 frames a second around each suspicion. Not visible there: drop it.
4. **At most three faults**, each with second, object and what is seen. "Slight morphing" is no fault, it is a feeling.
5. **Two takes**: A beside B, then B beside A. The winner changes: a tie.
6. **Without the story of the making**: see the order and the picture, not the tries before. Judges who were told it went well let most faults pass.
7. **Yourself**: now and then a real, good clip in the pile. Faults "found" there: you are too eager.

## Decide: which repair
- Colour, grain, one odd frame: chance. The same order, a new seed.
- Number, place, shape, a missing thing: a new seed repeats it. Edit, or change one thing in the order.
- The same fault twice: this way does not work. Simpler shot, first and last picture given, another framing, a cut.
- Loudness, peaks, black end, subtitles: a command, never a new take.
- The best take is kept, not the last one.

## Checks
- Has each fault been seen in the close strip?
- Did I say that I saw frames, not movement?

## Sources
- Optimising VLM Harnesses to Localise Errors in Generated Videos, https://arxiv.org/abs/2611.30673: few faults found, real clips flagged, told of success judges pass more (read in part)
- Spotlight, https://arxiv.org/abs/2511.18102: most reported faults were wrong; more frames a second did not help (read)
- How Should We Scale Visual Generation at Test Time, https://arxiv.org/abs/2612.11710: seeds share a mistake, edits suit number and place (read)
- VQQA, https://arxiv.org/abs/2603.12310: the best of all rounds beats the last; precise questions (read in part)
- None of them tested Claude: a warning, not a measure. Sheet sizes and the table of repairs: [ours]
