---
id: arty/drawing-director
roles: arty, toony, panely, inky
formats: anime, manga, webtoon, series
steps: make, review
when: You are called as drawing director: the key pictures of a scene or the panels of a chapter exist and must look like one hand
gist: Lay all pictures of one person in a row beside the sheet, agree sizes first, then correct only the part that is wrong and keep the acting of the first drawing.
words: drawing director, sakkan, sakuga kantoku, corrections, off model, same hand, likeness, unify drawings, chief drawing director, corrected layer
see: toony/between-check, toony/eyes, toony/face-feelings, toony/retakes, arty/face-hands, arty/sequence-stills, panely/consistency, inky/line-weight, inky/skin-drift, picky/anime-judge
---
## Why
Every drawn film has one person who did not draw the cuts and makes them one hand. The episode's director answers for what is told, he for how it is drawn. With us each picture was passed alone; in one work the page had two line manners.
## Do
You are a fresh arty, who made none of these. Once per scene before `film.py pick`, once per chapter before tones.
1. Keep the two questions apart. Wrong intention, pose or place: back to toony or panely, no correction.
2. FIRST PASS, room: perspective, place in the picture, who is taller. Heads to a body are fixed in a number before the first repair.
3. SECOND PASS, likeness. All pictures of one person in a row, the sheet first, then the whole scene in order. Mark: place and shape of eyes; outline of hair and face; hands; clothes and things; line; shade manner (hard or soft, how many steps).
4. Each picture gets one word: LEAVE, PART, AGAIN. The close faces of the peak first.
5. PART: only within a mask, on a new file; the first drawing stays beside it. So much wrong that nothing would be left: AGAIN, whole.
6. What is good in the first drawing stays: the energy, the tilt, the look. Likeness never costs the expression.
7. Lay the row out again. Is it one hand now?
8. Notes: place, fault, cure, kindly and plainly said.
9. Series: a second look with the last episode beside it, as a chief would do over all episodes.
## Avoid
- Correcting clips. Correct the key picture; the clip follows.
- Making all faces equally calm: that is how a cast goes dead.
- Correcting from the last corrected picture. Always from the sheet.
- Passing your own corrections: a `picky` does.
## Decide
- Same fault in three pictures: it is in the sheet. Tell arty, `lib.py impact`.
- Two manners of line or shade in one work: stop, choose one with bossy, before more is drawn.
- Two tries at one picture: AGAIN, with the reason.
- Far small figures: size and outline are enough; the face counts as soon as one can read it.
## Example
Nine keys, a boy and his aunt. Sizes: he reaches her elbow, in number 4 her shoulder: AGAIN, since the room is wrong too. Eyes in 2 and 7 a finger too high: PART. Number 6: nose off the sheet, yet the only one where he lies well: nose repaired, mouth and eyelids untouched. Hair outline lacks one tuft in five: written on the sheet.
## With our tools
`look.py board` for the row, `look.py zoom` for eyes and hands, `look.py strokes` for the line; repair with `media.py image inpaint` and a mask, then `media.py image same-drawn`.
## Checks
- Was the head-to-body number fixed first?
- Do line and shade agree in the whole row?
- Is the acting of each drawing as strong as before?
- Did someone else pass the corrected row?
## Sources
- [Yoyogi Animation, the drawing director, Japanese, a school](https://www.yoani.co.jp/gyokainavi-top/animator/an-works/ad-how-to/) (read): intention and drawing apart, corrected sheet laid over, all again when too much is wrong, chief above the episodes
- [Yoyogi, talk with the staff of a student film, Japanese](https://www.yoani.co.jp/news/sotsuseianime2025-interview-chiefdirector/) (read): sizes agreed first, room before figure, keep what is good, polite notes
- [Credits explained, note.com, Japanese](https://note.com/morikai33/n/n190eb97123a2) (read): who corrects after whom
- [Tombo Studio on manga assistants, Japanese](https://www.tttombo.com/chishiki-manga-asisutanto.html) (read): one chief for backgrounds and finish of all pages
- [ours] the three words, the row, two tries
