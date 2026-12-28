---
id: picky/flow
roles: picky, cutty, camy
formats: film, series, anime, reel
steps: edit, sound, review
when: single clips passed and you must judge the joined scene, or it feels like a new animation every few seconds
gist: Judge the scene as one thing: look at each join, not each clip, and ask whether body, eyes, light, sound and question go on across it.
words: flow, joined scene, choppy, jump, join, cut, restart, continuity, disconnected, transitions, stutter, rhythm, seam
see: picky/bar, camy/flow, cutty/flow, scripty/flow, picky/dullness, picky/blind-spots
---
## Why
Each clip begins from a picture at rest and ends at rest, so it can be perfect alone and still break the scene. The fault lives in the join, where nobody looked.

## Do
1. **Whole scene first**, three times: with picture and sound; sound only; picture only. Where do you feel a new start? Write the second before looking for the cause.
2. **Join table**, one row for each cut, from half a second before to half a second after:

| Cut at | Movement goes on? | Eyes lead there? | Place, light, clothes, hands same? | Mood carried? | Sound bed unbroken? | Why cut here? |
|---|---|---|---|---|---|---|

3. **The restart test.** After the cut, does the person begin from stillness? Before the cut, did they come to rest? Both at once is a restart. Two restarts in a scene: refuse the scene, not a clip.
4. **The metronome test.** List shot lengths. If most lie within a second of each other, it ticks. Share of shots within 15% of the middle length: ours 60%, four real films 10 to 24%, single scenes 5 to 50%. In a scene of 7 or more shots the longest is at least 3 times the shortest (real scenes 3 to 51, ours 2.3).
   **Already moving**: in real films half to four fifths of the shots move in their first 5 frames, in the calmest scene 3 of 10. Ours: none.
   **Voice over the cut**: in talk at least 1 cut in 6 falls under a line, or sound leads or trails.
5. **Direction and angle.** Do looks and movements keep their side across the cut? A change of view of less than about 30 degrees on the same person reads as a jump. Lost where people stand: a wide view is missing.
6. **Sound distance.** Far picture, near voice, or the same room heard from everywhere: the space falls apart.
7. **Same person, same time?** Breath, tears, wet hair, anger: do they arrive in the next shot at the same strength?
8. **Take a cut out** in your mind. Better without? Then it was only the end of a clip.

Weigh reasons in this order: feeling first, by far; then story; then rhythm; then where the eye is; then space. A small slip in the position of a cup with the feeling intact may pass; perfect cups with a dead feeling may not.

## Avoid
- "All takes picked, so the scene is fine."
- Proposing a dissolve or music to cover a restart.

## Decide
- One bad join: trim or change the cut point; an insert or reaction from the same moment.
- Every join bad: the scene was planned as clips. Back to `scripty/scene-for-takes`, new stills laid side by side, then new takes with action running at both ends.
- The act itself is missing (a taken key, an opened fist): no trim helps; show it or let time pass.
- Inside one place no jump in colour or brightness that the eye notices without a cause in the picture (numbers: `picky/bar` 11).
- Sound breaks but picture holds: sound's job, no new takes.

## Example
"0:12.6 restart: he has set the pot down and rests; next shot he lifts his head from rest. Light 1 step cooler. Bed of rain drops for 0.2 s. Third restart in 20 s. REJECT scene, keep takes 2 and 5."

## With our tools
- `look.py sheet F --from s --to s --every 8` over each cut; `film.py cut` before judging.
- `look.py seams <film>`: each cut as a row of four pictures (half a second before, last, first, half a second after) with the loudness on both sides. It shows state and light, not motion: say so.

## Checks
- Does some movement, look or sound cross each cut?
- Are there fewer than two restarts in the scene?
- Do shot lengths clearly vary for a reason?
- Does the background sound run through without a hole?
- Does feeling carry over at the same strength?

## Sources
- StudioBinder on Walter Murch's Rule of Six, https://www.studiobinder.com/blog/walter-murch-rule-of-six/: order of reasons for a cut, feeling above half (read)
- David Bordwell, The Hook: Scene Transitions, http://www.davidbordwell.net/essays/hook.php: links by sound and picture between scenes (read)
- Graig Uhlin, Introduction to Film & TV (CC BY), https://open.library.okstate.edu/introfilmtv/, part IV Editing, V Sound: screen direction, 30 degrees, establishing and re-establishing, sound perspective (read)
- Restart and metronome tests: [ours]. Numbers measured on Sintel, Spring, Tears of Steel, Pioneer One; ours is one film of ten shots
