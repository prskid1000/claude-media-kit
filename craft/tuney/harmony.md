---
id: tuney/harmony
roles: tuney
formats: song, film, series, anime, reel
steps: make, sound
when: You choose the chords or the key of a song or cue, or a piece sounds like every other one.
gist: Choose where home is and when the listener gets there; the chord loop follows from that, and from nothing else.
words: chords, chord progression, key, major, minor, tonic, loop, cadence, modal, sad chords, heroic, nostalgia, modulation, bridge, harmony, ABC
see: tuney/harmony-recipes, tuney/song-form, tuney/song-writing, tuney/themes, tuney/flow
---
## Why
A chord row by itself says little. What the listener feels is distance from the home chord: at rest, on the way, or denied. Left alone the model takes C major and the commonest loop; both scores we have on disk are in C.
## Decide
### Home as story
| The person is | Home chord |
|---|---|
| sure, settled | plain, at the start of the phrase and on a strong beat |
| lonely, exposed | there, but weak: other bass note, weak beat, soon left |
| on the way to a decision | held back through verse and lead-in, first heard in the chorus |
| never at peace | never played; the ear only guesses it |
The third is the strongest tool for a song that must change something in a story.
### Loops and what they carry
| Loop | Colour |
|---|---|
| I vi IV V | ballad of the 1950s and 60s: a period sign |
| I V vi IV, or begun at vi | home wavers between major and minor: hope with a sore spot; very worn |
| IV V vi I | never quite lands; common since about 2010 |
| IV, iv, I | longing for what is gone; common in old film music |
| i, bVII, bVI, V | bass goes down step by step: lament |
| bVI, bVII, I | arrival of the hero, level completed: a cliche, so use it once or as a joke |
| i, IV | minor that dances (funk, disco) |
| bVII, IV, I | rock, open road |
- Begin the same loop on another chord, or replace one chord: it stays known and stops being the default.
- A verse may stand on one or two chords; let the chorus change chords more often, or the reverse. Sameness in both is the dull case.
## Do
- Bridge: leave the home chord out and stop on V, so that the return is wanted.
- New key: turn towards the V of the new key. Quick ways are a shared note, a shared chord, or the motif bent into the new key with no chords at all. The last is the simplest and suits a score.
- New key at a join: the old theme sounds on over it = the scene moves away from its height; the coming theme is heard before it = moves towards it. Way: the V of the new key, or its relative minor or IV. In a hurry: one diminished seventh chord opens any door; once in a film.
- No home for a dream or unease: chords that rise by whole tones or by equal thirds, or C and Em in turn (two shared notes: it hovers). Short; the ear tires.
- For small cues hold one chord and move one voice.
- Score of a longer film: stay in a family of related keys (flow), but do not sit in one key all the time; Lang and West warn of the tiredness.
## Avoid
- Sad = minor, happy = major as a rule. A slow major with a weak home can hurt more.
- A key lifted by a step for the last chorus because nothing else was left to add [ours].
- Endless creeping by half steps: it never means anything.
## Example
She practises saying no. Verse in E minor over C, D, C, D: E is never played under her. Lead-in stops on D. Chorus "Not this Sunday": G major at last, on the word "not". Last line of the film: the C, D again, without G.
## With our tools
- `media.py song score` gives the ABC: chords stand in quotes, `K:` is the key. Change them by hand, then `song make --abc`. Allowed chords, modes, ends of phrases, rows in real chord names: harmony-recipes.
- Write the chord list and the bar where home arrives into the brief.
## Checks
- Can you say in one sentence where home is heard first, and why there?
- Is the loop chosen, or is it what the model gave?
- Did somebody listen to the change by hand? If not, say so.
## Sources
- [Open Music Theory v2](https://viva.pressbooks.pub/openmusictheory/) (chapters read): the unit on pop harmony, blues to modal schemas; Fragile, absent and emergent tonics; AABA form (bridge). CC BY-SA 4.0. [Musical Accompaniment of Moving Pictures, Lang and West, 1920](https://archive.org/details/musicalaccompani00lang): 2c and 2d (read), key, theme over the join. Open Music Theory, collections and equal divisions (read): rows without home.
- The four persons in the first table are our reading of the chapter [ours].
