---
id: producer/flow
roles: producer, director, editor, critic
formats: film, series, anime, manga, webtoon, reel, song
steps: all
when: The work comes back in good single pieces that do not feel like one film
gist: Give out scenes, not shots, and judge only joined scenes; pieces made and approved alone will never flow, however good each one is.
words: flow, continuity, disjointed, slideshow, clips, every five seconds, joined, whole scene, choppy, fragments, consistency, unity, jumps
see: director/flow, editor/flow, continuity/flow, producer/brief, producer/dailies, producer/tracking
---
## Why
Division of work is what breaks a film apart. In anime houses one job, the production manager, exists to connect the divided stages, and it only works if that person knows the content of every cut. In our kit each shot goes to its own job with its own prompt, so nobody holds the whole unless the producer does.
## Do
1. The unit of work is the scene. One director task = one scene with its question, its line of time, its light, its sound bed and the list of what passes from shot to shot.
2. One mind holds the show's look and feel from first to last page and answers when a scene drifts. In the kit that is the producer; do not leave it to six agents.
3. Approve no take alone. A take is "ok for now" until it was seen between its neighbours.
4. Make neighbours together: same place, same day, same light in one batch, drafts first.
5. Lay the sound bed under the scene before finals; a continuous sound shows which cuts are wrong.
6. Anime studios hand an animator a connected run of 10 to 15 cuts, a hard scene split smaller but still connected; single cuts picked from everywhere break it [ours]. With us the connected run is one take: 4 to 14 s with several cuts inside (`cuts` in the shot file).
7. Read all scene ends and scene starts in a row, without the middles. That is where the film falls apart first.
8. After every repair watch from the scene before to the scene after.
## Flow
Ask at each border: what does the viewer carry over it? A question, a look, a movement, a sound, a thing in a hand. If the answer is "nothing", the border needs a new plan, not a prettier picture.
## By format
- Manga: judge spreads with the page before and after.
- Song: listen from the last bar of one part into the next, never part by part.
- Series: end of episode n and first minute of n+1 in one sitting.
## With our tools
`film.py animatic` and `film.py cut` join drafts too: use them from the second finished draft on. `look.py seams` shows each join as a row of pictures with the loudness on both sides; `film.py lint` finds a jump over the line.
MISSING: a state "seen in the scene" per shot. `studio.py status` counts finished shots and so rewards single pieces.
## Checks
- Was this scene watched in one piece at full speed after the last change?
- Can you name what is carried over every cut of the scene?
- Does one written page say what all scenes share?
## Sources
- [AJA, Manual for anime production assistants](https://aja.gr.jp/jigyou/ikusei): ch. 4 and 5, scene assignment chart, 10 to 15 cuts a scene (read)
- [Sunrise, producer Kawaguchi on production work (Japanese)](https://www.sunrise-world.net/feature/feature.php?id=9110): production managers connect the divided labour and know each cut (read)
- [Scriptnotes 678, The on-set producer](https://johnaugust.com/2025/scriptnotes-episode-678-the-on-set-producer-transcript): one person who holds the show's look and feel while directors change (read)
- [ours] owner's rule: whole scenes, not single clips; the anime practice above agrees with it
