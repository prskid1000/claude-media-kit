---
id: cutty/crosscut
roles: cutty, camy, scripty
formats: film, series, anime
steps: script, storyboard, edit
when: Two or more places or times run side by side, a race, a rescue, a finale, or viewers ask where we are
gist: Give each line its own look, goal and clock; leave each at an open moment, and let them meet.
words: crosscutting, parallel editing, intercut, two places, meanwhile, simultaneous, race, rescue, deadline, finale, converge, suspense, lines of action
see: camy/transitions, cutty/rhythm, cutty/sound-over-cut, cutty/montage, camy/point-of-view
---
## Why
Cutting between places says "at the same time", or "compare these". We know more than either side does, so suspense comes without speed. It also gives an editor a clean way out of any shot, which is useful when single clips are short.
## Do
1. One sentence for each line: who wants what, until when. No goal, no line.
2. Make places unlike at first sight: light, weather, colour, height, sound.
3. First visit long enough to know the place; later ones shorter.
4. Leave a line on a question, not after its answer [ours]. Peaks at different moments: one breaks out while another begins.
5. Carry something over the cut: a danger learned in one line is feared in the next; same direction, same gesture, one sound or piece of music.
6. Toward the meeting the stays shorten. At the meeting stop: one shared view, longer.
7. The more complex the whole, the simpler each part.
8. Several TIMES instead of places: mark each by the PERSON (beard, wound, dress), not only by colour. Teach the order in the first three changes, always the same way; when it is learned, drop the mark. Change the pattern before it tires, and let the end run straight.
## Avoid
- A third or fourth line because there is material. Four at once hold only when all hang on one deadline and each has its own look.
- Regular A, B, A, B of one length: a clock.
- A line that only waits for the others.
- Cutting away from the acting that matters most.
## Decide
- Only one line has tension: play that scene through, use the other as one insert.
- Lines run at different speeds of time: normal: skip steps in one line, stretch the other. It must work also for those who miss the scheme.
- Trick (two lines seem joined, they are not): works once, and must mean something about a person.
- One simple event is dull in a row: cut its beginning, middle and end into three strands (1 4 7 · 2 5 8 · 3 6 9). Each change then carries a question. Only if every piece is clear alone.
- Meeting shown again from the other side: only if we learn something new.
- Leave a line out on purpose for long: its return surprises. Or tell the years away by one message that is watched: harder than cutting to them.
- Idea instead of time (a baptism, murders): lay one unbroken sound over both.
## Example
She waits at the registry office, dry, yellow light, clock 11:40. He stands in rain, bus gone. She folds the form (we leave before she stands up). He runs, right to left. The clerk takes his stamp. He is at a door, wrong building. She looks to the door: it opens. Hold: an old couple comes in.
## With our tools
- `edit.json`: clips in the wished order; the voice or music of one line as a `sounds` entry runs under the other; `early` for the next place.
- One `match_to` for the whole film pulls different places together: use `match: false` with a `look` for the other place.
- Same place still for each return, so that it stays known.
MISSING: `match_to` for each place.
## Checks
- Muted, one glance at any shot: is the place clear?
- Does each departure leave something open?
- Do the lengths of the stays change toward the meeting?
## Sources
- [Uhlin, Introduction to Film & TV, part IV](https://open.library.okstate.edu/introfilmtv/): simultaneous lines, lines that depend on each other, the misleading doorbell (read)
- [Sharman, Moving Pictures, ch. 6](https://uark.pressbooks.pub/movingpictures/): dread through alternation, lines that converge (read)
- [Gardner, Close-Ups, ch. 12](https://ohiostate.pressbooks.pub/introfilm/): one sound over both lines, rising pace (read)
- [Bordwell, Christopher Nolan: A Labyrinth of Linkages, ch. 2 to 6](https://www.davidbordwell.net/books/nolan.php): order taught early, times marked by the person, one event in three strands (2, 3); different clocks, peaks out of step, simple parts, the line left out, the watched messages (4 to 6) (read; 5 in most parts)
