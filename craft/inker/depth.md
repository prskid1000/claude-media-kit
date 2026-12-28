---
id: inker/depth
roles: inker, artist, critic
formats: manga, webtoon, anime
steps: make, review
when: The picture looks flat, figures stick to the background, or near and far are unclear.
gist: Give foreground, middle and background each its own value, line width and amount of detail, and never the same value where two planes touch.
words: depth, flat, planes, foreground, background, separation, distance, perspective, overlap, atmosphere, tangent, stuck
see: inker/blacks, inker/line-weight, mangaka/backgrounds
---
## Why
A page has no focus and no parallax. Shooter ranks value steps as by far the strongest means of depth. Without steps a panel is an ink blot test.

## Do
- Name the planes, usually three. Give each a value: black, grey, white in any order. Martin's plain start: near black, middle grey, far white; try the other orders too. More planes are fine: light to dark, dark to light, or dark, light, darker (Shooter).
- Lines: heavy near, medium, fine far.
- Detail: most at the plane that matters; far away only shapes. Leaf patterns fade with distance.
- Overlap: something in front cut by the frame (shoulder, branch, pan).
- A thin white space between two buildings or behind a figure divides planes.
- Edges: hard near, broken far.
- Tone: larger dots near, finer far. Miwa: 40 lines or coarser for near and large things, 60 for others; Egaco: 30 near, 60 far.

## Avoid
- Tangents: a roof line touching a head, a pole growing out of a hat, two edges just meeting. Overlap clearly or part them.
- Same hatching on coat, wall and floor.
- Blur to fake a lens in ink pages.

## Decide
- Fog, rain, distance: lighter with depth. Night, cellar, forest: may go darker with depth. Either is right if each step is visible.
- Sparse figure on dense ground: exposed, lonely. Dense figure on open ground: strong. Choose by story (Houghton).
- Over-worked panel looks grey when you squint: add one black and one white, remove half the lines; Martin's cure.

## Example
Girl on a bridge, father below. Near: railing, solid black, cut by the frame. Middle: she, white with thin inner lines. Far: river in two greys without contour, he a small black stroke in the only white spot. The eye goes railing, girl, father.

## By format
Colour webtoon: also through less saturation and slight softness behind; sharp again when the place itself matters (Tatelab).

## With our tools
Ask by plane: "in front, cut off by the lower edge, the black back of a chair". The `front` cut-out lets a figure cross the frame. With masks (`image mask`) give figure and ground their own values by `image adjust` and `blend`.
MISSING: tone by plane: `tone` in book.json has one dot size for the whole book.

## Checks
- When you squint, do you count at least two, better three, separate layers?
- Do no two planes share a value where they touch?
- Are there no accidental touching edges at heads and hands?

## Sources
- Jim Shooter, Inking Rant, http://storytelling.jimshooter.com/inking-rant/: value steps as the main means. read
- Gary Martin, The Art of Comic Book Inking, text rewritten by Anina Bennett, on her own site, https://timetunnel.bigredhair.com/work/writing_samples/InkingBook.pdf: three values, line by plane, white between buildings. read
- Mannavi, mangaka Miwa Yoshiyuki on his work (JA), https://mannavi.net/15534/: 40 and 60 lines. read
- Egaco school, effect lines, blacks and tone (JA), https://comic.smiles55.jp/guide/12971/: 30 and 60 lines. read
- Charles Merritt Houghton, A Working Inker's Field Guide, https://cmerritthoughton.substack.com/p/art-a-working-inkers-field-guide: sparse and dense. read
- Tatelab, figure and background together (JA), https://tatelab.sorajima.jp/textbook/SZIkzYo7: softness and saturation. read
- Tatelab, interview with webtoon name artist Atsushi (JA), https://tatelab.sorajima.jp/creators/1s9ETNW7: tangents. read
