---
id: director/one-action
roles: director, editor, critic
formats: film, series, anime, reel
steps: storyboard, make
when: You divide action over shots and takes, or the film looks like a new animation at every cut
gist: One purpose per shot, not one finished action per clip: actions start before a cut and end after it.
words: one action per shot, choppy, restarts, every 5 seconds, new animation, separate clips, stop and go, does not flow, clip length
see: director/flow, editor/match-on-action, editor/flow, director/coverage
---
## Why
The old rule "One action per shot" mixes two things.
- HELPS the model: one physical task per take fails less, above all with contact or a difficult prop.
- HARMS the film: each clip starts at rest, does its thing and comes to rest. Viewers mark a new event mainly where ACTION breaks, much less where only place or time changes. A film of completed actions therefore says "new event" at every cut.
## Do
- Give each shot one PURPOSE (what the viewer learns or feels) and let actions run across cuts.
- Start late, leave early: first frame already in movement, look or speech; cut before the action settles.
- Let several small actions overlap in one shot: she stirs, listens, stops stirring.
- Put a cause in one shot and its effect in the next.
- Keep one hard physical task per TAKE when hands, contact or liquids are involved.
## Avoid
- Shots that all last the same time; an action split so that each part completes itself.
- Reading it as "more action": a long still look also has a purpose.
## Decide
- Talk, listening, one room: one take of 8 to 15 s with 2 or 3 written cuts.
- Hard contact: own take, but with entry and exit movement to cut on.
- A shot whose action ends completely: only at the end of a scene, or for a deliberate stop.
## Example
Wrong: "he pours tea" (5 s, done). "She drinks" (5 s, done). Right: he pours and says her name, not looking; on the pour cut to her, already watching his hand; the pouring goes on in sound; it stops; she looks up.
## With our tools
Proposed wording for the note: "One purpose per shot. Actions run over the cut: start in movement, end before it settles. Only a hard physical thing (contact, liquid, a difficult prop) is alone in its take."
- `still` and `first`: a picture from the middle of a movement, not a pose. `end`: false, unless the end is the point.
MISSING: film.py writing several shots into one clip ("Shot 2 at ..."); without it this rule needs overlap and trimming.
## Checks
- Does the first frame of each shot show something already going on?
- Does at least every second cut inside the scene have an action, look or line running over it? [ours]
- Are fewer than two clips in a row "start, do, stop"?
## Sources
- [Magliano and Zacks, Continuity editing and event segmentation (2011)](https://bpb-us-e2.wpmucdn.com/sites.wustl.edu/dist/e/952/files/2017/09/maglianoandzacks2011-22vhbrv.pdf): discontinuity of action was the strongest predictor of a felt event boundary; space and time had minor effects (read in part: abstract, discussion)
- [Smith and Martin-Portugues Santacreu, Match-Action (2016 preprint)](https://eprints.bbk.ac.uk/id/eprint/14904/1/CutDetect_MediaPsych_timjsmith_unblind_preprint.pdf): movement and sound continuing after the cut hide it (read in part: discussion)
- [映像制作用語辞典, アクションつなぎ](https://www.filmsterms.com/terminology-index/actiontsunagi): cut inside a movement, not after it (read)
- [ours] the helps and harms split; test it on one scene in both versions
