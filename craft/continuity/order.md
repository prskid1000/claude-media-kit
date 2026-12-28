---
id: continuity/order
roles: continuity, producer
formats: film, series, anime
steps: storyboard, make, edit, review
when: You begin a continuity job and need the steps before, during and after the takes
gist: Read the script for time, state and length; line it; watch each take against its neighbours; check the real cut twice.
words: order, steps, script supervisor, workflow, checklist, breakdown, story day, when to check, continuity process
see: continuity/records, continuity/story-days, continuity/seams, continuity/state-sheet, continuity/cut-kinds, continuity/lined-script, continuity/take-notes, continuity/attention, continuity/flow, continuity/triage, continuity/faults, continuity/series-state
---
## Do
BEFORE THE FIRST TAKE
1. Read the script whole, several times, first only as a story. You are the one who always holds the shot before and the shot after in mind.
2. Break it down: story day, hour, place, clothes, things, wounds for each scene; test dates, ages, distances against each other: `story-days`, `state-sheet`, `wounds`. Forms: `records`. Series: `series-state`; manga: `chapters`.
3. Time it: read each scene aloud with its actions. Too long for the plan? Say so now.
4. Name the kind of each seam: `cut-kinds`. Then its side, look, light: `screen-direction`, `light`.
5. Line it: is all text and action covered, does each angle fit the next? `lined-script`.
6. Name the ANCHOR shot that the others must match; it is made first.
WHILE TAKES COME
7. Last look before a clip is made: first picture against the neighbour's end. Here a fault costs a picture, later a take.
8. After the anchor passes, write what is REALLY in it. From now on that is the truth, not the plan.
9. Each take: words, hands, pace, mood, voice level, usable seconds: `take-notes`, `action-match`.
10. Tell the maker where the person stands in the story: what happened just before, how upset. Shots are never made in story order.
THE CUT
11. `look.py seams` on the newest cut, every row: `seams`; first where the eye is: `attention`, `faults`.
12. Then the whole, moving, with sound: `flow`. Sort: `triage`.
## Avoid
- Checking only neighbours by shot number: after the edit others are neighbours.
- Ten small things before the one that breaks the story.
- Going round the director: tell the one who decides, with the reason.
## Decide
Little time: 2, 7, 9 and 11. A mismatch that is meant is no fault; ask once, note it, leave it.
## By format
Anime: check the layout and rough keys BEFORE anything is cleaned up or coloured, since background and drawing are both built on them. Then colours against the scene table, then all finished shots together, with one retake list. Look in three rounds: movement and timing only; then everything; then only the retakes, against their list. Put retakes in before the sound mix.
## With our tools
`film.py covered` and `lint` first; `film.py animatic` for the length; `series.py check` for episodes; `look.py board` with last and first frame before a cut exists, `look.py seams` after.
## Checks
- Has each scene a story day, an hour and a measured length?
- Was the anchor's real state written down after it passed?
- Were seams checked in the order of the cut?
## Sources
- 日本動画協会, 制作進行のマニュアル (2020), https://aja.gr.jp/jigyou/ikusei: scene table; checks from layout to retakes; three rounds of the rush check (read)
- [Feuillette, Le métier de scripte (2004)](https://www.lesscriptesassocies.org/IMG/pdf/me_moire_le_me_tier_de_scripte.pdf), I.1 readings, breakdown, timing, reports; III.1 covered text, mood, whole film in mind; I.3, III.2 whom to tell (read)
- [UGA, MFA production handbook v10](https://mfafilm.uga.edu/wp-content/uploads/2023/09/UGA-MFA-FTV_PROD-HANDBOOK_v10_REV_POTTER_06_26_23_NL-2.pdf), Production and Calling the Shot: logs, last looks (read)
- [Lowerated, Continuity in film](https://www.lowerated.com/post/continuity-in-film): wide first as the pattern (read)
- [Script supervisor template: the 4 forms](https://scriptsupervisor.com.br/blog/script-supervisor-template/) (read)
- [ours] seam check in the order of the cut; reading aloud as the way to time
