---
id: panely/bubbles
roles: panely, scripty, picky
formats: manga, webtoon
steps: storyboard, make, review
when: You place speech bubbles, split long lines, or readers mix up who speaks.
gist: Bubbles are the reader's path: plan them with the picture, near the speaker, tail to the mouth, never on a face, in short breaths.
words: speech bubble, balloon, tail, dialogue, text, lettering, who speaks, too much text, order, covers face, line break, fukidashi
see: panely/eye-path, panely/name, scripty/order
---
## Why
Readers go to the bubbles before the art (Saito). A bubble's place decides what is seen, in which order, and how long the pause is. Placement rules and sizes for code: `research/manga.md`, "Bubble placement"; not repeated here.

## Do
- Who speaks first stands on the entry side. If bubbles cross, change the people's places in the drawing (Shogakukan).
- Close to the speaker; tail clear and aimed at the mouth. No sound exists here, so the tail is the only voice.
- Cut before placing: drop what is known, use shorter words; two thirds of the first draft is normal (Manzemi).
- Break lines at sense units. Split a long speech in two bubbles: the gap is the breath.
- Use height: higher comes earlier, a drop is a pause, a joined pair is one breath.
- Bubble size and air: a small line in a big bubble sounds lonely, tight text sounds pressed [ours].
- Words above a head are read before the person, words at the feet after him (Atsushi).
- Size of letters acts too: smaller for a mutter or racing thoughts, larger for a call or, in the middle of white, the closing line.
- Let one or two bubbles break the border into the next row to pull the eye, on purpose.
- Form has a tone: round calm; spikes loud, more and longer with the anger; shaky outline a trembling voice; a flash shape a shock kept inside; another outline for phone and loudspeaker; thought without a tail.
- Important words away from the fold and inside the safe frame.

## Avoid
- A bubble over face or hands; tail to an arm or into empty air.
- All bubbles in the upper corners in one row, like labels.
- Two people's four turns of talk in one panel.
- Explaining the picture.
- An outline thicker than the outer line of the figure beside it; heavy slanted letters. A real page has 1 to 2 px at 1414 wide, ours had 5 to 6.

## Decide
- No room: cut words, then split the panel, then crop wider. Never shrink letters first.
- Jump's old count gave about 10 text blocks a page (Manzemi), another count about 8 (`research/manga.md`): a limit of 8 is a sound warning, not a law. Silent pages lower the mean.
- Speaker off frame: no tail or a tail to the edge, and only when the voice is known.

- Scroll: a bubble of four lines or more is split; bubbles go right, left, right close to their speaker, and only the key line stands in the middle.

## Example
"I sold the house because of the debts, and I didn't want you to hear it from the neighbours." Bubble 1, high, his side: "I sold the house." Empty wall. Bubble 2, low, small, near the binding: "Before the neighbours tell you." The debts are a pile of letters in the drawing.

## With our tools
Write each speaker's side and the empty zone into `picture` ("free dark wall above her"). After `heads`, look: the check knows the measured head box only, so a hat, a brow or a hand can still lie under a bubble. In our unfinished test page 002 a bubble covers the brow and one eye of the only person in the panel; the kit said only "no head measured".
`join` for one breath, `off` for a voice from outside.
MISSING: bubble outlines with a living line; ours are perfect ellipses of one width.

## Checks
- Are the bubbles alone readable in the right order?
- Is every speaker certain without thinking?
- Is each face, eye line and working hand free?
- Can no bubble be cut further?

## Sources
- Jump manga school, lecture 3, Saito Yu, deputy editor of Weekly Shonen Jump (JA), https://jump-manga-school.hatenablog.com/entry/03: bubbles first, tails, off faces. read; his full list of five is a picture, not read
- Shogakukan manga course 6: bubbles and words (JA), https://shincomi.shogakukan.co.jp/training/006.html: near the speaker, swap people, breaks, split, safe frame. read
- Jump manga school, lecture 6, mangaka Matsui Yusei (JA), https://jump-manga-school.hatenablog.com/entry/06: fewer characters, binding side. read
- Manzemi lesson 5: panel counts (JA), https://manzemi.net/lesson/416: about 10 text blocks. read
- Natsume Fusanosuke, The Structure of Expressions in Manga, https://www.tcj.com/the-structure-of-expressions-in-manga/: outline carries mood. read
- Manzemi question box, too much text (JA), https://manzemi.net/lesson/2617: cutting. read
- Tatelab textbook: panels, bubbles and white; Atsushi's name method; everyday talk (JA), https://tatelab.sorajima.jp/textbook: over and under the head, zigzag, four lines. read
