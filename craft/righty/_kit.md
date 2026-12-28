# Wishes for the kit: righty (checked against kitlib on 28 December 2026)
Each is something a script can do. None decides a legal question: it shows facts and stops where only the owner may go on.

Done by now, struck: prompts leaking out of delivered films (`film.py deliver` strips and refuses); an answer tied to the exact files (`lib.py rights`, `approve`); a voice without a word on consent (`lib.py approve`); models of asset files from the job log.

1. **Where may it be shown? HIGH**
   Does: `models.json` gets per model `licence` (link), `not_in`, `earn` (yes, no, ask), `show` (words), `read_on`. New `film.py where <production>` finds the model of each take, still, voice and song of `edit.json` in the job log and prints the strictest rule; `deliver` writes it as `RIGHTS.txt`.
   Refuses: `deliver --for <countries>` or `--earning` against a licence, unless `--owner-said`. Unknown maker = "not known", never free. `read_on` older than 60 days: warning.
   Test: fake log with one H3 take: prints EU, UK, US, KR; `--for IN` passes, `--for US` stops; a hand-placed clip is "not known"; the fast H3 copy inherits H3.
2. **Label step. HIGH**
   Does: `film.py label <production> [--lang bn] [--whole]`: writes the notice as small title and end card, puts a short notice, tool and date into the file data of web, phone and master (deliver leaves none today), and a spoken notice in front of a song.
   Refuses: a public pack without it; prompts, seeds or paths in the data.
   Test: deliver 5 seconds, read the notice back with ffprobe from all three files; no `class_type` inside; a home-only film passes without.
3. **Consent with an end. HIGH**
   Does: `lib.py consent <asset> --who <short name> --paper <file> --for <productions> --until <date> --use private|public|earning`. The paper stays in a private folder and never enters a pack.
   Refuses: `render.py add` with an input from a person's asset when no consent covers this production and day. Today only voices are asked, only at approval, and any text passes.
   Test: no paper stops; paper passes; other production or yesterday's end stops; a designed voice passes.
4. **Clearance index. MIDDLE**
   Does: `rights.py pack <production>`: from assets, job log and `edit.json`: people and consents, cue list, rights answers, models with licence date, labels, fonts, open holes. One page, no private data.
   Counts as hole: answer for an older version; music without licence line; font without licence.
   Test: a production with one uncleared poster and one old answer shows exactly two holes.
5. **Origin of each input. MIDDLE**
   Does: `render.py add` asks for `--from "own photo | bought | CC BY <link> | look-only"` for an input no job here made.
   Refuses: `look-only`; ND licences; warns at NC when earning, and at SA.
   Test: input from an earlier job passes; foreign file without a line stops; `CC BY-ND` stops.
6. **Premiere flag. MIDDLE**
   Does: `studio.py` keeps "festival: yes, no, open" per production; the release step prints it.
   Refuses: a pack marked for the open web while it is "yes" or "open", unless `--owner-said`.
   Test: "open" stops, "no" passes, trailer passes always.
7. **The human part. LOW to MIDDLE**
   Does: `studio.py human <production> "<what>" --file <f> --by owner|crew`: dated line with checksum for text, sketch, change, arrangement; choices are listed apart.
   Refuses: a line without file; "owner" without his words.
   Test: missing file refused; list shows made and chosen in two parts.
8. **Free since when? LOW**
   Does: reckons the end year from death, first print and country (table in `righty/old-works`).
   Refuses: an answer when a date is missing.
   Test: died 1941: India free from 2002; printed 1935: USA until 2030.
