---
id: mangaka/flow
roles: mangaka, writer, editor, critic, director
formats: manga, webtoon
steps: storyboard, make, review
when: Pages feel like separate pictures, choppy, every panel starts again, or you want a scene to run like a film scene.
gist: Every panel answers the one before and asks for the next: one carried thing across each gap, one place, one side, one wave of size per spread.
words: flow, choppy, disconnected, separate pictures, continuous, film scene, jumps, smooth, pace, reads badly, stiff, slideshow
see: mangaka/panel-links, mangaka/eye-path, mangaka/rhythm, mangaka/page-turn, mangaka/webtoon-scroll
---
## Why
A film pushes the viewer on by itself. A page has only the reader's own eye and question. Flow is therefore two chains at once: the eye finds the next panel without looking for it, and the mind wants it. If one chain breaks, the page turns into a row of illustrations.

## Do
Build it in five layers, largest first:
1. **Scene.** One place, one light, one floor plan, one question from first to last panel. A wide panel first says who stands where.
2. **Spread.** One wave: tighten, tighten, open. Natsume reads a spread as compression (smaller, closer) and release (wider, taller) and shows it works on panel, page and spread at once.
3. **Turn.** The last panel leaves something open; the page after it answers. `mangaka/page-turn`.
4. **Row.** Panels in a row belong together, a wider gap closes the row.
5. **Gap.** Name in writing what crosses each gap: a look, a hand, a moving thing, a sound, a line, a shape, or a question. `mangaka/panel-links`.

Then read only the bubbles, then only the pictures. Each pass alone must still move forward [ours].

## Avoid
- A new angle, new size and new background in the same gap: the reader meets three new things and rebuilds the scene. Change one or two, keep one [ours].
- Every panel a finished portrait with its own centre and its own light: that is a picture book of the characters.
- Explaining in the bubble what the next panel shows.
- Evenness by accident. Oima uses even small panels on purpose, to lull the reader before the turn; without the payoff they only tire.

## Example
A girl waits for a bus, her brother is late. Weak: face, clock, face, bus, face, five centred pictures. Flowing: wide, she sits at the far end of the bench, empty road leading out of the panel. Closer, she looks along the road. The road, tiny dust. Her hand closes on two tickets. Last panel, her head turns, eyes past the frame. TURN. Large: the bus stands there, door open, nobody gets off. The road, the look and the tickets carry every gap.

## With our tools
Panels are generated one by one and know nothing of each other: this is why ours fall apart. In the page file fill each panel's `note` with "from: ... / to: ..." and put that carried thing into the `picture` text of both panels (same hand, same side, same direction).
`manga.py reel` gives every panel the same slow push and a length by words only: good for a check, not a film. For a film, plan the scene anew with `director/flow`.
MISSING: a check that reads `note` from/to and shows neighbours side by side before `pick`.

## Checks
- Can you name for every gap what is carried across?
- With the words covered, does a stranger tell who does what, where?
- Does each spread have one wave with one biggest moment?
- Does the place, light and side of each person stay the same through the scene?

## Sources
- Natsume Fusanosuke, The Functions of Panels in Manga, transl. Holt and Fukuda, https://www.japanesestudies.org.uk/ejcjs/vol21/iss2/holt_fukuda.html: compression and release on panel, page and spread; time as rows of beats. read
- Interview with mangaka Oima Yoshitoki on staging (JA), https://www.clipstudio.net/oekaki/archives/152311: calm even page before a large panel after the turn. read
- Ando Noboru, a professional mangaka looks at a generated manga (JA), https://note.com/noboruando/n/na19713b05959: a professional's complaint: only faces, unclear places. read; the paid part not
- Shogakukan manga course 4: panel layout, part 1 (JA), https://shincomi.shogakukan.co.jp/training/004.html: row gaps, layout by spread. read
