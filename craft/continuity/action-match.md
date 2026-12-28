---
id: continuity/action-match
roles: continuity, editor, director
formats: film, series, anime
steps: storyboard, make, edit
when: A movement is split over two shots and must fit
gist: Fix word, hand, path and speed of each movement; keep it at one place on the screen; compare frames at the real cut.
words: matching action, movement, gesture, which hand, on which word, does not fit, jump, pose, double, hand position
see: editor/match-on-action, continuity/state-sheet, continuity/triage
---
## Why
An actor asked twice does it on another word with another hand. Our takes do so each time: every take is a new actor who has never seen the first one [ours].
## Do
- Write movements with their word: "sits on 'you', not before".
- Write path and end: from where, to where, which hand, how fast.
- Give the editor a range: "matches from the reach until the cup touches".
- Keep the moving thing at about the same place in both pictures, or let it leave and come in: `continuity/screen-direction`.
- Cut just after the movement starts; begin the new shot a frame or a few earlier in the movement and tune by eye.
- Compare at the cut frame: height of hand, angle of head, weight, cloth, object.
- Note what cannot match (steam, smoke, passers-by): cut away from it, or keep it out of the closer views.
## Avoid
- Asking the same small gesture from two angles, if the scene can do without.
- Comparing only first and last frames, when the cut is in the middle.
- A fixed number of overlap frames: editors name 2 to 5; a test with still objects asked for about 1 and differed much between people.
## Decide
- Poses slightly off, movement strong: accept; the eye follows movement.
- Two views almost alike: no overlap saves it. Change size AND angle. (Books disagree: at least 45 degrees, or never more than 45 in one step; 30 to 45 with another size satisfies most.)
- A look instead of a movement: cut three or four frames after the eyes have come to rest on the thing outside.
- Nothing moves and nobody looks: the cut shows. Put the main thing at another place of the screen, or wait for a movement.
- Two good takes with different gestures: choose one before the next shot is made.
- Wrong hand: cut before the hand is in the picture; else inpaint the first picture before a new clip.
- Object in two places: insert or a listener between; else remake the cheaper shot.
## Example
Wide: he lifts the cap with the left hand on "sir". Close: right hand, after "sir". Offer: leave the wide on "sir" as the arm starts, go to the lady's face, return to him with the cap already in his lap.
## With our tools
- First picture of the second view: `media.py image edit` from a frame of the first take, so clothes, hand and light come along.
- A movement that must repeat exactly: `video make --guide` with the first clip, same camera side only.
- Before the cut exists: `look.py close` on both takes, then `look.py board`. After it: `look.py seams`.
- Easiest of all: keep the movement inside one take with `cuts`; hand, cloth and light then come along.
## Checks
- Has each split movement a word and a hand?
- Were the two frames at the real cut compared?
- Does nothing appear twice or vanish?
## Sources
- Smith, An Attentional Theory of Continuity Editing (2006), https://era.ed.ac.uk/handle/1842/1076: ch. 2.1.5, 3.2-3.3, 6.4-6.5, 7.4: overlap, near-equal views, look and movement as cue, Dmytryk's frames after a look; a test with letters on a screen, not film scenes (read)
- US Army, SS0550 Filming Controlled Action (1988), https://archive.org/details/ss-0550-filming-controlled-action-edition-8, lesson 2 (at most 45 degrees); [Livingstone, No-Nonsense Filmmaking](https://lmu.pressbooks.pub/filmmaking/), Continuity (at least 45) (read)
- [Feuillette, Le métier de scripte (2004)](https://www.lesscriptesassocies.org/IMG/pdf/me_moire_le_me_tier_de_scripte.pdf), III.1.B: hands in the pockets or behind the back (read)
- [Lowerated, Continuity in film](https://www.lowerated.com/post/continuity-in-film): action tied to words, resets between setups, steam note, glass in another hand (read)
- [Studio Hero, Film continuity report](https://thestudiohero.com/film-continuity-report/): glass in left or right hand; the editor then decides (read in part)
- [映像制作用語辞典, アクションつなぎ](https://www.filmsterms.com/terminology-index/actiontsunagi): small overlaps and gaps are normal; reversal and large jumps are not (read)
