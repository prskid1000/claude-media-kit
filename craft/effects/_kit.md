# Wishes of effects for the kit
Checked against kitlib on 28 Dec 2026. Struck: rows of cuts (`look.py seams`), flicker of the whole picture (`look.py check`). None of the wishes below exists yet. Until then the ffmpeg lines of cards recipes and elements do 1, 3 (part), 5 and the numbers of 2 by hand.

1. **Moving elements that sit in the scene** (value: high)
   - Does: `overlays` in edit.json get `mode` (normal, screen, add, multiply, darken), `loop: true`, `under` (a mask clip: the element runs behind its white part). One element over several cuts keeps its time; `from` starts it two seconds in.
   - Refuses: unknown mode; a mask shorter than the element; an element shorter than its time without `loop`; screen or add for a file with alpha.
   - Test: grey clip, black element with a white dot: grey unchanged outside the dot within 1 step; a pixel under the mask unchanged; the dot goes on over a cut. Without the fields the old result stays.
   - Cards: rain, flow, fire, smoke.
2. **Weather without a model** (high)
   - Does: `media.py video weather rain|snow|dust|haze --seconds N --size WxH [--wind -20..20] [--amount 0..1] [--depth far|middle|near] [--seed N]`: writes the element on black; numbers from card elements. Same seed and wind give the same weather in every shot.
   - Refuses: another verb; more than 10 minutes.
   - Test: the corner without drops is black; the shift between two pictures follows the wind within a pixel; two seeds differ.
   - Cards: elements, rain.
3. **Light over the edge and quiet masks in `video apart`** (high)
   - Does: `--wrap 0..1`: strongly blurred new ground laid into the rim, by its brightness; `--calm N`: mask averaged over N pictures where the clip stands still; prints how much the rim jumps.
   - Refuses: `--wrap` with blur, grey, dark (same ground).
   - Test: a still disc with a mask that jumps one pixel: the number falls with `--calm`; wrap 0 is the old output; the inside of the disc does not change.
   - Cards: edges.
4. **Numbers for "does not sit in"** (high)
   - Does: `look.py fit CLIP --mask M` and `look.py joins <film>`: darkest and brightest 2%, moving grain in flat places, sharpness, colour of the dark; inside the mask against a ring round it, or last against first picture at each cut. Prints the largest differences and a picture lifted by three stops.
   - Warns only; a change of scene is left out; limits are learned on passed films.
   - Test: the same clip on both sides gives 0; one side with black lifted by 10, or blurred, or without grain, names just that fault.
   - Cards: sit-in, grain-lens, flow.
5. **Two takes in one picture** (middle)
   - Does: `media.py video split A B --at 0.5 [--soft 0.02] [--shift s]`: A left, B right, no fading of blue and green; prints the difference along the strip, writes it as a picture.
   - Refuses: other size or rate; warns when the strip differs more than the grain does.
   - Test: twice the same clip gives the clip back; B moved by 4 pixels raises the warning.
   - Cards: split-takes.
6. **One painted picture carried through a clip** (middle)
   - Does: `media.py video patch CLIP --frame s --with PICTURE --mask M`: follows the flat area (OpenCV, no GPU), lays the patch with a soft edge and moving grain, prints the error in pixels, writes a steadied test clip.
   - Refuses: fewer than 12 good points; a middle error above 1 pixel; says at which second.
   - Test: a picture moved on a known path: corners within 1 pixel; an empty wall is refused.
   - Cards: screens-signs, invisible, tracking.
7. **Map of change in what should stand still** (middle)
   - Does: `look.py still CLIP [--mask M]`: heat picture and number outside the people, camera motion taken out first.
   - Says "not measurable" when the camera moves through depth.
   - Test: still picture with grain gives an even low map; a square that appears is found with second and place.
   - Cards: tells.
8. **Lamps that survive the blur** (low): `apart --back blur` in linear light with lamps lifted, as in light-maths. Test: a lamp stays white, a grey wall stays the same.
