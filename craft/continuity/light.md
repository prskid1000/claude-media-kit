---
id: continuity/light
roles: continuity, director, editor, effects
formats: film, series, anime
steps: design, storyboard, make, review
when: Time of day, weather, light source or room sound differ between shots of one scene
gist: One scene has one hour, one weather, named light sources and one room sound; change them only in story time.
words: light continuity, time of day, weather, sun direction, shadows, lamp, day night, window, rain, light jumps, ambience
see: editor/colour-match, continuity/story-days, continuity/state-sheet, continuity/flow
---
## Why
A jump from sun to cloud says "later". Real crews meet it because the sun moves; we meet it because each clip draws its own sun.
## Do
- Per scene: hour, sky, main source and where it stands in the plan, second source, what is dark.
- For each view say from which SCREEN side the light comes: it turns when the camera turns. Window left in one single is right in the reverse.
- Hardness: sharp shadows or soft ones. Grading cannot change that.
- What is on or off: lamps, screens, headlights.
- Rain, wind, snow: same strength; wet people stay wet.
- Anime crews go through the whole board before colouring and fix five things for every shot: place, hour, season, weather, angle of the light. Do the same.
- Room sound: same list. A clock heard once ticks through the whole scene.
- Long scenes: let light move a little, in one direction.
## Avoid
- Mood words in single shots ("golden", "moody"): they bring another hour.
- Demanding the same picture brightness: a face to the window is brighter than a back to it.
## Decide
- Colour or brightness only: editor. Direction or hardness: new take, or never neighbours.
- A change in the story (lamp goes out): show the moment.
## Example
Workshop, 17:00, low sun by the west window, dust; bulb above the bench. View to the bench: sun from the left. Reverse to the door: sun from the right, face darker, door bright. "Sun from the left" in both would be the fault.
## With our tools
Same light sentence in `look` for all shots of the place, plus the screen side in `camera`. A place picture for each camera side, made from one another. `look.py board` with all first pictures of the scene before clips are made.
MISSING: `light` per scene (hour, source, plan position) that gives each view its own side.
## Checks
- Has each shot its hour, weather and light side in writing?
- Do shadows agree with the plan in each view?
- Is every lamp in the same state?
- Does the room sound have the same parts throughout?
## Sources
- 日本動画協会, 制作進行のマニュアル (2020), https://aja.gr.jp/jigyou/ikusei: colouring meeting (read)
- [Lowerated, Continuity in film](https://www.lowerated.com/post/continuity-in-film): light and time of day as a kind of continuity; sunny wide, dull close view (read)
- [Pushing Pixels, interview with colourist Norman Nisbet](https://www.pushing-pixels.org/2017/04/09/the-art-and-craft-of-color-grading-interview-with-norman-nisbet.html): sun and cloud matched into one sequence; changing hardness makes it difficult (read in part)
- [Script supervisor template: the 4 forms](https://scriptsupervisor.com.br/blog/script-supervisor-template/): clock, watch and light outside noted (read)
