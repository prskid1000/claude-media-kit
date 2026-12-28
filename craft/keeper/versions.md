---
id: keeper/versions
roles: keeper, artist, continuity, producer, mangaka
formats: all
steps: design, make, release
when: An approved asset must change, or two versions are in use
gist: Never change an approved thing in place: new number, list of users, a decision for each, and a reason in words.
words: version, asset change, library, pin, impact, lock, approved, update design, costume change, old version, compare, rollback
see: keeper/flow, continuity/order, rights/flow, artist/order
---
## Do
1. Draft until approved, then closed. A closed version is never touched again.
2. A change needs a reason: story (he gets older), fault (hand wrong), rights, better make. "Nicer" is no reason while a production runs.
3. List users first, then decide. Few users and small: do it now. Many: wait for the next film.
4. Keep the look steady: put old and new side by side at the size they have in the film. Would a viewer see a different person?
5. State is not version. Wet hair, torn sleeve, winter coat = state of the same character, with its own name; the face stays.
6. A new version needs new answers: critic, rights, and for voices a hearing.
7. Write in the asset: what changed, why, who said yes, valid from which story or episode.
8. Old versions stay. An old film must be able to be made again.
9. Same change in all forms: turn-around, expression sheet, drawn version, small icon.
## Decide
| Change | Way |
|---|---|
| wrong button in one view | new version, old shots stay |
| face form | new version only between productions |
| new coat in the story | new costume, same character |
| voice model changed | new version, compare three sentences |
| colour of the logo | new version of the graphic, posters checked |
## Avoid
- Copying an asset into a project and changing it there. Then two truths exist.
- Mixed versions inside a scene.
## By format
Series: change at an episode's border or with a story reason. Manga: change of a face between volumes, not between chapters.
## With our tools
`lib.py new`, `put`, `approve`, `impact`, `where`, `check`; `series.py check` finds different versions.
MISSING: states of a character (wet, hurt, older) as named children of one asset.
## Checks
- Is there a reason and a name for the yes?
- Was the list of users read before the change?
- Do old and new look like the same person at film size?
## Sources
- [Blender Studio, Pipeline proposal 2019](https://studio.blender.org/tools/archive/pipeline-proposal-2019/introduction): late asset changes break shots; approval must be clear (read)
- [The Mayhem Co, Inside the review room](https://www.themayhemco.com/post/inside-the-review-room-how-to-run-and-survive-dailies-like-a-pro): log the version that was judged (read)
- [ours] state against version
