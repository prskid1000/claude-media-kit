---
id: posty/film-titles
roles: posty, cutty, camy, soundy
formats: film, series, anime, reel, song
steps: design, edit, release
when: You make the main title, credits, chapter or end titles.
gist: The title is the first scene of the story, not a label: one idea, words big enough, starting and ending with something that happens.
words: title sequence, opening, credits, main title, title card, typography, opening titles, end credits, chapter, lower third, fade in text
see: fxy/moving-words, posty/credits, posty/ideas, posty/type-choice, posty/period-type, posty/indian-scripts, posty/type-readability, posty/logo, posty/flow, posty/order, toony/time-sheet
---
## Do
- Ask what the viewer must feel or know in advance. One symbol, one act, one place may say it. A title can also tell the time before the story.
- Write the themes in single words, make three to five directions, each with one idea. Choose by idea, not by finish.
- Decide where: over the first picture, after a first small scene, at the end. After a question is asked it has weight.
- Letters belong into the picture: behind a passing person, lit by its lamp, moving with the camera, or quite still against all motion. Choose one behaviour and stay.
- Tie the start to a sound or an act; do not start all on the beat.
- Moving words, name lines, logo motion: `fxy/moving-words`.
- Length as much as the idea carries. Read each name aloud slowly once: that is the least time. [ours]
- Colour sparingly; one strong one for one moment.
- Give perfect letters the picture's softness, grain and light, or they float on it. Large words tighter, small ones wider (not Hindi, Bengali).
- Order and size of credits follow agreements: ask bossy for the list, copy it, let another read it.
- End titles: same family of letters, calm, room for the music's end.
## Avoid
- White thin capitals, wide spaced, fade in, fade out, in the middle, over a drone picture. Everybody's title.
- Letters that fly, shine and burn. Hindi and Bengali moved letter by letter: signs jump; move words.
- Black card, name, black card, name: a stop each time.
- Words over faces, or over a line that is spoken.
## Decide
- Short film of a few minutes: title of a few seconds on a living picture; credits at the end.
- Series: opening that can be seen fifty times: rhythm and details to find; a short form too.
- Reel: words in the first second and no title at all.
- No idea: plain, well set type, right moment, silence. Better than decoration.
## Example
Story of a lift operator. Black, noise of a cable. A line of light opens from below: the gap of the lift door. In each floor gap we see one second of a life, and a name painted on the floor's edge. At floor seven no light. The title stands there. It lasts 24 seconds, and we already know the job, the house and that something is missing on seven.
## With our tools
`titles` in edit.json: `kind` title (middle), top, lower, credits; `at`, `to` in film seconds; `how` fade or none, credits also roll; `small` for a second line; `color`, `scale`, `font`. `words.py try 1344x768 title "..."` shows size and place on plain ground. Own drawn letters: PNG in `overlays` with `box`. Name lists and times: card credits.  letters behind a person: mask of the person as `overlays` or `layers`. Put sound first.
Words fixed to a place in a moving shot: `media.py video overlay --stick x,y,w,h --at s`; words behind a person: `video behind --text --mask`, mask by `video apart`. Is moving the right thing at all: `posty/moving-graphics`.
## Checks
- Say the idea in one sentence without "beautiful".
- Could it stand before another film? (refuse)
- Is each name readable in its time on a phone?
- Does it begin and end with something in picture or sound?
- Are names and order checked against the list by a second person?
## Sources
- Saul Bass on title sequences, https://medium.com/art-science/saul-bass-on-his-approach-to-designing-movie-title-sequences-47fd537c457b : made from the start of the film, one symbol, prologue, length as needed (read)
- Sarofsky titles (Art of the Title), https://www.artofthetitle.com/title/captain-america-the-winter-soldier/ : themes, many directions, one idea each, strong simple type, red kept rare (read)
- R. Ishida, Devanagari (Hindi) Orthography Notes, https://r12a.github.io/scripts/deva/hi : a syllable may not be split by effects on letters (read in full)
- Eric Demeusy (type.today), https://type.today/en/journal/eric-demeusy : 3 to 5 directions, no thin letters, legal order, type as part of the sequence (read)
