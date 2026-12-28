# Producer: wishes to the kit, by value
Compared with the kit on 28 December 2026. There by now, so struck: judgement of the whole film before delivery (`film.py verdict`), cuts seen as rows (`look.py seams`), faults drawn into the picture (`look.py mark`), cuts inside one take (`cuts`), the first estimate of a film kept and shown beside the minutes used (`film.py plan`, `render.py tries`).

1. **Retake table with two marks. HIGH.** `film.py retakes <project> add <shot> <second> "<fault>" --who <role>`, `done <id>`, `seen <id> --by <who>`; without words the open rows, longest work first. Today `studio.py fault` and `fixed` know one mark.
   Refuses: `seen` when no joined cut is newer than the repaired take, or maker and viewer are the same; `film.py deliver` while a row is open.
   Test: repair a shot, call `seen` before a new cut: refused; deliver with one open row: refused and named.
2. **Picture lock. HIGH.** `film.py lock <project> [<name>]` keeps a hash of the edit file, version and frames, prints shots dropped and lengths changed since the last lock and names waiting jobs of dropped shots.
   Refuses: `film.py cut` with a changed edit, unless `--open "<why>"`; then it lists what is old (mix, captions, other shapes). `deliver` without a lock.
   Test: lock, move a cut by 3 frames, `cut` refuses; with `--open` the mix is listed.
3. **Breakdown from the shot files. HIGH.** `film.py breakdown <project>`: one row per scene: place, people, clothes, spoken seconds, seconds, takes; new shot fields `scene`, `peak`, `hard`, `can_go`, `tell` (known AI tell). Table and sum, as in `producer/breakdown`.
   Flags: no peak marked; the first queued scene is neither peak nor hard; number of tells above a limit.
   Test: project without `peak` gets the flag; sums equal a count by hand.
4. **State and pace. MIDDLE.** `film.py state <project> [--by <date>]`: per scene the count of still, draft, seen in the scene, final, line, sound; takes and seconds left for each day left, beside what the job log says was reached in the last days.
   Flags: need above the reached pace.
   Test: 10 open takes, 2 days, 3 a day reached: flag. Rests on 1 for "seen in the scene".
5. **Regions of the finished work. MIDDLE** (shared with rights). `film.py deliver` and the release pack print "not for: EU, UK, USA, South Korea" from the models in the job log; a file in the delivery folder says the same.
   Test: film with one H3 take prints it, film of stills from an open model does not.
6. **Count of flashes. MIDDLE.** `look.py check` finds single odd frames only. Count pairs of opposite brightness changes of at least 0.1 of full white (darker side under 0.8) over a quarter of the picture; flag above three in any one second, with the time. Say in the output: first sieve, no certified test.
   Test: clip with 5 white frames a second is flagged, one lightning is not.
7. **Hours per scene. MIDDLE.** `studio.py budget <project> <scene>=<hours> ...` once, a tenth kept free by itself; a second call only with `--extra "<why>"` as a dated row. `render.py add` warns when a scene is over.
   Test: more minutes than planned: warning with the number.
8. **Season by stage. MIDDLE.** `series.py board <series> --stages`: episodes down, stage, open faults and minutes used across. Today's board shows points, arcs and threads only.
   Test: two episodes in different stages show two stages.
9. **An idea gate. LOW.** `studio.py approve <name> idea`: the page with feeling, three similar works, what sets ours apart. The kit's gates begin at the finished script. Crew mode passes it by a critic. Test: `script` without `idea` warns.
10. **Page "is / is not". LOW.** A file `brief.md` in the production that every new agent is shown like the owner's rules. Test: a new agent's start text holds it.
11. **Animatic of two versions. LOW.** `film.py animatic <project> <name>` from another edit file, so that two orders can be compared.
12. **Press sheet. LOW.** `film.py press <project>`: title, length, date, format, credits, models, regions filled from files; texts left open. Test: the length equals the delivered file.
