# Keeper: wishes for the kit, checked against kitlib on 2026-12-28

Done since: film delivery takes our recipe out and refuses a file that names it; `film.py verdict`; `care.py reviewed`; sums of made files in `.state/made.jsonl`.

## 2. `fetch.py verify [--deep]`. Value: high
- **Does:** each file in `models.json` gets exact version, size and sum (today 4 of 20 entries have a version or a sum). Quick: existence and size. Deep: sum.
- **Refuses:** exit 1 with the names of missing, short or changed files; never writes a new sum over an old one; no new entry without version and sum.
- **Test:** small dummy: one byte changed is found by deep; end cut off is found by quick.

## 3. `care.py check [--deep]`. Value: high
- **Does:** quick: every pin, picked take and approved asset exists. Deep: sums too, takes against `made.jsonl`, deliveries against a `sums.txt` that `film.py deliver` writes. Notes the day; `care.py disk` says when the last quick run is over 31 days old, the last deep one over 180.
- **Refuses:** exit 1 with the list; repairs nothing. Files older than `made.jsonl` are "no sum", not a fault.
- **Test:** dummy production: remove a picked take, change a byte in a delivery, pin a missing version: three findings. Whole production: none.

## 4. A bin. Value: high
- **Does:** `lib.bin(files, folder)` moves to `.state/bin/<day>/` and keeps the old path; for `lib.py drop`, a file replaced by `lib.py put`, and all deletes of things someone made or chose. `care.py restore <name>` puts back. `care.py clean` empties after 30 days, sooner only below 25 GB and after a listing.
- **Refuses:** empty choice; path outside the folder after resolving; link that leads out; a list less than half as long as last time without a word of confirmation.
- **Test:** drop and restore give the same sum; empty list, `..` and link refused.

## 5. The AI notice inside the file, and the same check everywhere. Value: high
- **Does:** `film.py deliver` writes the notice rights gave as a comment into web, phone and master. `manga.py book` and song files get the search for our recipe that films have.
- **Refuses:** delivery without a notice when rights asked for one; any file whose tags or PNG text parts hold a ComfyUI graph.
- **Test:** notice is read back with ffprobe; page with a planted graph is refused; a notice in plain words passes.

## 6. Each result names its build; each failure packs its evidence. Value: middle
- **Does:** `jobs.jsonl` also gets kit commit, ComfyUI commit, model names with version. `render.py pack <id>` writes command, input names, whole log, versions, free memory and disk into one folder. `engine.py` keeps the last five ComfyUI logs, not one.
- **Refuses:** keys and private paths (`lib.mask`). Sends nothing.
- **Test:** failed dummy job: folder complete, planted key masked; old log lines without the new fields still read; five restarts, first log still there.

## 7. Fixed hard shots. Value: middle
- **Does:** five to eight test jobs with fixed seeds (hands, two people, turning head, rain, small face, dark scene); `setup.py test --shots` makes them and puts them beside those of the last version, names hidden. Time and memory in a table.
- **Refuses:** to run while a production is between first take and lock.
- **Test:** same version twice: the table shows the usual spread.

## 8. `setup.py suspects`. Value: middle
- **Does:** prints failed imports, starts without added nodes, then with halves (`--whitelist-custom-nodes`), same small job each time, names the node.
- **Refuses:** to run while the queue works.
- **Test:** one dummy node that fails at import, one that breaks a built-in: both named; normal start works afterwards.

## 9. Small ones. Value: low
- `care.py disk` tells the days left at the pace of the last two weeks.
- `lib.py put` asks for the origin of a file no job here made.
- An asset version valid from a scene on; states of a character (wet, hurt) under one name.
- Search of pictures and clips by content.
