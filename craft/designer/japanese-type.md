---
id: designer/japanese-type
roles: designer, mangaka, inker, editor
formats: manga, anime, film, series, webtoon
steps: design, make, review
when: A title, cover, sign or caption is in Japanese, or Japanese and Latin letters stand together.
gist: Every sign fills an equal square and balances on its centre; no word spaces, no italics, no Latin habits.
words: Japanese, kanji, kana, hiragana, katakana, mincho, gothic, furigana, ruby, vertical text, tategaki, manga lettering, Japanese font, palt, two scripts
see: designer/type-choice, designer/type-readability, designer/logo, designer/manga-cover, designer/indian-scripts, mangaka/bubbles
---
## Do
1. Get exact words from someone who reads the language, with readings. Names of people and places may need an older or variant form of a sign: keep it.
2. Know the voices: kanji carry the meaning, round hiragana the grammar and softness, angular katakana foreign words, sounds, stress. The mix shows the reader where words begin, for there are no spaces.
3. Direction: upright, top to bottom, columns from right to left; or level, left to right as in Latin. One kind per text block.
4. Spacing: text runs square after square without gaps. In large titles kana look loose: use the font's own proportional setting (palt) or move them closer by eye. Do not space the line out as with capitals.
5. No baseline: align on the middle of the squares. A Latin word beside it usually must be a little larger, and moved until middles agree. [ours: size]
6. Punctuation is full width: 、。「」『』. Upright text needs the turned forms; a level bracket in a column is a sure sign of a foreigner.
7. Small readings (ruby) stand over the line, or at the right of a column: about half size. [ours: number]
8. More room between lines than Latin. Dense signs close up when small: test the sign with the most strokes at final size.
9. Break lines by sense; no line begins with 。、」 or a small kana. [ours]
## Avoid
- Slanted letters. Stress by 「」, dots beside the signs, katakana, weight, size or colour.
- A Chinese font for Japanese: same code, other strokes; readers see it at once. [ours]
- Latin letters made to look "oriental"; broken kana as decoration.
- Letters drawn by the picture model. One wrong stroke makes another word or none.
## Decide
- Mincho (thick and thin, small triangles): story, memory, fear, literature. Gothic (even strokes): loud, present, technical.
- Inside mincho: small inner spaces, brush ends = old, elegant; wide inner spaces, simple strokes = modern, better on screens.
- Point of balance high in the square: elegant; low: friendly, childlike.
- Schoolbook or a child's writing: a textbook face (gakusan), since print forms differ from handwriting.
- Two languages on a cover: Japanese leads for that market, Latin as a thin second line.
## Example
Title 二階の音 ("sound of the second floor"), mincho, upright at the right edge, four signs. の is light and leaves a hole: moved up by a tenth of a square, so the column reads as one stroke. Below, small and level: THE SECOND FLOOR.
## With our tools
`titles`, captions and `words.py cover` take level Japanese; cover breaks lines without spaces into equal rows. Without a font the film uses Yu Gothic UI; for a cover say `--font "Yu Gothic UI"`. Mincho: install an open one (Noto Serif JP, Shippori Mincho; sans: Noto Sans JP, M PLUS 1p). A font that is missing is replaced without a word. Manga pages: `manga.py`, readings as {漢字/かんじ}.
MISSING: upright text in `titles` and `cover`; make it as SVG and lay it on as a picture (`overlays`).
## Checks
- Is every sign from one Japanese font?
- Brackets and long sound marks turned in upright text?
- Densest sign clear at final size?
- Has a reader of Japanese seen the final picture?
## Sources
- Google Fonts Knowledge (CC BY-SA), https://github.com/google/fonts/tree/main/cc-by-sa/knowledge : Japanese basics, classes of Japanese type, setting Chinese, Japanese and Korean, language support (read in full)
- [ours] example; items marked above. No printed Japanese rule book was read
