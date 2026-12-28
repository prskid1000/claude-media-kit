---
id: continuity/faults
roles: continuity, critic
formats: film, series, anime
steps: review, storyboard, edit
when: You look through shots or a cut for the usual mismatches and want to know where to look
gist: Look at hands, levels, clothes edges, looks, light side, background count and energy, always across the cut.
words: fault, mismatch, goof, beginner mistakes, where to look, hands, buttons, background, jumps, find mistakes, inconsistency
see: continuity/triage, continuity/state-sheet, continuity/light, continuity/screen-direction, continuity/action-match, continuity/flow
---
## Decide
| Look at | Typical fault | Cause | Cure |
|---|---|---|---|
| Hands | thing changes hand or vanishes | hand not written | hand in `before`, `after`; cut without the hand |
| Levels | glass refills, candle grows | shots made out of order | level per shot; fewer such things |
| Edges of clothes | collar, sleeve, buttons, jewellery | reference shows it differently | one approved picture, state written |
| Eyes | both look to the same side, wrong height | target not given | side and height |
| Light side | sun turns with the camera | one light sentence for all views | side per view |
| Background | people, frames, windows change number | place drawn anew | place picture for this side; count |
| Size of room | door nearer or farther | no plan | anchor; plan |
| Body | height between two people changes | singles made apart | two-shot as measure |
| Energy | shouted, then calm | state without breath | write energy |
| Knowledge | reacts too early | script order | facts |
| Sound | clock stops, rain silent | own sound per take | one bed |
| Voice | another distance or room | recorded apart | same place, level |
| Time | sits, already eating | gap not counted | say the seconds; insert |
## Do
Look at pairs of frames, never at one. First pass people, second things, third edges and background, fourth sound. Count: fingers, people, lamps, chairs.
## Avoid
- Trusting a face number alone: it says where to look.
- Comparing with the plan, when the picture that passed says otherwise.
- Reporting what the script asks for as a fault.
## With our tools
`look.py sheet` with `--from`, `--to` around the seam, `zoom` for hands, `same` for faces, `check` for sound and black. A frame sheet does not show quick jumps: use `close`.
## Checks
- Were all four passes made on every seam?
- Were hands and background counted, not glanced at?
- Is what no sheet can show named as not checked?
## Sources
- [Lowerated, Continuity in film](https://www.lowerated.com/post/continuity-in-film): frequent faults: hands, levels, clothes, looks, story day, light, words (read)
- [Studio Hero, Film continuity report](https://thestudiohero.com/film-continuity-report/): details to record per department (read in part)
- [SI or Not, How to tell if a video is SI (reports Davodi et al. 2026, Shi et al. 2026)](https://siornot.com/blog/how-to-tell-if-a-video-is-si/): count things, watch what passes behind something, contact (read; the studies themselves: only summary seen)
- [ours] rows on energy, room size, sound
