---
id: matchy/screen-direction
roles: matchy, camy, toony, panely, cutty
formats: film, series, anime, manga, webtoon
steps: storyboard, edit, review
when: People leave and enter, travel or chase, or left and right seem to turn over
gist: Who leaves to the right comes in from the left; keep the direction of a journey until a turn is shown.
words: screen direction, enter exit, left right, travel, chase, flipped, wrong side, direction, walking, going back, mirrored
see: camy/line-and-eyelines, matchy/action-match, matchy/faults
---
## Why
The screen has no compass. The viewer builds one from sides and directions. If someone leaves to the right and enters from the right, they seem to have come back, and in one test the movement was remembered worse. When a person goes out on one side, the eye swings back over the screen by itself.
## Do
- Cut when the person is half out (eyes just over the edge: the common rule) or fully out (in the test the eye was quickest with this); let them come in at the opposite edge at the same pace, already partly or wholly in the picture. Sooner than expected is accepted, later is not.
- Note per shot: enters from, leaves to, looks to, travels to.
- Give each journey one direction, and the way home the other.
- Two parties who will meet move toward each other; pursuer and pursued move the same way.
- Show a turn in the picture, or pass through a view from straight ahead or behind.
- If both sides of a journey must be used, keep one landmark in both pictures: moving toward the same statue reads as the same way.
- One clean exit and entry reads as "somewhere near"; several in a row as a long way.
- Lay the plan of the place down: door left of the window as seen from the anchor. From the other side it is right, and that is no fault.
- Check fixed things as well: parting of the hair, scar, watch, buttons.
## Avoid
- Cutting while they are still wholly in the picture and showing them elsewhere: in the test by far the slowest for the eye.
- An empty picture held after the exit, when they should go straight on: it closes the scene. Good for a pause.
- Mirroring a clip to repair: scar, writing and hand change sides.
- Marking each crossing as fault; it may be shown or meant.
## Decide
- After a clear jump of time or place the direction may be new.
- Keep people on their side even if the background behind them must cheat: side on the screen counts more than the true room.
- Unsure whether it disturbs: ask someone after one viewing where the door is.
Repairs for a wrong direction, cheapest first:
| Repair | Works when |
|---|---|
| cutaway between, better two: listener, sign, wheel | it belongs to the place and was seen or expected before |
| view on the line: straight ahead or from behind | travel, walks |
| landmark in both views | a goal that everyone knows again |
| show the turn itself | the turn may be part of the story |
| new first picture from the right side | nothing else fits |

## Example
The postman walks right through three streets. The fourth clip has him walking left: he has given up? One view from behind between the third and fourth and he is only turning a corner.
## By format
- Manga: reading direction works like movement; follow panely's rules for the page.
- Reel: with few views, keep one direction throughout.
- Long journeys: as on a map, west is left.
## With our tools
`sides` plus `film.py lint` finds jumps between people inside one place. It does not know entries, exits and travel: write these into `before` and `after` and read them in a row.
MISSING: fields `enters`, `exits`, `travels` with a check over neighbouring shots.
## Checks
- Does each exit fit the next entry?
- Does each journey keep its direction, or show its turn?
- Are scar, watch and parting on the same body side everywhere?
## Sources
- US Army, SS0550 Filming Controlled Action (1988), https://archive.org/details/ss-0550-filming-controlled-action-edition-8: lesson 2, events 2 to 4: landmark, neutral view, two cutaways, what a cutaway needs, clean exits, map (read)
- [千ザキタツヤ, 映像ディレクションの作法 04 イマジナリーライン](https://note.com/eizou_sahou/n/n11941a6c1a10): the line in the direction of travel; frontal view or insert to cross; crossing on purpose (read)
- [Script supervisor template: the 4 forms](https://scriptsupervisor.com.br/blog/script-supervisor-template/): entries, exits and looks noted on the facing page (read)
- Smith, An Attentional Theory of Continuity Editing (2006), https://era.ed.ac.uk/handle/1842/1076: ch. 2.1.4, 4.1.2, 4.4, 5.3: the rule of half out, its test with a moving shape, exits remembered badly when the side is wrong, early and late (read)
- [Uhlin, Introduction to Film & TV](https://open.library.okstate.edu/introfilmtv/), Editing: pitcher and batter; a chase that turns into a meeting (read)
