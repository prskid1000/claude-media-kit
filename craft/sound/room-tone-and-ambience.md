---
id: sound/room-tone-and-ambience
roles: sound, editor, designer
formats: film, series, anime, reel
steps: sound, edit
when: A place needs its background sound, or the background jumps, drops out or loops.
gist: Every place has one bed that never stops under its cuts and never falls to digital silence, plus a few living details that never repeat.
words: room tone, ambience, background sound, bed, atmosphere, silence gap, dropout, loop audible, hum, street noise, noise jumps, fill
see: sound/flow, sound/perspective-and-space, sound/silence, sound/indian-sound
---
## Why
Each take carries the voice and the room. If the room changes at a cut, the ear hears the edit though nobody can name the fault. A hard cut to nothing is the most obvious edit there is (Systematic Sound).
## Do
- Build in three parts: **tone** (air, hum, constant), **life** (far traffic, birds, neighbours, moving slowly), **events** (one dog, one door, placed by the story).
- Make the bed longer than the scene. For a loop take out clicks and calls first; a detail that returns gives it away. Use another part of the recording in place of the same short piece.
- Match by size and furnishing of the room seen: bare tiles ring, a full bedroom does not.
- Lay tone under studio-clean lines so that they stand in the place.
- Change the bed when the story changes it: a door opens, the shop next door shuts, rain stops. Then the bed tells time.
- Put events in the gaps of the talk and off the cuts.
## Avoid
- One rain loop at one level for a whole film. Denoising to nothing: aim for an even background, not an absent one.
- Bird, dog or siren as wallpaper. Wrong season, wrong country.
## Decide
- Two sounds of the place fight: keep the one that is only there. Many files disagree: tone of the noisier shot under all.
- Editors disagree on one bed under everything; some warn that it raises the noise. Use it wherever our clean voices bring no room of their own.
## Example
Night kitchen: fridge tone all through; a scooter far off at the first silence; the fridge clicks off just before she speaks, and only then do we notice it had been there.
## With our tools
- `media.py sfx make` for tone, life and each event separately; measure levels, they differ by 20 dB (lesson 20). `media.py audio eq` for colour.
- `loop_to` repeats a file with a hard seam: listen there, or lay two copies that overlap with `in` and `out` of 1 to 2 s.
- MISSING: bed maker that joins loops with a cross-fade and takes tone out of the pauses of a take.
## Checks
- Is there no moment without any sound that was not planned as silence?
- Does nothing recognisable return at a regular distance?
- Does the bed stay equal across cuts within the place?
## Sources
- [Room Tone: The Invisible Glue, Systematic Sound](https://systematic-sound.com/room-tone-the-invisible-glue-of-dialogue-editing/) (read; a sound-library seller): continuity, fill, matching. [Recording Room Tone, Nightfire Film Journal](https://nightfirefilms.net/article/recording-room-tone-when-where-and-how-much-to-capture-6780/) (read): repeats, tone outdoors, length 30 to 60 s for each setup.
- [Dialogue Editing for Motion Pictures, John Purcell, publisher's free preview](https://api.pageplace.de/preview/DT0400.9781135040604_A23796517/preview-9781135040604_A23796517.pdf) (chapter 1 read in part, nothing beyond the preview): wrong birds and backgrounds break trust. Three parts and loop times are [ours].
