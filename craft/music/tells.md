---
id: music/tells
roles: music, critic, producer, sound
formats: song, film, series, anime, reel
steps: review, release
when: Music or a song must not be recognised as generated.
gist: Listeners judge by the voice, by words, by sameness and technical noise; give one person's breath, one odd detail and a form that changes.
words: AI music, generated song, Suno sound, artificial, detect, generic, too perfect, metallic, robotic singer, phasing, real or AI
see: music/song-writing, music/song-production, sound/tells, music/faults
---
## Why
### What the evidence says
- In a blind test with Suno songs listeners were right in 53% of random pairs (chance) but in 66% when both songs were alike, and in 75% of those with lyrics. So beside a real song of the same kind, which is the owner's test, ours is easier to find out.
- They spoke mostly about the voice and technical matters: singer who never breathes, odd pronunciation, strange noise on the voice, wrong voice level, too much repetition, generic, "too perfect".
- Our model is not Suno. Treat its likeness to real recordings as unknown.
## Do
### Tells and answers
| Tell | Answer |
|---|---|
| Voice without breath or with smeared consonants | shorter lines, rests in the score, other take, breath kept |
| Same strength in each line | sections with different range; let the second verse be nearly spoken |
| Words that fit any song | exact things, one person's word |
| Chorus copied without change | one word, one part, one harmony different |
| Everything arrives at bar 9, 17, 25 | a short or long bar in the score, an early voice |
| Watery top, swirling cymbals | fewer cymbals, brushes, darker top, layer a clean real or synthetic percussion |
| Default key and loop, all on the beat | home chord by decision, some notes early (harmony, song-form) |
| Raga as a scale, a band under a lone folk song | raga-and-tala, bengal-songs |
| No real beginning or end | write them in the score |
| Score with constant swell | few parts, gaps, hard end |
| Style mix that never was | one place, one time, one band size |
## By format
### In a film
Score is met with less attention than a song. Small, dry, few instruments, under place sound: least risk. Large orchestra alone at the front: greatest.
## With our tools
### What our tools probably cannot do yet
A leading voice in close hearing for three minutes; a choir with words; classical solo instruments under a silent picture; ragas with right ornaments. Say this to the producer before such a scene is planned.
`audio stems --what voice` and look at the pauses: is there breath? Whisper for words. Automatic judges of "AI or not" are not installed; a machine may find traces that people do not hear.
## Checks
- Blind: ours among four released pieces of the same kind. Was it done, by whom?
- Is there a breath before long lines?
- Does no eight-bar block return unchanged more than twice? [ours]
## Sources
- [Echoes of Humanity, NeurIPS 2025 Creative AI](https://arxiv.org/pdf/2509.25601) (read in part): test, comments. Musicians of over 10 years did better. Table answers are [ours], supported for chords and early notes by [Open Music Theory v2](https://viva.pressbooks.pub/openmusictheory/) (chapters read).
