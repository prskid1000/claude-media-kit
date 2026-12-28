# Wishes of the researcher for the kit
Checked against kitlib on 28 Dec 2026: none of these exists yet. Struck: "/produce calls the researcher" (it does, step 2). A plan can already be stored with a place as an extra role in `lib.py`.

1. **A world file with a check** (value: high)
   - Does: `studio.py world <project>` writes an empty `world.md`: head (district, year, month, faith, purse), then KNOWN, LIKELY, INVENTED, NEVER, three gifts. `world <project> check` tests it; writer, artist, director, continuity and critic get it with the handover.
   - Refuses: an empty head field; a KNOWN line without link, file or source number; fewer than three NEVER lines; more than 3,500 characters.
   - Test: one KNOWN line without source is refused and named; mended, it passes; an old project without the file works as before.
   - Cards: world, fact-sheet.

2. **NEVER words against script and prompts** (high)
   - Does: `film.py lint` and `manga.py lint` read the NEVER lines and flag their words in dialogue, signs and prompts, with shot number.
   - Refuses nothing; a note only. Leaves negative prompts alone. Finds words, not things in pictures, and says so.
   - Test: "plastic bottle" in one prompt and in one negative prompt gives exactly one note.

3. **"Indian" without a place** (high, small)
   - Does: `film.py lint` notes "Indian", "Bengali", "traditional", "village" in a prompt that has no district or city, and no season or year; and always "vibrant", "exotic", "colourful village".
   - Test: "traditional Indian village" is noted; "commuter station north of Kolkata, July, wet bench" is not.
   - Cards: india, world.

4. **Keep the page** (middle)
   - Does: `studio.py source <project> <url> "<what it proves>"` saves text and raw page into the project's `sources/`, with address, date and SHA-256, and gives a number (S3) for world file and dates. `source <project> check` lists numbers cited but not saved.
   - Refuses: more than 20 MB; an address with login or personal detail; a second try after a refusal by the site. Never runs what it saved.
   - Test: a page from a local server is saved; stop the server, the copy still opens and its sum still fits.
   - Cards: source-check, timeline.

5. **Reference pictures with their papers** (middle)
   - Does: `lib.py ref <project> add <file> --maker --year --place --link --right model|eyes --look "<what to see>"`; also `list`, `check`.
   - Refuses: an empty field ("not known" is allowed, but the picture then proves nothing); a picture from our own output folders; a picture marked `eyes` as input of a model.
   - Test: add without year is refused; an `eyes` picture handed to a shot stops the shot.
   - Cards: pictures, rights/references.

6. **Table of dates** (middle)
   - Does: `studio.py dates <project> add "<when>" "<where>" "<who>" "<what>" --source S3|deduction|invented`; prints in order, shows the gaps, sets two dates of one event side by side.
   - Refuses: a line without source word; a date it cannot order ("about 1974" is allowed).
   - Test: three lines added in wrong order come out right; one without source is refused.
   - Cards: timeline.

7. **Our own hard test shots for models** (low until a new model comes)
   - Does: a fixed list of five shots (two hands and a cup, sari pleats while walking, a Bengali sign, tea poured, two people touching) with old results beside the new, names hidden.
   - Test: the same model twice gives a draw.
   - Cards: tools.
