---
id: inky/colour
roles: inky, arty, posty
formats: webtoon, manga, anime
steps: design, make, review
when: You colour a webtoon, cover or colour page, or colours feel random or muddy.
gist: Set a small palette and one light for the scene first, separate the person from the ground by value, then colour; never colour panel by panel.
words: colour, color, palette, flats, shading, cel, webtoon colour, saturation, night colours, mood, muddy, colouring, grading
see: inky/skin-drift, inky/light, inky/depth, panely/webtoon-scroll
---
## Why
In a scroll colour does what the page's black and white design did: it says at once new place, new hour, new mood. If each panel is coloured for itself, the scroll flickers.

## Do
- Colour line for the episode: one small swatch row per scene, in order. Neighbouring scenes differ, the peak has the strongest or the emptiest.
- Flats: each area closed, by exact value from the list; then one shade tint per base, hard edge. Hard-edged shade also reads better on a phone and repeats easily.
- **Table of colours per light**, before the first panel [ours]: rows skin, hair, each garment; columns day, evening, lamp, night; in each cell base and shade as exact values. Make a column by one tint for all rows: base x tint / 255 for red, green and blue apart, then correct by eye once.
- Skin: measured against the sheet in each panel (`inky/skin-drift`).
- Test in grey: person and ground must part without colour. Safest way in: take a grey plan that works, colour one grey at the same darkness, then the next (Dow).
- Warm light, cool shade, and the reverse: daylight beside a lamp turns the lamp's shadows blue and the day's shadows orange; a red fire greens them (Crane). Cool flat colours step back, warm ones come forward.
- One cool or one warm key; one colour rules by area, one small strong spot among greyed neighbours lights the group.
- Mix all from few colours: they hold together by themselves.
- Hours: morning long soft shadows; noon nearly white, short and hard; evening warm and long; night cool ground with warm lamps. Seasons by light and plants.
- Mood: less saturation behind for loss and threat, more for joy; the person keeps his colour. Slight softness behind for feeling; sharp when the place matters.
- Leave out: koma first filled a panel green, then left half of it white, and the longing came.
- Memory: paler or tinted, the same way every time.

## Avoid
- Black shade over all colours; airbrush glow on every edge; light from another side in each panel.
- Five strong colours in one window.
- Red against blue, equally strong, touching: part them by a dark or white line, or shift one (Crane).
- White gaps between line and flat: let the flat run about 2 px under the line.

## Decide
- Copying a scheme that works: note number of hues, darks of each, strength, area, share of black, white and grey (Dow).
- Looks wrong: it is hue, darkness or strength of one colour. Change one dial at a time, darkness first; then the area: the same colours clash in other amounts.
- Looks muddy: raise the difference of value, reduce the number of colours.
- Person is lost: change the ground, not the person.
- Colour of the lines: dark on faces and outer edges; tinted lines only for light, glow, far things [ours].

## Example
Hospital scene: pale green-white, only her yellow raincoat keeps full colour. She hangs it up. From that panel on no yellow in the scene, until the nurse brings the coat back.

## With our tools
Black and white book in colour: `manga.py colour`, colours of each person once in book.json `colours`, then `page --colour`; the order names only who is in the panel (`inky/one-pass`). Same colour list and light sentence in each prompt; `image match` to the scene's key panel afterwards; check the strip of all panels at thumbnail size.
MISSING: a colour table in the page file, checked against the panel.

## Checks
- Does the strip of the episode show each scene as one colour family?
- In grey, is the person still clear?
- Is the light warm or cool, and from one side, through the scene?
- Is the person's colour list kept, skin within 4 Delta E in the same light?

## Sources
- Tatelab, light tells time and season (JA), https://tatelab.sorajima.jp/textbook/AdxNSail: hours, seasons, one direction, warmth. read
- Tatelab, figure and background together (JA), https://tatelab.sorajima.jp/textbook/SZIkzYo7: softness and saturation of the ground. read
- LINE Manga blog, interview with webtoon artist koma (JA), https://line-manga.blog.jp/archives/20167474.html: white left in place of green. read
- Tatelab, scroll background staging (JA), https://tatelab.sorajima.jp/textbook/ljZoVzqq: memory by paler colour. read
- Nettoon, light and shade for webtoon, https://nettoon.one/color-lettering/lighting-and-shading-techniques-for-webtoons/: hard-edged shade, fixed tint. only summary seen
- Multic, colouring basics for comics, https://multic.com/guides/coloring-basics-for-comics/: colour line of an episode. only summary seen
- Dow, Composition (1913), https://www.gutenberg.org/ebooks/45410, chapters XIV to XVI: three dials, colour from a value plan. read
- Crane, Line and Form (1900), https://www.gutenberg.org/ebooks/25290, chapter X: key, proportion, dividing line. read
- Krita Manual, https://docs.krita.org/en/, Flat Coloring, Colorize Mask, Mixing Colors, Color Managed Workflow: flats under lines, grey surround. read
