---
id: mangaka/name
roles: mangaka, writer, critic
formats: manga, webtoon
steps: storyboard
when: You write the first rough pages (name) from a script.
gist: Write the name in three plain rows with real words in real bubbles; make it understood first, exciting second.
words: name, storyboard, rough, thumbnail, draft, three rows, layout first, words, page plan, nemu
see: mangaka/name-review, mangaka/panel-layout, mangaka/bubbles, mangaka/page-turn
---
## Why
The name is a working plan for editor and artist. Manzemi splits it like film work: first the scenes exist, then comes staging. Beginners do both at once, get stuck, and hide unclear scenes under wild layouts. Its author's verdict: plain panels beat showy ones.

## Do
- Work on a spread, small, as the reader holds the book. Small paper also shows when text and panels are too fine.
- First pass: three full-width rows per page, one clear beat per row. No tall panels, no leaning walls.
- Only what a talk with the editor needs: borders, bubbles, final words, simple figures that show who stands where. Rough faces are enough, but give key faces their expression: Urasawa found names with empty circles took the life out of the work (only seen in a summary).
- Say in one line what each panel is a picture OF. Saito: new artists draw panels about which the editor must ask what they show.
- One panel or line does several jobs (Matsui: place, person and threat in one picture), so fewer panels are needed.
- Cut words: Matsui counts about 50 bubbles in a weekly chapter and takes about 3 characters out of each.
- Decide the big panel of the spread first, then fit the others around it. Drawing from the first panel on in order is one cause of flat layouts (Okazaki's notes).
- Cut text to two thirds, at times to half: shorter words, nothing the reader knows (Manzemi). Say all lines aloud first.
- Neighbouring panels differ in framing; four pages between two like pictures. Five to seven striking pictures in 30 pages are enough, the rest plain.
- Write beside the panel what a sketch cannot show: who, which feeling, which prop.
- Second pass: join two beats into one row, open one, delete one. Keep the first version.

## Avoid
- Starting a talk with the topic in panel 1 and the answer in panel 2 when both fit in one: wasted panel, slow start (Urasawa).
- Everything large, bleeding and close: the sign of having no reason for size (Manzemi). A key scene may be small on purpose.
- Planning the art and leaving words "for later": there will be no room.

## Decide
- 3 or 4 rows? Begin with 3; from 3 you can go to 4, back again the panels get squeezed (Manzemi).
- Panels a page: published pages mostly 4 to 7, 5 most often; Shogakukan's course says at most 8, about 5 for a calm read; Jump counted about 6. Okazaki's notes give 3 to 5 for phone reading. The content decides.

- The story will not end: draw the last scene first, then the road to it. At most three episodes in a short work.
- Three rows here, four on the facing page: enough change for a spread.

## Example
Script: "She finds the shop empty." Row 1: door pushed open, bell swinging, her hand. Row 2: she from inside, small, shelves bare. Row 3: her eyes find one jar left on the counter. Second pass: row 2 grows to half the page, row 1 shrinks to a strip.

## With our tools
`manga.py plan <project> <page> steady-3`, words in, `page` without art. Change the layout only in the second pass. Copy the page file before (`pages/001.json` to a `pages-v1` folder).

## Checks
- Is the subject of every panel sayable in one line?
- Are the final words in the bubbles, and do they fit?
- Would the page still be understood in three plain rows?

## Sources
- Manzemi lesson 3: name and panels (JA), https://manzemi.net/lesson/379: three-row method, small spread, staging later. read
- Manzemi lesson 4: name basics (JA), https://manzemi.net/lesson/407: what a name must contain, copies kept. read
- Manzemi lesson 5: panel counts (JA), https://manzemi.net/lesson/416: rows and panel counts. read
- Jump manga school, lecture 6, mangaka Matsui Yusei (JA), https://jump-manga-school.hatenablog.com/entry/06: 50 bubbles, one panel with several jobs. read
- Jump manga school, lecture 3, Saito Yu, deputy editor of Weekly Shonen Jump (JA), https://jump-manga-school.hatenablog.com/entry/03: what is this panel a picture of. read; his full list of five is a picture, not read
- Okazaki Tsuku, collected notes on panel layout (JA), https://note.com/okanote/n/n3b8dd690b484: big panel first, phone counts. read; one artist's notes from many teachers
- Urasawa Naoki's demonstration of a talk scene, reported by Real Sound (JA), https://realsound.jp/book/2023/06/post-1354108.html: getting into the talk. read; the video itself not seen
- MangaForge, panel layout measured on 15,607 Manga109 pages, https://mangaforge.jp/guides/manga-panel-layout/: 4 to 7 panels. read; a tool maker's own counting
- Shogakukan manga course 4: panel layout, part 1 (JA), https://shincomi.shogakukan.co.jp/training/004.html: 8 at most, about 5 for calm. read
- Manzemi question box, composition; too much text (JA), https://manzemi.net/lesson/2576: framing, striking pictures, cutting. read
- Manzemi lessons 8 to 10 (JA), https://manzemi.net/lesson/379: lines aloud, last scene first, few episodes. read
- Tatelab textbook, a name others can work from (JA), https://tatelab.sorajima.jp/textbook: notes for what a sketch cannot show. read
