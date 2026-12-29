---
id: inky/print-and-screen
roles: inky, panely, kitty, picky
formats: manga, webtoon
steps: make, release
when: You choose resolution, smallest line, dots per inch, or see moire, broken lines or fuzzy edges.
gist: Fix the final size first; print gets pure black and white with one dot screen, screens get smooth grey; never resize a page that has dots.
words: print, screen, dpi, resolution, moire, thin lines vanish, reduction, export, 600 dpi, grayscale, phone, kindle, fuzzy
see: inky/page-numbers, inky/tone, inky/order, panely/webtoon-scroll
---
## Why
Ink that is fine at full size closes up or breaks when reduced. On paper lines thicken and greys darken, black cannot (Maginnis); on a small screen the opposite: thin lines fade to grey. Dots are a pattern: with a second pattern, such as a pixel grid, a smoothing filter or another dot screen, they make a third one nobody drew. All figures in our pixels: `inky/page-numbers`. Canvas sizes: `research/manga.md`, "Size presets".

## Do
- Two masters: a print page (dots) and a screen page (greys), both from the same grey master.
- Print tone: 60 to 70 lines at 45 degrees; finer ones may clog (Futaba). Beginners: 60 (Nanairodo).
- For dots use pure two-level black and white, no soft edges on dots; soft grey painting is a file of its own kind. Mixed files need the printer's advice.
- Smallest line: Martin calls 0.3 mm and a gap of 0.7 mm the limit on the original, printed at 60%, so 0.18 and 0.42 mm on paper. A Japanese plate maker says about 0.3 mm on paper (summary only). Take the careful one.
- Drawn by hand: original half to two thirds larger than print; name one measured width, never "half size" (Harper).
- Greys flatten in print: make the deepest shade a step darker and the faint shade a step lighter than you want to see it (Harper).
- Colour pages: pictures need twice as many pixels an inch as the screen has lines, at final size; usual is 350 dpi, black and white 600 (Clip Studio). Line and lettering as a layer of their own.
- Black text and thin lines in plain black only, set over the colour. Black mixed from four inks: big areas only, total within the printer's limit; thin white lines in it fill up.
- Bleed 3 to 5 mm, asked from the printer.
- Test: reduce a page to the real size, print one on paper, look at arm's length.
- Phone: whole page about a hand wide; check faces and smallest letters there.

## Avoid
- Letting someone cut our finished soft dots to two levels unseen: 40% lands anywhere from 33 to 45%, by where he cuts (measured, `scale` 2).
- JPEG for line art, sharpening after the dots, a page scaled "to fit" by the reader program or printer.
- Judging moire from the screen: printed results differ, and the other way round.

## Decide
- Only screen readers: no dots at all; a grey can look like tone by flat steps and hard edges.
- Dots wanted on screen as a style: make them large, at least 5 px (`research/manga.md`), only on big areas, at the exact pixel size delivered.
- Unknown printer: ask for dpi, lines, bleed, file kind (often two-level TIFF) and ink limit before the tone step.

## Example
Page 182 mm wide. Print: 600 dpi = 4300 px, 60 lines = 10 px a dot. Screen: the same grey master at 1600 px, no dots, flat grey steps with hard edges.

## With our tools
Our page 1600 px for 182 mm is 223 dpi, 446 with `scale` 2, 670 with 3. A 0.3 mm line is 2.6 page px. Contours: about 3 px; fine lines stay fine, never thicken them by script (`inky/page-numbers`). For print set `scale` 3 and `dot` 3.7 (60 lines); for screen build again without `tone`.
`inches` must match the real width.
Dots have soft edges: tell the printer.
One-bit lines: `media.py image print --what line`. MISSING: two outputs from one book ("print" and "screen") in one command; a warning for lines thinner than the limit.

Before sending: page size and bleed · dpi at final size · one dot screen · thin lines · black type plain black · no dots in the colour pictures · letters sharp · page count and order.

## Checks
- Was the tone made at the delivered pixel size, once?
- Is there a separate screen version without fine dots?
- Do thinnest lines survive a real-size print?
- Is the smallest face readable on a phone?

## Sources
- Futaba data manga guideline, tone and moire (JA), https://futaba-dd.jp/dcguideline/tonemoire.html: 60 to 70 lines, 45 degrees. read
- Nanairodo printers on moire (JA), https://note.com/nanairodo/n/nf68979f058e9: causes of moire, 60 lines, two-level data. read
- Gary Martin, The Art of Comic Book Inking, text rewritten by Anina Bennett, on her own site, https://timetunnel.bigredhair.com/work/writing_samples/InkingBook.pdf: 0.3 mm, 0.7 mm, reduction. read
- Comici, a plate maker answers a mangaka (JA), https://comics.comici.jp/comicicomics/episodes/6d3288898168b: 0.3 mm at size. only summary seen
- Maginnis, Pen Drawing (1903), https://www.gutenberg.org/ebooks/17502, chapter III: thickening, reduction. read
- Harper, Drawing for Modern Methods of Reproduction (1894), https://www.gutenberg.org/ebooks/60972, The making of a pen-drawing: size; on wash and half-tone: stronger contrast. read
- Graphic Design and Print Production Fundamentals (BCcampus, CC BY), https://archive.org/details/GraphicDesignAndPrintProductionFundamentals, chapter 5 Pre-press: screens, resolution, ink limit, trapping, preflight. read
- Clip Studio, series on manga tone (JA), https://tips.clip-studio.com/ja-jp/articles/1019: 600 and 350 dpi, bleed, two-level file, tone for print, grey for web. read through a tool
