---
id: mangaka/double-spread
roles: mangaka, designer, critic
formats: manga
steps: storyboard, make
when: You plan a picture over two pages, or judge two facing pages as one picture.
gist: Every two facing pages are one picture; spend the full two-page image only where the story opens up, and keep the fold free of faces and words.
words: double page, spread, two pages, mihiraki, gutter, fold, binding, big picture, climax, facing pages
see: mangaka/page-turn, mangaka/rhythm, inker/blacks
---
## Why
The reader holds two pages open and judges both at once. Natsume shows tension gathering toward the foot of the first page and opening at the head of the second. The full picture over both pages is the strongest release a book has, and weakens with each use.

## Do
- Plan every spread as one: one big moment, tension on the first page, opening on the second, or the turn after it.
- Full spread for: the place where the story changes size (first sight of the enemy fleet, the empty house), the climax, never for a pose only.
- Cheaper form: only the top row runs over both pages, the lower rows go on normally (Shogakukan).
- Compose with a direction: entry side small and dense, exit side open or the other way, a movement crossing the fold with the reading.
- Faces, hands, bubbles and small vital things stay off the fold; sky, floor, smoke, body mass may cross.
- Pages before and after it: quieter, smaller panels.
- Balance black over both pages (`inker/blacks`).

## Avoid
- Two spreads close together. Two loud single pages facing each other.
- A spread with a centre and nothing else to discover: it is turned in a second. Give the second look something: a tiny figure, a reaction, the thing planted earlier.
- Bubbles over both pages whose order is unclear.

## Decide
- Must the reader stop? Spread. Must he only notice? Half page. Must he hurry? No.
- Reader mostly on a phone: a spread shrinks to half size or is split. Make both halves work alone, or use two tall bleeds instead.

## Example
Chapter on a flood. Four pages in narrow strips: gauge, sandbags, radio, bucket. Turn. Both pages: the village as an island seen from the hill, tiny on the exit side the sister's yellow (in ink: only white) boat. One line of text at the entry corner. Next page: her brother's wet shoes.

## With our tools
Draw the art once, wide (3 to 2.1 for our page shape), cut it in half with `media.py image crop`, and give each page a `splash` layout with `bleed` and its half as `art`. Same tone settings, and check the seam in a joined view.
MISSING: a real spread type in the page file (one art, two pages, fold zone in which lint refuses bubbles and heads; one tone screen running through the fold).

## Checks
- Side by side, do the two pages read as one design with one biggest moment?
- Is the fold free of faces, hands and words?
- Is each two-page picture earned by calmer pages before it?

## Sources
- Natsume Fusanosuke, The Functions of Panels in Manga, transl. Holt and Fukuda, https://www.japanesestudies.org.uk/ejcjs/vol21/iss2/holt_fukuda.html: tension and opening over the spread. read
- Shogakukan manga course 5: panel layout, part 2 (JA), https://shincomi.shogakukan.co.jp/training/005.html: full spread or top row only, binding side. read
- Shogakukan manga course 4: panel layout, part 1 (JA), https://shincomi.shogakukan.co.jp/training/004.html: judge by two pages. read
- Clip Studio Tips, mannygart, paneling for webtoon and print, https://tips.clip-studio.com/en-us/articles/9420: keep key things off the fold. read
- Mikkonen and Lautenbacher, Global Attention in Reading Comics, https://imagetextjournal.com/global-attention-in-reading-comics/: spread seen as a whole. read
