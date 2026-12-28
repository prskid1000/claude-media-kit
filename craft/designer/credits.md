---
id: designer/credits
roles: designer, editor, producer
formats: film, series, anime, reel, song
steps: edit, release
when: You set opening names, end credits, a chapter card, a place line or a name line.
gist: Few names at a time, one place, one rhythm, checked against a list by a second person.
words: credits, end credits, credit roll, cast list, names, lower third, place and date, chapter card, scroll speed, thank you, licence line
see: designer/film-titles, designer/type-readability, designer/type-choice, producer/release-pack, rights/labels, critic/short-jury
---
## Do
1. Ask the producer for the list: spelling, order, languages, licence lines, AI line (card rights/labels). Copy, never retype from memory.
2. Order when nobody has agreed one [ours]: story and direction; cast or voices; pictures and design; sound, music (title, maker, licence); tools and licences as they demand; thanks; year.
3. Short film: three cards or one short roll. Festival version: under 50 seconds in all.
4. Time: read the card aloud slowly once, plus one second. Never under 2 s for one name. [ours]
5. Job small and quiet, name larger: the kit does this. The gap inside a pair is smaller than the gap to the next.
6. One typeface with the main title. Two languages: names in the same order on both.
7. Let the last sound run on under the first card, then music. The names end with the music, not after it.
## Decide
| Case | Recipe for `titles` in edit.json |
|---|---|
| One to three pairs | `{"kind":"credits","at":80,"to":86,"lines":[["Story","A. Name"],["Pictures","B. Name"]]}` : stands in the middle |
| Four pairs in one wide card | add `"scale":0.8`; more is refused |
| Long list | `"how":"roll"` and the time from below |
| Name of place or hour | `"kind":"lower"`, 3 to 4 s, `"small"` for the second line |
| Chapter | `"kind":"title"` over a living picture, number in `"small"` |
| Main title in own letters | SVG to PNG as `overlays` |

Roll time, wide 1344 x 768, scale 1: way = 768 + 187 x pairs, in pixels. Divide by 120 (5 pixels a frame, whole pixels do not shimmer): 10 pairs = 22 s, 20 pairs = 38 s. Each name is then seen for about 6 s. Faster than 7 pixels a frame is hard to read. [ours, counted from the kit's sizes]
- Standing cards or roll? Up to twelve names: cards, they can sit in pictures. More: roll.
- Reel, song online: credits in the text of the post; only what a licence demands in the picture.
## Avoid
- All names in one block at once: nobody is read.
- White on a bright living picture; a dark place in the shot or a plain card.
- Names on faces, on the last line of speech, or on the last picture before it has ended.
- Joke jobs, invented people, empty companies.
## Example
Film of 90 s, seven names. The last shot, an empty stair, stands on for 9 s. Three cards of 3 s, at the dark left wall: story and pictures; voices; music with its licence. The lamp on the stair goes out with the last card, and so does the sound.
## With our tools
The kit centres `credits`; a card at the side needs `overlays` with a clear PNG. `film.py cut` refuses what does not fit. Default letters: Segoe UI Semibold, Hindi and Bengali Nirmala UI, Japanese Yu Gothic UI.
## Checks
- Compared with the list, name by name, by another person?
- Each card read aloud in its time?
- Readable at 360 px width?
- Licence and AI lines there, as demanded?
- Do picture, music and names end together?
## Sources
- Jon Gann (festival programmer), https://reelplan.substack.com/p/reel-truth-why-was-my-film-not-selected-b97 : end credits of at most 50 s (read by another role)
- Graphic Design and Print Production Fundamentals (BCcampus, CC BY), https://archive.org/details/GraphicDesignAndPrintProductionFundamentals , 3.4 nearness, levels of type (read)
- Eric Demeusy (type.today), https://type.today/en/journal/eric-demeusy : legal order of names, type in the picture (read)
- [ours] times, recipes tried with the kit's own letters on 28 Dec 2026
