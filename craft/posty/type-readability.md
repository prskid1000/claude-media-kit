---
id: posty/type-readability
roles: posty, cutty, inky, panely, picky
formats: all
steps: design, make, edit, release, review
when: Words are hard to read, too small, too thin, or fight with the picture.
gist: Test every word at the smallest size and shortest time in which it will be seen, on the busiest frame; brightness contrast at least 4.5 to 1.
words: readable, legibility, font size, contrast, thin font, text over picture, title too small, kerning, spacing, phone, safe area, Hindi, Devanagari
see: posty/type-choice, posty/indian-scripts, posty/film-titles, posty/logo, posty/poster, posty/props-and-papers
---
## Do
- Place first: a quiet, dark or bright part planned in the still. Then size, then weight.
- Brightness carries reading, colour does not: see it in grey. Measure: at least 4.5 to 1 against the ground, 3 to 1 for large words (from 18 pt, bold from 14), 7 to 1 is comfortable. Pure white on pure black glares; take both back a little.
- About one man in twelve (women: one in 200) confuses red and green: never let these two alone carry meaning.
- Two voices at most: one family for title and one for the rest; size and weight do the ordering.
- One step in size is not enough. Make big clearly big.
- Spacing: a good font is spaced already, so leave sentences alone. Large words a little closer, tiny words and capitals a little wider. Only in a logo or title of few letters look at each gap (A, V, T, L). Joined letters (fi) off when you space out.
- Lines broken by sense, not by width; no single word left over.
- Thin letters break in video, in small and on bad screens: medium weight or more. Yet on a screen light letters on dark look fatter than dark on light, on paper thinner: same family, one step lighter on screen, one step heavier in print, never below regular.
- Text lines of 45 to 75 letters on paper, 40 to 60 on a screen, about ten English words; space between lines 1.15 to 1.5 of the size, more for long lines and small size, 0.9 to 1 for a large title.
- Longest word and longest name tested first.
- Signs people see as cheap when wrong: curly quotes “ ” ’, not straight; 1990–95 with the longer dash; one space after a full stop; feet and minutes with straight marks. Straight quotes only where a typewriter or a phone made the text.
- Figures: a clock or table needs figures of equal width, else it trembles while counting. Inside a sentence old-style ones sit quieter.
- Large quote at the left edge: hang the opening mark outside the edge, so the letters line up.
- Moving picture: test on the first, brightest and last frame.
- Scripts with joined letters (Hindi, Bengali, Arabic): font that carries them, check joined forms and marks above and below, more line height.
- Leave edges free. Phones and players cover parts, lower third most in reels.
## Avoid
- Shadow, outline, box and glow all together. First a better place.
- Capitals only for sentences: words lose their outline and are read slower.
- Centre for more than three lines.
- Stretching a font.
## Decide
- Picture bright and restless: darken it softly below the words, or move the words. Only then an outline.
- Too much to read: remove words. Words cost more time than the maker thinks, for he knows them.
- Words and voice at once: same words, or silence for the words.
- Two languages: one leads, the other smaller, not both equal.
## Example
A name over a sunny sea does not hold. Not a black outline: wait 20 frames till the boat's dark side fills the left half, set the name there, and let it go when the boat has passed. It is readable because the time was chosen.
## With our tools
`words.py try 1344x768 title "..."` shows place and size on a plain blue-grey ground, not on your picture; so check the cut film or a `cover` at 360 px width and in grey. Captions: cutty. Letters come from code, never from the picture model.
Words against the ground, one picture: `media.py image contrast`. MISSING: the same for every frame of a clip.
## Checks
- Read by a person who does not know the text, once, at normal speed, on phone size?
- In grey: clear?
- On the brightest frame: clear, and 4.5 to 1 or more?
- At most two families, no thin weight?
- Joined letters and accents right in the rendered picture?
- Nothing important in the zones covered by buttons?
## Sources
- Google Fonts Knowledge (CC BY-SA), https://github.com/google/fonts/tree/main/cc-by-sa/knowledge : accessibility (contrast numbers, colour blindness), readability (word outlines, crowding), tracking, kerning, line height, line length, breaking the rules (light on dark), punctuation, numerals, language support (lessons read in full)
- Eric Demeusy (type.today), https://type.today/en/journal/eric-demeusy : avoid thin fonts, must work at each size (read)
- Sarofsky titles (Art of the Title), https://www.artofthetitle.com/title/captain-america-the-winter-soldier/ : simple graphics, strong readable type (read)
- Antenna, title logo 3 (Japanese), https://antenna-gds.com/blog/titlelogodesign3/ : simple forms for weekly print and small use, test on the art (read)
- [ours] order of tests and phone zones
