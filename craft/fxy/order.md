---
id: fxy/order
roles: fxy, camy, bossy, toony
formats: film, series, anime, reel, song
steps: make, edit, review
when: You get a picture or clip to change, or a scene with rain, fire, smoke or added things.
gist: Watch the shot in its cut, change as little as possible, then work in a fixed order: motion, mask, clean, light, place, tones, edges, grain, neighbours.
words: order, workflow, vfx, compositing steps, retouch, clean up, where to start, process, checklist
see: fxy/recipes, fxy/elements, fxy/invisible, fxy/tracking, fxy/edges, fxy/split-takes, fxy/screens-signs, fxy/sky-place, fxy/rain, fxy/fire, fxy/smoke, fxy/water, fxy/sit-in, fxy/light-maths, fxy/grain-lens, fxy/flow, fxy/faults, fxy/tells
---
## Do
1. Watch the scene with sound. Is an effect needed, or only a cut, crop or sound? → invisible
2. Write what may not change: face, hands, act, light.
3. Shot not yet made: ask for what helps: still camera, empty plate, wet clothes, lamp in view, room for the element.
4. Cheapest first: other part of the take → crop → two takes joined (split-takes) → still layer → mask and paste → edit by the model → new take.
5. Motion: does the camera move? Hold it still or follow it before anything is painted → tracking
6. Masks: core, edge, guard; judge them against the new ground → edges
7. Clean: take out what must go, on one frame. Sign or screen → screens-signs
8. Build from far to near: sky and distance (sky-place), place, thing, person, what passes in front.
9. Rough, no colour work: place, size, speed. Show it now.
10. Turn the light of the whole shot to the new weather, people guarded; then the ground → rain
11. Moving element last of the layers → elements, rain, fire, smoke, water
12. Fit: black, white, middle, colour, contact → sit-in. Blend rules → light-maths
13. Edge colour and light over the edge → edges. Motion blur, softness, grain (measured, never by prompt) → grain-lens
14. 20 to 30% less, compare. Then both neighbours in the cut → flow, tells
15. Look of the whole film at the very end.
A photo: `image heal`, `skin`, `red-eye`, `restore`, `remove`, `face-on`; then compare with the original.
## Why
Each step stands on the one before. A sky chosen after the grade needs a new grade; grain laid before the edge is repaired gets smeared.
## Avoid
- Upscaling before the shot is passed. x2 of 5 s took 9 minutes and gave small glints on skin: better a final at 1344x768.
- One mask, one key or one correction that shall do everything. Several small ones are the normal way.
- Working from an already changed file: go back to the source.
- One change of light, colour and place at once: split it, so each part can be taken back alone.
## Decide
- Fault is in the still too: repair the still, make the clip again.
- Seen only by stepping, once: leave it.
- Irises change colour between shots: dark brown again in the finished take, by a small followed mask, then watched at normal speed; words did not cure it [not tried].
- 3 tries without gain: change the content of the shot with camy.
## With our tools
`media.py image mask|inpaint|blend`, `video mask|edit|apart|extend|steady|shake`; `layers`, `overlays`, `look` in edit.json. `look.py check`, side by side. Inpaint paints some pixels past the mask: small things `--grow -3` (thread) to `-10` (beside fingers), and say "same outline". Wrong object in a good picture: mask it, give a crop of the right one in the same pose as reference. `--fill` copied a dot pattern and redrew 30 px too far: blur the pattern first, no `--fill`, paste back through a tight soft mask. What the kit has no command for: recipes (blend, light wrap, join, numbers) and elements (rain, snow, haze).
## Checks
- Watched in its scene before and after?
- Unchanged part measured as unchanged?
- Rough passed before the finish?
- Last test in the cut, full size, normal speed?
## Sources
- Advanced Visual Effects in DaVinci Resolve 20 (Allen, Scoppettuolo), lessons 2 and 3: order sky, guards, reflection, grade, ground, rain; several keys (read)
- The Visual Effects Guide to DaVinci Resolve 20 (Allen, Gallardo, Scoppettuolo), lessons 1 to 5: steady before the join, clean before the graphic, tones before edge (read)
- Natron user guide 2.5, dos and don'ts: simple tools first, compound edits split (read)
- Cinematic Color (Selan), 3.3: untouched parts stay identical (read)
- Andrea Geremia, Supervisor notes, https://www.andreageremia.it/supervisor_notes.html : look in context, 20 to 30% less (read)
- Secrets behind stock effects elements (VFX Voice), https://vfxvoice.com/the-secrets-behind-stock-effects-elements/ : short real element beats hours of forcing (read)
