---
id: editor/order
roles: editor, producer
formats: film, series, reel
steps: edit
when: You begin a cut and need the steps from chosen takes to the finished film
gist: Choose moments first, build whole scenes with sound, judge at full speed, and colour only a locked cut.
words: order, steps, workflow, editing process, rough cut, assembly, fine cut, lock, where to begin, first cut, checklist
see: editor/takes, editor/dialogue, editor/flow, editor/rhythm, editor/sound-over-cut, editor/colour-match, editor/colour-look, editor/tells, editor/faults
---
## Do
1. Read the scene's question, turn and cut list. Watch all takes, also refused ones; note moments with seconds: `editor/takes`.
2. Lay the voices and pauses alone. Does the scene work as radio? 
3. Put pictures on it: strongest moments first, then what joins them: `editor/dialogue`.
4. Set each cut: `editor/cut-point`, `editor/match-on-action`; doubt: `editor/priorities`.
5. One bed of room sound under the scene, overlaps at the cuts: `editor/sound-over-cut`.
6. Watch at full speed without stopping. Write where attention falls. Then change: `editor/rhythm`.
7. Join to neighbours before you call a scene done; repair the joins: `director/transitions`.
8. Whole film: take out what repeats; then exchange, then trim.
9. Rest, watch as a stranger: small screen, no picture, no sound.
10. Lock. Colour: `editor/colour-match`, then `editor/colour-look`. Titles, mix, checks.
11. `editor/tells`, beside a real film.
## Avoid
- Polishing single cuts in a scene that may go.
- Clips in shot order at full length and calling it a cut.
- Music first, so that it hides a scene that does not work.
## Decide
- A shot is missing: try a listener, an insert, another order; then ask the director for exactly that view and length.
- Too long: remove a beat before you shorten all of them.
## With our tools
- `film.py start` makes a first list, not a cut: every clip has full length and straight sound.
- Work in `edit.json`; `cutting.py check` before each `film.py cut`; keep old versions as `<name>.json`.
- A colour rule at the end fits our clips: they are finished pictures with little room.
MISSING: a quick low-size preview of ONE scene; a full build for each trim is slow.
## Checks
- Has every trim a reason other than "clip ends here"?
- Was the scene watched with its neighbours, at full speed, with sound?
- Is the cut locked before colour?
## Sources
- [Art of the Cut, Lee Percy ACE](https://www.provideocoalition.com/AOTC-PERCY-TMBU/): best acting moments first, notes with time, back to the takes again and again (read in part)
- [FlashBoards, How to edit a dialogue scene](https://flashboards.yaroflasher.com/learn/editing/editing-dialogue-scenes/): watch all, find the turn, build on performance, then continuity, overlaps last (read)
- [Interview with colourist Christoph Hanisch](https://hkzero851997457.wordpress.com/2020/12/04/color-grading-interview-with-christoph-hanisch/): the colourist gets a cut with right order and lengths (read)
- [ours] the steps 2, 8 and 9
