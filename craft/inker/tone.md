---
id: inker/tone
roles: inker, mangaka, critic
formats: manga
steps: make, review
when: You add grey, dots or shading to black and white art, or a page looks dirty or grey.
gist: Tone names things and light in few flat steps; decide by hatching or by dots for each surface, never both, and keep faces nearly free of it.
words: screentone, tone, dots, halftone, grey, shading, gradient, dirty, muddy, dirty face, hatching, moire, lines per inch, scraping
see: inker/print-and-screen, inker/blacks, inker/depth, inker/texture
---
## Why
Tone is the third colour of the page. Too much of it makes all grey and hard to read (Miwa keeps it sparse). Where the line has already shaded a form, dots on top say the same again and give dirt.

## Do
- Lines and blacks must work without tone. Then ask of each tone: which thing or which light does it name?
- Few steps, clearly apart: about six from black to white are enough, printing flattens finer ones (Harper). Same thing, same step through the book.
- Skin: white, one light shadow. 60 lines at 10% is common for shade on people (Miwa, Clip Studio). Miwa also tones faces, 40 lines in a close-up and 60 elsewhere; ours stay freer because our dots are coarser [ours].
- Two dot sizes at most: coarse for near, large, for effect; fine for the rest. Miwa's base is 40 and 60 lines, Egaco 30 near and 60 far.
- Soft run of tone for sky, dusk, inner states; sand or cross-hatch patterns seldom, for a special surface or unease.
- Scrape: cut light out of tone (rim of hair, breath, speed). It takes the pasted look away. Keep the edge clean on hard things, frayed on soft ones: short hatching strokes, not a soft brush, which makes dots of grey.
- From a colour picture: skin back to white with only its shadow kept, hair pushed to real black with real white shine, contours drawn where only colour parted two things (Clip Studio).
- Leave one panel in each row free of tone [ours].

## Avoid
- Tone on tone with another line count or angle: false patterns. Same count, same angle, only another density, dots shifted so that they do not lie half on each other.
- Soft grey under dots, or grey and dots mixed in one print page: dots of dots.
- Dots in eyes and small faces.
- Tone to fill an empty panel.

## Decide
- Hatching or dots? Heavy, old, violent, handmade: hatch. Cool, city, skin, sky, light mood: dots. One surface, one means.
- Above about 60% dark: make it black (Egaco).
- Reader on a screen: smooth grey instead of dots (`inker/print-and-screen`).

## Example
School roof, noon. White uniform shirts, no tone. Hair black. Sky: soft run, dark at the top, scraped for one cloud. Shadow of the water tank: flat 40% across floor and both boys, one hard edge. Four decisions, done.

## With our tools
book.json `tone`: `dot` in page pixels, `steps`, `angle`. Lines per inch = width / inches / dot: 1600 / 7.17 / 7 = 32 lines at our B5 width, thus the coarse "near" size for everything, small faces too. For 60 lines take `dot` 3.7 with `scale` 3; try 40 lines with 5.6. More sizes: `inker/page-numbers`.
`steps` 5 gives 20% jumps: a 10% grey turns white, 30% becomes 40 (measured). For light skin shade set `steps` 10, and still paint only five or six greys.
Close view of our test page: dots over finished hatching on wool, wood and face; in the wide panel they fill the eyes. Cure now: ask the picture model for "clean lines, solid blacks, flat light grey, smooth plain surfaces", or leave `tone` out where hatching carries the panel.
MISSING, in order: dots only where a tone mask says so (faces and hatched areas free); dot size per panel or plane; scraped edges and soft runs.

## Checks
- Does every toned area name a thing or a light?
- Is there no surface with both hatching and dots?
- Are eyes and small faces free of dots?
- One angle, and one dot size per plane?

## Sources
- Mannavi, mangaka Miwa Yoshiyuki on his work (JA), https://mannavi.net/15534/: 40 and 60 lines, 10% on people, sparse use, layers kept few. read
- Egaco school, effect lines, blacks and tone (JA), https://comic.smiles55.jp/guide/12971/: 30 and 60, 60% rule, carving light from tone. read
- Futaba data manga guideline, tone and moire (JA), https://futaba-dd.jp/dcguideline/tonemoire.html: 60 to 70 lines, 45 degrees. read
- Nanairodo printers on moire (JA), https://note.com/nanairodo/n/nf68979f058e9: causes of false patterns. read
- Okazaki Tsuku, making art look less amateur (JA), https://note.com/okanote/n/nf6b85ebf50df: other patterns, scraping. read
- Harper, Drawing for Modern Methods of Reproduction (1894), https://www.gutenberg.org/ebooks/60972, Wash drawings: six tones, half-tone flattens. read
- Clip Studio, series on manga tone (JA), https://tips.clip-studio.com/ja-jp/articles/1019 (60 lines, 10% skin, same count and angle), https://tips.clip-studio.com/ja-jp/articles/1339 (from colour; skin shade kept at 30% strength). read through a tool
