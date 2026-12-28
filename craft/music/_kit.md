# Wishes of the role music for the kit
Checked against the code and help texts on 28 Dec 2026. `look.py seams` and `film.py verdict` exist. Of these seven none does. Best value first.

1. **Cycles that are not four. Value: high.** `beats.py find|fit|snap --meter 3|4|6|7|10`, or read `M:` from the score beside the song as `Q:` is read now.
   Now: every fourth beat is taken for a bar; a waltz, Dadra, Rupak, Jhaptaal is cut inside the cycle and nobody is told.
   Does: finds the first beat among that many; `fit` removes or repeats whole cycles only.
   Refuses: `fit` to a length that needs a part of a cycle; says which lengths are near. No score, no `--meter`: prints "bars guessed in four".
   Test: clicks with a low first beat in 3 and in 7, once with a pick-up: bars right within 0.05 s; count of beats after `fit` divisible by the meter; songs in four as before.

2. **A level line inside one sound. Value: high** (sound and reels want it too; one is enough). In `sounds`: `"line": [[0, 0], [6.5, -8], [9, 0]]`, second of the film part and dB, straight between points.
   Now: slow moves under speech, a softening suspense cue and a stop need two or three overlapping entries.
   Refuses: times out of order or beyond the sound; a rise over 6 dB in 0.2 s only as a note.
   Test: a steady tone with a line to -12: measured level at five points within 0.5 dB; old edits build the same.

3. **Song on paper before the GPU. Value: high.** `media.py song check --abc F.abc --text @words.txt`. Prints key, tempo, bars and seconds for each section, first bar of the home chord, highest note and its syllable.
   Refuses: words and score with other sections or order; bars that do not add up to the meter; a chord outside the model's list; more syllables than notes in a line.
   Notes: range over a ninth; more than two big leaps in a line; C major with the same four chords all through; equal places in two verses more than 2 syllables apart (Devanagari and Bengali by vowel signs); a line ending in p, t, k before a held note; no rest in 4 bars.
   Test: a score with one of each fault gives exactly these lines; our scores on disk are read without error. It cannot judge stress or beauty.

4. **Cues that stay with their picture. Value: middle.** `"on": ["s03", 1.2]` in a sound in place of `at`: second in that take, worked out when the film is cut.
   Refuses: a shot that is not in the cut, or used twice without a number; both `on` and `at`.
   Test: lengthen clip 1 by 2 s: the sound starts 2 s later, at the same picture; edits with `at` build the same.

5. **Cue report. Value: middle.** `cutting.py cues <project> [<name>]`: for sounds with part music: in, out, length; share of the film, longest gap, number of pieces; tempo and key of neighbours. With `"hits": [12.4]` in a sound: distance to the nearest beat.
   Notes: over half of entries or ends within 2 frames of a cut; neighbours closer than 2 s whose tempi are not equal, half or double within 3%; the same piece from the same second twice; one block over the whole film. Refuses nothing.
   Test: a made-up edit with each fault gives each note; a film without music prints "no music: by decision?".

6. **Does the chorus rise? Value: middle.** `look.py sections <song>` with the `.abc` beside it: loudness, share below 150 Hz and above 5 kHz for each section.
   Notes: chorus not 1 LU louder than the verse before; all sections within 1 LU; length more than 5% off the score (then it does not trust its borders and says so).
   Test: a tone with steps 0, 3, 0 dB is read within 0.3.

7. **Mono line in `look.py check` for songs and films. Value: middle.** Loudness of both channels added against stereo, whole and worst 3 s. Note over 3 dB lost: "parts vanish on a phone speaker".
   Test: equal channels lose nothing; one channel turned round is noted.

Limits (1 LU, 3 dB, 2 frames, 3%) are ours: change them after the first ten real songs.
