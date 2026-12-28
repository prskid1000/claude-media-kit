---
id: inker/value-plan
roles: inker, mangaka, artist, critic
formats: manga, webtoon, anime
steps: storyboard, make, review
when: You choose which areas of a panel or spread become black, grey or white, before inking.
gist: Try several tiny versions of the same drawing in black, white and one grey, let one note lead, and ink only the version that reads best.
words: value sketch, notan, thumbnail, dark and light, contrast scheme, trial, variants, composition of tone, dominant, focus, plan
see: inker/blacks, inker/order, inker/light, mangaka/double-spread
---
## Why
The same lines can carry many patterns of dark and light; the first is seldom the best. A trial costs a minute, a wrong finished page a day. Dark and light as design is another thing than shadow (Dow): it is chosen for the picture, the lamp only helps.

## Do
1. Reduce the drawing to thumbnail size, only big shapes.
2. Fill it in black and white alone, at least three different ways. Then add one grey (Dow). Beginners stay with three values; four is about the most a pen carries, and the more black a picture has, the more greys it can bear (Maginnis).
3. Choose the leader: one principal dark or one principal white. Never two darks, or two whites, of equal size and force.
4. Echo it: a few small darks near by, small whites inside the dark mass.
5. Strongest contrast at the thing the story is about, not at the edge.
6. Keep the chosen trial beside you until the page is done.

**From a photo or a full-tone picture** (Maginnis works out three):
1. Find where the story is. Look for the one place where a dark meets a light there: that is the leading note.
2. Make the light beside it pure white and the dark full black, even if the photo shows two greys.
3. Lift large dull areas (lawn, roof, sky) to white with a hint of texture; true greys there make the page heavy.
4. Soften what is strong near the edge: shop front, eaves, tree. If a thing only disturbs, leave it out.
5. Shade one side of the main body; let the ground behind the lit side go darker.
6. A figure or cart at the meeting point of the lines, last.

## Decide
Schemes to try, after Maginnis (the moods are [ours] but for the restful third):
- black against white, grey around both: most brilliant, for the hit
- black inside grey, few whites: evening, weight
- even steps from dark to light: space, calm
- grey and white, parted by a narrow black: clear, daylight
- nearly all grey and white, one tiny black: it draws the eye at once
Nothing has a fixed value: windows, hair in light, night sky may be light or dark by what stands next to them. In a series the person's fixed marks stay (`inker/flow`); change the ground.

## Example
Father at the door, son at the table. Trial 1: dark room, bright door; the father is the event. Trial 2: white room, black door; he is a threat. Trial 3: both grey, the empty chair white; it is about the mother. Same lines, three stories.

## With our tools
No GPU, Pillow, in your own script: `im.convert("L").resize((200, h)).point(lambda v: 0 if v < a else 150 if v < b else 255)`. Take a, b = 60, 160; 90, 200; 120, 220: three trials from one sketch; `look.py board` lays them side by side. For other designs fill areas by `image mask`. Put the winner into the `picture` text by thing and place: "wall behind him solid black, table and floor white, only the door grey".
Raw panels of our test books (share darker than 30% / lighter than 80%): first book 77 to 84% and 1 to 2% on four pages, almost no white; the later two 3 to 77% and 6 to 89%, page differing from page.
MISSING: this strip and these shares on the critic's sheet.

## Checks
- Were at least three trials made for the key panel of the spread?
- Is there one leading dark or white, clearly bigger than the next?
- Does the strongest contrast lie on the thing that matters?
- Does the finished panel, shrunk, still match the chosen trial?

## Sources
- Dow, Composition (1913), https://www.gutenberg.org/ebooks/45410, chapters VIII to XII: two values, many variants of one line design, then three. read
- Maginnis, Pen Drawing (1903), https://www.gutenberg.org/ebooks/17502, chapters IV to VI: principality, schemes, no absolute value, trials; V: values from photographs. read
- Crane, Line and Form (1900), https://www.gutenberg.org/ebooks/25290, chapter VIII: black, white and tint as design. read
