---
id: cutty/speed-change
roles: cutty, camy, toony, fxy
formats: film, series, anime, reel, song
steps: storyboard, edit
when: A shot shall run slower, faster, speed up inside, or freeze; or a changed speed stutters or ripples
gist: Change speed only to let us read, wait or skip; ease in and out, use clean factors, and keep it off speaking faces.
words: slow motion, slowmo, speed ramp, fast motion, time lapse, freeze frame, still frame, stutter, retime, speed up, frame rate, step printing, jerky
see: cutty/cut-point, cutty/rhythm, cutty/song-cut, camy/motion, camy/action-scene, toony/timing
---
## Why
A changed speed says: this second counts differently. Used as polish it says nothing and shows the machine: doubled frames, or rubber edges where one thing passes another.
## Do
1. Name the reason: too quick to read; dread before the hit; a long process shortened; a person introduced; a memory. None: normal speed.
2. Slow has to stand AGAINST something: slow leap, then a hard fast fall. Slow after slow is syrup.
3. Come back to normal on a deed, not in the middle of nothing.
4. Whole fight a little faster: 4 to 14% on ALL its shots, so nobody notices. One shot alone betrays itself.
5. Process (cooking, building, packing): fast through the way, slower where a hand gives something over, near normal at the arrival. Tried numbers for a 40 s shot: x8, x3, x2.
6. FREEZE: hold about 2 s; music or a voice goes on. Good for naming a person, for a joke, for passing the story from one person to another. One kind of use per film.
7. PULSE (memory, drunkenness, panic): fewer new pictures a second, each held 2 or 3 frames, with blur in them. Few seconds.
## Avoid
- Speaking faces, water, smoke, crossing arms, many legs at slow speed: ripples.
- Odd fast factors such as x1.35: frames drop unevenly and the walk stutters. x2 is clean.
- Every punch slow. Slow death from six sides.
- A jump from x1 to x4 without easing, unless the jump is the joke.
## Decide
- Slow needed and the take has 24 pictures a second: below x0.5 most pictures are invented. Better ask the model for the slow motion itself, or cut to a detail.
- Ripples at an edge: x0.7, another part of the take, or a cut over the worst frames.
- Shot too short for its place: a hold on a still pose is better than x0.6.
- Own sound: sound of the slowed take off, a new bed under it; or everything silent but one near sound.
## Example
The glass falls from the shelf. Hand slips at x1, 0.6 s. The glass turning, x0.4, 1.4 s, all sound gone but the ceiling fan. The floor at x1: it breaks in 0.3 s. His mother's eyes, still, 1.5 s.
## With our tools
- One speed for a clip: `speed` in edit.json, 0.25 to 4 (below 1 new pictures are calculated).
- Change inside a clip: `media.py video ramp F --speed "0=1;0.6=1;0.9=0.4;2=0.4;2.2=1"`: second of the SOURCE = speed, smooth between the points; pitch stays.
- `media.py video freeze F --at 2.4 --hold 2 --sound on`.
- Pulse: `every` 2 to 4, or `media.py video effect F --what strobe` or `trails`.
- Make these first, put the new file into the edit; seconds of beats, captions and `sounds` after it move.
## Checks
- What does the viewer gain by this change? One sentence.
- Step through the slow part with `look.py sheet`: edges of hands, hair, glasses.
- Is some hard, normal-speed thing directly beside it?
- Fewer than one such change a minute, outside songs? [ours]
## Sources
- Roberts, The Editor's Guide to DaVinci Resolve 20, lesson 7: constant and changing speed, x1.35 against x2, half speed doubles frames, eased points, x8, x3, x2, freeze of about 2 s, ripples (read)
- [Bordwell, Planet Hong Kong, 2nd ed. (2011)](https://www.davidbordwell.net/books/planethongkong.php): ch. 8: reasons for slow motion, slow against fast, whole fights shot at 21 to 23 frames; essay on John Woo: too many slow deaths tire; ch. 9: 8 to 12 frames a second with each repeated, freeze as hinge (read)
- Kit commands `ramp`, `freeze`, `effect` read in `clips.py`, 29 Dec 2026; the example not run [ours]
