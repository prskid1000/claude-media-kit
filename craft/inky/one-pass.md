---
id: inky/one-pass
roles: inky, panely, arty, picky, bossy
formats: manga, webtoon
steps: design, make, review
when: You write the order for a drawn panel, or a panel came out wrong and you are about to draw it again.
gist: Sheets of each costume first, contact and side named, wide panels at 4 megapixels; then a panel is right at the first drawing.
words: one shot, first try, retry, prompt, order, panel, costume sheet, reference, pass rate, colour order, redraw, instruction
see: inky/order, inky/faces-and-hair, inky/colour, panely/consistency, arty/place-sheet
---
## Why
One test page took 16 drawings for 4 panels. With the points below, a new seed gave all four at one drawing each, about 4 min, and did so again with the next seed [ours, 29 Dec 2026; one page only].

## Do
1. **Sheets before panels.** One whole-figure drawing of each person **in the clothes of the scene**, with what he carries. Without them cap, collar and coat changed from panel to panel; with them they held.
2. **References:** the sheet of each person in the panel, then one picture for the pen (`manner` in book.json). Each has its purpose in the text. A crop of the target picture itself is never a reference.
3. **Frame in shares:** what the upper frame cuts off, how far down the chin reaches, how wide the face is, which corner stays empty for the words.
4. **Action as contact:** which hand holds what, how many fingers close round it, what touches what, "the whole brush clearly seen". "He scrubs his hands" gave a brush nobody held.
5. **Sides:** what is carried has the same shoulder or hand in every panel, named as seen in this picture.
6. **Things with few parts:** "one short pipe with one round handle", "a row of six bottles". Vague fittings melt.
7. **Face as marks:** where the lids touch the iris, which brow is high, where the mouth line ends and how. Mood words alone gave a poster smile; "pulled up into the cheek" gave a blot at the corner, "gets thinner and fades into the bare cheek" cured it.
8. **Greys as screentone lies:** middle on dark cloth, light for cast shadows, one that fades out where a form turns to the light. Name the side of the light and that all shadows fall to the other side. "Perfectly even greys" looked machine made to four judges. Hatching and solid blacks only in places you name.
9. **Size:** 4 megapixels, as `manga.py draw` does; it took no longer than 2, and small things hold.
10. **Colour:** `manga.py colour`, last, from the picked ink. Its order names only who is in the panel: a list of the whole cast put a mask on a bare face.

## Avoid
- "Radial lines" or "very large" for eyes: staring. "Hundreds of strokes" for all hair: noise. "Heavy outer contour": sticker look.
- Drawing again with the same words. First find the sentence that caused it.

## Decide
- Wrong person, clothes or thing carried: sheet missing or not among the references.
- Wrong act: rewrite the contact. Melted detail: fewer parts, 4 megapixels. Hard, dirty edges only on the page: the tone step, not the drawing; look at the panel file first.
- Same fault in two panels: the cause lies in the sheet or in the book's style; mend it there, for all to come.

## With our tools
`manga.py draw` brings the pen text, the pen picture and 4 megapixels by itself: leave `style` empty unless the book needs another hand. Steps, sides and contact go into `picture`. Clothes sheet: `media.py image make` from the approved face, into `drawn`.

## Checks
- Does every person in the panel have a sheet in these clothes?
- Could a stranger draw the hands from the text alone?
- Is each side the same as in the panel before?
- After a retry: which sentence here or in the sheet was changed?

## Sources
- [ours] page 7 of the study book, 29 Dec 2026: 16 drawings, then twice 4 at one try each; blind judges named the faults.
