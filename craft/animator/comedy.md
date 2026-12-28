---
id: animator/comedy
roles: animator, director, writer, editor
formats: anime, manga, reel, series, film
steps: script, storyboard, make, edit
when: The joke is written and must be drawn and timed: waits, hits, falls, chases, faces after the hit.
gist: One clear mishap that everybody sees coming, a wait, a hit quicker than expected, then a quiet moment to laugh in; the next one is bigger.
words: comedy, joke, gag, funny, slapstick, laugh, pause, anticipation, running gag, chase, fall, reaction, pantomime, punchline
see: writer/comedy, animator/timing, animator/weight, animator/acting, director/tempo, animator/loops
---
## Do
1. Say the joke as one sentence of deeds, without words of the person: a man guards his hat and loses it by guarding it.
2. Show the danger to the viewer first: the stone lies under the hat, he does not know. The viewer laughs because he is ahead.
3. Wait. The longer the calm before the kick, the better, as long as the viewer still looks at the right spot.
4. The hit: few drawings, wide gaps, one or two frames on the hardest shape.
5. Aftermath: smoke goes, he stands there, only his eyes move. Half a second to a second and a half with no new event [ours]. Here people laugh; a new joke in this gap kills both.
6. Build a chain: each mishap comes out of the last one and is larger. Three or four, then stop on the largest. [ours: the number]
   Two persons against each other are enough.
7. Bring one thing back, changed: the same hat, the same dog, now against another person.
What is funny in motion:
- Things that behave like persons: a hat hesitates at the edge, turns once more, then lands.
- Persons that behave like machines: same step, same nod, in a row, all of them.
- Turning before falling: he spins, stands, seems saved, falls.
- Vanish and return: he runs over the hill, empty picture, he appears on the next hill, smaller, and so on; or a chase round a house. The empty moment lets the laugh rest, so it comes back.
- Whirling: two fighters become one wheel, one drawing turned to four positions.
- Too polite for the disaster: he lifts the hat to greet while sinking.
## Avoid
- Two funny things at once. One moves, all others hold.
- Laughing figures that tell the viewer to laugh.
- Stars, sweat drops, shock lines on each beat. One mark for the largest hit.
- Words that explain what was seen.
- Pain with real weight and blood: comedy bodies jump up again, or it turns into drama.
- Business that does not belong to the chain, only because drawing it is easy.
- A quick shot of the prop in the moment of the hit; show it before.
## Decide
- Whole body and thing needed: medium or wide, camera still. Close only for the face after the hit.
- Not funny as timed stills: change order or wait, not the drawing.
- Dry humour: leave out the hit; show before, then after.
- A dream or thought: a cloud or a picture above the head, three to five simple drawings, gone at once when he is disturbed.
## Example
Father repairs the fan and tells her to stand back. Hold: fan, his proud face, her eyes going to the switch (2 s). She says nothing. Click. Three frames of white paper everywhere. Hold: papers sink, one lies on his head; the fan stands still (1.5 s). "It works," he says. Behind him the clock falls off the wall. [ours]
## With our tools
Test it with `film.py animatic`: stills and seconds decide most of it. Hit by two or three key drawings through `anime.py cycle` with repeated names (card timing), or cut inside a take. Aftermath: still with `"move": "still"` and one `blink`. `media.py video shake` once. Leave the music out of the wait.
## Checks
- Show it without sound: can a cold viewer say what happened and what was funny?
- Did the viewer know something before the figure did?
- Is there a true stop before and after the hit?
- Is the last mishap the largest?
## Sources
- Lutz, Animated Cartoons (1920), chapter X on humour: chain of mishaps, pantomime, pause for the laugh, anticipation, machine-like motion, spin before the fall, thing brought back; chapter VIII: symbols, dreams (read)
- [ours] seconds, chain of three or four, the example
