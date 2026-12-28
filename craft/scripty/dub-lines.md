---
id: scripty/dub-lines
roles: scripty, soundy, picky
formats: film, series, anime, reel
steps: script, sound
when: lines of a finished cut are translated for another voice or for captions
gist: Translate what the line does, to the length of the old one; write three versions, read them against the clock, and keep the turn, the address and the joke.
words: dub, dubbing, translate, translation, subtitles, captions, language version, lip sync, length, syllables, Hindi, Bengali, English, Japanese
see: scripty/hindi-dialogue, scripty/bengali-dialogue, scripty/dialogue, soundy/line-reading, rechy/language
---
## Do
1. Watch the cut. For each line note: seconds it has, face close or not, **what it does** (refuses, teases, begs), and the word that lands on a look or a gesture.
2. Make the address table first: who says तू, तुम, आप / তুই, তুমি, আপনি to whom, and where it changes. English has none: show the change by name, title or tone.
3. Write three versions: near, short, free. Say each aloud with the picture. Take the one that acts right, not the nearest.
4. Too long: drop what the picture shows, then names, then politeness. Never the turn.
5. Too short: slower voice, a breath, a small word (`तो`, `না`, "well"). No new facts.
6. Close face: open the line and end it with the mouth. Lips that close (p, b, m) on a visible one, if it costs nothing.
7. Back, hands, wide view: use the freedom, put the better sentence there.
8. Songs, wordplay, proverbs: find what does the same job in the new language. Mark them for the owner.
9. Names, places, food stay. A thing nobody knows is explained by the reaction, not by an added clause.
10. Translate it back, literally, beside each line, so that the owner can judge.

**Captions are not the dub**
Same act, fewer words. 17 letters a second is the reading speed the kit counts with. Two lines at most. Leave out "yes", names, repeated words that the ear gets anyway. A joke must not be read before it is said.

## Avoid
- Word by word. Clean textbook speech for a street voice.
- Everybody speaking the same Hindi.
- Swearing or tenderness made stronger or milder in passing.
- One translator's pass, unread by a second.

## Decide
- Which first: the language the story lives in is recorded first; the pictures' lips are made to it. Others follow.
- Line will not fit after three versions: change the cut (a longer listener shot) for that language rather than speed the voice.
- Important close-up: new lips (step below), or play the line on the listener.

## Example
English, 1.6 s, close, she holds out his cap: "You forgot this." Act: wants him to stay.
Near: "तुम यह भूल गए थे।" (stiff, 2 s) Short: "टोपी।" Free: "टोपी तो लेते जाओ।" (take at least the cap) Taken: the free one, played softly; `तो` holds him a moment. Spoken it is a little long: the cap comes up half a second earlier.
Bengali: "টুপিটা নিয়ে যাও।" Back: "Take the cap along."

## With our tools
- `lines/<language>.json`: `{"L1": "..."}`, one text for each line id. `film.py subs <project> hi` writes the captions and says which are too long to read.
- `film.py dub <project> hi` lets the same voices speak. A line up to 15% too long is spoken faster; more is refused: rewrite it, remove the named recording and call again.
- The dub turns off the old sound of the talking shots: lay room and hand sounds under it.
- The lips still speak the first language. Look at the close shots; `media.py video edit <take> --say <recording>` makes new lips for one.
- Only the feeling marks the voice knows go in brackets; others are refused.

## Checks
- Does each line do what the old one did, said to the same person?
- Did the clock, not the word count, pass it?
- Has a second reader with that mother tongue heard it? If not: "not checked by a native ear".
- Does any line sound faster than its neighbours?

## Sources
- Kit behaviour: `film.py` help and code, 28 Dec 2026
- IGNOU, BHDS-185 Television Writing (Hindi), https://egyankosh.ac.in/handle/123456789/107966, unit 14: speech by class, broken lines (read)
- Method, order and examples: [ours]; no dubbing writer has been read
