---
id: designer/indian-scripts
roles: designer, editor, inker, artist, critic
formats: all
steps: design, make, review
when: A title, caption, sign or paper is in Hindi, Bengali or another Indian script.
gist: The syllable is the unit, not the letter: never space, cut, enlarge or colour a part of it, and check joined forms in the finished picture.
words: Hindi, Devanagari, Bengali, Bangla, matra, conjunct, headline, shirorekha, danda, halant, joined letters, Indian font, two scripts, Marathi
see: designer/type-choice, designer/type-readability, designer/logo, designer/lettering, designer/props-and-papers
---
## Do
1. Get the exact words typed by someone who reads the language; not from a picture and not from Latin letters.
2. Font test with the hard words: रीट्वीट, शक्ति, हैं, गर्दन; রাষ্ট্র, ঝিল্লি, চাঁদ, হৃদয়. A poor font shows a small stroke below a letter where a joined form belongs; then the short i also lands in the wrong place.
3. Bengali: the moon-dot sits over the consonant, not over the vowel sign. Some fonts fail here.
4. Letters hang from a line across the top. Align by that line: large first syllable with small text (whole syllable, with an opening quote before it), or Hindi beside Bengali.
5. More room between lines than for Latin: signs stand above the line and below the letters. Begin at 1.4 and look for touching signs. [ours number]
6. With Latin beside it: match the body of the Indian letters to the small Latin letters, a trace higher, not to the capitals; then match stroke weight by eye.
7. Sentence ends with the danda (।). It never begins a line; most Hindi guides want no space before it, a space after. Some printers set a space on both sides: then keep it tied to the word. The double one belongs to verse and blessings; in Bengali it is rare.
8. Numbers: 20,00,000, not 2,000,000. ₹ stays on one line with its number. Native digits (२०, ২০) or Latin ones: one kind in a work.
9. Break lines between words. Within a word only between whole syllables, with a hyphen; it is rare, words are short. Pairs like माता-पिता have a hyphen of their own.
10. Quotes “ ” outside, ‘ ’ inside. Short forms in Hindi end with ॰, not a full stop. No line ends on “ ( and none begins with ” ) ! ? । %.
## Avoid
- Letter spacing. It tears the top line. You see it on some name plates and banners; for us only as a chosen effect, and then syllable by syllable.
- Slanted or fattened letters for stress, and underlining: not native to these scripts. Use size, colour, place or a word more.
- Animating letter by letter: vowel signs jump. Move by word, at least by syllable.
- Latin letters bent to look Indian, or Hindi dressed as Latin.
- Trusting a picture model with one single sign.
## Decide
- Bengali, warm or literary: a font with the small knots on the strokes (Noto Serif Bengali, Tiro Bangla). Modern and plain: without (Noto Sans Bengali, Baloo Da 2); some readers find these foreign.
- A stroke (hasanta) under a Bengali letter is not always a fault: some words and foreign names are written so on purpose. Ask the reader.
- Shape of joined letters differs from font to font (united or side by side): both right; keep one font through the work.
- Two languages in a title: one leads, the other clearly smaller.
- Changing a letter for a logo: change an end, a dot, the top line; leave what tells one letter from another, and let a reader of the language read it cold.
## Example
Title शक्ति, one word, two syllables: श and क्ति. Idea: the top line is a power cable, broken with a spark. The break stands between the two syllables, never inside क्ति; so the word is read at once, and the cable is seen after it.
## With our tools
`words.py try` and `cover` join letters rightly (tested with the words above, Nirmala UI). For a cover say `--font "Nirmala UI"`: without it the kit asks for Arial Black, and Windows chooses a substitute. A font that is not installed is replaced without a word: compare the picture with the font you wanted. Other drawing code must be tested first.
## Checks
- Are all signs there, joined, none below or above cut off?
- Is the top line whole?
- Does no danda begin a line?
- Has a person who reads it, or a second source, read the final picture aloud?
## Sources
- R. Ishida, Devanagari (Hindi) Orthography Notes, https://r12a.github.io/scripts/deva/hi : joined forms, font gaps, top line, spacing, emphasis, danda, numbers, initials (read in full)
- R. Ishida, Bengali Orthography Notes, https://r12a.github.io/scripts/beng/bn : joined forms, visible hasanta, fonts and knots, moon-dot, baselines, emphasis, line edges (all but the sound tables read)
- W3C, Devanagari and Bengali Layout Requirements (drafts), https://www.w3.org/TR/deva-lreq/ : syllable as unit, danda, underlining (read in full)
- [ours] logo changes, moving by syllable, example. No teacher of these scripts was found free: open
