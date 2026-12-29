---
id: picky/anime-judge
roles: picky, toony, camy
formats: anime
steps: storyboard, edit, review
when: you judge drawn animation, an anime scene or opening
gist: Ask what was chosen to move and what to hold: real anime spends movement on one moment and makes the still ones breathe; ours moves everything a little.
words: anime, animation, limited animation, on twos, held cel, sakuga, drawn, floaty, smooth, 3D look, lip flaps
see: picky/ai-tells-drawn, scripty/anime-script, picky/flow, picky/acting
---
## Do
1. **The chosen moment**: which 2 to 5 seconds carry the scene? Is the best movement there?
2. **Holds**: in each nearly still picture, what changes: light, sound, breath, what we know? Nothing: dead.
3. **Timing**: poses that arrive and stay, unequal steps between drawings. An even glide at 24 new drawings a second looks computed; anime.md has the counts.
4. **Weight**: feet, landing, cloth that follows after. **Fight**: is there a rest around each blow, is the effect longer than the blow, is one direction clear in half a second? One no: back to the board (camy/motion).
5. **The line**: same thickness, same number of hair strands, same eye shape through the shot and in the next.
6. **Background and figure**: painted and drawn, with separate depth. Camera slides across layers, not through a melting room.
7. **Mouth**: simple shapes that stop when speech stops.
8. **Voice**: pictures lead, voice and sound carry the holds.
9. **Scene**: `picky/flow` (a changed pose, moving hair or background counts as "already moving"); lengths differ widely: one anime-style short, 100 shots, middle 3.8 s, from 0.3 to 32 s; and across scenes, do like rooms follow each other?

## Avoid
- Punishing stillness as such: check `freezedetect` flags with the storyboard before calling them faults.
- Praising smoothness. Smooth everywhere is a mark against it.
- Standard gasps, sparkles, wind in the hair as proof of style.

## Decide
- Everything drifts: animate on twos or threes, hold the body, move only what speaks (`anime.md`, timing rules).
- Drawing changes from shot to shot: arty and design first, no new takes.
- Beautiful but no chosen moment: storyboard.

## Example
"18 s. All six shots sway: hair, cloth, camera. The slap at 0:11 has the same softness as the sky. FIX: 0:00 to 0:10 held, only the curtain moves; 0:11 three drawings and a stop of half a second; 0:12 held, sound gone."

## With our tools
- `every` in edit.json sets animation on twos; `layers` gives depth; `anime.py talk`, `blink`, `cycle` for held faces.
- MISSING: a drawn Japanese reference that we may lawfully keep. Nearest: Morevna Episode 3 (CC BY-SA, anime style, Russian studio, morevnaproject.org).

## Checks
- Is there one moment that moves better than all others?
- Does every held picture have a change in it?
- Is the drawing the same person in all shots?
- Do movements arrive, stop and follow through?

## Sources
- [Bordwell, Planet Hong Kong, 2nd ed. (2011)](https://www.davidbordwell.net/books/planethongkong.php): ch. 8: rests, effect longer than the blow, one clear direction (live fights) (read)
- Tatsuo Sato (anime director and writer), 脚本の書き方, https://note.com/seitenhyohyo/n/nd2d3f83c331f: scene cards, watching like rooms in a row; the board, not the script, gives the closeness (read)
- Jump manga school 5, Riichiro Inagaki (Japanese), https://jump-manga-school.hatenablog.com/entry/05: reaction is the interest, not the event (read)
- Items 2 to 9: [ours]; no Japanese source on judging animation was read for this card. Lengths: measured on Morevna 3
