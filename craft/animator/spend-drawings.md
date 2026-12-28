---
id: animator/spend-drawings
roles: animator, producer, director
formats: anime, series, reel
steps: storyboard, make
when: You have more cuts than time and must choose which ones really move.
gist: Save in most cuts so quietly that nobody notices, and spend the time on the few movements the scene is about.
words: budget, drawings, maisu, save, cheap, bank, limited, expensive cut, cost, sakuga, how many drawings, where to spend, effort, time
see: animator/loops, animator/walk, animator/timing, animator/talking, animator/camera-moves, animator/order, animator/ekonte
---
## Why
One example from a studio director: about 300 cuts in a half-hour episode; a plain talking cut is one held drawing and three mouths; about 3,000 drawings is the low end, good shows use 5,000 to 6,000, above 10,000 is near film level. One famous low-budget episode had 300 cuts and only 700 drawings. So the average cut is nearly still, and viewers accept it when staging and cutting carry it.
## Do
- Mark each cut A (real acting or action), B (part motion: eyes, mouth, hand, hair) or C (held, pan, place). In a talk scene [ours]: about one A in six, two B, the rest C.
- Spend on: the turn of the scene, first touch of an important thing, one physical action with weight, the last look.
- Save with: line over the listener's face; action heard but not seen; a long held cut; place only; back view; shadow on a wall; detail; slide; loop; a multiplane move; returning to the same angle with a new expression.
- Think in reusable parts before drawing: a talk gesture of three drawings there and back, a body with new arms, an empty place that returns.
- Choose cheap angles. The same act costs more or less by where the camera stands: hands below frame, walking seen from the waist up.
- Avoid the expensive ordinary things unless they are the point: eating, dressing, stairs, slow turns, two people holding each other.
## Avoid
- Spreading motion evenly. A little everywhere looks cheap everywhere.
- The same saving trick in cuts next to each other.
- Saving at the turn of the scene.
## Decide
- Cut under 2 s: a strong pose needs no motion.
- Longer than 4 s and held: something must change, light, focus, a blink, a sound, a slow layer move.
- A move the model fails on twice: show its start, cut to who sees it, show its result.
## Example
Eight cuts of a farewell. A: the hand that does not let go of the bag handle. B: her eyes, his mouth, steam. C: clock, platform, their backs, the empty bench. Nobody will say "little animation"; they remember the hand.
## With our tools
C and B: `anime.py talk|blink|cycle`, stills with `move` or `layers`. A: H3 clip from approved key poses. Compare `studio.py estimate` before and after the split.
## Checks
- Is there an A/B/C list, and do the A cuts sit on the story's turns?
- Is a daily action animated in full although a cutaway would tell it?
- Do two neighbours use the same saving trick?
## Sources
- Otsuka Masahiko, CEDEC talk (Denfaminicogamer, Japanese), https://news.denfaminicogamer.jp/kikakuthetower/231226b : numbers of cuts and drawings, cost changes with the angle (read)
- Lutz, Animated Cartoons (1920), chapter III: plan for the fewest drawings; the important scene to the best hand (read)
- AJA, Production manual for TV anime (Japanese, 2020), chapter 1: 250 to 350 cuts in a half-hour episode (read)
- Watanabe Hideo, paper on limited animation (J-STAGE, Japanese), https://www.jstage.jst.go.jp/article/jjas/17/1/17_25/_pdf : list of savings, costly slow and daily acting, held cuts pay for others (read)
