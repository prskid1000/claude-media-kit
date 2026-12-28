---
id: animator/tells
roles: animator, critic, director, artist
formats: anime, series, reel
steps: make, review
when: You check whether a viewer could tell that this anime was made by an AI.
gist: Endless even motion gives us away before any wrong finger does: put in true stops, choices and one odd personal thing per cut.
words: tells, AI look, generated, uncanny, real or AI, giveaway, crawling background, swimming lines, hands, hair sway, too smooth, distinguish
see: animator/faults, animator/timing, animator/eyes, animator/camera-moves, artist/tells, effects/tells, director/tells
---
## Do
How a professional notices → what to do. Honest state at the end of each line.
- Nothing ever stands still, hair sways without wind, body floats → hold, move one part, name the wind. Avoidable.
- Background lines crawl behind a held figure → freeze the place, move only the figure layer. Partly: by cutting out and layering.
- Equal blinks, equal breaths → place them by thought. Avoidable.
- Camera always creeps → card camera-moves. Avoidable.
- Motion is evenly smooth, no wide gap in fast parts → key poses, breakdown, short burst, step chosen per cut. Partly.
- Line width and shade edges swim in turns → short turns, cut in the turn, held drawings. Not cured in long turns.
- Hands melt on a grip → grip in the first picture, crop, cutaway. Partly.
- Traits change: buttons, earring, parting → sheet, one master, compare each cut. Avoidable with work.
- No choice in drawing: each hair equally fine, nothing left out, nothing pushed → ask for large flat shapes, one point of detail, correct by hand edit. Partly.
- Crowd frozen, or all doing the same → loops with different lengths, someone leaves the frame. Avoidable by layers.
- Stock face and stock pose → a habit, an unhandsome moment, a gesture off the beat. Avoidable on the board.
- Every cut the same shape and length → card flow. Avoidable.
## Avoid
- Hiding tells under blur and grain first. They hide small faults, never empty staging.
- Fast cutting as the only cure. It helps, critics say so, but a whole film of it is tiring.
## Decide
- Tell seen in the first second by someone who does not know: refuse.
- Seen only when frames are stepped: note it, let it go if it is rare.
- Tell sits in a long H3 turn: take the held route.
## Example
Test for the critic [ours]: show the cut among cuts of the scene, once, with sound. Ask first "what happened?", then "which was made differently, and at what second?" Only then step through.
## With our tools
`media.py video apart F --what "man" --back <still of the place>` puts the moving figure on a place that is truly still (draw its contact shadow into that still); `anime.py` keeps all else still to the pixel; `look.py sheet` with dense frames in the turn; `look.py same` for traits.
MISSING: the same lock with the figure's shadow and touched things left moving.
MISSING: a measure of "share of frames without motion", so that endless motion is found by number.
## Checks
- Is there a stop of at least half a second in the cut or its neighbours? ([ours])
- Step through: does the wall behind him move?
- Does hair move without a cause?
- Are lines the same width before and after the turn?
- Can you name something in the cut only a person would have thought of?
## Sources
- Togetter, viewers on AI anime (Japanese, public comments, weak), https://togetter.com/li/2623782 : endless motion, hair, blinks, floating, camera; tiring to watch (read)
- Critique of AI animation (note, Japanese, one writer), https://note.com/koukoku_miruyo/n/n9ab04a2358ac : crawling places, fingers, changing traits, no exaggeration or omission; short clips help (read)
- Inoue Toshiyuki interview 3 (style.fm, Japanese), https://www.style.fm/log/01_talk/inoue03.html : human motion is not made by even in-betweens (read)
- Otsuka Masahiko, CEDEC talk (Denfaminicogamer, Japanese), https://news.denfaminicogamer.jp/kikakuthetower/231226b : normal anime is mostly held (read)
