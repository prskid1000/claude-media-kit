---
id: editor/flow
roles: editor, director, critic
formats: film, series, anime, reel
steps: edit, review
when: The joined film feels like clips in a row, stops at each cut or restarts every few seconds
gist: Cut away the rest at both ends of every clip, let sound run over the join, and lead the eye from cut to cut.
words: flow, choppy, jerky, slideshow, joined clips, every 5 seconds, disconnected, smooth, restart, seams, does not flow
see: director/flow, director/one-action, editor/match-on-action, editor/sound-over-cut, editor/rhythm, editor/cut-point, continuity/flow
---
## Why
Generated clips have a settling-in at the start and a dying-out at the end [ours]. Left in, the film breathes in and out with each clip. That, more than any mismatch, is "a new animation every 5 seconds".
## Do
1. TRIM THE REST. Cut in when the movement or look is already going; cut out before it settles.
2. CARRIER. At each cut name what goes on: action, look, sound, question, direction, place on screen. None: other cut point, other take, or an insert that gives one.
3. SOUND BED. One continuous room sound for the whole scene; steps, voices and things lie over the cuts. Picture and sound almost never both change on the same frame inside a scene.
4. EYE. Where is the viewer looking in the last frame? Put the new point of interest near it, or let a movement lead there.
5. LENGTHS. No row of equal clips; the pattern follows the scene.
6. LESS. Two clips that do the same: keep one. A cut without gain: use the longer take.
## Avoid
- Dissolves as glue between clips inside a scene.
- Music that stops or changes with the picture.
- One view for each sentence or gesture. A longer take in which people move and answer flows by itself.
- Cutting faster to hide it: more seams, same fault.
## Decide
- Both sides at rest: shorten both; if nothing moves in either, lead with sound or use a listener.
- Light jumps: colour first (`editor/colour-match`); else put a cut to another place or an insert between.
- Still broken: it is a fault of the plan. Order one new take that begins in the neighbour's end state.
## Example
Before: he sits down (5.0), she looks up (5.0), he speaks (5.0). After: he is half way down (1.4), chair sound runs on; she is already looking, his first word over her (2.2); him, second half of the line, until his hand moves to the cup (3.1); the cup, her hand is there first (1.0). Same clips, no rest. (Times invented.)
## With our tools
`from`, `to` for the rest; `early`, `late` for sound; `sounds` with `loop_to` for the bed, at one level from the first to the last frame of the scene; `db` low or off for takes whose own room differs. Look at the frames on both sides of each cut: `look.py board`.
`look.py seams <film>`: each cut as a row of four pictures (half a second before, last, first, half a second after) with the loudness on both sides; a jump prints LISTEN. Pictures 1 and 2 alike, or 3 and 4 alike, in many rows: rest is left in. Then play each doubtful cut at full speed.
MISSING: a warning when picture and sound change on the same frame in one scene; equal clip lengths.
## Checks
- Does no clip show its start or its end pose, unless meant?
- With eyes closed: can you NOT count the cuts?
- With sound off: does the eye find the point at once after each cut?
- Do people who watch once count scenes, not clips?
## Sources
- [Bordwell, Christopher Nolan: A Labyrinth of Linkages, ch. 1](https://www.davidbordwell.net/books/nolan.php): fragments against one staged shot (read)
- [Gardner, Close-Ups, ch. 12](https://ohiostate.pressbooks.pub/introfilm/): unbroken sound makes separate shots one place (read)
- [Smith and Martin-Portugues Santacreu, Match-Action (2016 preprint)](https://eprints.bbk.ac.uk/id/eprint/14904/1/CutDetect_MediaPsych_timjsmith_unblind_preprint.pdf): movement going on after the cut and running sound hide it (read in part: discussion)
- [Magliano and Zacks, Continuity editing and event segmentation (2011)](https://bpb-us-e2.wpmucdn.com/sites.wustl.edu/dist/e/952/files/2017/09/maglianoandzacks2011-22vhbrv.pdf): broken action makes a new event (read in part: abstract, discussion)
- [Murch, Rule of Six, excerpt on a UC Berkeley course page](https://blogs.ischool.berkeley.edu/i290-viznarr-s12/the-rule-of-six-walter-murch/): eye-trace among the six criteria (read)
- [Pacing House, J cut and L cut](https://pacinghouse.com/guides/j-cut-and-l-cut/): room sound under the join, listen without watching (read)
