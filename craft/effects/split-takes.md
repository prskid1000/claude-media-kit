---
id: effects/split-takes
roles: effects, editor, director, animator
formats: film, series, reel
steps: storyboard, make, edit
when: One person is good in take 2, the other in take 5, or one person appears twice.
gist: With a standing camera join the best acting of each person in one picture, along a dead line between them.
words: split screen, two takes, best performance, combine takes, twin, double, join, comp takes, reaction timing
see: effects/recipes, effects/tracking, effects/edges, effects/sit-in, editor/takes, editor/dialogue
---
## Do
1. Plan it: standing camera, same light, a quiet strip between the people: wall, post, dark gap.
2. Choose per person the best acting; move one take in time until question and answer breathe.
3. Lay both over each other as a difference: what is equal turns black. Shift until it is black along the join; elsewhere it need not be.
4. Draw the join in the dead strip with few points, following an edge that is there: door frame, pillar.
5. Edge only a little soft, about 2% of the width at most: it hides the line, not a wrong place.
6. Same black, white and grain on both sides.
7. Handheld: steady both by fixed things, join, then one common tremble over the whole.
## Why
The joined picture stays one shot: two people in one room. A cut would do the same for the sentence, not for the togetherness.
## Avoid
- Join through a hand, a shadow, a shared table cloth or steam.
- Shadow of one person that ends at the line.
- Looks that miss each other since a head moved between takes.
## Decide
- They touch or cross: no join. Use another take or cut.
- Something crosses once: let the join move aside for this moment.
- Takes from a model with a drifting place: join only if both came from the same still; else over-the-shoulder shots.
- Same person twice: no overlap, own shadow for each.
## Example
Tea stall, he is right in take 1, she in take 3. Between them stands the roof post. The join runs down the post. Her take begins half a second later: now she waits before she answers, which no take had.
## With our tools
Both clips from one still. `media.py video apart` with an own mask joins them; `image blend --mode difference` gives the difference of two frames; `video frame` to take them.
Here: `apart A.mp4 --back B.mp4 --mask half.png` keeps A where white, B elsewhere. It fades blue and green in a thin line beside the join: lay it on wood, grey or brown. Better: recipes 5, without that fading, with shift in time; recipes 7 measures the strip. Two takes that moved gave 19 there: no join. Test one second first.
## Checks
- Is the strip black in the difference picture, at the start, middle and end?
- Do eyes meet?
- Is every shadow whole?
- Same grain and black left and right?
- Watched twice for acting only: does the answer belong to the question?
## Sources
- The Visual Effects Guide to DaVinci Resolve 20, lesson 2: best acting of each, steady by fixed things, difference, few points, motion given back (read)
- [ours] same still for both takes, who may be joined
