---
id: inky/line-weight
roles: inky, arty, toony
formats: manga, webtoon, anime
steps: make, review
when: Lines look flat, dead, wobbly or all the same, or you choose pen and thickness.
gist: Thick means near, dark side, outer edge or important; thin means light, far, inner or soft: every change of width must say one of these.
words: line weight, thickness, outline, contour, thin, thick, taper, dead line, g-pen, brush, wobbly, stroke, iri nuki
see: inky/light, inky/depth, inky/tells, inky/print-and-screen
---
## Why
Width is the only light and weight a pure line has. Martin changes the light on the same face merely by moving the thick lines to the other side. Uniform width leaves form, depth and light to other means.

## Do
- Side away from the light thick, side to the light thin or even open.
- Outer contour thicker than inner detail; near thicker than far.
- Within one stroke: in and out. Pressure goes where weight, bend or overlap is: under the jaw, armpit, sole on the floor, crease.
- Kinds: a flowing line, thickest in the middle: cloth, women, soft. A stroke that grows to its end: hard, lean, tense. Even line: cool, designed, needs strong shapes.
- Keep to classes: two or three widths, all lines of a class alike: on a 1600 page about 1 to 2 px for hair, lashes, folds; 3 for contours; 4 to 6 for the nearest or darkest edge. A printed manga measured 1, 2 and 3.2 px at 1414 wide (`inky/page-numbers`).
- Join: small ink pools where lines meet; leave gaps where light eats the edge.
- Speed by kind: hair, action, long curves in one quick go. Contours of walls, things and designed shapes slowly and evenly; there Dow and Maginnis draw with a deliberate drag, and a slight waver gives life. What is bad is hesitation, not slowness.
- Break the contour in sun and on rough things, often at the lit edge; keep it closed in flat, designed pictures.
- Direction speaks: lying waves rest, uprights lift, angles act, hanging curves mourn (Crane).
- Machine things by ruler; old houses, trees and cloth by free hand.
- Pens in Japanese practice: G-pen for people, round pen for backgrounds, even pen for borders; or one pen and only pressure (Shogakukan).

## Avoid
- Thick and thin at random, or taper on every stroke: whips of hair everywhere.
- Same line round a cloud, a face and a table.
- Heavy lines alone: a few delicate ones beside them make them strong (Maginnis).
- Too strong smoothing: stiff. More for long lines and things, less for faces (Okazaki).

## Decide
- Even line or varied? Hergé's even line lives on composition and colour. In black and white without colour choose varied line, unless blacks do the work.
- Williams likes bold strokes and fine lines side by side; Colletta was praised for a perfectly even line. Taste differs, control does not.
- Figure sinks into the ground: outer line up one class, ground down one; then, on a busy ground, a white rim round the person (Shogakukan).
- Contour on the edge of a shape: light shape on dark, the line lies outside it; dark shape on light, inside. So the shape keeps its size (Crane).

## Example
A hand with a cup, light from the window left: back of the hand a hair line, broken once; below the palm a full line, thickest where it touches the table; cup rim thin, its right wall medium, the shadow under the foot solid.

## With our tools
Tell the prompt what the line does: "outline heavy under chin and on the right side, thin and open toward the lamp on the left". Check at 100%. The model tends to even hatching and equal contours.
MISSING: line repair by code: a tool that thickens lines by plane mask or by light side.

## Checks
- `look.py strokes` raw, finished and a real page: does the finished one keep thin lines (1 px) beside thick ones (3 px and more)?
- Can you tell the light's direction from the lines alone, tone hidden?
- Is the nearest thing held by the heaviest line?
- Do strokes begin and end with intent, without tremble?
- Are there only two or three width classes?

## Sources
- Gary Martin, The Art of Comic Book Inking, text rewritten by Anina Bennett, on her own site, https://timetunnel.bigredhair.com/work/writing_samples/InkingBook.pdf: light side, contour kinds, classes, faces. read
- Scott Williams interview, DRAW! 22, publisher's free preview, https://www.twomorrows.com/media/Draw22Preview.pdf: bold and fine together. read, preview only
- Charles Merritt Houghton, A Working Inker's Field Guide, https://cmerritthoughton.substack.com/p/art-a-working-inkers-field-guide: the even line as another way. read
- Jim Shooter, Inking Rant, http://storytelling.jimshooter.com/inking-rant/: control. read
- Okazaki Tsuku, making art look less amateur (JA), https://note.com/okanote/n/nf6b85ebf50df: taper, smoothing, open lines in light. read
- Creative Idea Note, digest of the Jump-ryu technique series (JA), https://ideanotes.jp/art6/: which pen for what. read
- Shogakukan manga course 7: backgrounds (JA), https://shincomi.shogakukan.co.jp/training/007.html: free hand, near thick, far thin, white rim. read
- Maginnis, Pen Drawing (1903), https://www.gutenberg.org/ebooks/17502, chapter III: varied, broken, delicate and firm line. read
- Dow, Composition (1913), https://www.gutenberg.org/ebooks/45410, chapter II: slow drawing, waver. read
- Crane, Line and Form (1900), https://www.gutenberg.org/ebooks/25290, chapter I: direction, contour on dark ground. read
- Krita Manual, https://docs.krita.org/en/, Inking: smoothing keeps small irregularities if mild. read
