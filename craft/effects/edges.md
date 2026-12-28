---
id: effects/edges
roles: effects, animator, critic
formats: film, series, anime, reel
steps: make, review
when: A mask edge is visible: halo, coloured hair rim, hard cut, boiling line.
gist: Copy the softness of an edge that is already in the picture; repair the colour in the edge instead of making the mask smaller.
words: edge, matte, mask, halo, fringe, hair, green spill, light wrap, boiling, flicker, cut out, feather, soft edge, choke, roto
see: effects/sit-in, effects/light-maths, effects/tracking, effects/grain-lens, effects/faults, effects/tells
---
## Do
- Look at the plate: how many pixels wide is the edge of a shoulder at this distance, still and moving? Yours must be the same there.
- An edge is not one softness: sharp jaw, soft hair, blurred moving hand. Work with two or three masks.
- Never one mask for all. Core: hard and closed, protects the inside. Edge: soft, only for hair and rim. Guard: rough, throws away all that is far. Close holes by growing, then shrinking.
- Masks for body, hair and moving parts apart. Hair: keep loose strands or lose them all, no hard helmet.
- Colour in the half-clear pixels is mixed with the old ground. Take that colour out, give back the lightness it lost, put near colour in. A step of its own, apart from the mask.
- Light over the edge: where the old colour was taken out, lay in the strongly blurred new ground; a thin line, weak, and strongest where the ground is bright. Without any, the person looks cut out.
- Watch the mask alone as a moving white shape: it shows boiling at once.
- Holes: between arm and body, in hair, between fingers.
- Mask by hand: few points; first, last, middle frame, then the middles between. Rough first, then fine. Follow the thing, not single pixels.
- For thin fixed things, cut by hand once and move the mask with them.
## Avoid
- A soft edge of the same width everywhere: it looks like a glow.
- Shrinking the mask against halos; ears and fingers go first.
- Light wrap on every edge, also before dark ground.
- Sharpening after compositing.
## Decide
- Hair impossible: choose a ground with the brightness of the old one; then old rim pixels do not show. Best trick of all.
- Sharp mask with hair that flickers, or a soft one that is calm: take the calm one.
- Edge boils: average the mask over three frames for quiet parts, or freeze it for a sitting person's body.
- Person passes in front of something thin: change the framing.
- Drawn figure: keep hard line, change its colour a bit toward the ground.
## Example
A singer filmed before a white wall goes to a night street. Hair with white rims. Not smaller: we place her before a lit shutter, near white, that goes to dark at the side. The rim becomes light of the shutter. No strand is lost.
## With our tools
`media.py video apart` gives person and place; look at hair, hands, glasses. `image inpaint` needs a soft, tight mask when pasted back. `look.py zoom` at 200% on ear, hand, hair, first, middle and last frame.
Honest limit: fine wind-blown hair, glasses, motion-blurred hands still show an edge with our masks. Choose tight frames, similar brightness, short time.
`apart` also writes the mask as a clip (`<out>-mask`): watch it; `--mask` takes your own repaired one. It fades blue and green on the rim, but lays no light over the edge.
MISSING: light over the edge; a calm mask over time; a number for boiling.
## Checks
- Is the edge as wide as a true edge beside it?
- Any rim in the colour of the old ground?
- Mask as a film: quiet?
- Holes under the arm open?
- No ear, finger or strand eaten?
## Sources
- Andrea Geremia, Supervisor notes, https://www.andreageremia.it/supervisor_notes.html : halo, boiling, edges, defocus as notes (read)
- Compositing tech check (Compstart), https://compstart.pro/lessons/tech-check : edges as an own step, seen with changed exposure (read)
- Secrets behind stock effects elements (VFX Voice), https://vfxvoice.com/the-secrets-behind-stock-effects-elements/ : glow over an edge is debated by makers (read)
- Advanced Visual Effects in DaVinci Resolve 20 (Allen, Scoppettuolo), lesson 2: core, edge and window mask, colour of the old ground apart, blurred new ground in the edge (read)
- The Visual Effects Guide to DaVinci Resolve 20 (Allen, Gallardo, Scoppettuolo), lesson 5: guards beside the key, few points by halves, lightness after the colour is out (read)
- Blender Manual, keying and masks: calm edge before sharp edge, halo (read)
