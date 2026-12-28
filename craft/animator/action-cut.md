---
id: animator/action-cut
roles: animator, editor, director, continuity
formats: anime, film, series, reel
steps: storyboard, make, edit
when: One movement runs over a cut and the join shows, or you want two shots to join by motion.
gist: Let one person draw both sides of the cut; begin the act in the first shot and let the second pick it up already under way.
words: action cut, match on action, akushon tsunagi, join, jump, movement over cut, repeats itself, double action, cut on motion, does not match
see: animator/flow, animator/key-poses, animator/timing, animator/layout
---
## Why
In drawn film the action cut cannot be found in the editing room; it is made on the board and in the drawings. When two people draw the two sides, arm height, prop and speed slip.
## Do
- Mark the pair on the board as one act.
- Choose the cut point inside the fast part, when the eye follows the motion, not at rest.
- Draw the pose at the cut once and build both cuts from it: seen from angle A as last picture, from angle B as first.
- Give the second shot the larger share of the act. Makers name 7 to 3 or 3 to 7 splits; this is hearsay, experts judge by eye.
- Change size or angle clearly.
- Keep direction on the screen, the hand, the prop, the speed.
- Overlap some frames in making, choose the exact join in the cut.
## Avoid
- Finishing the act in shot 1 and starting it again in shot 2.
- A small shift in size at the same angle: it reads as an error.
- Action cuts everywhere. A hold, a look or a sound joins as well.
## Decide
- Act repeats: cut the head of shot 2.
- A piece is missing and it leaps: small leaps are accepted if speed and direction agree; else put in a detail.
- Poses do not match and time is over: cut to the thing touched, or start shot 2 with something passing through the frame.
- Clip starts with a slow warm-up: cut it off.
## Example
Sitting down. Shot 1, wide: knees bend, coat lifts; cut while she is falling. Shot 2, close: her head comes into the frame from above, still falling, hair follows, stops, and only then she looks up. The chair is never seen to be touched, only heard.
## With our tools
- Make shot 1 longer than needed; take its frame at the join; ask for the same instant from the new angle as `first` of shot 2 (`media.py image edit` from that frame, place and character sheets added).
- Words for shot 2 begin inside the act: "already lowering herself, she lands".
- Set `from` and `to` in edit.json frame by frame; look at three frames on each side with `look.py sheet`.
MISSING: several cuts within one H3 take; it can do them, film.py does not write them.
MISSING: a command for "same instant, other angle" that takes a frame and gives the next shot's first picture.
## Checks
- Is the limb in the same phase, same hand, same side on both frames of the join?
- Does the first frame of shot 2 already move?
- Is anything done twice?
- Has angle or size changed clearly?
- At normal speed, did you notice the cut before the act?
## Sources
- Aniken wiki, action link (Japanese), https://w.atwiki.jp/aniken/pages/518.html : one animator for both sides, slips when split, marked on the board (read)
- Sakuga wiki (Japanese), https://w.atwiki.jp/sakuga/pages/28.html : action cut is made at the drawing stage (read)
- Fujitsu Ryota on storyboards (Anime Anime, Japanese), https://animeanime.jp/article/2019/04/05/44686.html : direction of motion kept over cuts (read)
- Japanese blog on 7:3 splits (only summary seen, hearsay)
