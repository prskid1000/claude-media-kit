---
id: fxy/invisible
roles: fxy, camy, cutty, picky, matchy
formats: film, series, reel
steps: storyboard, make, edit, review
when: You repair, remove, extend or add things the viewer must never think of.
gist: The best effect is not noticed: give it ordinary reality, put it off the middle, and remove a third of what you are proud of.
words: invisible effects, clean up, remove object, set extension, retouch, paint out, seamless, fix, background, crowd, subtle, too much
see: fxy/recipes, fxy/screens-signs, fxy/tracking, fxy/sit-in, fxy/edges, arty/background-detail, fxy/order, fxy/tells
---
## Do
- Ask what the eye does here. It looks at the face, at motion, at what is new. Put repairs elsewhere, joins under movement or a passing thing.
- Take material from the same shot: other moment, other side, mirrored wall without letters. It has the right light and grain.
- Clean on one good frame, material from close by, patch as small as possible; look whether light on it changes later in the shot.
- Additions are dull things: an air conditioner, cable, bin, stain, parked cart. Dull things make a new place believable.
- Use real light and weather of the shot; choose the shot for the effect, not the effect for the shot.
- Keep something wrong: the extension also has a crooked window.
- Extend the place only as far as the camera sees; behind it haze or dark.
- Take-out: shadow, reflection and sound of the thing go too.
- Crowd: few near people with own acts, then shapes; uneven gaps.
- After it is good: 20 to 30% less. View it again tomorrow.
- Test: show it to someone without saying there is an effect. Ask about the story.
## Avoid
- Camera that goes to the effect to show it.
- Effect in the middle, bright, long, without cut.
- Repairing what nobody sees, while a story fault stays.
- Perfect new wall between old ones.
## Decide
- Fault for less than half a second at the edge: crop or leave. ([ours])
- Fault on a face: other take. Do not paint a real person's face.
- Large change: do it in the still before the clip.
- Two shots need the same repair: repair the asset.
## Example
A generated yard is too neat. We remove a second door that led nowhere, put the first one's shadow a little deeper, hang a cable with a slack bend, set a bucket under the pipe and move a wall joint by hand out of the line. Nobody will praise it. They will only believe that someone lives there.
## With our tools
`media.py image inpaint|outpaint` on the still; `video edit` with words for the change only; measured difference outside the mask; crop in edit.json.
Standing camera: take a frame, clean it, lay only the cleaned place back over the whole clip: recipes 2, with grain. Camera moves and the place is flat: `video pin --put CLEANED --track`. MISSING: the same for deep places.
## Checks
- Did a new viewer mention the effect? (then refuse)
- Are shadow and reflection of the removed thing gone?
- Is each repeated part (brick, window, leaf) different from its source?
- Is the added thing something that people there would have?
- Have you tried it weaker?
## Sources
- The Visual Effects Guide to DaVinci Resolve 20 (Allen, Gallardo, Scoppettuolo), lesson 4: one clean frame, near source, patch under changing light (read)
- Where the invisible effects sing (befores and afters), https://beforesandafters.com/2022/11/08/where-the-invisible-effects-sing/ : natural light, own plates, unnoticed as success (read)
- 2026 contenders, practical and digital (VFX Voice), https://vfxvoice.com/2026-oscar-contenders-blend-the-storytelling-powers-of-practical-and-digital-effects/ : air conditioners, litter and small things in added places; invisible work for authenticity (read)
- Andrea Geremia, Supervisor notes, https://www.andreageremia.it/supervisor_notes.html : 20 to 30% less, look in context (read)
