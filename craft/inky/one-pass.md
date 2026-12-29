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
One test page took 16 drawings for 4 panels. With the points below two new seeds gave all four at one drawing each [ours, 29 Dec 2026; one page only].

## Do
1. **Sheets before panels.** One whole-figure drawing of each person **in the clothes of the scene**, with what he carries. Without them cap, collar and coat changed.
2. **References:** the sheet of each person in the panel, then one picture for the pen (`manner` in book.json). Each has its purpose in the text. The pen picture shows the same person, or the order names hair, jaw and brows: else the face of the pen picture comes in. A crop of the target picture itself is never a reference.
3. **Frame in shares:** what the upper frame cuts off, how far down the chin reaches, how wide the face is, which corner stays empty for the words.
4. **Action as contact:** which hand holds what, how many fingers close round it, what touches what, "the whole brush clearly seen". Fingers "side by side, clearly apart, each seen whole". "He scrubs his hands" gave a brush nobody held.
5. **Turn of the head by what is seen:** "his nose points to the left edge; at the left a narrow strip of the far cheek, at the right the near cheek and his one visible ear". "Turned to the left" came out mirrored once in three seeds; so worded it held in three of three.
6. **Sides:** what is carried has the same shoulder or hand in every panel, named as seen in this picture.
7. **Things with few parts:** "one short pipe with one round handle", "a row of six bottles". Vague fittings melt.
8. **Face as marks:** where the lids touch the iris, which brow is high, where the mouth line ends and how. "Looks down" stared ahead twice; "the dark irises stand low, half hidden by the lower lids" held once, "at the lower lid" did not. Mood words alone gave a poster smile; "pulled up into the cheek" gave a blot at the corner, "gets thinner and fades into the bare cheek" cured it.
9. **Greys as screentone lies:** middle on dark cloth, light for cast shadows, one that fades out where a form turns to the light. Name the side of the light and that all shadows fall to the other side. "Perfectly even greys" looked machine made to four judges. Hatching only in places you name. **Solid black by place** gives the page weight: the gap under the basin, the depth of a locker. Never for what is partly covered: "solid black: his hair" put hair over the cap.
10. **Size:** 4 megapixels, as `manga.py draw` does; it took no longer than 2, and small things hold.
11. **Night:** say it for every surface (walls, roofs, street: middle to dark grey) and count what stays bare white: lit windows, lamps. Only the sky told dark left a city white as by day.
12. **Colour:** `manga.py colour`, last, from the picked ink. Its order names only who is in the panel: a list of the whole cast put a mask on a bare face.

## Avoid
- Small things "at the corner of the mouth": rice became fangs. Put them on the cheek, beside it. "Cheeks sucked in" became balls: say "slim cheeks".
- Words of what the panel does not show. The pen text spoke of hair in every order: a hand with a syringe got a fringe in the corner. `manga.py draw` now adds hair only where a head is seen; begin a panel without one with "only a hand".
- Nose, mouth or breath in the words of a masked face: the nose is drawn on the cloth. Say "one closed piece of cloth" and leave the rest out.
- "Grey" near skin: name the skin as bare white paper.
- "Radial lines" or "very large" for eyes: staring. "Hundreds of strokes" for all hair: noise. "Heavy outer contour": sticker look.
- Effects the scene does not ask for: speed lines behind a quiet face.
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
- [ours] page 7 of the study book, 29 Dec 2026: 16 drawings, then twice 4 at one try each, then 3 of 4 (the head was mirrored) and 2 of 3 (hair over the cap); blind judges named the faults. Pages 9 to 12: the maker counted 16 of 21 right, the critic passed 8 of 20: never count your own.
