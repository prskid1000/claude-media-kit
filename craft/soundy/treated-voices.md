---
id: soundy/treated-voices
roles: soundy, camy, scripty
formats: film, series, anime, reel
steps: sound, script
when: A voice comes over phone, radio, TV, loudspeaker, through a door, from the next room, from memory or from inside the head.
gist: Always keep the clean line on its own track; lay the treated one beside it and mix the two by how much the audience must understand.
words: futz, phone voice, radio voice, loudspeaker, announcement, television, walkie talkie, off screen voice, next room, voice over, thoughts, memory voice, echo voice, distortion
see: soundy/perspective-and-space, soundy/rooms, soundy/point-of-view, soundy/voice-tone, scripty/dialogue
---
## Why
A treated voice tells two things at once: the words, and what stands between speaker and listener. The second is often the story. The amount is therefore a story question, not a technical one.
## Do
1. Ask: must each word be understood, or only that somebody speaks? Must we feel near or cut off?
2. Record the actor right: on the phone people speak near and low; at a counter window they push.
3. Copy the line. Track A clean, track B treated. Never destroy A.
4. Build B in this order: narrow band (cut lows and highs), dirt (about 80 of 100), the room in which the **speaker box** stands (25 to 50 of 100), a hint of echo, a little noise. Go too far first, then back. Keep the numbers with the place: next episode the same box.
5. Mix A under B until words are clear.
6. Give the other end its place: behind the caller a station, a ward, a kitchen.
7. End it with its own sound: click, carrier noise gone, dialling tone if the world has one.
- One line through two speakers (wall, desk): two treated copies of the dry line, changed at the cut to whoever's side we are on. In our darwaza this ran; nobody has heard it yet [ours].
## Decide
| Voice | Treatment |
|---|---|
| phone at the ear | about 300 to 3300 Hz, tight, no room |
| phone on speaker | the same plus the room it lies in |
| radio, old TV | 200 to 5000 Hz, light dirt, room of the set |
| hall or station announcement | narrow, one or two late echoes, words half lost |
| speaker of a loudspeaker, seen near | own voice first, box behind it |
| calling outdoors, off screen | one echo after 0.11 to 0.18 s, half as strong, a little to one side |
| off screen, same room | top down first, then level, a bit more room |
| next room | only the lows, words unclear; opens when the door opens |
| thoughts | nearest of all, dry, no body sounds, softer than speech |
| memory | first heard once normally; returns with echo or thinner |

- **Both ends seen in turn:** treat the voice of the one we are not with, and switch exactly at the cut. Stay with one person when the other must remain a riddle.
- **Full and clean although it comes from a radio:** we are inside the listener's wish. Going from thin to full in one song or speech = the person is carried away.
- Important news over a bad line: say it twice in the script, or let the listener repeat it.
## Avoid
- The same phone sound for an old landline and a video call of today: that one is nearly clean, with small dropouts.
- Dirt on every word of a long talk: tiring after about half a minute [ours]. Begin strong, then ease it.
- Echo for each inner voice.
## Example
She calls home. We hear her brother thin and small, behind him plates and laughter. He says "he is asleep". Then the plates stop at his end. She has understood before he speaks again.
## With our tools
- `media.py audio through F --what phone|radio|wall|far|hall` makes B from the dry file; A and B both in `sounds` with equal `at`, A 8 to 14 dB lower [ours, start value]. Finer: `audio filter --cut-low 300 --cut-high 3300`, `warm --what fuzz`, `echo --every 0.15 --times 1`. Give `text` to one of them only.
- Speaker in a room: `phone`, then `room` on the result. Switch at the cut: two entries, `from` and `seconds` meeting there.
- Noise bed: `sfx make`, on during the call only.
## Checks
- Is the clean line still there as a file?
- Are the needed words right in a Whisper pass?
- Does the other end have a place?
- Does the sound change exactly with the change of side?
## Sources
- [Fairlight Audio Guide to DaVinci Resolve 20, Plummer](https://documents.blackmagicdesign.com/UserManuals/DaVinci-Resolve-20-Fairlight-Audio-Post.pdf), chapters 5 to 7 and 9 (read; off-screen voice, thinning, dirt, clean track kept beside it).
- [Sound Design, Barbara Flückiger, 7th ed. 2023, German](https://library.oapen.org/handle/20.500.12657/76523), chapters 3, 10, 12 (read): sound over devices between full and placed, inner voice near and dry. Phone band as in our own tool. Cases without a source are [ours].
