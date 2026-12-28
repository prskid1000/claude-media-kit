---
id: keeper/disk
roles: keeper, producer
formats: all
steps: all
when: Space gets short, a drive behaves oddly, or you plan something big like a new model or a long film
gist: Count what is coming, not only what is free; know which folders can be made again, and warn while there is still time to choose.
words: disk, space, free space, full, gigabytes, clean up, leftovers, storage, drive health, forecast, growth, cache, temp
see: keeper/integrity, keeper/order, keeper/models, keeper/incident, producer/tracking
---
## Why
A full disk does more harm than a stopped job: files end in the middle, a model fetched at that moment is damaged, a note is not written. The render queue stops itself below 25 GB; other programs do not.
## Do
1. Look before each long run: `care.py disk` shows free space and the biggest folders.
2. Reckon the need: shots x tries x size of one take, plus lossless in-between files, plus the cut. Take the size from a finished take of the same kind, not from a guess.
3. Turn it into time: free space minus 25 GB, divided by what a day of making adds. Under a week left: tell the owner now, with a list, not in the night it stops.
4. Update of a model: old and new must both fit until the new one has made a scene.
5. Short of space? Go down this list and stop when it is enough:
   - `care.py clean` shows leftovers, `care.py clean --yes` removes them
   - downloads and unpacked archives whose content is already in use, by the one who made them
   - models no job names any more (`MAP.md`), after the owner's yes
   - tries of finished films, after the owner's yes, never picked takes
6. Show for each point what it frees and what is lost. The owner chooses from numbers, not from "old files".
7. Never gain space by shrinking a master or an original.
## Decide
| Folder | If it were gone |
|---|---|
| ComfyUI temp, output, input copies | nothing, once the jobs that made them are over |
| models | hours of fetching, if the source still stands in this exact version |
| tries | hours of making, and never quite the same |
| picked takes, cuts, designs, voices, scripts, notes | lost |
| Python environment | made again by `setup.py install` |
## Example
Film of 60 shots, 5 tries each, 12 MB a take: 3.6 GB. Lossless in-between files at 10 MB a second, 6 seconds a shot, one pass: 3.6 GB more. A new video model beside the old: 30 GB. The model is the question, not the film.
## With our tools
`care.py disk`, `clean`; `fetch.py` refuses to start below 25 GB free. Health, in PowerShell: `Get-PhysicalDisk` and `Get-Volume -DriveLetter D` should both say Healthy. Wear and read errors (`Get-StorageReliabilityCounter`) need administrator rights: ask the owner.
Signs of a sick drive: reading a file hangs, sums differ from one reading to the next, Windows logs disk errors. Then stop writing, `keeper/incident`, tell the owner the same hour.
MISSING: a forecast in days in `care.py disk`.
## Avoid
- Deleting in a hurry at 2 GB left. That is when the wrong folder goes.
- An alarm that comes every day. Warn once, when something can still be done.
## Checks
- Does the plan fit with 25 GB to spare?
- Can each thing on the list to delete be made again, and from what?
- Is the number measured or guessed?
## Sources
- Site Reliability Engineering (Google, 2017), ch. 6 Monitoring: warn before it is full, only where someone can act; ch. 26: deletion
- Digital Preservation Handbook (DPC, 2015), Storage; Retention and review
- [ComfyUI documentation](https://docs.comfy.org), Model issues: damage from a full disk
- [ours] table, order of clearing, reckoning; commands tried here
