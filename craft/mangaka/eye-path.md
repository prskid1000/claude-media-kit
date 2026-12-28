---
id: mangaka/eye-path
roles: mangaka, critic, designer
formats: manga, webtoon
steps: storyboard, review
when: Readers go to the wrong panel or miss a line, or you check the way of the eye over a page.
gist: The eye goes from bubble to bubble and stops at faces: lay the bubbles as one curve from entry to exit corner and put the key picture on it.
words: eye path, reading order, gaze, guide, wrong order, lost, skipped, s-curve, z-path, direction, look, guidance
see: mangaka/bubbles, mangaka/panel-layout, mangaka/panel-links
---
## Why
Saito: the reader follows the bubbles first, the art second. In a well-read hit series the bubbles draw a clean S and the face to be seen lies between two of them, where every reader passes. Eye tracking adds: at the start and end of a spread readers jump over it, drawn to faces, figures, bubbles and the middle; in between they follow the rows. So the spread is seen as a whole once, and secrets are not safe there.

A teacher's order of pull (Manzemi, not a test): words in bubbles; words outside them, sound words and mood marks; handwriting; then the picture.

## Do
- Entry corner: top right in right-to-left books, top left in left-to-right. Exit: bottom, other side. First bubble near the entry, last thing near the exit.
- Draw one line through all bubbles and key faces. It should bend, never go back or cross itself.
- Shortest way wins: short hops between bubbles, no long jump over an empty picture.
- Key face or object on the line between two bubbles, not beside it.
- Lead with lines inside the picture too: a look, an arm, a road, rain, a speed line, the tail of a sound word, all pointing to the next panel.
- Let people who move forward go in the reading direction; against it reads as return, resistance or looking back (Natsume, for right-to-left; mirrored for ours [ours]).
- Keep important lines off the binding side: Matsui saw a name overlooked there; a small line before it can fetch the eye.

## Avoid
- A striking face or black shape just before the exit when it gives the end away: 13 of 22 readers in one tested spread looked at its tall wordless last panel before they had read the panels leading to it.
- Nearly aligned walls. In tests a plain grid was read in rows by about 91 to 94%; a full-height panel beside a stack turned most readers (91 of 145) down the stack; wider gaps and overlaps also broke the row.
- All heads looking the same way off the page.

## Decide
- Tall panel beside a stack: put the tall one first in reading order, on the entry side; the other way round, let bubbles lead down the stack.
- Eye tracking of real comics (Omori, cited by Cohn) saw more row reading there than the number test: experts disagree, so do not hang a plot point on it.

## Example
Left-to-right talk. Man top left says "It is closed." Bubble 2 sits lower and right, over the counter; between both his hand slides a key. The eye must cross the key. Bubble 3 is at the woman, right, her gaze down to the next row.

## With our tools
`at` sets each bubble; leave none to the automatic place on key pages. The kit refuses a bubble that stands above the one before it, but does not see the path over the page.
Test: `out/<page>.place.json` holds the bubbles; list them in order and see whether the path jumps back.
MISSING: the path drawn over the name.

## Checks
- Does the line through the bubbles run from entry to exit without crossing itself?
- Does the most important face or thing lie on that line?
- Do looks and movements point to the next panel, unless the story wants a stop?

## Sources
- Jump manga school, lecture 3, Saito Yu, deputy editor of Weekly Shonen Jump (JA), https://jump-manga-school.hatenablog.com/entry/03: bubbles first, S-curve, face between bubbles. read; his full list of five is a picture, not read
- Mikkonen and Lautenbacher, Global Attention in Reading Comics, https://imagetextjournal.com/global-attention-in-reading-comics/: jumps at start and end, faces and bubbles, 13 of 22. read
- Cohn 2013, Navigating Comics, https://www.frontiersin.org/articles/10.3389/fpsyg.2013.00186/full: 94%, 91 of 145. read, last part not
- Cohn and Campbell 2015, Navigating Comics II, https://www.visuallanguagelab.com/P/NCHC_pagelayouts2.pdf: 91% in the grid, gaps and overlap, Omori. read
- Jump manga school, lecture 6, mangaka Matsui Yusei (JA), https://jump-manga-school.hatenablog.com/entry/06: binding side. read
- Natsume Fusanosuke, The Functions of Panels in Manga, transl. Holt and Fukuda, https://www.japanesestudies.org.uk/ejcjs/vol21/iss2/holt_fukuda.html: direction. read
- Oekaki Zukan, panel layout and eye path (JA), https://oekaki-zukan.com/articles/16236: sound words on the reading line. read
- Manzemi question box, too much text (JA), https://manzemi.net/lesson/2617: order of pull, short way. read
