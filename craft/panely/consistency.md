---
id: panely/consistency
roles: panely, matchy, arty, picky
formats: manga, webtoon
steps: design, make, review
when: A person, costume, prop, hand or place changes from panel to panel.
gist: Recognise each person by silhouette, hair mass and one mark, write the state of the scene down, and judge every new panel beside its neighbours.
words: same character, off model, changes, clothes, hair, props, left right, continuity, drift, different face, scars, mismatch
see: inky/skin-drift, panely/tells, panely/acting, panely/backgrounds, matchy/order
---
## Why
In black and white there is no coat colour to help: people are known by outline, hair and dark areas. Readers forgive a loose drawing, they do not forgive the wrong hand or a coat that closes itself, because they then search for a meaning. In generated work changing faces, hair and glasses are among the first signs checkers look for.

## Do
- Design apart: two people who share scenes differ in height, head shape, hair mass and share of black.
- Faces: a child is short and round below the brows; an old face sinks, its lower parts sag; a strong one is square, its weight low (Tatelab).
- Put the cast on two axes, looks and temper: two in one corner are one person too many (Shogakukan). Stand all in one line and look.
- One strong mark each, visible from far, back and side.
- Scene sheet before drawing: who wears what, buttons, wet or dry, bag on which shoulder, what is in each hand at start and end, where the light comes from.
- Each `picture` text says: lamp or sun side and where the shadow falls, by the screen; whom or what each one looks at; where a wound or bandage sits, and if it is there yet. Left out, it was wrong in 10 tries.
- Age: name it with its lines, in face and hands (45, knotted hands). Grown women came out as girls. An age edit names first what stays (pose, eyes, cloth) and asks for a few thin lines only.
- A thing seen in several panels (robes, tools) is an asset with its own sheet, taken from its first good panel.
- Follow the thing: note from panel to panel in which hand the key is.
- Same person, other moods: keep distance of eyes, nose length, ears, brow shape; change lids, brows, mouth.
- Sizes: who reaches to whose chin. Check in every panel with two people.
- Compare by reading the panels of one person in a row, cut out, without the page.

## Avoid
- Using the last panel as the only model: faults add up (`research/manga.md`, "Character consistency").
- Mirroring a drawing to solve a layout: parting, scar, buttons and the acting hand change sides. A professional does flip a panel at times to make room (Miwa): only where nothing one-sided shows.

## Decide
- Small and far: silhouette and black areas suffice, drop face detail.
- Change is meant (cut hair, borrowed coat): show it once clearly.
- The key panel is right and a small one is wrong: repair the small one by inpaint; when the main face is wrong, draw again.

## Example
Two sisters: Reva tall, black bun, white shirt; Tuli small, light frizzy hair, dark dungarees, one strap always down. In a panel of 2 cm both are known. When Tuli's strap is up in chapter 4, the reader knows that somebody else dressed her.

## With our tools
Approved ink references in book.json `drawn`, `clothes` in the page file, state in each `picture`. After drawing: a contact strip per person over all panels, then `pick`. `look.py same` misses drawn faces often (see `MAP.md`): a human-like look at the strip decides.
MISSING: the strip per person made by command from the measured `heads`. A pose or line guide for a picture: `media.py image follow GUIDE --as pose|line|depth --text ".."`.

## Checks
- In the strip of heads, is it one person in every picture?
- Same clothes, wetness, hair side and bag side through the scene?
- Is each object in the right hand, once, and the same shape?
- Are heights between people constant?

## Sources
- ACGWorlds, checking generated manga pages (JA), https://acgworlds.co.jp/blog.php?p=ai-manga-how-to: checking desks, walls, hair, glasses, clothes against neighbouring pages. only summary seen
- Mannavi, mangaka Miwa Yoshiyuki on his work (JA), https://mannavi.net/15534/: flipping a panel for room. read
- Ando Noboru, a professional mangaka looks at a generated manga (JA), https://note.com/noboruando/n/na19713b05959: figures and place must hold together. read; the paid part not
- Pipeline Comics, Spotting Blacks with Jeff Smith, https://www.pipelinecomics.com/spotting-blacks-with-jeff-smith/: figures held apart by black areas. read
- Tatelab textbook, telling faces apart (JA), https://tatelab.sorajima.jp/textbook: child, old, strong. read
- Shogakukan manga course 13 and 14, character map and sheet (JA), https://shincomi.shogakukan.co.jp/training/: two axes, line-up. read
