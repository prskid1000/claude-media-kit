---
id: continuity/action-match
roles: continuity, editor, director
formats: film, series, anime
steps: storyboard, make, edit
when: A movement is split over two shots and must fit
gist: Fix the word, the hand, the path and the speed of each movement; then compare the frames at the real cut.
words: matching action, movement, gesture, which hand, on which word, does not fit, jump, pose, double, hand position
see: editor/match-on-action, continuity/state-sheet, continuity/triage
---
## Why
An actor asked twice does it on another word with another hand. Our takes do so each time: every take is a new actor who has never seen the first one [ours].
## Do
- Write movements with their word: "sits on 'you', not before".
- Write path and end: from where, to where, which hand, how fast.
- Give the editor a range: "matches from the reach until the cup touches".
- Compare at the cut frame: height of hand, angle of head, weight, cloth, object.
- Note what cannot match (steam, smoke, passers-by): cut away from it, or keep it out of the closer views.
## Avoid
- Asking the same small gesture from two angles, if the scene can do without.
- Comparing only first and last frames, when the cut is in the middle.
## Decide
- Poses slightly off, movement strong: accept; the eye follows movement.
- Wrong hand: cut before the hand is in the picture; else inpaint the first picture before a new clip.
- Object in two places: insert or a listener between; else remake the cheaper shot.
## Example
Wide: he lifts the cap with the left hand on "sir". Close: right hand, after "sir". Offer: leave the wide on "sir" as the arm starts, go to the lady's face, return to him with the cap already in his lap.
## With our tools
- First picture of the second view: `media.py image edit` from a frame of the first take, so clothes, hand and light come along.
- A movement that must repeat exactly: `video make --guide` with the first clip, same camera side only.
- `look.py close` at the cut on both takes, then `look.py board`.
## Checks
- Has each split movement a word and a hand?
- Were the two frames at the real cut compared?
- Does nothing appear twice or vanish?
## Sources
- [Lowerated, Continuity in film](https://www.lowerated.com/post/continuity-in-film): action tied to words, resets between setups, steam note, glass in another hand (read)
- [Studio Hero, Film continuity report](https://thestudiohero.com/film-continuity-report/): glass in left or right hand; the editor then decides (read in part)
- [映像制作用語辞典, アクションつなぎ](https://www.filmsterms.com/terminology-index/actiontsunagi): small overlaps and gaps are normal; reversal and large jumps are not (read)
