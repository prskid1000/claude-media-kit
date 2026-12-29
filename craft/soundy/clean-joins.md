---
id: soundy/clean-joins
roles: soundy, cutty, tuney
formats: film, series, anime, reel
steps: sound, release
when: You cut, loop, fade or save sound files, hear a click or a dip at a join, or must compare two versions fairly.
gist: Fade every edge, cross-fade unlike sounds at equal power and like sounds at equal gain, stay in WAV until the end, and compare versions only at equal loudness.
words: click, pop, crossfade, fade, splice, loop seam, clipping, distortion, wav, mp3, sample rate, bit depth, normalise, compare versions, blind test, dither
see: soundy/listening-sheet, soundy/room-tone-and-ambience, soundy/dialogue-editing, soundy/mix-and-loudness
---
## Why
A waveform that jumps makes a click. A cross-fade that sums wrongly makes a hole or a bump just at the place that should not be heard.
## Do
- Give each cut edge a fade of some milliseconds; for a bed 1 to 2 s [ours].
- **Two different sounds** (rain into street, two parts of one bed): equal power, both about 3 dB down in the middle.
- **The same sound against itself** (a line cut in two, two takes of one tone in step): equal gain, both 6 dB down in the middle.
- Edges need not be equal: a slow way out under a quicker way in is common.
- Get a healthy level early. A file made very soft and lifted later brings its noise with it. In the other direction: nothing over full scale, it cannot be repaired.
- Work in WAV, one sample rate for all (48 kHz for film [ours]), 24 bit. Keep the master so. Compress once, at the very end, never from an already compressed file.
- Between finished pieces fade to the room, not to digital nothing. No forgotten silence at head or tail.
- Peaks between the samples can pass the limit although the meter does not show it: stay at -1 dB true peak.
## Decide
- Which version is better? Same loudness for both first, for the louder one wins by itself. Change one thing. Ask one question.
- Is there a difference at all? Give A, B and an unknown X, several times. If X cannot be named, drop the change.
- A small move: try 1 dB up, then 1 dB down. If both are worse, the first setting was right.
- A dull knock at the start of a file, or a wave that sits off the middle line: a constant offset. Fade in, or cut the lows.
- Click inside a word: mend that spot from another take or shorten by some milliseconds at a quiet point; do not mute it, the hole is louder than the click.
- Raise one weak file: a steady gain. Do not bring every snippet to the same peak: that ruins the balance.
## Avoid
- Tools without a heard effect. Each one adds a chance of damage.
- A noise gate on a voice in a room: the background opens and shuts with each word.
## Example
A rain loop of 20 s has a dip each time. The two ends were joined with straight fades. Same place, equal power, 2 s: the dip is gone. The seam is then moved under a passing scooter, and nobody will ever find it.
## With our tools
- `"in"` and `"out"` in `sounds`; two entries that overlap make the cross-fade. These fades are straight lines: right for the same sound, but two unlike sounds dip by about 3 dB in the middle (measured on noise). Two entries: begin the way in earlier than the way out. `media.py audio fade|join|trim|gain|loudness`.
- To the owner: two versions at the same LUFS, called A and B, not "old" and "new".
- `media.py audio crossfade A B --seconds 1` joins equally loud all the way; use it for unlike sounds, then place the one file.
- MISSING: that curve for `in` and `out` in edit.json.
## Checks
- Is each edge faded, and no dip or bump in level at a join?
- Was nothing compressed twice?
- Do length, channels and rate of each delivered file fit, and do the tracks together give the mix?
- Were compared versions equally loud?
- Was the finished file listened to or measured from first to last second?
## Sources
- [MIT 21M.380 Recording Techniques, Hollerweger, 2016](https://ocw.mit.edu/courses/21m-380-music-and-technology-recording-techniques-and-audio-production-fall-2016/), sessions 6, 16, 22, 25 (read in full): cross-fades, levels, formats, comparing, blind tests, peaks between samples, playing the master through.
- [Fairlight Audio Guide to DaVinci Resolve 20, Plummer](https://documents.blackmagicdesign.com/UserManuals/DaVinci-Resolve-20-Fairlight-Audio-Post.pdf), chapters 2 and 10 (read in full): small fades at clip ends, checking each delivered file.
