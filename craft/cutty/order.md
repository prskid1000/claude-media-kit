---
id: cutty/order
roles: cutty, bossy
formats: film, series, reel
steps: edit
when: You begin a cut and need the steps from chosen takes to the finished film
gist: Whole story first, sound before pictures, strangers before fine cutting; colour and mix only after the lock.
words: order, steps, workflow, editing process, rough cut, assembly, fine cut, lock, where to begin, first cut, checklist, stringout
see: reels/trailer-structure, cutty/trailer-cut, cutty/takes, cutty/choose-or-stop, cutty/dialogue, cutty/flow, cutty/rhythm, cutty/sound-over-cut, cutty/colour-match, cutty/colour-look, cutty/tells, cutty/faults, cutty/crosscut
---
By need: `cutty/suspense-and-action` (you cut a chase) · `cutty/vertical` (you cut a reel)
## Why
A rule of thumb for short films: four fifths of the work stand after one fifth of the time; trims, sound and titles eat the rest. So settle what is large before you touch frames: a scene that goes takes its polish with it.
## Do
1. ASSEMBLY. All scenes in script order, few cuts, wide views where they exist. Watch once for the story only, WITHOUT music. Before clips exist: the animatic.
2. TAKES. Per scene, all usable moments in a row, with spare time at both ends: `cutty/takes`. Several of one shot, or none that works: `cutty/choose-or-stop`.
3. VOICES. Choose the best reading of each line, set the pauses by ear until it works as radio, then hold that sound still.
4. PICTURES over it, one scene at a time put into the whole: strongest moments first, then what joins them: `cutty/dialogue`. Two places: `cutty/crosscut`. Time left out: `cutty/leave-out`.
5. Set each cut: `cutty/hide-the-cut` (its cue), `cutty/cut-point`, `cutty/match-on-action`; doubt: `cutty/priorities`. Raw room sound and overlaps: `cutty/sound-over-cut`.
6. ROUGH CUT, whole film. A break first. Watch without stopping; write notes only afterwards. Then beats and order: out, exchange, shorten: `cutty/rhythm`. Rough music from this second cut on, a few key effects. Joins of scenes: `camy/transitions`.
7. STRANGERS see it now, before fine cutting. Their questions, even small ones, show the holes.
8. FINE CUT, frame by frame, only when nobody asks about the story: `cutty/flow`. After one trim look at the neighbour cut. A large fault still there? Be bold now, even back to step 6. Then `look.py seams <film>`: watch and hear each doubtful cut.
9. LOCK. From here no lengths change; sound, music and colour work to the same times.
10. COLOUR: `cutty/colour-match`, one grade a place, then `cutty/colour-look` with the figures there. Before it: speech, rooms, effects, music; after it the mix.
11. Subtitles: `video subs-shift`, `subs-two`, `languages`; too long for its place: `fit-size`, `fit-length`. Titles; `look.py seams` again on the finished file (LISTEN lines, light that jumps); whole film on phone and large screen; `cutty/tells`.
12. VERDICT by a fresh `picky`, never by who cut it: `film.py verdict <project>` with five marks, three strengths with their seconds, and what could not be judged. Sum +2 without a -1 passes. Refused: back to the step the reason names; a new cut needs a new verdict. Then `film.py deliver`.
Trailer: only from the passed film.
## Avoid
- Polishing single cuts, colour or mix in a scene that may go.
- Clips in shot order at full length and calling it a cut.
- Music first: it hides a scene that does not work.
## Decide
- A shot is missing: a listener, an insert, another order; then ask camy for exactly that view and length.
- Too long: remove a beat before you shorten all of them.
- A change after the lock: allowed for a fault of story, and then sound and colour of that place are done again.
## With our tools
- `film.py animatic`, then `film.py start`: a first list, not a cut; every clip has full length and straight sound.
- `cutting.py check` before each `film.py cut`. Before a large change copy `edit.json` to a new name; write in `note` why.
- A look goes in last: our clips are finished pictures with little room.
- A talk cut by its words: `media.py video cut-words` (named words, fillers, all but the last try); captions word by word on any finished clip: `video captions-heard`.
- A long film, ours or a study: `scan.py make` once, then `scan.py read` (shots, lengths, words), `scan.py find "<words>"`, `scan.py sheet`; a public one: `scan.py get`.
MISSING: a quick low-size preview of ONE scene; a full build for each trim is slow.
## Checks
- Did someone who does not know the script see it before the fine cut?
- Has every trim a reason other than "clip ends here"?
- Is the cut locked before colour and mix?
## Sources
- Roberts, The Editor's Guide to DaVinci Resolve 20, lesson 2 (80 to 20; copy before changes), 8 (when to mix) (read)
- [Movie Making Manual, Editing, and Scene Editing](https://en.wikibooks.org/wiki/Movie_Making_Manual): assembly, sound first, a break, new viewers, boldness late (read)
- UGA filmmaking handbook, part II: first cut without music (as noted by the bossy student; not read here)
- [Gardner, Close-Ups, ch. 12](https://ohiostate.pressbooks.pub/introfilm/): the lock as hinge (read)
- [Frame.io Workflow Guide, editing stages](https://workflow.frame.io/guide): stages, stringouts, notes tied to time (read in part)
- [Art of the Cut, Lee Percy ACE](https://www.provideocoalition.com/AOTC-PERCY-TMBU/): best acting moments first, back to the takes (read in part)
