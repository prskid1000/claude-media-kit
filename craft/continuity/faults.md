---
id: continuity/faults
roles: continuity, critic
formats: film, series, anime
steps: review, storyboard, edit
when: You look through shots or a cut for the usual mismatches and want to know where to look
gist: Look for four kinds: place and side, time, looks of things, and performance; always across the real cut, place first.
words: fault, mismatch, goof, beginner mistakes, where to look, hands, buttons, background, jumps, find mistakes, inconsistency
see: continuity/seams, continuity/wounds, continuity/story-days, continuity/triage, continuity/attention, continuity/state-sheet, continuity/light, continuity/screen-direction, continuity/action-match, continuity/flow
---
## Decide
| Look at | Typical fault | Cause | Cure |
|---|---|---|---|
| PLACE: sides | people swap sides, both look the same way | camera over the line, clip mirrored | side and look per shot |
| Place in picture | thing jumps, gone, new | hand or spot not written | `before`, `after`; insert between |
| Room | door nearer, windows change number | place drawn anew | place picture for this side; count |
| TIME: movement | done twice, or already over | too much overlap; gap not counted | trim; say the seconds |
| Clocks | clock, candle, sun jump while action goes on | made out of order | level per shot; fewer such things |
| LOOKS: clothes | button, collar, sleeve, stain gone | reference shows it differently | one approved picture, state written |
| Food, drink | drunk from, never less | same | same |
| Light | side turns with the camera; a match lights a hall | one light sentence for all views | side per view |
| Skin | wound on the other side, healed or gone | not in the shot text | step picture per day |
| Body | height between two people changes | singles made apart | two-shot as measure |
| ACTING: mood | shouted, then calm | state without breath | write mood and pace |
| Voice | other level, distance, room | recorded apart | same place, level |
| Knowledge | reacts too early | script order | facts |
| SOUND | steps on wood, gravel in the picture; clock stops | own sound per take | one bed; ground named |
| SCRIPT | wrong date, thing not yet invented, cause cut out | no one checked | breakdown; recheck after each cut scene |
## Do
Look at pairs of frames, never at one. Passes: 1 sides and places, 2 people, 3 things and background, 4 sound. Count fingers, people, lamps, chairs. After the edit read the story again: a removed scene can take a reason with it.
## Avoid
- Trusting a face number alone: it says where to look.
- Comparing with the plan, when the picture that passed says otherwise.
- Reporting what the script asks for: a mismatch on purpose is style, one by accident is a fault.
- Dropping a vague "something is off". Most errors are first felt so; go back and find it.
## With our tools
`look.py seams` for all real cuts (`continuity/seams`); before a cut exists `look.py sheet` with `--from`, `--to`; `zoom` for hands, `same` for faces, `check` for sound and black. A frame sheet does not show quick jumps: use `close`.
## Checks
- Were all four passes made on every seam?
- Were hands and background counted, not glanced at?
- Is what no sheet can show named as not checked?
## Sources
- Smith, An Attentional Theory of Continuity Editing (2006), https://era.ed.ac.uk/handle/1842/1076: ch. 5.1.1 list of errors after Sandys, found first as a feeling (read)
- [Feuillette, Le métier de scripte (2004)](https://www.lesscriptesassocies.org/IMG/pdf/me_moire_le_me_tier_de_scripte.pdf), I.1.B meant and unmeant mismatch; III.1.B-C mood, rhythm, voice level, sides (read)
- [Sharman, Moving Pictures](https://uark.pressbooks.pub/movingpictures/), ch. 7: the ground under the steps (read: sound editing)
- [Lowerated, Continuity in film](https://www.lowerated.com/post/continuity-in-film): frequent faults (read)
- [ours] rows on room and body, the causes in our clips
