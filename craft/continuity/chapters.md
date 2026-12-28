---
id: continuity/chapters
roles: continuity, mangaka, writer, keeper
formats: manga, webtoon, anime
steps: script, storyboard, make, review
when: A manga or webtoon goes on over several chapters, or panels are checked against the story
gist: Check the name for facts and hands, the ink for looks; keep a sheet of marks, rooms and terms that each chapter starts from.
words: manga continuity, chapter, volume, panel to panel, reference sheet, room plan, name check, terms, serial, same character later
see: mangaka/consistency, mangaka/name-review, continuity/series-state, continuity/story-days, continuity/wounds
---
## Why
Between two panels any time can pass, so the drawing must tell more than a film cut. A reader can also turn back and compare, as often as he likes.
## Do
START SHEET, one page, taken over from chapter to chapter:
- people: outline, hair, one mark with its body side, height against the others, age now
- clothes of this chapter and their state; wounds with their day
- each room once from above: doors, windows, bed, light; from where panels look
- things with a meaning: who has it now
- words: names, how each calls the other, places, spelling, special terms
- open questions, and who knows what
FOUR LOOKS
1. Script: facts, days, knowledge (`series.py facts`).
2. Name (rough page): who stands where; which hand; does the talk run in the order of the heads; can the time between panels be told?
3. Drawings: one person over all pages in a row; then one thing; then one room.
4. Lettering: right speaker, same terms, no word that contradicts the drawing.
After release: write into the sheet what was really drawn.
## Avoid
- Checking page by page only: slow drift shows in the row, not on the page.
- The newest panel as model for the next; go back to the approved sheet.
- Mirroring for the other reading direction: scar, writing, sword hand turn over.
## Decide
- Panel to panel, same moment: all matches. New moment: something shows it. New scene: first panel says where, who, when.
- Old chapter wrong and already read: keep the drawn version as truth; explain or never mention.
- Small far figure: outline and dark areas are enough.
- A changed design (new haircut): give it one panel where somebody sees it.
## Example
Chapter 3, page 5: Ravi's plaster sits on the left brow; in chapter 2 it was the right. The row of heads shows it on pages 5 to 7. The sheet says right. Only one panel is large: draw that one again, inpaint two small ones.
## With our tools
Per project `book.json`: `drawn` and `describe` are the fixed look; page files: `clothes`, `picture`. `look.py board` for the row of up to 16 panels. `manga.py lint` finds faults of files, not of story. Facts over chapters: `series.py fact` works when each chapter is a project of the series; `series.py check` reads only shot files, so panels are compared by reading.
MISSING: `before` and `after` in page files.
## Checks
- Did the chapter begin from the sheet of the last one?
- Is every mark on the same body side in all panels?
- Can one name the room and the time in the first panel of each scene?
- Is each name and term spelled one way?
## Sources
- 日本動画協会, 制作進行のマニュアル (2020), https://aja.gr.jp/jigyou/ikusei: scene table made from the storyboard and used to match earlier episodes (read)
- [Lowerated, Continuity in film](https://www.lowerated.com/post/continuity-in-film): marks, hands and days as the usual slips (read)
- [ours] start sheet, four looks; carried over from film to pages
