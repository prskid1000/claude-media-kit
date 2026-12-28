---
id: music/openings
roles: music, director, editor
formats: anime, series
steps: script, storyboard, edit
when: You make an opening or ending of a series, or its song in TV length.
gist: Fix the 89 or 90 seconds first, finish the chorus before the rest, and end sharply where the title or last image stands.
words: opening, ending, OP, ED, 89 seconds, 90 seconds, TV size, anison, title sequence, chorus, B melody, sabi, credits, theme song
see: music/song-writing, music/anime-score, reels/pace-and-cuts
---
## Why
An anime opening slot is about 90 s; half a second of silence at each end leaves 89 s of music, as composer Kosaki and band writers Tabuchi and Tanabe state. research/anime.md called this unverified: it is now supported. It is a custom, not a law: one famous ending runs 65 s, and the order names the length.
## Do
- Bars in 89 s in 4/4 = 89 x BPM / 240. 120 BPM: 44.5; 160: 59.3; 180: 66.8. Decide tempo, then you know your bars. Leave space for the last ring.
- Write the chorus first, then build the tension of the part before it backwards.
- Choose a form: intro-A-B-chorus; chorus first; without B; extra part after the chorus.
- Hold back at the start. If the intro has all instruments, the chorus cannot rise.
- Tell a small promise in pictures: who, longing, threat, group, title. No plot secrets.
- Meet a few section changes with large picture changes; inside sections cut by movement.
## Avoid
- A cut on every beat. Portrait of each figure turning to the camera, unless meant as a play with that habit.
- Shortening a three-minute song without mercy. Oishi lets the TV size pass first and writes the full one after.
## Decide
- Too long: drop the B part or half a repeat; in one known case a repeated phrase was cut to one, and it gained. Too short: speech or a scene sound, not a slower tempo; one BPM changes the feel (Oishi).
- Web series without broadcast: 40 to 60 s may serve better [ours].
## Example
BPM 160, 59 bars: 4 intro (empty street), 16 A (four people, each alone), 8 B (all stop, same sound), 16 chorus, 12 second half, 3 end: hit, title, ring out.
## With our tools
- `song make --seconds 89` is not exact: `beats.py fit --seconds 89`. Cuts: `beats.py snap`, then move by hand to actions.
- Sung lines on screen: captions `sing`. No close singing mouths.
- H3 sound off. Song checked for rights.
## Checks
- Is it exactly the ordered length, with the ring inside?
- Does the chorus rise in notes, parts and picture?
- Does the last image meet the last hit?
## Sources
- [Why anime openings are 89 seconds, Core Music School, Japanese](https://core-ms.net/2026/06/30/anime-opening-composition/) (read): length, table, forms, order of writing. [Notes on NHK-FM "The world of 89 seconds" with Kosaki and Oishi, Japanese](https://note.com/yequalrx/n/n75a851350a1d) (read; a listener's notes): Kosaki and Oishi on length, savings, tempo.
