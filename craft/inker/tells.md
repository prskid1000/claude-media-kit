---
id: inker/tells
roles: inker, critic, artist, mangaka
formats: manga, webtoon
steps: make, review, release
when: You check whether the line and finish look machine-made.
gist: Machine ink is equally sure, equally dense and equally sharp everywhere; a human hand is quick here, careful there, and stops early.
words: ai look, generated, fake ink, engraving, too detailed, uniform, melted, tell, filter, noise, plastic, detect, human hand
see: mangaka/tells, inker/texture, inker/line-weight, inker/faces-and-hair
---
## Why
Someone who inks reads a line as a movement: start, pressure, direction, end. Generated ink imitates the look of lines without the movement. Miyoshino's signs: hair and eyes overloaded, too many lines, fine shading, strong contrast, dense figures on a plainer ground, every part finished. Cure: simple shapes, fewer steps of grey, fewer lines, on purpose.

## Do
Look at 100%, then at a tenth of the size.
- **Lines that lead nowhere:** a fold that starts at no joint, a strand that becomes the collar, two contours melting. Trace ten long lines with the finger; each needs a beginning, a cause and an end. Cure: `image inpaint` or white and redraw.
- **Engraving over all:** same short hatching on skin, wool, wood. Cure: one means per surface (`inker/texture`).
- **Dots on top of hatching:** `inker/tone`.
- **One sharpness:** near, far, main and side alike. Cure: planes, open lines, areas left out.
- **Symmetric shine, lashes, folds.** Cure: break one side.
- **Contradictory light** in small things: buttons, noses. Cure: `inker/light`.
- **Grey haze round lines:** scaling and compression. Cure: clean black and white points at final size, look at the edge at 400%.
- **Ornament instead of thing:** letters that are none, tools without a use, stitching that ends. Cure: name the thing or make it plain.
- **Other hand in each panel.** Cure: one style reference; compare the same detail (ear, eye, sleeve) over the page.
- **Black that has no design:** dark because it is night. Cure: `inker/blacks`.

## Avoid
- Artificial tremble, paper grain or a scratch filter over everything: that is one more even layer.
- Fixing the hands and passing the rest.

## Decide
- More than three wrong lines in a face or hand: draw again. In cloth: white them out [ours].
- Too finished in all panels: change the style text and approve a new sample page; do not repair one by one.

## Example
A sleeve with eleven folds. Real sleeves pull from elbow and shoulder: keep the four that do, whiten the others, one thick stroke in the bend. It now looks drawn, with less in it.

## With our tools
Our style text asks for "long confident lines", "designed faces" and "bold blacks", and gets a dense engraved look; the test pages show it on wool, skin and wood alike. Try: "sparse line, large plain white areas, few folds, faces with few lines".
Probably not avoidable yet: true pressure within a stroke at every place, the same hand in hundreds of panels, folds with a cause in complicated poses.
MISSING: vector or stroke-based inking; a density map (lines per area) that shows where face, cloth and ground are equally busy.

## Checks
- Do ten traced lines all have a cause and an end?
- Are there large areas on purpose without detail?
- Do near and far differ in sharpness and width?
- Is the same ear, eye and sleeve drawn the same way in each panel?

## Sources
- Miyoshino Tomo, why generated 4-panel manga look generated (JA), https://note.com/miyoshino_tomo/n/ne37f9fe5e1b4: over-dense figures, finish everywhere. read
- Scott Williams interview, DRAW! 22, publisher's free preview, https://www.twomorrows.com/media/Draw22Preview.pdf: varied lively lines, same texture bores. read, preview only
- Gary Martin, The Art of Comic Book Inking, text rewritten by Anina Bennett, on her own site, https://timetunnel.bigredhair.com/work/writing_samples/InkingBook.pdf: few lines as skill, no mechanical hatching. read
- Charles Merritt Houghton, A Working Inker's Field Guide, https://cmerritthoughton.substack.com/p/art-a-working-inkers-field-guide: equal treatment weakens the focus. read
- ACGWorlds, checking generated manga pages (JA), https://acgworlds.co.jp/blog.php?p=ai-manga-how-to: checking against neighbour pages. only summary seen
