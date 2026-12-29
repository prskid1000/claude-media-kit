---
id: tuney/under-dialogue
roles: tuney, echoy, soundy, camy
formats: film, series, anime, reel
steps: sound
when: Someone speaks while music plays.
gist: Write the music as the third speaker who only answers in the gaps: thin held notes, few parts, away from the voice, no tune over words.
words: underscore, music under speech, dialogue, words unclear, ducking, voice masked, frequency, low strings, pad, background music, talking
see: soundy/mix-and-loudness, tuney/when-no-music, soundy/density
---
## Why
Music that competes is simply turned down in the mix; music that leaves room stays (McMahon). Hayashi: live-action directors often do not want music to tell too much, so the piece steps back and the question is how much melody is allowed. Dipping the level saves the words but one hears it pump; right writing needs little dip. Rimsky-Korsakov, for the opera stage: strings cover a voice least, then winds, horns, trombones, trumpets; thick held chords cover more than short notes.
## Do
- Choose where the voices lie, then place music under or over them: low held strings, or a thin high line.
- Held does not mean thick: one or two notes, no steady four-part chords, no long double bass notes, no drum roll.
- Harp and plucked strings, soft, leave most room under a sung line; under speech keep them for the pauses.
- One solo instrument beside the voice, not two.
- Slow harmony: change the chord while nobody speaks.
- Big answers of the music go into the pauses.
- Move in pauses, hold in lines.
- Soft starts of notes. Plucks and drums cut into consonants.
- One idea for the scene, so that nothing new asks for attention during words.
- Key line: take music away just before.
## Avoid
- Singing under speech. Solo violin or sax in the range of the voice. Busy piano figures.
- Pulse during an interrogation because "tension": use a held tone and the room.
- Ducking so deep that music leaps back in each pause. Ten dB per line is the textbook example of the mistake; about 3 dB passes unheard.
- The tune of the music in step with the rhythm of the speech.
## Decide
- Sources agree on "keep out of the speech range" but give different limits, from 200 Hz to 4 kHz or 1 to 4 kHz, in guides of low authority. Judge by words lost, not by a number.
- Words are routine: music may lead. Words are new facts: music waits.
## Example
Doctor explains a scan. Cello, one low note. On "but" it moves half a tone. He goes on. She looks at the window: a second cello, two seconds. He says her name: both stop.
## With our tools
- Lay the music 6 to 10 dB under the speech for the whole talk with `db`; coming down over about a second: `audio curve F --points 0:0,1:-8` before laying. On top `"duck": -3` to -4. If words are still lost, the piece is wrong.
- Thin a finished take: `audio stems`, leave out drums and voice. `audio eq --mid -4`; Fairlight's guide thins around 400 Hz, wide, by 5 to 10 dB.
- Whisper over the mix against the script.
- Dip only where voices lie: `audio duck MUSIC --under SPEECH --middle`. Then `audio clear SPEECH BED` names each phrase that is still covered.
- MISSING: dip depth differing by line.
## Checks
- Are all words right in Whisper with music in?
- Does music move only in the gaps?
- Is the dip not audible as pumping? A listener must say.
## Sources
- [Film Scoring Concepts, Sean McMahon, Berklee Online](https://online.berklee.edu/takenote/5-film-scoring-concepts-to-know-for-your-first-movie-score/) (read in part). [Interview with composer Yuki Hayashi, Akihabara Film Festival 2024, Japanese](https://cinema.u-cs.jp/interview/aiff2024_miburo_hayashi/) (read): underscore, amount of melody. [Elevating Your Trailer Editing: Baseline, Derek Lieu](https://www.derek-lieu.com/blog/2020/7/14/elevating-your-editing-baseline) (read): missing dip marks beginners.
- [Principles of Orchestration, Rimsky-Korsakov](https://www.gutenberg.org/ebooks/33900) (read), V Voice with orchestra: order of covering, pauses, few parts. It speaks of singers without microphones: we take the order, not the amounts. [Fairlight Audio Guide to DaVinci Resolve 20, Plummer](https://documents.blackmagicdesign.com/UserManuals/DaVinci-Resolve-20-Fairlight-Audio-Post.pdf), chapter 9 (ducking part read): 6 to 10 dB, 10 dB dip as the mistake, 2.7 dB as default.
- Ranges: search summaries of small guides, only summary seen.
