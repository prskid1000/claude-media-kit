---
id: inky/page-numbers
roles: inky, panely, posty, kitty, picky
formats: manga, webtoon
steps: design, make, review, release
when: You need the figure itself: pixels for a line, gap, letter or bubble, dot for lines per inch, tone steps, ink limit.
gist: At 1600 px for 182 mm: contours about 3 px, fine lines taper to 1 px, gaps 4 px, letters 26 px, 60 lines an inch with dot 3.7 at scale 3, five or six greys.
words: numbers, table, px, mm, pt, dpi, lpi, lines per inch, dot size, minimum line, gap, letter size, bubble size, ink limit, bleed, steps
see: inky/print-and-screen, inky/tone, panely/bubbles
---
## Do
**Page sizes.** Page px = mm x 1600 / page width in mm. B5 (182 mm, 7.17 in): 1 mm = 8.8 px, 1 pt = 3.1 px, 223 dpi. B6 book (128 mm, 5.04 in): 1 mm = 12.5 px, 317 dpi. File dpi = that x `scale`.

**Lines and gaps (B5)**
| Thing | mm | px |
|---|---|---|
| Contour that must be read on a phone | 0.3 | 3 |
| Fine lines: hair, lashes, folds, hatching, line ends | 0.1 to 0.2 | 1 to 2 |
| Least gap between strokes | 0.45 | 4 |
| Martin's limits, after his reduction to 60% | 0.18 line, 0.42 gap | 1.6, 3.7 |
| Panel border, bubble outline by the kit | 0.6, 0.9 | 5, 8 |

In 100 printed pages of a real manga the thin tenth of the lines measured 1.0 px, the middle 2.0, the thick tenth 3.2 (page 1414 wide). A script that made every line at least 3 px ruined our good drawings: never thicken fine lines.

Shown 1080 px wide, a 1 px line is mid grey, 2 px nearly black, 3 px black; at 800 px wide 2 px is dark grey and two lines need 3 px between them (measured).

**Dots: lines an inch = 1600 / inches / `dot`**
| Lines | B5 `dot` | B6 `dot` | Use |
|---|---|---|---|
| 30 | 7.4 | 10.6 | near, large, effect |
| 40 | 5.6 | 7.9 | near things, close-ups |
| 60 | 3.7 | 5.3 | normal, skin at 10% |
| 70 | 3.2 | 4.5 | finest that prints safely |

60 lines need `scale` 2, better 3. With `scale` 1 and a dot of 3.5 the grey swings by up to 4 points: visible waves (measured).

**`steps`: what a flat grey becomes (measured)**
| Grey | 5 steps | 8 | 10 |
|---|---|---|---|
| 5 | 0 | 0 | 0 |
| 10 | 0 | 12 | 10 |
| 15 | 20 | 12 | 10 |
| 20 | 20 | 25 | 20 |
| 30 | 40 | 25 | 30 |
| 40 | 40 | 37 | 40 |
| 60 | 60 | 63 | 60 |
| 80 | 80 | 75 | 80 |
| 90 | black | black | black |

Paint greys at 10, 20, 40, 60, `steps` 10; from 60 up rather black.

**If a printer cuts our soft dots to two levels** (`dot` 3.7): 20% becomes 16 to 23, 40% 33 to 45, 60% 55 to 67 with `scale` 2; about 18 to 22, 36 to 44, 56 to 64 with 3. It depends on where he cuts: ask for a proof strip of 10, 20, 40, 60%.

**Letters and room for them**
- 26 px = 8.4 pt = 3 mm, the least; 34 px = 11 pt, the usual.
- Finished bubbles on our pages, few measured: 4 to 6 words about 280 x 170 px, 7 to 10 words about 480 x 300. Leave this and 40 px round it calm: one plain value, no face, no point where lines meet [ours].
- Sound words: about 90 px high, white rim 5 px; on hatching or mid grey turn the ground plain first.

**Colour and press**
- Picture ppi at final size = 2 x the screen's lines: 175 lines need 350. Line and lettering 600 dpi, black and white.
- Ink total: printers set 240 to 400%; 360 is usual for sheet-fed offset, less on uncoated paper. Never 400.
- Black type up to about 18 pt (56 px) prints over the colour in plain black; the limit is higher for thin or script letters, lower for heavy ones. Larger type and big black areas may get other inks under them.
- Colours that touch: offset overlaps them by about 0.08 mm, printing on bags and labels by up to 0.35; toner and inkjet need none. The printer does it.
- Bleed 3 to 5 mm. B5 printed as A5 = 81%: a 3 px line falls to 0.28 mm.

## Avoid
- "Hairline" width: 1/300 inch on an office printer, invisible on a plate.
- White hairlines and tiny white letters in mixed black: they fill, and a slipped ink gives a coloured halo.

## Checks
- Does book.json `inches` match the real page width?
- Is lines per inch written in the notes?
- `look.py strokes`: thick lines at least 2.5 times the thin ones, on the raw drawing and on the finished page?
- Was calm room for the longest bubble left before inking?

## Sources
- Graphic Design and Print Production Fundamentals (BCcampus, CC BY), https://archive.org/details/GraphicDesignAndPrintProductionFundamentals, 4.7, 5.2, 5.4: ppi rule, ink limits, type size, overlap, hairlines. read
- Gary Martin (rewrite by Anina Bennett), https://timetunnel.bigredhair.com/work/writing_samples/InkingBook.pdf, Reproduction: 0.3 and 0.7 mm, 60%. read
- Futaba, tone and moire (JA), https://futaba-dd.jp/dcguideline/tonemoire.html: 60 to 70 lines. read
- Clip Studio, tone for print (JA), https://tips.clip-studio.com/ja-jp/articles/1019: 600 and 350 dpi, 60 lines, bleed, 81%. read through a tool
- Measured: flat greys, lines and gaps through `manga.py`, 28 Dec 2026.
