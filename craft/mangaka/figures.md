---
id: mangaka/figures
roles: mangaka, writer, producer, editor, critic
formats: manga, webtoon
steps: script, storyboard, review
when: You need numbers: panels, words, pages or minutes for a page, chapter, volume or episode.
gist: Plan with the middle of what is published, five panels and eight short texts a page, and leave it only with a reason you can say.
words: how many, count, panels per page, words per page, pages per chapter, length, minutes, statistics, average, estimate, size, splash, webtoon panels
see: mangaka/name, mangaka/panel-layout, mangaka/rhythm, mangaka/webtoon-scroll
---
## Why
Numbers do not make a page good. They show early that a chapter is too long, a page too full, or that every page is an exception.

## Do
**A page** (counted on 15,607 Japanese pages)
| Panels | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9+ |
|---|---|---|---|---|---|---|---|---|---|
| % of pages | 2.9 | 3.6 | 8.5 | 17.0 | 24.0 | 21.3 | 13.2 | 6.8 | 2.8 |

- Three pages in four hold 4 to 7. A single-panel page comes about once in 34; a panel over both pages, 237 in 81,887.
- Largest panel 35% of the panel area. Shapes: 43% wide, 35% tall, 22% near square.
- Text: 8 blocks, 92 Japanese characters; nine pages in ten stay under about 190. Do not convert to our languages; compare your own pages.
- Face against panel: small 13%, medium 41%, close 34%, very close 13%. No person at all in 17% of panels.
- Gaps on a small book: 2.8 mm between rows, 1.5 inside a row.
- Publishers: Shogakukan at most 8 panels, about 5 for calm reading; Jump about 6 panels and 10 texts (Manzemi's count).
- Older books were calmer or denser: one famous author went from 3.5 panels a page (1947) to 7.25 (1983).

**Page shape:** three full rows are each near a cinema screen (2.25 to 1); four rows are 3 to 1; three rows cut in half give near squares.

**A chapter**
| | |
|---|---|
| Weekly, 19 pages | about 114 panels, 50 bubbles in Matsui's plan |
| Short work, 30 pages | 120 to 180 panels, 5 to 7 striking pictures, 1 to 3 episodes |
| Very hard views | 1 or 2 |
| 32 pages in four parts | 6, 14, 8, 4 in a known world; 10, 14, 6, 2 when the world must be learned |

**Time:** 2 pages for a film minute; 30 pages are about 15 minutes, 200 pages a 100-minute film.

**Scroll:** about 80 panels an episode; one point a window; 2 or 3 small panels in everyday talk; big moment 1.5 to 2 windows, a truth 2 to 3.

## Avoid
- Averaging: five on every page is monotone, although each page is "normal".
- Making pages empty for the phone everywhere: with 3 or 4 large panels a page the key panel no longer stands out (advice in Okazaki's notes).

## Decide
- Chapter too long: cut an episode first, then double panels, then words. Never the pause before the peak.
- Page over 7 panels: only for search, nerves, comedy or a list.
- Phone readers first: 3 to 5 panels, larger letters, and the lead at half a page or more.
- Mostly close faces? Compare with the 47% above, then add places, hands and one full figure a spread.

## Example
Script of six minutes: 12 pages. At 5 panels: 60. Two pages get 1 and 2 panels, two get 7. Text blocks: 12 x 8 = 96 as the ceiling; the draft has 130, so a quarter goes before the first row is drawn.

## With our tools
`manga.py lint` holds 1 to 7 panels a page (24 a scroll strip), 8 texts, 25 words a bubble, letters from 26. These are fences, not targets.
MISSING: these counts for the whole chapter in one table (`manga.py strip`).

## Checks
- Is the chapter's sum of pages, panels and texts written before the name?
- Does each page outside 4 to 7 have a reason?
- Do panel counts change from spread to spread?

## Sources
- MangaForge, layout and name guides measured on Manga109-s, https://mangaforge.jp/guides/manga-panel-layout/: all counted figures. read; a tool maker's counting
- Manzemi lesson 5 and others of the name course (JA), https://manzemi.net/lesson/416: Jump and older counts, page shapes, minutes, parts. read
- Shogakukan manga course 4 (JA), https://shincomi.shogakukan.co.jp/training/004.html: 8 and 5. read
- Jump manga school 6, Matsui (JA), https://jump-manga-school.hatenablog.com/entry/06: bubbles, hard views. read
- Tatelab textbook (JA), https://tatelab.sorajima.jp/textbook , and Mannavi (JA), https://mannavi.net/19105/: scroll. read
- Okazaki Tsuku, collected notes (JA), https://note.com/okanote/n/n3b8dd690b484: phone counts and their price. read
