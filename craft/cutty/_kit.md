# Kit wishes of cutty
Checked against `cutting.py`, `film.py`, `look.py`, `beats.py` on 28 Dec 2026. Built since and struck: seam pictures (`look.py seams`), verdict (`film.py verdict`), `cuts` inside a take, prompt leaks. Limits marked [ours] need tuning on passed films.

1. **Warnings of `cutting.py check`.** HIGH, small.
Does: prints "s04: late 0.6 asked, 0.25 there" (today `build()` shortens `early` and `late` in silence); FLAG when picture and all sounds change on one frame inside one place, unless `note` begins with "hard"; FLAG at four lengths alike within 10%; lists the `cuts` inside takes with the clip lengths.
Refuses: nothing, only says.
Test: take of 5 s, `to` 4.8, `late` 0.6: the line comes; a bed under the join: the second FLAG goes; lengths 5, 5, 5, 5: third FLAG; 5, 3, 5, 5: none.

2. **One matching shot for each place.** HIGH.
Does: `"match_to": {"place/kitchen": "s02", "place/street": "s07"}` beside today's single name; the place comes from the shot file's `assets`. `cutting.py colours <project> [<name>]` prints for each clip dark, middle, light, both colour axes and the brightness of the largest face, and the difference to its hero.
Refuses: a hero that is no clip of that place. FLAG: face or middle more than 8 of 100 off [ours]; a change at the limit of `matched()`: "too far, make it again"; a place without hero is named and stays as it is.
Test: one dark, one bright place: clips move only toward their own hero; the old single name gives the same file as before; no face: it says so.

3. **Move a picture cut, the sound stands.** HIGH for talk.
Does: `cutting.py roll <project> [<name>] s03 +0.4`: `to` of s03 and `from` of the next move together (times each speed), `early` or `late` against it. Writes a new name, shows old and new join.
Refuses: not enough seconds in a take; a word inside the piece that would be heard twice; a clip shorter than its soft changes.
Test: film length and sound the same within one frame; +0.4 then -0.4 gives the first numbers again.

4. **See one part quickly.** MIDDLE.
Does: `film.py cut <project> [<name>] --part s03-s06`: these clips with their sounds, half size, to `out/preview/`; no version number.
Refuses: unknown shot, end before start; `film.py deliver` and `verdict` never take a preview.
Test: length is the sum of the clips; a sound begun earlier starts at its right second; deliver still finds the last full cut.

5. **Own fade for a clip's sound.** MIDDLE.
Does: clip words `"sound_in"`, `"sound_out"` in seconds; today 0.04 s at each hard cut. The fade lies in the seconds of `early` and `late`, so it runs over the cut.
Refuses: longer than the sound that is there.
Test: even tone, `sound_out` 0.4: level falls over 0.4 s; without the word the file is as before.

6. **All readings of one line in a row.** MIDDLE.
Does: `film.py readings <project> L3`: every recording and take that speaks the line, trimmed with 0.5 s around, equal loudness, numbered; one file and a list with take and second.
Refuses: unknown line; names takes without speech there.
Test: three recordings give three parts in order; the originals untouched.

7. **A clip tied to song time.** MIDDLE for songs.
Does: clip word `"sync": 12.4` (second of the song where the take's sound begins); `beats.py snap` then moves `from` too, so sung lips stay right.
Refuses: `speed` other than 1; a take that does not reach.
Test: snap by +0.2: picture and song still agree within one frame.

8. **Sharpness and grain per clip.** LOW. `cutting.py colours` adds both; FLAG at one clip far off its neighbours. Test: one blurred copy flags.

9. **Blind test.** LOW. Mixes named files of ours with real clips, equal size and loudness, tags off, key kept apart. Refuses fewer than 3 of each. Test: the key fits the order.

10. **Takes of one shot side by side.** HIGH, small. (`cutty/choose-or-stop`)
Does: `film.py choose <project> <shot>`: prints the shot's questions, then one picture: a row for each take, a column for the same second, only `from` to `from`+`seconds`; names replaced by letters, order by chance, key in a file. Also for stills. Twins: two takes whose used part differs by less than about 45 dB PSNR [ours, tune it]: "B and D are nearly one take: the still decides, a new seed will not help".
Then `--best B --over D --why "<second, what>"`, kept in the shot; `pick` stays as it is and stays with another judge.
Refuses: a shot without questions; a reason without a second.
Test: six takes of `s06a` of test-tea-stall: v6, v7, v8 are named as twins (49 to 61 dB), v5 (39 to 40), v3 and v1 (18 to 21) not. The hand of v6 has a patch that v7 has not: twins still need a look at hands and faces.

11. **The queue asks what kind of fault it was.** HIGH.
Does: `film.py shoot --why` begins with `luck:`, `content:` or `place:`. `place:` (position, side, count, who holds what) with the same prompt, still and end: refused after one no; the same question answered no twice: refused with the ladder.
Refuses: a new draft while a passed take exists, unless `--why` names what the scene lacks.
Test: two takes with no at question 2: third is refused; a new still: accepted.
