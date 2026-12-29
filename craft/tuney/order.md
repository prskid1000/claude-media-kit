---
id: tuney/order
roles: tuney, bossy, camy, soundy
formats: film, series, anime, reel, song
steps: script, sound, edit, review
when: You start the music of a film, episode, reel or song and need the sequence of steps.
gist: Ask first what the scenes lack without music, then fix home, theme, size and exits on paper, and only then write a prompt.
words: music order, workflow, score steps, where to start, cue list, brief, plan, song steps, checklist, takes, deliver
see: tuney/scene-recipes, tuney/melody, tuney/instrument-colours, tuney/spotting, tuney/flow, tuney/faults, tuney/song-writing, tuney/song-form, tuney/harmony, tuney/orchestration, soundy/order
---
By need: `tuney/orchestration` (you name the instruments of a cue or song) · `tuney/second-voice` (one tune with chords under it is not enough)
## Why
The common mistake is to generate a nice piece and lay it under a scene. A score is a set of decisions about when, for whom and until where; notes come after. Each step below ends in something written that the next one needs.
## Do
### Score for a film or episode
| Step | Leaves behind | Card |
|---|---|---|
| 1. Watch the cut with voices and effects, no music. What is missing? | list of scenes that need nothing | when-no-music |
| 2. Spot with camy | in, out, reason, listener, turn, ban | spotting, scene-recipes |
| 3. One theme, tested on one instrument; list its versions before any cue | motif in ABC, table of its returns | themes |
| 4. Fix the family: keys, tempo and its half and double, one main colour, one colour saved | half a page | flow, harmony-recipes, instrument-colours |
| 5. Each cue: entry, exit, number of players | cue sheet complete | cue-in-and-out, size-and-sync |
| 6. Brief without names of artists; three takes; then change the brief, not only the seed | picked take, seed | tells |
| 7. Length and place: `beats.py fit`, entry so that the turn meets the turn | cue in the cut | size-and-sync |
| 8. Under words: thin first, lower second, dip last | Whisper finds all words | under-dialogue |
| 9. Watch the joined film whole, once with and once without each cue. No difference: delete it | shorter list | faults |
| 10. Listener, then `righty` | who heard it, cue list | tells |
### Song
| Step | Leaves behind | Card |
|---|---|---|
| 1. Who sings to whom, where, why now; what differs after it | one sentence each | song-writing, indian-film-songs |
| 2. Title and hook; chorus grows from them | the line people sing | song-writing |
| 3. Form, bars, seconds; where the home chord arrives | section table | song-form, harmony, harmony-recipes |
| 4. All words, spoken aloud in rhythm; joins into the chorus | final words, approved | song-writing |
| 5. Scores only (cheap); choose and correct by hand | one ABC | melody, harmony-recipes |
| 6. Takes: choose by the voice in the hook | picked take | song-production |
| 7. Mix only what is wrong; then leave a night; then one listening from start to end | master | song-production |
| 8. Blind beside released songs, then `righty` | who heard it | tells |
Raga, Indian rhythm or Bengali song: raga-and-tala, raga-table, tala, bengal-songs before step 3. Opening: openings.
## By format
### Series and anime
Instead of cue by cue, build a small stock with variants: anime-score.
### Reel
One idea. Steps 1, 2, 5 and 8 of the score table; often a sound with a beat is enough.
## With our tools
A finished song changed in one point: `media.py song add`, `clean-word`, `rebalance`, `sung-by`, `match`. What is it close to: `song resembles` (righty decides).
`media.py song make|score`, `song score-check` before minutes of GPU, `beats.py find|fit`; soundy takes a song apart (`audio stems`), cutty puts cuts on the beat (`beats.py snap`); `sounds` entries with `"part": "music"`, `duck`. How the model behaves: research/music.md 2 and 6.
## Checks
- Was the film first judged without music?
- Does each cue have a written reason, entry, exit?
- Were the versions of the theme listed before the first cue was made?
- Was a version without the cue compared?
## Sources
- [How to Prepare for a Spotting Session, Ken Joseph](https://kenjosephmusic.com/how-to-prepare-for-a-spotting-session/) (read): view without temporary music, notes, reasons. [The Shantanu Moitra interview, Scroll, 2018](https://scroll.in/reel/873639/the-shantanu-moitra-interview-the-word-hit-has-an-aggressiveness-i-dont-like) (read): theme first. [Interview with composer Yuki Hayashi, Akihabara Film Festival 2024, Japanese](https://cinema.u-cs.jp/interview/aiff2024_miburo_hayashi/) (read): meeting for film, menu for series.
- [Musical Accompaniment of Moving Pictures, Lang and West, 1920](https://archive.org/details/musicalaccompani00lang) (read): 2b, 2c, Part II: theme and its versions laid out before the cue list.
- [Writing the Popular Song, Wickes, 1916](https://archive.org/details/writingpopularso00wick) (read): title, chorus, then verses. [MIT 21M.380 Recording Techniques, 2016](https://ocw.mit.edu/courses/21m-380-music-and-technology-recording-techniques-and-audio-production-fall-2016/), sessions 16 and 25 (read): order of the mix, whole listening at the end.
- Comparing with and without the cue, scores before takes and the reel line are [ours].
