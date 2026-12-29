# Picky: kit wishes still open, by value
Done and struck: `film.py verdict` with delivery asking for it, `look.py seams`, `cuts` in shot files, prompt leaks closed.

1. **Measured joins** (high). `look.py seams` prints per cut: colour jump (distance in Lab a, b) and brightness jump (L), mean of 3 frames before and after; movement in the first 5 frames of each shot after taking out the camera's (90th percentile of flow left, in % of picture width a second); and per scene: longest to shortest, share within 15% of the middle length, share of cuts under a line.
   Marks, never refuses the file: colour over 15, brightness over 20 inside one place; fewer than 3 of 10 shots moving; ratio under 3 in 7 or more shots. Says "place unknown" when shots carry no place.
   Test: one clip cut in two, second half tinted: marked; untouched: not marked. A still held 0.5 s before a clip: "at rest". A pan over a still picture: no subject movement. Known lengths give the known ratio.
   Source: `picky/bar` 5, 8, 10, 11.

2. **Blind round** (high). `tune.py blind <ours> <real> <real> <real>`, then `tune.py blind answer <id> <A-D|none> --sure 50-100 --by "@s what"`. Same length, size, frame rate, loudness, export; no metadata; random letters; key kept out of the printed text; some rounds without ours (a fourth real piece). Alone it prints rounds, hits, real pieces accused, chance and the exact binomial limit.
   Refuses: fewer than 3 real pieces, a second answer to a round, a sure without a place, the word "indistinguishable" under 20 rounds.
   Test: made-up answers against known limits (4 pieces: 8 rounds 5, 20 rounds 9); the four files show no origin in ffprobe; the key is in no output.
   Source: `picky/blind-test`.

3. **Verdict for a manga** (high). `manga.py verdict`, same form as `film.py verdict`, places as page and panel; `manga.py book` refuses without a passing one for these very pages.
   Refuses: a +1 without page, fewer than 3 strengths, empty `--unseen`, any -1, sum under +2.
   Test: book without a verdict refused; with one it passes; one page redrawn: refused again.
   Source: `picky/verdict`.

4. **What no check covered** (middle). `look.py check` ends with a fixed list of what it does not measure for this file (rhythm as felt, acting of the voice, accent, wit), ready for `--unseen`. Refuses nothing.
   Test: a silent clip lists no voice line, a clip with speech does.
   Source: `picky/blind-spots`.

5. **Voice line table** (middle). Per line: length, words a second, gap before it, loudness, longest pause inside, sound under the pauses. Marks: all gaps alike, all lines at one level, pauses of digital silence. Never says "natural".
   Refuses: a file without speech.
   Test: three lines with equal gaps are marked; the same lines moved by hand are not; true silence put into a pause is found.
   Source: `picky/ai-tells-voice`.

6. **Question sheet** (middle). One picture a shot, its line and second side by side for the whole cut, with an empty column "what do I want to know now?". Lets a fresh picky find the dull place in one look.
   Refuses: a cut whose lines have no times.
   Test: number of rows equals number of shots; each line stands at its shot.
   Source: `picky/dullness`.

7. **First second of a clip** (middle). `look.py start <clip>`: sheet of the first second at 12 frames a second and movement per frame; marks stand-still-then-start. Not needed if 1 is built with a sheet.
   Test: a clip with 0.5 s of frozen frames before it is marked.
   Source: `picky/ai-tells-film`, `picky/bar` 8.

8. **Answers of viewers** (low). `studio.py viewers <project> "<person A> @0:22 looked away; retold: ..."`; alone it lists places named by two or more as "3 of 5". Letters only.
   Refuses: e-mail addresses, phone numbers.
   Test: two persons within 2 s are joined, one alone is not.
   Source: `picky/test-audience`.

9. **Shelf of lawful references** (low, needs the owner). Links and licences, fetched when needed, never stored twice. Missing kinds: drawn Japanese anime, Hindi or Bengali drama, reels.
   Source: `picky/compare-real`.

10. **Grades that cannot be rounded up** (high). `grade.py give`: every answer, also A and B, needs a place (page, `@second`, `[x,y,w,h]`, scene) and may be "unsure", which stays shut. On an unchanged piece a pass after a refusal does not open: a third judge must agree. A scene's sum takes in the cut and its sound, not only the takes.
   Test: "A it is good" is refused; D by one, B by another, same content: still shut; `edit.json` changed: the scene's grade is void. All three failed on 29 Dec 2026.
   Source: `picky/grading`.

11. **Second judge and shelf** (high). `grade.py` asks for a second row by another judge where `picky/grading` wants one, and shows neither the other's letter. `grade.py shelf <kind>` hands out known pieces under neutral names, `grade.py judges` prints for each judge: known bad passed, real refused, share of A and B, questions that never refused.
   Refuses: a grade by a judge who failed the last shelf of this kind.
   Test: a made-up judge who passes a known bad one twice is refused.
   Source: `picky/judge-check`.
