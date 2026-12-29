---
id: soundy/room-tone-and-ambience
roles: soundy, cutty, posty
formats: film, series, anime, reel
steps: sound, edit
when: A place needs its background sound, or the background jumps, drops out or loops.
gist: Every place has one bed that never stops under its cuts and never falls to digital silence, plus a few living details that never repeat.
words: room tone, ambience, background sound, bed, atmosphere, silence gap, dropout, loop audible, hum, street noise, noise jumps, fill
see: soundy/flow, soundy/perspective-and-space, soundy/silence, soundy/indian-sound
---
## Why
Each take carries the voice and the room. If the room changes at a cut, the ear hears the edit though nobody can name the fault. A hard cut to nothing is the most obvious edit there is (Systematic Sound).
## Do
- Build in three parts: **tone** (air, hum, constant), **life** (far traffic, birds, neighbours, moving slowly), **events** (one dog, one door, placed by the story).
- Name a place with **two or three sounds**, no more: that is what films do, since a true recording is too dense and says too little. Keep the same set each time we return.
- First visit: let the set be heard well. Later: its sounds clearly for the first seconds, then lower.
- Placed in the distance with echo a dog means "night, village". Near and dry it is a certain dog, and we want to see it.
- Two places cut against each other: make their beds more different than they are.
- Make the bed longer than the scene. For a loop take out clicks and calls first; a detail that returns gives it away. Use another part of the recording in place of the same short piece.
- Match by size and furnishing of the room seen: bare tiles ring, a full bedroom does not.
- Lay tone under studio-clean lines so that they stand in the place.
- Change the bed when the story changes it: a door opens, the shop next door shuts, rain stops. Then the bed tells time.
- Put events in the gaps of the talk and off the cuts.
- Fear or loss: keep the place, take its usual sounds out. In Jaws the beach has no gulls and no easy surf when the child is in danger, only sharp splashes.
- Level and colour: 20 to 25 dB under the voice by ear-weighted measure, with energy up to 4 kHz; a hum below 240 Hz is gone on a phone. Three of our works met it, the dearest did not (36 dB) [ours].
## Avoid
- One rain loop at one level for a whole film. Denoising to nothing: aim for an even background, not an absent one.
- Crickets at every night by habit: seven of ten night scenes in the counted films have them. A night without them reads as threatening.
- Any single call in a loop, and above all high thin ones: they pull the ear off the words.
- Bird, dog or siren as wallpaper. Wrong season, wrong country.
## Decide
- Two sounds of the place fight: keep the one that is only there. Many files disagree: tone of the noisier shot under all.
- Editors disagree on one bed under everything; some warn that it raises the noise. Use it wherever our clean voices bring no room of their own.
- What the counted films use: town = horn and traffic wash; office = telephone; bar = voices behind and dishes; countryside = birds; coast = surf and gulls; prison = metal gate; night = crickets, far dog. Good for a first draft, then replace one of the two by something only *this* place has.
## Example
Night kitchen: fridge tone all through; a scooter far off at the first silence; the fridge clicks off just before she speaks, and only then do we notice it had been there.
## With our tools
- `media.py sfx make` for tone, life and each event separately; measure levels, they differ by 20 dB (lesson 20). `media.py audio eq` for colour.
- Length: `media.py audio loop F --seconds N --cross 2`, no seam. (`loop_to` in edit.json has a hard one.)
- Tone out of the pauses of a take: `audio room-tone F --seconds 30`; one sound into a bed: `audio place`.
- Joins: `look.py seams F` prints the level on both sides of each cut; more than 3 dB apart inside one place [ours]: look there.
## Checks
- Is there no moment without any sound that was not planned as silence?
- Does nothing recognisable return at a regular distance?
- Does the bed stay equal across cuts within the place?
## Sources
- [Room Tone: The Invisible Glue, Systematic Sound](https://systematic-sound.com/room-tone-the-invisible-glue-of-dialogue-editing/) (read; a sound-library seller): continuity, fill, matching. [Recording Room Tone, Nightfire Film Journal](https://nightfirefilms.net/article/recording-room-tone-when-where-and-how-much-to-capture-6780/) (read): repeats, tone outdoors, length 30 to 60 s for each setup.
- [Dialogue Editing for Motion Pictures, John Purcell, publisher's free preview](https://api.pageplace.de/preview/DT0400.9781135040604_A23796517/preview-9781135040604_A23796517.pdf) (chapter 1 read in part, nothing beyond the preview): wrong birds and backgrounds break trust. Loop times are [ours].
- [Sound Design, Barbara Flückiger, 7th ed. 2023, German](https://library.oapen.org/handle/20.500.12657/76523), chapter 10 (read in full; counts from a body of mostly American films): two or three place sounds, first visit, near and far dog, contrast, Jaws.
