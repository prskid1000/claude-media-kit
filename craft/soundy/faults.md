---
id: soundy/faults
roles: soundy, picky, cutty
formats: film, series, anime, reel
steps: review, sound
when: Something is wrong with the sound of a cut, or you review one.
gist: Look first for sound that starts and stops with the picture; it is our most common fault and the main reason why films feel like separate clips.
words: sound faults, bad sound, amateur, checklist, review, wrong, fix, why does it sound cheap, diagnose, beginner, empty, pasted
see: soundy/measure-or-ear, soundy/flow, soundy/tells, soundy/order
---
## Do
### Faults
| How it shows | Cause | Cure | Card |
|---|---|---|---|
| Each shot feels new | lines, bed or take sound begin and end at cuts | overlap one thread at each cut | flow |
| Talk like a quiz | equal gaps, each line in its own shot (ours 2.15 s, a real scene 0.12) | radio cut first; over 0.6 s needs a reason, two overlaps a scene [limits not tried] | echoy/radio-cut |
| Read out, sing-song | no word leads, one tune | mark the peak, two files for two thoughts | line-reading |
| Same person, two voices | tone and level differ by line | one setting for each person | voice-tone |
| Voices pasted on | dry voice, no body, no room | shared space, bed, cloth | perspective-and-space |
| Dolls instead of people | no steps, no cloth, no breath | body pass | foley |
| Rain and nothing else | one flat loop | tone, life, events | room-tone-and-ambience |
| Voices stand in nothing on a phone | bed only under 240 Hz, 36 dB down | energy to 4 kHz, 20 to 25 dB under the voice | room-tone-and-ambience |
| The room breathes with the words | ducking on the bed | duck music only, never the room | mix-and-loudness |
| Same catch of breath twice | one file used again | several takes, airy, not dull | voice-performance |
| Crackle on the loudest word | samples at full scale | lower the file first, then one gain | mix-and-loudness |
| Muddy | too many alike | remove the nearest in kind | density |
| Big moment is small | no contrast before it | fill, remove, return | silence |
| Words lost | music or a bang covers them | lower music by a slow move, thin it, move the bang | mix-and-loudness, hearing |
| Music heaves up and down | deep, quick ducking | 3 dB at most by ducker | mix-and-loudness |
| Too loud when nobody speaks | whole far above speech | at most 5 LU over speech | mix-and-loudness |
| Everything sounds, nothing matters | no key sound | choose one | effects-choice |
| Cold strangeness without reason | too much echo, or silence as peace | drier; friendly sounds | silence |
| Inside-the-head moment seems broken | no normal hearing before it | show the place first | point-of-view |
| Wrong country | generic bed | own list of place sounds | indian-sound |
| Phone or radio line not understood | dirt on the only copy | clean line under the treated one | treated-voices |
| Bath sounds like a church | tail right, first echo and colour wrong | read size and walls off the picture | rooms |
| Effect is "a sound", no thing | order without material and movement | five questions | material-and-meaning |
| Line dies at the end | the next thought came too early | hold the thought | line-reading |
| Join inside a line heard | cut in a vowel | cut on a consonant | dialogue-editing |
| Click, dip or repeat | hard edge, wrong fade, loop | fades, equal power, overlap | clean-joins |
| Machine-like steps or drops | even spacing | vary time, level, pitch | tells |
| Hit felt late | off by a frame or more | place to 0.03 s | foley |
| Mouth moves, no voice | take longer than the line | cut to the listener | dialogue-editing |
## Checks
### How to see them without ears
1. List starts and ends of all sounds beside the cut times. More than half of the starts within 1 s after a cut: refuse.
2. `look.py seams` on the film: level before and after each cut. `look.py sheet` on the sound: flat band = dead bed; holes to the floor = missing tone; equal blobs = quiz talk.
3. Mute speech by reading `effects` from `film.py deliver`: does it tell where we are and who moves?
4. Whisper on the final mix for words. Loudness of the speech track against the whole: over 5 LU apart, refuse.
5. Two lines of one person after each other: compare level and tone.
6. Say plainly: "measured, not heard". Timbre, acting and taste need a listener; what each figure misses: measure-or-ear.
## Sources
- Our own cut files, read 28 Dec 2026: projects/test-tea-stall and projects/scratch-lamp, edit.json, release-reel.json, release-trailer.json. [Elevating Your Trailer Editing: Baseline, Derek Lieu](https://www.derek-lieu.com/blog/2020/7/14/elevating-your-editing-baseline) (read): undipped music. [Room Tone: The Invisible Glue, Systematic Sound](https://systematic-sound.com/room-tone-the-invisible-glue-of-dialogue-editing/) (read; a sound-library seller): drop to nothing. [Fairlight Audio Guide to DaVinci Resolve 20, Plummer](https://documents.blackmagicdesign.com/UserManuals/DaVinci-Resolve-20-Fairlight-Audio-Post.pdf), chapters 2 and 9; [EBU Tech 3343](https://tech.ebu.ch/docs/tech/tech3343.pdf), 9.4 (both read in full): ducking, tone, speech against whole.
- [Sound Design, Barbara Flückiger, 7th ed. 2023, German](https://library.oapen.org/handle/20.500.12657/76523), chapters 4, 7, 8, 12 (read): echo, silence, regularity, timing. The share of starts after a cut is [ours].
