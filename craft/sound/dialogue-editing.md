---
id: sound/dialogue-editing
roles: sound, editor, director
formats: film, series, anime
steps: edit, sound
when: Lines are recorded and picked and must become a talk between people instead of a row of files.
gist: Edit the talk as one piece of music first, with pauses, overlaps and breaths that differ, then lay the pictures against it.
words: dialogue editing, lines sound pasted, pauses, overlap, breath, conversation rhythm, line timing, gaps, reaction, interrupt, off screen voice, choppy talk
see: sound/flow, sound/voice-performance, sound/room-tone-and-ambience, editor/flow
---
## Why
Two actors in a cut talk were perhaps never in one room; the edit must make us believe they were (Purcell). Lines made one by one have no memory of the line before them, so timing is where the talk is built.
## Do
- Lay all lines of the scene without picture. Listen or, for us, look at the times: who waits, who jumps in?
- Give each gap a reason: a quick answer (ready), a long one (hurt, hiding, thinking), none (interrupts).
- Keep breaths before lines; remove only those that disturb. Fill any hole with tone, never with nothing.
- Choose whose face we see by who is changed, not by who speaks.
- Take one voice off screen in each longer scene. An unseen speaker makes the room larger.
- Replace a mumbled syllable from another take rather than a whole line that acts well.
## Avoid
- Each line in its own shot with air on both sides.
- Pauses squeezed out everywhere (`tight`): right for a talking reel, wrong for a scene.
- Talk without a break. Characters need time to listen (Thom).
## Decide
- Line is dull: cut words before you add music. Line and face disagree: keep it, that is drama.
- Two lines overlap: let only the less important words be covered.
## Example
Bad: cut, 0.8 s, "You are leaving." 0.8 s, cut, 0.8 s, "Tomorrow." Better: "You are leaving" begins over his folded shirts; on "leaving" we see her; 2 s, the zip of the bag; "Tomorrow" is said off screen, over her face.
## With our tools
- Times of a file: `words.py times`. Position: `"at"` in `sounds`. The mouth in the take follows `line.at`; move both together (sound/flow has the sum).
- After a line's end the generated mouth may go on moving (lesson 19): cut to the listener there, which is also the better cut.
- `cutting.py check` shows where clips start. MISSING: a view of lines against cuts with the gap lengths.
## Checks
- Do gaps between lines differ by feeling, not by habit?
- Is at least one important line heard on the listener's face?
- Is no gap digitally silent?
## Sources
- [Dialogue Editing for Motion Pictures, John Purcell, publisher's free preview](https://api.pageplace.de/preview/DT0400.9781135040604_A23796517/preview-9781135040604_A23796517.pdf) (chapter 1 read in part, nothing beyond the preview): tasks of the dialogue editor. [Designing a Movie for Sound, Randy Thom, 1999, university course copy](https://people.willamette.edu/~gorr/classes/ids252/lectures/DesigningSoundRandyThom.pdf) (read): wall-to-wall talk, listening. Our own cut files, read 28 Dec 2026: projects/test-tea-stall and projects/scratch-lamp, edit.json, release-reel.json, release-trailer.json: equal gaps of 0.6 to 1.0 s.
- The pause list is [ours].
