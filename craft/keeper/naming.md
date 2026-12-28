---
id: keeper/naming
roles: keeper, producer, designer, editor
formats: all
steps: all
when: You name files, assets, shots or search for something nobody finds
gist: Names are for machines and strangers: short, small letters, numbers with zeros, no version words; everything else goes into the data beside it.
words: naming, file name, folder, inventory, metadata, search, tags, numbering, shot number, where is, structure, readme
see: keeper/masters, producer/tracking, keeper/versions
---
## Do
1. Only a to z, 0 to 9, hyphen, underscore. Real title, with all its signs, into the data.
2. From big to small: `production-s03-c012-v02`. Zeros in front, so that lists sort right.
3. Number new shots in tens where you choose the name (`c010`, `c020`): one that comes later gets `c015` and nothing moves. Never number again after others work with it; a dropped number is not used twice.
4. Only results carry a version number (`-v02`): takes, cuts, exports. Work files keep one name; their history is kept beside them. A name is not a state. Not "final", "ok", "new"; the state stands in the table.
5. Name an asset by what it is in the story, not by how it looks today: `mira`, not `girl-red-scarf`. Scarf is a costume.
6. Beside each asset: one line of description, tags in words an agent would type, maker, source, rights, used where.
7. Another look of the same thing (burned, torn) = variant; another size of the same content (720p) = note at the very end. Do not mix the two with the version.
8. Placeholders begin with `tmp-`, so that none reaches the last cut.
9. Let scripts write names. Hand-typed names were a studio's constant source of faults.
10. One readme per production: what is it, where is what, what is good.
11. Search test: ask a fresh agent for "the wet street at night". If he does not find it in a minute, words are missing.
12. Two jobs never write to the same name. A job thought dead that wakes up again would write over the good result.
## Avoid
- Private names in file names; they travel with the file.
- Deep folders with one file each.
- Moving things after productions point at them. If needed, move by command that changes the pointers too.
## Example
Bad: `Tea Stall FINAL (2)-NEW.mp4`. Good: `tea-stall-cut-v16.mp4`, and in the data: "after rough gate, new ending, sound not heard by anyone".
## Decide
Two things with nearly the same name: rename the younger one now, before anyone uses it.
## With our tools
Names in the library: small letters, digits, hyphen; no underscore. `lib.py new <kind>/<name> --tags`, `lib.py list <word>`; film files get names from scripts: shots `s01`, takes `takes/<shot>-v3.mp4`, cuts `out/<project>-v2.mp4`.
MISSING: search over pictures and clips by content ("wet street"); only names, tags and descriptions are found.
## Checks
- Can a stranger tell order and work from the name?
- Is there any state word in it?
- Does a fresh agent find the thing by describing it?
## Sources
- [IDA, DIY Digital Preservation (Linda Tadic, 2025)](https://www.documentary.org/sites/default/files/2025-09/DIY%20Digital%20Preservation%20Tips%20for%20Independent%20Producers%20.pdf): allowed signs, list, readme (read)
- [Blender Studio Pipeline](https://studio.blender.org/tools/), File and naming conventions (all pages): tens, versions on results only, variants, placeholders; Pipeline proposal 2019: hand-written names go wrong
- Digital Preservation Handbook (DPC, 2015), Metadata and documentation: numbers never used twice
- Site Reliability Engineering (Google, 2017), ch. 25 Data processing pipelines: own output name for each worker
- [Production Designers Collective, researcher Celia Barnett](https://www.productiondesignerscollective.org/single-post/production-design-research-a-conversation-with-celia-barnett): folders by subject and by script so that all can use them (read)
