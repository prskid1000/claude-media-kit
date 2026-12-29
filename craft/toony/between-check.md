---
id: toony/between-check
roles: toony, picky, fxy
formats: anime, series, reel, film
steps: make, review
when: Key pictures are passed and clips will be made between them, and again when the clips come back
gist: Look at every cut before the pictures between are made, say what acts and where it is slow, then check line, size, small faces and strength over the whole row.
words: in-between check, douga kensa, douken, inbetween, melting, between pictures, closed lines, morph, clean-up check, spacing, interpolation, first and last picture
see: arty/drawing-director, toony/key-poses, toony/time-sheet, toony/timing, toony/measure, toony/retakes, toony/faults
---
## Why
In a studio every cut passes one desk before the drawings between are given out, with notes on the acting and on how to divide the way. That saves retakes. With us the model draws between, so the notes must be in the prompt and in the two pictures.
## Do
### Before the clip
1. Key pictures side by side, first and last: what moves, what stands? Count fingers, buttons, strands, things in both. A number that differs will melt.
2. Mend first: soft or melted hand, open outline, missing strand, a thing without edge. Never hope that the clip repairs it.
3. Write the acting in one line and the way in time: "lids first, head follows, slow into the last third".
4. The two pictures differ enough: shoulders, head and cloth have moved too, not the hand alone; else only the hand will live [not tried as a rule for all clips].
5. Picture larger than the frame where the camera travels: no shoulder or sleeve cut off at the edge of the move.
6. Clothes by list, cut by cut: tear, dirt, wet hem, bandage side.
### After the clip
7. `look.py close` at the largest movement, 8 pictures: count again.
8. Are the last pictures the passed key, not a softer cousin?
9. Lines: closed, one weight; colour does not run out.
10. Small faces far off: eyes, mouth and feeling still there. People search for faces.
11. The row of cuts: does one exaggerate where its neighbour is flat? Bring both to the scene's strength.
## Avoid
- Fussing over one middle picture that nobody sees at speed, while the row differs.
- More pictures between as a cure for a weak key.
- Smooth all through: held drawings and uneven steps are the manner (`toony/timing`).
## Decide
- Small fault in line or colour: repair at this desk. Wrong movement: back to its maker with second and cure.
- Melts twice at the same spot: split it, two clips with a key between them, or cut away before the grip.
- Pictures between look like another hand: the keys go to the drawing director.
## Example
Girl takes off her sandal. First key five toes, last key four and a shadow. Mended before the clip. Note: "weight goes to the left leg first, hand arrives late, strap gives with a jerk at 0.9 s". Clip: strap doubles for three pictures at 0.8: cut away on the jerk to her face, the slap of the sandal heard.
## With our tools
Start and end picture: `film.py pick .. first|last`; `look.py close`, `look.py motion`, `look.py strokes`; one place mended through the clip with `media.py video edit`. We see frames, not the movement: a person watches at full speed.
## Checks
- Same count in first and last picture?
- Was each cut looked at before the clip was ordered?
- Are far faces still faces?
- Is the strength of drawing equal over the row?
## Sources
- [Production I.G, checking of in-betweens, Japanese](https://www.production-ig.co.jp/works/momo-letter/special/in-between.html) (read): notes and samples before the work is given out, fewer retakes
- [Film "Children Who Chase Lost Voices", the checkers, Japanese](https://www.cwfilms.jp/hoshi-o-kodomo/special_21.php) (read): closed lines, spare edge, small faces, equal strength, dirt and tears by reference, repair or return
- [Production notes, note.com, Japanese](https://note.com/tonchikiman_000/n/n06945d79870f) (read): melted keys and missing spacing mended first
- [ours] counting first and last, acting line for the model
