---
id: inker/print-and-screen
roles: inker, mangaka, keeper, critic
formats: manga, webtoon
steps: make, release
when: You choose resolution, smallest line, dots per inch, or see moire, broken lines or fuzzy edges.
gist: Fix the final size first; print gets pure black and white with one dot screen, screens get smooth grey; never resize a page that has dots.
words: print, screen, dpi, resolution, moire, thin lines vanish, reduction, export, 600 dpi, grayscale, phone, kindle, fuzzy
see: inker/tone, inker/order, mangaka/webtoon-scroll
---
## Why
Ink that is fine at full size closes up or breaks when reduced. Dots are a pattern: with a second pattern, such as a pixel grid, a smoothing filter or another dot screen, they make a third one nobody drew. Page and canvas sizes: `research/manga.md`, "Size presets".

## Do
- Two masters: a print page (dots) and a screen page (greys), both from the same grey master.
- Print tone: 60 to 70 lines at 45 degrees; finer ones may clog (Futaba). Many small printers advise 60 until you know better (Nanairodo).
- For dots use pure two-level black and white, no soft edges on dots; soft grey painting is a file of its own kind. Mixed files need the printer's advice.
- Smallest line: Martin says under about 0.3 mm on the original (printed at about 60%) is unsafe, and 0.7 mm the least gap between lines. A Japanese plate maker gives about 0.3 mm at printed size (summary only), about twice as careful. Be safe for all that matters, let only air be thinner.
- Test: reduce a page to the real size, print one on paper, look at arm's length.
- Phone: whole page about a hand wide; check faces and smallest letters there.

## Avoid
- JPEG for line art, sharpening after the dots, a page scaled "to fit" by the reader program or printer.
- Judging moire from the screen: printed results differ, and the other way round.

## Decide
- Only screen readers: no dots at all; a grey can look like tone by flat steps and hard edges.
- Dots wanted on screen as a style: make them large, at least 5 px (`research/manga.md`), only on big areas, at the exact pixel size delivered.
- Unknown printer: ask for dpi, lines, bleed before the tone step.

## Example
Page 182 mm wide. Print: 600 dpi = 4300 px, 60 lines = 10 px a dot. Screen: the same grey master at 1600 px, no dots, flat grey steps with hard edges.

## With our tools
Our page 1600 px for 182 mm is 223 dpi, 446 with `scale` 2, 670 with 3. A 0.3 mm line is 2.6 page px. For print set `scale` 3 and `dot` 3.7 (60 lines); for screen build again without `tone`.
`inches` must match the real width, else all sums are wrong.
MISSING: two outputs from one book ("print" and "screen") in one command; a warning for lines thinner than the limit; 1-bit export.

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
- Motoso, notes on tone in manga (JA), https://scrapbox.io/motoso/%E6%BC%AB%E7%94%BB%E3%81%A7%E3%83%88%E3%83%BC%E3%83%B3%E3%82%92%E4%BD%BF%E3%81%86: grey for e-books and web. only summary seen
