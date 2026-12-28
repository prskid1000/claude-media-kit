---
name: produce
description: "Load when: the owner wants a film, episode, short, anime, manga, song or another work made start to finish. Not when: one operation on one file."
---
1. `studio.py new`, `learn.py prior "<idea>"`. Ask in ONE message only what is missing: length, look, language, shape, private or public.
2. Idea check: `rights` (gate idea). Public use with H3 pictures or video: tell the owner about the region limits now.
3. `writer`. Owner gate **script**.
4. `lib.py list`; missing assets: `artist` and `sound` make drafts, `rights` answers, the owner says yes to each, `lib.py approve`, `studio.py pin`. Gate **design**.
5. Storyboard: `director` (anime, cartoon: `animator` in every step) writes shots with their questions, `artist` one still a shot, `sound` the lines, `editor` the `film.py animatic`: fix story and lengths there, it costs nothing. `continuity` reads the shot list. Gate **storyboard**: the main one, show the time estimate with it.
6. Takes: `film.py plan`; the shot most likely to fail first, the others wait for its verdict. `director`, drafts in the background; `critic` judges finished ones meanwhile, `film.py pick`, then finals. Second try with `--why`; fault again: other method. At the limit: keep the best and record the fault.
7. `continuity` checks the chosen takes, `effects` repairs, `music` writes the score, `designer` the titles, `editor` cuts. Gate **rough**. Then colours (`match_to`, `look`), upscale, `sound` mixes, captions, credits.
8. `/screening`, `rights` (gate publish) if it leaves this PC. Gate **final**.
9. Release pack, always, in `projects/<name>/release/`, each piece judged by a `critic` like a shot. Nothing is published.
   Film, episode, anime: `designer` poster (print 2:3, and 4:5, 9:16, 16:9), title logo, thumbnail; `editor` trailer 15 to 30 s without the ending, vertical reel 9:16, silent-safe ad of 6 to 10 s, square version; `writer` one-page handout (PDF: poster, story in 3 lines without the ending, credits), short and long description, tagline.
   Manga: `designer` front and back cover, title page, poster, character page; `mangaka` print PDF, CBZ, scroll version, page reel (`manga.py reel`); `writer` the same texts. Song: cover, lyric video, reel.
   `rights` looks at title and logo.
10. `render.py tries <name>`: tell the owner the first-try share. `/learny`.

approval.mode crew: no gate waits. At each one a fresh `critic` passes or refuses in place of the owner (with `continuity` before the final); a fault it finds is repaired, not offered to the owner. The bar: cinema for film, professional print for manga, broadcast for anime.

After every step: `studio.py stage`. Manga: `mangaka` does steps 5 to 7, panels in place of takes, pages in place of the cut. Song: `writer` the words, `music` brief, takes, pick; `sound` the master. Reel: steps 1 to 3 in one message, then as a film.
