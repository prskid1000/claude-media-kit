---
id: tuney/song-production
roles: tuney, soundy
formats: song, anime, film, reel
steps: make, sound, release
when: Words and score exist and a finished, mixed recording is wanted.
gist: Set the level of the loudest chorus first and take everything else down from it; take away parts so that each section brings something new.
words: production, arrangement, mix, master, vocal level, stems, dynamics, loud, compression, chorus lift, instruments, comping, version
see: tuney/song-form, tuney/orchestration, tuney/song-writing, tuney/tells, soundy/mix-and-loudness
---
## Why
The rise between sections is made by number of notes, range, volume and harmonic tension together. If the limiter raises all, the difference between chorus and verse shrinks (Core Music School).
## Do
- Arrangement plan as a table: section, parts playing, what is new, what is gone. Every border between sections gets a change of players, register or drum figure (song-form).
- Balance chorus, then verse and B down from there.
- Order: beat, lead voice, then the rest; levels and sides first, tone and compression second, echo last.
- To find a level: pull the part out, bring it back while attending to the others, stop when it fits. Test: 1 dB more worse, 1 dB less worse? Then it is right. We measure and make three versions for a listener.
- Make room by cutting others, not by lifting the one: do not crowd 2 to 5 kHz, and let the voice have it first; low cut on all that is not bass or bass drum. Bass, bass drum, voice in the middle.
- Judge a part inside the mix, never alone.
- Name the fault before the filter: muddy, boxy = too much low middle; harsh, nasal = upper middle; dull, distant = too little top. Take away before you add; 3 dB is often enough.
- Come back with fresh ears, best after a night, before the last step. Listen to the finished file once from start to end.
- Voice in front, with breath. Low end by one instrument at a time.
- A detail for the second hearing: an answer behind the voice, once only.
- Choose the take by the voice in the hook, not by the sound of the drums.
- For music under a film deliver separate instruments and a version without voice.
## Avoid
- Everybody from bar one. Same strumming to the end. Fade-out because no end was written.
- A change nobody can hear: undo it. Compression as a habit: it can take the life out.
- Wide tricks (a copy 10 to 40 ms late) without a test in mono.
- Rebuilding a mix from separated stems when the take is good: separation costs quality (research/music.md).
## Decide
- Voice wrong, song right: new performance with the same score. Score wrong: change the ABC, do not hope for a seed.
- Loud or lively: platforms level songs, for example Spotify to -14 LUFS by default; loud masters win nothing there. Keep peaks under -1 dB, under -2 dB if louder than that.
- Layers in a hard passage: each must bring a new colour. More of the same sounds smaller (Rubino).
## Example
Verse 1: voice, one guitar, room. B: guitar stops on the off-beat, organ holds. Chorus: bass, kit, second voice below. Verse 2: chorus kit stays, guitar goes. Bridge: voice and handclaps. Last chorus: one line without band.
## With our tools
- Takes and choice: research/music.md stages 6 to 12. `audio stems`, `eq`, `mix --gains`, `loudness --lufs -14`.
- One voice too uneven or sharp: ffmpeg has `acompressor`, `deesser` and `alimiter`; start mild: ratio 1.5 to 2:1, attack about 100 ms, release 150 to 250 ms; compare at equal loudness.
- Mono test: `ffmpeg -i F -ac 1 out.wav`; the voice must stay.
- MISSING: these as verbs; check of level difference between sections.
## Checks
- Does the arrangement table show a change in each section?
- Is the chorus measurably louder than the verse?
- Is there a real ending?
- Does the voice stay in mono?
- Who listened? If nobody: say so.
## Sources
- [Why anime openings are 89 seconds, Core Music School, Japanese](https://core-ms.net/2026/06/30/anime-opening-composition/) (read): density, balance from the chorus, loudness. [The Basics of a Film Trailer Cue, Mike Rubino](https://www.reelcrafter.com/blog/the-basics-of-a-film-trailer-cue-by-mike-rubino) (read): layering. [Interview with Resul Pookutty, audiopolitan](https://www.audiopolitan.com/blog/interview-with-resul-pookutty/) (read in part): do not leave to mastering what the mix should do. [MIT 21M.380 Recording Techniques, 2016](https://ocw.mit.edu/courses/21m-380-music-and-technology-recording-techniques-and-audio-production-fall-2016/) (sessions read), 10, 16, 22, 25: order, fader test, 2 to 5 kHz, mono, mild compression, less is more. [The Home Music Studio, Tait, 2023](https://www.pedalpointsound.com/home-music-studio-ebook.html) (C and D mostly read; a blog as a book): tone inside the mix, width (10 to 40 ms; MIT says under 30). "After a night" is [ours].
