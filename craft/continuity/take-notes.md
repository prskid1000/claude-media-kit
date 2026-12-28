---
id: continuity/take-notes
roles: continuity, critic, editor
formats: film, series, anime
steps: make, edit
when: A take was looked at and the editor needs to know what is in it, or a shot must be made again
gist: Note for every take what really happened, how long it is good, and why it was passed over; also for those not chosen.
words: take notes, report, continuity report, editor's notes, which take, good part, log, record, pickup, remake
see: continuity/records, continuity/lined-script, continuity/state-sheet, editor/order, critic/order
---
## Why
Others remember their own shot; this role remembers how all of them were really done. The record serves twice: the editor finds the way without watching all, and a shot can be made again later so that it fits.
## Do
For each take, one line:
- shot, take, seconds; whole or broken off.
- usable from, to.
- words: as written, or what was said instead.
- what differs from the neighbours: hand, side, pace, mood, voice level.
- good for what ("listening at 3 s"), bad for what.
- how it was made: seed, first picture, prompt version. That is our lens and stop.
After each batch: which lines and actions now have a good take, which not yet.
## Avoid
- "Good", "nice". Give the reason: "the word 'home' is clear here".
- Throwing away notes on refused takes: two good seconds in them may save a seam.
- Overruling the choice. Say what the choice costs at the seam; the director decides.
## Decide
- Acting good, one gesture unlike the neighbour: say it NOW, before the next shot is built on it. After that the choice is fixed; changing it later means both.
- Words changed: same meaning, fits the mouth and later scenes: keep and correct the script. Else a new line.
## Example
`s12 v3, 6.0 s, whole. Good 0.8 to 5.1. Says "I was there" for "I've been there". Hands behind back (s11: in pockets), so cut before 1.4 or use her face. Best: the look down at 4.2.`
## With our tools
`film.py pick` keeps the answers with their seconds, and `from`, `seconds` in the shot the good part. Put the rest in the project's script folder beside the lined table; faults that need work: `studio.py fault`.
MISSING: usable range for takes that were not picked.
## Checks
- Can the editor choose without opening every file?
- Has each refused take its reason?
- Could this shot be made again from the notes alone?
## Sources
- [Feuillette, Le métier de scripte (2004)](https://www.lesscriptesassocies.org/IMG/pdf/me_moire_le_me_tier_de_scripte.pdf), I.1.C the reports; III.1.B hands in pockets, changed words; III.2 advice with reasons, the director decides (read)
- [UGA, MFA production handbook v10](https://mfafilm.uga.edu/wp-content/uploads/2023/09/UGA-MFA-FTV_PROD-HANDBOOK_v10_REV_POTTER_06_26_23_NL-2.pdf), Job Descriptions, script supervisor: what is recorded for each setup, done and still to do (read)
- [ours] seed and prompt as the technical note
