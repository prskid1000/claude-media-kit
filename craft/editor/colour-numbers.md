---
id: editor/colour-numbers
roles: editor, artist, critic
formats: film, series, anime, reel
steps: edit, review
when: You must say by how much a clip is too dark, flat, blue or red, or set the numbers of a look
gist: Measure one shared surface in both shots, change one thing by a known step, measure again.
words: colour numbers, waveform, scope, measure brightness, levels, how much warmth, exposure value, clipping, crushed, blown out, cast, limits, match_to numbers
see: editor/colour-match, editor/colour-look, continuity/light
---
## Why
The eye gets used to a picture within seconds; a number does not. But a number of the whole picture compares a wide with a face: measure the same thing in both.
## Do
1. Choose a surface seen in both shots: cheek on the lit side, coat, wall. Note its place with `look.py zoom` (x,y,w,h in shares of the frame).
2. Measure it (here 10% of width and height, from 0.45, 0.30, at second 1.0):
`ffmpeg -v error -ss 1.0 -i take.mp4 -frames:v 1 -vf "crop=iw*0.1:ih*0.1:iw*0.45:ih*0.30,signalstats,metadata=print:file=-" -f null -`
Read YAVG brightness, YLOW and YHIGH the dark and light end (10 and 90 of 100 parts), UAVG blue, VAVG red. Without `crop` it is the whole picture.
3. Scale of 100: (Y - 16) / 2.19. U and V: 128 is no colour; U above is blue, below yellow; V above is red, below green.
4. Change ONE word of `look`, build, measure again. Order: light, warmth, color, contrast last (what is crushed does not come back).
### Tables
Places to start, never goals, on the scale of 100:
| Part | Day or lit room |
|---|---|
| Deepest shadow | 5 to 10 |
| Lit side of a light skin | 50 to 75; darker complexions lower [ours]: keep them where the hero has them |
| Paper, white shirt | under 90 |
| Lamp, window, glint | the room from 90 to 100 |
Night, fire, silhouette: lower on purpose. Do not stretch them.

What one step does, measured on one dark take of ours (YAVG 58, YLOW 21, YHIGH 109) [ours]:
| Word | Y | U | V |
|---|---|---|---|
| light +0.1 | +5, dark end +3, light end +6 | - | - |
| light +0.25 | +13 | - | - |
| contrast 1.1 | -8, dark end -11 | - | - |
| warmth +0.1 | about -1 | -0.7 | +1 |
| warmth +0.35 (look `warm`) | 0 | -3 | +3 |
| color 1.1 | 0 | a tenth further from 128 | the same |
Contrast turns around the middle (128): a dark shot gets darker by it, so add light with it.

`match_to` changes at most: brightness 18 (8 of 100), contrast 0.85 to 1.18, U and V 9 each. The cut prints for each clip "light +N, contrast xN, blue N, red N".
## Decide
- A number stands at its limit: too far; other take or make it again.
- Difference of faces under 3 of 100: leave it. 8 or more: seen by everyone [ours].
- Lit wall fine, shadows green: one word cannot part them (MISSING); a small `warmth`, or another take.
- Brightness right, still darker to the eye: green and yellow look bright, blue dark; compare without colour.
- A single colour at its end (red shirt, neon) burns out before the brightness shows it: lower `color`.
## Example
Cheek in s04 Y 96, in the hero 112: 16 levels, 7 of 100. U 131 against 122: too blue. `look`: light 0.25, warmth 0.35. Now 109 and 128. Still blue: the warmth would have to stand at about 1, so the take is made again with the hero's still.
## Checks
- Same surface, same second of light, both measured after the change?
- Does it look right too? Then the number may differ.
## Sources
- Fissoun, The Colorist Guide to DaVinci Resolve 20, lesson 1: starting values, room above 90, share of green in brightness, single colours that clip; 2: shared surfaces (read)
- `cutting.py` (match and look) read, steps measured on 28 Dec 2026 [ours]; example invented
