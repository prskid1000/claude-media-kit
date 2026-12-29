---
id: matchy/attention
roles: matchy, picky, cutty, camy
formats: film, series, anime, reel
steps: storyboard, edit, review
when: You want to know what a viewer will notice at a cut and what passes unseen
gist: Across a cut viewers follow where and when, not how a thing looks; inside a running shot every sudden change is seen.
words: notice, unseen, change blindness, invisible cut, attention, where the eye is, viewer sees, missed, viewer test, eye
see: matchy/triage, matchy/cut-kinds, matchy/screen-direction, cutty/match-on-action
---
## Why
At a cut the whole picture changes at once, so one changed detail does not stand out. The mind keeps a thing as "the same" when it is found where and when it was expected, and quietly takes over the new look. In one test an actor was exchanged for another over a cut, with exit and entrance matched: a third of the viewers noticed.
## Do
- For each seam name the ONE thing the eye is on in the last frames. Check that first: place in the picture, direction, moment.
- Then what lies beside it. The rest of the frame last.
- Inside a take watch for the opposite: things that appear, vanish, start to move, change colour. No cut hides them.
- Ask test viewers two things after ONE normal viewing: what happened, and did anything feel wrong? Hunters with a pause button find other faults.
## Avoid
- Using the actor test as an excuse for a drifting face. Those were strangers in a short clip; a known person, one with a name, or one of the viewer's own age and group is noticed far more.
- Judging a seam only from two still frames: side by side everything shows, in the film much does not.
## Decide
- Main thing jumps in place, or comes too late: repair, though every detail fits.
- Main thing right, a side detail changed: likely unseen; `matchy/triage`.
- Detail is what the scene is about (the ring, the wound): the eye is on it, so it counts as main thing.
- After three or four close views of a task in a row people lose the room: a wider view reminds them. (From training films; in a talk ask whether the seats are still clear.)
- A picture put between to hide a slip must belong: a part of what we just saw, or something seen or expected earlier.
- A look to the side points the eye at the next picture but does not hide the cut; a movement hides it better.
## Example
He puts the cup down left, looks at her, cut. In her shot the plate has moved a hand's width: nobody looks there. But his next shot shows him on the other side of the picture: everybody searches for a moment, and the line is lost.
## With our tools
`look.py seams` for place and side at each cut, `close` for the moment; `look.py same` for faces, always, whatever the test above says; `look.py sheet --every 4` inside takes for things that pop up.
MISSING: a measure of how far the main face jumps on the screen at each cut.
## Checks
- Is the main thing named for each seam?
- Is it found at once in the new picture?
- Were takes searched for changes that no cut covers?
## Sources
- Smith, An Attentional Theory of Continuity Editing (PhD Edinburgh 2006), https://era.ed.ac.uk/handle/1842/1076: ch. 2.3, 3 what draws attention; ch. 5.1-5.3, 5.5 errors, the actor test of Levin and Simons 1997 (33% noticed), place over looks (read)
- [Smith and Henderson, Edit Blindness (2008)](https://www.mdpi.com/1995-8692/2/2/11): cuts missed by viewers told to look for them: 32% on a movement, 25% inside a scene, 11% after a look, 9% between scenes (read: results, discussion)
- US Army, SS0550 Filming Controlled Action (1988), https://archive.org/details/ss-0550-filming-controlled-action-edition-8: lesson 2, events 1 to 3: close views, what a cutaway needs (read)
- [ours] the order of looking, the questions to test viewers
