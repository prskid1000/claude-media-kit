---
id: continuity/order
roles: continuity, producer
formats: film, series, anime
steps: storyboard, make, edit, review
when: You begin a continuity job and need the steps before, during and after the takes
gist: Break the script into story days and states first; check each seam before takes are made, then in moving pictures.
words: order, steps, script supervisor, workflow, checklist, breakdown, story day, when to check, continuity process
see: continuity/state-sheet, continuity/lined-script, continuity/screen-direction, continuity/action-match, continuity/light, continuity/flow, continuity/triage, continuity/faults, continuity/series-state
---
## Do
BEFORE THE FIRST TAKE
1. Number story days and hours; mark time jumps, wounds, clothes, weather: `continuity/state-sheet`.
2. Line the script: which view covers which words: `continuity/lined-script`.
3. Walk the scene on paper, seam by seam: state, side, look, light, sound, carrier.
4. Name the ANCHOR shot that others must match. It is made first.
WHILE TAKES COME
5. After the anchor passes: write what is REALLY in it (which hand, how full, which button). From now on that is the truth, not the plan.
6. Compare each new first picture with the end of its neighbour, before the clip is made.
7. Per take: differences from the script, usable seconds, what the editor must avoid.
BEFORE AND AFTER THE CUT
8. Look at every seam of the cut, not of the plan: order may have changed.
9. Watch the scene moving with sound: `continuity/flow`. Sort faults: `continuity/triage`.
## Avoid
Checking only shot numbers in order: after the edit other shots are neighbours. Reporting ten small things before the one that breaks the story.
## Decide
Little time: do 1, 3, 6 and 8.
## With our tools
`film.py covered` and `lint` first; `series.py check` for episodes; `look.py board` with the last frame of one shot and the first of the next.
MISSING: a command that pulls last and first frame of each cut in `edit.json` onto one sheet.
## Checks
- Has each scene a story day and hour?
- Was the anchor's real state written down after it passed?
- Were seams checked in the order of the cut?
## Sources
- [Lowerated, Continuity in film](https://www.lowerated.com/post/continuity-in-film): steps before, during and between setups; wide first as the pattern (read)
- [Studio Hero, Film continuity report](https://thestudiohero.com/film-continuity-report/): breakdown before the shoot, record during it, story day apart from shooting day (read in part)
- [ours] seam check of the cut order
