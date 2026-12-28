---
id: continuity/seams
roles: continuity, critic, editor
formats: film, series, anime, reel
steps: edit, review
when: A cut film exists and you check how its shots join, with look.py seams
gist: One row for each real cut; read it in four passes, enlarge what is small, and say what a row of stills cannot show.
words: seams, look.py seams, check the cut, joins, last frame first frame, compare shots, real cut, sound jump, row of pictures
see: continuity/flow, continuity/faults, continuity/triage, continuity/cut-kinds, continuity/take-notes
---
## Why
Takes pass one by one and still do not join. Errors live between two shots, and only the finished order says which two.
## Do
1. `look.py seams <film.mp4>` on the NEWEST cut. It writes sheets of 8 rows. In a row: half a second before the cut, last picture, first picture, half a second after. Above: number, second, loudness on both sides.
2. Give each row its kind from the shot table: does time, place, person go on (`cut-kinds`)? Without it you cannot know what must match.
3. Pass 1, middle pair only: the thing the eye is on. Same side, right direction, found at once?
4. Pass 2, outer against inner: is something moving on the left, and does it go on moving on the right? Two alike on both sides: everybody stands still at this cut.
5. Pass 3, down the column: compare row 3 with row 6 when both show the same person. Drift shows there, not in one row: hair, collar, wetness, lamp, rain.
6. Pass 4, the line of numbers: JUMP marks a step over 12 dB. Listen there; also where one room ends and another begins, whatever the number.
7. Against the paper: `after` of the left shot, `before` of the right one. The hand that rose off screen: did anybody see or hear it?
8. Report: row, second, what, class (`triage`), cheapest repair.
## Avoid
- Judging hands, buttons, writing at this size: `look.py zoom <film> --at <s> --part x,y,w,h`.
- "All seams fine" from stills. Speed, rhythm and overlap are not in them.
- An old sheet after a new cut: run it again; the old pictures go.
## Decide
- It says nobody noted the cuts (an older or foreign film): `--cuts 4,7,11.58`, taken from `cutting.py check <project>`.
- Repeated or missing movement suspected: `look.py close --at <s>` on the cut, 8 pictures a second.
- A dissolve or dip: the row shows a mixed picture; compare the takes themselves.
- More than about 20 cuts: first the rows with plus in time, then the rest.
## Example
Row 6: he looks down, hands not in frame. Next picture: her closed fist is already up at her chest; in her last view it lay on the counter. Kind + + -. The lift was planned "unseen". Question: does the viewer ask how it got there? His eyes follow it in the last second, so accepted. With his eyes fixed on her face it would be class 4: an insert, or her sleeve heard moving.
## With our tools
Cuts inside a take (`cuts`) get rows too. No GPU, a few seconds. The faces: `look.py same <film> --to <face.png>`.
## Checks
- Was every row read with its kind, on the newest cut?
- Were the views of one person compared down the sheet?
- Is movement at the doubtful cuts looked at with `close`?
- Is it said that sound and rhythm were not heard, if so?
## Sources
- [ours] the four passes, tried on a film of ours with nine cuts
- Smith, An Attentional Theory of Continuity Editing (2006), https://era.ed.ac.uk/handle/1842/1076: ch. 5.1.1, 5.3: place and moment first; the feeling comes before the found error (read)
- [Feuillette, Le métier de scripte (2004)](https://www.lesscriptesassocies.org/IMG/pdf/me_moire_le_me_tier_de_scripte.pdf), I.1.B: the final order is made in the edit; always the shot before and after (read)
