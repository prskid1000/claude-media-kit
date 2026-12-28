---
id: effects/sit-in
roles: effects, artist, animator, critic
formats: film, series, anime, reel
steps: make, review
when: A person, thing or element is put into a picture and must look as if it was there.
gist: Match in this order: place and size, black tone, brightest tone, light side, contact, sharpness, grain; what the thing does to its surroundings convinces most.
words: composite, integration, blend, does not sit, pasted, contact shadow, match, black level, colour match, floating, insert, add object, background replacement
see: effects/recipes, effects/edges, effects/grain-lens, effects/light-maths, effects/tracking, artist/lighting, artist/figure-ground, artist/lens-height, animator/satsuei
---
## Do
1. Place: horizon and size by a known thing. Foot exactly on the ground.
2. Black: take the shadow right beside it and at its distance, not the darkest spot of the picture. In haze nothing is black. Move the dark end by adding or taking off, not the whole by multiplying.
3. White: set by a bright thing in the plate; only lamps and shine are brightest. Then the middle tones for the contrast between.
4. Light: side, height, hard or soft. Turn over the thing if the light is on the wrong side and nothing (letters, buttons) speaks against it.
5. Colour: middle tones; shadow takes the colour of the sky, underside that of the ground.
6. Contact: narrow dark line at the touch, wider soft shadow, then cast shadow in the direction of the others.
7. Give and take: reflection in wet ground, warm light on the near wall, grass bent, dust raised, drops splashing on the shoulder. One such exchange convinces more than a perfect edge.
8. Something of the plate in front: post, steam, passing person.
9. Sharpness of its distance; motion blur like its neighbours.
10. Grain last, over all. ([ours]: many check grain before the edges; for us one grain lies over the finished film.)
11. Test: brightened by several stops (shadows of one colour and depth?), darkened, in grey, mirrored, small, in motion, in the cut.
## Avoid
- Match by average colour alone.
- Colour work on a cut-out with a half-clear edge without care: it gives a rim (light-maths).
- Black soft spot under feet, the same in sun and in fog.
- Hard sun on the person before a cloudy street.
## Decide
- Light cannot be matched: change the place, not the person; choose a plate with their light.
- Contact fails: crop at the knee, or put a thing before it.
- Good alone, false in motion: movement of the camera differs. Still camera, or make person and place in one shot.
## Example
A first match in a course: a clear, too dark insert got its dark end down by 3%, its bright end to less than half (0.4), its middle up (1.4). Dark and bright were right first, and still it looked wrong until the middle followed.
A bicycle leans at a wall it never touched. Size from the brick rows; dark end lifted, since the wall lies in morning haze; thin shadow under both tyres, and a shadow of the frame on the wall, soft like that of the drain pipe; scratches where the handle has been for years. The scratches do it.
## With our tools
`media.py image edit` with both pictures lets the model build contact and light: often better than pasting; then paste back only the masked part from the source outside. `video apart` for a new place. `look.py mark`, `zoom`.
Numbers: recipes 7 on a small box in the shadow of the thing and one in the shadow beside it: YLOW within about 3, UAVG and VAVG within about 2 ([ours], first guess). MISSING: the same in one command for a mask.
## Checks
- Same darkest tone at the same distance?
- Dark contact at each touch?
- Shadow direction and softness as those beside it?
- Does the surrounding react anywhere to the thing?
- Does something of the plate lie in front of it?
- Outside the mask unchanged?
## Sources
- The Visual Effects Guide to DaVinci Resolve 20 (Allen, Gallardo, Scoppettuolo), lesson 1: black by the shadow beside it, white by a bright thing, middle last, rim (read)
- Cinematic Color (Selan), 3.5: test some stops up and down (read)
- Andrea Geremia, Supervisor notes, https://www.andreageremia.it/supervisor_notes.html : order of black, white, contrast, grain, edges, blur; contact, interaction (read)
- Compositing tech check (Compstart), https://compstart.pro/lessons/tech-check : black by offset, exposure tests, grain (read)
- Secrets behind stock effects elements (VFX Voice), https://vfxvoice.com/the-secrets-behind-stock-effects-elements/ : match lens and light; element must act on something (read)
- Creature into practical rain, Raising Dion (befores and afters), https://beforesandafters.com/2020/03/11/when-you-need-to-comp-a-cg-creature-into-practical-rain-plates/ : drips and splashes on the body (read)
