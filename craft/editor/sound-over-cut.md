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
- Short fades at each join. Real sounds (step, chair) cross the cut whole.
- Listen once with eyes closed.
## Avoid
- Every cut split by the same amount.
- Long early sound nobody can place, unless the riddle is wanted.
- Music that ends on the picture cut.
## Decide
How long? Makers differ: from a few frames to about one second inside talk, several seconds between scenes. So choose by ear: until the next clear pause or meaning.
- Straight cut of both: for a blow, a joke, an entrance, the end of a dream.
- New place: its sound under the last look of the old one.
## Example
Office, she closes the file; under it, very low, swings creak. She looks at the clock. Cut: playground, one child left. The creak was late, like her.
## With our tools
- `early`: 0.4 takes sound from BEFORE `from`, so `from` must be at least 0.4 (times speed); `late` needs seconds after `to`. The kit shortens them silently when the take has no more: look at the result.
- Bed: `{"file": ..., "at": ..., "loop_to": ..., "db": ..., "in": ..., "out": ..., "part": "effects"}`. Takes' own rooms: `db` down.
- `duck` for music under speech.
MISSING: a warning when `early` or `late` is cut short; one bed per scene laid by itself; own fade length for the clip sound at a cut.
## Checks
- Eyes closed: is each scene one room?
- Do some cuts have sound before and some sound after the picture?
- Does no word or step get chopped?
## Sources
- [Smith and Martin-Portugues Santacreu, Match-Action (2016 preprint)](https://eprints.bbk.ac.uk/id/eprint/14904/1/CutDetect_MediaPsych_timjsmith_unblind_preprint.pdf): sound as scaffold across the cut (read in part: discussion)
- [Pacing House, J cut and L cut](https://pacinghouse.com/guides/j-cut-and-l-cut/): effects of J and L, room tone, fades, lengths, not at every cut (read)
- [FlashBoards, How to edit a dialogue scene](https://flashboards.yaroflasher.com/learn/editing/editing-dialogue-scenes/): overlaps make talk flow (read)
