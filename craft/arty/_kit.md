# Wishes of arty for the kit
Checked against kitlib on 28 Dec 2026. Exists already, so struck: `look.py seams`, `look.py zoom`, `look.py same` (also two of the cast against each other), `film.py verdict`, `cuts` in shot files, colour strip in `film.py board`.

1. **One light text per scene** (value: high)
   - Does: a scene file in the project holds the light block, the ratio, the screen side for each camera spot, and what stays or changes; `film.py prompt` puts the block unchanged into still and clip of each shot of that scene.
   - Refuses: a shot whose scene has no light; an unknown camera spot. Notes: other light words in the shot, more than five clauses.
   - Test: two shots of one scene carry the same sentence; a third that says "warm sunset" gives one note; an old project without the file gives the same prompts as before.
   - Cards: light-plan, flow.

2. **`look.py light`: where the light falls on a face** (high)
   - Does: takes the largest face, compares left and right half: brighter side, ratio (light values, not screen values), depth of the skin against `--master`, share of burnt and of black skin. One row for each still, so a scene can be read at a glance.
   - Refuses nothing; notes only, because clothes, pose and grade disturb it. No face found: "not checked", never "good".
   - Test: a mirrored picture changes the side; 30 per cent brighter gives the skin note; a picture without a face says "not checked". Then try it on deep brown skin and on drawn faces and write down where it fails.
   - Cards: lighting, portrait-light, light-plan.

3. **`look.py tells`: one board of the places that betray us** (high)
   - Does: crops eyes, mouth, both sides of the head, hands and visible letters at full size on one board, with the mirrored whole picture beside them.
   - Refuses nothing; says which parts it did not find.
   - Test: a portrait gives at least four crops; an empty street says "no face, no hands" and ends without error.
   - Cards: tells, face-hands.

4. **Grey and small view: `look.py board --grey --small`** (middle; cheap)
   - Does: the same board in grey and at stamp size; with a face found, the step in lightness between face and the ring around it.
   - Notes: a step under about 10 of 100. The number is ours; set it after ten real stills.
   - Test: grey board has no colour; face pasted on a ground of its own tone gives the note, on black it does not.
   - Cards: composition, figure-ground, distinct-faces.

5. **Planned colour stamps above the board** (middle)
   - Does: one planned stamp for each scene, printed by `film.py board` over the strip it already makes from the stills.
   - Notes: still far lighter or darker than its stamp.
   - Test: dark stamp over a bright still gives one note; without stamps the page is unchanged.
   - Card: colour-script.

6. **Plan and marks as data in the place asset** (middle)
   - Does: sources of light, doors, sizes and ten marks as fields; picky gets them with each still.
   - Refuses: a place approved without marks.
   - Test: `lib.py show` prints them; a place without them cannot be approved, old approved ones stay.
   - Card: place-sheet.

7. **Crude room of boxes with camera spots** (low until 1 and 2 run; much work)
   - Does: renders a grey guide picture for each camera spot from the plan, as source for `media.py image edit`.
   - Refuses: a camera inside a wall or a lens that needs more distance than the room has.
   - Test: door and counter have the right order and size from two opposite spots.
   - Cards: place-sheet, lens-height.

8. **`look.py choose A B C [D]`: a fair choice** (high; small)
   - Does: copies under neutral letters without version numbers, writes one board for each pair in both orders (3 pictures: 6 boards), keeps the key in a file, counts the answers, prints the winner or "open".
   - Refuses: a picture that `film.py pick` or `manga.py pick` has refused; answers of the maker; a win in one order only.
   - Notes: "these are one picture": when all candidates have nearly the same outline at stamp size, there is no choice, only repairs. The limit must be set on real sets.
   - Test: three copies of one picture with a changed scar give the note; the same answers in another order give the same winner; a refused one stops it.
   - Cards: choose-among.
9. **Step of the fault in a refusal** (middle; cheap)
   - Does: "no" in `film.py pick` and `manga.py pick` takes part, act, company, form or slip as its first word; `learn.py` counts by it.
   - Refuses: a "no" without a thing one can see. Notes: another seed after a no at part or act.
   - Test: "no act: eyes left, strip right" is taken, "no weak" is refused.
   - Card: refuse-by.
