---
id: sound/loudness-by-platform
roles: sound, producer, editor, critic, music
formats: all
steps: release, sound
when: You must name a loudness target for TV, streaming, phone, reel or song, or a finished mix is too loud, too soft or uneven against its speech.
gist: Take the target from the table, measure the whole and the speech apart, close the gap between them in the mix first, and only then set the file with one gain.
words: LUFS, LRA, true peak, dBTP, normalise, target, broadcast, YouTube, Spotify, Netflix, Instagram, phone, short form, loudness range, gating, EBU, ATSC
see: sound/mix-and-loudness, sound/clean-joins, sound/silence, producer/lock
---
## Why
Platforms turn a file up or down to their own number. A mix pushed louder gains nothing and has lost its peaks. What the number cannot repair is speech that lies far under the rest.
## Do
1. **Know the four measures.** Integrated = the whole work; very soft passages (10 LU under the mean) do not count. Short-term = 3 s. Momentary = 0.4 s. Loudness range (LRA) = distance between its soft and loud parts, in LU.
2. Measure the whole. Measure speech alone (mix-and-loudness says where).
3. Gap over 5 LU: go back to music and effects. Not a matter of gain.
4. One steady gain to the target. Peak too high after it: limit the few peaks, or take a lower target.
5. Write target, measured value and peak in the note.
## Decide
| Where | Whole, LUFS | Peak | How sure |
|---|---|---|---|
| TV, Europe | -23, within 0.2 (live 1) | -1 dBTP master, -2 for lossy files | EBU |
| TV, North America | -24 | ask the station | Fairlight Guide |
| Streaming to good players that read loudness data | -23 unchanged | -1 | EBU |
| Phone, noisy places, no loudness data | -20 to -16 | -1, lossy -2 | EBU |
| Songs on Spotify | -14 | -1; -2 if louder than -14 | their help page |
| Netflix | -27 measured on speech only | | a summary; ask for their sheet |
| YouTube, Instagram, Indian TV | no official figure found | -1 | say so, quote none |

- Our films: `loud.film` is -16, the loud end of the phone range. Quiet drama: -18 to -20 [ours].
- **Up to two minutes:** the range is meaningless. Loudest 3 s at most 5 LU over the target (EBU: -18 for a target of -23).
- Listeners at home accept roughly 3 LU above to 5 LU below the target level without reaching for the remote. A quiet scene lower than that must be meant.
- Range over 20 LU, or speech gap over 5: the work was made for a cinema. In a cinema talk lies near 65 to 68 dB, the softest places near 40, peaks near 90 (two measured shows): no living room holds that.
- Music-led piece without speech: the whole may be placed at the target; no need to lift it for being music.
## Example
A film measures -17 as a whole and -29 in its speech: 12 LU apart. Set to -23 by the whole, people speak at -35 and nobody follows. So first music and effects come down until the gap is 5; then the whole lands at -23 with speech at -28, or, a little kinder, whole -19 and speech -24 where the platform allows it.
## With our tools
- `media.py audio loudness F --lufs N`; `film.py cut` uses `loud.film`. `look.py check F --kind film|music|speech` prints loudness, peak and range and refuses a wrong one; for another target use `--kind raw` and compare yourself.
- Speech alone: `voice.flac` from `film.py deliver`. If its note says that the tracks lie X dB lower than the film, add X.
- MISSING: loudest 3 s, and the gap as one command.
## Checks
- Is the target named with its source, not "standard"?
- Are whole, speech and peak written down?
- Is the gap at most 5 LU?
- Short piece: were the loudest 3 seconds looked at?
## Sources
- [EBU Tech 3343, 2023](https://tech.ebu.ch/docs/tech/tech3343.pdf) (read in full), 2, 3, 9: measures, targets, range, short pieces, speech gap, example. [Fairlight Audio Guide to DaVinci Resolve 20, Plummer](https://documents.blackmagicdesign.com/UserManuals/DaVinci-Resolve-20-Fairlight-Audio-Post.pdf), chapter 10: -24.
- [Spotify, Loudness normalization](https://support.spotify.com/us/artists/article/loudness-normalization/) (read 27 Dec 2026): -14. [Sound Design, Barbara Flückiger, 7th ed. 2023, German](https://library.oapen.org/handle/20.500.12657/76523), chapter 7: cinema levels.
