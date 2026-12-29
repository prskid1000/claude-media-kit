---
id: camy/action-scene
roles: camy, toony, cutty, soundy
formats: film, series, anime, reel
steps: storyboard, make, edit
when: A fight, chase, fall, accident or any strong physical burst
gist: Pause, burst, pause: one clear movement per view, built from parts, with a short stillness before and after each blow.
words: action, fight, chase, punch, kick, fall, accident, stunt, hit, impact, martial arts, violence, slow motion
see: camy/motion, cutty/speed-change, camy/one-action, camy/tempo, camy/tells, cutty/match-on-action, soundy/foley
---
## Why
More cuts and a shaking camera do not make force. Hong Kong's action film makers got it from clear, single movements set between tiny rests, each view made for one movement. This also suits a video model, which fails when bodies touch in one long view.
## Do
- Decide first what the fight changes and its one FEELING (clumsy, icy, desperate). One decision falls inside it.
- Break it into parts: who sees the danger; start of the move; the hit; the effect; the face. Each part a view of its own; no angle twice.
- One movement, one path, readable in half a second against a plain ground.
- Rests: about 1/8 to 1/2 s of stillness around a blow. The rest makes the burst look fast.
- The blow is the shortest view, its effect nearly twice as long (measured: 7 frames, then 12). The side that wins gets shorter views than the side that loses.
- Carry direction: out at the right, in from the left. Cut during the movement.
- Use the place and what lies there until each thing is used up. The weaker one loses first; then a thing or an idea turns it.
- WAITING can be the scene: armed people hold their posts, only the pattern of places changes, one glance starts it.
- End on one clear picture of the result.
## Avoid
- The same even speed all through; people fast in one view and slow in the next.
- Close, shaking pieces without a view that says who is where.
- Slow motion as decoration (cutty/speed-change). A thing that must be understood, seen for only about a second: a pane of glass the head goes through is noticed only as a crash.
## Decide
- Contact looks false: cut on it; show the start, then the effect, with the sound between. Or leave out the leap, or hide the hit behind a post (camy/motion).
- Real pain or shame matters, not skill: far away, half hidden, or only heard.
- Chase: same speed and direction until something stops it. Straight toward the lens looks slow, across the picture fast.
## Example
Bus stop, a thief. 1 his hand stops above the bag (rest). 2 the pull, across the picture, 0.4 s. 3 she is turned round by the strap, 0.8 s. 4 the strap holds; both stand still, looking (rest). 5 he runs, out right. 6 her hand, red from the strap; she has not let go.
## Flow
A worked clash, about 4 s:
| # | View | s |
|---|---|---|
| 1 | A's eyes find B; still | 0.8 |
| 2 | A's foot pushes off, to the right | 0.4 |
| 3 | B's foot pushes off, to the left, same size | 0.4 |
| 4 | both in the air, wide: the only map | 0.3 |
| 5 | A's hit, no contact seen; sound | 0.2 |
| 6 | B thrown back into the shelf | 0.5 |
| 7 | B on the floor, jars still rolling | 0.6 |
| 8 | A stands, one small gesture; silence | 1.0 |
The loser's fall gets two views, the winner's landing none (view order after a film scene; seconds are ours).
Many views in short time (18 in 24 s) stay clear when: one person has a colour of their own, key things are alone in a close view, no camera place comes twice, no more room is shown than needed, and each step ends in a rest of 1/8 s. Keep the full view of the result for the end: it is the joke or the shock.
Cheap set piece: small place, one rule (whoever makes a noise is lost), dark, a few things on a table; form instead of size.
## With our tools
- Order 4 s for a part and cut 0.3 to 1 s out of it. `cuts` inside a take need at least 1 s each, so fast parts are separate takes, joined in edit.json.
- Exact movement: `media.py video make --guide`. Impact, breath and cloth near and dry; silence between [ours].
## Checks
- Can someone tell afterwards who did what to whom?
- Is there a rest around each blow? Is the effect longer than the blow?
- Did the fight change something in the story?
## Sources
- [Bordwell, Planet Hong Kong, 2nd ed. (2011)](https://www.davidbordwell.net/books/planethongkong.php): ch. 8 Motion Emotion: pause and burst with measured rests, views made for one movement, building from parts, feeling of a fight, result shown, the mid-air clash; essays on fight directors (weaker one first, things used up) and on a crime director: small set pieces, men who wait (read)
- [US Army SS0550, Filming Controlled Action (1988)](https://archive.org/details/ss-0550-filming-controlled-action-edition-8): both lessons: direction, exits and entries, speed across and toward the lens (read)
- [Milne, Motion Picture Directing (1922)](https://archive.org/details/motionpicturedir00miln): ch. 13: a chase must keep one speed (read)
