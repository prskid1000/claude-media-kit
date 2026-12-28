---
id: animator/order
roles: animator, director, producer
formats: anime, series, reel, film
steps: all
when: You start drawn animation for a scene and need to know what comes before what.
gist: Finish the rough of the whole scene before any finished drawing; a cut perfected alone fits nothing around it.
words: workflow, pipeline, order of work, where to start, steps, process, genga, douga, konte, planning a scene, rough first
see: animator/ekonte, animator/layout, animator/key-poses, animator/time-sheet, animator/satsuei, animator/spend-drawings, animator/flow
---
## Do
1. Read the whole board, not your cut only: what comes before and after decides pose, side and speed.
2. Turn the board into a cut film with timed stills (`film.py animatic`) and watch it without stopping. Repair here: a repair costs seconds, later it costs an hour.
3. Budget the drawings: which two or three cuts of the scene get real motion, which are held. Card spend-drawings.
4. Rough every cut of the scene on one sheet: place, size, acting, link to the next cut.
5. Finish the master shot first. The other cuts take place, light and distance from it. Card layout.
6. Write the time sheet of each cut: holds, bursts, mouth, camera. Card time-sheet.
7. Draw key poses, correct them against the model sheet. Cards key-poses and acting.
8. Make motion by the cheapest route that serves the cut.
9. Lay cels and background together raw, without effects: does it work? Only then light, blur, grain. Card satsuei.
10. Put each cut into the film at once and watch it with its neighbours; trim heads and tails.
## Why
Studios remake the cut film from the board stage on and replace each part as it gets better, so the film can be watched at any time. We made ten finished clips first and met the scene only at the end.
## Decide
- The rough film is dull: change the board, not the drawings.
- One cut fails three times: change its content (listener's face, detail, place) and keep the scene.
- Time is short: cut the number of moving shots, never the check in context.
## With our tools
`film.py animatic`, stills by `film.py go`, critic by `film.py pick`, then clips, then `cutting.py`. A still in edit.json may stand in for a clip that is not made yet.
## Checks
- Was the whole scene seen as timed stills before the first clip was made?
- Is there a list of which cuts move and which hold?
- Was the master shot passed before its close shots?
- Was each finished cut watched together with the ones beside it?
## Sources
- Jarrett Martin, How anime is made, https://www.jarrettmartin.jp/how-anime-is-made-republished/ : the chain from board to compositing, cut film renewed at each step (read)
- Masuyama Ryoji, note on layout workflow (Japanese), https://note.com/masuyama56/n/n3c8ba1a5caf8 : big rough of all cuts, then master, then each cut (read)
- Masuyama Ryoji, basics 1 (Japanese), https://note.com/masuyama56/n/n75360595a7f4 : read the whole episode board, know the links (read)
- Izutsui and Tsuda talk on compositing (Japanese), https://mapdate.net/post-0055/ : raw composite first, effects after (read)
