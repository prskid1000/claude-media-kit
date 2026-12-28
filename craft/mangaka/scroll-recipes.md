---
id: mangaka/scroll-recipes
roles: mangaka, writer, editor, critic
formats: webtoon
steps: storyboard, review
when: You stage one kind of scene in a scroll (talk, fear, grief, fight, truth, slow motion, scene change) and need a pattern.
gist: Each kind of scene has its own mix of panel size, gap and path: pick it by the feeling, then make the one big moment break it.
words: webtoon scene, recipe, scroll fight, horror, sad scene, despair, slow motion, reveal, change of scene, everyday, last panel, opening fight, vertical action
see: mangaka/webtoon-scroll, mangaka/action, mangaka/talk, mangaka/time-and-silence, inker/effect-lines
---
## Why
In a scroll the three knobs are panel size, white, and the side the eye goes to. A scene feels wrong when they say another thing than the story: grief with a merry zigzag, a fight with polite gaps.

## Do
| Scene | Panels | White | Extra |
|---|---|---|---|
| Everyday talk | small, 2 or 3 a window, left, right, centre | narrow | several turns of small talk in one panel |
| Heavy line | one, middle | wide before, so the thumb slows | nothing else in the window |
| Serious, grief | middle, no zigzag | uneven, wider as it hurts more | even gaps go dull |
| Despair | tiny figure, seen from above, in empty or dark ground; a panel may lean or break | long after the shock | keep it short |
| Fear | small, similar framing | long and even | dark, sound words only |
| Before a fight | strips of two pairs of eyes, one from below, one from above | narrow, closing | the looks meet |
| Truth | small ordering panels, then 2 or 3 windows without border | wide before | the ground tone changes |
| Slow motion | one instant in several like panels, tiny changes | small, even | one silent; or a thing that counts, such as a dial |
| Exchange of blows | one act each | none or narrow; wide for the wind-up | part of the drawing may run through the gap |
| Decisive blow | a few close parts, then tall and full | wide, then none | one diagonal cut |
| New place | wide view without people | the widest | also resets sides and viewpoint |
| Last panel | large, key line | wide before, then black or white | an open question |

**Fight in detail:** let the blow travel downward: attacker above, target below, path and dust in the same line. Start close, open later. A far view in mid-exchange breaks the speed, a wide low panel makes everybody small. One long picture may hold several stages. Thin background while it runs.

**Opening fight:** why he fights and what he wants; an enemy or a condition that is hard; a small win; a riddle; title. Two swings: down, up, down, up. His way of fighting shows who he is.

**Repeated act:** show the same small act twice without a word; the third time the reaction explains it.

## Avoid
- All recipes in one episode. One or two, and plain panels between.
- Cutting a book page into strips. Rebuild: list the points, one a window, new gaps, new crops.
- A shock picture without white before it: it is seen from the window above.

## Decide
- Two recipes fit: take the one for what the lead feels, not for what happens.
- Fight unclear: put one background view between, not more lines.
- A crowd costs too much: show it from behind; faces of all are not needed (studio practice).

## Example
A diver finds the wreck. Three small strips, even gaps: gauge, hand on rope, gauge lower. Same strip, no sound. 900 px of blue going dark, two bubbles rising. Then two windows, no border: the ship's name, upside down, over him, a finger wide.

## With our tools
`"format": "scroll"` with `tall`, `gap`, `border`, layout `scroll-talk` as a start. Slow motion: `media.py image edit --hold` from the first picture.
MISSING: panels set left or right, narrower than the strip; a drawing that runs behind several panels; a phone window check in `lint`. Until then zigzag is made by the bubbles.

## Checks
- Can you name the scene's recipe and the one place where it breaks?
- Is the widest white before the peak or at the change of place?
- Does the fight fall with the thumb?
- Was it watched moving, phone high?

## Sources
- Tatelab textbook: everyday talk, serious scenes, the big moment, the low point, angles in fights, opening fight, "ma" without drag, scroll backgrounds, fight patterns (JA), https://tatelab.sorajima.jp/textbook: the recipes; combined into a table by us. read; pictures not seen
- Mannavi, a webtoon studio (JA), https://mannavi.net/19105/: white or a cut-in face before the peak, crowds from behind. read
- Clip Studio Tips, mannygart, https://tips.clip-studio.com/en-us/articles/9420: white for place changes, things crossing the gap. read
