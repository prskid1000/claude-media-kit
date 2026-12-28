---
id: effects/edges
roles: effects, animator, critic
formats: film, series, anime, reel
steps: make, review
when: A mask edge is visible: halo, coloured hair rim, hard cut, boiling line.
gist: Copy the softness of an edge that is already in the picture; repair the colour in the edge instead of making the mask smaller.
words: edge, matte, mask, halo, fringe, hair, green spill, light wrap, boiling, flicker, cut out, feather, soft edge, choke, roto
see: effects/recipes, effects/sit-in, effects/light-maths, effects/tracking, effects/grain-lens, effects/faults, effects/tells
---
## Do
- Look at the plate: how many pixels wide is the edge of a shoulder at this distance, still and moving? Yours must be the same there.
- An edge is not one softness: sharp jaw, soft hair, blurred moving hand. Work with two or three masks.
- Never one mask for all. Core: hard and closed, protects the inside. Edge: soft, only for hair and rim. Guard: rough, throws away all that is far. Close holes by growing, then shrinking. Joining two masks so that both must agree: the darker value of the two wins; so that either is enough: the lighter.
- Masks for body, hair and moving parts apart. Hair: keep loose strands or lose them all, no hard helmet.
- Colour in the half-clear pixels is mixed with the old ground. Take that colour out, give back the lightness it lost, put near colour in. A step of its own, apart from the mask. Rule for green: green may not be higher than the mean of red and blue; watch yellow hair and skin, they lose too and get their colour back.
- Rim pixels hopeless: shrink the colour (not the mask) by a pixel or two, then smear the clean inside colour outwards under the old soft mask.
- Light over the edge: where the old colour was taken out, lay in the strongly blurred new ground; a thin line, weak, and strongest where the ground is bright. Without any, the person looks cut out.
- Watch the mask alone as a moving white shape: it shows boiling at once.
- Holes: between arm and body, in hair, between fingers.
- Mask by hand: 10 to 15 points for a body side; first, last, middle frame, then the middles between, only where it no longer fits. Rough first, then fine. Follow the thing, not single pixels.
- For thin fixed things, cut by hand once and move the mask with them.
## Avoid
- A soft edge of the same width everywhere: it looks like a glow.
- Shrinking the mask against halos; ears and fingers go first.
- Light wrap on every edge, also before dark ground.
- Sharpening after compositing.
## Decide
- Hair impossible: choose a ground with the brightness of the old one; then old rim pixels do not show. Best trick of all.
- Sharp mask with hair that flickers, or a soft one that is calm: take the calm one.
- Edge boils: average the mask over three frames for quiet parts, or freeze it for a sitting person's body ([ours]). Noise in the source makes masks boil: find the mask on a cleaned copy.
- A few frames only have a hole: mend these frames, do not loosen the whole mask.
- Person passes in front of something thin: change the framing.
- Drawn figure: keep hard line, change its colour a bit toward the ground.
## Example
A singer filmed before a white wall goes to a night street. Hair with white rims. Not smaller: we place her before a lit shutter, near white, that goes to dark at the side. The rim becomes light of the shutter. No strand is lost.
## With our tools
`media.py video apart` gives person and place; look at hair, hands, glasses. `image inpaint` needs a soft, tight mask when pasted back. `look.py zoom` at 200% on ear, hand, hair, first, middle and last frame.
Honest limit: fine wind-blown hair, glasses, motion-blurred hands still show an edge with our masks. Choose tight frames, similar brightness, short time.
`apart` also writes the mask as a clip (`<out>-mask`): watch it; `--mask` takes your own repaired one. It fades blue and green on the rim, but lays no light over the edge.
Light over the edge and a calm mask: recipes 4 (start at 0.3). MISSING: both inside `apart`; a number for boiling.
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
- Natron user guide 2.5, LightWrap, EdgeExtend, Despill, Merge reference: wrap by brightness, smear from inside, limit by the mean, min of two masks (read)
- Blender Manual, keying and masks: calm edge before sharp edge, halo (read)
