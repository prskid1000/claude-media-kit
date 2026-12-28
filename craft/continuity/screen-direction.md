---
id: continuity/screen-direction
roles: continuity, director, animator, mangaka, editor
formats: film, series, anime, manga, webtoon
steps: storyboard, edit, review
when: People leave and enter, travel or chase, or left and right seem to turn over
gist: Who leaves to the right comes in from the left; keep the direction of a journey until a turn is shown.
words: screen direction, enter exit, left right, travel, chase, flipped, wrong side, direction, walking, going back, mirrored
see: director/line-and-eyelines, continuity/action-match, continuity/faults
---
## Why
The screen has no compass. The viewer builds one from sides and directions. If someone leaves to the right and enters from the right, they seem to have come back, and such films are remembered worse. When a person goes out on one side, the eye jumps to the other side before the new picture is there.
## Do
- Let the person leave the picture fully, then cut; let them come in at the opposite edge at the same pace. A little early is accepted, too late is not.
- Note per shot: enters from, leaves to, looks to, travels to.
- Give each journey one direction, and the way home the other.
- Two parties who will meet move toward each other; pursuer and pursued move the same way.
- Show a turn in the picture, or pass through a view from straight ahead or behind.
- If both sides of a journey must be used, keep one landmark in both pictures: moving toward the same statue reads as the same way.
- One clean exit and entry reads as "somewhere near"; several in a row as a long way.
- Lay the plan of the place down: door left of the window as seen from the anchor. From the other side it is right, and that is no fault.
- Check fixed things as well: parting of the hair, scar, watch, buttons.
## Avoid
- Half a body still in the picture at the cut, when they enter next: the eye is not yet free.
- Mirroring a clip to repair: scar, writing and hand change sides.
- Marking each crossing as fault; it may be shown or meant.
## Decide
- After a clear jump of time or place the direction may be new.
- Keep people on their side even if the background behind them must cheat: side on the screen counts more than the true room.
- Unsure whether it disturbs: ask someone after one viewing where the door is.
## Example
The postman walks right through three streets. The fourth clip has him walking left: he has given up? One view from behind between the third and fourth and he is only turning a corner.
## By format
- Manga: reading direction works like movement; follow the mangaka's rules for the page.
- Reel: with few views, keep one direction throughout.
## With our tools
`sides` plus `film.py lint` finds jumps between people inside one place. It does not know entries, exits and travel: write these into `before` and `after` and read them in a row.
MISSING: fields `enters`, `exits`, `travels` with a check over neighbouring shots (planned in `research/film.md` 2.1).
## Checks
- Does each exit fit the next entry?
- Does each journey keep its direction, or show its turn?
- Are scar, watch and parting on the same body side everywhere?
## Sources
- US Army, SS0550 Filming Controlled Action (1988), https://archive.org/details/ss-0550-filming-controlled-action-edition-8: lesson 2, events 2 and 4: landmark, neutral view, clean exits, line of travel (read)
- [千ザキタツヤ, 映像ディレクションの作法 04 イマジナリーライン](https://note.com/eizou_sahou/n/n11941a6c1a10): the line in the direction of travel; frontal view or insert to cross; crossing on purpose (read)
- [Script supervisor template: the 4 forms](https://scriptsupervisor.com.br/blog/script-supervisor-template/): entries, exits and looks noted on the facing page (read)
- Smith, An Attentional Theory of Continuity Editing (2006), https://era.ed.ac.uk/handle/1842/1076: ch. 2.1.4, 5.3, 7.2: exit and entrance test, cheating the room, early and late (read)
- [Uhlin, Introduction to Film & TV](https://open.library.okstate.edu/introfilmtv/), Editing: pitcher and batter; a chase that turns into a meeting (read)
