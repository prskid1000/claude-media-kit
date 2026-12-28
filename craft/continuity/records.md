---
id: continuity/records
roles: continuity, producer, editor, keeper
formats: film, series, anime
steps: storyboard, make, edit
when: You set up the forms of a production, or want to know which fact belongs in which list
gist: Four records with one job each: scene page, take log, lined text, balance of what is done; same names for the same thing in all.
words: forms, script supervisor forms, continuity report, facing page, take log, editor's log, progress report, template, sheet, hand over
see: continuity/state-sheet, continuity/take-notes, continuity/lined-script, continuity/story-days, continuity/order
---
## Why
A fact in the wrong list is lost. Trade forms divide by reader: the maker of the next shot, the editor, the producer.
## Do
**1. Scene page** (for whoever makes the next shot). Head: scene, script version, story day, hour, weather, what happened just before. Then for each view one line: what it shows. Then what must repeat:
| Field | Write |
|---|---|
| Clothes | piece AND state: coat open, sleeves up |
| Things | which hand, turned how, how full |
| Hair, skin | parting, wet, sweat, tears, wound with its day |
| Action | movement with its word, start and end |
| Direction | enters from, leaves to, looks at |
| Clock | time in the story, light outside |
| Sketch | seen from above: camera, people, arrow of the look |

**2. Take log** (for the editor). One row per take, in the order made: scene, shot, take, seconds, usable from-to, chosen or not, what is right and wrong.
**3. Lined text** (for editor and director): `lined-script`.
**4. Balance** (for the producer), after each batch: scenes, shots, lines, seconds: planned, done before, done now, left. And by name: missing inserts, lines without a picture, shots to remake.
Hand over at the end of a batch: these four, pictures with names, changed words, open points. Say what is missing; an empty place looks like "fine".
## Avoid
- Writing the same fact four times: paper needs that, we do not. One home, the others point to it.
- A picture without words: it does not say when the thing changed.
- Choosing the best take yourself in the log. Note the director's choice; beside it what it costs.
- Working from an older script version.
## Decide
- Good acting AND a mismatch in one take: write both. One does not cancel the other.
- Nobody read a column in three batches: drop it. You keep writing something in the margin: make it a column.
## Example
Balance after batch 2: `shots 22 | before 9 | now 6 | left 7. Lines without picture: L14. Insert missing: key on hook (s16). Remake: s11, wrong hand. Changed words: L9.`
## With our tools
| Record | Lives in |
|---|---|
| scene page | `script.md` of the project; per shot `before`, `after`, `clothes`, `sides` |
| take log | answers of `film.py pick`; the reason of a new try in `--why` |
| lined text | table in `script.md`; `film.py covered` finds lines without a shot |
| balance | `film.py plan`, `studio.py status`; faults: `studio.py fault` |
| facts for later episodes | `series.py fact` |
## Checks
- Does each view have its scene page before the first take?
- Can one shot be followed through all four by one name?
- Are the open points named, not left out?
## Sources
- [Script supervisor template: the 4 forms](https://scriptsupervisor.com.br/blog/script-supervisor-template/): daily editor's log, facing page, lined script, progress report and their fields (read)
- [Studio Hero, Film continuity report](https://thestudiohero.com/film-continuity-report/): handover list, both facts in one take, pictures with words, latest script version (read)
- [UGA, MFA production handbook v10](https://mfafilm.uga.edu/wp-content/uploads/2023/09/UGA-MFA-FTV_PROD-HANDBOOK_v10_REV_POTTER_06_26_23_NL-2.pdf), Job Descriptions, script supervisor: what is shot and what is left (read)
- [ours] where each record lives in our files
