---
id: music/order
roles: music, producer, director, sound
formats: film, series, anime, reel, song
steps: script, sound, edit, review
when: You start the music of a film, episode, reel or song and need the sequence of steps.
gist: Ask first what the scenes lack without music, then decide places, theme, size and exits, and only then write a prompt.
words: music order, workflow, score steps, where to start, cue list, brief, plan, song steps, checklist, takes, deliver
see: music/spotting, music/flow, music/faults, music/song-writing, sound/order
---
## Why
The common mistake is to generate a nice piece and lay it under a scene. A score is a set of decisions about when, for whom and until where; notes come after.
## Do
### Do: score
1. Watch the cut with voices and effects, without any music: when-no-music.
2. Spotting list: spotting.
3. One theme for the film, made before single cues. Moitra had the theme first and drew the rest of the score from it: themes.
4. For each cue: entry, turn, exit, size, listener: cue-in-and-out, size-and-sync.
5. Style brief to the model without names of artists; three takes; change the brief, not the seed only.
6. Fit length: `beats.py fit`. Lay against picture.
7. Thin under words: under-dialogue.
8. Play the joined film once with and once without each cue. No difference: delete it.
9. `tells`, then `rights`.
### Do: song
Use, singer and situation; hook; words; score; takes; versions: song-writing, song-production, for film songs indian-film-songs, for openings openings.
## By format
### Series and anime
Instead of cue by cue, build a small stock with variants: anime-score.
## With our tools
`media.py song make|score`, `audio stems`, `beats.py find|snap|fit`, `sounds` entries with `"part": "music"`, `duck`. How the model behaves: research/music.md 2 and 6.
## Checks
- Was the film first judged without music?
- Does each cue have a written reason, entry, exit?
- Was a version without the cue compared?
## Sources
- [How to Prepare for a Spotting Session, Ken Joseph](https://kenjosephmusic.com/how-to-prepare-for-a-spotting-session/) (read): view without temporary music, notes, reasons. [The Shantanu Moitra interview, Scroll, 2018](https://scroll.in/reel/873639/the-shantanu-moitra-interview-the-word-hit-has-an-aggressiveness-i-dont-like) (read): theme first.
- [Interview with composer Yuki Hayashi, Akihabara Film Festival 2024, Japanese](https://cinema.u-cs.jp/interview/aiff2024_miburo_hayashi/) (read): line-drawing meeting for film, menu for series. Step 8 is [ours].
