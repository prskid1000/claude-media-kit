---
id: continuity/lined-script
roles: continuity, editor, director
formats: film, series, anime
steps: storyboard, make, edit
when: You must see whether the planned or made shots really cover the scene
gist: Draw one line per view beside the text; any word without a line, or with only one, is a danger in the edit.
words: lined script, coverage, covered, missing shot, which lines, off-screen, gaps, can it be cut, options
see: director/coverage, editor/dialogue, continuity/order
---
## Why
A list of shots does not show holes. Lines beside the text do: read across any word and count the choices.
## Do
- One column per view. Straight mark while the person is seen; wavy while only heard.
- In the plan the lines are wishes; after the takes draw them again from what is usable.
- Begin and end the mark exactly where the usable seconds begin and end, not where planned.
- At each planned cut both columns must be marked: that is the overlap.
- Mark the turn; it needs its best view and a listener.
- Put a small tick at both ends and the shot number on top, the same number as in the shot list.
- Mark actions as well as words: sits, takes, leaves.
## Avoid
- Counting a line as covered because its shot exists, when the mouth fails or the look goes wrong there.
- Filling every column. One good long view may be right.
## Decide
- No mark: order the view, or play the words over something.
- One mark, not the turn: accept, note "no way out here".
- Marks meet without overlap: hard point; ask for a second more on one side.
## Example
| Text | A two-shot | B Ida | C Tom |
|---|---|---|---|
| enters, puts keys down | seen | | |
| "You kept them." | seen | seen | heard |
| Tom says nothing | seen | | seen |
| "I meant to throw them out." | | heard | seen |
| takes one key off | | | seen |
Danger: the last row has one view and no Ida. Order: Ida, listening, from "throw" to the end.
## With our tools
`film.py covered` compares lines, planned shots and names; it cannot see usable seconds or overlap. Keep the table in `script.md` of the scene.
MISSING: this table made from shot files and picks, with overlap.
## Checks
- Is every line and action marked at least once?
- Is there overlap at each planned cut?
- Has the turn two choices?
## Sources
- [Script supervisor template: the 4 forms](https://scriptsupervisor.com.br/blog/script-supervisor-template/): straight and wavy marks, reading across for the number of angles, uncovered lines (read)
- [Dermer, Short Film Screenwriting and Pre-Production Planning](https://openbooks.fitchburgstate.edu/preproduction/), The Shot List: lines drawn before the shoot, ticks at the ends, hatching for unseen speakers (read)
- [Feuillette, Le métier de scripte (2004)](https://www.lesscriptesassocies.org/IMG/pdf/me_moire_le_me_tier_de_scripte.pdf), III.1.C: "is all the text covered" asked before each day's shots (read)
- [Studio Hero, Film continuity report](https://thestudiohero.com/film-continuity-report/): lined script as part of the records for the edit (read in part)
