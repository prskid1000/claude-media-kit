---
id: inker/flow
roles: inker, mangaka, critic
formats: manga, webtoon
steps: make, review
when: Panels look as if drawn by different hands, or the light and grey jump from panel to panel.
gist: Judge ink by the spread: one light per scene, one family of lines, one grey for each thing, and a path of black that carries the eye onward.
words: flow, consistent, jumps, different style, uneven, spread balance, black path, same light, choppy, unify, match panels
see: inker/blacks, inker/light, inker/line-weight, mangaka/flow, mangaka/eye-path
---
## Why
Even with perfect layout a page falls apart when each panel has its own contrast, line and light. Ink is the glue: the reader does not notice it, he only feels one world. Houghton: what counts is the value of the page, not of the panel; a panel may look wrong alone if the page flows.

## Do
- **One light per scene.** Same side, same height, until the story moves the lamp. Shadows that wander from panel to panel break the scene (Martin).
- **One key sheet.** Fix for the scene: line family, which things are black, which grey for skin shadow, coat, wall, night. A coat that is grey 40% stays so [ours].
- **Path of black.** Lay the blacks of a spread as stepping stones from entry to exit; heavy ones slow, light areas speed up. Jeff Smith makes a race track solid black in one panel only: it points where the race goes.
- **Lead over the gap.** Speed lines that leave the frame carry the rush into the next panel; lines that end inside it calm it (Egaco).
- **Density wave.** Detail and black grow toward the peak and drop after it. Quiet: more white, thinner lines, little tone. A change of ink is a change of mood, so do not change it by chance.
- **Change of scene.** Change key at once: day page open, night page black. The reader knows it before he reads.
- **Same thing, other size.** When the camera comes near, lines get more weight and detail in step, not a new style.

## Avoid
- One black panel alone in a pale spread, unless it is the hit.
- Fine hatching in one panel, clean line in the next, for the same moment.
- Correcting panels one by one until each is "strong": all shout.

## Decide
- Panel jumps out: compare its darkest 10% and its mean grey with its neighbours first; adjust before drawing anew [ours].
- Different style from the model: redraw the odd one with a good neighbour as style reference, not the good ones.
- Mood turns within a scene: change in steps over three or four panels, or at once at the turn, never in between by accident.

## Example
A power cut. Spread 1: white room, thin lines, one black radio. Last panel: the bulb, black flash. Turn: the same room, all grounds black, lines white, only faces near the candle keep mid grey, the radio now lost in the dark, its place known. The reader feels the cut by ink alone.

## By format
Webtoon: the ground runs on between panels; change its colour or dark slowly while scrolling, for instance night to dawn.

## With our tools
View all panels of a scene as one small grey strip. Measure mean and black share, `image adjust` or `match` to the scene's key panel, then tone. Give every panel the same `style` text and the same style reference.
MISSING: per-page figures (black, white, mid grey) and a warning when a panel leaves the scene's range. MISSING: a scene key in book.json (light side, greys of things) that goes into each prompt.

## Checks
- Seen as a thumbnail, does the spread have one design of black and white?
- Is the light on the same side in all panels of the scene?
- Do the same things have the same grey and line in every panel?
- Does each strong change of ink match a change in the story?

## Sources
- Charles Merritt Houghton, A Working Inker's Field Guide, https://cmerritthoughton.substack.com/p/art-a-working-inkers-field-guide: page before panel, conventions of a scene stay. read
- Gary Martin, The Art of Comic Book Inking, text rewritten by Anina Bennett, on her own site, https://timetunnel.bigredhair.com/work/writing_samples/InkingBook.pdf: steady light in a scene. read
- Pipeline Comics, Spotting Blacks with Jeff Smith, https://www.pipelinecomics.com/spotting-blacks-with-jeff-smith/: black ground as direction. read
- Mannavi, mangaka Miwa Yoshiyuki on his work (JA), https://mannavi.net/15534/: balance by spread. read
- Egaco school, effect lines, blacks and tone (JA), https://comic.smiles55.jp/guide/12971/: lines leaving or ending. read
- Pixivision, webtoon name artists Hide and Tokyoto (JA), https://www.pixivision.net/en/a/7987: ground from night to dawn. read
