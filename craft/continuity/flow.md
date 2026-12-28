---
id: continuity/flow
roles: continuity, critic, editor, director
formats: film, series, anime, reel
steps: storyboard, edit, review
when: All details match and the scene still does not feel like one continuous event
gist: Matching is not flowing: check at every seam that time, action, sound, energy and attention go on.
words: flow, continuous, matches but choppy, seam, energy, restart, time gap, does not flow, one scene, joined clips
see: director/flow, editor/flow, continuity/seams, continuity/action-match, continuity/light, continuity/triage
---
## Why
Breaks of action count far more for "something new begins" than breaks of place. So a list of clothes and cups can be perfect while each clip starts a new event. A viewer who must work out how two shots belong together looks at the editing, not at the people.
## Do
At every seam ask seven things; write + or -:
1. TIME: how many seconds pass between the two frames? Say a number. Intended?
2. ACTION: is something unfinished before and going on after?
3. ENERGY: mood, pace, breath, voice level the same? Professionals match these like clothes.
4. LOOK: who looks where; is it answered? A look, a movement or a sound asks a question; the next shot answers it.
5. SOUND: does the room go on; is a sound cut off?
6. KNOWLEDGE: does the face still know what it just heard?
7. PLACE: sides, distances, objects; is the main thing found at once?
Then the whole: how many minutes has the scene in the story? Does light, tea, cigarette agree?
## Avoid
- Handing in only object faults.
- Asking for everything to match where a jump in time is meant: `continuity/cut-kinds`.
- Letting all action come to rest inside a scene: it reads as its end.
## Decide
- Two or more minus in 1 to 5: a flow fault. It goes to director or editor before any small mismatch.
- Minus only in 7: a thing on the side: `continuity/triage`; the main person: as serious as a flow fault.
- All plus and still dead: no question in the scene; report that.
## Example
S4 she runs in, out of breath: "He's gone." S5 the brother, calm, in a clean pose. Clothes, side and lamp fit. Minus: energy, look, knowledge, sound (her breath stops). Repair: S5 begins with him already half out of the chair; her breathing goes on over it.
## With our tools
- On paper: extend `before` and `after` by energy and what the hands are doing: `"after": {"mira": "standing, out of breath, letter in left hand, looking at the door"}`; the next `before` must say the same.
- In the cut: play from 3 s before to 3 s after each seam, with sound. An agent sees only sheets and measured sound: say plainly that movement was judged from frames.
`look.py seams <film>`: each cut as a row of four pictures (half a second before, last, first, half a second after) with the loudness on both sides. How to read it: `continuity/seams`.
MISSING: energy and look as checked fields.
## Checks
- Does every seam have a plus at action, look or sound?
- Can the time passed at each seam be told?
- Does each face still carry the last thing that happened?
## Sources
- [Magliano and Zacks, Continuity editing and event segmentation (2011)](https://bpb-us-e2.wpmucdn.com/sites.wustl.edu/dist/e/952/files/2017/09/maglianoandzacks2011-22vhbrv.pdf): action breaks against breaks in space and time (read in part: abstract, discussion)
- [Smith and Martin-Portugues Santacreu, Match-Action (2016 preprint)](https://eprints.bbk.ac.uk/id/eprint/14904/1/CutDetect_MediaPsych_timjsmith_unblind_preprint.pdf): movement and sound across the cut (read in part: discussion)
- [DGA Quarterly, interview Dan Attias (2018)](https://www.dga.org/craft/dgaq/issues/1803-summer-2018/dga-interview-dan-attias): the director reminds actors, who shoot out of order, what they just learned (read in part)
- Smith, An Attentional Theory of Continuity Editing (2006), https://era.ed.ac.uk/handle/1842/1076: ch. 2.2-2.3 question and answer over the cut, cost of a break; 5.1.1 rest as end; 7 (read)
- [Feuillette, Le métier de scripte (2004)](https://www.lesscriptesassocies.org/IMG/pdf/me_moire_le_me_tier_de_scripte.pdf), III.1.B: mood, rhythm and voice level as raccords (read)
- [ours] the seven questions as a list
