---
id: tuney/flow
roles: tuney, camy, cutty, soundy
formats: film, series, anime, reel
steps: edit, sound, review
when: Music makes the film feel like pieces, or you want music to hold scenes together.
gist: A cue follows the arc of the scene, not the cuts: it enters on a thought, passes over cuts unchanged, turns once with the story and leaves unnoticed.
words: music flow, continuity, joins, cues feel separate, music changes at every cut, choppy, one key, tempo, connect scenes, carry over, montage
see: tuney/cue-in-and-out, tuney/themes, tuney/scene-recipes, soundy/flow, soundy/sound-bridges
---
## Why
Demon Slayer has so many short scene changes that ready-made pieces, joined, would clash in key and tempo; Shiina sets tempo and key first and writes one piece with its own rises, so that viewers watch without the stream stopping. The same reason forbids a new piece for each of our clips.
## Do
- One cue for one movement of feeling, however many cuts it has. Five shots, one cue.
- Fix a family for the film: related keys, one tempo with its half and double, one main colour. Then any cue can meet another. In a long film travel inside the family; one key and one pulse for an hour tire.
- A look back into a person's mind: let the piece go on, down to a whisper. A violent event told aloud: same piece, louder and faster while it is told. A new piece only when two actions really run side by side.
- Join: one shared note, or the motif itself bent into the new key, without chords.
- Let the music's turn fall on the story's turn (a look, a word), which is often not on a cut.
- Carry a cue across the change of place when the feeling goes on; Yale names an unchanged mood as what a music bridge says.
- Let places hand over: a radio in the scene becomes the score, or the score ends in a hummed tune.
- Leave true gaps. Flow is also the return of a theme after ten silent minutes.
## Avoid
- Start and end of music at the scene's edges, scene after scene.
- H3's own music inside takes: it changes with each clip. Order takes without music.
- Two generated cues joined by a cross-fade in different keys. Join at a silence, a hit of the scene or on one held note.
## Example
Mother packs (home) - bus stop - hostel room. One cue: enters when she hides money in the shirt, not at the scene start; runs over two changes with one low line; thins to one note as the daughter finds the money; stops. The hostel's fan stays.
## With our tools
- Same BPM and key words in each style text; then check with `beats.py find` and keep only takes that fit. `audio pitch` shifts a finished take by half tones: small steps only.
- `audio stems`: bring in drums or voice later than the rest and one take behaves like a written cue. Hayashi describes this for anime: single instruments muted and brought in at a door make a stock piece seem written to picture.
- Volume line: `audio curve F --points second:dB,...`; mute points: `audio mute F --from --to`, on a stem, before laying. MISSING: both in edit.json.
## Checks
- Is the number of cues far lower than the number of shots?
- Does no cue begin or end on a cut without a reason?
- Do cues that touch share key and pulse?
## Sources
- [Interview with composer Go Shiina on Demon Slayer, Japanese](https://cho-animedia.jp/article/2019/06/21/12914.html) (read): reason for writing to picture. [Interview with composer Yuki Hayashi, Akihabara Film Festival 2024, Japanese](https://cinema.u-cs.jp/interview/aiff2024_miburo_hayashi/) (read): stems. [Yale Film Analysis, Part 5: Sound](https://filmanalysis.yale.edu/sound/) (read): mood bridge. [Film Scoring Concepts, Sean McMahon, Berklee Online](https://online.berklee.edu/takenote/5-film-scoring-concepts-to-know-for-your-first-movie-score/) (read in part): form follows picture and still holds as music. [Musical Accompaniment of Moving Pictures, Lang and West, 1920](https://archive.org/details/musicalaccompani00lang) (read), 2c, Part II, and 2d (in part): sameness of key, looks back, joining.
