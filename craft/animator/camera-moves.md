---
id: animator/camera-moves
roles: animator, director, effects
formats: anime, series, reel, song
steps: storyboard, make, edit
when: A still or drawn cut shall get a pan, push, slide or shake.
gist: Move the camera for one reason only, let it start or end at rest, and leave most cuts without a move.
words: camera, pan, zoom, push in, slide, parallax, multiplane, shake, follow, creeping, ken burns, slideshow, drift, dolly
see: animator/timing, animator/time-sheet, animator/layout, animator/satsuei, animator/spend-drawings
---
## Do
- State the reason: to show how large, to follow, to come closer because he understands, to find something, to leave.
- Pick the move after the reason: place shown by a pan, thought by a slow push, travel by a slide of near and far layers at different speeds, a hit by a shake of few frames.
- Ease in and out. Let the picture rest before and after a pan; the viewer must arrive.
- Depth: near layer fastest, sky almost still. Three layers do much: front object out of focus, figure, place.
- Pan speed follows what must be read: slower for a room to be learned, fast for a surprise.
- A shake starts hard and dies away; it follows the hit by a moment and has no regular rhythm.
- Continue a move over a cut only when direction and speed agree.
## Avoid
- A slow push on every still. Viewers list the ever creeping camera as a mark of generated films.
- Long pans over a picture while a hard line must be understood; one famous 17 second pan was called impudent by a director.
- Zooming into a flat picture so far that brush and lines soften.
- Moves that reverse from cut to cut: in, out, in, out.
## Decide
- Still feels dead: first shorten, second add small life (steam, light, eyes), third a move.
- Two pushes in one scene: keep the one at the turn.
- Fast talk: stand still.
- Place is important and cheap: one long multiplane move instead of four stills.
## Example
A letter is read, four cuts. Three stand still. In the third the shadow of a tree travels over the paper. Only when she reads the last line, the camera begins to go closer, and it has not arrived when we cut to the empty road, which stands still. One move, understood by everyone.
## With our tools
`move` in edit.json with stills and clips, `layers` with their own moves for depth; `media.py video shake` for impacts. `every` leaves a clip's move smooth but steps the whole of a `layers` cut. Default for a still without `move` is a push: write `"move": "still"` when you want rest.
MISSING: start and end times of a move inside a clip (rest, move, rest).
## Checks
- Can you say in five words why the camera moves here?
- Do more than a third of the cuts have a move? (then ask again; limit is [ours])
- Is there rest before or after the move?
- Do near and far move at different speeds?
- Is an edge of the picture seen, or a soft enlarged line?
## Sources
- Watanabe Hideo, paper on limited animation (J-STAGE, Japanese), https://www.jstage.jst.go.jp/article/jjas/17/1/17_25/_pdf : slides, multiplane, slow push keep a still alive; repeated tricks are ugly (read)
- Araki Tetsuro interview (fullfrontal), https://fullfrontal.moe/荒木哲郎/ : simple picture for hard words, the 17 s pan (read)
- Togetter, viewers on AI anime (Japanese, public comments, weak), https://togetter.com/li/2623782 : ever creeping camera as a mark (read)
- Izutsui, Satsuei course 3 (Anime Style, Japanese), https://animestyle.jp/2016/02/22/9799/ : camera notes on layout and sheet (read)
