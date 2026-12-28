---
id: animator/talking
roles: animator, sound, editor, director
formats: anime, series, reel
steps: make, edit
when: A drawn character has a line to say.
gist: Body held, three mouth drawings, sheet made from the recorded voice; and for a good part of the line show something other than the mouth.
words: talk, dialogue, lip sync, mouth, kuchipaku, flaps, speaking, mouth out of sync, talking head, line, lips
see: animator/eyes, animator/acting, animator/timing, animator/time-sheet, animator/spend-drawings
---
## Do
- Voice first. Cut the picture to the voice, or let the director move the voice on the picture; never stretch either blindly.
- Normal talking cut: one held body, mouth shut, half open, open. Viewers know and accept this.
- Sheet from the sound: shut before the first word, in each pause and on m, b, p; open wide on the stressed vowel; no change on every syllable.
- Mouth shape follows the feeling: a shouted mouth pulls cheeks and jaw, a mumble hardly opens. Draw three mouths for each mood, not one set for the film.
- Let head or hand change pose once in the line, at the turn of its meaning, in a quick move. Then hold again.
- Cut away in the line: listener, hands, thing spoken of. The voice goes on.
- The face is ready before the first word: look and hand start the thought, the voice confirms it.
- Let the face live before and after the words: half a second more is acting time. [ours]
## Avoid
- Speaker, cut, speaker, cut, each exactly as long as the line.
- Whole face made anew by a video model for a plain talking cut: jaw, hair and line width swim.
- Mouth going on after the voice stopped.
- Big smile between two sad sentences because the shut mouth drawing smiles.
## Decide
- Line longer than two sentences: at least one picture without the speaker.
- Strong feeling with body: real motion for that one cut, the rest drawn mouths.
- Mouth drawing impossible (profile, beard, distance): turn her, go wide or over the shoulder.
## Example
"I called you. Twice." Cut 1 her profile, "I called you", body still. Pause on his hand that turns the phone face down. "Twice", outside the picture. Cut 2 her, mouth already shut. Two mouth sheets are saved and the word "twice" hits him, not her.
## With our tools
`anime.py talk` with the face and inpainted mouth pictures and the recording; it is the normal studio way, not a makeshift (correction to research/anime.md). Put body move and cutaway in edit.json. Sound across the cut: `early`, `late`.
## Checks
- Mouth shut in all pauses and on m, b, p?
- Does only the mouth area change while the body holds? (hair and collar must be still)
- Is the listener or a thing seen in each longer speech?
- Does the shut mouth fit the mood?
- Is something said also understood when the picture is not the speaker?
## Sources
- Otsuka Masahiko, CEDEC talk (Denfaminicogamer, Japanese), https://news.denfaminicogamer.jp/kikakuthetower/231226b : talking cut is one held drawing plus three mouths; director adjusts voice timing (read)
- Watanabe Hideo, paper on limited animation (J-STAGE, Japanese), https://www.jstage.jst.go.jp/article/jjas/17/1/17_25/_pdf : body held, line over the listener (read)
- Delaumosne, The Delsarte System, Part Second, Gesture: gesture before speech (read)
- tarepan, speaker cuts and off-voice cuts (Japanese blog), https://tarepan.hatenablog.com/entry/2024/12/16/140730 : speaker-only cutting ties rhythm to line length (read)
