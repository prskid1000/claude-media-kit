---
id: tuney/song-form
roles: tuney, scripty
formats: song, film, series, anime, reel
steps: script, make
when: You lay out a song or cue in sections and phrases, or a song has no shape.
gist: Pick the form by what the story needs: a tale takes equal verses, a wish takes a bridge and a return, a claim takes a chorus.
words: song form, verse, chorus, prechorus, bridge, refrain, AABA, strophic, sections, bars, phrase, rhythm, tempo, half time, groove, intro, outro
see: tuney/melody, tuney/tala, tuney/song-writing, tuney/harmony, tuney/song-production, tuney/openings
---
## Decide
### The form
| Form | Good for | Watch |
|---|---|---|
| Strophic: same music, new words | a tale, folk manner, work song | the words carry all; add a refrain line |
| AABA, about 32 bars, title inside A | one thought, seen again after a doubt; old film songs | no chorus, so nothing to shout |
| Verse and chorus | a claim people join in | the verse must want the chorus |
- **Refrain** is a line inside the verse. **Chorus** is its own section with the same words, fuller playing, second voices, higher tune.
- **Prechorus**: gains energy and ends open. Leave it out when verse and chorus differ enough.
- **Bridge**: once, late, away from home, in place of a verse.
- **Climb**: a prechorus of one line only. **Postchorus**: a short hook after the chorus, often with hardly any words.
- **Intro** is made from the song's own material. The end closes by repeating, thinning, a late rise, or by finishing at last a section that stayed open before.
### The phrase
- Four bars, one line of words, one breath: the usual size. A section is 8 to 24 bars.
- Four shapes: same and varied (a a'); two alike and an answer (a a b, the blues); **statement, repeat, departure, close**: the third part breaks into shorter bits, chords move faster, then it lands. The last is the safest plan for a tune that goes somewhere.
### The beat
- Snare or clap on 2 and 4 is the part that must hold; the bass drum may move, except on one.
- Early notes, half a beat before their place, make the voice sound like speech. All words on the beat sound like a children's rhyme.
- Same tempo, snare at half speed: wide, worn, or afraid. At double speed: driven. This changes a section without changing the BPM.
- Make a stiff line talk: halve its first note, so all that follows comes early.

| Pattern | Bass drum | Snare |
|---|---|---|
| rock, pop | 1, 3 | 2, 4 |
| club | every beat | 2, 4 |
| half time | 1 | 3 |
| double time | twice as many | every off-beat |
| dembow | every beat | last two hits of 3+3+2 |
| waltz | 1 | 3, or none |
## Do
1. One sentence: what does the listener know at the end of each section that he did not before?
2. Table: section, bars, words, shape of phrase, what marks its start (fill, higher voice, new part, a hole).
3. Give each border at least two marks. One mark is missed.
4. Break the grid once: a bar more, a line that comes early.
## Avoid
- A form from habit: verse, chorus, verse, chorus, bridge, chorus for a 40 second reel. One verse and one chorus are enough.
- A bridge that is only another verse.
- Shuffle, swing and triplets with our model: its grid splits the beat in four (research/music.md 6).
## Example
Reel, 38 s, 96 BPM, 15 bars of 4. Two bars: a pressure cooker as the beat. Verse 4 bars: she counts the lunch boxes. Lead-in 2 bars, no bass, ends open. Chorus 4 and 1 extra bar where she takes one box back. Outro 2 bars: only the cooker.
## With our tools
- One block of words per section, in the same order as the score: research/music.md 2A. Seconds of a section = bars x beats x 60 / BPM.
- `song score` costs little: make several, compare the sections, change bars by hand in the ABC, then `song make --abc`.
- `beats.py find` guesses the first beat for songs in four only. In 3, 6, 7 or 10 its bar lines are wrong: count them from the score.
## Checks
- Does each section have a task no other one has?
- Can you name two marks at each border?
- Does the sum of the bars give the ordered seconds?
## Sources
- [Open Music Theory v2](https://viva.pressbooks.pub/openmusictheory/) (chapters read): Rhythm and meter, Drumbeats, Melody and phrasing, Introduction to form, AABA and strophic, Verse-chorus. Drum table simplified. CC BY-SA 4.0.
- [Writing the Popular Song, Wickes, 1916](https://archive.org/details/writingpopularso00wick): V, verse short and chorus longer.
- "Good for" in the first table, and two marks at each border, are [ours].
