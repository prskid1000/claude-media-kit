---
id: soundy/voice-tone
roles: soundy, cutty
formats: film, series, anime, reel
steps: sound
when: A clean or generated voice sounds boxy, thin, sharp or unlike the same person's other lines, or must sound off screen.
gist: Cut what hurts before you lift what helps, in steps of 2 to 3 dB, the same setting for all lines of one person; far away means less top, not only less level.
words: EQ, equaliser, boxy, muffled, muddy, nasal, sibilance, hiss, sharp s, thin voice, presence, compressor, tone, off screen voice, match voice, sweetening
see: soundy/mix-and-loudness, soundy/perspective-and-space, soundy/dialogue-editing
---
## Why
Every recording colours a voice differently, and the ear notices the change from line to line more than the colour itself. So a person gets one tone for the whole scene.
## Do
1. One track for each person. Breaths, sighs and laughs belong on it, since they are acting; steps and cloth do not.
2. Even out the level between lines first, then treat tone.
3. Take away below about 85 to 100 Hz: a voice has almost nothing there, rumble has.
4. Look for the fault, using the table. Exaggerate it by 10 dB to find it, then cut only 2 to 3 dB.
5. Lift last, wide and small: 1 to 3 dB around 3 to 5 kHz for clearness. If s sounds begin to bite, move lower.
6. Light compression if soft words drown while loud ones jump out. Copy the setting to all tracks of that person.
7. After each step bring the level back to where it was, then compare. Louder always seems better.
## Decide
| Heard as | Look around |
|---|---|
| thin, no body | too little at 100 to 300 Hz |
| boxy | 200 to 500 Hz, often 400 to 500 |
| muddy | 250 to 750 Hz |
| nasal | 600 Hz to 1.1 kHz |
| words unclear | 1 to 3 kHz too low |
| not near enough | 3 to 6 kHz too low |
| biting s | 5 to 8 kHz too much |
| breathy, airy | 10 kHz and above |

- Close-up: a touch more presence. Off screen or turned away: dull the top, then lower the level.
- Two lines of one person differ: match the worse to the better, by tone, level and room, in that order.
### Compression, if a tool for it is at hand
- First sure that it is needed: does the level jump *inside* a line? Between lines a plain gain is better.
- Find the point: ratio 4 to 1, release 0.1 s, lower the threshold until only the loud words are caught. Then make it gentle: ratio 1.5 to 2, release 0.15 to 0.25 s, attack some 10 ms or more, so that consonants stay.
- Hold down 2 to 4 dB at most [ours]; make up the lost level by gain.
- Ear or meter shows breathing background: release too short, threshold too low.
### Body of the voice
Base pitch: men about 80 to 160 Hz, women 165 to 255, children 250 to 300. Warmth lies at 100 to 500 Hz: a low cut that suits a woman can hollow out a man.
## Avoid
- Big lifts. A made voice with a watery top gets worse by lifting it: dull it a little or make it again [ours].
- The same setting for two people. Denoising until the voice has no air.
## Example
Her line at the door sounds as near as the one at the table. Top down 5 dB, level down 4 dB, the hall's room on it: now she stands behind him, and no picture had to change.
## With our tools
- `media.py audio eq F --low N --mid N --high N` has three broad bands: enough for body, box and top, not for a narrow fault. Keep the numbers in the character's voice asset and use them for every line.
- `media.py audio through --what far|wall`, `denoise` only on real recordings.
- Rumble: `audio filter --cut-low 80`; one narrow fault: `audio bands --band 300:-4:1.4`; sharp s: `audio de-ess`; uneven words: `audio level`, then `audio compress --what voice`; a new line to an old one: `audio match-tone F --to REF`. One at a time, compared at equal loudness.
## Checks
- Do two lines of the same person, played in a row, sound like one place and one mouth?
- Is every change 3 dB or less, or is there a reason?
- Are the words right in a Whisper pass with music and bed under them?
## Sources
- [Fairlight Audio Guide to DaVinci Resolve 20, Plummer](https://documents.blackmagicdesign.com/UserManuals/DaVinci-Resolve-20-Fairlight-Audio-Post.pdf), chapter 2 (tracks for each person, breaths) and chapter 9 (compression, frequency list, sweep, off-screen voice) (read in full). [MIT 21M.380 Recording Techniques, Hollerweger, 2016](https://ocw.mit.edu/courses/21m-380-music-and-technology-recording-techniques-and-audio-production-fall-2016/), sessions 8 and 10 (read in full): level after EQ, way to set a compressor.
- The example and the note on made voices are [ours].
