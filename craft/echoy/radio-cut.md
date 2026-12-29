---
id: echoy/radio-cut
roles: echoy, soundy, camy, cutty, picky
formats: film, series, anime, reel
steps: storyboard, sound, review
when: A scene has lines and no picture of it may be made yet, or a talk sounds like people reading in turns
gist: Make the whole scene as a radio play first, with quick answers, overlaps, breath and room; the picture is cut to it, never the other way round.
words: radio cut, radio play, voices first, answers, overlap, interruption, gap between lines, quiz talk, table tennis, reading in turns, pause, animatic sound, tempo of talk
see: echoy/order, soundy/dialogue-editing, soundy/line-reading, soundy/voice-performance, soundy/room-tone-and-ambience, soundy/perspective-and-space, camy/long-talk, cutty/dialogue
---
## Why
We made each line alone and gave it a shot of its own, so the length of the picture decided when people answer. Measured: in a real two-person office scene the other answers after 0.12 s (middle of 9 changes, longest 0.34), and speech fills 79 % of the time. In ours the middle wait was 2.15 s, 41 % was speech, and nobody ever spoke into another's line in 17 joins. The argument died there, before any picture.
## Do
1. All lines of the scene in one sound file, in order, no pictures open.
2. For each change of speaker write which kind it is: QUICK (he had it ready), LATE (hurt, hiding, thinking: name which), OVER (breaks in), OFF (from the next room, over the shoulder).
3. Quick is the rule: start near 0.1 to 0.35 s. A wait above 0.6 s needs its reason in the script [not tried as a limit].
4. At least two lines a talk scene that run into another or come from off the picture [not tried as a limit]. Cover only the words that matter least.
5. Broken-off lines: record them longer than needed and cut on the next voice. Three dots in the text make no pause; order the pause.
6. Breath before a line where the body needs it, from several recordings. If the plot hangs on a breath, it is in every line it belongs to, each time another one, airy and not dull.
7. A place for each voice before anything else is judged: same room, through the pane, small speaker, phone in a car. Dry copy kept, treated copy laid, changed at the point where the listener changes.
8. Under it the bed and the steps, cloth and hands that the listener would miss.
9. Look at all lines beside each other: height, end of the tune, pace, level. Four of nine lines that fall in the same way are heard as one line four times. The key line is never the quietest one of its scene.
10. Close the eyes for the whole length: the owner, or a stranger. Then `grade.py ask radio:<scene>`.
## Avoid
- Repairing a dull talk with a bed, music or a view.
- Waits everywhere because the pauses "feel cinematic": twelve pauses are none.
- Sending the picture team single files; they get the one file with its times.
## Decide
- Works with closed eyes: length and order are fixed, stills may begin.
- Words right, talk dead: change waits first, then readings, then the scene.
- A line must change for the picture: change it in the radio cut, pass it again.
## Example
"Where is the ticket?" / "What ticket." comes 0.1 s after it, too quick. "The one you" / "I sold it." cuts off "bought". 1.8 s: LATE, she counts the money in her head. Off, from the stair: "Is he gone?" Three waits, three reasons.
## With our tools
Times of the words: `words.py times`. Lay lines with `at` in `sounds` of edit.json over a plain card, or `media.py audio place`; `film.py animatic` afterwards. Spaces: `media.py audio through`. Two voices: `audio clear`.
MISSING: gaps between speakers as a table; a picture of the tune of all lines.
## Checks
- Has every wait over 0.6 s a written reason?
- Does somebody get interrupted?
- Do two people in one room sound as if in one room?
- Would you go on listening without a picture?
## Sources
- [ours] measured on 29 December 2026: our film scene of 94 s against the office scene of the Pioneer One pilot (986 to 1050 s); word times are right to about 0.1 s, and the real scene is English, so a guide for tempo only
- [Interview with sound director Masafumi Mima, Japan Foundation, Japanese](https://www.jff.jpf.go.jp/article/masafumimima/) (read): the acting has to carry before other sounds are added
- [Dialogue Editing for Motion Pictures, John Purcell, free preview](https://api.pageplace.de/preview/DT0400.9781135040604_A23796517/preview-9781135040604_A23796517.pdf) (read for `soundy/dialogue-editing`): lines made apart must sound like one talk in one place
