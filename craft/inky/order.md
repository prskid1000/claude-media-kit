---
id: inky/order
roles: inky, panely, picky
formats: manga, webtoon
steps: make, review, release
when: You start line, black and tone work on a drawing, page or chapter.
gist: Finish the drawing, try the values small, fix light and blacks for the spread, then ink faces, figures, places, effects; tone last, at final size.
words: start, workflow, steps, process, inking order, finish, cleanup, layers, begin, checklist, first
see: inky/one-pass, inky/value-plan, inky/flow, inky/light, inky/blacks, inky/line-weight, panely/order
---
## Do
1. **Size.** Final print or screen size, smallest line, dots per inch (`inky/page-numbers`, `inky/print-and-screen`).
2. **Whole drawing first.** People, things and ground complete before any ink; look at it mirrored; hands, feet on the floor. Ink does not save a wrong drawing (Martin, Williams, Maginnis).
3. **Light.** Side and height for the scene (`inky/light`).
4. **Value plan.** Several tiny trials in black, white and one grey for the spread; choose one, keep it in sight (`inky/value-plan`). Miwa plans black, white and tone per spread while he inks the figures, and marks each coming black with a cross.
5. **Frames and bubbles,** then the important faces, then figures, then places, then effects (Shogakukan; Miwa starts with the panels of strongest feeling). Bubbles first shows where the ground must stay calm (sizes: `inky/page-numbers`). Lines: `inky/line-weight`, `inky/faces-and-hair`, `inky/effect-lines`.
6. **Blacks** together with the line work, not left for the finishing stage: only then is the tension visible (Miwa; `inky/blacks`).
7. **Depth** by plane (`inky/depth`), then **texture** only where the eye should stay (`inky/texture`, `inky/hatching`).
8. **Tone or flat colour:** few steps, one side of the light (`inky/tone`, `inky/colour`).
9. **White last:** rims, corrections, highlights.
10. **Compare:** laid over the approved drawing nothing is lost; then small, then at print size, then beside its neighbours (`inky/flow`).
11. **Signs of machine work** (`inky/tells`), causes in `inky/faults`.

FIRST one single panel completely: line, tone, balloon, letters, print size. Raw, finished and a real panel of the same job on one board, same size; passed, then the second panel. After that take one step through all pages of the chapter before the next one (Shogakukan): line and tone stay one hand.

## Decide
- Deadline short: blacks and faces first, texture last.
- A panel looks weak: value first, since fine line does not redeem bad values (Maginnis); then line weight, then detail (the order of these two is [ours]).
- Large area wrong: draw that part anew as a whole instead of patching strokes (Harper, Maginnis).

## With our tools
Clean lines and flats by `media.py image edit`; blacks, tone, borders, effect lines by code at final size. Keep each step as its own file. Dots are made by `manga.py page` from greys: never ask the model for dots. Value trial without GPU: the small script in `inky/value-plan`.
MISSING: separate files for line, black and tone in the kit; now one grey picture holds all, and a wrong tone means a new drawing.

## Checks
- Were light and value plan set for the spread before the first panel was finished?
- Was the drawing complete and checked in the mirror before ink?
- Is each step kept as its own file or repeatable?
- Was the inked page laid over the approved drawing?

## Sources
- Shogakukan manga course 2: making a manuscript (JA), https://shincomi.shogakukan.co.jp/training/: frames, people, ground, blacks, tone, white; step by step over all pages. read
- Maginnis, Pen Drawing (1903), https://www.gutenberg.org/ebooks/17502, chapters IV and VI: all in pencil first, light, value trials on tracing paper kept in sight. read
- Harper, Drawing for Modern Methods of Reproduction (1894), https://www.gutenberg.org/ebooks/60972, The making of a pen-drawing: judge reduced, redraw whole parts. read
- Mannavi, mangaka Miwa Yoshiyuki on his work (JA), https://mannavi.net/15534/: blacks by spread, crosses, order, effects during inking. read again
- Gary Martin, The Art of Comic Book Inking, text rewritten by Anina Bennett, on her own site, https://timetunnel.bigredhair.com/work/writing_samples/InkingBook.pdf: correct first, mirror check. read
- Jim Shooter, Inking Rant, http://storytelling.jimshooter.com/inking-rant/: plan values first. read
- Scott Williams interview, DRAW! 22, publisher's free preview, https://www.twomorrows.com/media/Draw22Preview.pdf: drawing before line. read, preview only
