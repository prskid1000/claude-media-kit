---
id: reels/loops
roles: editor, director, writer, sound
formats: reel
steps: story, storyboard, edit, sound
when: You want a reel to run into itself, or you judge if a loop is worth it.
gist: Loop meaning, not only pixels: the last moment should make the first one read differently, and sound must close as well.
words: loop, seamless, replay, endless, rewatch, last frame first frame, repeat, cycle, circular story, seam, join end to start
see: reels/story-in-60, reels/evidence, sound/sound-bridges, reels/hook
---
## Why
Feeds start a finished reel again by themselves. A good join gives the second run a new sense. That loops raise reach is claimed by blogs only; YouTube counts replays as views since March 2025, so a high count does not show that new viewers liked it (search summary).
## Decide
### Kinds
- **Sentence**: the last words are the start of the first sentence.
- **Meaning**: we now know who laid the second plate; the start is another scene.
- **Movement**: ball thrown out of the picture at the end falls in at the start.
- **State**: everything is as before, only one thing is not.
- **Drawn cycle**: rain, train window: calm, for music.
- Turn needs time to work: end, hold the face. Joke or trick: loop. Trailer: never; title.
## Do
- Decide at the story stage; write last and first line side by side.
- Match place, light, size, side, direction and pace of movement in both frames.
- Carry sound across: the bed runs through, a tail of the last note lies under the start.
- Drop the doubled frame at the seam.
- Leave a breath for the turn before the join, or it is lost.
## Avoid
- A loop for its own sake after a strong end: let it end. Dissolve or flash at the seam.
- Endings without an answer that only look like a loop.
## Example
Start: "...and that is why I never open the door." Knock. She opens. A salesman, smiling, a foot in the gap; twenty seconds later she holds a vacuum cleaner. To camera: "They always say it's only a minute,". Joins the start.
## With our tools
- Last picture made from the first frame: `end` in the shot. `film.py go` gives H3 both; the match must reach 23 dB (MAP.md), look at the seam all the same.
- Test: `media.py video loop F --times 3`, then `look.py close` at both joins.
- Bed: end and start from one long file so that they meet: file part 2 at the start, part 1 at the end.
- MISSING: seam check of sound and picture in one verb.
## Checks
- In three runs: is no jump seen, no gap or click in the sound?
- Does the second run say more than the first?
- Would a plain end be stronger?
## Sources
- Count of replays: search summary only. Kinds and method are [ours]; no teaching source of weight was found on loops.
