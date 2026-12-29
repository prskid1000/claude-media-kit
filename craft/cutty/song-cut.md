---
id: cutty/song-cut
roles: cutty, tuney, camy
formats: reel, film, series, anime
steps: storyboard, edit
when: Pictures are cut to a whole song: music video, opening, song scene, dance
gist: Learn the song, cut once by feel in real time, make three versions, then repair only two faults: wrong moment or wrong view.
words: music video, song video, cut to music, beat, dance, performance, lip sync, singing, opening, picturization, snap to beat
see: camy/dance, cutty/speed-change, cutty/montage, cutty/rhythm, reels/pace-and-cuts, tuney/openings, tuney/size-and-sync, tuney/indian-film-songs
---
## Why
A song has its own rise and fall. Cuts on every beat repeat what the ear has: soon a clock. A cut that lies on the first beat of a new part, on a breath, or on a movement that hits the beat, is felt.
## Do
1. Hear the song three times without cutting. Write its parts with seconds: opening, verse, chorus, break, end; where it takes breath; the one highest place.
2. Give each part a rule of its own: place, distance, light or cut length. The chorus gets what the verse lacked.
3. FIRST PASS BY FEEL: play the song, note each second where you want another picture, never stop. That list is the cut.
4. Do it again two or three times without looking at the last one. Lay the versions side by side: places that agree are right.
5. REPAIR. The cut comes at the wrong time: move it (roll). The time is right but the picture is not: exchange it. Nothing else yet.
6. Movements: let the foot, turn or door land on the beat, the cut some frames before.
7. Hold one shot over a whole line of the song. Hold the last one until the sound has died.
## Decide
- Story and singer: story in the verses, singer in the chorus; the break belongs to the strangest or stillest picture [ours].
- Fast song, sad words: slow pictures against it. Say why.
- Cuts feel late although they are on the beat: place them 1 or 2 frames earlier [ours].
- Dance: whole body and long shots; a cut inside a step only on the same step.
## Avoid
- Every shot equally long. All best pictures in the first 20 s.
- Close singing mouths, unless the take was made from this very sound.
## Example
Song of 60 s, 92 beats a minute (one bar 2.6 s). Verse: 4 shots of two bars, she packs. Chorus: 8 shots of one bar, the road, wide. Break: one shot of three bars, she sits still in the moving bus. End: the empty hook, until silence.
## With our tools
- Song in `sounds` with `"beat": true`, `"part": "music"`; takes' own sound down by `db`. `beats.py find <song> --bpm N` gives beats and first beats of bars.
- `beats.py snap <project> <name>` moves hard cuts at most 0.35 s to a beat and keeps `<name>.before-beat.json`; it refuses an unsteady beat. Then move some cuts off the beat again.
- Snap moves clip ENDS and all later clips with them; `from` stays. A take that sings then slips: set it by hand, `from` = film second of its start - second of the song where the take's sound begins (song at 0, speed 1). Check with `look.py close`.
- Length exact: tuney, `beats.py fit`. Captions `sing`.
MISSING: several running pictures of one song side by side to choose from; a clip that is tied to song time.
## Checks
- Sound off: does something change from first to last picture?
- Sound on: can you foretell the next cut? Then it is a clock.
- Does the chorus look different from the verse?
## Sources
- Roberts, The Editor's Guide to DaVinci Resolve 20, lesson 4: cutting a song live from many views, several versions, then roll or exchange (read; the program's keys left out)
- `beats.py` read on 28 Dec 2026. Parts, example and order of rules: [ours]
