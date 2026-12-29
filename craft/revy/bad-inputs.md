---
id: revy/bad-inputs
roles: revy, kitty, picky
formats: all
steps: review
when: You need an input that breaks a changed script, not only a feeling
gist: Take the inputs that really broke this kit before: nothing, silence, half a file, odd sizes, second line, foreign letters, old state.
words: edge case, test input, break it, empty, silent, nan, rotated, short clip, japanese, hindi, long path, half file, stale, race, timeout
see: revy/look-for, revy/tests, revy/delete, revy/bypass
---
## Do
Take the rows that fit the change; two or three inputs a row are enough. Work on a copy.
| Where | Inputs that found faults here (in brackets: neighbours worth a try) | What came |
|---|---|---|
| any list | none at all; one; wrong folder | "every line is there", nothing had been compared |
| picture | odd width, very long, very narrow, non-square pixels, phone clip with a turn mark | stretched, cut off, crash |
| clip | 0.2 s, half copied, picture begins after the sound, `.ts` whose clock is not 0, cover art as second picture | passes as whole, sound shifted, wrong stream |
| sound | silence, no sound track (one channel) | NaN or full noise, limit never stops |
| captions | same line twice, one line over two clips, two at once (last without end) | second one lost or on the wrong clip |
| language | Japanese without blanks, Hindi, long title, quotes, `;` or `->` in an answer | no line break, faults swallowed |
| ids | `s01-wide` and `s01-close` (`s1` and `s10`) | counted as one |
| paths | nearly forty files in one call (a blank, 300 letters) | Windows: command line too long |
| output | same path as input or guide | the source is gone |
| state | file from before the change, changed while the job runs, half an install | old field read as yes, wrong version passed as checked |
| time | program hangs, lock held by another, error in the middle of a round | waits for ever; the old "all right" stays in place |
| clean PC | model file missing, its checksum unknown (no `.state`) | works only here |
| tests themselves | run beside real work | dummy data in the owner's records |
## Decide
Found one? Make it as small as it goes: halve the input, keep the half that still fails, then quarters, until every piece is needed and the same error still comes. Only then report. A small input often shows that two faults are one.
No idea what the right result is? Take what must always hold: clip lengths add up to the film, written and read again gives the same file, a second run changes nothing. Then try many values, and add 0, 1 and the limit by hand: chance seldom meets them. Give each try a time limit, since an endless loop reports nothing.
Which first? What a normal production will meet next week, then what does harm, then the rare.
## Avoid
- Inputs nobody could ever make. Each needs a sentence on how it comes about.
- One bad input and done: the empty one is quickly caught, the half-true one is not.
- Real productions as test material.
## Example
A small clip of odd size with a silent track, for checks of sound and cut:
`ffmpeg -f lavfi -i testsrc=s=321x181:r=24:d=2 -f lavfi -i anullsrc -shortest -c:v ffv1 odd.mkv`
Odd size and silence in one file. Fails? Take one property away at a time.
## With our tools
The tests make their own small clips with ffmpeg; copy that way of making them.
## Checks
- Was at least one input from the table tried, and is it named in the verdict?
- Is a reported input as small as it can be?
- Did you see what "nothing" does?
## Sources
- [ours] about 45 reviews of this kit that found faults, December 2026: every row, without the brackets
- [Zeller, Reducing Failure-Inducing Inputs](https://www.debuggingbook.org/html/DeltaDebugger.html): halving until every piece is needed (read)
- [The Fuzzing Book, Code Coverage](https://www.fuzzingbook.org/html/Coverage.html): inputs from the promise and from the code (read)
- [The same, Introduction to Software Testing](https://www.fuzzingbook.org/html/Intro_Testing.html): what must always hold, chance misses 0, endless loop (read)
