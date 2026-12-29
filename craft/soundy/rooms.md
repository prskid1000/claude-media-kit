---
id: soundy/rooms
roles: soundy, posty, cutty
formats: film, series, anime
steps: sound
when: You must choose the echo for a bath, kitchen, temple, stairwell, car or street, or a room effect sounds wrong for the place seen.
gist: Read three things off the picture, size, hardness and distance to the nearest wall, and turn them into tail length, colour and first echo; then use the same setting for all who are in the place.
words: reverb, reverberation time, echo, RT60, acoustics, pre-delay, tiles, bathroom, temple, church, hall, carpet, impulse response, dry, wet
see: soundy/perspective-and-space, soundy/treated-voices, soundy/room-tone-and-ambience, soundy/recording-a-voice
---
## Why
The ear knows rooms better than we can say. It hears direct sound, then a few single echoes (5 to 100 ms), then a cloud that dies away. Size, walls and distance each change another part of that.
## Do
1. **Size gives the tail** (time until 60 dB softer), see the table.
2. **Nearest wall gives the first echo.** Sound needs about 3 ms for each metre it travels, and it goes there and back: 6 ms per metre of distance, so a wall at 2 m gives about 12 ms. Late first echo = large.
3. **Surface gives the colour.** Cloth and people take the top away, tile and concrete throw it back.
4. **Distance gives the share.** Near the mouth hardly any room; beyond a certain distance (half a metre in a living room, a few metres in a hall) more echo than voice.
5. Set it by ear or number on one test word with a hard end ("cut"), then a step lower than you like: speech drowns first.
6. Save the setting with the place and use it for every voice, step and thing there.
## Decide
| Place | Tail, s |
|---|---|
| speaker's booth | 0.1 to 0.2 |
| furnished living room | 0.4 to 0.5 |
| classroom | 0.6 to 0.9 |
| cinema | 0.7 to 1.0 |
| theatre | 1.1 to 1.4 |
| concert hall | 1.8 to 2.2 |
| cathedral | over 5 |
| large bare sports hall | up to 10 |

| Surface, share it swallows | low 125 Hz | mid 500 Hz | high 2 kHz |
|---|---|---|---|
| heavy carpet | 0.10 | 0.60 | 0.65 |
| heavy curtain | 0.15 | 0.55 | 0.70 |
| wood panels | 0.30 | 0.10 | 0.08 |
| plaster | 0.04 | 0.05 | 0.05 |
| brick | 0.02 | 0.03 | 0.05 |
| concrete, tile | 0.01 | 0.01 | 0.02 |

- **Bath:** early first echo, long tail for its size, bright. **Empty store and church** may have equal tails, yet differ: other shape, other first echo, other colour.
- **Bedroom, car, tent:** nearly dry, dull. **Street:** no tail, perhaps one slap from the house opposite. **Open field:** nothing at all.
- **Full room against empty room:** people swallow. The same hall rings before the wedding and is dry during it: a story tool.
- One echo under 30 ms only colours the voice; over about 50 ms it is heard as a second voice.
## Avoid
- One "room" for every interior. A church tail for anything meant as "big feeling".
- Tail on a voice in front of a mirror of cloth: a wardrobe scene is the driest there is.
## Example
Old flat in the morning: furnished, voices nearly dry. Moving day, same flat, empty: first word rings between bare walls. Nobody says that she is leaving; the room does.
## With our tools
- `media.py audio through --what`: `room` tail 0.45 s, light; `hall` 2.2 s; `cave` 3.5 s, very wet, dull; `wall` only under about 500 Hz; `far` no bass, no top, 0.9 s, wet.
- Bath, stairwell: `room`, then `eq --high 2`. Bedroom: dry file with `eq --high -2`. Temple hall: `hall`, laid as a second, softer copy under the dry one, so that the words stay.
- Dose by two entries in `sounds` at the same `at`: dry file, and the treated file 6 to 12 dB lower [ours].
- A place that returns: keep one clap of it as a file, `audio space F --of CLAP --mix 0.3` on every sound. First echo alone: `audio echo --every 0.12 --times 1`. MISSING: tail as a number.
## Checks
- Do size and surface seen fit the tail heard?
- Is every sound in the place treated alike?
- Are the last letters of words still clear?
## Sources
- [MIT 21M.380 Recording Techniques, Hollerweger, 2016](https://ocw.mit.edu/courses/21m-380-music-and-technology-recording-techniques-and-audio-production-fall-2016/), session 18 (read in full): tails, swallowing, distance, echo times; exercises on reverb and delay.
- [Sound Design, Barbara Flückiger, 7th ed. 2023, German](https://library.oapen.org/handle/20.500.12657/76523), chapter 10 (read in full): three signs, bath against church. Doses and the flat are [ours].
