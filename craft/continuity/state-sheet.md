---
id: continuity/state-sheet
roles: continuity, director, keeper, designer
formats: film, series, anime, manga, webtoon
steps: script, storyboard, make
when: You note how people, things and rooms are at the start and end of each shot
gist: Write state, not names: which hand, how full, how many buttons, since when; and only what a viewer can see change.
words: state, before after, props, costume, wound, hair, which hand, cup level, breakdown, record, continuity report, story day
see: continuity/records, continuity/wounds, continuity/story-days, continuity/order, continuity/light, continuity/series-state, continuity/action-match
---
## Why
"Grey coat" helps nobody; "grey coat, buttoned, wet to the shoulder" can be matched. A model invents what is not said, and differently each time.
## Do
Per scene, one sheet:
- STORY DAY and hour; what happened just before (rain, running, crying).
- PERSON: clothes and their condition; hair; wounds with their age; mood, pace, voice level.
- HANDS: what in which hand, turned how.
- THINGS THAT CHANGE, tied to a line of text: level in a glass, candle, food, ash, open or closed, on or off. Write the direction of change.
- ROOM: doors, curtains, lamps, chairs, and what lies where from the left.
- WHEN on which word things are taken, put down, sat upon.
- SOUND of the room: what runs all the time.
Into the prompt goes only what is in frame.
Over the whole film, one table first: scenes across, people down, in each cell the look and its state. An empty cell or a change without a cause shows at once.
Anime crews keep this table (香盤表) per episode: shot range, length, place, hour and LIGHT SOURCE, who, clothes, small things, content. It is made as soon as the storyboard is final, passed by the episode director, then given to all who draw, colour and composite.
## Avoid
- Things that burn, fill or melt without need. Each one is a clock you must keep right.
- Describing the plan after the anchor exists: describe the anchor.
## Decide
- Wounds, wet, dirt: `continuity/wounds`. Fix the steps beforehand.
- Each crew member may keep their own part; only this sheet knows all of it.
- Two sheets disagree: the passed picture wins; the script is changed, or the shot remade.
## Example
Sc 7, day 2, about 19:00, after rain. Lena: green coat open, left cuff torn since sc 5, hair wet at the front. Key in RIGHT hand until "never", then on the table, left of the bread. Lamp on, curtain half shut. Tap drips throughout.
## With our tools
`clothes`, `before`, `after` in the shot. `film.py lint` compares `after` with the next `before` letter by letter, neighbour by neighbour in file order, and only for keys that stand in both. So:
- one short key per thing (`key`, `lena_right_hand`), the same in all shots of the scene;
- copy the whole list into the next `before`, unseen things too; change only what this shot changes;
- what happens off screen: `"outside_the_frame"` in `after`;
- a wanted jump: name the key in `"handover"`.
`facts.jsonl` for what later episodes need; two states of one costume are two asset versions. Naming what is outside the frame draws it.
MISSING: a scene sheet that fills `before` from the neighbour's `after`; a warning when a key is dropped.
## Checks
- Does each held thing have a hand?
- Has every changing thing a level per shot?
- Is the first state of the scene explained by the scene before?
## Sources
- 日本動画協会, 制作進行のマニュアル (2020), https://aja.gr.jp/jigyou/ikusei: 香盤表 (read)
- US Army, SS0550 Filming Controlled Action (1988), https://archive.org/details/ss-0550-filming-controlled-action-edition-8: lesson 1, event 3, note on master shots: glass level, hand and height on the same line; a picture at each new setup (read)
- [Feuillette, Le métier de scripte (2004)](https://www.lesscriptesassocies.org/IMG/pdf/me_moire_le_me_tier_de_scripte.pdf), I.1.C breakdowns; III.1.B each department its part, the scripte the whole; mood (read)
- [Stanton, Crafting Theatrical Magic](https://pressbooks.cuny.edu/craftingtheatricalmagic/), ch. 7 Costume Paperwork, Makeup Plots: table of looks by scene (read: these parts)
- [Script supervisor template: the 4 forms](https://scriptsupervisor.com.br/blog/script-supervisor-template/): wardrobe with its state, props with hand and condition, action, screen direction, clock (read)
- [Lowerated, Continuity in film](https://www.lowerated.com/post/continuity-in-film): notes for a small scene; changing levels as fault; reduce what can go wrong (read)
- [Studio Hero, Film continuity report](https://thestudiohero.com/film-continuity-report/): list of details to record (read in part)
