---
id: arty/face-hands
roles: arty, picky, inky, toony
formats: all
steps: design, make, review
when: You check or repair eyes, nose, mouth, ears, hands or a turned head in a still.
gist: Check a face and a hand by form: lid over the iris, far half narrower, ears between brow and nose, fingers that taper and work in pairs.
words: anatomy, hands, fingers, eyes, stare, teeth, smile, ear, three quarter view, wrist, thumb, inpaint, wrong face, doll
see: arty/distinct-faces, arty/body-form, arty/tells, arty/character-sheet, arty/portrait-light, inky/faces-and-hair, toony/eyes
---
## Do
Eyes
- In a calm look the upper lid covers nearly a third of the iris. A full round iris is a stare: keep it for fright.
- The upper lid is thick and throws a shadow on the top of the iris. The lower one is thin and soft.
- The white of the eye is never pure white; it is shaded and round.
- The outer corner lies a little higher and farther back. Looking down, the upper lid moves, not the lower.
Nose and mouth
- Light from above: the underside of the nose is one joined shadow, not two black holes. The wall between the nostrils sits lower than the wings.
- Upper lip: two flat planes, mostly darker. Lower lip: rounder, lighter.
- A smile shows the upper teeth, the lower only in open laughter; small dark spaces stay at the corners. Teeth are one light shape, not a row of counted tiles.
Head
- Ears sit between the line of the brows and the line under the nose.
- Head bent forward: much crown, ears high, nose tip below the wings, corners of eyes and mouth curve up, lower face short. Tipped back: all reversed, and the undersides of jaw, nose and lip show. One part that does not follow gives a mask on a neck.
- Three quarters: the outer corner of the far eye is hidden, the near one is open and angular.
- Three-quarter view: the far half of the face is narrower than you think. Too broad is the usual fault.
- Left and right differ a little (brow, corner of the mouth). A little is life; slightly more is a deformity.
Hands and arms
- A wrist lies between arm and hand; an arm comes out of the back and chest, it is not hung on like a doll's.
- The thumb reaches about the middle joint of the forefinger. Fingers taper and lean toward the middle finger, the thumb hardly tapers; middle and ring finger like to move together.
- Wrist: nearly twice as broad as thick. Back of the hand flat, palm hollow. Seen from the back, the first joint of a finger is as long as the other two together; from inside the palm covers half of it and all three look equal.
- Hands have age, work and character as faces have: same hands on every sheet.
## Avoid
- Judging parts before the swing of the whole body.
- Counting only fingers: five right ones can still sit on no wrist.
- Even eyes, even brows, even teeth.
## Decide
- Wrong whole (tilt, swing, far half too broad): new picture.
- Wrong part in a good whole: inpaint that part, enlarged, with the form in words.
- Hand not saveable after two tries: other grip, or a thing or frame edge covers part of it.
## Example
Still of a boy at a window: pretty, but he stares. Zoom: both irises are full circles in pure white. Inpaint of the eyes: "relaxed upper lids covering the top third of the iris, soft lid shadow, whites slightly grey". Same boy, now he thinks.
## With our tools
`look.py zoom PICTURE --part x,y,w,h` on eyes, mouth, each ear, each hand; `media.py image mask` and `inpaint` for the part; `look.py same` afterwards against the master.
Drawn style: the model sheet of the style wins over these numbers; the order of lids, ears and wrist still helps.
## Checks
- Does the lid cover part of each iris?
- Is the white of the eye darker than the highlight?
- Is the far half of a turned face narrower?
- Ears level with brow and nose, seen from this height?
- Is there a wrist, and does the thumb end where it should?
## Sources
- Vanderpoel, The Human Figure (1911), https://archive.org/details/the-human-figure-by-john-h.-vanderpoel-1911-edition : eyes, nose, mouth, ear, head (I to V), arm, hand, whole figure (XIII, XIV, XVII) (read, plates not seen)
- Speed, The Practice and Science of Drawing (1913), https://www.gutenberg.org/ebooks/14264 : whole head before parts (XVII) (read)
- [ours] when to repair and when to start again
