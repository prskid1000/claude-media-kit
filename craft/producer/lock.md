---
id: producer/lock
roles: producer, editor, sound, music, effects
formats: film, series, anime, reel
steps: edit, sound, release
when: The cut feels right and colour, sound, music and titles wait
gist: Lock the picture only when the story is tested, then change nothing; sound, music, colour and effects are built on exact frames.
words: picture lock, post production, schedule, final cut, finishing, sound mix, grading, turnover, quality control, qc, deliver, order of post
see: producer/retakes, producer/test-screening, producer/release-pack, editor/order, sound/order, keeper/masters
---
## Do
1. Order: assembly, rough cut, test, fine cut, lock, then sound, music and colour side by side, effects in, mix, titles, control, master.
2. The first assembly is too long and bad; feature editors expect 20 to 40 percent over length. Do not judge the film by it.
3. Rough cut has no holes: missing shots stand in as drafts or drawings of true length.
4. Lock means: version number, exact frames, list of cuts, list of shots dropped (work on them stops now), list of lengths changed. Hand over the same file to everyone.
5. Reserve the time for sound before you plan the last pictures. Anime producers fight for colour-finished pictures at the dubbing, because sound made to sketches must be made twice.
6. After lock only two reasons open it: a story fault seen by several viewers, or a rights problem. Then tell all, and count what must be redone. After the mix a small mismatch is repaired in the picture, not in the sound.
7. Control the master as a stranger: from start to end, on a phone, on speakers, with subtitles on. First hold the cut against the repair table: is the approved version of each shot in it? Look for flash frames, wrong versions, clipped line ends, black frames, loudness.
   Flashes can cause seizures. The web rule: no more than three in any one second. A flash is a pair of opposite brightness changes of a tenth of full white or more, the darker side under 0.8, over about a quarter of the middle of the view; strong red flicker counts too. Storm, gunfire, screens, speed effects in anime: count them.
8. Titles, names and credits are read twice, by someone who did not type them, a day before delivery.
9. A school plan for a 10 to 15 minute film ran 52 days from the first cut: 10 to the second cut with viewers, 18 more to the lock, 24 to colour, music and mix. So keep nearly half the time after the first cut for finishing.
10. The editor gets one sheet with the shots: left out, length changed, numbers changed, still missing, and for each stand-in the day its real take comes. After the cut the same sheet goes back to all, filled in.
## Avoid
- Locking to escape a dull scene.
- Mixing while effects still change length.
- Tiny picture repairs after the mix.
## Decide
The last hours are few: spend them on voices being clear, then on the ending, then on the first ten seconds, then on colour jumps inside scenes [ours].
## By format
Reel: lock includes the covered zones of the app. Song: lock is the arrangement; then mix. Manga: lock is lettering; then export for print and scroll.
## With our tools
`film.py cut`, `look.py seams` for the joins, `film.py verdict` (without it `deliver` refuses), `deliver`, `subs`; `look.py check` finds single odd frames, it does not count flashes a second; loudness by the sound agent.
MISSING: a "locked" state; `film.py cut` can change frames after the mix without a warning.
## Checks
- Do cut, mix and subtitles carry the same version?
- Was the final file watched once from first to last frame, not only checked?
- Has someone with ears heard it, or does the report say nobody has?
## Sources
- [AJA, Manual for anime production assistants](https://aja.gr.jp/jigyou/ikusei): ch. 5 after the edit, dubbing, final check, flash check, credits (read)
- [Tools for Film, Post-production timeline](https://www.toolsforfilm.com/blog/post-production-timeline): phases, length of first assembly, changes after lock spread to all (read; commercial site)
- [UGA MFA Film, production handbook](https://mfafilm.uga.edu/wp-content/uploads/2023/09/UGA-MFA-FTV_PROD-HANDBOOK_v10_REV_POTTER_06_26_23_NL-2.pdf): part II, dates of cuts and finish (2 June to 24 July), no missing shots in the rough cut (read)
- [W3C, WCAG 2.2, Three flashes or below](https://www.w3.org/WAI/WCAG22/Understanding/three-flashes-or-below-threshold.html): the numbers for flashes (read; the broadcast test has its own)
- [A-1 Pictures, Misawa on 制作進行 (Japanese)](https://dokidouki.net/?p=1738): protect finished pictures for the sound (read)
