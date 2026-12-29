---
id: picky/proofreading
roles: picky, matchy, posty, scripty, panely
formats: all
steps: review, release
when: Words are about to leave the house: titles, captions, credits, letters in the picture, manga pages, posters, descriptions
gist: Confirm each sign as if you had to stamp it, first letters only, then sense only, then the whole spread with its pictures; never your own text.
words: proofreader, proofreading, typo, spelling, wrong name, wrong number, credits check, letters, koetsu, facts in the text, mirrored picture, last look
see: picky/order, posty/credits, posty/type-readability, posty/indian-scripts, panely/bubbles, matchy/records, bossy/lock, righty/final-check
---
## Why
A reader's brain repairs words before he sees the fault; good readers miss most. A proofreader's work is therefore not to look for mistakes but to confirm: this sign may stand here.
## Do
1. Never your own text, and not by one who has read it many times.
2. Take what a viewer sees (the finished frame, the page, the caption file), not the script it came from.
3. PASS ONE, letters: sign by sign, from the picture. Slowest where it is easy: common short words, repeated words, headings, rows of numbers, lists of names, the last line.
4. PASS TWO, sense: names, ages, dates, prices, hours against `facts.jsonl` and the script; credits against the list; the same spelling all through the work.
5. PASS THREE, the spread: words against picture. Does the car she waves at drive toward her or has it passed? Is the crossing painted as in that year? Right hand in the text, left in the drawing? Is a picture mirrored: parting, buttons, clock, letters on a sign?
6. Write each doubt as a question with its place: "s14, 0:52, title: Amma or Ammaa? The credits say Amma."
7. Things that work: fold, link, page number, address, year.
8. After the repair read the whole line again and its neighbours: repairs bring new faults.
## Avoid
- Improving the style. That is another job.
- One quick look over all of it. Two short passes find more than one long.
- Trusting a machine reading that says "same": it repairs too.
## Decide
- Seen by everyone and harmless: mend it. Wrong name, number, dose, price, date: stops the release.
- You do not read the script (Hindi, Bengali, Japanese): compare sign by sign with the passed text, and write "no native reader".
- Dialect or a child's spelling: ask whether it is meant, do not mend.
## Example
Children's page: a rabbit lifts the paw at a crossing; every word right. The van on the road points away from it, so it greets a car that is gone; and the stripes have side lines, as they were painted long ago. Both found by looking at the spread.
## With our tools
`media.py image read FRAME` for the letters that are really there; `media.py video subs-check` for captions; `look.py zoom` on signs; `film.py covered` for lines. Findings: `studio.py fault <project> "<place: question>"`.
## Checks
- Was it read from the finished picture and not from the source?
- Were names and numbers held against a list?
- Were pictures and words read together?
- Does the report say which language nobody could read?
## Sources
- [Talk of three proofreaders, web Bosei (2024), Japanese](https://web-bosei.jp/?p=1628) (read): confirming with a tiny stamp, doubts as questions, easy signs missed, numbers and name lists, mirrored photographs, never one's own text
- [Kodansha, proofreading department, Japanese](https://recruit.kodansha.co.jp/2026/interview/interview_14/) (read): the car, the crossing, folding the supplement by hand, the whole page of a picture magazine
- [ours] the order of passes, holding against facts.jsonl
