---
id: toony/retakes
roles: toony, bossy, camy, picky, fxy
formats: anime, series, film, reel
steps: design, make, review, edit
when: Cuts go from hand to hand, you hold a layout check or a screening, and nobody may lose what is broken, whose it is and where it lies.
gist: Check the rough with one list, screen timing before colour, give each fault one owner on the spot, and look at a retake only for that fault.
words: retake, rush, check, layout check, scene list, scene table, screening, dailies, handover, packet, status, corrections, meeting
see: toony/order, toony/faults, toony/layout, toony/time-sheet, toony/satsuei, bossy/order
---
## Do
**1. Scene list, before any picture.** One row for each scene: cuts from-to, length in seconds and frames, place, hour and lamp, persons, clothes, things, what happens, special technique. Mark cuts from the same camera and cuts whose pictures are used again. Give 10 to 15 cuts that belong together to one hand.

**2. Rough packet of each cut:** place and figure, layers named, camera start and end field, rough poses, sheet with counted drawings. The maker looks first:
- Does it match the cut before and after?
- Background: is all said that its painter needs, hour, lamp, what stands in front?
- Is each layer apart, with spare edge for moves?
- Times written, drawings counted, overlaps clear?
- What must the director know or decide?

Director asks "is it what was wanted?", then the drawing check corrects form. No clean drawing before both. Then background and figure run side by side from the same passed rough.

**3. Talk on background and colour together:** place, season, hour, weather, direction and colour of the light, for each scene.

**4. Screenings**

| Round | Look at | Do not judge |
|---|---|---|
| 0 timing | movement and seconds, line or grey is enough | colour, light |
| 1 all | each looks at the own part: drawing, colour, background, light, camera | - |
| 2 and later | only: is the ordered repair done, is nothing new broken? | taste, new ideas |

**5. Retake list:** cut, second, fault, cure, who, where it is now. Mark a row half when the repaired cut is handed in, whole only when it was seen repaired in the next screening. Hand the orders out within the hour and say how many there are. Decide the owner in the screening; leave no line unclear. Order: drawing first, it takes longest, then background, colour, compositing.

**6. Cut:** trim by the board's seconds. A dropped cut: tell its maker at once to stop. A new length: write the sheet anew.
## Avoid
- Skipping the small check of the drawings between to win a day; it comes back as retakes.
- "Make it better" as a note.
- New wishes in round 2. They are a change of plan: price them first.
- Screening single cuts only. Faults of flow show in the row.
## Decide
- Fault has two possible owners: the one whose layer is lowest repairs first (drawing before colour before light).
- Time is over: list the open faults, repair those a cold viewer named, tell the owner the rest.
- Voices recorded early: give the speaker pictures with faces, above all in the first episode.
## Example
"Cut 14, 1.2 s: cup jumps from left to right hand. Cause: end picture. Owner: toony. Cure: new end picture, cup left. State: half (still passed, clip open)." The next look at cut 14 asks one thing: where is the cup?
## With our tools
Rough round: `film.py animatic`. Verdicts with a reason: `film.py pick`, `film.py verdict`; one named change for each new try (`--why`). One sheet for each clip: `look.py sheet`. In the row: `look.py seams`.
## Checks
- Has each fault cut, second, owner and one cure?
- Was timing passed before anybody spoke of colour?
- Was round 2 judged only by the list?
- Are dropped and changed lengths told to the makers?
## Sources
- AJA, Production manual for TV anime (Japanese, 2020), chapter 3, scene list and cut packet; chapter 5, layout check, background and colour talk, rush rounds, retake table, editing (read)
- [ours] order of owners for a double fault, what to do when time is over
