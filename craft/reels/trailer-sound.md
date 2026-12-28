---
id: reels/trailer-sound
roles: cutty, soundy, tuney
formats: reel, film, series, anime
steps: edit, sound
when: You build the music, stops, rises and line rhythm of a trailer or teaser.
gist: Build the trailer by ear first: music in sections, lines in its gaps, and a stop where the picture or word must land.
words: stopdown, stop down, riser, hit, braam, music bed, trailer music, accent, transition, silence before title, boom, dialogue trailer
see: reels/trailer-structure, reels/trailer-timeline, soundy/silence, tuney/size-and-sync, tuney/song-production
---
## Why
Lieu: remove the pictures and you would still hear a good trailer's sections; remove the sound and they are hard to find. A new editor lays one song and cuts pictures to it; the skilled one shapes the music to the story.
In 288 American trailers the music changed about nine times in 138 s, once in about 15 s; prize films least. "Change" counts another song, a break, or the same song at another strength: so not nine songs, but seldom one even bed. Changes were linked with the start of the release, not clearly with the other parts. One song is fine if it is taken apart and changes strength.
## Do
- **Stop**: a line sets up or asks; the music breaks off on a strong beat, or rings out in its echo; one effect or picture answers; a dry line; next piece starts.
- **Accent**: a small sound or picture after a line, as punctuation. Without it lines run together.
- **Rise**: growing sound on the last shot of a part, ending exactly on the first of the next. No fade of the picture needed.
- **Lines** as rhythm: speech has its own music; one trailer of Kinetic without score was built on it.
- Join two pieces in a stop, under a hit, or on a rise.
- Dip music under words: words tell what we know, music what we feel; a wrong piece changes the promise.
- Small can be strong: one clock tick with pictures on each tick (Rubino).
## Avoid
- Stops after each line: they lose force and seem to show too much. Fades to black in a row: viewers feel the pattern.
- The low brass blast and booms by habit. The stop on a word nobody understands.
## Decide
- Film quiet: use its own sounds as beat: drip, sewing machine, train. That is also our strongest way, as large orchestral music shows our tools most (tuney/tells).
- One piece only: thin it for act 1 by stems, whole in act 3.
## Example
Drip, every 1.5 s. Line. Drip into a glass (accent). Second glass, other pitch: a rhythm. Rain joins, then a drum on the same beat. "What are you hiding?" All out. One drip. Title.
## With our tools
- Order trailer music with clear sections and stops in the ABC score; or cut at bars (`beats.py find`) and lay parts as separate `sounds` entries with `from`, `seconds`, `out`.
- Echo tail: `audio through F --what hall` on the last bar as its own entry.
- Rises and hits: `sfx make`, one event cut out.
- MISSING: mute and level points on one music entry.
## Checks
- Pictures off: are the parts heard? (Read the entries: is there a change at each act?)
- At most two or three stops in a minute or more, one in 30 s? [ours]
- Does each stop answer a line?
- Is every word clear?
## Sources
- [Good Transitions Make Great Trailers, Derek Lieu](https://www.derek-lieu.com/blog/2018/2/24/good-transitions-make-great-trailers) (read): stops, rises, patterns. [Elevating: Advanced, Derek Lieu](https://www.derek-lieu.com/blog/2021/3/7/elevating-your-editing-advanced) (read): stops, accents. [Elevating: Intermediate, Derek Lieu](https://www.derek-lieu.com/blog/2021/1/10/elevating-your-trailer-editing-intermediate) (read): joining pieces. [The Basics of a Film Trailer Cue, Mike Rubino](https://www.reelcrafter.com/blog/the-basics-of-a-film-trailer-cue-by-mike-rubino) (read): sections, simplicity, tick. [The Art of First Impressions: How to Cut a Movie Trailer, Filmmaker Magazine, by an editor at Kinetic, school copy](https://lah.elearningontario.ca/CMS/public/exported_courses/ENG2D/exported/ENG2DU03/ENG2DU03/ENG2DU03A04/_teacher/filmmakermagazine.pdf) (read): speech as music. [The evolution of movie trailers, de Jonge, Tilburg 2019](http://arno.uvt.nl/show.cgi?fid=148018) (read): changes of music. [The Editor's Guide to DaVinci Resolve 20, Blackmagic](https://documents.blackmagicdesign.com/UserManuals/DaVinci-Resolve-20-Editors-Guide.pdf) (lesson 1): words and music.
