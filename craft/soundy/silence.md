---
id: soundy/silence
roles: soundy, echoy, camy, tuney, cutty
formats: film, series, anime, reel
steps: script, storyboard, sound
when: A big moment feels small, or the scene is filled from end to end.
gist: Silence is made by taking away what was there; build the sound before it, then remove it, and let one small sound come back first.
words: silence, quiet, pause, no music, stop, drop out, tension, ma, contrast, loud and soft, dynamics, breathing room, emptiness
see: soundy/threat-scene, soundy/density, tuney/when-no-music, soundy/point-of-view, reels/trailer-sound
---
## Why
Quiet is heard only against what came before. Home viewers look away at their phones; Mima uses sharp turns between still and moving to pull them back. In the last season of Attack on Titan a door opens, only ringing in the ears, then nothing; music starts only after the name is called.
## Do
- Name one silence in each short film, at most a few in an episode. Place it at the decision, not at the bang.
- Plan three steps: fill, remove, return. What returns first is what we shall care about.
- Choose which silence: **death or loss** (the most frequent), **what nobody dares to say** at a table, **held breath** just before the blow, **being lost** in the dark, where one tiny sound gives someone away.
- Leave a trace: air, cloth, a far fan. A full zero for a moment is a strong effect, not a pause.
- **Held breath** works between two loud blocks: in Aliens the sleeper wakes because it is quiet; a glass rolls a little; then the attack.
- Cut layers one after the other, with the most human one last.
- Give the picture something to watch in it: eyes, a hand.
## Avoid
- A gap because nothing was made for it. In our films that is the usual silence, and it reads as a fault.
- Silence for peace or happiness: it reads as threat. A calm moment wants a few friendly sounds.
- The same quiet before every shock: after two the viewer knows it.
- Silence with music under it. A silence each time someone is sad.
## Decide
- Actor carries it: nothing else. Danger comes: remove one friendly sound, do not add a growl.
- Phone reel: keep it well under what cinema allows and keep a caption or movement alive; viewers may think that it stopped [ours].
## Example
A drumming class, loud. The teacher lifts one finger. Room. A boy at the back goes on for two strokes, alone. His ears hear it too late. Laughter, then the street again.
## With our tools
- End several `sounds` at staggered `at` + `seconds` with `out` 0.1 to 0.5; keep the tone file running.
- A gap over a take: the take's `db` -99 there, else hidden noise remains.
- `look.py check` reports silence: name the time in the notes as intended.
- For a drop the bed must have been loud enough: see mix-and-loudness.
## Checks
- What did we hear in the ten seconds before? Was it full enough to be missed?
- Is there a reason in the story for this second?
- Does the first sound after it mean something?
## Sources
- [Interview with sound director Masafumi Mima, Japan Foundation, Japanese](https://www.jff.jpf.go.jp/article/masafumimima/) (read): still against moving, the door scene. [Interview with Resul Pookutty, audiopolitan](https://www.audiopolitan.com/blog/interview-with-resul-pookutty/) (read in part): searches a silence for every film and does not always find room.
- [The Shantanu Moitra interview, Scroll, 2018](https://scroll.in/reel/873639/the-shantanu-moitra-interview-the-word-hit-has-an-aggressiveness-i-dont-like) (read): silence as the head thinking amid street noise. 
- [Sound Design, Barbara Flückiger, 7th ed. 2023, German](https://library.oapen.org/handle/20.500.12657/76523), chapters 7 and 8 (read in full): four uses, total silence nearly always avoided, a sudden stop draws attention as a bang does. The names fill, remove, return are [ours].
