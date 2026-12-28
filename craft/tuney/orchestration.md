---
id: tuney/orchestration
roles: tuney, soundy
formats: film, series, anime, song
steps: make, sound
when: You name the instruments of a cue or song, or a piece sounds thick, grey or loud without effect.
gist: One tune in front, one support behind, in another colour and register; hold one colour back for the moment that needs it.
words: instruments, arrangement, orchestra, strings, woodwind, brass, percussion, crescendo, thick, muddy, colour, timbre, solo, doubling, register, layers
see: tuney/instrument-colours, tuney/size-and-sync, tuney/song-production, tuney/under-dialogue, tuney/themes
---
## Why
Rimsky-Korsakov: scoring is part of the idea, not paint on it. We cannot write parts for forty players, but we can order who plays, how many, how high, and who is silent.
## Do
- **Put the tune where it is heard**: on top it needs no help, at the bottom little, in the middle it needs another colour or less around it.
- **Make support different** in kind of sound and in movement. Same colour and same rhythm melt together.
- **Solo for the private, mixed for the public.** Doubling a tune gives weight and takes away the person.
- **Spread**: wide gaps low, close in the middle. Two low instruments moving at once are mud.
- **Rise**: strings, then winds, then brass, percussion last; fall in the reverse order. A new group enters softly while the earlier one already grows. Range and speed of notes grow too, not loudness alone.
- **Save one colour** for the whole film or song, and spend it once.
- **Join sections** with one note held by both groups, or let a new colour come on the last note.
- **Bring an idea back** in another octave, key, width or group. Never the same way.
- **Echo**: weaker, but of a related colour.
## Decide
| Wanted | Often used | Watch |
|---|---|---|
| neutral, long under a scene | strings, few | soon a carpet |
| suspicion, a thought unsaid | clarinet alone, low | cartoon spy |
| grief | oboe or clarinet alone | the default of every sad film |
| calls, power, gloom | brass | tender phrases turn sickly in it |
| poetry, evening | horn, soft | |
| distance | brass with mutes, soft | loud it crackles |
| danger | low roll, tremble | tires the ear soon |
The table is custom of about 1900 to 1920, not nature. Registers, balance and Indian instruments: instrument-colours. Take the colour from the story first (themes); use the table to know what a listener expects, then decide to meet it or not.
- The full band is tiring and works for a short time. A group that rested for a while sounds new.
## Avoid
- All playing from start to end. A start or an end at middling loudness: enter very soft or very clear.
- Naming twelve instruments in the prompt: the model blurs them. Three or four named parts, each with its task [ours, to be tested].
## Example
Night watchman's round, 70 s. Bass clarinet, four notes. Second round: the same, viola holds one note above. He finds the child's shoe: clarinet stops, viola alone. Outside: horn takes the four notes, first and only horn in the film.
## With our tools
- Style text: count, instrument, task. "Solo bass clarinet, low, plays the tune; one viola holds long notes; nothing else."
- Less from one take: `audio stems --what all`, `mix --gains`; a stem brought in late is a new group entering.
- Stems part only voice, drums, bass and other: strings from winds cannot be separated.
## Checks
- Can you name the one part that leads, at each moment?
- Which colour is heard only once?
- Does the rise come from more players, or only from the fader?
## Sources
- [Principles of Orchestration, Rimsky-Korsakov](https://www.gutenberg.org/ebooks/33900) (read): preface, II Melody, IV Composition of the orchestra.
- [Open Music Theory v2](https://viva.pressbooks.pub/openmusictheory/) (read): Core principles of orchestration, Subtle color changes. CC BY-SA 4.0. [Lang and West, 1920](https://archive.org/details/musicalaccompani00lang) (read): 4 Tone colors.
- The "Watch" column is [ours].
