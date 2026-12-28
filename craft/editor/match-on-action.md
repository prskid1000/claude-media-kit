---
id: editor/match-on-action
roles: editor, director, animator, continuity
formats: film, series, anime
steps: storyboard, edit
when: A movement goes over a cut, or a cut jumps although the pose is right
gist: Cut just after the movement has begun, let the next shot carry most of it, and keep the sound running.
words: match on action, cut on movement, jump, does not match, overlap, continuity cut, invisible cut, gesture, movement, akushon tsunagi
see: editor/cut-point, director/one-action, editor/sound-over-cut, continuity/action-match
---
## Why
The eye follows movement, so the change of picture gets lost in it. One experiment on film clips: taking away movement AFTER the cut made cuts easier to notice, more than taking it away before; and without sound the hiding effect was gone. People told to look for cuts missed 32% of those on movement, 25% inside a scene, 11% after a look, 9% between scenes.
## Do
- Cut after the movement starts; the larger part belongs to the new shot.
- Repeat a few frames of the movement in the new shot: door at 30 degrees, then from 25. Editors say 2, or 3 to 5; a test with still letters found one or two on average, up to four for some people. Begin with 2, tune by eye. Exact time often looks too fast.
- Same direction and speed, same phase: the leg in front is in front again. Clear change of size or angle, 30 degrees or more.
- An insert joins best on the same act: the hand goes to the cup on both sides.
- The sound of the movement runs through as one sound.
- The main thing changes its place on the screen: about one frame less overlap.
- Vary: many action cuts in a row make a rhythm of their own.
## Avoid
- Cutting before it starts or after it ends.
- Overlap so long that we see it twice; a turn of direction; another speed.
- A match only because it is smooth: does the new view tell something?
- The person at the SAME place of the picture while only the ground changes, with no movement or look before it: the worst jump. Move them on the screen, or let a turn or look come first.
## Decide
- Poses do not fit: cut earlier in the movement, skip its middle, or go to a face and return later.
- Skipping is fine if what is left out means nothing (standing up), not when it is the point.
- Not every match needs to hide: a hard mismatch can be a blow.
## Example
She stands up from bed. Shot 1, from behind: weight goes forward, hands press (cut). Shot 2, front, closer: shoulders already rising into frame, a few frames back in time. The bed creaks once, across both.
## With our tools
- Order both sides of the cut to contain the WHOLE movement; then choose. Give shot 2 as `first` a picture out of the middle of the movement.
- `speed` 0.9 to 1.1 can bring two movements together; listen to the voice [ours].
- Lay one clean effect in `sounds` over the cut; lower the takes' own two.
- `look.py seams`: pictures 2 and 3 of the row must show the same phase. It cannot show speed: then play it.
MISSING: search for the best pair of frames between two takes (pose, direction).
## Checks
- Does the movement begin before and go on after the cut?
- Is there one sound, not two?
- Do direction and speed agree?
## Sources
- [Smith, An Attentional Theory of Continuity Editing (2006), 6.4.5 and 6.4.6](https://era.ed.ac.uk/handle/1842/1076): overlap, the editors' rule, the test, place on the screen (read in part: p. 254 to 265, 326 to 339)
- [Smith and Henderson, Edit Blindness (2008)](https://www.mdpi.com/1995-8692/2/2/11): shares of missed cuts (as noted by the continuity student)
- Roberts, The Editor's Guide to DaVinci Resolve 20, lesson 2, 3: phase of a step, insert on the same act (read)
- [Uhlin, Introduction to Film & TV, part IV](https://open.library.okstate.edu/introfilmtv/): 30 degrees (read)
- [Smith and Martin-Portugues Santacreu, Match-Action (2016 preprint)](https://eprints.bbk.ac.uk/id/eprint/14904/1/CutDetect_MediaPsych_timjsmith_unblind_preprint.pdf): the experiment; motion after the cut, sound as scaffold; cutting guides: just after onset (read in part: discussion)
- [映像制作用語辞典, アクションつなぎ](https://www.filmsterms.com/terminology-index/actiontsunagi): overlap of frames, the door, skipping, repeated action cuts as rhythm (read)
