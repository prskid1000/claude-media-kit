---
id: fxy/tracking
roles: fxy, toony, cutty
formats: film, series, reel
steps: storyboard, make, edit, review
when: Something added must hold to a moving picture, or a shaking shot must stand.
gist: Follow only what is nailed to the set; prove the track by steadying the shot with it, and give the camera its motion back at the end.
words: tracking, track, stabilise, steady, planar, camera solve, matchmove, slides, drift, handheld, corner pin, parallax, jitter
see: fxy/recipes, fxy/screens-signs, fxy/split-takes, fxy/sky-place, fxy/faults, fxy/flow, toony/camera-moves
---
## Do
- First ask whether the camera may stand. A still shot needs no track.
- Choose the smallest means: one point = place only; two = also turn and size; a flat area = sign, wall, screen; the camera in depth = things standing at several distances.
- Points: high contrast, sharp, on fixed things. Never people, leaves, water, reflections or things behind a window.
- Many points on a hard shot: one near the main thing first, then in pairs, above and below the horizon, left and right of the middle.
- Flat area: as large as possible, all in one stiff plane, start on the sharpest and least slanted frame, follow both ways.
- Prove it: steady the shot by the track. The followed thing must stand while the rest moves.
- Way of a composite: steady → repair or join → put the old motion back over all.
- Point leaves the frame: take a new one while the old is still seen and blend from one to the other.
- Many points: throw out the worst a few at a time, look at the error again.
- Depth: guard out people, water and sky. Real parallax is needed. Set ground, zero point and size by a thing of known size.
- Added things get the blur of the motion, then less than calculated: half to three quarters.
## Why
Compare with the start frame: no drift, but small jumps. Compare with the frame before: smooth, but it wanders. So keep the start frame and renew it only when the look has changed much.
## Avoid
- Steadying to perfect stillness: motion blur, breathing focus and bent verticals become visible.
- Large zoom to hide the borders; use the smallest.
- A turn on the spot solved as depth: it has none. Treat it as a flat, far picture; 5 to 10 points are enough.
## Decide
- Error in pixels at full size: under 0.5 good, up to 1 usable, above it do not build on it.
- Slides only in part of the shot: cut before it.
- No firm points (fog, dark, blur): ask for a still camera or let the model make thing and place together.
## Example
Handheld shop front, a new name on the board. The board is followed, not the street with its cars. Steadied by it, the board stands like a photo. The name is painted once, then the hand's tremble comes back over both.
## With our tools
`media.py video steady` for calm, `shake` for a small hand tremble over the finished whole.
Flat area: `video pin --track`; a small thing on one point: `video overlay --stick`. MISSING: error in pixels, camera solve. Until then: still camera for shots with added things, or change the still before the clip.
## Checks
- Does the thing stand in the steadied view?
- Error known, in pixels?
- First, middle, last frame: same brick beside the same edge?
- Any jump at a hand-over?
- Do borders show?
## Sources
- Blender Manual, tracking, solving, plane track, 2D stabilisation: ways of matching, turn on the spot, few points, smallest zoom, hidden faults that appear (read)
- The Visual Effects Guide to DaVinci Resolve 20, lessons 2 to 4: steady, join, give back; plane choice, test, less blur (read)
- Advanced Visual Effects in DaVinci Resolve 20, lesson 4: guards, error under 1 and better 0.5, ground and size (read)
- Natron user guide 2.5, tracking: more points, outliers, fitting error (read)
