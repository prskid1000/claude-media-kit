---
id: arty/scene-colours
roles: arty, inky, toony, posty
formats: anime, webtoon, series
steps: design, make, review
when: Drawn people go through more than one light, once for each place and hour, before the first finished picture there
gist: Try the day colours on the painted room, pass them, then make one exact table per place, hour and mood; every picture is held against its own table.
words: colour designer, iro shitei, colour setting, colour table, night colours, evening colours, base colours, colour check, normal colours, cel colours, character colours
see: arty/colour-script, arty/light-plan, arty/character-sheet, inky/colour, inky/skin-drift, posty/costume, toony/satsuei
---
## Why
In drawn film nobody lights a person: the evening is there only because somebody chose evening colours for skin, hair, cloth and their shades. The model chooses anew in each picture, so one woman was paler in 12 of 14.
## Do
1. Base set: the person in day colours laid ON two or three painted rooms of the work, not on white. Choose there. The passed one becomes a table.
2. List the places with hour and mood from the script (`arty/colour-script`). Each that differs gets a set of its own.
3. Ask who paints the rooms: how dark is this night, how strong this evening sun? The same picture for both.
4. Table per set: rows skin, hair, white of the eye, each garment, thing in the hand; columns base, shade, and light if there is a rim. Exact values. Skin is written first.
5. Design of the whole and choice for a cut are two decisions: a set fits nearly all cuts; a cut in smoke or before a window may depart, noted by number.
6. All persons of the scene together on the room in their set. Who is seen first?
7. In the shot list each cut names its set. A changed coat or wet hair is a set too.
8. After light and air are laid on (`toony/satsuei`) look again: haze eats colour. Tune the set, not single cuts.
9. Check at the end: every surface as ordered, no trial colour left, no forgotten button.
## Avoid
- One brown or blue veil over the day picture. Skin turns to clay.
- Pure white and pure black for cloth, except as a choice.
- Colours taken from the last picture instead of the table.
## Decide
- Person sinks into the room: brightness of the ground first, then his shade colour, his hue last.
- White shirt at night: how far may it fall until it is still white? Judge beside the lamp.
- Peak in unreal colours: a set for this moment only, never used elsewhere.
## Example
Washing place, three sets. DAY: skin 9b6a4a, shade 6f4533, sari d8c7a0. LAMP: skin b57a45, shade 5d352c; the sari's shade turns to brown violet. BEFORE DAWN: skin 5f4c4c, shade 3f3642, one rim 8f8f9a on the side of the door. Three rows on one sheet, all three on the painted wall.
## With our tools
`media.py image palette` reads values, `image recolour --mask --color` tries a set in seconds without a new drawing, `image match` toward the scene's key picture. Exact values go to the library page of the person; in the prompt words only. Limit skin: 4 from the table of the same light (`inky/skin-drift`).
## Checks
- Were the colours chosen on the painted room?
- Does each cut name its set?
- Does skin stay the same person in all sets side by side?
- Was it looked at again after light and haze?
## Sources
- [A-1 Pictures, talk with colour designer Morita, Japanese](https://a1p.jp/new_grad_2026/finishing/interview/1/) (read): base colours on painted rooms, table, sets by hour and mood, tuning by cut
- [A-1 Pictures, colour designer Murakami, Japanese](https://a1p.jp/staff/ayakamurakami/) (read): set given to each cut, surfaces painted as ordered
- [Tsujita on colour design, Japanese](http://www.style.fm/as/05_column/tsujita/tsujita01.shtml) (read): whole and cut apart, agreement with the painted rooms
- [J.C.STAFF, colour department, Japanese](https://ssl.jcstaff.co.jp/kaisya/kakubu/shiage/shiage.htm) (read): from sheets and background boards
- [ours] skin first, wet and changed clothes, the example
