---
id: effects/rain
roles: effects, director, artist, animator, sound
formats: film, series, anime, reel, manga
steps: storyboard, make, edit, review
when: A scene has rain, or the rain looks like lines on glass.
gist: Rain is seen by what it does: wet things, splashes and light behind it; the falling lines are the smallest part.
words: rain, drops, wet, storm, rain in front, fake rain, puddle, splash, umbrella, monsoon, drizzle, streaks, under a roof
see: effects/order, effects/light-maths, effects/flow, effects/sit-in, artist/light-plan, artist/place-sheet, animator/spend-drawings
---
## Do
- Plan from above: where does it fall, where is it dry, which way does wind push it? Under a roof falls nothing; at its edge falls a thicker curtain of drops.
- Three depths: far as a veil that takes contrast, middle as lines, near a few large soft ones. Person between middle and near.
- Amount, size, blur and speed fit lens and shutter: long lens shows large soft drops, short exposure shows dots, long gives lines.
- Rain is seen against dark with light behind or beside it. In front of a bright sky it disappears.
- Traces: dark shoulders, hair in strands, drop on the nose, shining road, rings in puddles, stream along the kerb, steam on warm skin and on the tea.
- Splashes at each surface that is hit: rim of the glass, handrail, umbrella.
- People act rain: narrowed eyes, raised shoulders, wipe, step over a puddle.
- Dry shot to rain, in this order: grey sky; whole shot cooler, about half the colour, darker, people guarded; ground about half as bright and richer; mirrored people and lamps in it, dark, soft, joined at the feet; shine back on the wet spots; falling rain last.
- Falling part: slightly slanted, speeds differing by about a quarter, added as light, blur reduced. It falls already on the first frame: run it two seconds before.
- State grows in the scene.
- Sound tells what it falls on: sheet metal, leaves, cloth.
## Avoid
- Equal lines all over the frame, over a man under a tarpaulin too (seen in our refused film).
- Fully wet person whose collar is dry and combed.
- Rain in each shot at full strength.
- Reflections of lamps that do not exist; a mirrored person off the feet.
- Hard sun shadows under rain.
## Decide
- Few means: wet still without drops, sound, one shot of the roof edge.
- Talk: person dry-side, rain behind in blur.
- Model puts drops in the wrong place: write "dry under the roof, rain only beyond its edge"; still wrong: make it without rain and lay it in behind.
- Anime: short loops of lines in two or three speeds, splash loops of few drawings; held cuts between.
## Example
Bus shelter. No falling line in the first shot: glass wall with drops, behind it red lamps run down. Second: her shoe pulls back from the growing puddle edge. Third, wide: now the rain, lit by the bus. People say afterwards "it poured all the time".
## With our tools
Wetness into the still and a wet picture of the character (`lib.py put`), dry zone in words by the plan. Rain layer by `media.py ... blend --mode screen` or `overlays`; sound bed over the scene.
MISSING: rain, splash and steam loops as assets with own depth layer between place and person.
Honest limit: H3 rain often starts new with each clip and crosses people; prefer it far behind.
## Checks
- Is anything wet or dry against the plan?
- Three depths, near one rare and soft?
- Do drops hit something: splash, ring, run?
- Is there light behind or beside the rain?
- Same direction by the plan in all shots?
- Do people react to it?
## Sources
- Creature into practical rain, Raising Dion (befores and afters), https://beforesandafters.com/2020/03/11/when-you-need-to-comp-a-cg-creature-into-practical-rain-plates/ : three layers, amount, depth, scale, blur, shutter; drips on the body; rain forgives if these fit (read)
- Secrets behind stock effects elements (VFX Voice), https://vfxvoice.com/the-secrets-behind-stock-effects-elements/ : match of lens and light, real elements (read)
- Advanced Visual Effects in DaVinci Resolve 20 (Allen, Scoppettuolo), lesson 3: dry street to rain, order, amounts, reflection, rain already running (read)
- [ours] dry zones, traces on people, few means
