---
id: inker/order
roles: inker, mangaka, critic
formats: manga, webtoon
steps: make, review, release
when: You start line, black and tone work on a drawing, page or chapter.
gist: Settle light, blacks and tone for the whole spread first, then ink faces, figures, places, effects; tone last, at final size.
words: start, workflow, steps, process, inking order, finish, cleanup, layers, begin, checklist, first
see: inker/flow, inker/light, inker/blacks, inker/line-weight, mangaka/order
---
## Do
1. See the whole spread small. Decide: where is the eye to go, where is the light, which plane is darkest (`inker/light`, `inker/blacks`). Shooter: plan the values before inking, never panel by panel. Miwa decides black and white by the spread before he inks and marks black areas with a cross.
2. Fix size: final print or screen size, smallest line, dots per inch (`inker/print-and-screen`).
3. Correct the drawing first: look at it mirrored; faces, hands, feet on the floor. Ink does not save a wrong drawing (Martin, Williams).
4. Borders and bubbles, then the important faces, then figures, then places, then effects (order of the Shogakukan course; Miwa starts with the panels of strongest feeling).
5. Blacks and big effect lines together with the line work, not weeks later: only then is the tension of the page visible (Miwa).
6. Depth: outer lines and values by plane (`inker/depth`).
7. Texture and hair, only where the eye should stay (`inker/texture`, `inker/faces-and-hair`).
8. Tone or flat colour: few steps, one side of the light (`inker/tone`, `inker/colour`).
9. White: rims, corrections, highlights.
10. Compare with the approved drawing: nothing lost. Then small, then print size, then beside its neighbours (`inker/flow`).
11. Look for the signs of machine work (`inker/tells`).

## Decide
- Deadline short: blacks and faces first, texture last.
- A panel looks weak: change value, then line weight, then detail, in this order [ours].

## With our tools
Clean lines and flats by `media.py image edit`; blacks, tone, borders, effect lines by code at final size. Keep each step as its own file. Dots are made by `manga.py page` from greys: never ask the model for dots.
MISSING: separate files for line, black and tone in the kit; now one grey picture holds all, and a wrong tone means a new drawing.

## Checks
- Were light and blacks set for the spread before the first panel was finished?
- Is each step kept as its own file or repeatable?
- Was the inked page laid over the approved drawing?

## Sources
- Mannavi, mangaka Miwa Yoshiyuki on his work (JA), https://mannavi.net/15534/: blacks by spread, crosses, order, effects during inking. read
- Gary Martin, The Art of Comic Book Inking, text rewritten by Anina Bennett, on her own site, https://timetunnel.bigredhair.com/work/writing_samples/InkingBook.pdf: correct first, mirror check. read
- Jim Shooter, Inking Rant, http://storytelling.jimshooter.com/inking-rant/: plan values first. read
- Scott Williams interview, DRAW! 22, publisher's free preview, https://www.twomorrows.com/media/Draw22Preview.pdf: drawing before line. read, preview only
