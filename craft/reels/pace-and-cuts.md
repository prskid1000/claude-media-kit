---
id: reels/pace-and-cuts
roles: editor, director, music
formats: reel
steps: storyboard, edit
when: You decide how often a reel or trailer cuts, or it feels hectic, slow or mechanical.
gist: Change something the viewer cares about, not the camera on a timer; vary shot lengths and match actions, not only cuts, to the beat.
words: pace, cut rate, cutting speed, rhythm, beat, cut on beat, too fast, too slow, monotone, shot length, tempo, jump cut
see: reels/flow, reels/trailer-structure, music/size-and-sync, reels/evidence
---
## Why
Lieu likes to land actions on the beat rather than cuts, since cutting on each beat soon makes a pattern one can foresee. And: high energy all the time is felt as none.
## Do
- List what is new in each shot: fact, feeling, view, distance. Nothing new: join it with its neighbour.
- Plan a line of lengths, for example 5, 2, 2, 1, 7. The long one belongs to the turn.
- Put slow against fast: a held face after quick hands.
- Cut in movement and let the movement go on.
- On music: choose few beats that matter (first of a section). Let a door, a glance, a step fall there.
- Take out: walks, turns, doors that tell nothing, air at both ends.
## Avoid
- Clip length as shot length. All our parts lie between 2 and 5 s, since the clip gives it, not the story.
- Speed ramps, zoom cuts, spins: Lieu sees in them the mark of beginners.
- `beats.py snap` on a scene with talk.
## Decide
- Hectic: remove shots, do not lengthen all. Slow: cut into the action later, leave earlier.
- Talking face without cuts is fine if thought is visible.
## Example
Letter carrier, 24 s: 6 s one take up the stairs (steps give the beat); 1 s bell; 1 s eye at the spyhole; 1 s bell; 9 s the door stays shut and she talks through it; 6 s he sits down on the step.
## With our tools
- `beats.py find`, then shift `from` until the action meets the beat; `snap --most 0.2` only for montage.
- In H3 text give the action times in the take.
- MISSING: a list of shot lengths with their spread, and a warning when all are alike.
## Checks
- Does the longest shot hold the turn?
- Is the longest at least three times the shortest? [ours, start value]
- Can the critic foresee the next cut? Then change.
## Sources
- [Elevating: Intermediate, Derek Lieu](https://www.derek-lieu.com/blog/2021/1/10/elevating-your-trailer-editing-intermediate) (read): sync actions. [Basic Trailer Story Structure, Derek Lieu](https://www.derek-lieu.com/blog/2017/9/10/the-matrix-is-a-trailer-editors-dream) (read), [Good Transitions Make Great Trailers, Derek Lieu](https://www.derek-lieu.com/blog/2018/2/24/good-transitions-make-great-trailers) (read): contrast. [Elevating Your Trailer Editing: Baseline, Derek Lieu](https://www.derek-lieu.com/blog/2020/7/14/elevating-your-editing-baseline) (read): effect transitions. Our own cut files, read 28 Dec 2026: projects/test-tea-stall and projects/scratch-lamp, edit.json, release-reel.json, release-trailer.json: 2 to 5 s.
