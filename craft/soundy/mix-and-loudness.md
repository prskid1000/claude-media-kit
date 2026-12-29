---
id: soundy/mix-and-loudness
roles: soundy, cutty, picky
formats: film, series, anime, reel
steps: sound, release
when: You set levels for the final mix or prepare files for a platform.
gist: Mix speech first and alone, bring all else in against it, keep the whole at most 5 LU louder than its speech, and set the overall loudness last with one steady gain.
words: mix, loudness, LUFS, level, volume, ducking, music too loud, words unclear, true peak, limiter, broadcast, streaming, master, balance, dialogue level
see: soundy/loudness-by-platform, soundy/density, soundy/voice-tone, tuney/under-dialogue
---
## Why
Viewers set their volume by voices. One loudness number says nothing about balance: a film can meet it and hide every word. Equal average loudness between works does not mean even loudness inside one; loud and soft parts are an artistic tool (EBU 2.1).
## Do
1. Fix the listening level once with a finished work of the same kind, then leave it alone until the mix is done. We cannot hear: measure that reference and compare numbers.
2. Even out lines inside each voice, then the voices against each other. Whisper stays softer, a shout louder.
3. Add what matters second: usually music, in an action scene the effects. Then the other, then the bed.
4. Start a little low. Sounds only add up, and a work that grows louder feels more natural than one that sinks (EBU 3.2).
5. Find a place for each sound: pull it all the way down, then bring it up slowly while you attend to the others, until it is there and nothing else has suffered. Take away before you add.
6. Balance without moves first; then the few level moves that the story needs.
7. Loudness last: one steady gain for the whole. A limiter only for stray peaks. Better on another day: the ear, and the reader of numbers, gets used to a fault.
8. Width: voices in the middle; bed, breath of the room, steps and doors wide. Real scene: sides 12 to 21 dB under the middle, ours 52, one channel [ours]. `media.py audio width`, `pan`.
9. The key line is never the quietest of its scene, and the sound that turns the story stands clear of the bed.
## Decide
### Balance
- Whole programme minus speech, both in LUFS: at most 5 LU. More: lower music and effects, do not lift all (EBU 9.4; found on 44 feature films adapted for TV).
- Measure speech at three on-screen talks of about 30 s, start, middle, end, with no music, nobody whispering or shouting; take the mean.
- Music alone may stand near speech level; under speech 6 to 10 dB lower. Reach that by a slow move of about 1 s before the line. A fast 10 dB dip on each sentence is heard as pumping; quick ducking should stay near 3 dB (Fairlight 9).
- Still covered: thin the music around 400 Hz, wide, by 5 to 10 dB, in place of turning it down further.
### Speech on a peak meter, before the final gain
| Voice | Peaks near, dBFS |
|---|---|
| normal talk, mean | -12 (between -15 and -10) |
| soft voice | -15 |
| loud voice | -10 |
| shout | -8 to -6 |
| scream, one moment | -3, nothing above |
| whisper | down to -20 |

Look at the face: someone who strains must not come out at talk level. The final gain then moves all of it together.
### Loudness of the file
Targets by platform, short pieces and peaks: loudness-by-platform.
## Avoid
- One level for all lines. Quiet scenes lifted until they equal loud ones.
- A limiter that works all the time. The peak limit as a goal.
- Turning the listening level during the mix. All of it crowded into 2 to 5 kHz, where the ear is sharpest.
- A starved bed: in our tea film rain, flame and drip lie 20 dB or more below the voices, and nobody moves in sound.
## With our tools
- `db` in each `sounds` entry; `duck` (0.35 s down, 0.6 s up), on music only, a room never ducks. For music under a whole talk lay it lower or cut it in two overlapping parts, and give `duck` -3 to -4, not -10. `media.py audio eq --mid -6` on the music. `film.py cut` sets the loudness (`loud.film`); `media.py audio loudness F --lufs N`.
- The tracks from `film.py deliver` allow the speech measure. MISSING: a command that does it, and refuses over 5 LU.
## Checks
- Is the whole at most 5 LU above its speech?
- Are all words right in a Whisper pass over the final mix?
- Is the loudest scene clearly louder than the quietest?
## Sources
- [EBU Tech 3343, 2023](https://tech.ebu.ch/docs/tech/tech3343.pdf) (read in full): 2, 3.2 to 3.4, 9.4. [Fairlight Audio Guide to DaVinci Resolve 20, Plummer](https://documents.blackmagicdesign.com/UserManuals/DaVinci-Resolve-20-Fairlight-Audio-Post.pdf), chapters 9 and 10 (read in full): order, music levels, ducking, carving, peaks.
- [MIT 21M.380 Recording Techniques, Hollerweger, 2016](https://ocw.mit.edu/courses/21m-380-music-and-technology-recording-techniques-and-audio-production-fall-2016/), sessions 16 and 25 (read in full): finding a place, still balance first, master on another day.
