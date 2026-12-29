---
id: bossy/retakes
roles: bossy, picky, camy, matchy, cutty
formats: film, series, anime, manga, webtoon
steps: make, edit, review
when: Joined work was looked at and a list of things must be done again
gist: Look in rounds with one question each, decide in the meeting who redoes what, and close a retake only when it was seen again in its scene.
words: retake, redo, repair list, rush check, take two, fix list, corrections, second look, reopened, patch, rounds
see: bossy/tune-one-piece, bossy/dailies, bossy/notes, bossy/tracking, bossy/lock, bossy/budget
---
## Why
Endless repair comes from looking at everything every time. Anime studios separate the looks, and every round may find less than the one before.
## Do
1. Round 0, drafts joined: only time and movement. Does it act, does it read, does it join? No word about colour or skin.
2. Round 1, all parts in place: everything, with camy, matchy, fxy, cutty. This is the only round for new faults.
3. Round 2 and 3: only whether the ordered repairs are done, and whether they broke something next to them.
4. Decide in the meeting: redo or not, which part, by whom. Unclear? Ask then, not next day.
5. Write a row at once: shot, second, what is seen, who, by which method, by when. Send the table out within the hour.
6. Start with what takes longest (new movement), then stills, then colour and edges. Short ones the same day.
7. Two marks per row: "repaired" and "seen again in the scene". One mark is half done.
8. Before delivery go through the table against the cut: does the cut hold the repaired version of each shot?
## Decide
| Fault | Answer |
|---|---|
| technical (extra finger, jump, wrong prop) | must be repaired, unless it is meant |
| a matter of taste | the maker of the scene decides |
| story not understood | no retake: change the scene or the cut |
| only seen when stopped | leave it, unless it is a tell of AI |
| repair at its limit | shorten, cover, or change the shot |
| any list of a critic | first: can the cut solve it (drop, start later, one light)? One film passed so with a single new take |

Who repairs (the anime manual gives each kind of fault one owner; roles are ours):
| Seen | Goes to |
|---|---|
| timing, order of actions, mouth against words, place of people to background, many parts at once | `camy` (drawn: `toony`) |
| face, body or dress off the design, a person missing | `arty` new still, then `camy` |
| flicker, seam, wrong object, dirt from the process | `fxy` |
| background wrong or another room | `arty` |
| colour jumps between shots, look | `cutty` |
| state, side, light or prop against its neighbour | `matchy` names it, the maker repairs |
| word, tone, noise, level | `soundy` |
More than one owner: the first in this list leads, and the row is not done before the last has marked it.
## Avoid
- New wishes in round 3.
- "Fix the hand and maybe the light too": two jobs, two rows.
- Repairing the sound to fit a late wrong picture; after the mix the picture is made to fit.
- Judging the repaired shot alone.
## By format
Manga: round 0 = rough pages at reading size, round 1 = finished pages, round 2 = the corrected ones. Series: a fault in a shared design goes to all episodes at once.
## With our tools
`studio.py fault <name> "<shot: what is wrong>"` and `fixed <name> <number>`, `look.py mark`, `film.py pick`, `render.py add --why`, `film.py cut`.
MISSING: a table with the second mark, and a refusal to deliver while a row is open.
## Checks
- Is each row a shot, a second and a person?
- Did round 2 add no new wish?
- Were all repaired shots seen between their neighbours?
## Sources
- [AJA, Manual for anime production assistants](https://aja.gr.jp/jigyou/ikusei): rush checks take 0 to 3, retake table with two half marks, longest first, who owns which fault, final check against the table (read)
- [UGA MFA Film, production handbook](https://mfafilm.uga.edu/wp-content/uploads/2023/09/UGA-MFA-FTV_PROD-HANDBOOK_v10_REV_POTTER_06_26_23_NL-2.pdf): part II, technical notes must be done, others are the maker's (read)
- [ours] rows "only seen when stopped" and "repair at its limit"
