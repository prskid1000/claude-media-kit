---
id: soundy/hearing
roles: soundy, tuney, cutty
formats: film, series, anime, reel
steps: sound, review
when: You need to know what the ear will notice, miss, join or part: a masked word, a join to hide, a sound that must be found at once.
gist: The ear notices change, not level; it joins what starts together, loses what a louder sound of the same pitch covers, and forgets what stays the same.
words: psychoacoustics, hearing, masking, loudness, attention, notice, ear, fatigue, localisation, direction, decibel, threshold, small speaker, phone speaker, bass
see: soundy/density, soundy/perspective-and-space, soundy/mix-and-loudness, soundy/clean-joins
---
## Why
Meters show air, viewers hear with a brain. Many choices in a mix are guesses about the brain, and these are tested facts about it.
## Do
- **To be noticed:** change. A sudden start, a sudden stop or a broken pattern turns attention even against the viewer's will. A dripping tap is noticed when it stops.
- **To be forgotten:** stay even. After a while a steady bed is no longer heard, and also seems softer. A short break wakes it again.
- **To be one thing:** start together, within 20 to 30 ms, and move together. Layers of a crash must share their start.
- **To be two things:** start apart, differ in pitch, colour or place.
- **To be found in space:** short, sharp, with much top. A low hum comes from everywhere.
- **To seem louder without level:** let a short hit last longer; up to about 0.2 s length counts as loudness. That is why film shots are long.
## Decide
| Question | Known value |
|---|---|
| Smallest change of level one hears | about 1 dB; a decision under that is none |
| What is covered | sounds near in pitch to a louder one, also about 0.2 s after it and even 0.05 s before it |
| Which pitch is heard best | about 1 to 5 kHz; bass needs far more level, most of all at low volume |
| Two arrivals of one sound | within 1 to 50 ms: one sound, from the first direction; later: an echo |
| How fast a start may be | under 0.01 s it is heard as a click |
| Deepest and highest threat | rumble at 31 to 125 Hz is felt, not named; the ear is sharpest at 1 to 5 kHz, where crickets, screams and squeaks lie |
| Left and right | about 1 degree in front, much worse at the sides |

- Word lost after a bang: move it 0.3 s, do not raise it.
- A soft sound at 2 to 5 kHz draws the ear more than a loud low one: a thin cricket under words disturbs, a fridge does not.
- Bass gone on a phone: add upper parts of the same tone; the ear supplies the missing ground note.
## Avoid
- Judging your own mix after an hour: you are used to it. Compare with a reference.
- Long passages at the top level: they tire, and nothing can grow any more.
- Trusting a sound judged with its picture: eyes change what ears report.
## Example
A cup breaks and she whispers "no". Whisper at +0.05 s: lost at any level we dare. At +0.4 s: every viewer has it, and the wait is better acting.
## With our tools
- `"at"` takes decimals: use them. `media.py audio eq` moves a sound out of another's range, `look.py check --script` finds covered words.
## Checks
- Does each sound that must be noticed start, stop or change alone?
- Is no needed word within 0.2 s after a louder sound?
- Is it still clear on a small speaker?
## Sources
- [MIT 21M.380 Recording Techniques, Hollerweger, 2016](https://ocw.mit.edu/courses/21m-380-music-and-technology-recording-techniques-and-audio-production-fall-2016/), sessions 4, 8, 22 (read in full): thresholds, masking, loudness and length, direction, first arrival, habit.
- [Sound Design, Barbara Flückiger, 7th ed. 2023, German](https://library.oapen.org/handle/20.500.12657/76523), chapters 6 to 8 (read; 7 and 8 in full): pitch ranges, attention, broken patterns, streams, fatigue. The two "Decide" lines and the example are [ours], drawn from these values.
