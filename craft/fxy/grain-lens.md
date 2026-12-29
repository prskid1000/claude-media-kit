---
id: fxy/grain-lens
roles: fxy, cutty, arty, camy
formats: film, series, anime, reel
steps: make, edit, review
when: Parts or shots look too sharp, too clean, or unlike each other; or the film looks digital.
gist: Make all softness and dirt of the lens agree first; put one grain over the finished film last, fitted to the middle tones.
words: grain, noise, film look, lens, sharpness, soft, vignette, chromatic aberration, bloom, halation, digital look, too clean, upscaled, plastic, match grain
see: fxy/recipes, fxy/sit-in, fxy/light-maths, fxy/flow, arty/lens-height, fxy/tells, cutty/colour-match
---
## Do
- Compare three properties of grain with the neighbour: size, strength, and how it differs between dark and light and between colour channels.
- Film grain, as a common model has it for a 2K picture (scale it with the width): spots 3.3 pixels in red, 2.9 in green, 2.5 in blue; strength 0.42, 0.46 and 0.85, so blue is roughest; edges of spots irregular; the three channels differ, so grain has a little colour. One grey grain in all channels, or none in the middle tones, looks false.
- To match: take a flat even place, blur it, add grain until it looks like the unblurred one; channel by channel.
- A repaired or still part without grain sits in the shot like a sticker. Give it grain that moves in each frame. Frozen grain is a dirty window.
- Cleaning out noise helps to make a mask; the picture itself is taken from the uncleaned clip, so its grain stays true. Only where you painted or cleaned, lay grain on again.
- Fit grain in display values, by dark, middle and bright area apart. In the film model above black gets none and it grows with light, the numbers being those for white; on a finished picture the brightest end is flattened and shows little ([ours]).
- Blur of motion last, a little under the calculated amount.
- Match focus: which distance is sharp? Things behind it are soft, also those you put in.
- Small lens faults hold elements together: slight fall of light to the corners, softness at the edge, a little spill of bright lamps. Over all, hardly to be seen.
- Resolution: bring everything to the softness of the worst part that must stay, not to the sharpness of the best.
- One setting for the whole film. Test it on dark, bright, skin and sky.
- Look at it at the size and compression of delivery: strong grain breaks into blocks in small files.
## Avoid
- Grain as cure for plastic skin; it lies on it like dust. Grain by prompt: it does not come.
- Sharpening after upscaling: crunchy edges; hard resize puts dark rings round lamps.
- Colour fringes, flares and dirt as "film look".
- Grain on each clip and again on the whole.
## Decide
- Clips differ: match black tone and softness first, then grain over all.
- Anime: little or none, soft glow first; the same for all cuts.
- Memory or archive: other grain, as a decision, in all its shots.
- Still in the middle of clips: add moving grain and a tiny life, else the stop is seen.
## Example
Four generated clips and one still of a stair. The still is sharper and dead. Softened to the clips' level, corners a bit darker over all, one fine grain over the five. Now the difference is only the hold, and that we wanted.
## With our tools
`look` with grain, vignette, glow over the whole film (glow, colours, grain in this order); no grain in single clips. `media.py video upscale` first, look later. Our refused film had no whole-film `look`: do not skip it.
MISSING: grain by brightness; measure of grain and sharpness for clips beside each other; removing grain before an edit.
Measure: recipes 7. A clean H3 take had almost no moving grain (0.15): so a real or grained piece beside it is seen at once. Our `grain` is even over all tones and grey: keep it low. Aim 0.5 to 0.65, change between frames in flat parts: two real films had 0.51 and 0.64, our cut 0.31, another 1.88 [strength not tried].
## Checks
- Freeze two frames: has the grain changed, everywhere?
- Is there a part without grain?
- Same softness left and right of the cut?
- Played, not stopped: do cloth, roof tiles or fine lines swim?
- Skin at 100%: skin, not wax and not sand?
- Does it survive the delivery file?
## Sources
- Compositing tech check (Compstart), https://compstart.pro/lessons/tech-check : amount, size and channel of grain, focus, compare neighbours (read)
- Andrea Geremia, Supervisor notes, https://www.andreageremia.it/supervisor_notes.html : lens, softness, crunchy, sit in (read)
- Izutsui and Tsuda talk on compositing (Japanese), https://mapdate.net/post-0055/ : soft finish as an own last step in anime (read)
- Advanced Visual Effects in DaVinci Resolve 20 (Allen, Scoppettuolo), lessons 2, 3, 5: cleaned copy only for the mask, blur of motion last and reduced (read)
- Cinematic Color (Selan), 3.3 and 3.5: grain in display values, rings, sharpening seen in inspection (read)
- Natron user guide 2.5, SeGrain reference: sizes, strengths, way to match (read)
