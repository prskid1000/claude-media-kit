---
id: sound/order
roles: sound, producer, editor, director
formats: film, series, anime, reel
steps: script, storyboard, sound, review
when: You start the sound of any film, episode or reel and need the sequence of steps.
gist: Sound starts at the script: each scene gets a place, a listener and a key sound before any clip is made; the mix is the last step, not the first.
words: sound order, workflow, where to start, sound plan, sound pass, steps, spotting, sound list, checklist, deliver, stems
see: sound/flow, sound/faults, sound/tells, music/spotting
---
## Why
Sound added to a finished cut can only follow it. A scene gives sound a part when the script leaves someone time to listen, a source is shown once in close-up, and the talk is not wall to wall (Thom).
## Do
1. **Script.** For each scene write four lines: where are we (what does this room sound like when nobody speaks), who is listening, which one sound carries the story, where is it quiet. Cards: point-of-view, silence.
2. **Storyboard.** Mark each cut that sound must carry (sound-bridges), each moment a face listens, and each source that needs one clear picture.
3. **Voices** before clips: voice-performance. Record two endings of a line if it may overlap.
4. **Bed.** One continuous ambience for each place, longer than the scene: room-tone-and-ambience.
5. **Dialogue pass.** Place lines against the cuts, then smooth: dialogue-editing.
6. **Body pass.** Movement and cloth, footsteps, then things touched: foley.
7. **Story sounds.** The few that must be noticed: effects-choice.
8. **Space.** Distance and room for each angle: perspective-and-space.
9. **Music** comes in only now, against the finished sound: music/spotting.
10. **Thin out.** Count layers in the busiest five seconds: density.
11. **Mix** speech first: mix-and-loudness.
12. **Judge** the joined scene without looking at the clip list: flow, tells.
## With our tools
Voices `media.py voice`, effects `media.py sfx make`, room and distance `media.py audio through`, placing in `sounds` of edit.json, build `film.py cut`, tracks `film.py deliver`.
## Checks
- Does every scene have its four sound lines before clips are ordered?
- Is there one bed for each place that runs under all its cuts?
- Was the scene judged joined, with all sound in?
## Sources
- [Designing a Movie for Sound, Randy Thom, 1999, university course copy](https://people.willamette.edu/~gorr/classes/ids252/lectures/DesigningSoundRandyThom.pdf) (read): sound planned from script and point of view.
- [Jason Swanscott on Foley, Edinburgh Napier University](https://blogs.napier.ac.uk/sounddesign/2026/06/22/foley-sound-performance/) (read in part): the three foley groups and that movement and steps come before spot effects.
- The exact order of twelve steps is [ours].
