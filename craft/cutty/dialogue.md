---
id: cutty/dialogue
roles: cutty, camy, soundy
formats: film, series, anime
steps: edit
when: You cut a conversation, or it feels like table tennis
gist: Cut to who is changed by the words, not to who says them; keep the closest view for the turn.
words: dialogue scene, conversation, ping-pong, reaction, listener, talking heads, overlap, speaker, two people, pause, table tennis
see: camy/reaction, cutty/sound-over-cut, cutty/cut-point, cutty/takes, cutty/rhythm, soundy/dialogue-editing
---
## Why
Words come through the ear in any case. The picture is free for what the words do. A cut per line is regular, and what is regular is soon not felt.
## Do
1. VOICES FIRST, picture ignored: best reading of each line. To begin, join in the MIDDLE of the silence between two lines: that keeps the players' own timing. Then shorten, lengthen, overlap until it is a talk. Now the sound stands; only picture cuts move over it.
2. Mark the turn. Choose its view first.
3. For each line: speaker, listener or both? Say why.
4. Stay on one face for several lines at least once.
5. L over the end of a line onto the listener; J back when the answer begins. A frequent pattern, not a rule for each cut.
6. ROLL each picture cut, often only a few frames. Later: we stay on the one who has just finished, and see what saying it did to them. Earlier: we see the next one take it in and get ready. Good places: a turn of the head, the loaded word. Hands or gaze do not fit there: roll to another frame.
7. Give the last two words to the person who will answer.
8. Sizes grow with the pressure; same size both sides, until one wins. A clash or a new state: back to the shared view.
9. Play it. Each cut you feel without a reason goes.
## Avoid
- Cutting away from the one line whose delivery is the event.
- Reactions taken from a place with another mood: the eyes give it away.
- One short single for each line: gestures are cut off and nobody shares a room. One view of both may do the work of three.
- Somebody in another chair after the cut: show the move.
## Decide
- Weak speaker take, good voice: play it over the listener or hands.
- Fast quarrel: straight cuts and overlaps of voice; one sudden silence.
- Two-shot in which both are good: no cuts. A shared view keeps us outside, singles bring us in: choose by whom we should feel with.
- Every cut straight, sound and picture together: stiff; use it when they are strangers or enemies.
- Longer answer time: more of the listener before the word. Early to the listener quickens, late weighs the answer.
- Whose scene? The face we keep before AND after the lines. Same sound, other faces: another story.
- A pause for music: make the piece first, then open the gap to its length; fill it with listening faces and room sound.
## Example
A: "You could have called." B silent. A: "Mum asked for you." Cut plan: B from the first line, through the silence, through the second; to A only after it, and A is no longer looking at B.
## With our tools
- Lines lie as separate files in `sounds` with `text`; pictures of either person can then go under them. `db` of the take low when its voice is laid over.
- Lips: any shot in which a mouth is seen keeps its own timing; move only lines heard off screen. Measure each speaking take at two places (`look.py face --voice`): before an open "aa" the lips ran 2 to 3.5 frames early; shift the picture there. The mouth may go on after the line: cut at its end. In a two-shot both mouths bind: change the gap by cutting away.
- A roll by hand, 0.4 s later: `to` +0.4; next clip `from` +0.4 and `early` +0.4. Earlier: `to` -0.4 and `late` +0.4; next `from` -0.4 (no word may lie in that new piece). Film length and voices stay. Then `cutting.py check`; after the cut `look.py seams`, and hear each cut.
- Pauses come from the edit, not from the voice maker: place each line by `at`.
## Checks
- Does the picture leave the speaker during at least one important line?
- Is there no run of more than three "one line, one face" cuts? [ours]
- Is the closest view at the turn?
- Listened to without picture: is it a talk?
## Sources
- [Movie Making Manual, Scene Editing](https://en.wikibooks.org/wiki/Movie_Making_Manual): voices first, middle of the silence, lock, roll, whose scene, pause for music; tennis (read)
- Roberts, The Editor's Guide to DaVinci Resolve 20, lesson 3: rolling to a turn or a loaded word, more or less time before an answer, change of place (read)
- [Gardner, Close-Ups, ch. 10 and 12](https://ohiostate.pressbooks.pub/introfilm/): singles against the two-shot, stiffness of straight cuts (read)
- [Sharman, Moving Pictures, ch. 6](https://uark.pressbooks.pub/movingpictures/): sizes over a cafe scene, back to the wide at the clash (read)
- [Bordwell, Christopher Nolan, ch. 1](https://www.davidbordwell.net/books/nolan.php): singles beside one staged shot (read)
- [FlashBoards, How to edit a dialogue scene](https://flashboards.yaroflasher.com/learn/editing/editing-dialogue-scenes/): the choice of face, steps, where to cut, build-up of sizes (read)
- [Art of the Cut, Lee Percy ACE](https://www.provideocoalition.com/AOTC-PERCY-TMBU/): overlap of the last words over the next speaker; cut away for a reaction that lands (read in part)
- [Pacing House, J cut and L cut](https://pacinghouse.com/guides/j-cut-and-l-cut/): L out, J back; stay for the punchline; not at every cut (read)
