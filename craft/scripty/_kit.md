# Scripty: wishes for the kit
None exists on 28 Dec 2026 (commands and code searched). 1 to 6 give notes, exit 0: numbers cannot judge a line. "Refuses" is only for wrong input.

**1. `film.py lines <project>`: high**
Reads the lines of all shots in order, or the line table of script.md when there are no shots.
Notes: a name called in more than one line in four; three lines in a row whose word counts differ by one at most; no line of one or two words in a talk of eight or more; three questions each answered in full; over 15 words (reel, series) or 25 (film); two lines in a row ending in dots; three equal words in a row in two lines (told twice).
Refuses: a project without lines.
Test: a made-up project with one of each fault gives just these notes; an uneven broken talk gives none; Devanagari and Bengali words are counted right.
Why: `scripty/dialogue`, `scripty/ai-tells`. Thresholds are ours: tune on three scripts the owner likes.

**2. Even lengths, in `film.py animatic` and `film.py lint`: high**
Notes three neighbouring pictures (shots, and `cuts` inside a take) whose lengths lie within 15% of each other, and more than half of all pictures between 3.5 and 5.5 s.
Test: 5, 5, 5 gives a note; 11, 6, 1.5 none; a 12 s take cut at 4 and 8 counts as three and gives a note.
Why: our tea film had 38% such triples, five real films 0 to 2% (`scripty/scene-for-takes`). This is the owner's oldest complaint in one number.

**3. `film.py scenes <project>`: middle**
Reads a table in script.md: `| Scene | Who wants what | Who or what is against it | Different after | Joins by |`. Names empty cells, two neighbours with the same "different after", joins other than but, therefore, meanwhile, and scenes without a shot. No table: one note.
Refuses: nothing.
Test: a row with an empty cell is named; a full table gives nothing; a scene without a shot is named.
Why: `scripty/scene-turn`. It sees that a cell is filled, not that it is good.

**4. `series.py button <series> <episode> <reveal|reversal|deadline|interruption|laugh> "<last picture>"`: middle**
Shown by `board`; `check` notes three alike in a row and an episode without one.
Refuses: an unknown kind (with the list), an episode not in the series.
Test: three alike give one note; the third changed gives none.
Why: MISSING in `scripty/episode-two-minutes`.

**5. `series.py thread open ... --by <episode>`: middle**
A thread gets a last date; `check` names it when it is still open after that episode; `board` shows the date. The present rule about silent episodes stays.
Refuses: a date before the opening episode.
Test: open with `--by e03`, e04 added, still open: one note; closed in e03: none; without `--by` nothing changes.

**6. `manga.py turns <project>`: middle**
For a book in pages: for each page turn the last panel before and the first after it (picture, words); names a turn whose first panel is smaller than the page's average. Scroll: says there are no turns.
Refuses: nothing.
Test: a four page book gives the right pairs in both reading directions; a small first panel is named.
Why: MISSING in `scripty/page-beats`.

**7. `film.py dub ... --dry`: low**
Before any recording: estimated seconds for each line of `lines/<language>.json` (from the speaker's own recorded speed) against the seconds it has.
Refuses: the same as `dub`.
Test: a line twice as long is named; nothing enters the queue.
Why: today a line that is too long is found only after recording (`scripty/dub-lines`).

Exists by now, struck from the list: captions and dub in other languages (`film.py subs`, `dub`), cuts inside a take (`cuts`), verdict of a finished work (`film.py verdict`), check of the joins (`look.py seams`).
