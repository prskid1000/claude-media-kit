---
id: arty/order
roles: arty, camy, bossy
formats: all
steps: design, storyboard, make
when: You start the pictures of a production and need to know what to draw first.
gist: Decide light and colour for the whole sequence in tiny pictures before any sheet or still is finished.
words: order, workflow, where to start, concept art, first picture, steps, pre-production, look development, process
see: arty/choose-among, arty/distinct-faces, arty/body-form, arty/colour-script, arty/light-plan, arty/character-sheet, arty/portrait-light, arty/place-sheet, arty/sequence-stills, arty/living-portrait, arty/tells
---
## Do
1. Read the whole story. For each scene: place, hour, weather, who, what changes inside. In India also district, work, feast or normal day (indian-dress, indian-period, rechy/india).
2. Visit the place on paper: plan from above with sizes, windows, lamps, doors, where the sun stands through the day, and the side behind the camera (place-sheet).
3. Paint three or four key moments very small, then a row for all scenes: large flat tones, a leading colour, one thing kept back (colour-script).
4. Light plan for each scene: sources by wall, ratio of lit to shadow side, what stays dark (light-plan, lighting).
5. People: black shapes side by side, what differs in each face (distinct-faces), build (body-form); then ALL main people in ONE picture: line, shade or light manner differ = refuse; only then masters and sheets (character-sheet). Drawn: scene-colours. Costume and history come from posty.
6. One master picture for each place, wide, people in it at the right size (lens-height).
7. Look test: the person in the place, in the light of the hardest scene and in the light of the most beautiful one (portrait-light). Fix the style here.
8. Rights check on the first good picture. It looks like a western cartoon and should be anime: stop here, change the manner.
9. Rough stills of a whole scene in one go on one board (sequence-stills). For each: what is it about, who leads, where does the eye enter and leave (composition, groups). Nobody poses (living-portrait).
10. Finish: master, turn of the scene, the rest. In each still: whole before parts, key before fill, head and act clear, edges lost elsewhere (figure-ground).
11. Zoom: eyes, hands, ears, teeth, letters, hems (face-hands, tells). Then the row once more (flow).
By need: `arty/background-detail` (the place looks empty)
## Why
Large masses first, parts last. Without a decided light a scene falls back to a template.
## Decide
- Small picture does not carry the feeling: back to 3.
- Finished still is muddled: back to flat tones.
- A new idea of colour comes late: change the row first, then the stills.
- Keep the first idea in one line and the first small sketch; hold every later version against them. Lost it: go back, no new scheme halfway.
## With our tools
`media.py image make` for studies, `look.py board` for the row, `lib.py put` for sheets, stills come from camy or toony (`film.py go`), `look.py zoom` for step 11. Drafts in small size; upscale only what has passed.
Seen here, `image make` and `edit`:
- A whole view or old still as reference is copied with its framing and body pose, whatever the text says (4 of 5): give a crop of one detail, or the place without the person, and describe the new view.
- Two people from side views came out paler: give each `face.png` too, name the skin tone.
- Style words about faces or eyes draw people into hands, things and empty land; a setting that names the sky puts sky into a view from above. So one style text without faces, one setting without sky, and as reference only who is visible.
- "Few lines, flat colours" gave a cheap web cartoon. For a Japanese film look write refined design and eyes, tapered lines, two crisp shadow tones, rim light; begin with a face close-up.
- Words alone gave the wrong hand or palms beside the ears (8 tries): give a picture of that hand in place, or enlarge and edit only that corner; name right or left, back or palm, thumb.
- An edit at the size of its source came out rough: `--mp 2`. Scars after `--hold`: look at the `.raw.png`.
## Checks
- Is there a row of small pictures for the whole film, seen by camy?
- Has every place a plan and a master before its stills?
- Was the person tested in the darkest and in the loveliest light?
- Finished still before its scene was seen in rough? Refuse.
## Sources
- Lou Romano on colour scripts (Thunder Chunky), https://www.thunderchunky.co.uk/articles/pixar-colour-and-tent-poles-with-lou-romano/ : main images first, then long rows for each sequence (read)
- James Gurney, Color Scripting, http://gurneyjourney.blogspot.com/2008/07/color-scripting.html : small sketches side by side (read)
- Tanji on the art of Link Click (Pash Plus, Japanese), https://www.pashplus.jp/anime/233439/ : colour pictures before layout; undefined light becomes a template (read)
- Masuyama Ryoji, note on the master shot (Japanese), https://note.com/masuyama56/n/n1a083ab23dbc : master before the other cuts (read)
- Smith, Lighting for Digital Film (SUNY Milne, CC BY), https://milneopentextbooks.org/lighting-for-digital-film/ : light plot and visit (ch. 8), key first (12) (read)
- Speed, The Practice and Science of Drawing (1913), https://www.gutenberg.org/ebooks/14264 : back to flat tones (XIV), whole head before parts (XVII), holding on to the first idea (XVIII) (read)
- Poore, Pictorial Composition (1903), https://www.gutenberg.org/ebooks/26638 : entrance, exit, leading unit (V, VIII) (read)
