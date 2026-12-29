---
id: tuney/harmony-recipes
roles: tuney
formats: song, film, series, anime, reel
steps: make, sound
when: You know the feeling and the turn of a scene or song and need actual chords to write into the ABC.
gist: Pick the row by its movement: does it come home, circle, sink or open; then change one chord at the story's turn and leave the rest.
words: chord recipes, chords for a feeling, nostalgia, lament, hope, wonder, fear, mode, lydian, dorian, phrygian, borrowed chord, cadence, half cadence, key change, ABC chords
see: tuney/harmony, tuney/second-voice, tuney/melody, tuney/themes, tuney/scene-recipes, tuney/raga-table
---
## Decide
All in C or C minor; move the whole row to your key. Bars: one chord each, unless the scene is quick.
### Rows by feeling
| Wanted | Chords | How it moves |
|---|---|---|
| innocent, old dance hall | C Am F G, or Dm for F | full circle, always home |
| hope with a sore spot | Am F C G | home never quite sure |
| restless, modern | F G Am C; darker pull with E for G | keeps stepping past home |
| longing for what is gone | F Fm C | one note sinks a half step: a, a flat, g |
| story opens | C Em F | soft lift |
| sweet that turns sore | C E F Fm | strong chord E promises Am, gets F |
| grief that walks | Cm Bb Ab G; Gm for G is darker | bass goes down four steps |
| driven, no rest | Cm Fm Bb Eb | falls in fifths, minor slides to its major |
| fate, no goal | Cm Bb Ab Bb | circles |
| arrival, victory | Ab Bb C | two steps up into a major home |
| road, swagger | C Bb F, or Bb F C | no leading note, easy |
| cool, walking minor | Cm F | bright chord in a dark key |
| floating, wide | C D over a held C | raised fourth |
| uncanny | C Ebm or C Abm | no note in common [effect ours] |
| wonder, a door opens | C E, C Ab, C A or C Eb | one note stays, the rest changes [effect ours] |
### Brightness of modes, light to dark
Lydian (F sharp), major, mixolydian (B flat), dorian (minor with A natural), minor, phrygian (minor with D flat), locrian (no stable home; avoid). One step down this list is a small cloud; three steps is a changed world. Hold the home note as a drone and stress the one odd note: that is enough to make the mode heard.
### Ends of phrases are punctuation
| Mark | Chords | Use |
|---|---|---|
| question | stop on G | end of verse line 2, before the chorus |
| comma | G to C, but C with another bass or top note | the story goes on |
| full stop | G to C, tune ends on c, C in the bass | once or twice in a song |
| refusal | G to Am, or G to F | "not yet"; then try the ending again |
| light at the end | minor piece, last chord major | relief, a little old-fashioned |
## Do
1. Give each phrase a path: home, away, tension, home. Most dull rows lack the "away".
2. Borrow from the minor of the same home (Fm, Ab, Bb, Eb) for the bar where a shadow falls. Keep the shadow until the G chord; then come out.
3. Major phrase, same tune, minor end: the largest turn for the least effort. Keep it for the turn of the story.
4. Same bass, new chords above, for a scene that repeats while people change.
5. Change speed of chords before you change the chords: twice as fast before an arrival.
6. Extended open road: Ab Eb Bb F C is four steps of F to C in a row; good for a long lift.
## Avoid
- Three borrowed chords in a phrase: none is heard as a shadow.
- "Uncanny" pairs in a warm scene: they read as fantasy at once.
- Raga songs: use a drone (raga-table).
## Example
A son sells his mother's flat. Bars 1 to 4 he jokes with the buyer: C Am F G. Bar 5 the buyer lifts her cup: F Fm, bar 7 C with e in the bass, bar 8 stops on G. No home until he keeps the cup: bar 16, C, plain.
Tune over the shadow, bars of 16 sixteenths: `"F"A4c4"Fm"_A4c4|"C"G8E8|"F"A4c4"Fm"_A4d4|"C"c16|`
## With our tools
- Write chords in quotes before the note where they begin; a half bar can carry its own. Usable kinds: major, m, dim, aug, 7, maj7, m7, dim7, m7b5, sus4, sus2, 6, m6, 7sus4, m(maj7). Then `media.py song make --abc`.
- An inverted chord cannot be ordered by symbol: write the low note in `V: Ins`, or name it in the style text. Not tested.
- Ask for two scores that differ in one chord and let the owner choose.
## Checks
- Which bar carries the turn, and which one chord makes it?
- Is there one full stop too many?
- Did the take keep the chord? We cannot hear it: owner's ear.
## Sources
- [Open Music Theory v2](https://viva.pressbooks.pub/openmusictheory/), CC BY-SA 4.0 (chapters read): pop schemas from blues to modal; Introduction to diatonic modes; Modal mixture; Chromatic mediants; Phrase model and cadences; Ground bass.
- Names of feelings are custom, partly from there, partly [ours]; test on a listener.
