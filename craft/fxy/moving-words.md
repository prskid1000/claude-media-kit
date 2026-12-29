---
id: fxy/moving-words
roles: fxy, posty, cutty, toony
formats: film, series, anime, reel, song
steps: design, make, edit, review
when: A title, name line, map line, logo or chart has to move, or its movement looks cheap, robotic or restless.
gist: Finish the still layout first; let every part arrive at it in one short wave with a soft landing; then all stands still long enough to be read.
words: motion graphics, title animation, lower third, name line, easing, keyframes, reveal, window, letter by letter, stagger, kinetic type, logo animation, map line, path, flicker, wobble
see: posty/film-titles, posty/type-readability, posty/indian-scripts, posty/logo, toony/timing, fxy/sit-in, fxy/screens-signs, reels/captions-and-safe-area
---
## Why
Movement brings the eye to words; nobody reads letters while they travel. Cheap movement comes from even speed, a visible start and parts that run on their own clocks.
## Do
1. **Last frame first**, as a still over the brightest and busiest picture, passed on a phone. Motion never rescues a weak layout.
2. **Order:** ground (bar, shape), main word, small line. The eye goes where the last thing moved: that must be what is to be read.
3. **One behaviour for the whole film.**
4. **Window.** Words come up from behind an edge. The strip is as long as the longest name of the list, not of the first.
5. **Curve.** Fast at the start, zero speed at the landing: 1-(1-t)^3. Swinging things are slowest at the turning points.
6. **One piece, then copies** with delay. What belongs together lands as one group.
7. **On a path** (car on a map): turn with the path; the line behind hangs on the car, not on its own clock.
8. **Life in a standing title:** growth of 2 to 3% over its time [ours], or a weak uneven flicker; an even one reads as a pulse.
9. Blur of movement only on large, fast words, a little over half the picture time (180 to 200 degrees).
10. Tie one moment, the landing, to a sound.

| Part | Pictures at 24 or 25 |
|---|---|
| one piece arrives | 15 to 20 |
| next piece | 2 later by letter, 3 to 5 by word [ours] |
| second line | about 10 after the first |
| all arrived | 1 s for a name, 2 s for a main title [ours] |
| stands | read aloud slowly once, plus half a second [ours] |
| leaves | half the time it came, or on the cut [ours] |

12 letters: 37 pictures. Over ten letters: by word.
## Decide
| Where | Movement |
|---|---|
| quiet drama | none, slow growth or fade |
| documentary, name line | window, once; gone before the cut |
| comedy, song, advert | wave by word on the beat, cut out |
| reel | words stand whole on picture 1; only a later line moves |
| drawn film | every second or third picture, like the figures |
| title in the scene's world | moves only as the wall it is on |
- Feels rushed: 5 pictures more, before you change the design.
- Shakes while growing: build at double size and scale down [ours], or let it stand.
## Avoid
- Weight that grows: heavier is wider, the line shakes.
- Hindi, Bengali letter by letter: signs fall apart. By word.
- Bounce, spin, shine. Moving words over a moving camera, over a face, or during a line that matters.
## Example
Six market sellers. One strip, made for 19 letters. Name bold, trade beneath: 15 pictures, stands 3 s, out in 8. The seventh name belongs to the dead brother: no movement, it is simply there.
## With our tools
- `media.py video title F --how slide|up|type|pop`; behind a person `video behind --mask`; a line that draws itself `video draw`; picture on a path `video overlay --path --ease`. `titles` in edit.json: fade or none.
- Window, run and looked at, on a clear strip, then `overlay`:
`drawtext=fontfile=FONT:text='NAME':fontsize=40:fontcolor=white:x=0:y='if(lt(t,0.3),h,if(lt(t,0.9),h-(h-8)*(1-pow(1-(t-0.3)/0.6,3)),8))'` Start 0.3 s, way 0.6 s. Second line: 0.4 s later.
## Checks
- Stop in the middle of the hold: is it the approved still?
- Frame by frame: does each step get smaller, no jump at the end?
- Longest name and every script tested?
- Sound off, first view, phone: was every word read?
## Sources
- The Visual Effects Guide to DaVinci Resolve 20, lessons 6 and 7 (read): 15, 2, 10 and 5 pictures, window, easing, path, flicker, shutter.
- Editor's Guide to DaVinci Resolve 20, lesson 7 (read by posty): group with one landing, on the logo.
- Google Fonts Knowledge, variable fonts (read by posty): weight changes width.
