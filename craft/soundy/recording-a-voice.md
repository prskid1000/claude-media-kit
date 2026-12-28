---
id: soundy/recording-a-voice
roles: soundy, bossy
formats: all
steps: make, sound
when: The owner or another person with consent records a voice, for a line or as reference for a clone.
gist: Get near in a soft room: the distance to the mouth and the furniture decide more than the microphone, and no tool takes a room out again.
words: record voice, microphone, reference recording, clone reference, phone recording, noise, echo in recording, distance, pop, plosive, room, home studio
see: soundy/voice-performance, soundy/voice-tone, soundy/clean-joins, soundy/perspective-and-space
---
## Why
A clone copies its reference: tune, room and noise alike. A dry, calm recording can be put in any place later; one with an echo stays in its room for ever.
## Do
- **Room.** Bedroom with bed, curtains, full wardrobe. Avoid kitchen, bath, bare walls. A speech booth rings only 0.1 to 0.2 s, a living room 0.4 to 0.5.
- **Distance.** About a hand's length to 30 cm, always the same. In a normal living room voice and echo are already equally strong at about half a metre.
- **Angle.** Speak past the microphone, not into it: that saves p and b from thumps and s from hissing.
- Fan, fridge and air conditioner off for the time; window shut. Then record 30 s of the empty room.
- **Level.** Loudest words well below full scale. One clipped word: again.
- WAV or the best setting; no noise reduction, no "voice enhancement", no messenger in between, since each compresses.
- **The speaker.** Rested, jaw and throat loose, a silent deep breath before the line. Tight throat = thin and high. A smile can be heard; so can looking down at the paper.
- For references: one file for each mood (calm, near and low, cross, calling), each in real sentences with a partner in mind, not read lists.
## Decide
- Directional microphone very near: the voice gets extra bass. Warm for a narrator; wrong if other lines were made farther off. Go back a little or cut the bass.
- Must it sound far? Let the person really call across the room, still near the microphone. Distance in the voice is acting; distance in the room is added later.
- Hum or hiss in a good reading: ask for it again before you clean it.
### If a noise is in it after all
1. Hum first: a deep even tone at 50 Hz (India, Europe) or 60 Hz (America) and its multiples. Then hiss. Then clicks.
2. Several light passes, none strong. Aim: less noise, not none. Listen to, or measure, what was taken out: words in it = too much.
3. A gate only a little above the noise and only some dB deep; a full one eats breaths and word ends.
4. Lay a quiet bed under it; what remains disappears.
## Avoid
- A hard table right under the phone: its reflection colours the voice. Lay a folded towel there.
- Changing place or distance between lines of one person.
- A voice from a film, an interview or the net. Without recorded consent: no.
## Example
The owner reads three lines on his phone in the kitchen: hollow. The same phone in the bedroom, a hand's length away, a blanket on the desk: near and dry. No new microphone was needed.
## With our tools
- `media.py voice clone` with the recording and consent noted in the asset. `media.py audio tight`, `loudness`. `denoise` only as last resort.
- Room afterwards: `media.py audio through`.
## Checks
- Is there room in it for the end of the last word and one breath?
- Is consent noted in the asset?
- Clap once at the recording place: is there no ring?
- Is there a file for each mood, all at one distance?
- Is the noise between words far under the voice?
## Sources
- [MIT 21M.380 Recording Techniques, Hollerweger, 2016](https://ocw.mit.edu/courses/21m-380-music-and-technology-recording-techniques-and-audio-production-fall-2016/), sessions 3, 4, 6, 18 (read in full): kinds and directions of microphone, bass when near, tail lengths, distance where echo equals voice, reflection from a surface, levels.
- [Fairlight Audio Guide to DaVinci Resolve 20, Plummer](https://documents.blackmagicdesign.com/UserManuals/DaVinci-Resolve-20-Fairlight-Audio-Post.pdf), chapters 5 and 6 (read): order and measure of cleaning.
- Centimetres, moods and home hints are [ours], worked out from these; the half metre is their formula for a room of 40 cubic metres.
