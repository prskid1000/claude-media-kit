---
id: editor/rhythm
roles: editor, director, music, critic
formats: film, series, anime, reel
steps: edit, review
when: The film drags, rushes or ticks evenly, or all clips have about the same length
gist: Build tension and let it go; lengths follow the feeling of the scene, never the length of the clip.
words: rhythm, pace, pacing, slow, dragging, too fast, monotone, equal clips, shot length, average shot length, tempo, tension, release
see: editor/cut-point, editor/dialogue, editor/flow, editor/montage
---
## Why
Rhythm is made of timing, pace and the way movements follow each other, to build up and release tension. Even lengths release nothing. Five-second clips one after another make a clock.
## Do
- Draw the film's curve: where tight, where open, where silent.
- Within a scene: change the pattern at the turn (faster into it, one long hold on it, or the other way).
- Read movement inside the picture too: a still view with a running child is fast.
- Rest after a peak: a wide, a sound, no music.
- Time for a picture is what it takes to read it: a smile at once; a full room, a letter, a new place longer.
- Come back to a known view with a small difference: people are at home and see the change.
- Compare neighbours: a long shot is long only after short ones.
- Try it quicker AND longer, and see both, before you choose.
- Test: beat the cuts on the table without the picture. Is it a clock?
## Avoid
- "Faster" as cure for dull. Many cuts can still feel slow, when each reaction has to wait for its own shot.
- Arrivals, buildings and doors as filler. Going back to a far view just when we have come close, unless distance is meant.
- Speed-up in every scene. Music doing the whole work.
## Decide
- Drags: is there a question? If not, cut the beat, not the frames.
- Slow can be tight: if we know what may happen, waiting is tension.
- Rushes: give one look back its full time.
- Choppy: one remake averages under 2 s a shot, its original 5.4; one talk of 70 s has 39 shots, 24 of the 34 faces alone in the picture. Cure: fewer views, two people in one, a take that runs on.
- Numbers: Bordwell found typical Hollywood averages of 8 to 11 s (1930 to 1960) and 3 to 6 s (around 2000), and scenes of equal length with averages of 82 and 4 s. So there is no right number, only a chosen one.
## Example
Search for a lost ring. 3, 2, 2, 1, 1, 1 s: drawers, coat, sink. Then 9 s: she sits on the floor, the ring is on the hand of her daughter in the door. Nobody says anything.
## With our tools
`cutting.py check` prints start and length of each clip: read them as a row; add by hand the `cuts` inside a take, which it does not list. `look.py seams` shows if the pictures beside a cut differ enough to deserve it. `beats.py snap` only for songs and reels; in a talk scene it kills the acting.
A connected take of 4 to 14 s with `cuts` inside keeps one breath of acting: do not chop it to look busy.
MISSING: a warning at four lengths alike.
## Checks
- Are there no four neighbouring clips of nearly equal length without a reason?
- Is there one hold and one rush in the film that people remember?
- Does the pattern change at the turn?
## Sources
- [Bordwell, Christopher Nolan: A Labyrinth of Linkages, ch. 1](https://www.davidbordwell.net/books/nolan.php): fillers; repeated views; the two talks (read)
- [Sharman, Moving Pictures, ch. 6](https://uark.pressbooks.pub/movingpictures/): how long a picture takes to read (read)
- [Pearlman, Editing and Cognition Beyond Continuity (2017)](https://womenfilmeditors.princeton.edu/wp-content/uploads/2019/10/Editing_and_Cognition_Beyond_Continuity_Pearlman.pdf): rhythm as time, energy, movement, shaped for tension and release; competent continuity can still lack it (read in part)
- [Bordwell, Intensified Continuity, Film Quarterly 55/3 (2002)](https://cinecdoque.wordpress.com/wp-content/uploads/2015/03/bordwell-intensified-continuity.pdf): average shot lengths by decade (read in part)
- [Bordwell, Intensified continuity revisited (2007)](https://www.davidbordwell.net/blog/2007/05/27/intensified-continuity-revisited/): the 82 s and 4 s scenes (read)
- [Bordwell, The Cross (2010)](https://www.davidbordwell.net/blog/2010/06/01/the-cross/): fast cutting that feels slow (read)
