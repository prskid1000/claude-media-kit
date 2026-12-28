---
id: effects/flow
roles: effects, editor, director, continuity, animator
formats: film, series, anime, reel, song
steps: make, edit, review
when: Rain, smoke, light or a retouch changes from shot to shot and breaks the scene.
gist: Weather and fire belong to the scene, not to the shot: one element, one speed and one direction run through all its cuts.
words: flow, effects continuity, rain changes, smoke jumps, weather, does not match, effect starts again, pops, different grain, cuts visible
see: effects/elements, effects/recipes, effects/rain, effects/smoke, effects/grain-lens, artist/light-plan, animator/flow, effects/sit-in, editor/flow, editor/colour-match
---
## Why
When each clip makes its own rain, each has other drops, speed, angle and amount, and starts from zero at the cut. The ear and the eye notice a restart, even when the act goes on well. It is one source of our "new animation every 5 seconds".
## Do
- Write the weather once for the scene: amount, angle by the plan (wind from the east), size, where it is dry, what it does to things.
- Lay one long element over the entire scene where the camera allows; change size, blur and angle for each shot, keep its time running through the cuts.
- Let states go forward: first drops, wet spots, puddle, running gutter. The same for smoke in a room, ash, burning candle.
- Let an effect cross a cut on purpose: smoke drifts out right here, in from left there; the flash hits in one shot and dies on a face in the next.
- Light of the effect goes on: fire flickers on faces when the fire itself is not seen.
- One grain, one black tone, one softness for the scene.
- Never begin an effect on the first frame of a shot unless it is caused there: calculated rain or smoke is run about two seconds before the first picture.
- Added thing and untouched shots must cut together: do not pull the plate, bring the addition to it.
## Avoid
- Strong rain in the wide shot, none on the shoulder in the near one.
- Rebuilding the look shot by shot by eye.
- Fog in one of six cuts.
## Decide
- Model made its own rain in the clip: use it only if all shots have the like; else make them dry-but-wet (wet things, no drops) and add the element.
- Element repeats visibly: longer loop, or two of different length.
- Shots differ slightly: match to the master. Differ strongly: new shot.
- Few means: show rain in two shots, let sound and wet things do the rest.
## Example
Six shots under a roof in rain. One loop of rain behind the roof edge runs through; in the near shots it is blurred and larger, in the reverse it falls in front of the street only. The gutter starts to run over at shot 4, and the drop on the glass rim in 5 has a cause. Sound of rain is one file over all six.
## With our tools
One long element (card elements), laid on each clip from its own second (recipes 1), so it runs on over the cuts; put the results into `clips`. `overlays` only for things that cover: it has no blend and no depth. The whole-film `look`; `match_to`; sound as one bed.
MISSING: this layer in edit.json with depth: over the place, under the person, with screen blend and running time over cuts.
MISSING: a compare of black tone, grain and sharpness between neighbour clips with a warning; until then recipes 7 on both sides of the cut.
## Checks
- Freeze both sides of each cut: same amount, angle, size for the distance?
- Is the effect already going on at the first frame?
- Do traces grow only forward?
- Does the light of the effect go on when it is out of the picture?
- Same black tone and grain on both sides?
## Sources
- Creature into practical rain, Raising Dion (befores and afters), https://beforesandafters.com/2020/03/11/when-you-need-to-comp-a-cg-creature-into-practical-rain-plates/ : rain in layers, match of amount, depth, scale and blur (read)
- Compositing tech check (Compstart), https://compstart.pro/lessons/tech-check : neighbours compared, grain and black tone (read)
- Andrea Geremia, Supervisor notes, https://www.andreageremia.it/supervisor_notes.html : atmosphere, scale, judge in context (read)
- Advanced Visual Effects in DaVinci Resolve 20 (Allen, Scoppettuolo), lesson 3: rain run before the first frame (read)
- Cinematic Color (Selan), 3.3 and 3.5: plate unharmed, shots compared side by side (read)
- [ours] one running element for the scene
