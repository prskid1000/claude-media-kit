---
id: fxy/screens-signs
roles: fxy, arty, posty
formats: film, series, reel
steps: storyboard, make, review
when: A sign, label, poster, phone or television in the shot needs other contents.
gist: Clean one good frame, put the new face on with the folds and shadows of the old surface, and let it ride on the track.
words: screen replacement, sign, logo, label, poster, phone screen, television, text on wall, clean plate, corner pin, patch, hologram, reflection
see: fxy/moving-words, fxy/recipes, fxy/tracking, fxy/sit-in, fxy/edges, fxy/light-maths, fxy/invisible
---
## Do
1. Follow the surface (card tracking). Test: steadied, it stands.
2. Freeze the best frame: sharp, large, least slanted. Clean it there, taking material from close by.
3. Cut the patch no larger than needed and let it ride on the track.
4. Put the new face on so that cracks, folds, dirt and shadow of the old surface show through. Print is never blacker than the black near it, nor whiter than its white ([ours]). A soft blend makes it pale: then its dark end down and a bit of contrast.
- Glass before a face or a screen: what it mirrors lies over it by screen, very weak, curved with the glass, and never over an expression that matters.
5. What passes before it (hand, hair, post) gets an own mask and goes over.
6. Screen that shines: contents a little soft, brighter than the wall, its colour on hand and face near it, old reflection of the glass laid back thinly.
7. Blur of motion and grain as in the plate.
## Why
We believe a sign because the wall goes on through it. A clean, even face is what tells.
## Avoid
- Frozen patch under changing light: a shadow that wanders shows its edge.
- Straight-on graphic on a curved can or cloth.
- Real brands, names and faces. Invent them.
- Letters made by the video model: they swim.
## Decide
- Light changes on the surface: soft edge only at that side; if not enough, several clean frames blended.
- Screen content unimportant: turn it away, show its light on the face.
- Reading matters: hold the shot as long as the text needs, read twice.
- Still camera: change the still before the clip is made. Cheapest.
## Example
A chemist's board gets a new name. One frame is cleaned, the paint laid on softly so that the rust runs through two letters. A cloud passes; the lower edge of the patch appears for a second. Only this edge gets softer. The awning rope, masked apart, still swings before it.
## With our tools
Still: `media.py image inpaint`, then `image blend --mix --mode`. Fixed camera: recipes 2 lays the cleaned still under a soft mask; `overlays` with `box` for a plain rectangle. `video edit` can clean a surface; put exact text on afterwards.
Moving surface: `media.py video pin F --put PICTURE --corners "x,y;x,y;x,y;x,y" --track --at s --front MASK`: corners taken at second s, MASK = what passes in front. Look at first, middle and last frame for sliding.
Holograms: no professional source studied; only the rules of added light (light-maths).
## Checks
- Do folds and dirt go through the new face?
- Its black and white inside those of the plate?
- Patch edge invisible at the darkest and brightest moment?
- Does something of the plate pass in front?
- Letters the same in first and last frame?
## Sources
- The Visual Effects Guide to DaVinci Resolve 20, lesson 4: clean frame, soft light so creases show, patch edge under changing shadow (read)
- Advanced Visual Effects in DaVinci Resolve 20, lesson 2: weak, masked reflection on glass (read)
- Blender Manual, plane track: flatten, retouch, put back (read)
- [ours] light of a screen on hand and face, reading time, brands
