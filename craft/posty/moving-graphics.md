---
id: posty/moving-graphics
roles: posty, fxy, toony, rechy
formats: film, series, anime, reel, song
steps: design, storyboard, make, edit
when: You are called as motion designer: opening, trailer, explainer, lyric video, map, chart, or a screen, emblem or paper that the camera sees moving
gist: First say what the movement tells that the still picture does not; then three stills, grey blocks in time, few moves; signs of a world follow one rule.
words: motion designer, 2d works, moving map, chart, diagram, explainer, opening titles, lyric video, monitor graphics, emblem, interface, animated infographic, clock
see: fxy/moving-words, fxy/screens-signs, posty/order, posty/film-titles, posty/props-and-papers, posty/type-readability, posty/indian-scripts, bossy/lock
---
## Why
`fxy/moving-words` says how a part lands. This card says whether, what and in which order, and covers what is not words. Drawn studios have a desk of its own for it: papers, screens, emblems and patterns, from five to thirty pieces an episode.
## Do
1. One sentence: what does the movement tell? A way, a growth, a cause, an order in time. No answer: it stands still.
2. LIST from the finished board: every paper, sign, screen, map, pattern, with shot, size in the picture, seconds. Strike what exists already.
3. THREE STILLS: first, the moment it opens, rest. Whoever looks away at the start must understand all from the rest.
4. TIMES as grey blocks with plain letters under voice and music (`film.py animatic`). Show it once at normal speed to somebody new; what was missed gets time, not effects.
5. A small set of moves for the whole work: one in, one out, one for weight. A hard stop decides, a soft drift lets go: choose by the story.
6. One thing moves at a time. The title stays the strongest: too many parts crowd it, too few leave it naked.
7. WORLD: one rule for its signs, kept everywhere, clocks and coins included. Letters, order on the page and reading direction change with the country.
8. A screen in a scene shows the one thing the scene needs; the rest is quiet pattern [ours].
9. Map or chart: one statement, bars from zero, source small in the corner, numbers from `facts.jsonl` [ours].
10. Ask the one who lays the layers before you build: how near is the camera, what light lies on it?
## Avoid
- Movement to keep the eye awake. Then the content is weak.
- More than three flashes in any second.
- Interface with moving nonsense: a viewer pauses.
- A real product's screen, map style or emblem.
## Decide
- Seen for less than a second: shape and colour only.
- Paused at three random places it looks broken: fewer parts under way together.
- Movement needs a sound: give `echoy` the second.
- Words have to be read and heard at once: the same words, or none.
## Example
Film about a water queue. Sentence: "the line moves one place in an hour". A plan from above, eleven dots; one leaves, all others step up, then nothing for four seconds. No clock, no numbers. In the rest picture eleven dots and one tap: understood without the start.
## With our tools
`media.py video title --how`, `video draw --what line|arrow|box|oval|counter`, `video overlay --path` (along a way) or `--stick` (fixed to a thing), `video behind`, `words.py lyrics`; tilted surface `video pin`. SVG set by code for charts. Then `overlays` in edit.json.
## Checks
- Phone size, sound off, paused at three places: still clear?
- Is the rest picture good as a poster?
- Can the sentence of step 1 be said by a stranger?
- One rule for all signs of this world?
## Sources
- [Rausr, kinetic typography](https://rausr.com/wiki/motion-and-time-based-design/kinetic-typography/) (read): a job for each move, few kinds, rest state, stop and drift, rough film in plain letters, tests
- [Title design, sample chapter, PDF](https://booksite.elsevier.com/samplechapters/9780240814193/02~Chapter_1.pdf) (read in parts): timing tried with sound first
- [Mountain Studio, CGWORLD, Japanese](https://cgworld.jp/special-feature/mousecomputer-202304-mountain.html) (read): one purpose a cut, too much and too little beside a title
- [2D works of a series, CGWORLD, Japanese](https://cgworld.jp/feature/202104-shingekifs-2dwrks.html) (read): list from the board, one rule for signs, countries, talk with compositing
- [WCAG, three flashes](https://www.w3.org/WAI/WCAG22/Understanding/three-flashes-or-below-threshold.html) (read for `bossy/lock`)
