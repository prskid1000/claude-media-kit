---
id: toony/measure
roles: toony, arty, camy, fxy
formats: anime, manga, film, series, reel
steps: storyboard, design, make, review
when: You need a number: how far the camera stands, how fast ground slides, where the next pillar or step goes in depth.
gist: Measure with things of known size in the picture, a person, a door, a storey, and turn each question into pixels per metre at that depth.
words: perspective, distance, lens, millimetres, angle, speed, km/h, slide per frame, divide wall, pillars, vanishing point, scale, circle, ruler
see: toony/layout, toony/camera-moves, toony/walk, arty/lens-height
---
## Do
Scale: find a thing of known height at the depth in question. Pixels high / metres high = pixels per metre THERE. Each depth has its own.
Rulers: adult 1.6 to 1.75 m, storey of a house 2.5 to 3 m, of an office 3.5 to 4 m, step of a walk 0.6 m, door about 2 m [ours].

**Speed.** Metres per frame at 24 frames = km/h / 86.4; times pixels per metre = slide in each frame.

| What | km/h | cm per frame |
|---|---|---|
| walk | 4 to 5 | 5 to 6 |
| jog to sprint | 8 to 36 | 9 to 42 |
| bicycle | 15 to 25 | 17 to 29 |
| car in town | 50 | 58 |
| fast road, train | 100 | 116 |

**Lens and distance** (full-frame camera, 16:9 picture, 2 m of height fill the frame: one standing person with air):

| Lens | sees across | camera stands at |
|---|---|---|
| 14 mm | 104 degrees | 1.4 m |
| 24 mm | 74 | 2.4 m |
| 35 mm | 54 | 3.5 m |
| 50 mm | 40 | 4.9 m |
| 85 mm | 24 | 8.4 m |
| 100 mm | 20 | 9.9 m |
| 200 mm | 10 | 20 m |

Short rule: metres = lens / 10 for 2 m of height; half the height, half the distance. On a cinema sensor (Super 35) the same lens stands half as far again: 50 mm there looks like 75 here.

**Depth by drawing**
- Next pillar or step: line from the head of the first through the middle of the second to the ground line gives the foot of the third.
- Wall in equal parts: divide its near edge equally, lines from there to the vanishing point, one diagonal across the wall; at each crossing stands an upright.
- Circle with spokes, round table with five chairs: draw it flat from above, divide (five parts: 72 degrees), carry the points over into the ellipse.
- Learn a room by a box, then chair, car, house: each is a box first.
## Decide
- Flat things tell the distance: with the same camera height you look well onto a chair's seat at 1 m, from far it is nearly a line. Seat and face must agree.
- Two lenses in one picture (wide room, long-lens face): choose the face's distance and push the far part of the room together.
- Number and feeling disagree: the number is the start, the eye decides. Following somebody: near things may run faster than counted, far ones rather slower. Chase: the far part too must hurry.
## Example
Tram window, 1920 wide. A house storey (3 m) is 240 px high: 80 px per metre. Tram at 30 km/h: 0.35 m a frame, so 28 px. The fence near the track, 1 m = 300 px high, runs 104 px a frame: only streaks, so draw streaks. Hills: 1 px or still.
## With our tools
Models do not obey millimetres; write the effect ("camera an arm's length away, the room deep behind") and test the still with these rulers: `look.py mark` puts a numbered box round person, door and storey; compare the heights of the boxes. Slide: `move` with `from` and `to` on the layer; total way = px per frame x frames of the cut, and the picture needs that width to spare. Such a move must run evenly: `"ease": false`.
## Checks
- Is there one thing of known size at each depth?
- Does a door let the person through?
- Is the spare width at least px per frame x frames?
- Are near layers faster than far ones?
## Sources
- JAniCA perspective course (Japanese), https://www.janica.jp/course/perspective/ : history handout 2, lens and distance; practical 3 supplement, cinema against still camera; basics 1, answers, speeds, storeys and slide per frame; basics 3 and 5, division and circles (read)
- AJA, Animator's workbook (Japanese, 2021), exercise 13 steps in depth; challenge: chair seen from different distances (read)
- [ours] angles and distances for 24 and 85 mm counted by the same rule, the tram example
