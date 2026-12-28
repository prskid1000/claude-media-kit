---
id: reels/trailer-structure
roles: editor, director, writer, producer
formats: reel, film, series, anime
steps: story, edit, release
when: You cut a trailer, teaser or episode promo.
gist: A trailer asks one question ever more strongly and never answers it: strong opening, calm world, trouble, rise, stop, title.
words: trailer, teaser, promo, three act, cold open, escalation, montage, title card, stinger, spoiler, structure, cut a trailer, advert
see: reels/trailer-sound, reels/flow, reels/hook, music/cue-in-and-out
---
## Why
A trailer sells a promise. The Kinetic editor's one rule without exception is to resolve nothing; three acts (who and where; what stands against it; pressure) are his usual shape, though he knows trailers of one act. Lieu puts a cold open before them and then lets the energy fall, or the rise has no room.
Measured on 288 American trailers, 1970 to 2017: 138 s on average, 75 shots, about 9 changes of music, one text card. The build starts in the first third and the release lies in the last quarter; only about a quarter have a scene after the title. The large line climbs, but inside a part shots are often a list whose order could change.
### Our present trailers
The tea stall trailer runs seven shots in film order over 20 s with rain, no music, no rise, no stop. It is a short version, not a trailer.
## Do
1. Take the film apart: a list of lines, a list of pictures; see a smile as a smile, not as its scene. An editor fresh to the film does this better.
2. Name what it does best: face, talk, place, riddle. Lead with that.
3. Sum up each chosen line in plain words; order the sums until they tell a story; then put the lines back and drop doubles.
4. Lines first, as the spine: a few seconds each, taken clean before a blink or a look away; never cut so that the person says another thing than in the film. Then pictures over the joins.
5. Lay the music bed: often three pieces or parts, one for an act.
6. Line, picture moment, line, picture moment. No talk without a break.
7. Rise by pictures of growing size and shortening time; then stop.
8. Title. After it perhaps one last line or look that turns all.
9. Mark spoilers: the turn, the last third, the answer.
## By format
### Lengths
Proposals in research/series.md 6. Lieu: length matters less than pace, unless a platform sets it. One series tested 6, 15 and 30 s: the 15 s teaser of only the strongest moments, with the trailer's own shape, was remembered best. At 6 s: one thought, faces.
Teaser and trailer as a set: trailer-campaign.
## Avoid
- Scenes in film order as a digest. The turn as the best picture. Five cards of text: after three the thread is lost. Constant loudness. All tricks of the program.
- One join of a line and a picture from another scene may make a new promise. Allowed only if the film keeps it.
- Showing what was said, or promising what is not shown.
## Decide
- Weak story in pieces, strong look: one song, one act, mood. Hard theme: hint at it, be tactful.
- Text is quicker than three scenes for place and time; use it once.
- No film finished: a teaser with one picture and one sound.
## Example
Tea film. Open: hand closes over a key; he: "What are you hiding?" Calm: stall, rain. "Closed from tomorrow." Their jokes, quicker, drips louder. Her face, all sound out. Title. Then a lock turns, black. We never see whose door.
## With our tools
- `series.py teaser` gives candidates; order by hand. `"spoiler": true` in shots. Cards: `card`, `titles`.
## Checks
- Is one question named, and left open?
- Take one part away: is it missed? If not, leave it out. Is the part you call the peak the one most missed?
- Is there a quiet part before the rise?
- Would someone who saw the trailer still be surprised by the turn?
## Sources
- [The Art of First Impressions: How to Cut a Movie Trailer, Filmmaker Magazine, by an editor at Kinetic, school copy](https://lah.elearningontario.ca/CMS/public/exported_courses/ENG2D/exported/ENG2DU03/ENG2DU03/ENG2DU03A04/_teacher/filmmakermagazine.pdf) (read). [Basic Trailer Story Structure, Derek Lieu](https://www.derek-lieu.com/blog/2017/9/10/the-matrix-is-a-trailer-editors-dream) (read). [Editing a Trailer in Story Chunks, Derek Lieu](https://www.derek-lieu.com/blog/2019/2/9/editing-a-trailer-in-story-chunks) (read). [Good Transitions Make Great Trailers, Derek Lieu](https://www.derek-lieu.com/blog/2018/2/24/good-transitions-make-great-trailers) (read). Our own cut files, read 28 Dec 2026: release-trailer.json of the tea stall. After-title line: Lieu, as above. [The evolution of movie trailers, de Jonge, Tilburg 2019](http://arno.uvt.nl/show.cgi?fid=148018) (read): numbers, parts, take-away test, joined lines. [The Editor's Guide to DaVinci Resolve 20, Blackmagic](https://documents.blackmagicdesign.com/UserManuals/DaVinci-Resolve-20-Editors-Guide.pdf) (lessons 1, 2): lines as spine. [Playbook for Creative Advertising, Google 2017](https://www.thinkwithgoogle.com/_qs/documents/6165/_Playbook_for_Creative_Advertising_-UK-_DEx45cw.pdf) (part on lengths): 6, 15, 30 s; one case.
