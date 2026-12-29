---
id: bossy/breakdown
roles: bossy, matchy, posty
formats: all
steps: script, design, storyboard
when: The script is final and you turn it into a list of everything that must be made
gist: One row per scene with everything it needs, read once per column; what is not in the row will be missing on the day it is due.
words: breakdown, breakdown sheet, scene list, what do we need, assets needed, count, elements, tagging, call sheet, strips, how long is a scene
see: bossy/schedule, bossy/peak-first, bossy/green-light, posty/breakdown, matchy/lined-script
---
## Why
Schedule, hours, designs and the green light all rest on this table. A thing found missing at the takes stops the queue; found here it costs a line.
## Do
1. Script final, scenes numbered. A scene ends when place or time changes. After this a new scene is 4a, no number is used twice.
2. Length of each scene: read it aloud with the pauses and take the time. Rule of thumb of the trade: a script page is about a minute, so an eighth of a page 7 to 8 s. Silent scenes run longer than they look.
3. Go through the whole script once per column, not once per scene. Each pass has one colour or word:
   people who speak · people who are only there · clothes and state · things a hand touches · things only seen · place, side of it · time of day, weather, light · sound the story needs · speech in seconds · effects (water, smoke, screen, letters) · hard for us · may go.
4. Mark what is new and what is in the library (`lib.py list`). New ones become the design list with the first scene that needs them.
5. Mark the peak (story) and red, yellow, green (difficulty) apart.
6. Give the row to the crew; each looks only at its columns and adds what the script does not say. Camy reads it again right after the storyboard: a board brings new things.
7. Sum up: places, people, new designs, seconds, takes (seconds / 8 is a fair first guess [ours]), speaking seconds, red scenes. These numbers go to `bossy/green-light`.
8. Copy the rows and sort them for the order of work: same place and light together, then same people. The peak and the hardest go forward: `bossy/peak-first`.
## Example
| Sc | Place, light | Who | Hands touch | Sound | Sec | Speech | New | Hard | Peak | May go |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | tailor's shop, morning | Harun | coat, glasses | machine, street | 30 | 0 | shop, coat | yellow: sewing | | |
| 2 | same, noon | Harun, boy | needle | same | 40 | 18 | boy | red: two hands, one needle | | needle close-up |
| 3 | bus stop, dusk | boy | bag | bus | 20 | 0 | bus stop | green | | whole scene |
| 4 | shop, night, one lamp | both | coat, seam | machine stops | 60 | 25 | night light | red: long talk | yes | |
Harun is in the library already. Sum: 150 s, about 19 takes, 2 places, 2 people, 5 new designs, 43 s of speech, 2 red. Finding: scene 3 costs a new place for 20 s without a turn. Its one fact (he is leaving) fits into scene 4 as the packed bag. Now 130 s, one place, 4 new designs.
## Decide
| You see | Do |
|---|---|
| a place used once and short | move the scene or drop it |
| a person with one line | give the line to somebody else |
| a red mark in a scene that is not the peak | restage it easier |
| "may go" empty everywhere | mark now, calmly; later it is done in panic |
| no red and no peak | the script is flat: back to `bossy/script-gate` |
| red by our tools: hands that carry the plot, a talk in close faces, glass or a reflection | at most ONE of them a scene, marked before the script is locked; the second is written another way (`scripty/scene-for-takes`) |
## By format
- Anime: per cut, from the storyboard: number, length, place, time, who, action, clothes, props, notes for compositing; moving layers and pictures used again.
- Manga: per page: panels, places, faces, crowds, sound words, page turn.
- Series: one more column, episode; read it down for what comes back.
- Song video: per part of the song.
## With our tools
Keep it as a table in the production's `script.md`. `film.py covered` compares tables of lines and of shots with the shot files; it does not read this one.
MISSING: `film.py breakdown`, the table made from the shot files.
## Checks
- Was the script read once per column?
- Has each new thing a first scene that needs it?
- Is there a sum with places, people, takes and red scenes?
- Did camy read it again after the storyboard?
## Sources
- [Dermer, Short Film Pre-Production](https://openbooks.fitchburgstate.edu/preproduction/): ch. 2 page and minute, 11 eighths, tags by kind, sheet per scene, 12 strips (read)
- [AJA, Manual for anime production assistants](https://aja.gr.jp/jigyou/ikusei): ch. 3 breakdown sheet with its columns, made when the board is final and checked by the director (read)
- [The Business of Film, Open University](https://www.open.edu/openlearn/history-the-arts/film/the-business-film/altformat-printable): week 5, scene split by department, schedule and budget built on it (read)
- [ours] columns hard, may go, new; takes from seconds; the example
