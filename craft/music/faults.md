---
id: music/faults
roles: music, critic, director, editor
formats: film, series, anime, reel, song
steps: review, sound
when: Music in a cut or a song is wrong and you need the cause.
gist: Most music faults are faults of place and exit, not of notes: first mute, then move, then thin, and only then make a new piece.
words: music faults, wrong music, too loud, boring, generic, does not fit, repeats, abrupt, diagnose, beginner, review, fix
see: music/flow, music/tells, music/order, music/scene-recipes, music/melody, music/harmony, music/song-form
---
## Do
### Faults of a score
| How it shows | Cause | Cure | Card |
|---|---|---|---|
| Tells the feeling before the actor | enters too early | after the reaction | spotting |
| Viewer listens instead of watching | music shows itself: tune, solo, clever change | plainer, fewer | orchestration |
| Scenes sound like a playlist | new piece for each scene | one family, theme | flow |
| Viewer tires | wall to wall; same key, same murmur, low rumble for minutes | gaps; new register | when-no-music |
| Nothing is remembered | no theme, or a theme of steps only | motif with one leap | themes |
| Theme returns and bores | same recording each time | list of versions | themes |
| The climax is not larger | everything was already loud | full force once in the film | size-and-sync |
| Memory scene falls out of the film | new piece for the flashback | same cue, whispered | scene-recipes |
| Suspense does not hold | it only gets louder | softer and quicker, then silence | scene-recipes |
| Ends like a switched-off radio | file cut | bar line, tail, open end | cue-in-and-out |
| Pompous kitchen talk | size of music against close picture | fewer players | size-and-sync |
| Words lost | thick held layers or a tune in the voice's range | thin, move in pauses, lower | under-dialogue |
| Music pumps | fast deep dip at each line | slow move, small dip | under-dialogue |
| Comic by mistake | hits each movement | one hit | size-and-sync |
| Trailer noise in a quiet film | "epic", "cinematic" in the prompt | instruments and count | orchestration |
| Jumps at joins of clips | H3 music left in | takes without music | flow |
### Faults of a song
| How it shows | Cause | Cure | Card |
|---|---|---|---|
| Chorus does not rise | all in from the start; home chord heard too early | subtract before it, hold home back | song-production, harmony |
| Verse and chorus are two songs | last line of the verse does not lead there | write the join, in verse 2 as well | song-writing |
| Second verse stumbles | same syllables, other stresses | speak both to the beat | song-writing |
| Line not understood | rare word, turned word order, K, P, T on a held note | everyday word, open vowel | song-writing |
| Sounds like all songs | default loop, default key, stock words | loop by decision, one exact detail | harmony |
| Shapeless | borders with one mark or none | two marks at each | song-form |
| Muddy | several low parts, much echo | one low part, cut lows elsewhere | song-production |
| Song stops the film | nothing changes in it | situation sheet | indian-film-songs |
| Voice strained or breathless | tune sits too high, closed vowel on top, no rests | lower the score, open vowel, write rests | melody |
| Indian colour rings false | scale instead of raga; band under a lone song; drum in the wrong cycle | five things; kind by place | raga-and-tala, tala, bengal-songs |
### Order of repair
Mute, move the entry, move the exit, thin out by stems, other take, other brief. In that order: the first four cost no GPU.
## Checks
### How to see them without ears
1. Draw entries and exits over cuts and scene limits. All on the limits: refuse.
2. Share of music, longest gap, number of pieces: compare with the plan.
3. `look.py sheet` of the piece: an even block from start to end has no form.
4. `beats.py find` on neighbours: tempi that do not relate.
5. Whisper: words in an instrumental, lost words under it.
6. The version without music beside the one with it.
## Sources
- [Ken Joseph](https://kenjosephmusic.com/how-to-prepare-for-a-spotting-session/) (read), [McMahon, Berklee Online](https://online.berklee.edu/takenote/5-film-scoring-concepts-to-know-for-your-first-movie-score/) (read in part), [Yuki Hayashi, Japanese](https://cinema.u-cs.jp/interview/aiff2024_miburo_hayashi/) (read).
- [Lang and West, 1920](https://archive.org/details/musicalaccompani00lang) (read): 2a to 2c, Part II, 5: showing off, sameness, full force once, flashbacks. [Wickes, 1916](https://archive.org/details/writingpopularso00wick) (read): V, VIII to XV: song words. [Rimsky-Korsakov](https://www.gutenberg.org/ebooks/33900) (read): V, thick layers over a voice. [MIT 21M.380](https://ocw.mit.edu/courses/21m-380-music-and-technology-recording-techniques-and-audio-production-fall-2016/) (read): 10, 16: mud, pumping. [Open Music Theory v2](https://viva.pressbooks.pub/openmusictheory/) (chapters read): home chord, sections.
- The tests without ears and the order of repair are [ours].
