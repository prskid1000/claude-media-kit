---
id: inker/blacks
roles: inker, mangaka, designer, critic
formats: manga
steps: storyboard, make, review
when: A page looks grey, flat or heavy, or you decide where solid black goes.
gist: Place solid black to split planes, hold the main figure and carry the eye across the spread; then leave enough white for it to shine.
words: black, spotting blacks, beta, solid, balance, grey page, flat, heavy, contrast, negative space, silhouette, value
see: inker/value-plan, inker/depth, inker/tone, inker/flow, mangaka/double-spread
---
## Why
Black is the loudest thing on paper. Manga works by a clear split of black, white and grey; too much middle grey looks washed out (Egaco).

## Do
Each black needs one of these jobs:
- **Free the figure:** black round a white figure or white round a black one. Smith sets black round a figure in a crowd of furry beasts instead of more fur.
- **Split planes:** dark grass in front, dark trees far behind, light middle.
- **Point:** black ground in the direction of the run.
- **Weigh:** a black dress alone in white: loneliness. Black at the top presses.
- **Stop:** a black edge that keeps the eye from leaving.
- **Name:** one person's hair, one coat: known from afar.

Then: squint at the spread. One leading black, one or two smaller masses, small echoes, one quiet white; never two blacks of equal size and force, nor two such whites (Maginnis). Join small blacks into one shape. Break one edge by grass, hair, dry brush, so it does not look cut out: a hard edge reads as slick stuff, a frayed one as cloth or soft dark (Okazaki).
- In cloth and leaves let the shadow lines run together into solid black in the deepest folds: that gives body (Crane after Dürer). A white edge on the fold in front keeps the form (Maginnis on Pyle).
- Small white holes in a large black (a lit button, a gap of sky) keep it alive.
- White shapes on black must be fuller than black shapes on white (Crane), else they look thin.

## Avoid
- Black dots spread evenly "for a pattern": Shooter's rant; it kills depth.
- Neighbouring things in different planes with the same value: they stick together.
- Black everywhere: nothing is dark any more, and later tone has no room.
- Hard contrast at the panel's edge: it pulls the eye out, unless the next panel is meant.

## Decide
- Depth or design? Shooter: only depth. Houghton: anything that helps the read. Both reject black without a job.
- Page grey: turn tone of about 60% and more into black, or open it to white (Egaco), before adding lines.
- Paper prints on demand or thin: large solids come out uneven; keep strokes or a lit shape inside them (Okazaki, on demand printing).
- Page heavy: give the ground back to white in the panels of talk, keep black for hair and one mass.
- Face is important: black next to it, not on it.

## Example
Night at the pump. All black sky in five panels is lazy. Better: panel 1 black sky, white road. Panel 2 her white shirt before a lit wall, only hair black. Panel 3 the bucket: black water, one white ring. Panel 4 white fog, black tree. Same night, four designs.

## With our tools
Test page 001 has 52% near-black and 32% near-white pixels, page 002 40% and 46% (measured at 800 px): that alone is no fault, but the same black sky stands behind almost every panel, so it no longer separates or points at anything.
Give the black in the prompt by thing and place. `manga.py page` with `tone` turns everything darker than about 88% pure black. `image adjust --contrast 1.2` pushes a grey drawing apart; it is no exact black point.
MISSING: black, white and grey share per page and spread on the critic's sheet.

## Checks
- Has each large black a job you can name?
- Seen small, are there two or three clear masses, not a sprinkle?
- Is the main figure separated from its ground by value?
- Is there real white on the page?

## Sources
- Pipeline Comics, Spotting Blacks with Jeff Smith, https://www.pipelinecomics.com/spotting-blacks-with-jeff-smith/: freeing, planes, pointing, mood. read
- Jim Shooter, Inking Rant, http://storytelling.jimshooter.com/inking-rant/: no pattern, make depth. read
- Charles Merritt Houghton, A Working Inker's Field Guide, https://cmerritthoughton.substack.com/p/art-a-working-inkers-field-guide: design uses of black. read
- Egaco school, effect lines, blacks and tone (JA), https://comic.smiles55.jp/guide/12971/: three values, 60%. read
- Gary Martin, The Art of Comic Book Inking, text rewritten by Anina Bennett, on her own site, https://timetunnel.bigredhair.com/work/writing_samples/InkingBook.pdf: three values on three planes. read
- Mannavi, mangaka Miwa Yoshiyuki on his work (JA), https://mannavi.net/15534/: blacks by spread. read
- Maginnis, Pen Drawing (1903), https://www.gutenberg.org/ebooks/17502, chapters IV and VII: one leading dark, echoes, white fold edge. read
- Okazaki Tsuku (JA), https://note.com/okanote/n/nf6b85ebf50df: edges of solids. read
- Crane, Line and Form (1900), https://www.gutenberg.org/ebooks/25290, chapters VII and VIII: folds into black, white on black. read
