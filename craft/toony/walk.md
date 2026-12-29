---
id: toony/walk
roles: toony, camy, picky
formats: anime, series, film, reel
steps: storyboard, make, review
when: Somebody walks or runs, or an animal does, and it slides, floats or looks like a machine.
gist: Build a step from two spread poses and the passing pose between them; the body rises and sinks, and the foot on the ground never slips.
words: walk cycle, run cycle, steps, stride, legs, foot sliding, moonwalk, gait, passing pose, horse, dog, bird, four legs, walking on the spot
see: toony/animals, toony/key-poses, toony/timing, toony/loops, toony/camera-moves, toony/spend-drawings, toony/weight
---
## Do
1. Draw in this order: legs spread (contact), the same one step further, footprints on the ground, the passing pose between (carrying leg straight, other knee bent, foot clear of the floor), then what lies between those three.
2. The second step has the same outlines with left and right exchanged. Mark one shoe or stripe so the legs are never mixed up.
3. Body and head draw a wave: highest over the straight leg, lowest when the legs are spread.
4. The arm goes with the opposite leg. The chest turns a little with the arms; beginners forget this. Much of it is swagger, none of it is a puppet.
   Show it in the drawing: chest three quarters to us, side, three quarters away.
5. The foot lands on the heel, rolls, waits a moment on the toe and pushes off.
6. Reckoning speed: 12 frames a step, two steps a second, about 60 cm a step (4.3 km/h). It is a figure to count with, not a law: mood may change length and frames. On twos six drawings a step; a quick walk needs about four.
7. Run: leaning body, both feet off the ground once in each step; six positions can carry two steps.
8. Steps in depth: draw the first figure as an upright, head line and foot line to the vanishing point, a line through half his height as well. From the head of upright 1 through the half point of upright 2 down to the foot line: there stands upright 3, and so on. Toes are the marks, legs change sides at each.
9. Mood changes the walk before the face does: length of step, bounce, how far the chest turns.

Animals:
- Four legs: like a crawling man, diagonal legs nearly together, the fore leg a little earlier. Giraffe and camel move the legs of one side together. Hind legs push, fore legs receive; the spine bends.
- The hind foot lands in the print of the fore foot or just behind it; the faster, the farther past it. A leaping deer lands on the fore feet and the shoulders give.
- Elephant: between same-side and diagonal, no bounce. Snake, lizard: one wave runs from head to tail.
- Horse: tail low in full gallop, high in a springy trot. Moods of animals: `toony/animals`.
- Bird in flight: five to seven positions; the body sinks when the wings rise. Ducks and hens nod with the step, ducks also rock.
- Fast horse with the ground racing by: a loop of three to five drawings; here the feet need not fit the ground.
## Avoid
- A foot that travels on the floor in a cut without a moving background.
- Slow walk towards the lens: the hardest one. Do it fast, with few drawings, or cut.
- Full figure from the side for a whole cut, unless the walk itself tells something.
- Black shoes without a light edge: the feet melt together.
## Decide
- Walk is only transport: waist up with a wave in the shoulders, shadow, feet for one second, or start and arrival.
- Walk shows who he is: full body, one cut, real motion.
- Long walk: loop on the spot, ground sliding by. Speed of the ground: card camera-moves.
## Example
A boy goes home after losing. Four steps, full body: short steps, chest does not turn, the hanging hand brushes the fence. Then only shoulders and fence. His face comes last and needs to do nothing.
## With our tools
`anime.py cycle` with four to six cut-out poses, `--hold 2` or 3, over a background layer that slides. The video model often lets feet slide: crop above the knee, or take two to three steps from the middle of a take. A contact pose as `first` and the opposite one as end picture gives the model a real step.
## Checks
- Step through: does the standing foot keep its place on the ground?
- Is the head highest in the passing pose?
- Do opposite arm and leg go together?
- Does the loop close without a skip?
- Would you know this person by the walk alone?
## Sources
- Darwin, The Expression of the Emotions (1872), chapter V: the horse's tail (read)
- Lutz, Animated Cartoons (1920), chapter V on walking and VI on animals: order of poses, wave of the body, torso turn, animals; drawing counts for hand work at 16 frames a second (read)
- JAniCA perspective course, basics 1, answers (Japanese), https://www.janica.jp/course/perspective/basic01_handout.pdf : 60 cm and 12 frames a step (read)
- AJA, Animator's workbook (Japanese, 2021), exercise 13, stride: steps in perspective by diagonals (read)
