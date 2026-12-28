---
id: designer/type-choice
roles: designer, producer, editor
formats: all
steps: design, release
when: You choose a typeface or a second one, or a font looks wrong, cheap or from another age.
gist: Choose by three questions in this order: does it feel right for this story, has it all letters and weights we need, may we use it?
words: font choice, typeface, pairing, second font, serif, sans, family, weights, width, x-height, licence, period type, fake bold, missing letters, personality
see: designer/period-type, designer/japanese-type, designer/type-readability, designer/logo, designer/indian-scripts, designer/film-titles, designer/props-and-papers
---
## Do
1. Put the real words, not the alphabet, into five to eight faces. Read them aloud: who is speaking? The same sentence is a bank in one and a friend in the other.
2. Look for the age it recalls. Viewers know no names but know "seventies". For a sign inside the scene the face must have existed then; for a title the feeling of the time is enough.
3. Test the hardest text: longest name, accents, digits, quotation marks, Hindi or Bengali if needed. One missing letter is replaced by a strange font.
4. Tell apart capital I, small l, 1; O and 0; rn and m.
5. Weights: at least regular, bold, true italic. If the file has none, software slants or fattens by itself: swollen, narrow letters. Never use that.
6. Second face only when the first cannot do a job. First try size, weight, width, capitals. If yes: clearly different, but with one thing shared (height of small letters, stroke, age, or same maker). Nearly alike is the worst pair.
7. Equal number is not equal size: some faces look a quarter smaller at the same setting. Match by the height of the small letters.
8. A face drawn for large sizes has hairlines; use the text cut on phones and also on television, which from the sofa is as small as a phone.
9. Test for a badly made font: "To", "AV", "Ty" must tuck together; curves must be smooth when very large (many tiny straight pieces: traced by a machine). Hundreds of adjusted pairs are normal in a good one.
10. Keep the licence text with the project.
## Avoid
- Horror, western or brush face for more than the title.
- Falling in love with single letters; judge the word.
- Worn or handwritten font with the same scratches on each E: change to alternates or a sister cut, turn and resize a little.
## Decide
- Narrow space, long title: a narrow width, not a squeezed letter.
- Nothing fits: neutral face, and let place, size and moment speak.
- Second face and no idea: a serif with a sans; easiest are the serif and sans of one family.
- Age wanted: table in card period-type. Japanese: card japanese-type.
- Three lines should form a block (reel): same face in different widths, so all lines end together.
## Example
Lift story: title in a sturdy narrow sans like an old enamel floor plate; credits in the regular width of the same family. One family, two voices, and the shop sign on floor three stays the only brush letter.
## With our tools
The kit takes fonts installed in Windows, by name. Candidates side by side: `words.py cover <still> "<title>" --font "<name>" --out <name>.png` once for each, then `look.py board`. (`words.py try` has no font choice.) In the film: `font` in the title of edit.json. A wrong name or missing letters give a substitute without a word: look for the face you wanted. Open fonts (SIL OFL) with their licence file.
## Checks
- Was the longest and strangest real text tested?
- Any fattened or slanted fake?
- Can you name what the second face does that the first cannot?
- Is the licence file there?
## Sources
- Google Fonts Knowledge (CC BY-SA), https://github.com/google/fonts/tree/main/cc-by-sa/knowledge : modules Introducing type (weights, classes, alternates), Choosing type (checklist, emotion, width, pairing, x-height, optical sizes), Using type (authentic type, size) (lessons read in full)
- Graphic Design and Print Production Fundamentals (BCcampus, CC BY), https://archive.org/details/GraphicDesignAndPrintProductionFundamentals , ch. 5: signs of a poor font (read)
- [ours] five to eight candidates; reading aloud
