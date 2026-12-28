---
id: sound/mix-and-loudness
roles: sound, editor, critic
formats: film, series, anime, reel
steps: sound, release
when: You set levels for the final mix or prepare files for a platform.
gist: Mix speech first and alone, bring all else in against it, keep loud and soft parts apart, and set the overall loudness last.
words: mix, loudness, LUFS, level, volume, ducking, music too loud, words unclear, true peak, limiter, broadcast, streaming, master, balance
see: sound/density, music/under-dialogue, sound/silence
---
## Why
Viewers set their volume by voices. Murch mixed the talk first and the helicopters while listening to it. A single loudness number says nothing about balance: a mix can meet it and hide every word.
## Do
1. Voices: bring all lines to an even loudness by ear and meter, keeping whispers softer.
2. Bed under them until it is missed when muted, not noticed when on.
3. Body and key sounds. 4. Music last, lowered while words carry news.
5. Listen on phone level, then loud. 6. Then loudness and peak for the whole.
## Decide
### Numbers, and where they disagree
- Broadcast in Europe: -23 LUFS. EBU advises to stream it unchanged with metadata; without metadata -20 to -16 LUFS is allowed (EBU). Our -16 is the loud end of that range.
- Netflix: speech at -27 LKFS, 2 either side, peak at most -2 dB (only summary seen). It measures speech, not the whole.
- Spotify's guide for songs: -14 LUFS, peak under -1 dB; under -2 dB if louder (OP89 source).
- No official YouTube figure was found; do not quote one as fact.
- Quiet drama for cinema or TV: lower target and wide range. Reel on a phone: our -16 and a smaller range [ours].
- Peak limiter works more than now and then: lower the loud sound, not the limit.
## Avoid
- One level for all lines. Loudness raised until quiet scenes are as loud as loud ones.
- A starved bed: in our tea film rain, flame and drip each lie about 20 dB or more below the voices (measured), the takes are muted and nobody moves in sound. The pauses are almost empty.
## With our tools
- `db` in each `sounds` entry, `duck` for music (0.35 s down, 0.6 s up around speech), `film.py cut` sets -16 (`loud.film`) with one steady gain, a limiter only if needed. `media.py audio loudness F --lufs N`.
- MISSING: loudness of speech alone, distance of speech to the rest, and loudness range in the film check.
- We cannot hear: Whisper on the final mix shows words that got lost.
## Checks
- Are all words right in a Whisper pass over the final mix?
- Is the loudest scene clearly louder than the quietest?
- Does the check name the target used and why?
## Sources
- [EBU R 128 s2, Loudness in Streaming, 2023](https://tech.ebu.ch/docs/r/r128s2.pdf) (read). [Netflix Sound Mix Specifications](https://studiopartner.netflix.net/studio/branded-sound-mix-spec-and-best-practices) (only summary seen; the page needs a script). [Why anime openings are 89 seconds, Core Music School, Japanese](https://core-ms.net/2026/06/30/anime-opening-composition/) (read): Spotify values. [Five layers, no more: on Walter Murch's Dense Clarity](https://www.qasdeer.com/en/journal/murch-five-layers-mix) (read; Murch's own essay on transom.org gave an empty page, so his rule is second-hand here): speech first, listen where the audience listens. [Elevating Your Trailer Editing: Baseline, Derek Lieu](https://www.derek-lieu.com/blog/2020/7/14/elevating-your-editing-baseline) (read): undipped music marks a beginner.
