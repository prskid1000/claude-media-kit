---
id: director/line-and-eyelines
roles: director, continuity, animator, editor
formats: film, series, anime, manga, webtoon, reel
steps: storyboard, make, review
when: You place the camera for two or more people, or they seem to look past each other
gist: Keep the camera on one side of the line between people, and give every look a target with direction and height.
words: 180 degree, axis, line, eyeline, looking wrong way, screen direction, jump over the line, gaze, left right, imaginary line, reverse
see: director/blocking, continuity/screen-direction, director/reaction
---
## Why
Left and right are how the viewer remembers who is where. A flipped side makes two people face the same way and the room turns.
## Do
- Two people: the line joins them. One person: it runs along the nose or the direction of travel.
- Write per view: A looks right, B looks left; and HEIGHT: standing to sitting looks down, the answer looks up.
- Name the target, not only the side: his eyes, the ring, the door behind him.
- Closer views: the face stands about 45 degrees to the camera; the closer the view, the nearer to the lens the look, same side [ours: nearer to the lens].
- Leave room in front of the face, on the side of the look.
- Travel: out at the right means in from the left, as long as the way goes on.
- A person who changes place must be SEEN going, best in a wide view; draw a new line from the new places. Skipped, the next view looks like a mistake.
- Two who travel toward each other keep their opposite sides in every view: we wait for the meeting.
- Three people: keep the main pair's line; re-anchor with a wide view when the pair changes [ours].
## Avoid
- Treating the line as law, so that all angles become dull.
- Mirroring a clip as repair: writing, clothes, hands and doors flip too.
## Decide
To cross without confusion: let the camera or a person cross INSIDE a shot; or put a view on the line itself (straight on, or from behind); or inserts between, two or more, one alone is weak; or a wide view with one landmark that both sides show. To cross for effect: at a turn, a break, a shock, and only once.
## Example
He sits, she stands with the keys. Hers: looks down to frame left. His: looks up to frame right. She sits down in a shot that shows both; from now on both looks are level.
## With our tools
- `sides` in each shot with two people; `cross` with the reason; `film.py lint` finds a jump.
- `sides` does not hold the direction of a look or its height: write both into `action` and ask for them in a must-question.
- A look into the lens is the model's habit: write "past the camera, to frame left".
MISSING: `looks` (target, left or right, up or down) as a field with a lint rule.
## Checks
- Do facing singles look in opposite directions?
- Does the height of each look fit who sits and who stands?
- Is each jump over the line shown or meant?
## Sources
- [US Army SS0550, Filming Controlled Action (1988)](https://archive.org/details/ss-0550-filming-controlled-action-edition-8): lesson 2: ways to change direction: show the turn, a view on the line, two or more cutaways, a landmark in both views; opposite movers (read)
- [US Army SS0547, Field Television Production (1986)](https://archive.org/details/ss-0547-field-television-production-edition-6): lesson 3: room for the look, face about 45 degrees to the camera (read)
- [Livingstone, No-Nonsense Filmmaking (LMU, 2025)](https://lmu.pressbooks.pub/filmmaking/): Screen Direction: three ways over the line (read)
- [千ザキタツヤ, 映像ディレクションの作法 04 イマジナリーライン](https://note.com/eizou_sahou/n/n11941a6c1a10): the line for pairs and single persons, ways to cross, crossing as accent (read)
- [ナイトてんしょん, ショートドラマの目線合わせ](https://nightension.com/shortdramalab/blog177/): target, height and reason of a look; mirror repair and its dangers (read)
- Roberts, The Editor's Guide to DaVinci Resolve 20, lesson 3: a change of place must be seen (read by the editor)
