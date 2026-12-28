---
id: editor/sound-over-cut
roles: editor, sound, director
formats: film, series, anime, reel
steps: edit, sound
when: Cuts are heard, sound jumps with each clip, or you plan J and L cuts
gist: Let picture and sound change at different moments, and lay one unbroken room sound under every scene.
words: j cut, l cut, split edit, audio jumps, room tone, ambience, sound changes at cut, overlap, prelap, seam heard, background sound
see: editor/flow, editor/match-on-action, director/transitions, editor/dialogue
---
## Why
The ear notices a break faster than we admit, and generated clips each bring another room. In the experiment on hidden cuts, running sound was what made them hidden.
## Do
- Per scene one bed: the room, from before its first to after its last frame, one level.
- J: next sound first. It pulls forward: a voice, steps, the next place.
- L: old sound stays. It lets something sink in, or shows the listener.
- Put the overlap in a pause or under a line end, not two voices at once, unless they fight.
- Fades at each join that lie OVER the cut, begun some frames before it; places melt into each other more slowly (a guide: 10 frames for a clip, begun 6 before the cut; 24 between two places, as an even crossing without a dip). A sound that swells seems to go on, one that starts hard is noticed.
- No hole: every gap between lines holds the room. Take it clean from the unused ends of a take; long enough, or its repeat is heard.
- Real sounds (step, chair) cross the cut whole.
- Listen once with eyes closed.
## Avoid
- Every cut split by the same amount.
- Long early sound nobody can place, unless the riddle is wanted.
- Music that ends on the picture cut.
- True silence by accident: even a quiet place has air.
## Decide
How long? Makers differ: from a few frames to about one second inside talk, several seconds between scenes. So choose by ear: until the next clear pause or meaning.
- Straight cut of both: for a blow, a joke, an entrance, the end of a dream.
- Shots that do not belong together must be one place, or two lines one thought: one music or room sound without a break over all of them.
- New place: its sound under the last look of the old one.
## Example
Office, she closes the file; under it, very low, swings creak. She looks at the clock. Cut: playground, one child left. The creak was late, like her.
## With our tools
- `early`: 0.4 takes sound from BEFORE `from`, so `from` must be at least 0.4 (times speed); `late` needs seconds after `to`. The kit shortens them silently when the take has no more: look at the result.
- Bed: `{"file": ..., "at": ..., "loop_to": ..., "db": ..., "in": ..., "out": ..., "part": "effects"}`. Takes' own rooms: `db` down.
- `duck` for music under speech.
- `look.py seams <film>` measures 0.4 s on both sides of each cut and prints LISTEN where the level jumps. A jump you want (blow, joke): say so in `note`. No LISTEN is no proof: a room can change its colour at one level, so hear it.
MISSING: a warning when `early` or `late` is cut short; one bed per scene laid by itself; own fade length for the clip sound at a cut.
## Checks
- Eyes closed: is each scene one room?
- Do some cuts have sound before and some sound after the picture?
- Does no word or step get chopped?
## Sources
- Roberts, The Editor's Guide to DaVinci Resolve 20, lesson 2, 3, 8: voice before picture as in life, fades across the join, sound nearly always present (read)
- [Frame.io Workflow Guide](https://workflow.frame.io/guide): room tone: gaps, loops, where to find it (read in part)
- [Gardner, Close-Ups, ch. 12](https://ohiostate.pressbooks.pub/introfilm/): one sound makes one place; sound seldom cut with the picture in talk (read)
- Flückiger, Sound Design, ch. 8: swelling and hard starts (as noted by the sound student; not read here)
- [Smith and Martin-Portugues Santacreu, Match-Action (2016 preprint)](https://eprints.bbk.ac.uk/id/eprint/14904/1/CutDetect_MediaPsych_timjsmith_unblind_preprint.pdf): sound as scaffold across the cut (read in part: discussion)
- [Pacing House, J cut and L cut](https://pacinghouse.com/guides/j-cut-and-l-cut/): effects of J and L, room tone, fades, lengths, not at every cut (read)
- [FlashBoards, How to edit a dialogue scene](https://flashboards.yaroflasher.com/learn/editing/editing-dialogue-scenes/): overlaps make talk flow (read)
