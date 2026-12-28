# Wishes for the kit: reels, trailers, adverts
Checked against the code on 28 Dec 2026. Struck, because it exists: seam pictures (`look.py seams`; with `--cuts` it also shows the joins of a loop played three times), several views in one take (`cuts`), judging the whole (`film.py verdict`). None of the following is built.

1. **Frame stands while someone speaks** in `film.py shape`. Value: high.
   - Does: `cutting.follow` moves `center` whenever the person shifts by more than 0.12, also in a line. New: inside each line's time one fixed value (median over the line), with a note: "s03: frame held for the line; the speaker leaves it at 4.2 s: split or replace". Counts clips with two people; over a third gives "make own upright shots" [threshold ours].
   - Refuses: nothing; it notes.
   - Test: a take with a walking speaker: no change of `center` between start and end of the line; a take without a line gives the old result.
2. **Upright look with the box**: `look.py upright <film.mp4>`. Value: high.
   - Does: first, middle and last frame of every shot (joins from its .cut.json) with `words.SAFE` drawn on them, one sheet; faces found with `look.faces`.
   - FLAG: middle of the largest face outside the box; a face under the caption band in a shot with words; no face where the shot file names a character. Drawn faces: "not judged".
   - Refuses: a wide film; a film without noted cuts, unless `--cuts`.
   - Test: a still with the face at half height passes, moved to 90% it is flagged, a drawn one is reported as not judged.
3. **Level points on one sound** in edit.json. Value: high (sound and music want the same: build once).
   - Does: `"level": [[3.0, 0], [3.1, -60], [4.4, -60], [4.5, 0]]`, seconds in the film, dB added, straight ramps, beside `duck`. For the stop of a trailer without laying parts by hand.
   - Refuses: times that do not rise, points outside the sound, above +12 dB.
   - Test: a tone of 6 s is below -50 dB in the gap and unchanged around it; with `duck` both act; the music track of `film.py deliver` has the same gap.
4. **List of shot lengths**: `cutting.py lengths <project> [<name>]`. Value: middle.
   - Does: each clip and inner cut with start, seconds, share; median, longest and where it stands, longest to shortest, cuts a second overall and in the first 5 s; for a trailer the seconds of the title as share of the whole.
   - FLAG: five or more shots and the longest under 1.5 times the median. No advice on rate: 0.13 to 0.82 cuts a second all succeeded in a study.
   - Test: five clips of 3 s flag; 5, 2, 2, 1, 7 do not; an inner cut in a take counts.
5. **First second**: `look.py first <file>`. Value: middle.
   - Does: frame one at 360 px height beside those at 0.5, 1 and 2 s; when the first sound over -40 dB begins; how much moves in the first 12 frames.
   - FLAG: black or plain frame one, silence over 0.3 s, no motion for 0.5 s ("on purpose?"). Thresholds ours. It cannot judge the question the picture asks.
   - Test: a clip with a fade in of 0.5 s flags, a running clip does not.
6. **Loop figures**: `look.py loop <file>`. Value: low, since `seams` on the tripled file shows the join.
   - Does: likeness of last and first frame in dB, doubled frame, step of loudness over the last and first 0.1 s.
   - FLAG: under 23 dB, same frame twice, step over 6 dB.
   - Test: a perfect cycle passes; one frame doubled or a tone cut off flags.
7. **Teaser by parts**: `series.py teaser` takes shots in film order until the time is full. Value: low.
   - Does: `--parts`: writes empty places by the shares of reels/trailer-timeline, with the candidate shots listed for each; the editor fills them.
   - Refuses: a shot marked `spoiler`.
   - Test: 30 s gives six parts that add up to 30.
