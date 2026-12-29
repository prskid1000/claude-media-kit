---
id: cutty/faults
roles: cutty, picky
formats: film, series, anime, reel
steps: edit, review
when: A cut feels wrong and you want the cause and the cheapest cure
gist: Find whether sound, picture or length causes it; then trim, sound, order and another face before a new take.
words: fault, wrong cut, jump, choppy, fix, repair, bad edit, drags, beginner mistakes, diagnose, mismatch
see: cutty/choose-or-stop, cutty/flow, cutty/rhythm, cutty/dialogue, cutty/match-on-action, cutty/sound-over-cut, cutty/colour-match, cutty/crosscut, cutty/colour-numbers, camy/faults
---
## Decide
| Seen or heard | Cause | Cure in this order | Card |
|---|---|---|---|
| Restarts at each clip | rest left at both ends | trim, sound over the cut, insert | flow |
| Still stands visibly at each cut | clip shown from its first picture | in after the movement began, out before it rests | takes |
| Lips hang open after the word | shot held too long | cut to the listener at the last word | dialogue |
| Clock | equal lengths | let the scene decide; join, drop | rhythm |
| Table tennis | speaker always seen | voices still, move only the picture cut onto the listener | dialogue |
| Stiff talk | picture and sound change together, no pauses | roll some cuts, set gaps by ear | dialogue |
| Choppy although fast | one short single for each line, gestures cut off | one longer shot of both; closeness only at main moments | rhythm |
| Someone stands elsewhere at once | the walk was not shown | wide view of the move, or a cut on it | match-on-action |
| Little hop in one view | same size and angle twice | insert, other size, longer take | match-on-action |
| Movement stutters or doubles | wrong overlap | some frames less or more | match-on-action |
| Pumping room, or a hole between words | each take's own room | one bed, no gap, short fades over the join | sound-over-cut |
| Light switched | no matching | right hero, brightness first | colour-match |
| Matched, still odd | middle tones, or another part of the scene compared | compare the shared surface | colour-match |
| Look good here, bad there | look over unmatched shots | remove it, match, lay it again | colour-look |
| Eye searches | interest jumps over the screen | other crop, cut on a look | flow |
| Which place is this? | two places look alike | other light or colour, longer first stay | crosscut |
| Drags | no question, or told twice | take the beat out | rhythm |
| Music does it all | scene does not work | mute it, repair, then add | order |
| Pretty row, no aim | no start and end state | choose a measure | montage |
| Dissolves all over | hiding | straight cut plus sound | flow |
| Good clip, weak scene | chosen alone, not between its neighbours | runner-up in the same place, compare the scene | choose-or-stop |
| Lips slip in a song | clip moved, `from` not | `from` anew from song time | song-cut |
| Trailer tells the film | scenes in film order | one question, lines first | trailer-cut |
## Do
Find the places: `look.py seams <film>` (rows of 4 pictures, LISTEN where the level jumps), `look.py close` on one. Then isolate: same cut without sound; same sound with black picture; three trims. Whichever changes the feeling shows the cause. When one join is right and the next is now wrong, slip the clip between them: other seconds of the take, same length.
## Avoid
- Curing a dull scene by effects or speed.
- Repairing a mismatch that nobody sees because of what happens in the story.
- Asking for a new take without view, length, first and last state, and what goes over the cut.
## Checks
- Was the cheap cure tried and seen?
- Is the fault gone when the scene is played from 20 s before?
## Sources
- Roberts, The Editor's Guide to DaVinci Resolve 20, lesson 2 (roll, slip), 3 (dialogue, change of place) (read)
- Fissoun, The Colorist Guide to DaVinci Resolve 20, lesson 2, 7 (read)
- [Bordwell, Christopher Nolan: A Labyrinth of Linkages, ch. 1](https://www.davidbordwell.net/books/nolan.php): the choppy talk of one remake beside its original (read)
- [Movie Making Manual, Scene Editing](https://en.wikibooks.org/wiki/Movie_Making_Manual): tennis, rolls (read)
- [映像制作用語辞典, アクションつなぎ](https://www.filmsterms.com/terminology-index/actiontsunagi): overlap too great, jump too large (read)
- [ours] order of cures, isolation test
