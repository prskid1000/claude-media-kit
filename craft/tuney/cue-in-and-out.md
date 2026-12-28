---
id: tuney/cue-in-and-out
roles: tuney, cutty, soundy
formats: film, series, anime
steps: edit, sound
when: Music jumps in, ends clumsily, or announces what comes.
gist: Hide the entry behind a sound or a thought, and decide each exit: hard on an event, or a long tail that nobody notices.
words: music start, music end, fade in, fade out, hard out, tail out, sneaky entry, stinger, cue ending, button, abrupt music, cut music
see: tuney/spotting, soundy/sound-bridges, tuney/flow
---
## Why
The entry shifts the viewer's attention; the way out decides what is left. A tail lets music go unheard and keeps the viewer inside; a hard end points at an event (McMahon).
## Do
### Entries
- **Under a sound**: begins below a train, a tap, applause, and is there when it ends.
- **On a thought**: after the look, not with it.
- **One note first**: a single held tone, the rest later. Very soft, not half loud.
- **On a hit**: only when the scene really breaks.
- **From the scene**: radio or hum grows into score.
### Exits
- **Tail**: last chord lies down under the bed; let it reach into the next shot.
- **Hard**: stops on an act; leave the next second to the place.
- **Both**: accent, and one voice hangs over.
- **Early**: goes before the line that counts, so the line stands bare.
- **Unfinished**: open chord for an open question. A neat final chord claims that all is solved (Joseph).
## Avoid
- Straight fade-out over three seconds as a habit. End of the file as end of the cue.
- Cymbal swell into each entry. Entry on the first frame of the scene.
## Example
She reads the exam list. No music as she finds the name. She tells nobody, buys bananas. The cue enters below the coins on the counter, one clarinet. Ends open when the seller asks "Good day?" and she says "Normal."
## With our tools
- `in`, `out` in `sounds`; for a hard end `seconds` at a bar line and `"out": 0.05`, plus the echo tail from `audio through --what hall` as a second entry.
- `beats.py find` gives bar lines; `beats.py fit` keeps start and end and takes bars out of the middle.
- Choose takes with a real ending; a model often just runs on.
## Checks
- Can you say in which second the viewer first notices the music? Is that intended?
- Does each exit have one of the five forms, named?
- After a hard end: is the place heard?
## Sources
- [Film Scoring Concepts, Sean McMahon, Berklee Online](https://online.berklee.edu/takenote/5-film-scoring-concepts-to-know-for-your-first-movie-score/) (read in part): hard, tail, combined. [How to Prepare for a Spotting Session, Ken Joseph](https://kenjosephmusic.com/how-to-prepare-for-a-spotting-session/) (read): delayed entries, early endings, false completeness. [Musical Accompaniment of Moving Pictures, Lang and West, 1920](https://archive.org/details/musicalaccompani00lang) (read), 2d (in part), 5: joining, silence. [Principles of Orchestration, Rimsky-Korsakov](https://www.gutenberg.org/ebooks/33900) (read), IV: a new group enters softly under the one that grows; start very soft or clear, not at half strength. Entry under a sound or on a thought is [ours].
