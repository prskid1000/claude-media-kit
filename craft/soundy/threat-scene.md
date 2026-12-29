---
id: soundy/threat-scene
roles: soundy, scripty, camy, cutty, tuney
formats: film, series, anime, reel
steps: script, storyboard, sound
when: A scene of danger, a forbidden place, an attack or a great discovery must grip, and you plan its sound from first to last second.
gist: Draw the level as a line before you choose a sound: safe place, first sign, steps upward with a dip on each watching face, one peak, then what is left.
words: thriller, horror, menace, dread, attack, monster, warehouse, cellar, suspense sound, climb, build-up, climax, crescendo, awe, machine, opening scene
see: soundy/silence, soundy/creature-sounds, soundy/material-and-meaning, soundy/point-of-view, tuney/scene-recipes, scripty/suspense
---
## Why
Three scenes measured second by second show three working plans. In all of them the level follows whose attention we share, not how loud the thing would really be.
## Decide
| Plan | For | Shape |
|---|---|---|
| **Block** | attack, disaster | friendly sounds, gone at the first move; steps up; peak on a scream; long loud stretch in which all fuse; hard end |
| **Empty place** | search, forbidden room | quiet throughout; few sounds, each alone, far from the background; a valley at the threshold; then shocks in two pushes |
| **Pull** | awe before a machine, a sea, a person | two hills; each look at the thing is louder, each look at the face softer; a wide shot between them lets go |
## Do
1. **Place first.** Crickets, traffic, a fan for some seconds. They must be there so that they can vanish.
2. **Two families, no more**, each running from effect to voice to music: metal, animal scream, brass; drum, growl, low rumble. Relatives fuse and climb together.
3. **Climb in steps.** After each step a small dip on the face of the one who watches. A straight climb is only loud.
4. **Widen.** The nearer the peak, the more deep lows and sharp highs; before that stay in the middle.
5. **Cut faster and closer with it.** At the peak shots of 1 to 2 s, frames tight; words shrink to short calls.
6. **Do not show the threat.** An eye, a shadow, its breath tied to what *it* sees. The sound is larger than any picture we could make.
7. **The threshold has a sound of its own.** A door that resists, scrapes, needs strength: the longest and nearest sound of the scene. After it another world: fewer highs, more echo, no birds, nobody.
8. **Two pushes at the end:** first a bang behind her (harmless, and the way out is shut), then the find itself, nearly silent.
9. **Plant for later.** One quiet odd sound of this place returns when the person behind it comes in.
## Avoid
- Peak in the first third, then nothing left. Music and effects climbing on the same second everywhere: let one carry each step.
- Thunder, dog, creak, owl. A cold place is told by what is missing: no person, no animal.
- A low rumble alone: phones do not play it. Give the threat a middle voice too.
## Example
Ration office at night, she wants her father's file. Street and tea glass (safe). The shutter: 14 s of iron, she tears her sleeve. Inside only a tube light. A folder slides: dip on her face. Second row, softer. Behind her the shutter falls by itself: bang, long echo. She turns back and the file is there, her own photo on it. Cloth, breath, nothing else.
## With our tools
- Write the line first: second, level 0 to 10, family, whose face. Then fill it with `sfx make`, each family apart.
- Climb and dip: `audio curve F --points 0:-18,6:-12,7:-15,12:-6`. Fusing at the peak: `audio mix`, then `audio limit`.
- Threshold: dry first, `audio through --what hall` from the cut on. `look.py sheet` shows if the steps are there.
## Checks
- Is the highest point one, and in the last third?
- Is there a dip on a face before each step?
- What vanished when danger began, and did we hear it before?
- Do the scene's effects belong to two families?
- Does it still threaten on a phone speaker?
## Sources
- [Sound Design, Barbara Flückiger, 7th ed. 2023, German](https://library.oapen.org/handle/20.500.12657/76523), chapters 13 to 15 (read): Jurassic Park, prologue (crickets, steps, dips on faces, scream at 116 s, block from 164 to 190 s, families); The Silence of the Lambs, store room (two parts with a valley at 90 s, distance to the background, the gate, two pushes, no living sound); The Right Stuff, first sight of the jet (two hills, louder on the thing, wide shot between).
- The names of the plans, step 9 as a rule and the ration office are [ours].
