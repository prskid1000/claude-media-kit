---
id: camy/one-action
roles: camy, cutty, picky
formats: film, series, anime, reel
steps: storyboard, make
when: You divide action over shots and takes, or the film looks like a new animation at every cut
gist: One purpose per shot, not one finished action per clip: actions start before a cut and end after it.
words: one action per shot, choppy, restarts, every 5 seconds, new animation, separate clips, stop and go, does not flow, clip length
see: camy/flow, cutty/match-on-action, cutty/flow, camy/coverage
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
- Finished film: one shot = one take from its own passed still, asked for 1 to 2 s longer than needed, action running at both ends. Tested 28 Dec 2026: in two takes with written cuts only the shot that began from its still held; the later ones invented room, light and faces [ours, 5 shots].
- Draft only: one take of 8 to 14 s with 2 or 3 written cuts; judge each part by itself.
- Hard contact: own take, but with entry and exit movement to cut on.
- A door that opens melted in both long takes: closed in one shot, open in the next, a cut between.
- The end is the point (fist closes): give `end` a picture, best an edit of the draft's own last frame.
- Final at 1344x768: 10 s at most. 243 frames took 9 minutes, 328 took 37. Longer: split at a cut.
- A shot whose action ends completely: only at the end of a scene, or for a deliberate stop.
## Example
Wrong: "he pours tea" (5 s, done). "She drinks" (5 s, done). Right: he pours and says her name, not looking; on the pour cut to her, already watching his hand; the pouring goes on in sound; it stops; she looks up.
## With our tools
- `still` and `first`: a picture from the middle of a movement, not a pose. `end`: false, unless the end is the point.
- Action, clothes and place words name only what the still shows. Shoes, a second person or a lamp outside the frame opened the take wider or were drawn (match 10 to 16 dB; without them 28 to 31). Under 20 dB is a miss.
- Movements by body part and time, not feelings: "two short quick turns left and right within two seconds", "jaw loosens, gaze sinks". "Shakes her head" gave one slow turn.
- `cuts` in the shot file writes several pictures into one take (drafts); `over` says what runs across.
## Checks
- Does the first frame of each shot show something already going on?
- Does at least every second cut inside the scene have an action, look or line running over it? [ours]
- Are fewer than two clips in a row "start, do, stop"?
## Sources
- [US Army SS0550, Filming Controlled Action (1988)](https://archive.org/details/ss-0550-filming-controlled-action-edition-8): lesson 1: one action runs through several views and its parts overlap (read)
- [Magliano and Zacks, Continuity editing and event segmentation (2011)](https://bpb-us-e2.wpmucdn.com/sites.wustl.edu/dist/e/952/files/2017/09/maglianoandzacks2011-22vhbrv.pdf): discontinuity of action was the strongest predictor of a felt event boundary; space and time had minor effects (read in part: abstract, discussion)
- [Smith and Martin-Portugues Santacreu, Match-Action (2016 preprint)](https://eprints.bbk.ac.uk/id/eprint/14904/1/CutDetect_MediaPsych_timjsmith_unblind_preprint.pdf): movement and sound continuing after the cut hide it (read in part: discussion)
- [映像制作用語辞典, アクションつなぎ](https://www.filmsterms.com/terminology-index/actiontsunagi): cut inside a movement, not after it (read)
- [ours] the helps and harms split; test it on one scene in both versions
