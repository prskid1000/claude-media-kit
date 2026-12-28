---
id: animator/timing
roles: animator, director, editor
formats: anime, series, reel
steps: storyboard, make, edit
when: You decide how long drawings are held, and whether motion runs on ones, twos or threes.
gist: Rhythm comes from the change between a burst and a hold, not from one frame step laid over the whole film.
words: timing, holds, ones, twos, threes, on 2s, on 3s, koma, frame rate, limited animation, smooth, choppy, tame, tsume, spacing, sluggish
see: animator/walk, animator/loops, animator/weight, animator/time-sheet, animator/spend-drawings, animator/key-poses, animator/camera-moves, animator/tells
---
## Why
Film runs 24 frames a second. A drawing kept for 1, 2 or 3 frames is on ones, twos or threes. Steps are a choice for each movement. Threes are not automatically cheap: with a key drawing every third frame and no mechanical in-betweens they give dense, controlled acting. Twos are not automatically full.
## Do
- Start with the hold: which pose must be read, and for how long? Then place the burst that leads to it.
- Use the oldest saving trick on purpose: the cut opens with a quick move and then stands. Several such cuts seem lively with few drawings.
- Fast action: few drawings with wide gaps. A look, a lifted finger: close drawings, then a stop.
- Let parts arrive one after another: head, then shoulder, then sleeve and hair.
- Change the step inside a cut when speed changes: ones for the whip of an arm, threes for the talk after it.
- Give a joke or a shock a pause before it, not after it only.
- A new picture needs a rest at its start: the people stand a moment, the viewer finds his way, then somebody acts. In a scene that already runs, give this rest once, at the new place, not in each cut.
- When one has finished his gesture, wait before the other begins. Two people never act at the same time without a reason.
- Turn of a head from side view to front: one drawing between when quick, three when smooth. A gesture out and back needs only three drawings, used again on the way home.
- First picture of a new place: 2 to 3 s before anything important happens.
- Text in the picture stands as long as somebody needs to read it aloud.
## Avoid
- `every: 2` or `3` over all clips as a cure for the generated look. The evenness stays; it only stutters. This corrects the stress on cadence in research/anime.md.
- Slow continuous moves of whole bodies: they need most drawings and show each error.
- The same burst-and-hold in five cuts running. It becomes visible as a trick.
## Decide
- Emotion in the eyes: hold body, move eyes only.
- Comic hit: one fast drawing, long hold.
- Walk, water, crowd: a loop on twos or threes.
- Turn of the head with volume: real motion, shorter than you think, then hold.
## Example
She hears the door. Frames 1 to 14 hold. The eyes jump in 2 frames. 6 frames nothing. The head turns in four drawings on twos, hair arrives 4 frames later. Hold 40 frames, one blink. The motion fills less than a second of a three second cut. [ours, numbers are an example, not a norm]
## With our tools
`every` in edit.json steps the drawing of a clip while its `move` stays smooth. In a cut of `layers` the whole picture is stepped, moves included. A hold: use a still of the last frame as its own clip with `move: still`.
Mixed holds in one clip (tested): `anime.py cycle` with `--hold 1` to 3 and a picture written as often as it shall stand: `cycle A B B B B C C B --hold 3 --seconds 1` holds A 3 frames, B 12, C 6, B 3. Only the first picture may not come again; start with one that is needed once. `--seconds` = all entries x hold / 24, else the row starts again.
MISSING: a sheet with frame numbers instead of repeated names.
## Checks
- Does the cut have at least one true stop, with only a small part alive?
- Are fast and slow moves clearly different in speed?
- Do hair and cloth arrive after the body?
- Is the step chosen per cut, with a reason?
## Sources
- Inoue Toshiyuki interview 4 (style.fm, Japanese), http://www.style.fm/log/01_talk/inoue04.html : full threes, density and control; limited is not the same as threes (read)
- Inoue Toshiyuki interview 3 (style.fm, Japanese), https://www.style.fm/log/01_talk/inoue03.html : mechanical in-betweens cannot give human motion (read)
- Lutz, Animated Cartoons (1920), chapters III, VIII and X: still opening, pause between two actors, waiting as comedy, one drawing between for fast, three and more for slow, head turn, text read aloud; his film ran 16 frames a second with two frames a drawing, so 3 frames a drawing is his speed at 24 (read)
- Watanabe Hideo, paper on limited animation (J-STAGE, Japanese), https://www.jstage.jst.go.jp/article/jjas/17/1/17_25/_pdf : open with a move, then hold; slow moves cost most (read)
