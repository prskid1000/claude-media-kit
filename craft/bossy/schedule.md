---
id: bossy/schedule
roles: bossy, camy, matchy
formats: film, series, anime, manga, webtoon, song
steps: script, storyboard, make, edit
when: The script is locked and you must turn it into days, or a stage has slipped
gist: Fix the end dates, plan backwards, let stages overlap, and turn what is left into a number per day for each kind of work.
words: schedule, calendar, days, deadline, backwards, breakdown sheet, shooting plan, overlap, daily rate, late, delay, critical path, cover set
see: bossy/breakdown, bossy/peak-first, bossy/budget, bossy/tracking, bossy/lock, bossy/retakes
---
## Do
1. Number the scenes and stop rewriting them. A breakdown of a moving script is wasted.
2. Breakdown: one row per scene, the same for all crews: `bossy/breakdown`.
3. Enter the fixed ends first: final file, mix, lock, voices. Then fill backwards to today.
4. Overlap: when a scene's still is approved, its sound, background and next scene start at once. In the anime manual's sample calendar each stage begins 2 to 5 days after the one before began, not after it ended; backgrounds run while layouts are still checked.
5. Rate: work left / working days left, for each kind of work. Count takes and seconds, not cuts: in the finished film one shot is one take, ordered 1 to 2 s longer than needed. Use what this machine did last time, not what it should do.
6. Plan the looking too. In anime the narrow place is the check by the directors, not the drawing. Takes nobody has seen are not progress.
7. Group by place and light, then by people. Give moving, wet, crowded or many-handed scenes more time.
8. Keep a cover scene: another scene fully prepared, for the day the planned one fails.
9. Leave the last making day empty, for missed shots, and give repairs a stretch of their own (a week in the anime sample).
10. A stage slips: move all later dates the same day and tell everyone. Moving only the next one hides the jam at the end.
11. The order of judging [ours]: stills of the whole scene side by side, then drafts of the whole scene joined, judged only for acting and time; irises, teeth and skin come in the next round. 14 of our 33 remade takes had their fault already in the still.
## Decide
| When time runs out | Do |
|---|---|
| shots of a scene must go | the ones marked "can go" beforehand, never picked in panic |
| still late | whole green scenes, never the peak |
| the edit starts before pictures are ready | decide early which drafts stand in, at true length, and write the day each real take replaces them |
| one kind of work cannot reach its rate | move its start earlier or ask less of it; do not press the check that follows |
## Avoid
- A plan with no buffer.
- One long queue in story order.
- Dates that live only in bossy's head.
## Example
Lock in 12 days, 48 shots, 2 days free: 10 working days, five shots a day seen in their scenes. After day 4 only 14 are done: 34 left in 6 days is almost six a day. Say it that day: two shots of the market scene, marked "can go", are dropped; the rest needs 5.3 a day.
## By format
- Anime: the manual's rule of thumb for a TV episode of 250 to 350 cuts after the storyboard: layout and rough keys 3 weeks, clean keys 3, then in-betweens, colour, backgrounds, compositing, repairs 1 each. It says 13 in total (the parts give 11, the rest is best read as slack). Its sample calendar, with everything overlapping, needs about ten. For us only the proportions count: over half the time goes to layout and keys.
- Manga: rate = pages a day per stage (name, line, tone, letters).
- Song: words, guide voice, takes, mix; the ear needs a night between mix and master.
## With our tools
`film.py plan` gives minutes left from measured tries; `studio.py estimate`; `render.py add` in plan order.
Measured here (Dec 2026): a usual draft take about 1.5 to 2 minutes of machine time; ask `studio.py estimate video.make` again, it changes.
MISSING: dates, a rate per day.
## Checks
- Is there a number per day, and is it one we have reached before?
- Does each scene have one sheet every crew has read?
- Is the cover scene ready to start within ten minutes?
## Sources
- [AJA, Manual for anime production assistants](https://aja.gr.jp/jigyou/ikusei): ch. 5 schedule and rate; sample calendar in the Japanese edition p. 29 (read)
- [Dermer, Short Film Pre-Production](https://openbooks.fitchburgstate.edu/preproduction/): ch. 7 moving shots need more time, 11 breakdown, 12 schedule, stunts first, room for missed shots last (read)
- [The Business of Film, Open University](https://www.open.edu/openlearn/history-the-arts/film/the-business-film/altformat-printable): week 5, cover set, grouping of dear things (read)
- [ours] shots marked "can go", the example, rates for manga and song
