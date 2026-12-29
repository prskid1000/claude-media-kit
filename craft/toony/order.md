---
id: toony/order
roles: toony, camy, bossy
formats: anime, series, reel, film
steps: all
when: You start drawn animation for a scene and need to know what comes before what.
gist: Finish the rough of the whole scene before any finished drawing, pass place and movement together, and retake first what takes longest.
words: workflow, pipeline, order of work, where to start, steps, process, genga, douga, konte, planning a scene, rough first, retake, layout check
see: toony/anime-look, arty/drawing-director, toony/between-check, toony/ekonte, toony/layout, toony/key-poses, toony/time-sheet, toony/satsuei, toony/spend-drawings, toony/flow, toony/acting, toony/talking, toony/loops, toony/breath, toony/retakes, toony/faults, toony/measure, toony/comedy
---
## Do
0. A look not drawn before: words and trials first, face before figure. Card anime-look.
1. Read the whole board, not your cut only. Before and after decide pose, side and speed. Card ekonte.
2. List for each scene: cuts, seconds, place, hour and lamp, persons, clothes, things. Mark cuts from the same camera and pictures used again. Every later question is answered from this list. Card retakes has the columns.
3. Cut film of timed stills (`film.py animatic`). Repair here: seconds now, an hour later.
4. Choose which two or three cuts really move. Card spend-drawings.
5. Links: what each cut comes in with and goes out with. Card flow.
   Then for each moving cut: does the end picture differ from the first in shoulders, head and cloth, and is there ONE body action [not tried]? Two nearly equal pictures let only eyes and smoke live.
6. Rough of all cuts, the master first: place, figure, layers and camera, rough poses of the movement, and the sheet with its times. These are one packet. Cards layout, key-poses, time-sheet.
7. Gate. First the director's question: is it what was asked? Then drawing: is it right? Nothing is finished before both say yes.
   Key pictures of the scene then go to a fresh arty as `arty/drawing-director`; `toony/between-check` before and after the clips.
8. Now figure and place can be made side by side. Background from the passed layout, key poses against the model sheet. Cards key-poses, acting, face-feelings, eyes.
9. Motion by the cheapest route: held, mouth, loop, layers, full. Cards talking, loops, walk, weight, camera-moves.
10. Look at timing alone, before colour and effects are judged.
11. Raw composite, then light and air. Card satsuei.
12. Put each cut into the film at once, watch it with its neighbours, trim. The cut decides the length; then correct the sheet.
13. One screening, one list: cut, fault, who repairs. Slowest work goes first. Cards retakes, faults. Repaired cuts are in the film before the final sounds are laid.
By need: `toony/action-cut` (one movement runs over a cut and the join shows) · `toony/comedy` (the joke is written and must be drawn and timed) · `toony/crying-shame` (somebody cries) · `toony/dance` (somebody dances) · `toony/gesture` (hands) · `toony/tells` (you check whether a viewer could tell that this anime was made by an AI)
## Why
One studio plan: layout and rough poses 3 weeks, clean keys 3, then in-betweens, paint, background, compositing, retakes 1 each; 13 in all with reserve. As long on the rough as on the clean drawings. We made ten finished clips first and met the scene only at the end.
## Decide
- The rough film is dull: change the board, not the drawings.
- One cut fails three times: change its content (listener, detail, place) and keep the scene.
- Time is short: fewer moving shots, never fewer gates.
- A cut is not ready for the edit: its still or rough stands in for it at the right length.
## With our tools
`film.py animatic`, stills by `film.py go`, picky by `film.py pick`, then clips, then `cutting.py`. A still in edit.json may stand in for a clip that is not made yet.
## Checks
- Was the whole scene seen as timed stills before the first clip was made?
- Is there a list of which cuts move and which hold?
- Did layout, poses and times pass together, master before close shots?
- Was timing judged before effects?
- Was each finished cut watched with the ones beside it?
## Sources
- AJA, Production manual for TV anime (Japanese, 2020), chapter 3, process chart and scene list; chapter 5, schedule, layout and rough key check, rush check, editing, retakes (read)
- Jarrett Martin, How anime is made, https://www.jarrettmartin.jp/how-anime-is-made-republished/ : cut film renewed at each step (read)
- Masuyama Ryoji, note on layout workflow (Japanese), https://note.com/masuyama56/n/n3c8ba1a5caf8 : big rough of all cuts, then master (read)
- Izutsui and Tsuda talk on compositing (Japanese), https://mapdate.net/post-0055/ : raw composite first (read)
