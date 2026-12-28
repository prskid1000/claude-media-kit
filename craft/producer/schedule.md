---
id: producer/schedule
roles: producer, director, continuity
formats: film, series, anime, manga, webtoon, song
steps: script, storyboard, make, edit
when: The script is locked and you must turn it into days, or a stage has slipped
gist: Fix the end dates, plan backwards, let stages overlap, and turn what is left into a number per day for each kind of work.
words: schedule, calendar, days, deadline, backwards, breakdown sheet, shooting plan, overlap, daily rate, late, delay, critical path, cover set
see: producer/peak-first, producer/budget, producer/tracking, producer/lock, producer/retakes
---
## Do
1. Number the scenes and stop rewriting them. A breakdown of a moving script is wasted.
2. Breakdown: one sheet per scene, the same for all crews: place, time of day, people, clothes, props, action, speech, sound, effects, special difficulty. Go through the script once per column. The director checks it right after the storyboard.
3. Enter the fixed ends first: final file, mix, lock, voices. Then fill backwards to today.
4. Overlap: when a scene's still is approved, its sound, background and next scene start at once. In the anime manual's sample, backgrounds begin while layouts are still being checked.
5. Rate: shots left / working days left, for each kind of work. Use what this machine did last time, not what it should do.
6. Plan the looking too. In anime the narrow place is the check by the directors, not the drawing. Takes nobody has seen are not progress.
7. Group by place and light, then by people. Give moving, wet, crowded or many-handed scenes more time.
8. Keep a cover scene: another scene fully prepared, for the day the planned one fails.
9. Leave the last making day empty, for repairs and missed shots.
10. A stage slips: move all later dates the same day and tell everyone. Moving only the next one hides the jam at the end.
## Decide
| When time runs out | Do |
|---|---|
| shots of a scene must go | the ones marked "can go" beforehand, never picked in panic |
| still late | whole green scenes, never the peak |
| the edit starts before pictures are ready | decide early which drafts stand in, and at true length |
## Avoid
- A plan with no buffer.
- One long queue in story order.
- Dates that live only in the producer's head.
## Example
Lock in 12 days, 48 shots, 2 days free: 10 working days, five shots a day seen in their scenes. After day 4 only 14 are done: 34 left in 6 days is almost six a day. Say it that day: two shots of the market scene, marked "can go", are dropped; the rest needs 5.3 a day.
## By format
- Anime: a TV episode in the manual takes about 13 weeks after the storyboard, layouts and rough keys alone three.
- Manga: rate = pages a day per stage (name, line, tone, letters).
- Song: words, guide voice, takes, mix; the ear needs a night between mix and master.
## With our tools
`film.py plan` gives minutes left from measured tries; `studio.py estimate`; `render.py add` in plan order.
MISSING: dates, a rate per day, a breakdown sheet from the shot files.
## Checks
- Is there a number per day, and is it one we have reached before?
- Does each scene have one sheet every crew has read?
- Is the cover scene ready to start within ten minutes?
## Sources
- [AJA, Manual for anime production assistants](https://aja.gr.jp/jigyou/ikusei): ch. 5 schedule and rate; breakdown sheet per cut; sample schedule in the Japanese edition p. 29 (read)
- [Dermer, Short Film Pre-Production](https://openbooks.fitchburgstate.edu/preproduction/): ch. 7 moving shots need more time, 11 breakdown, 12 schedule, stunts first, room for missed shots last (read)
- [The Business of Film, Open University](https://www.open.edu/openlearn/history-the-arts/film/the-business-film/altformat-printable): week 5, cover set, grouping of dear things (read)
- [ours] shots marked "can go", the example, rates for manga and song
