---
id: mangaka/order
roles: mangaka, writer, critic
formats: manga, webtoon
steps: all
when: You start a chapter or a page and want to know what comes next and which card to open.
gist: Decide in the name, not in the art: spreads, turns, big panels, bubbles and cameras are settled and passed before one panel is drawn.
words: start, workflow, steps, process, first, plan, chapter, pages, begin, checklist, how to make a manga
see: mangaka/name, mangaka/name-review, mangaka/flow, mangaka/opening, inker/order
---
## Do
**A. Plan (words)**
1. Read the script twice: once as a reader, once from the peak backwards. Mark the one or two moments to be remembered (Miwa plans back from them).
2. One sentence per scene, with a full stop: who does what, and what is different after it. No sentence, no scene.
3. Count pages, panels and texts (`mangaka/figures`). Speak all dialogue aloud with a clock. Manzemi's measure: about two pages for a minute of film. Too long: cut an episode, not the pauses.
4. Put the scenes on numbered page pairs as movable notes; give each turn its moment (`mangaka/page-turn`) and each spread a force from 1 to 5 (`mangaka/rhythm`).
5. Give the first page its own work session (`mangaka/opening`).

**B. Name (rough pages, whole chapter)**
6. First pass, understood: plain row sheets, two for each finished page, real words in real bubbles (`mangaka/name`).
7. Floor plan of each place; where the camera stands (`mangaka/camera`, `mangaka/backgrounds`).
8. Second pass, staged: the big panel, sizes, silence (`mangaka/panel-layout`, `mangaka/time-and-silence`); talk (`mangaka/talk`), fights (`mangaka/action`).
9. The eye through bubbles and faces (`mangaka/eye-path`, `mangaka/bubbles`), then every gap (`mangaka/panel-links`).
10. A reader without the script retells it; correct; pass (`mangaka/name-review`).

**C. Pages**
11. Draw the scene's wide panel, then key faces, then the rest; compare neighbours (`mangaka/consistency`).
12. By hand the order is borders, figures, background, effects, finish; blacks and tone over the whole spread (`inker/order`).
13. Sound words, planned since step 6 (`mangaka/sound-words`).
14. Read at phone and print size; then `mangaka/tells`.

## Decide
- Whole chapter step by step, or page by page? Step by step: a fault then shows before the art (Shogakukan). Page by page only when the name has passed.
- Webtoon: steps 4 and 8 become scroll distances (`mangaka/webtoon-scroll`, `mangaka/scroll-recipes`); about 80 panels, key scene first.
- No time for all: never cut 6, 9 and 10. A name lives by readable intent, not by nice drawing (Tatelab).
- Stuck in the name: ask which of three is weak: idea, order of events, or staging (Jump 8). Then go back to 1, 4 or 8.
- A fault in step 14 that lies in the name: change the name, do not draw the panel again.

## With our tools
`manga.py plan`, `lint`, `page` without art = steps 6 to 10, no GPU time. `draw`, `heads`, `pick`, `page` = 11 to 13. `book` last.
MISSING: two facing pages in one picture; join the two PNG files with `media.py image stitch`.

## Checks
- Does a passed name with real words exist for every page before its first drawing?
- Is the memory moment named, and has it the biggest picture of its scene?
- Can each scene be said in one sentence that ends with a change?

## Sources
- Shogakukan manga course 2 (workflow), 12 and 16 (episodes, structure) (JA), https://shincomi.shogakukan.co.jp/training/: order of work, notes over numbered pages. read
- Manzemi lessons 3 to 9 on the name (JA), https://manzemi.net/lesson/379: row sheets first, scene as a sentence, reading aloud, two pages a minute. read
- Jump manga school, lecture 8, editors' round table (JA), https://jump-manga-school.hatenablog.com/entry/08: idea, structure or staging. read
- Tatelab textbook: Atsushi's name method; a name others can work from (JA), https://tatelab.sorajima.jp/textbook: script twice, 80 panels, readable intent. read
- Mannavi, mangaka Miwa Yoshiyuki on his work (JA), https://mannavi.net/15534/: pages planned from key scenes. read
