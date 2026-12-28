---
id: picky/bar
roles: picky, bossy, camy, cutty, scripty
formats: film, series, anime, reel
steps: script, storyboard, edit, review
when: you need the fixed twelve checks a script, storyboard or finished cut must pass before anyone calls it good
gist: Twelve yes/no checks, measured on four released films where possible; one "no" refuses, and passing all proves only that nothing basic is missing.
words: twelve checks, minimum, gate, measure, numbers, shot length, moving camera, colour jump, room tone, landmark, refuse
see: picky/compare-real, picky/flow, picky/verdict, picky/dullness, scripty/scene-turn, camy/camera-move, matchy/state-sheet
---
## Why
Beside four released films our shots matched in colour and failed in flow: each began at rest, ran about 4 s, no line or movement crossed a cut, and nobody in the story stood against anybody.

## Do
**Script**
1. By a tenth of the running time, 60 s at most, somebody wants something and somebody or something is in the way.
2. In every scene one person refuses, hides or pushes back, and a choice leaves things different at the end.
3. A reader with only the script can say at 25, 50 and 75% why they go on.

**Storyboard, scene by scene**
4. One sheet fixes place, light, clothes and where each stands. Every change of position or of a held thing between two shots is seen happening, or time has passed.
5. In a scene of 7 or more shots the longest is at least 3 times the shortest, and at most half lie within 15% of the middle length.
6. The camera stands while people talk. A move needs a reason a viewer feels: it follows somebody who moves, reveals, or marks the one turn of the scene. A slow push toward a face by habit refuses the shot.
7. One shot shows everybody in the place; a fixed landmark (counter, door, fire) is seen in at least half of the closer shots.

**Finished cut, the joined scene with sound, never single clips**
8. In at least 3 of 10 shots a person or thing moves in the first 5 frames. No shot both starts and ends at rest unless the stillness is meant.
9. A scene of 7 or more shots has at least one cut inside a movement that goes on in the next shot. At every cut eyes, side, hands and things agree.
10. In talk at least 1 cut in 6 falls under a line, or sound leads or trails the picture. Room tone never stops at a cut.
11. Inside one place no colour jump over 15 and no brightness jump over 20 without a cause in the picture.
12. A fresh viewer without the script writes who wants what, what changed, where they would have stopped. A wrong answer or an early stop refuses. Then play it beside a real scene with the same job (`picky/compare-real`).

**How to measure**
- 5: from the lengths in the cut. 8: movement of people after taking out the camera's, over 3% of the picture's width a second.
- 11: average each picture in Lab colour, three frames before and three after the cut. Brightness = difference in L, colour = distance in a and b. Real films inside a place: colour middle 3 to 5, worst tenth 9 to 13. Our bad cuts: 27 and 31.

## Avoid
- The numbers as a target. They come from four films. A film can pass all and be dull: then `picky/verdict`.
- Moving cameras because films have many: most of theirs follow or are handheld. Not our aim (check 6).

## Decide
- Fails 1 to 3: scripty, no pictures. 4 to 7: board, no GPU. 8 to 11: cutty first, then takes. 12: find which of the others was judged too kindly.
- Short reel, no scene of 7 shots: 5 and 9 as questions, the rest as they stand.
- Drawn: 8 counts a changed pose, hair or background.

## Example
Our tea film: 1 no, first question at 0:08 of 0:37, a fifth in, and nobody in the way. 5 no, 60% alike, ratio 2.3. 8 no, 0 of 10. 9 no, a key leaves her palm between two shots and nobody takes it. 10 no, 0 of 9. 11 no, two cuts. Each clip looked at alone had seemed fine.

## With our tools
- `film.py lint` finds a jump over the line; `film.py animatic` for 1, 3, 5; `look.py seams` for 4, 9, 10; `film.py verdict` stores the end.
- Light, place and movement over a cut: compare the stills side by side before any take. `cuts` in a shot file are for drafts.
- MISSING: a command that measures 5, 8, 10 and 11.

## Checks
- Is each of the twelve answered yes, with a second or a page?
- Was the finished cut judged joined and with sound?
- Did a viewer without the script write the answers to 12?

## Sources
- Tears of Steel, Sintel, Spring (Blender Studio), https://studio.blender.org/films/ and Pioneer One, pilot (2010), measured by script on 28 Dec 2026; sizes and scenes labelled by eye from one frame a shot
- Check 6: the owner's rule. All limits: [ours]
