---
id: rights/flow
roles: rights, producer, continuity
formats: all
steps: all
when: A cleared design, voice or song changes during a production, or episodes are added
gist: An answer belongs to one exact version and one use; when the file, the country or the use changes, the answer has ended.
words: flow, versions, keep valid, change, again, continuity of rights, follow up, derivative, edit, later, reuse, asset version
see: rights/order, rights/record, rights/permissions, keeper/versions, rights/publish-map
---
Not legal advice.
## Why
Rights faults creep in between steps. The design was cleared, then a new back view brought a stripe pattern of a known brand; the song was cleared for a private film, then the clip went online.
## Do
1. Write each answer with four things: file and version, use (private, public, earning), countries, date.
2. New version = short second look at what changed only. New face, costume, logo, title, melody, voice, model or place of showing: always. Colour correction alone: no.
3. New use = new answer. Private to public is the big step, because licences, labels and people's rights change together.
4. Carry conditions along the whole way: a model that must be named, a photo that may only be used inside, a consent with an end date. Put the condition beside the asset, not into a report nobody opens.
5. A paper ends: years, places and media stand in it. New places, new medium, new season: look into the paper first (`rights/permissions`).
6. Derived things inherit: a voice made from a person's sample stays that person's voice in each later line. A picture edited from a photo stays a photo of that person.
7. A long series drifts. Look at a character again after each ten episodes [ours], next to the first approved picture and next to the closest known work.
8. Re-read living texts at release: model licences, platform rules, country rules. Several changed in the last months of 2026.
## Example
Episode 6 gets a masked helper. The sketch is fine alone. Beside the red coat of the main character and the new title lettering, all three together look like a known comic. Each piece was cleared, the sum was not. Look at the sum: poster, title and character on one sheet.
## By format
Manga: clear the cover again; title lettering and pose are new there. Song: a new mix is the same song, new words are not.
## With our tools
`lib.py rights` keeps the answer for the exact files: change a file or the words and `lib.py approve` asks for a new one. `lib.py where` finds the productions that use an asset; `lib.py impact` what a new version touches.
MISSING: use, countries and end date are not fields of the rights answer; write them into `--why`.
## Checks
- Does the answer name the version that is in the final cut?
- Was the whole look (title, poster, hero) judged as one sum?
- Did any condition get lost on the way to release?
## Sources
- [WIPO, Rights, Camera, Action! (2022)](https://www.wipo.int/publications/en/details.jsp?id=4611), ch. 2: rights are split by time, place and medium; title changes, cuts and dubbing need their own yes (read)
- [Kelly Insurance, E&O clearance procedures](https://kellyinsurancegroup.com/film-production-television-producers-errors-omissions-clearance-procedures/): rights in all media, continued duty to report changes (read)
- [Boring, Film E&O clearance requirements](https://boring.insure/guides/film-e-and-o-clearance-requirements): keep evidence per shot and asset (read)
- [ours] example and ten-episode rule
