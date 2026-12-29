---
id: kitty/versions
roles: kitty, arty, matchy, bossy, panely
formats: all
steps: design, make, release
when: An approved asset must change, or two versions are in use
gist: Never change an approved thing in place: new number, list of users, a decision for each, and a reason in words.
words: version, asset change, library, pin, impact, lock, approved, update design, costume change, old version, compare, rollback
see: kitty/flow, matchy/order, righty/flow, arty/order
---
## Do
1. Draft until approved, then closed. A closed version is never touched again. One open draft at a time; no production may use it.
2. Each part of an asset has one owner role at a time (face, costume, voice). Two hands on one part overwrite each other.
3. A change needs a reason: story (he gets older), fault (hand wrong), rights, better make. "Nicer" is no reason while a production runs.
4. List users first, then decide. Few users and small: do it now. Many: wait for the next film.
5. Keep the look steady: put old and new side by side at the size they have in the film. Would a viewer see a different person?
6. State is not version. Wet hair, torn sleeve, winter coat = state of the same character, with its own name; the face stays.
7. A new version needs new answers: picky, righty, and for voices a hearing.
8. Write in the asset: what changed, why, who said yes, valid from which story or episode.
9. Old versions stay. An old film must be able to be made again. A withdrawn one keeps its entry with the reason.
10. Same change in all forms: turn-around, expression sheet, drawn version, small icon.
## Decide
| Change | Way |
|---|---|
| wrong button in one view | new version, old shots stay |
| face form | new version only between productions |
| new coat in the story | new costume, same character |
| voice model changed | new version, compare three sentences |
| colour of the logo | new version of the graphic, posters checked |
Before the yes: strain it. A figure in its hardest poses, strongest feelings, from the side and behind, small and close, beside the others. What breaks is repaired now, or written as "never like this" beside the approved poses and faces.
## Avoid
- Copying an asset into a project and changing it there. Then two truths exist.
- Mixed versions inside a scene.
- Two new versions waiting for approval at once: nobody knows which one the next change starts from.
## By format
Series: change at an episode's border or with a story reason. Manga: change of a face between volumes, not between chapters.
## With our tools
`lib.py new`, `put`, `approve`, `impact`, `where`, `check`. Approved files are closed for writing and carry their sums; `put` into a draft replaces the earlier file and `drop` deletes, both without a way back: copy aside what you may want again. `series.py check` finds different versions.
MISSING: states of a character (wet, hurt, older) as named children of one asset.
## Checks
- Is there a reason and a name for the yes?
- Was the list of users read before the change?
- Do old and new look like the same person at film size?
## Sources
- [Blender Studio, Pipeline proposal 2019](https://studio.blender.org/tools/archive/pipeline-proposal-2019/introduction): late asset changes break shots; approval must be clear (read)
- [The Mayhem Co, Inside the review room](https://www.themayhemco.com/post/inside-the-review-room-how-to-run-and-survive-dailies-like-a-pro): log the version that was judged (read)
- [Blender Studio Pipeline](https://studio.blender.org/tools/), Asset Pipeline: active, staged and test publishes, one owner per part; File and naming conventions: state as variant, apart from version; Animation testing: strain before approval, do and do-not sheet (read)
- Digital Preservation Handbook (DPC, 2015), Retention and review: withdrawn things keep their entry
- [ours] table
