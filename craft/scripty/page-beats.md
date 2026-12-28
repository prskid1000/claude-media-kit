---
id: scripty/page-beats
roles: scripty, panely
formats: manga, webtoon
steps: script, storyboard
when: you divide a chapter into pages and decide what stands at each turn
gist: Ask at the bottom of the page before the turn, answer with the first panel after it; one must-see picture a page, the rest quiet for its sake.
words: page turn, mekuri, hiki, spread, bubble count, words per page, page plan, reveal, splash, pacing
see: scripty/manga-chapter, panely/flow
---
## Do
1. List pages in pairs as they lie open. Mark the pages that appear by a turn: in both reading directions the even ones.
2. Put on each turn: a reveal, an answer, an entrance, a change of place. Before it, last panel: a look out of the picture, half a word, a sound.
3. A weaker hook stands where the eye goes from one page to its neighbour.
4. Write one must-see picture for each page; give it the space. The four corners of an open pair carry most.
5. Pages before a big one: plain front views, small calm panels. The rest is saved-up strength.
6. Combine: one panel for two jobs, then use the space for size.
7. Shorten: take a few characters out of each bubble. A weekly chapter has about 50 bubbles; 3 characters each is a page of reading saved.
8. Mark who speaks first: that person stands on the side where reading starts.

Page script, one line a panel: `p4 | half page | Toma leans over the edge, mouth open | (no words) | sfx small`.

## Avoid
- The reveal at the bottom of the page beside the question: the eye has seen it already.
- Important words in the fold.
- Speech, thought and picture telling the same.
- Every page the same number of panels.

## Decide
- Scroll: replace the turn by a long gap or a tall panel. The answer must not share a screen with the question.
- Page count changes: check all turns again. A page removed moves every reveal behind it.

## Example
p5 last panel: Toma's hand cupped behind his ear; behind him, small, the old man lifts his hands. / turn / p6 first panel, full width: two palms meet, no sound word. p5 has six even panels, p6 has two.

## With our tools
- `manga.py plan` lists layouts; `"direction"` sets the reading side; `manga.py page` without art draws empty boxes: read this as the name, aloud, before drawing.
- MISSING: `manga.py lint` does not list which panels stand before and after a turn.

## Checks
- Is each turn page's first panel worth a turn?
- Can the reveal be seen from the page before?
- Is there one largest picture a page, and is it the most important one?
- Does any fact appear twice on one page?

## Sources
- Nobuhiro Watsuki in Jump SQ (Japanese), https://jumpsq.shueisha.co.jp/contents/manganogokui7/interview4.html: turn, four corners of the spread, one must-see panel, hooks across the pair (read)
- Jump manga school 6, Yusei Matsui on defence (Japanese), https://jump-manga-school.hatenablog.com/entry/06: plain pages before the big one, combining, fewer characters, 50 bubbles, the fold (read)
- Jump manga school 3, deputy editor Saito on panels (Japanese), https://jump-manga-school.hatenablog.com/entry/03: readers follow bubbles; each panel understood at once (read)
- M2W, what manga editors look at (Japanese; a company that sells name review), https://m2w.ai/ja/blog/manga-editor-judgment-criteria: size of panel is size of feeling (seller of a tool) (read)
