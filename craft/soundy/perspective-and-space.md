---
id: soundy/perspective-and-space
roles: soundy, camy, cutty
formats: film, series, anime
steps: sound, edit
when: Voices or effects sound pasted on, all equally close, or the room does not match the picture.
gist: Distance is dry against room, bright against dull, not only loud against quiet; follow the camera for effects, but move voices much less.
words: perspective, distance, reverb, echo, room, far away, close-up sound, wide shot, pasted voice, dry voice, stereo, pan, space, acoustics
see: soundy/rooms, soundy/treated-voices, soundy/point-of-view, soundy/mix-and-loudness
---
## Why
Hecker moves his microphone with the camera: far shot far, close-up close, and mixes a near with a distant one so that the sound melts into the scene. Swanscott's team recorded inside a turned-over tank to get a lifeboat. A sound without the space of its picture sticks out.
## Do
- Choose one space for each place: size, hard or soft. All voices and effects in it get that space.
- Steps coming nearer: first much room and little top, then dry and clear.
- Outdoors: hardly any room. That contrast alone tells inside from outside.
- Voices: keep words clear at any distance. Viewers accept hearing a far-off talk in a long shot (Purcell), so shift voices slightly and beds more.
- A door or wall between: dull it, then open it at the cut or the opening.
- Use distance as story: the same mill heard blocks away, then at the gate (Thom).
- Know the three signs of a room: **first echo** (late = big: 30 to 50 ms in a large hall, over 50 ms a separate echo), **length of the tail**, **colour** (carpet and curtain eat the top, tile and concrete give it back). A tiled bath has a long tail but an early first echo: never the same setting as a church.
- Values for tails, walls and our settings: rooms.
- **Person off screen or turned away:** top down first, then level, then a little more room. A small shift to the side helps if the place is clear [the kit has no side control].
- Twice as far is 6 dB less, in the open. In a room the share of echo tells distance better than level does.
- Let the picture be narrow and the sound wide: most modern scenes show a piece and let us hear the whole place.
## Avoid
- A wide landscape with dry studio voices and nothing else. A long tail on words: speech is short sounds and drowns first.
- New reverb at each angle of a talk: it makes the cuts audible.
- Everything wide in stereo. Voices stay in the middle; steps may cross with a visible walk [ours]. Check the mix once in mono.
## Decide
- Cut from wide to close inside a scene: bed same or a touch lower, voice a touch drier, effects follow the camera.
- Inner moment: leave true perspective on purpose (point-of-view).
## Example
Stairwell. Wide from above: her steps ring, small. Medium: ring less, sole scrapes. Close on her hand at the door: no steps, the key is dry and near, the stairwell only as a tail.
## With our tools
- `media.py audio through --what room|hall|cave|wall|far|phone|radio` on dry files; six fixed characters. `far` + lower `db` for distance; `eq --high -4` for a small step back.
- Use the same `through` for everybody in a place.
- Amount of room: `audio space F --of ROOM --mix 0.3`, ROOM = one clap kept with the place, for all its sounds. Side: `audio pan`; a passing thing: `audio move --pass-by`; speech stays in the middle. MISSING: both in edit.json.
## Checks
- Do voice, steps and things share one space?
- Is outside clearly drier than inside?
- Do words stay clear in the widest shot?
## Sources
- [Foley 101 with Gary Hecker, No Film School](https://nofilmschool.com/foley-101-master-foley-artist-gary-hecker) (read): microphone follows camera, two microphones inside, one outside. [The Art of Foley, Twenty Thousand Hertz, Warner Bros. foley team](https://www.20k.org/episodes/foleyartists) (read, transcript): far steps get more room. [Jason Swanscott on Foley, Edinburgh Napier University](https://blogs.napier.ac.uk/sounddesign/2026/06/22/foley-sound-performance/) (read in part): lifeboat.
- [Dialogue Editing for Motion Pictures, John Purcell, publisher's free preview](https://api.pageplace.de/preview/DT0400.9781135040604_A23796517/preview-9781135040604_A23796517.pdf) (chapter 1 read in part, nothing beyond the preview): accepted distance in long shots. [Designing a Movie for Sound, Randy Thom, 1999, university course copy](https://people.willamette.edu/~gorr/classes/ids252/lectures/DesigningSoundRandyThom.pdf) (read): near and far as contrast.
- [Sound Design, Barbara Flückiger, 7th ed. 2023, German](https://library.oapen.org/handle/20.500.12657/76523), chapters 4 and 10 (read in full): signs of a room, narrow picture with wide sound. [MIT 21M.380 Recording Techniques, Hollerweger, 2016](https://ocw.mit.edu/courses/21m-380-music-and-technology-recording-techniques-and-audio-production-fall-2016/), sessions 2, 4, 16, 18 (read in full): tail lengths, distance, mono check.
