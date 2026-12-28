---
id: animator/camera-moves
roles: animator, director, effects
formats: anime, series, reel, song
steps: storyboard, make, edit
when: A still or drawn cut shall get a pan, push, slide or shake.
gist: Move the camera for one reason only, let it start or end at rest, and leave most cuts without a move.
words: camera, pan, zoom, push in, slide, parallax, multiplane, shake, follow, creeping, ken burns, slideshow, drift, dolly
see: animator/measure, animator/walk, animator/timing, animator/time-sheet, animator/layout, animator/satsuei, animator/spend-drawings
---
## Do
- State the reason: to show how large, to follow, to come closer because he understands, to find something, to leave.
- Pick the move after the reason: place shown by a pan, thought by a slow push, travel by a slide of near and far layers at different speeds, a hit by a shake of few frames.
- Ease in and out. Let the picture rest before and after a pan; the viewer must arrive.
- Depth: near layer fastest, sky almost still. Three layers do much: front object out of focus, figure, place.
- Speed of the ground under a walker: draw him walking in the size of that layer, take one step in pixels, divide by 12 (frames of a step). That is the slide in each frame. Each layer has its own size and so its own speed. Cycling is about five times walking speed.
- No walker: metres per frame = km/h / 86.4 (50 km/h: 58 cm). Table and scale: card measure.
- This number is only the start. In a calm walk the far layer is mostly right when slower than counted; in a chase, sky and distance may go faster.
- Make the strip wider than counted: a slide often wants to go faster at the end, and a picture cannot grow afterwards.
- In a fight a nearly still sky looks like a mistake: let it run, or stand quite still on purpose.
- A wide pan turns the head: start field and end field have each their own vanishing points, the stretch between is blended. One flat room drawn once looks pushed, not turned.
- Pan speed follows what must be read: slower for a room to be learned, fast for a surprise.
- A shake starts hard and dies away; it follows the hit by a moment and has no regular rhythm.
- A still object close to the lens makes a movement behind it stronger.
- Continue a move over a cut only when direction and speed agree.
## Avoid
- A slow push on every still. Viewers list the ever creeping camera as a mark of generated films.
- Long pans over a picture while a hard line must be understood; one famous 17 second pan was called impudent by a director.
- Any move while people talk (the owner's rule: the camera stands), unless a reason is felt.
- Zooming into a flat picture so far that brush and lines soften.
- Moves that reverse from cut to cut: in, out, in, out.
## Decide
- Still feels dead: first shorten, second add small life (steam, light, eyes), third a move.
- Two pushes in one scene: keep the one at the turn.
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
- Does the walker's standing foot stay with the ground?
- Do near and far move at different speeds?
- Is an edge of the picture seen, or a soft enlarged line?
## Sources
- Watanabe Hideo, paper on limited animation (J-STAGE, Japanese), https://www.jstage.jst.go.jp/article/jjas/17/1/17_25/_pdf : slides, multiplane, slow push keep a still alive; repeated tricks are ugly (read)
- Araki Tetsuro interview (fullfrontal), https://fullfrontal.moe/荒木哲郎/ : simple picture for hard words, the 17 s pan (read)
- Togetter, viewers on AI anime (Japanese, public comments, weak), https://togetter.com/li/2623782 : ever creeping camera as a mark (read)
- JAniCA perspective course, supplement to practical 3 (Japanese), https://www.janica.jp/course/perspective/ : slide per frame from the step, change by mood, spare width, sky in a fight, pan with two perspectives (read)
- Lutz, Animated Cartoons (1920), chapter VIII: near strip about twice as fast; a still thing in front strengthens motion (read)
- Izutsui, Satsuei course 3 (Anime Style, Japanese), https://animestyle.jp/2016/02/22/9799/ : camera notes on layout and sheet (read)
