---
id: designer/manga-cover
roles: designer, mangaka, artist, inker
formats: manga, webtoon
steps: design, release
when: You make a volume cover, chapter opener or webtoon tile.
gist: Plan logo space, spine and barcode before the picture is drawn; the cover is one person with one expression and the feeling of the entire book.
words: manga cover, tankobon, volume cover, book jacket, obi, spine, chapter cover, webtoon thumbnail, tobira, cover art, title placement
see: designer/print, designer/print-file, designer/japanese-type, designer/colour, designer/ideas, designer/logo, designer/poster, designer/type-readability, artist/character-sheet, artist/figure-ground
---
## Do
1. Artist and designer talk before the drawing. Rough with logo, name, volume number, publisher's place, barcode, and the paper band (obi) that hides the lower part.
2. Say the book in one sentence, then: who is on volume 1, at which moment? The first volume is a first step; show the start of a wish, not its end.
3. Compare in small: near face, half body, two people, person in the place. In one known case the single woman close won over the pair, since the book is about her decision.
4. Hunt for the expression. Several rounds are normal: too painful, too merry, until both are in it.
5. Colour: few leading ones, seen from three metres and as a tile. Look at the shelf of its kind; be different by one property.
   Printed: neon violet, orange and green of the screen turn dull in ink; ask the printer for spine width and paper before the art.
6. Plan the series: spines side by side, change of colour or person per volume, logo stays.
7. Variants A, B, C, each with small shifts. A millimetre in the place of a title is noticed.
8. Back, inner flap, first page continue the little story.
## Avoid
- Finished drawing first, logo pressed into the last corner or across the face.
- Person stands neutrally and looks at the buyer.
- All main people on volume 1.
- Panel of the inside enlarged, unless it was drawn for it.
## Decide
- Boys' adventure: outline, motion, strong letters. Quiet or grown-up story: space, frame, small letters. Know the habit, then decide.
- Webtoon tile: face and one sign of the kind of story, no more; names are set beside it by the platform.
- Name of the author unknown: title larger. Known: name may lead.
## Example
Volume 1 about a girl who repairs radios after a flood. Near, from below through the open back of a radio: wires in front, her face lit by a valve that has just begun to glow, mouth open for a word she then does not say. Logo at the top in the dark, one letter hangs from a wire. Volume 2: same view, other device.
## With our tools
Art by the artist from the character sheet with the empty space in words; `words.py cover` or SVG layers for letters; `manga.py` for the book. Test with a mock of band and barcode, at 160 px. Japanese title: `words.py cover` breaks it into even lines by itself; name the font.
MISSING: cover template with spine width from the number of pages, band, bleed and barcode area.
## Checks
- Is there space planned for logo, name, number, barcode, band?
- Is the expression more than one feeling?
- 160 px: person and title known?
- Does the first volume promise and not tell the end?
- Beside ten covers of its kind: seen, and still of its kind?
## Sources
- Graphic Design and Print Production Fundamentals (BCcampus, CC BY), https://archive.org/details/GraphicDesignAndPrintProductionFundamentals , 5.3, 5.6, 6.5: colours out of range, binding, paper thickness (sections read in full)
- Antenna, making a manga cover (Japanese), https://antenna-gds.com/blog/191101-2/ : meeting before the art, limits of spine, barcode and band, A/B/C variants (read)
- Cover of a first manga volume (Logmi, Japanese), https://logmi.jp/business/articles/325917 : single close figure over two, many tries at expression, first volume as first step (read)
- Manga cover designers (Oricon, Japanese), https://www.oricon.co.jp/special/70212/ : cover condenses the world, habits by readership, millimetre shifts, samples (read)
