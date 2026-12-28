---
id: music/size-and-sync
roles: music, editor, animator, director
formats: film, series, anime, reel
steps: edit, sound
when: Music feels too large or small for the picture, or you decide what it should hit.
gist: Near and inside asks for small music, wide and outside allows large; hit few events, and leave the blow itself to the effect.
words: big music, epic, too large, small, orchestration, hit point, sync, mickey mousing, accent, beat, downbeat, action scene, close-up
see: music/scene-recipes, music/orchestration, music/under-dialogue, music/cue-in-and-out, reels/pace-and-cuts
---
## Why
McMahon's general rule from film practice: more distance from the person bears more music; a close hand or an inside scene with talk needs less. Loud music on a close shot is pulled down by the mixer anyway.
## Do
- Write size as number of players, not as volume: one, three, all. All of them, once in the film: a second time is already less.
- Let size follow the scene: outside flight large, inside the cabin small, outside again large.
- Mark at most a few hard hits a scene. A section change is a stronger hit than a cymbal.
- Effect and music on one frame fight. Hayashi: in films the crash comes first and the melody opens a moment later; TV for children often puts both together.
- Keep the music musical: plan the turn from afar, so that the bar arrives there; do not drop a beat to catch a hit.
- Slow music under fast pictures (or the reverse) when the person inside feels otherwise.
## Avoid
- Following every step: comic, by intention only.
- "Epic" as a style word. Drums because the scene is dull.
- Hitting each cut: then music tells how the film was cut.
## Decide
- Frames per beat: fps x 60 / BPM; for a hit between beats shift the start of the cue first, tempo next.
- Two hits do not fit one tempo: keep the later, more important one.
## Example
Kite fight on roofs. Wide: full band. Close on the cut finger: only the hand drum. String snaps: effect alone, all music out for a beat. Kite drifts: flute, half a second late.
## With our tools
- `beats.py find`, then move the entry `at` = hit time - time of the wanted beat in the file.
- Smaller size from one take: `audio stems`, use fewer parts.
- MISSING: hit list in edit.json with a check of distance to the nearest beat.
## Checks
- Does size fall in close and indoor talk scenes?
- Are there no more hard hits than named in the spotting list?
- Does each great effect have its own moment?
## Sources
- [Film Scoring Concepts, Sean McMahon, Berklee Online](https://online.berklee.edu/takenote/5-film-scoring-concepts-to-know-for-your-first-movie-score/) (read in part): distance, inside and outside, dialogue. [Interview with composer Yuki Hayashi, Akihabara Film Festival 2024, Japanese](https://cinema.u-cs.jp/interview/aiff2024_miburo_hayashi/) (read): subtraction and delay. [Musical Accompaniment of Moving Pictures, Lang and West, 1920](https://archive.org/details/musicalaccompani00lang) (read), 5: full force once. [Principles of Orchestration, Rimsky-Korsakov](https://www.gutenberg.org/ebooks/33900) (read), IV: the ear bears the whole orchestra only for a short time. Frame formula: research/music.md.
