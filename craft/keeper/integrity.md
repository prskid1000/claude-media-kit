---
id: keeper/integrity
roles: keeper, producer
formats: all
steps: all
when: You must know that files are still whole, or a command is about to delete or overwrite
gist: Damage is silent; compare sums and references on fixed days, and let every deletion wait in a bin before it is real.
words: checksum, sha256, fixity, corrupt, damaged file, bit rot, delete, trash, soft delete, validator, monthly check, missing file, empty filter
see: keeper/masters, keeper/versions, keeper/intake, keeper/incident
---
## Why
At Google most lost data went through faults in software, often noticed weeks later. A sum tells that a file changed, not where, why or by whom. It gives us the day, and so the short list of what ran since.
## Do
1. Make the sum when a thing becomes final: approval, picked take, delivery, finished download. A sum made later only proves the damaged state.
2. Store name, place, size, sum and date together, apart from the file itself.
3. Light check often: does everything named exist, with the right size? Pins, picked takes, assets, models.
4. Deep check rarely, and after a crash, power cut, full disk or big move: read all, compare sums, open some.
5. Check only what would really hurt. A check that cries every week is ignored in the third.
6. Write each run down, also the clean ones: "whole on this day" narrows the next search.
7. Mismatch: touch nothing. Was it a wanted change? If yes, a version is missing. If no: `keeper/incident`.
Deleting:
8. Show the list and total first, then ask, then move to a bin; empty the bin after weeks.
9. An empty choice means nothing, never all. Refuse it.
10. A script deletes only below folders it owns, checked after the path is resolved.
## Decide
| Thing | Care |
|---|---|
| person's voice, consents, approved designs, scripts | deep check, no deletion without the owner's word |
| picked takes, delivered files | sum at the pick or delivery, deep check |
| public models | sum and exact version; can be fetched again while the source stands |
| tries | light; can be made again |
| temp files | none; delete directly |
## Avoid
- Making new sums over old ones after a mismatch: the proof is gone.
- Trusting date or size alone.
- Encryption or odd packing for things kept long: one more way to lose them.
## With our tools
`lib.py check` compares approved assets; `care.py old <file>` brings back earlier states of hand-written files; `care.py clean` lists before it deletes.
MISSING: sums for delivered films and picked takes; a new check of models (`fetch.py status` sees only that a file exists); a bin.
The files stand on one disk by the owner's decision. So prevention and early notice are the whole protection.
## Checks
- When was the last deep check, and where is that written?
- What does this delete command do with an empty list?
- Does the sum come from before or after the doubt?
## Sources
- Digital Preservation Handbook (DPC, 2015), Fixity and checksums; Storage; Information security
- Site Reliability Engineering (Google, 2017), ch. 26 Data integrity (soft deletion, checks from outside, only what hurts); ch. 13 (empty filter)
- [ours] table
