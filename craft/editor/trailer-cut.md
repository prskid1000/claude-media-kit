---
id: editor/trailer-cut
roles: editor, director, producer
formats: film, series, anime, reel
steps: edit, release
when: The film is passed and you sit down to build its trailer or teaser as a file
gist: Pull lines and pictures into two lists, lay lines first as sounds, pictures second, one stop, title; then a stranger says what the question is.
words: cut trailer, teaser, promo, build trailer, trailer json, spoiler, preview, next episode, trailer steps, teaser.json
see: reels/trailer-structure, reels/trailer-timeline, reels/trailer-sound, reels/trailer-campaign, editor/order
---
## Why
What a trailer must be and where its parts stand is in the reels cards. This card is the bench: the files, the order of hands, the checks. A trailer is a new film made from old pieces; the film's order means nothing here.
## Do
1. Film passed and locked. Read `reels/trailer-structure`; write the ONE question. No question: a mood teaser with one picture and one sound.
2. Mark `"spoiler": true` in the shot files: the turn, the answer, the last third.
3. LIST A, lines: text, shot, second in the take, one word for what it does (asks, states, contradicts). LIST B, pictures: what we see without its scene (a hand lets go), size, movement, light.
4. Choose 3 to 4 lines for 30 s. Order them until they are a small story. Every line true to the film.
5. Lines as `sounds`, with holes between them; listen: does it already pull? If not, no picture will help.
6. Pictures over it. Rarely the speaker: show what the line is about, or what it hides. Between two lines one picture that answers.
7. Rise: shorter and nearer, about 1.6, 1.3, 1.0, 0.8 s. Then ONE stop: all sound out, one still face. Title. One last look.
8. Music last, parted at the stop. Film sounds as beat before drums.
9. Seams, stranger, verdict (below).
## Decide
- `series.py teaser <series> <episode>` writes `teaser.json`: picked shots without spoiler, in SHOT order, silent ones at most 2.5 s, talk up to 9 s, then the title on black. A quarry, not a trailer: reorder by hand.
- One scene is far stronger than the rest: play 20 s of it whole, title. Done.
- Colours jump, since shots come from everywhere: do not force one `match_to` on day and night; let dark and light alternate on purpose, one `look` with fine grain over all.
- 9:16 too: `film.py shape <project> 9:16 trailer`, then see each shot.
- All shots one second long, on a beat: done once for a famous thriller, as pure pulse without story. For us only with a strong song and strong pictures.
## Example
`trailer.json` beside `edit.json` (invented, shortened):
`{"size": "1344x768", "clips": [{"shot": "s02", "file": "takes/s02-v3.mp4", "from": 1.2, "to": 3.7, "db": -60}, {"card": "#000000", "seconds": 0.7}, {"shot": "s05", "file": "takes/s05-v1.mp4", "from": 0.8, "to": 3.0}, {"card": "#000000", "seconds": 3}], "sounds": [{"file": "sound/L4.flac", "at": 0.4, "text": "What are you hiding?"}], "titles": [{"kind": "title", "text": "The Key", "at": 5.6, "to": 8.2}], "captions": "plain", "close": 0.4}`
## With our tools
`cutting.py check <project> trailer`; `film.py cut <project> trailer`; `look.py seams <film>`: here a LISTEN at the stop is wanted, elsewhere it is a fault. `film.py verdict <project> trailer ...` by a fresh `critic` who has not seen the film; `film.py deliver <project> trailer`.
## Checks
- The stranger names the question, and cannot name the ending?
- Muted: understood? Without picture: does it pull?
- Is each picture in the film, and each promise kept there?
- No real name, brand or song that is not ours?
## Sources
- Roberts, The Editor's Guide to DaVinci Resolve 20, lesson 1 and 2: spoken lines as spine of a promo, pictures painted over, then music (read)
- [Uhlin, Introduction to Film & TV, part IV](https://open.library.okstate.edu/introfilmtv/): a trailer built of one-second shots (read)
- `reels/trailer-structure`, `reels/trailer-timeline`: theirs are the sources for shape and numbers
- `series.py`, `cutting.py`, `film.py` read on 28 Dec 2026; steps 3 to 9 as a bench order: [ours]
