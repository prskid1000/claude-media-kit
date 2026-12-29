---
id: inky/skin-drift
roles: inky, arty, matchy, picky, panely
formats: webtoon, manga, anime, film, reel
steps: design, make, review
when: The same person is pale in one panel or shot, brown in the next, or the face and the hand do not agree.
gist: Fix the skin as numbers for each light, measure one patch of cheek in every picture against them, and repair the picture that is more than 4 steps away.
words: skin colour, skin tone, drift, paler, whitened, colour changes, delta e, lab, consistent colour, same skin, face and hand differ, brown skin
see: inky/colour, arty/character-sheet, arty/portrait-light, arty/light-plan, cutty/colour-match
---
## Why
In our last film 12 of 14 pictures made the brown heroine paler than her sheet; her hand in one picture and her face in the next were two people. Nobody had a number, so nobody saw it. Printers have had one for long: the distance between two colours in Lab, called Delta E.
## Do
1. Sheet: write base and shade of the skin as exact values for each light of the story (day, lamp, evening, night). A scene has one light, so one pair.
2. In every picture take the same patch: lit cheek below the eye, away from blush, shine and line. In drawn work the most frequent skin colour of the face serves too.
3. Turn both into Lab and measure the distance. About 2: just to be seen. Up to 4: the most that a press may wander from sheet to sheet; we take it as our limit [ours]. More: repair.
4. Look at L, a and b apart, for they name the cure. L = lighter or darker, a = greener or redder, b = bluer or yellower. Paler alone is L: darken the skin, do not add yellow.
5. The plain sum judges yellow too hard and blue too softly, and skin has much yellow. When only b is off by a little, the eye decides.
6. Face, neck, hand and foot of one picture: the same test among themselves.
7. Judge by eye on neutral grey, all patches in one row, not picture by picture.
## Avoid
- Comparing a lamp picture with the daylight sheet. Compare inside one light.
- Repair by a filter on the whole picture when only the skin is off: the wall moves instead.
- Copying skin from the last picture: small steps add up. Always from the sheet.
- Paling as beauty. The depth on the sheet stays, in every light.
## Decide
- All pictures of a scene are off the same way: change the grade of the scene once.
- One is off: mask the skin, shift L first, then a and b.
- Off by more than about 10: new picture with the face of the sheet as reference and the skin named in words; a shift that large eats the shade tone [ours].
- Two persons in one picture: measure both; the distance between the two must stay as well.
## Example
Sheet, day: #cc9d7c. Panel 44 came as #fad1ad: far lighter, hardly another hue. Cure: skin darkened in the mask, shade tone taken from the sheet. Panel 62, #ba8c69, is a little too dark and stands beside it in the row: together they had looked like two sisters.
## With our tools
`image match` to the key panel, then `media.py image mask` for the skin alone. MISSING: a command that takes the cheek patch of each head and prints the distance to the sheet; until then measure by a small script.
## Checks
- Is there a skin value for each light on the sheet?
- Is every picture of the scene within 4?
- Do face and hands of one picture agree within 4?
- Is anybody paler than designed in most pictures?
## Sources
- Graphic Design and Print Production Fundamentals (BCcampus, CC BY), https://archive.org/details/GraphicDesignAndPrintProductionFundamentals, chapter 4.4: Lab, Delta E, 2 and 4, its weakness in yellow and blue. read
- Krita Manual, https://docs.krita.org/en/, Color Managed Workflow: neutral surround. read
- Measured in our own film by the audit, 28 Dec 2026
