---
id: soundy/flow
roles: soundy, camy, cutty, bossy, picky
formats: film, series, anime, reel
steps: storyboard, edit, sound, review
when: A scene feels like separate clips, or you plan the sound of a scene so that it holds together.
gist: Picture may cut, sound must not cut with it: at most joins a voice, a bed or an action sound is already running and goes on across.
words: flow, continuity, choppy, disconnected clips, new animation every 5 seconds, joins, cuts feel hard, seamless, continuous scene, smooth, overlap, carry over
see: soundy/sound-bridges, soundy/dialogue-editing, soundy/room-tone-and-ambience, tuney/flow, cutty/flow, camy/flow
---
## Why
The dialogue editor's first task is to make shots taken at different times sound like one talk in one space at one time (Purcell). When background, voice and effects all begin and end with the picture, the ear hears a new clip each time, even if colours and faces match.
### What our films did
Measured in our own files: in the tea stall film all 4 lines start 0.6 to 1.0 s after their own cut and end before the next; no line crosses a cut; the sound of every take is off; under 10 shots there are 4 single effects and no steps or cloth. Each shot is therefore a sealed box: cut, wait, line, wait, cut. In its trailer the drip track is re-cut at every picture cut. The lamp film has one line that crosses a cut; use that more.
A steady background gives the ear one place to stand, and so the picture may jump, cut close and turn without losing us (Chion, in Flückiger).
## Do
- Run three threads through the scene and never end two at the same cut: **bed** (place), **body** (steps, cloth, hands, breath), **voice**. Music may be a fourth.
- Put picture cuts inside lines, not only between them. Hear the end of a line on the listener's face.
- Let an action's sound begin in one shot and end in the next: a chair pushed back, a kettle set down.
- A join in the bed itself: put it under a louder sound. The ear fills what was covered, even if it is missing.
- Change only one thing at a join. If the angle jumps, the bed stays. If the place jumps, a voice or a sound leads (sound-bridges).
- Vary the gap between a cut and the next voice. Equal gaps are a drum beat nobody asked for.
- Give a far-off event a course over the scene: a train that comes, passes and goes covers three cuts and says that time runs on.
## Avoid
- A bed file trimmed to each clip. A generated take's own background switching on and off at each cut.
- The same bed level from first to last frame: that is glue without life. Let it breathe with the scene.
## Example
Two people, six shots. Rain bed 0 to 31 s. Shot 1 wide: his steps begin. Shot 2 close: steps end off screen, cup set down. Her line starts 0.4 s before we see her, goes on over his hands. His answer waits 1.6 s; only rain. A bus nears from shot 4, passes in 5, and its hiss leads into the next place.
## With our tools
- A recorded line sits in `sounds` with its own `"at"`, free of the clips. J-cut on a speaking face: the line stands in the take at `line.at`; to enter 0.4 s into the line set the clip's `from` to `line.at` + 0.4 and the sound's `at` to cut time - 0.4. Lips then still fit.
- L-cut: let the clip end while the line runs; the next clip shows the listener with closed lips.
- A take's own sound: `early` and `late` in the clip, if the take has spare time there.
- Several cuts in one take (`cuts` in the shot, one scene of 4 to 14 s) keep one sound space by themselves, but are for drafts only. In the finished film each shot is its own take: lay one bed of room sound under the scene and join every cut.
- `look.py seams F`: half a second on both sides of every cut, with the level there. A jump of more than 3 dB, or silence on one side, inside a scene [ours]: mend.
- MISSING: a check that lists, for each cut, which sounds run across it, and refuses a scene where most cuts have none.
## Checks
- At each cut inside a scene, does at least one sound besides the bed run across, or is there a reason?
- Do at least a third of the lines overlap a cut? [ours, a start value]
- Eyes closed: can you not count the cuts?
## Sources
- [Dialogue Editing for Motion Pictures, John Purcell, publisher's free preview](https://api.pageplace.de/preview/DT0400.9781135040604_A23796517/preview-9781135040604_A23796517.pdf) (chapter 1 read in part, nothing beyond the preview): making shots one space and time. [Yale Film Analysis, Part 5: Sound](https://filmanalysis.yale.edu/sound/) (read): bridges in the continuity style. Our own cut files, read 28 Dec 2026: projects/test-tea-stall and projects/scratch-lamp, edit.json, release-reel.json, release-trailer.json: the measurements.
- [Sound Design, Barbara Flückiger, 7th ed. 2023, German](https://library.oapen.org/handle/20.500.12657/76523), chapters 8 and 10 (read in full): the background that steadies, slow change against jump.
- Three threads and the one-third value are [ours].
