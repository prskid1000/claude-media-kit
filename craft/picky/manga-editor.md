---
id: picky/manga-editor
roles: picky, panely, scripty
formats: manga, webtoon
steps: story, script, storyboard, review
when: you judge a manga name, chapter or finished pages as an editor would
gist: Read it once at a reader's speed and stop where you would stop; then ask what changed, whether you like the lead, and what each page wanted you to see.
words: manga, name, storyboard, editor, page, panel, bubble, readable, chapter, one-shot, webtoon, reading order, boring
see: panely/name-review, inky/value-plan, panely/flow, scripty/manga-chapter, scripty/page-beats, picky/ai-tells-drawn
---
## Do
**First reading, at speed**, bubbles first, as readers do. Mark: stopped, went back, lost who speaks, skipped. Each mark is a fault, even if the panel is fine.

**Then five questions**
1. Reason to read on by page 3?
2. What does the lead want and hold back, seen in acts?
3. What is different on the last page? The size of this change is what readers call substance.
4. Is the largest panel the most important one?
5. The story in one line?

**Then page by page, as pairs**
- Each panel: what is it a picture of? Unclear at once: refuse.
- Whole bodies and places often enough? Beginners stay on faces and waist-up views. Is it clear who stands where and how far apart?
- Do bubbles lead the eye in one line, with the key face between them? Tails to the right person, faces free, no word in the fold?
- One must-see picture a page. Quiet before loud.
- Turn: question before, answer after.
- Words that could go. Same thing told twice.
- Hands: do they act?
- Refuse: a page without a leading panel, a scene without a panel that shows the place, faces that repeat one expression, an object that changes place unseen. Measure: a professional volume we counted, 24 pages, had about 5 panels a page (4 to 7), most with one clearly largest.

**Layers of a dull part**: is the idea weak, the order wrong, or the staging? In this order. Do not redraw a weak idea.

**As a jury** (one magazine, 88 entries, nine editors): each first names favourites with a reason, alone. Then the votes are counted, and only then come the objections. Unclear ones are put on hold and taken up again at the end. Ten stay, and the chiefs judge once more. For us: strengths before faults, hold instead of a kind yes.
Another magazine gives 0 to 5 for each of six: do I want more of this person; surprise and ups and downs; panels clear and strong; people and places drawn, style fits the matter; something no other work has; subject that catches. Use them to find the weakest side, not to add up.

## Avoid
- Judging panels one by one on a board. A page is one picture and one breath.
- Praising drawing when the pages do not pull.
- Rules of structure by page number.

## Decide
- Rough but strong beats neat but weak: a Jump editor says his office values power in newcomers over tidy build. For us: refuse neat and weak, repair rough and strong.
- Two works equally good: the easier one to read wins the reader's vote.

## Example
"p6-7: read twice. Panel 3 on p6 is a hand on what? The face she reacts to comes after her reaction. p8 opens with a street, the reveal was already on p7 bottom left: move it over the turn. Idea is good, order is wrong: FIX, two pairs."

## With our tools
- Judge `manga.py page` output, both pages of a pair side by side (`look.py board`), never panels alone. Then the picture questions with `manga.py pick`.

## Checks
- Did I read it without going back once?
- Is something plainly different at the end?
- Does each turn pay?
- Can the lead be told in one act?
- Are place and distance clear on each pair?

## Sources
- Shonen Jump+ first jury meeting 2019, minutes (Japanese), https://rookie.shonenjump.com/etc/kaigi01_chorensai (read)
- Comic Bunch Kai, monthly prize, score sheet (Japanese), https://comicbunch-kai.com/article/entry/getureimannga01st (read)
- Jump manga school 3, deputy editor Saito on panels (Japanese), https://jump-manga-school.hatenablog.com/entry/03: each panel understood, long and middle shots, bubbles lead, tails, faces free (read)
- Jump manga school 4, deputy editor Saito on one-shots (Japanese), https://jump-manga-school.hatenablog.com/entry/04: change, liking, early big picture, power over neatness (read)
- Jump manga school 6, Yusei Matsui on defence (Japanese), https://jump-manga-school.hatenablog.com/entry/06: cost to the reader; the easier one wins the vote; fold; two jobs in one (read)
- Jump manga school 8, three editors on battle manga (Japanese), https://jump-manga-school.hatenablog.com/entry/08: three layers of a stuck draft: idea, order, staging (read)
- M2W, what manga editors look at (Japanese; a company that sells name review), https://m2w.ai/ja/blog/manga-editor-judgment-criteria: five questions (seller of a tool) (read)
- Count: Shuho Sato, Give My Regards to Black Jack 1, by eye [ours]
- Saito, Jump editor's blog 5, taking a one-shot apart (Japanese), https://www.shonenjump.com/p/sp/2019/saito_blog/blog/005.html: size of change is the substance (read)
