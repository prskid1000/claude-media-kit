---
id: camy/motion
roles: camy, toony, cutty, fxy
formats: film, series, anime, reel, song
steps: storyboard, make, edit, review
when: Bodies, cloth, hair, crowd or camera must move, and the motion looks even, floating, weak or confused
gist: Give each view one motion with a start, a stop and a direction; let the rest stand, and pass the force on to cloth, colour or sound.
words: movement, motion, motion direction, kinetic, floaty, even speed, pause, burst, cloth, hair, energy, leap, flight, vanish, dynamic, stillness
see: camy/action-scene, camy/dance, camy/camera-move, camy/tempo, cutty/speed-change, toony/timing, toony/weight
---
## Why
A video model moves everything a little, all the time. The eye then finds neither a start nor a peak. Force comes from difference: still against fast, one mover against many who stand, slow against quick in the same picture.
## Do
1. Write the motion of a shot in four words: WHO moves, WHICH WAY, HOW FAST, WHERE IT STOPS. No stop, no motion.
2. Choose the leading layer: body, cloth and hair, crowd, or camera. One leads, one may answer later, the others stand.
3. Set the rests. Small rest 1/8 s, middle 1/4, before a decision 1/2. A chain of blows wants growing rests, not equal ones.
4. PASS IT ON. At the peak another thing takes the force over: a sleeve goes on after the arm has stopped, a door opens on strong colour, one hit in the music. One receiver for each peak.
5. BURST FROM NOTHING: an empty, quiet frame; a hand or a face comes in fast and stops dead. Works with a look as well as with a fist.
6. LEAVE A PHASE OUT. A leap has start, flight, landing. Show two. Next frame she already stands on the wall. Change the missing phase when it comes again. For us also the safest way: flight is what the model does worst.
7. HALF SEEN: the deed goes behind a pillar or out at the frame's edge; what comes back shows the result.
8. Two speeds in one frame: she hardly moves, the street rushes. Loneliness, memory, waiting. Take the two layers apart (below).
## Avoid
- Wind in hair and cloth without a source, in each shot.
- Camera and body both at full speed: one cancels the other.
- Slow motion in place of a stop.
- Everybody in a fight or crowd equally quick.
## Decide
- Motion looks weak: lengthen the stillness BEFORE it; do not speed it up first.
- Cannot be read: plainer ground, one direction, half a second more, a wider view. Well ordered wide views are read in about 2 s.
- People talk: camera and background stand; only hands, eyes, cloth.
- Feeling is great, body must stay quiet: let cloth, light or water move for it.
## Example
She learns that he has left. 1 her hand lies on the shawl, still, 1.5 s. 2 she pulls it from the hook, 0.4 s; the shawl flies on and falls over the lamp, the room turns red. 3 she stands in the red, still, 2 s. Three pictures, one motion, passed from arm to cloth to light.
## With our tools
- The four words go into `action`; name what stands: "only the sleeve moves, her body stays still".
- Exact path of a body: `media.py video make --guide CLIP --guide-as pose`.
- Rests and changing speed: `media.py video freeze`, `ramp` (cutty/speed-change).
- Two speeds: person taken apart from a quiet take (`video cut-out` with its mask), street plate made faster, `video overlay` ([ours], untested as a whole).
- Missing phase: two takes, straight cut; the sound of cloth bridges it.
## Checks
- Can you point at the frame where it starts and the one where it stops?
- Which one layer leads?
- Muted at half size: is the direction clear?
- Is there a full stop at least once in each run of fast shots?
## Sources
- [Bordwell, Planet Hong Kong, 2nd ed. (2011)](https://www.davidbordwell.net/books/planethongkong.php): ch. 8 measured rests, burst into an empty frame, wide views of 2 s; ch. 6 (end) force passed to cloth, colour, sound; essay on three martial masters: phases left out, deeds half hidden; ch. 9 two speeds in one frame (read)
- [ours] four words, one leading layer, tool advice
