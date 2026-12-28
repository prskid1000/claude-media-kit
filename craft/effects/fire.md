---
id: effects/fire
roles: effects, animator, artist, director, sound
formats: film, series, anime, reel, manga
steps: storyboard, make, edit, review
when: A flame, stove, lamp, candle, burning thing or explosion is in the shot.
gist: Fire needs fuel, lights its surroundings and makes smoke; show these three and the flame itself may be small.
words: fire, flame, candle, burning, stove, explosion, sparks, embers, flicker, impact, looks fake, blast, fire light
see: effects/recipes, effects/smoke, effects/light-maths, effects/sit-in, artist/lighting, animator/timing, effects/flow
---
## Do
- Burns on what? Flame begins at the fuel's edge and eats: black, curling, glowing rim, falling ash.
- Core is nearly white and quiet, edge darker, orange, torn. Above it nothing, then smoke.
- Rises, narrows, tears off a piece that dies in the air. Never waves like a flag.
- Fuel and burning: quick burning gives small flames, slow burning tall ones; more fuel, larger flame; hotter rises faster. Red is the coolest, then orange, yellow, white; blue at the clean root of a gas or paper flame ([ours]). Smoke comes where the burning ends.
- Size by speed: a small flame flickers fast, a great fire moves slowly. Camera filmed at high speed gives greatness to a small one.
- Light: from below, warm, trembling by small steps; the near side of faces, hands, wall. Shadows tremble with it. The light is the proof when the flame is off screen.
- Exposure: bright flame, dark place. If all is clear and bright, the flame looks laid on.
- Sparks and smoke as own layers.
- Fire gives light and covers nothing: lay it on by adding or screen; black disappears. Its smoke covers: a layer of its own, laid normally.
- Drawn flame: a loop of about 8 drawings, form comes from below, goes up and vanishes; now and then an odd outline breaks the even beat; inner and outer form for heat.
- Drawn or cut blast: short stop, one frame of impact, sudden burst, then ever slower; parts at different speeds.
## Avoid
- Orange glow over the entire picture.
- Flame without black trace, on stone or water without reason.
- The same flicker in equal beats.
- Pressure ring drawn in the air as a must: real ones are hardly seen, and nobody misses it.
- Explosion that stays equal in speed; ball of fire without dust, pressure and falling pieces.
## Decide
- Growing fire: first and last picture from the same drawing, else the place changes.
- Danger to people: do not show the touch; light, face, sound.
- Flame small in the background: loop.
- Blast costs much: flash on the face, sound, then dust and one falling thing.
## Example
Letter on a stove. We see the brown spot come before the flame. A small flame, first blue, eats along the fold; the writing shines white for a moment on the black. Her fingers are lit from below, let go late. The rest: only the light on the ceiling, going down.
## With our tools
`media.py` blend `--mode screen` for pictures; note: a blend may shift pixels, test on the edge. H3 makes small real fire well if first and end picture hold the place; anime by `anime.py cycle`.
Flame or sparks on black over a clip: recipes 1. Trembling light on wall and faces: recipes 6; let its waves run in all shots where the fire is near.
MISSING: light driven by the flame's own brightness.
## Checks
- What burns, and does it change?
- Is the near side of things lit by it, does it tremble irregularly?
- Speed right for its size?
- Is smoke there, or a reason for none?
- Does the place stay the same while it grows?
## Sources
- Blender Manual, fluid, fire: burning speed, fuel, heat, smoke from burnt fuel (read)
- Cinematic Color (Selan), 3.3 and 4.5: fire as added light, colour by heat (read)
- Fluid Simulation notes (Bridson, Mueller-Fischer), 1: pressure waves hardly seen, a likely look is enough (read)
- Ozawa Kazunori, drawing fire (Genkosha, Japanese), https://genkosha.pictures/movie/19091027609 : loop of about 8 drawings, rises and vanishes, odd outline, inner and outer heat (read)
- Secrets behind stock effects elements (VFX Voice), https://vfxvoice.com/the-secrets-behind-stock-effects-elements/ : fire must burn on something, screen blend, sparks and smoke apart, high speed for size (read)
- Explosion timing (tenp-kukan, Japanese, amateur), https://blog.tenp-kukan.com/10141/ : pause, one impact frame, fast then slow, parts at different speed (amateur) (read)
