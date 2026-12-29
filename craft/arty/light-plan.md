---
id: arty/light-plan
roles: arty, camy, fxy, matchy, picky
formats: film, series, anime, reel
steps: design, storyboard, make, edit, review
when: Several shots of one scene are made apart and their light must agree.
gist: Write the scene's light once, fixed to the room and not to the camera, and use the same words in every shot.
words: light continuity, light jumps, key side flips, does not match, shadow direction, reverse shot, relight, consistent light, time of day
see: arty/lighting, arty/place-sheet, arty/flow, arty/colour-script, fxy/grain-lens, matchy/light
---
## Why
A generator decides the light anew for each shot. The viewer does not name it, but feels another place. "Key from the left" is wrong as soon as the camera turns: in the reverse shot left has become right.
## Do
1. On the plan from above draw each source: name, wall, height, colour, on or off.
2. Write one block of at most five clauses: source and wall · height · quality · colour · fall-off and what stays dark.
3. For each camera spot translate it to the screen: "street side camera: lamp screen left; counter side camera: lamp screen right".
4. Write the ratio of lit side to shadow side (arty/lighting) and what the hidden help may be: a lamp seen in the picture justifies the light, a stronger one outside the frame does the work, from the same side and in the same colour.
5. Keep a story clock: 18:40 first shot, 18:52 last. Sky and lamp change by it, not at random.
6. Make the master first and WIDE: it shows lamps, shadows, clothes and walls, which a close picture hides. Judge the light there, edit other angles from it, and match every shot to it, not each to its neighbour.
7. In each still test five spots: bright side of the face, shadow of one chosen thing, where light turns to dark on the cheek, is the lamp seen lit, how dark is the ambient.
8. Colours are matched in the cut last. A wrong side is a new still.
## Avoid
- "Moody light" in one shot and "warm evening" in the next.
- Eight clauses: the later ones get lost.
- Changing the block when one shot fails. Change the words for the camera or the picture it starts from.
## Decide
- A reverse shot needs beauty light: move the source a little, never to the other wall.
- Sun: fixed by window direction and hour. For a real place note where it stands through the day, and photograph every side, also the one behind you. Short scene, one angle.
- A person walks from lamp to dark: write both states and where they change.
- Story moves the light (power cut, door opens): show or hear the cause first.
## Example
Block for a repair shop: "One bare tube on the back wall above the bench, high; hard; cold white, slightly green; fades fast, the front of the shop is near black. Weak grey street light through the shutter gap." Camera A from the street: tube behind him, his face dark. Camera B from the bench: tube above the camera, her face pale, black behind her. Two very different pictures, one room.
## With our tools
Paste the block unchanged into the light words of each shot; the master as reference picture; first and last picture carry the light into the clip. `look.py board` with neighbours; `match_to` for the last small colour steps.
MISSING: a scene block that film.py inserts and lint compares (two shots of a scene with other light words = fault).
MISSING: a measure: bright side of the face, left or right, for each still.
## Checks
- Is the block word for word the same in all shots of the scene?
- Is the source named by its wall?
- Do reverse shots flip the screen side but not the wall?
- Does the hour move only forward?
- Do the five spots agree with the master?
## Sources
- Lighting continuity across generated shots (Versely, a vendor), https://www.versely.studio/blog/lighting-continuity-across-separately-generated-shots : one verbatim block, five items, set-anchored, checks (a vendor's advice, fits film practice) (read)
- Reverse key lighting (No Film School), https://nofilmschool.com/advanced-technique-make-your-lighting-instantly-cinematic : key side held for the scene (read)
- Tanji on the art of Link Click (Pash Plus, Japanese), https://www.pashplus.jp/anime/233439/ : hour changes colour and angle, type of lamp (read)
- Otsuka Masahiko, CEDEC talk (Denfaminicogamer, Japanese), https://news.denfaminicogamer.jp/kikakuthetower/231226b : night and day confused when it is not written (read)
- Smith, Lighting for Digital Film (SUNY Milne, CC BY), https://milneopentextbooks.org/lighting-for-digital-film/ : what a light plot shows and what a visit to the place must bring home (ch. 8), motivated light (13), ratio kept (6) (read)
- Colorist guide to DaVinci Resolve, lesson 2: a wide shot as the reference of the scene (read)
