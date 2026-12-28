# Kit wishes of continuity, still true on 28 Dec 2026
Done since the first list: `look.py seams` (rows for all real cuts, also `cuts` inside a take, loudness on both sides); `film.py verdict`; scenes that go on inside one take (`cuts`).

1. **A key that is dropped. High.** `film.py lint` compares `after` with the next `before` only for keys that stand in both, so forgetting one passes in silence.
   Does: same place, neighbour shots, key in `after`, not in the next `before`: "s04 -> s05: letter was 'in left hand', then nobody says". Only for people and things that are in one of the two shots.
   Refuses: nothing, a FLAG; `"handover"` that names the key silences it.
   Test: with the key, without, other place, with handover.
2. **State in the order of the cut. High.** lint goes by file name; after the edit others are neighbours.
   Does: `film.py covered <project> [<name>]` runs the same comparison of `before`, `after`, `sides` over the clips of `edit.json`; a clip that ends before the action of its shot is done is named.
   Refuses: a jump of side without `cross`, as lint does.
   Test: swap two clips: a fault appears that lint does not show; swap back: gone.
3. **Entries, exits, travel. High.** Fields per picture: `"enters": "left"`, `"exits": "right"`, `"travels": "right"`, values left, right, near, far.
   Refuses: other values. FLAGs: exit right, next picture of the same person enters right; travel turns with no view of near or far between. `cross` with a reason silences.
   Test: postman three times right, then left; the same with a view from behind between.
4. **Looks. Middle.** `"looks": {"x": "right down"}` per picture; FLAG when two facing people look to the same side in neighbour singles. Shared wish with director. Test: right and left pass, right and right flag.
5. **Jump of the main face. Middle.** `look.py seams --faces`: with the face finder of the kit, centre of the largest face before and after each cut, printed in shares of the picture; FLAG when the SAME person moves more than 0.25 of the width in one place. No verdict on reverse views. The number is a guess: tune it on films that passed.
   Test: a still and its mirror image; a still with itself.
6. **Kind of seam and story day. Middle.** Shot fields `"seam": "++-"` and `"day": 2, "hour": "19:30"`.
   Refuses: other signs; a day that goes back without `"flashback": true`. FLAGs: time minus with all of `before` equal; another day with the same `clothes` text and state.
   Test: one pair for each rule. `film.py board` could print day and hour above the picture.
7. **Good seconds of every take. Middle.** `film.py pick ... --good 0.8-5.1 --for "listening"`, for refused takes too, kept with the answers; `film.py covered` then prints the lined table: line by shot, seen or heard, and lines with one choice or none.
   Refuses: a range past the end of the take. Test: two picks add, they do not overwrite.
8. **State in manga pages. Middle.** `before`, `after` per panel in `pages/*.json`, compared by `manga.py lint` as in films and by `series.py check` between chapters, which today reads shots only. Test: plaster left, then right.
9. **Strip of one person. Middle.** `manga.py strip <project> <character>`: all heads measured by `heads`, cut out, in order, on one sheet with page and panel. The same for films: `look.py seams` pictures by person. Refuses: panels without heads, by name. Test: three pages, two people.
10. **Light of a scene. Low.** `scene` file with hour, source and its place in the plan; each picture gets its screen side from the camera's side. Refuses: a camera without a side. Test: front view left, reverse right.
11. **seams for older cuts. Low.** When nobody noted the cuts, it asks for `--cuts`; it could offer the list from `cutting.py check` when a project lies above the file. Test: a film made before the note existed.
