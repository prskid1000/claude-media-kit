---
id: designer/print-file
roles: designer, producer, mangaka
formats: film, series, manga, song
steps: design, release
when: You prepare the file for a printed poster, cover, postcard or booklet, or the proof came back wrong.
gist: Pixels for the final size, colour turned once at the end, black treated apart, no line too thin, and the proof compared with the page.
words: print file, print poster, resolution, 300 dpi, CMYK, rich black, overprint, hairline, PDF/X, proof, ink, paper weight, gsm, A2, A3, large format
see: designer/print, designer/poster, designer/manga-cover, inker/print-and-screen
---
## Do
1. Pixels: twice as many an inch as the print screen has lines, at final size (150 lines: 300; 175 lines: 350; fine random dots: 400). Pictures of 72 to 100 an inch look broken.

| Final size | 300 an inch | 150 an inch, big poster seen from 2 m [ours] |
|---|---|---|
| Postcard 105 x 148 mm | 1240 x 1748 | - |
| A4 210 x 297 | 2480 x 3508 | - |
| A3 297 x 420 | 3508 x 4961 | 1754 x 2480 |
| A2 420 x 594 | 4961 x 7016 | 2480 x 3508 |
| A1 594 x 841 | 7016 x 9933 | 3508 x 4967 |
| 27 x 40 inch | 8100 x 12000 | 4050 x 6000 |

   Add bleed on all sides: 3 mm = 35 px at 300. The printer's sheet decides.
2. Letters and logo as vector or at the printer's line resolution (600 an inch and more), never inside the small picture.
3. Work in RGB. Turn to the four inks once, last, with the printer's own profile. Turned twice, reds go wrong.
4. How to turn: photos "perceptual" (all colours move closer together); logos and flat colours "relative" (what fits stays exact, the rest is cut); "absolute" only to imitate paper in a proof.
5. Black: small text in black ink alone, printed over the colour. Large black areas also get some of the other inks, since black alone looks brownish; the sum stays under the printer's limit (sheet offset often 360 %, uncoated paper less; never four times 100).
6. White small letters on mixed black fill up and get coloured edges: heavier letters, no fine serifs, or black ink alone there.
7. Lines: give a width (0.25 mm or more [ours]). "Hairline" becomes invisible on a plate.
8. Shadows, glows and see-through layers fail most often: flatten a copy, keep the layered master, compare the proof there.
9. A special ink has one name in all files, else it makes two plates. No colour run into it without asking.
10. Hand over: PDF/X-1a (four inks, flat, fonts inside: safest), X-4 (live layers, newer printers). It does not check resolution: you do.
## Decide
| Poster hangs | Ink to ask for |
|---|---|
| inside, behind glass | water-based: best colour, runs when wet |
| on a stiff board outside | UV-hardened: tough, cracks if folded |
| on brick, cloth, curves | latex: bends, stands rain |

- Paper: 1 lb text = 1.48 gsm, cover = 2.70, bond = 3.76, index = 1.88. Text 100 lb = 148 gsm (poster, magazine), cover 80 lb = 216 gsm (book cover, card).
- Difference of colour between proof and order: distance 2 is just seen, 4 is about what a machine can hold. Greys show it sooner.
- Toner on a folded cover cracks across the grain: crease it, or offset.
## Example
Festival A2 from a 1344 x 768 still: about 50 pixels an inch, useless. Made anew upright and enlarged in steps, 2480 x 3508; title and names as vector on top; night sky in mixed black, names in white 14 point sans, medium. The proof lost a glow behind the title: it was a see-through layer; flattened, right.
## With our tools
`media.py image outpaint` for bleed, `image upscale` (faces before and after), SVG to PDF for letters. MISSING: four-ink preview, PDF/X, ink sum. A layout program or the printer does it: say so in time.
## Checks
- Pixels divided by inches: enough?
- Small text in one black, lines with a real width?
- Bleed there, nothing important near the trim?
- Proof compared part by part by a second person?
## Sources
- Graphic Design and Print Production Fundamentals (BCcampus, CC BY), https://archive.org/details/GraphicDesignAndPrintProductionFundamentals , 4.2 to 4.4, 4.10 (difference, ways of turning), 5.2 to 5.5, 5.7 (screen, inks, black, trapping, transparency, check), 6.2 to 6.6 (inks, toner, paper, PDF kinds) (read in full)
- Colour Theory (RMIT, CC BY-NC), https://rmit.pressbooks.pub/colourtheory1/ , 3.3 (double conversion) (read)
- [ours] pixel table counted out; items marked
