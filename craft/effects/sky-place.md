---
id: effects/sky-place
roles: effects, artist, designer, director
formats: film, series, reel
steps: design, make, edit, review
when: Sky, distance or a whole part of the place is replaced or extended.
gist: The new distance must agree with the light on the ground, move with the far line of the land and lie behind the same air.
words: sky replacement, matte painting, set extension, horizon, background, distant, haze, mist, mountains, skyline, depth, parallax, plate
see: effects/recipes, effects/sit-in, effects/edges, effects/tracking, effects/light-maths, artist/lighting, artist/background-detail, effects/invisible
---
## Do
- Choose the sky by the ground: side, height and hardness of the light. Hard shadows need a sun; a grey street needs a closed sky.
- Horizon of both at the same height; same lens feeling.
- Edge: where the new sky is darker than the old white one, let the darker of the two pixels win. Leaves and wires then keep themselves. Add a solid guard over people, houses, everything bright below.
- Keep a little of the old sky's brightness near the horizon.
- The sky follows the far ridge, not the near fence. Clouds move hardly at all.
- Distance = air: with depth lift the black, take contrast and colour out, go toward the sky's colour; warm near the sun, cool in mist. The air has uneven patches. Sample the haze colour from the plate right beside the place where the thing will stand; begin far too strong, then go back until the form is clear again.
- Extension: repeat the build of the place, not its picture; continue wear, lamps and perspective.
- Size by a known thing: a tree of 10 to 20 m, a door of 2 m, a man; reckon the new thing by it.
- Order of a far thing: air colour first, then lift and strength of colour, blur last.
- Afterwards turn the light on the ground a step toward the new sky.
## Why
A viewer rarely looks at the sky, but knows at once when the ground was lit by another one.
## Avoid
- Drama skies over a flat street.
- Sky that stands still in a moving shot, or slides at the speed of near things.
- Deep black in a far wood.
- Burning lamps and sun painted as flat white: they need room to shine.
## Decide
- Light on people disagrees: other sky. Do not relight faces.
- Much hair or leaves before the sky: choose a new sky as bright as the old.
- Camera walks through: painted flat cards show; keep the extension far, or a still camera.
## Example
A bus stop at noon shall lie under a coming storm. The dark cloud bank goes behind the wires by the darker-pixel rule; roof and shirt are guarded. Hills lose their black. Then the street gets cooler and duller. Only now the storm belongs to it.
## With our tools
Still first: `media.py image outpaint|inpaint|edit`, then the clip from it: place and light arise together. `video apart` for all behind a person; `--mask` for an own mask. `layers` with a slow slide.
Darker pixel in a clip: recipes 3. Moving mist before a far layer: elements. MISSING: haze by depth, far layer that follows the camera.
## Checks
- Do shadows on the ground agree with the sky?
- Brightened and darkened by several stops: do old and new still agree?
- Is black weaker with each distance?
- Wires, leaves, hair whole?
- Steps in the smooth sky?
## Sources
- The Visual Effects Guide to DaVinci Resolve 20, lesson 3: darker pixel, guard, ridge followed, old sky blended (read)
- Advanced Visual Effects in DaVinci Resolve 20, lessons 3 to 5: storm sky, ground graded after it, far ship in haze, textured air (read)
- Cinematic Color (Selan), 3.4 and 3.5: painting tested at other exposures, bright lights kept, banding (read)
- [ours] extension repeats the build; no free handbook of matte painting was found
