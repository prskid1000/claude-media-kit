---
id: mangaka/order
roles: mangaka, writer, critic
formats: manga, webtoon
steps: all
when: You start a chapter or a page and want to know what comes next and which card to open.
gist: Decide in the name, not in the art: spreads, turns, big panels, bubbles and cameras are settled and passed before one panel is drawn.
words: start, workflow, steps, process, first, plan, chapter, pages, begin, checklist, how to make a manga
see: mangaka/name, mangaka/name-review, mangaka/flow, inker/order
---
## Do
1. Read the script once for the story, once from the peak backwards: mark the one or two moments the reader must remember. Miwa plans his pages back from the key scenes.
2. Give the pages out by spreads, not single pages: which moment stands after which turn (`mangaka/page-turn`).
3. Write one line per beat; choose the heaviest beat of each spread (`mangaka/rhythm`).
4. Name in three even rows, all bubbles with their real words (`mangaka/name`).
5. Second pass, staging: sizes, tall panels, bleeds, silence (`mangaka/panel-layout`, `mangaka/time-and-silence`).
6. Plan the camera and floor of each scene: a small top view, one side of the line (`mangaka/camera`, `mangaka/backgrounds`).
7. Trace the eye through bubbles and faces (`mangaka/eye-path`, `mangaka/bubbles`), then the joins from panel to panel (`mangaka/panel-links`).
8. Review: a reader without the script retells it; correct the name (`mangaka/name-review`).
9. Draw. First the scene's wide panel, then the key faces, then the rest; compare every new panel with its neighbours (`mangaka/consistency`).
10. Lines, blacks, tone over the whole spread: `inker/order`.
11. Sound words last, planned since step 4 (`mangaka/sound-words`).
12. Read the finished spreads at phone size and at print size, then the tells (`mangaka/tells`).

## Decide
- Webtoon: steps 2 and 5 become scroll distances: `mangaka/webtoon-scroll`.
- No time for all: never cut steps 4, 7 and 8. A weak drawing in a clear name reads; the other way round does not [ours].
- A fault found in step 12 that lies in the name: go back to the name, do not draw the panel again.

## With our tools
`manga.py plan`, `lint`, `page` without art = steps 4 to 8, costs no GPU time. `draw`, `heads`, `page`, `pick` = 9 and 10. `book` last.
MISSING: a view of two facing pages in one picture; until then join the two PNG files side by side (`media.py image stitch`).

## Checks
- Does a passed name with real words exist for every page before its first drawing?
- Is the reader's memory moment named, and does it have the biggest picture of its scene?

## Sources
- Mannavi, mangaka Miwa Yoshiyuki on his work (JA), https://mannavi.net/15534/: page plan from the key scenes backwards, words cut, figures before backgrounds. read
- Manzemi lesson 3: name and panels (JA), https://manzemi.net/lesson/379: three rows first, staging as a second pass. read
- Jump manga school, lecture 3, Saito Yu, deputy editor of Weekly Shonen Jump (JA), https://jump-manga-school.hatenablog.com/entry/03: clear panels, bubbles, camera pulled back. read; his full list of five is a picture, not read
