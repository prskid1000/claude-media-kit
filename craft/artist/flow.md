---
id: artist/flow
roles: artist, director, continuity, critic
formats: all
steps: design, storyboard, make, review
when: Stills are each good but the scene looks like pictures from different films.
gist: Draw one scene, not ten pictures: one plan, one light, one family of colours, and in every picture one thing that leads to the next.
words: flow, scene does not hold together, different films, inconsistent, look changes, sequence, continuity of look, slideshow, jumps
see: artist/sequence-stills, artist/light-plan, artist/colour-script, artist/composition, artist/place-sheet, animator/flow, director/flow
---
## Why
The viewer feels a scene as one place and one time when what should stay does stay. In our refused film every picture was composed for itself: middle close-ups at eye level, an empty blurred background each time, clean new clothes, rain in front of a man who stands under a roof. Nothing in a picture asked for the next.
## Do
- Make two lists for the scene. Stays: key side by the plan, darkest tone, colour family, wet or dry, props and hand. Changes: size, side, depth, share of light, distance between people.
- Let the changes tell the story: from far to near, from cool to warm, from much air to little, in one line over the scene. Not up and down in each cut.
- Place the main point of each picture with the one before in mind. Near the old point: quick, soft change. Far away: the eye must search; use that for a shock or a breath.
- Hold the light ratio (artist/lighting) as long as the mood holds; a jump of it is a jump of the evening.
- Leave an open end: a look out of the frame, a half seen hand, a door with light. Closed, centred, complete pictures end the movement.
- Show the same place again from new sides, with two or three known marks (lamp, crate, post), so the viewer builds the room.
- Change light within the scene only with a cause that is seen or heard, and let it change over two or three pictures.
- Let weather leave traces that grow: first drops, dark shoulders, a puddle.
## Decide
- One picture is the prettiest and does not fit: drop it.
- Neighbours look alike: change size by a clear step or show the listener's side.
- Neighbours look foreign: compare black tone, key side, colour of shadow, in this order.
## Example
Tea at night in rain, seven pictures. Lamp of the stall stays left by the plan. Pictures 1-2: small person, much blue. 3-4: the bench with an empty place between two people. 5: hands and glasses close, steam covers the blue. 6: both in one frame for the first time, warm in half. 7: the empty bench, two glass rings, blue is back. The air between them tells it.
## With our tools
`look.py board` of the scene in order, seen small and in grey, then large. `match_to` and one whole-film `look` in edit.json for the last bit; they cannot repair a wrong key side.
MISSING: a scene file (plan, light words, stays and changes) that film.py puts word for word into each shot of the scene.
## Checks
- Board in grey: is it one evening?
- Does the key come from the same thing in the room in each picture?
- Is there a line of change from first to last picture, in one sentence?
- Do many pictures look or point out of themselves? (Open frames suggest a world outside; the share "about half" is [ours].)
- Cover one picture: does the row miss it? If not, take it out.
## Sources
- Lou Romano on colour scripts (Thunder Chunky), https://www.thunderchunky.co.uk/articles/pixar-colour-and-tent-poles-with-lou-romano/ : colour script serves continuity and inspiration (read)
- James Gurney, Eye tracking and composition 2, http://gurneyjourney.blogspot.com/2009/09/eye-tracking-and-composition-part-2.html : the eye goes to faces and story things, devices still help (read)
- Art of LOOP7 (Anime Hack, Japanese), https://anime.eiga.com/news/column/loop7/120853/ : unexplained light is not allowed, places told apart by shape (read)
- Lighting continuity across generated shots (Versely, a vendor), https://www.versely.studio/blog/lighting-continuity-across-separately-generated-shots : key side is rolled anew for each generated shot unless written (read)
- Cinematography of DISC (ProVideo Coalition), https://www.provideocoalition.com/finding-intimacy-in-the-cinematography-of-disc/ : light and lens change as trust grows (read)
- Smith, Lighting for Digital Film (SUNY Milne, CC BY), https://milneopentextbooks.org/lighting-for-digital-film/ : open and closed frames (ch. 4), ratio kept through the scene (6) (read)
