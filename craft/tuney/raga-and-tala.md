---
id: tuney/raga-and-tala
roles: tuney, scripty, soundy
formats: song, film, series, reel
steps: script, make, review
when: A song or cue shall rest on a raga or an Indian rhythm cycle, or somebody plays Indian music in the scene.
gist: A raga is a way of moving, not a scale: name its climb, fall, catch phrase and main note, and let the cycle's first beat be the meeting place.
words: raga, raag, tala, taal, teentaal, dadra, keharwa, alap, sam, tabla, tanpura, drone, vadi, pakad, Yaman, Bhairavi, classical, ghazal, thumri
see: tuney/raga-table, tuney/tala, tuney/indian-film-songs, tuney/bengal-songs, soundy/indian-sound, tuney/tells
---
## Why
Same notes, other raga: what counts is which note rests, which is only touched, and the phrase by which people know it. Ornaments belong to the note and are no decoration. A tune that runs up and down the scale is not in the raga, and anyone who grew up with it hears this at once.
## Do
### Raga: write five things into the brief
1. Notes going up, notes coming down; they often differ.
2. Catch phrase (pakad), once in the first line.
3. Main note (vadi) and its partner a fourth or fifth away: rest there.
4. The drone: Sa, with Pa or Ma. It stands in place of chords; keep chords out or very few.
5. Hour or season, if the story has one.
### Tala: a cycle, not a bar
| Tala | Beats | Parts | Common in |
|---|---|---|---|
| Teentaal | 16 | 4+4+4+4 | classical |
| Ektaal | 12 | 6 of 2 | classical |
| Jhaptaal | 10 | 2+3+2+3 | classical |
| Rupak | 7 | 3+2+2, opens with its light part | songs too |
| Keharwa | 8 | 4+4 | songs, folk |
| Dadra | 6 | 3+3 | songs, folk |
- First beat (sam): singer and drum arrive there together. Let the important word land on it.
- The light part (khali) is heard as lifted weight: less bass on the drum.
- The drum hardly ever plays two rounds alike.
### Shape
- Free opening without beat, low, around the main note. First part low and central; second part (antara) climbs to the upper Sa; then back to the first phrase.
- Speeds: slow, middle, quick, each about double the one before.
- Keep one mood through the piece; change comes from rhythm and grace.
## Decide
- Notes, moods, hours of common ragas: raga-table. Drum syllables, claps, words: tala.
- Hours: Bhairav dawn, Sarang noon, Yaman evening, Megh rain, Bhairavi morning or the end of a concert. Lists differ from school to school, so treat hours as custom, check with a knower, and do not put "wrong" in a character's mouth without that.
- Light forms (thumri, ghazal, film song) mix and bend ragas: call ours "coloured by" a raga, not "in" it.
- Musician in the picture: hands and sound must agree. Safest is a player heard next door, or seen from behind.
## Avoid
- "Indian classical" as a style word. Sitar and tabla as a stamp for the country.
- Western chord loop under a melody that lives from a drone.
## Example
Music teacher, blind in one eye, hears the evening pupil through the wall. Tanpura, one voice, Yaman, no tabla. The pupil rests on the wrong note three times. The fourth time she hums the right one. No score in the scene.
## With our tools
- The model writes notes in half steps: slides and shakes cannot be put into the ABC. Promise a colour, not a performance.
- Dadra needs `M:6/8`, Rupak `M:7/8`: not tested with our model. `beats.py find` counts bars in four: ignore its bar list here.
## Checks
- Are the five things in the brief?
- Has someone who knows the raga listened? If not, do not name it in titles or dialogue.
- Is the first beat where the word is?
## Sources
- [NIOS Hindustani Music 242, theory book 1](https://nios.ac.in/online-course-material/secondary-courses/hindustani-music.aspx) (lessons 2 to 4 read; study only): raga, tala, forms. [The Music of India, Popley, 1921](https://archive.org/details/musicofindia00popl_0): IV (in part), V, VI, VIII: ornaments, hours, drum, form.
- "Common in", Bhairavi at the end, and the advice on players in the picture are [ours], common knowledge, not checked there.
