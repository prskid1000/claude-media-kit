---
id: cutty/hide-the-cut
roles: cutty, camy, matchy, toony
formats: film, series, anime
steps: storyboard, edit, review
when: Every detail fits and still each cut is felt, or you must plan with what cue the picture may change.
gist: A cut passes unseen when the viewer has a reason to look elsewhere just then; only a look pushes the eye away, movement and sound pull it to themselves.
words: stiff cuts, every cut felt, cue, invisible, gaze, head turn, reverse angle, eye, attention, smooth, noticeable cut, same place on screen
see: cutty/cut-point, cutty/match-on-action, matchy/attention, matchy/screen-direction, cutty/dialogue
---
## Why
Details that match do not hide a cut. It is hidden when there is no jolt, when a change is expected, when the mind is still busy with what just happened, or when the eyes are travelling: during the jump of the eyes we hardly see. Stiff cutting changes the picture when nothing asks for it.
## Do
- **Name the cue of every cut** before you set the frame: look, head turn, first word, start of a movement, a thing leaving the frame, a sound. No cue: find one within half a second, or do not cut.
- **Push or pull?** Only a look sends attention OUT to a place not seen. A movement or sound draws it to ITSELF.

| Cue | Where the new main thing may stand | Cut |
|---|---|---|
| look or head turn to someone unseen | elsewhere: on the side the look points to | let the look stand 3 to 4 frames, then cut |
| start of a movement | same place on the screen as the moving part | just after it has begun |
| other person begins to speak, or turns | each keeps his own side and height | on that first sign: eyes are already crossing |
| person leaves the frame | opposite edge | fully hidden is what viewers wait for; half works by catching the eye; still whole in view is worst |
| no cue at all | clearly another place, and the strongest thing in the new picture | rather not |

- **Not at the rest between two deeds.** There one event ends for the viewer and he looks up. Cutting there says "new part": good for a new thought, bad for a smooth line.
- **Leaving out time:** take the middle out of a deed, never the moment where it changes (the hand reaches, lets go, turns). A missing middle is not noticed, a missing turning point is.
- **Listener first.** In talk the listener's eyes or breath go before his word: cut on them, and the scene lives without more cuts.
## Decide
- Same main thing, same place, only the ground changes: expected, no overlap; unexpected, repeat about one frame; better, move him on the screen.
- Main thing suddenly elsewhere: about one frame less.
- Long talk, 30 s and more: hold while nobody's attention turns. Each cut needs a turned look, a word that hits, or a hand; four such cues are four cuts.
## Avoid
- Look, then cut to something nobody looked at. A look that lasts a second before the cut: the eye has come back.
- Cutting on every cue. The cue gives leave, the story gives the reason.
## Example
Tea stall, two people, 32 s. She pours, he counts coins: one shot, 14 s. His hand stops: she looks up (cue). Four frames, cut: his face, on the side she looked to. He says nothing; his eyes go to the road. Four frames, cut: the bus. Three shots, each asked for by somebody in the picture.
## With our tools
- Order the cue: "at second 4 she turns her eyes to him" is part of the take's text; without it the editor has nothing to cut on.
- `look.py close <take> --at <s>` finds the first frame of the look; `look.py seams` shows whether the new face stands where the eye lands.
- In `note` of the clip write the cue in one word. An empty note is a cut to doubt.
## Checks
- Has each cut a named cue?
- After a look: is the thing looked at the next picture, on the right side?
- After a movement: is it at the same place on the screen?
- Is no cut at the full rest of both people, unless a new part begins?
## Sources
- [Smith, An Attentional Theory of Continuity Editing (2006)](https://era.ed.ac.uk/handle/1842/1076): ch. 3 (ways to hide, push and pull, look held 125 to 167 ms, breakpoints, talk), 4.4 and 4.5 (exits tested), 6.4.6 (frames more or less) (read, December 2026). The exits were tested with a plain moving shape, not with people.
- Table form, notes and the stall: [ours]
