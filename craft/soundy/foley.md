---
id: soundy/foley
roles: soundy, toony, cutty
formats: film, series, anime
steps: sound
when: People move on screen and the scene sounds empty, like dolls, or like a silent clip with rain on it.
gist: Whoever moves must be heard moving: cloth, steps and touched things, performed with that person's weight and mood, and with less than you think.
words: foley, footsteps, cloth, rustle, movement sounds, hands, props, empty scene, lifeless, floating people, weight, sync, touch
see: soundy/doors, soundy/effects-choice, soundy/perspective-and-space, soundy/anime-sound, soundy/order
---
## Why
Foley comes in three groups: movement, footsteps, things touched (Swanscott). With clean, separate voices, cloth and steps are what makes the voice sit in a body; the same need exists for foreign dubs, where all set sound is gone (Hecker). Our voices are always of that kind.
## Do
- **Movement first.** Follow the action: a small shift, then nothing, then the arm. Not a steady hiss.
- **Steps are character.** Weight, pace, tiredness. A heavy man and a light woman differ in force and roll, not in volume only. Add scuffs and one uneven step.
- **Touch**: only things that matter or that we would miss: cup on table, key, paper. A handle seen close is always heard.
- Fit the shoe and the floor to the picture.
- Hit within the movement: contact frame, not start of the gesture. Ear and eye join within about 30 ms, less than one frame: place by decimals of a second, not by frames.
- Make it a little larger than life. Alone it seems too big; under voice and music it sits right (Warner team).
- Steps that come nearer begin 18 to 20 dB lower and rise with the way; do not fade in the first one.
- One recorded walk: cut it into single steps, shift each a little in pitch, lay each on its contact.
- Door: the loudest point on the first picture with an open gap; then try one frame earlier. What each door says: `soundy/doors`.
- Two partners sound in each step: leather *and* wood, bare foot *and* wet stone. Order both.
## Avoid
- Steps under every walk at equal level. A ball of cloth noise. Hiss of cloth on top of words.
- A library sound with its own echo in a dry room.
## Decide
- More than two walkers: one or two in sync, the rest a loose group (Murch, see density).
- Off-screen steps: keep them if someone listens to them.
- Fast shots: keep only the last touch of the action.
## Example
An old man gives a girl a coin. Sleeve (soft), a small breath, coin on wood (clear), her fingers drag it (the sound we feature), her cloth as she turns; his feet stay silent. Five sounds in seven seconds.
## With our tools
- H3 takes come with sound that belongs to the action, and we have switched it off everywhere (`db` -99). First listen: where the take has no speech, use it at a low `db` as body track, with the bed over it to hide changes. With speech in it: replace.
- `media.py sfx make`: ask for one action, cut one event out of the result (lesson 29).
- `film.py deliver` puts them on the effects track.
- `audio foley CLIP --sound HIT --sound HIT2` lays hits on every sudden movement, in turns: a first draft; take out what nobody misses. `audio curve` for steps that come nearer, `audio pitch` for the variants.
- MISSING: contact times of feet and hands by name, not only sudden movement.
## Checks
- Does each main person in a scene make at least one body sound while not speaking?
- Do steps fit weight, shoe, floor and speed?
- Is no contact seen in close-up without its sound, unless meant?
## Sources
- [Jason Swanscott on Foley, Edinburgh Napier University](https://blogs.napier.ac.uk/sounddesign/2026/06/22/foley-sound-performance/) (read in part): three groups, behaviour of materials. [Foley 101 with Gary Hecker, No Film School](https://nofilmschool.com/foley-101-master-foley-artist-gary-hecker) (read): weight, cloth, dubs. [The Art of Foley, Twenty Thousand Hertz, Warner Bros. foley team](https://www.20k.org/episodes/foleyartists) (read, transcript): personality, larger than life.
- Our own cut files, read 28 Dec 2026: projects/test-tea-stall and projects/scratch-lamp, edit.json, release-reel.json, release-trailer.json: no steps or cloth in either film.
- [Sound Design, Barbara Flückiger, 7th ed. 2023, German](https://library.oapen.org/handle/20.500.12657/76523), chapter 4 (read in full): how close sound and picture must be. [Fairlight Audio Guide to DaVinci Resolve 20, Plummer](https://documents.blackmagicdesign.com/UserManuals/DaVinci-Resolve-20-Fairlight-Audio-Post.pdf), chapters 7 and 8 (read): steps, single steps, door.
