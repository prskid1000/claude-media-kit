---
id: producer/budget
roles: producer, director, artist, sound
formats: film, series, anime, manga, webtoon, reel, song
steps: storyboard, make, review
when: You give out hours and tries, or tries are running away
gist: Budget by scene and by story weight, count tries, and keep a reserve; a shot that eats the reserve needs a new plan, not another seed.
words: budget, gpu hours, tries, seeds, cost, time, estimate, queue, reserve, contingency, how many, limit, draft, wasted
see: producer/peak-first, producer/green-light, producer/tracking, director/one-action
---
## Do
1. Total first: shots x time per take x tries. Take real numbers from `studio.py estimate`, never from a model page.
2. Split by weight, not evenly [ours]: peak scene 30 percent, other scenes 45, repairs 15, reserve 10.
3. Drafts for the whole film before any final. A draft answers: does the staging read, does it join? Only then resolution.
4. Set the number of tries before starting and write why a new try will be different. Same words, new seed is not a reason after the second time.
5. One card = one queue. While it works, think, write, review. Never let it idle at night because nobody queued drafts.
6. Look at results in the queue's pauses: ten bad takes from one bad still is the classic loss.
7. Weekly or after each scene: tries used against plan. Move hours openly from a green scene; do not let them leak.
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
Film of 60 shots, estimate 12 hours for one take each. Plan 26 hours: peak 8, others 12, repairs 4, reserve 2. After scene 3 the repairs are gone: two walking shots eat them. They become one shot from behind, waist up, and the plan holds.
## With our tools
`render.py add ... --why` for a second try, `render.py tries`, `tune.py best`, limits per kind in the kit's PLAN.
MISSING: hours per scene as a plan the queue can warn about. Today only tries per shot are counted.
## Checks
- Does every scene have an hour number and a weight?
- Are drafts of the whole scene joined before its first final?
- Does each repeated try say what is different?
## Sources
- [UGA MFA Film, production handbook](https://mfafilm.uga.edu/wp-content/uploads/2023/09/UGA-MFA-FTV_PROD-HANDBOOK_v10_REV_POTTER_06_26_23_NL-2.pdf): reserve; if not affordable change script, time and budget (read in part)
- [CGWire, How to manage dailies](https://blog.cg-wire.com/manage-dailies/): worst and most urgent shots first (read)
- [ours] the split, the example, the battery finding
