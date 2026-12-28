---
id: animator/time-sheet
roles: animator, effects, editor, sound
formats: anime, series
steps: make, edit
when: You must write down exactly when each drawing, mouth and camera move happens.
gist: Write time before you make drawings: one row for each frame, one column for each layer, so holds and moves are choices.
words: time sheet, xsheet, exposure sheet, dope sheet, frames, 24 fps, columns, timing notes, sync, when does it happen, cel order
see: animator/timing, animator/talking, animator/satsuei, animator/camera-moves
---
## Why
The sheet is the contract between drawing, sound and compositing. Without it each worker guesses, and all things start at frame 1.
## Do
- Japanese sheets run at 24 frames a second; a common page holds 6 s, 144 frames, with a heavier line each 6 frames. Think in blocks of 6, a quarter second, when you plan.
- Columns: action note, voice, one column for each cel from back to front, camera.
- Fill in this order: 1 voice and hits of sound, 2 holds, 3 bursts, 4 blinks and looks, 5 late parts, hair and cloth, 6 camera, 7 light changes and fades.
- Write the hold as a long line, so the page shows at once whether the cut breathes.
- Let columns start at different rows. Camera starts after the action, or stops before it, never all together.
- Mark overlaps, fades and which layer passes in front of which, and where that changes.
- Give the camera a start field, end field, frames and easing.
- Count the drawings from the sheet before you make them; the number belongs to the check of the rough.
- When the edit changes a length, write the sheet anew: shorten a hold, never squeeze a movement.
- Add spare frames at both ends for the cut.
## Avoid
- "He turns and speaks" with no numbers.
- Moves that take exactly the length of the cut.
## Decide
- Page is full of changes: too much, take a column out.
- Page is one line: does light, sound or thought change? If not, the cut is too long.
## Example
Cut of 72 frames. Voice 13-50. Mouth 13-50, shut 28-33. Body A hold 1-24, turn 25-32 on twos, B hold to 72. Hair follows 29-38. Blink 52-56. Camera still 1-48, slow drift 49-72 that goes on in the next cut. Seven events, none at the same row as another. [ours]
## With our tools
- Keep the sheet as short lines in the shot's notes; times of a line from the recording (`film.py` line `at`).
- `anime.py talk` and `cycle` are your mouth and loop columns; `layers` in edit.json the cel order; `move` the camera.
- In the words for an H3 take, give the order: "for the first second only the eyes; then he turns quickly and stays". H3 follows order better than frame numbers. [ours, test it]
- One column as a clip today: write each picture as often as its hold asks in `anime.py cycle` (card timing); each column its own file under `layers`.
MISSING: a sheet file read by the kit: drawing, first frame, last frame, per layer, plus camera, rendered to a clip.
## Checks
- Do at least two things start at different times?
- Are there spare frames before and after?
- Does the camera's start or stop differ from the action's?
- Are the holds written, not just left over?
## Sources
- Izutsui, Satsuei course 3 (Anime Style, Japanese), https://animestyle.jp/2016/02/22/9799/ : what a sheet holds, 144 frames a page, line each 6 frames, cel order, fades, camera easing; needed before compositing (read)
- AJA, Production manual for TV anime (Japanese, 2020), chapter 5: sheet handed in with the rough keys, drawings counted from it, sheet rewritten after the cut (read)
- Billy Mpetha, Character animation notes (Gobelins workshop), https://billympetha.co.uk/animator-articles/character-animation-notes : small thumbnails with frame timing before drawing (read)
