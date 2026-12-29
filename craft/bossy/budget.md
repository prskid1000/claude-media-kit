---
id: bossy/budget
roles: bossy, camy, arty, soundy
formats: film, series, anime, manga, webtoon, reel, song
steps: storyboard, make, review
when: You give out hours and tries, or tries are running away
gist: Budget by scene and by story weight, count tries, and keep a reserve; a shot that eats the reserve needs a new plan, not another seed.
words: budget, gpu hours, tries, seeds, cost, time, estimate, queue, reserve, contingency, how many, limit, draft, wasted
see: bossy/schedule, bossy/retakes, bossy/peak-first, bossy/green-light, bossy/tracking, camy/one-action
---
## Do
1. Total first: shots x time per take x tries. Take real numbers from `studio.py estimate`, never from a model page. Measured here in December 2026: 3.4 to 4.5 card hours for a finished minute of live action; 3.5 drawings a panel and 12.5 minutes a manga page. A plan below that needs a reason.
2. Split by weight, not evenly [ours]: peak scene 30 percent, other scenes 45, repairs 15, reserve 10. The tenth in reserve is the trade's usual figure; the rest is ours.
3. Drafts for the whole film before any final. A draft answers: does the staging read, does it join? Only then resolution.
4. Set the number of tries before starting and write why a new try will be different. Same words, new seed is not a reason after the second time.
5. One card = one queue. While it works, think, write, review. Never let it idle at night because nobody queued drafts.
6. Look at results in the queue's pauses: ten bad takes from one bad still is the classic loss.
7. The approved plan is never rewritten. After each scene write hours used, hours still needed, and over or under against the first plan. A plan changed to fit always looks healthy. Hours moved from a green scene are a line in that report.
8. The reserve belongs to surprises, not to wishes. Who takes from it says for what.
9. Look bigger than the hours: sound that tells of a world outside the frame, music, one colour world for each place, one real-looking signature place seen well. These cost minutes, new places cost days.
## Decide
- Still not right after its limit: change the picture's plan.
- Clip has a fault its still already had: stop, repair the still.
- Two different faults in a row: the shot asks for too much. Split action or cover part of it.
- All fine but dull: spend nothing, go back to staging.
## Avoid
- "Only one more try": count it in hours aloud.
- Finals while the neighbour is still a draft: the final then has to be redone to fit.
- Running heavy jobs on battery power; our log saw jobs about five times slower.
## Example
Film of 60 shots, estimate 12 hours for one take each. Plan 26 hours: peak 8, others 11.5, repairs 4, reserve 2.5. After scene 3 the repairs are gone: two walking shots eat them. They become one shot from behind, waist up, and the plan holds.
## With our tools
`render.py add ... --why` for a second try, `render.py tries`, `tune.py best`, limits per kind in the kit's PLAN.
`film.py plan` keeps its first estimate for the whole film; `render.py tries <name>` shows it beside the minutes used.
MISSING: the same per scene, and a warning from the queue.
## Checks
- Does every scene have an hour number and a weight?
- Are drafts of the whole scene joined before its first final?
- Does each repeated try say what is different?
## Sources
- [The Business of Film, Open University](https://www.open.edu/openlearn/history-the-arts/film/the-business-film/altformat-printable): week 5, locked budget, cost report over and under, 10 percent contingency, a film that looks bigger than it cost (read)
- [UGA MFA Film, production handbook](https://mfafilm.uga.edu/wp-content/uploads/2023/09/UGA-MFA-FTV_PROD-HANDBOOK_v10_REV_POTTER_06_26_23_NL-2.pdf): part II, 10 percent reserve; if not affordable change script, time and budget (read)
- [CGWire, How to manage dailies](https://blog.cg-wire.com/manage-dailies/): worst and most urgent shots first (read)
- [ours] the split except the reserve, the example, the battery finding
