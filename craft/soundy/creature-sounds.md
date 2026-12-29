---
id: soundy/creature-sounds
roles: soundy, toony, scripty, fxy
formats: film, series, anime, reel
steps: design, sound
when: A creature, spirit, robot, giant machine or anything nobody has heard needs a voice or a body.
gist: Start from something real that moves the same way, take it down or stretch it, layer few relatives, and give it breath, moods and distance like any actor.
words: monster voice, creature, roar, growl, dragon, ghost, robot voice, spirit, alien, wings, pitch down, reverse, layer, giant, engine, made sound
see: soundy/material-and-meaning, soundy/threat-scene, soundy/treated-voices, soundy/foley, soundy/voice-performance, soundy/density
---
## Why
A viewer accepts a sound he cannot name if it has weight, breath and a reason. Pure machine tones sound like a machine: the beeping robot of a famous space film became a person only when its maker used his own baby talk for the tune of it.
## Do
1. **Write its words first.** What does each cry mean: where are you, mine, go, it hurts? Then somebody performs it.
2. **Source** with the right movement: a stool dragged over stone for a throat, an umbrella or wet cloth for wings, breath for breath.
3. **Down and slow.** A human growl 20 to 24 half tones lower is a large animal; speed to between a third and two thirds is mass. Stop where the attack turns to mud.
4. **Thicken with relatives.** The same cry again 4 half tones apart fuses into one throat; about 18 apart it falls into two animals.
5. **Longer:** the cry backwards, then forwards, joined at the loudest point: it swells and breaks off as one breath.
6. **Body.** Skin, weight on the ground, wet mouth, air. The steps tell the size, not the roar.
7. **Moods.** Calm, curious, cross, hurt. One roar for all is a door bell.
8. **Move it.** Flying off: beats come closer together, softer and duller. Coming near: highs return first.
9. **Keep the recipe:** source, half tones, speed, layers. It must sound the same in episode five.
## Decide
- **Heard before seen:** yes, by minutes if you can. The picture always makes it smaller.
- **Robot, small spirit, toy:** tune of a child's talk without words; high is dear, low is dangerous.
- **It speaks words:** clean voice leads, the creature lies beneath, softer (treated-voices).
- **Large machine:** take it apart (beat, whine, motor). Beat alone, slowed = threat or memory; all parts = it is really here.
- **Sea, wind, crowd as a living thing:** noise with a narrow band that swells unevenly.
- **Comic:** a true, much too small sound for a large thing.
## Avoid
- Lion and tiger from the shelf. Five layers of the same kind: mush.
- Everything at full force. A creature that breathes quietly beside a sleeper is worse.
- A voice of a real person or film creature as model.
## Example
A river spirit asks for a comb. Source: she hums through a wet cloth. One layer 4 half tones below, one breath backwards before each hum. Near: only the breath and drops. Cross: the hum stays, the river outside stops.
## With our tools
- `audio pitch F --by -22` keeps the length; `audio tape F --by 0.5` lower and longer; `audio reverse`, `audio crossfade`, `audio mix --gains`. Ready colours: `audio creature --what monster|giant|tiny|robot`; do not leave it at that.
- Flying past: `audio move --pass-by`. Place: `audio through`.
- Sea behind a wall, run and measured, not heard: `ffmpeg -f lavfi -i "anoisesrc=c=pink:d=16:a=0.5:r=48000" -af "highpass=f=80,lowpass=f=900,volume='0.35+0.3*sin(2*PI*t/7)+0.15*sin(2*PI*t/4.3+1)':eval=frame" sea.wav`
- Performer: consent as for every voice. The owner's ear decides; numbers above are starts.
## Checks
- Can a listener say its size and mood with eyes closed?
- Does it breathe between cries?
- Are there at least three moods?
- Is the recipe stored with the asset?
## Sources
- [Fairlight Audio Guide to DaVinci Resolve 20, Plummer](https://documents.blackmagicdesign.com/UserManuals/DaVinci-Resolve-20-Fairlight-Audio-Post.pdf), chapter 7 (read): roars 20 to 24 half tones down, copies 4 or 18 apart, reversed half, speeds, stool, umbrellas, wing beats, waves from noise.
- [Sound Design, Barbara Flückiger, 7th ed. 2023, German](https://library.oapen.org/handle/20.500.12657/76523), chapters 9, 12, 13 (read): the robot's child talk, parts of the helicopter, screws made big, the unseen animal.
- [Interview with sound director Masafumi Mima, Japan Foundation, Japanese](https://www.jff.jpf.go.jp/article/masafumimima/) (read): meaning of each cry. Moods, recipe, spirit: [ours].
