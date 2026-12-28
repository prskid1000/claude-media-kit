---
id: reels/upright-version
roles: editor, director, designer
formats: reel, film, series, anime
steps: storyboard, edit, release
when: A wide film, scene or trailer needs a 9:16 or square version.
gist: Copy the finished cut, look at every shot in the upright frame, mark those that lose their sense, and reframe, divide or replace them one by one.
words: crop, reframe, vertical version, 9:16, square, 4:5, wide to upright, shape, pan and scan, repurpose, end card, two people
see: reels/captions-and-safe-area, reels/order, director/vertical, reels/faults
---
## Why
A crop from 16:9 to 9:16 keeps less than a third of the width; from our takes of 1344x768 only 432 of 1344 points, which must be enlarged two and a half times and looks soft. A shot made upright keeps far more. What is thrown away is most often the second person, that is, the reaction. A machine that follows a face may follow the wrong one: it takes whoever is in front, and when that person walks out it drifts to the next.
## Do
1. Finish the wide cut first. Copy it; never rework the original.
2. Run through all shots upright with the safe box in view. Give each a mark: fits, reframe, does not fit.
3. **Reframe**: set the middle by hand on who matters now, the speaker or the one who is hit by the words.
4. **Does not fit**: choose
   - another take or a nearer shot of the same moment;
   - two shots in place of one: she speaks, he hears;
   - one new upright shot of the thing itself.
5. Move the frame between two people only as a last way, only while nobody speaks, with a soft start and stop. While people talk the frame stands.
6. Lay titles, logo and end card anew for this shape; do not shrink the wide ones.
7. Set captions again: shorter groups, higher place.
8. Read lengths anew: near faces are read quicker, so a shot may be shorter; a lost wide view may need one second of place.
## Avoid
- Following a face through the whole shot: the room swims.
- Blurred bars above and below as the usual way: they tell that the piece was made for another screen.
- Mixing wide and upright shots in one piece without a reason.
## Decide
- More than a third of the shots do not fit: make own upright shots, or choose another scene [ours].
- Known in advance that a reel is needed: for the two or three key moments plan one upright shot each at the storyboard.
- Square or 4:5: often keeps both people; try it before you cut a dialogue to pieces, if the place of release allows.
## Example
Wide: she at the left washes glasses, he at the right hides the key. Upright, first try: her back, his voice from nowhere. Better: his hand with the key (1.5 s), her hands stop in the water (2 s), her face (3 s) while he talks on.
## With our tools
- `film.py shape <project> 9:16 --what s03="woman in green"`: name by what only that person has. It refuses to overwrite an earlier copy, drops `caption_up` and own camera moves: set them again. Then correct `center` in the new file; `"fit"`; `cutting.py follow` for one person.
- Its notes name shots with more than one person or two speakers; nothing measures who fell out: look at each. The frame may travel with somebody who walks while speaking: give that clip one fixed `center`, or split it.
- `caption_up` for the upright copy.
## Checks
- In each shot: is the one who matters in the picture, and the thing they talk about?
- Is there no moving frame while somebody speaks?
- Without the wide version in mind: does it feel made for the phone?
## Sources
- [The Editor's Guide to DaVinci Resolve 20, Blackmagic](https://documents.blackmagicdesign.com/UserManuals/DaVinci-Resolve-20-Editors-Guide.pdf) (lesson 9, upright version): copy, view with guide, mark, reframe or replace, soft pan, wrong person followed, own end card. Mobile Journalism 2.0, Al Jazeera Media Institute (planning): do not mix shapes, decide by platform first. The frame stands while people talk: the rule of the owner. Other choices: [ours].
