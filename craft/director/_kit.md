# Kit wishes: director
Compared with the kit's scripts on 28 Dec 2026. All six wishes of the first pass are still open; what exists now was taken out of them: `cuts` with `over` inside a take, `look.py seams`, `film.py verdict`, `sides` and `cross`, the refusal of a moving camera under speech. Two takes compared in the scene work today with a second edit file.

1. **Scene file that its shots inherit. HIGH**
`scenes/<scene>.json`: `question`, `turn` (shot and second), `after`, `weight` 1 to 5, `place`, `light`, `lens`, `room` (sound). A shot with `"scene"` takes light and lens into `film.py prompt`, unless `"differs": "<why>"`. `film.py board` prints question, turn and weight above the scene.
Refuses: three or more shots of one scene without the file; empty question, turn or after; a turn that names no shot.
Note: `film.py lint` already reads a field `scene` of a shot to know "same place"; use the same name.
Test: two shots, light written once, both prompts hold it. Delete `turn`: lint names it.

2. **`over` between two shot files. HIGH, small**
Today lint asks for the carrier only inside `cuts`. Also for two neighbouring shots of one scene; `"over": "break: <why>"` is allowed.
Refuses: an empty one. FLAG: none of its nouns stands in `action` or `sound` of the next shot.
Test: a pair with, without, and with a break.

3. **Looks. HIGH**
`looks`: {"asha": {"to": "ravi", "side": "right", "height": "up"}}. The words go into the prompt.
Refuses: two singles in a row of people who look at each other with the same side; up answered by up. `"to": "away"` without `why`.
FLAG: a line, two people, no `looks`.
Test: both to the right: one fault; one turned: none.

4. **Size of each picture. MIDDLE**
`size`: far, wide, medium, close, detail, also in `cuts`. `film.py board` draws the row of sizes over the scene with the turn marked.
FLAG, no refusal: three equal in a row; far or wide straight to close; four close or detail without a wider one; the closest view more than one shot before the turn; a detail whose thing was in no earlier shot.
Test: medium three times gives one flag.

5. **Floor plan that is calculated. MIDDLE, the largest work**
In the scene file `plan`: furniture and doors as points in metres; per shot `stand` {person: [x, y]} and `camera_at`. Lint works out left and right and compares with `sides`; names a crossed line without `cross`; prints the distance of each pair. `film.py board` draws it from above.
FLAG: one distance in a whole talk of four shots or more; a person whose place differs from the shot before without a walk in either action; two views of one person with less than about 30 degrees between them and the same size (30 is ours).
Shots without positions are listed as "not checked".
Test: camera mirrored over the line: one fault; with `cross`: none.

6. **Eyes strip. MIDDLE, needs tuning**
`look.py eyes <clip>`: the face finder gives two eye points; cut both eyes out of each frame, print one numbered strip, mark frames where the dark of the eye vanishes for 2 to 8 frames.
FLAG, never HARD: equal distances between the marks; a large face over 6 s in which the eyes neither close nor shift at all. Not simply "no blink": good film actors blink very little.
It says itself that turned faces and glasses were not judged.
Test: a still held for 8 s gets the flag; `anime.py blink` output shows marks at its known times.

7. **Test set for staging, not code. MIDDLE**
Five recipes of `director/staging-recipes` (1, 3, 8, 9, 13), one draft each, answered with yes or no by the critic. Until then nobody knows which the model follows. Costs GPU time: `studio.py estimate` first.
