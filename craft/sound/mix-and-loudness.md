---
id: sound/mix-and-loudness
roles: sound, editor, critic
formats: film, series, anime, reel
steps: sound, release
when: You set levels for the final mix or prepare files for a platform.
gist: Mix speech first and alone, bring all else in against it, keep the whole at most 5 LU louder than its speech, and set the overall loudness last with one steady gain.
words: mix, loudness, LUFS, level, volume, ducking, music too loud, words unclear, true peak, limiter, broadcast, streaming, master, balance, dialogue level
see: sound/density, sound/voice-tone, music/under-dialogue, sound/silence
---
## Why
Viewers set their volume by voices. One loudness number says nothing about balance: a film can meet it and hide every word. Equal average loudness between works does not mean even loudness inside one; loud and soft parts are an artistic tool (EBU 2.1).
## Do
1. Fix the listening level once with a finished work of the same kind, then leave it alone until the mix is done. We cannot hear: measure that reference and compare numbers.
2. Even out lines inside each voice, then the voices against each other. Whisper stays softer, a shout louder.
3. Add what matters second: usually music, in an action scene the effects. Then the other, then the bed.
4. Start a little low. Sounds only add up, and a work that grows louder feels more natural than one that sinks (EBU 3.2).
5. Loudness last: one steady gain for the whole. A limiter only for stray peaks.
## Decide
### Balance
- Whole programme minus speech, both in LUFS: at most 5 LU. More: lower music and effects, do not lift all (EBU 9.4; found on 44 feature films adapted for TV).
- Measure speech at three on-screen talks of about 30 s, start, middle, end, with no music, nobody whispering or shouting; take the mean.
- Music alone may stand near speech level; under speech 6 to 10 dB lower. Reach that by a slow move of about 1 s before the line. A fast 10 dB dip on each sentence is heard as pumping; quick ducking should stay near 3 dB (Fairlight 9).
- Still covered: thin the music around 400 Hz, wide, by 5 to 10 dB, in place of turning it down further.
### Loudness of the file
- TV in Europe -23 LUFS, North America -24. Peak under -1 dBTP in the master; -2 before lossy coding.
- Stream for phones without metadata: -20 to -16. Our -16 is the loud end; for a quiet drama use -18 or -20.
- Under two minutes: loudness range means little. Watch the loudest 3 seconds instead: not over 5 LU above the target.
- Viewers accept about 3 LU above and 5 below what came before.
- Netflix, speech at -27: only a summary seen. Spotify -14 for songs (OP89). No official YouTube figure found: quote none.
## Avoid
- One level for all lines. Quiet scenes lifted until they equal loud ones.
- A limiter that works all the time. The peak limit as a goal: a talk film mostly peaks at -6 to -3.
- A starved bed: in our tea film rain, flame and drip lie 20 dB or more below the voices, and nobody moves in sound.
## With our tools
- `db` in each `sounds` entry; `duck` (0.35 s down, 0.6 s up). For music under a whole talk lay it lower or cut it in two overlapping parts, and give `duck` -3 to -4, not -10. `media.py audio eq --mid -6` on the music. `film.py cut` sets the loudness (`loud.film`); `media.py audio loudness F --lufs N`.
- The tracks from `film.py deliver` allow the speech measure. MISSING: a command that does it, and refuses over 5 LU.
## Checks
- Is the whole at most 5 LU above its speech?
- Are all words right in a Whisper pass over the final mix?
- Is the loudest scene clearly louder than the quietest?
- Does the note name the target and why?
## Sources
- [EBU Tech 3343, 2023](https://tech.ebu.ch/docs/tech/tech3343.pdf) (read in full): 2, 3.2 to 3.4, 9.1, 9.2, 9.4. [Fairlight Audio Guide to DaVinci Resolve 20, Plummer](https://documents.blackmagicdesign.com/UserManuals/DaVinci-Resolve-20-Fairlight-Audio-Post.pdf), chapters 9 and 10 (read in full): order, music levels, ducking, carving, peaks.
- [Core Music School on 89 seconds, Japanese](https://core-ms.net/2026/06/30/anime-opening-composition/) (read): Spotify. -18 to -20 for our quiet drama is [ours], inside the EBU range.
