---
id: soundy/effects-choice
roles: soundy, echoy, camy, scripty
formats: film, series, anime, reel
steps: script, storyboard, sound
when: You decide which sounds a scene gets, or a scene has many sounds and none matters.
gist: Pick one sound that carries the scene, show its source once, then let it return and change with the story.
words: sound effects, which sounds, key sound, motif, sound design, too many effects, hyperreal, exaggerate, story sound, leitmotif, signature sound
see: soundy/material-and-meaning, soundy/density, soundy/foley, tuney/themes
---
## Why
Any sound has limited appeal by itself; one that changes in answer to the story gains power each time (Thom). A viewer knows a hidden source only if the picture has shown it once, clearly. After that a very low sound under talk is enough.
## Do
- For each film name one to three key sounds; placed at a few chosen points, not all through. Write for each: first heard with its picture, returns, changed, last heard.
- Judge by what it means, not whether it is correct. A real bump can sound weak; a made one can feel true (Swanscott).
- Ask what the scene would lose without this sound. Nothing? Leave it out.
- Give detail to what matters now: in Gundam the officers' metal ornaments are heard only when they say something weighty (Nishimura).
- Combine a real source with a tuned one when a thing must seem special.
- **First hearing decides the meaning.** Close picture, the other sounds sink, the sound stands almost alone. In The Player a rattle is tied so to a threatening postcard; half a film later we learn that it is a snake.
- Give what the picture does not show: weight, heat, danger, age. A sound that only repeats the visible adds nothing; one that fits in no way is noise. The value lies between.
- For a thing that does not exist ask how it would sound if it did, and build it in layers: at rest, moving, touching.
- Let two sounds become one at a cut when the story joins two things: in The Right Stuff a horse's neigh runs into a jet engine starting, and the machine seems alive.
- Take a known type and bend it. Each punch in Raging Bull was built anew from many parts.
## Avoid
- Worn signs as they are: bell for death, dripping for a cellar, train horn for loneliness, thunder at the villain.
- Sound for all that moves. Stock shocks, risers and heartbeats as a stand-in for tension.
- A strange noise whose source we never learn, unless the story asks that question.
## Decide
- Close-up of a thing: its sound leads. Wide shot: place leads.
- Fantasy object: known material plus one odd quality, so it has weight and wonder.
## Example
A bicycle bell. Scene 1: a boy rings it twice, close. Scene 3: two rings outside, the mother smiles without looking. Scene 5: she cleans the bell, one dull ring. Scene 6: two rings, far, nobody there. No music needed.
## With our tools
- Keep key sounds as assets (`lib.py`), always the same file, changed by `audio pitch`, `eq`, `through`.
- `sfx make`: describe material, force and distance, "single". It may still give two or three hits: look at the sheet, cut out one. Levels differ by 20 dB: measure each before you set `db`.
- H3's own version of a key sound differs from take to take: replace it.
## Checks
- Can picky name the key sound after one hearing?
- Was its source seen before it is used unseen?
- Does it come back changed?
## Sources
- [Designing a Movie for Sound, Randy Thom, 1999, university course copy](https://people.willamette.edu/~gorr/classes/ids252/lectures/DesigningSoundRandyThom.pdf) (read): establish by picture, change over time, distance. [Jason Swanscott on Foley, Edinburgh Napier University](https://blogs.napier.ac.uk/sounddesign/2026/06/22/foley-sound-performance/) (read in part): perceptual truth, enchanted object. [Interview with sound effects artist Nishimura, Gundam The Origin, Japanese](https://www.gundam-the-origin.net/special/interview39.html) (read): ornaments, leaving out.
- [Sound Design, Barbara Flückiger, 7th ed. 2023, German](https://library.oapen.org/handle/20.500.12657/76523), chapters 4, 5 (read in full) and 15 (read in part): added value, invented objects, first hearing, worn signs, neigh and engine. In Apocalypse Now the helicopter, its key sound, makes up only about 8 % and is gone in the second half.
