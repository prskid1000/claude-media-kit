# animator: wishes for the kit (checked against the scripts on 28 Dec 2026)
There already, struck from the list: end picture and `cuts` in shot files, `look.py seams`, `film.py verdict`, reason for a move in the shot file. Mixed holds in one clip work today by writing a picture several times in `anime.py cycle` (tested).

1. **Time sheet that becomes a clip. HIGH.** `anime.py sheet FILE.json [--out F]`: columns from back to front, each a list of `[first frame, picture]` that holds until the next entry; optional voice with offset. Mouth, blink, hold, ones and threes in one clip.
   Refuses: missing file, different sizes, frames that do not rise, frame beyond the length. Prints number of drawings, longest hold, entries starting on the same frame.
   Test: 48 frames, A at 1, B at 25, A at 31; read frames 24, 25, 30, 31.
   Why: `cycle` handles one column only, counts in repeated names, and its first picture cannot return.
   Small step before it: let `cycle` accept the first picture again when another stands between. Test: `A B A C` gives four holds; `A A` alone is still refused.
2. **Blinks where the thought changes. HIGH.** `anime.py talk|blink ... --at-blink 1.2,3.4` (`--at` belongs to the voice). Today chance places them, 2 to 5 s apart.
   Refuses: times outside the clip, closer than 6 frames, inside an open mouth in `talk` (says so).
   Test: the closed eyes stand exactly there and nowhere else.
3. **Rest, move, rest. HIGH.** `cutting.py`, `move` with `from`/`to`, clips and layers: `start` and `stop` in seconds; still before and after, eased between.
   Refuses: stop before start, beyond the clip. FLAG: a move in a cut where somebody speaks (the owner: the camera stands).
   Test: neighbouring frames are equal before `start` and after `stop`.
4. **Endless motion found by number. MIDDLE.** `look.py motion CLIP|FILM [--cuts ...]`: takes camera motion out; per cut the share of changing frames and the longest true hold.
   FLAG: no hold of 6 frames in a drawn cut; the same pattern in three neighbours. No HARD. Limits are ours: set them on real anime first.
   Test: a still 0 percent, `cycle --hold 3` about a third, a drifting take nearly all.
5. **Ground speed from the step. MIDDLE.** `cutting.py`, layer field `slide`: pixels per frame, endless by repeating a seamless strip.
   Refuses: strip narrower than the frame. FLAG: a nearer layer slower than a farther one.
   Test: a mark moves N pixels a frame, no empty edge after the seam. Today: `move` with `from`/`to` and a wide picture.
6. **Blend and blur for a layer. MIDDLE.** Layer fields `blend` (normal, multiply, screen) and `blur` (S, M, L), so shadow and light can be own layers.
   Refuses: other words. Test: multiply with white changes nothing, screen with black changes nothing.
7. **Route of each cut in the shot file. LOW to MIDDLE.** `"route": "held|talk|loop|layers|full"`; `film.py lint` lists them, refuses other words, FLAGs three neighbours alike and more than a third `full` (the third is ours).
   Test: four `full` in a row give the flag.
8. **Plan of a place. LOW.** Stored once with camera spots and read by each shot. Refuses: a spot that the plan does not have. Test: two shots of one place name the same walls.

Not asked for: a middle picture inside one H3 clip. Nobody has tested whether the model obeys it; two clips that meet in the breakdown work.
