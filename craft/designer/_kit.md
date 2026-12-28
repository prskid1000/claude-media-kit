# designer: kit wishes still true
Compared with the kit's code on 28 Dec 2026. None of these exists yet. Best first. Agent note, `look.py seams` and `film.py verdict` need nothing from here.

1. **A font that is missing or lacks a letter is refused.** `words.py` (`font`, `cover`, titles and captions). Value: high.
   - Now: `cover --font "No Such Font"` ends with success and another face. A cover without `--font` asks for Arial Black in every script, a Hindi or Japanese one is right only because the renderer swaps it. A film title in Yu Mincho, not installed here, comes out in a gothic face without a word (tried).
   - Do: find the font file by family name; read its letter table (fontTools); without a wish choose by script, as captions do. Say when bold or italic has no cut of its own.
   - Refuses: unknown name; letters missing (names them).
   - Test: unknown name refused; Hindi with Arial Black refused; Hindi with Nirmala UI and Latin with Arial Black pass; रीट्वीट and রাষ্ট্র drawn as before.
2. **Contrast number for words on the real picture.** `words.py try <size> <style> "<words>" --on <still|clip>` (today only a plain ground) and a line in `look.py check --words`. Value: high.
   - Do: with and without words; compare letters with the ring of pixels round them by the WCAG formula; clip: 5 frames and the brightest. Print the worst tenth and its time. Outline and shade count as ground.
   - Refuses: nothing; FLAG under 4.5, large words under 3.
   - Test: white on black 21; #777777 on white about 4.48, flagged; clip from dark to white: last frame named.
3. **`--font`, `--color`, `--scale` for `words.py try`.** Several names give a sheet, one row for each. Value: high, small work.
   - Now: `try` always takes the kit's face; candidates can only be compared through `cover`.
   - Refuses: as 1.
   - Test: two names give two rows that differ; one unknown name refuses the whole.
4. **State table by scene.** `film.py breakdown <project>`: rows people, clothes, things; columns scenes; cells `before` and `after`. Value: high for series, middle for a short film.
   - Refuses: nothing. FLAG a state that changes with no shot showing it, a state without a picture of its own, a garment that differs inside one scene.
   - Test: letter torn in scene 2, whole in scene 3: flagged; mended project passes.
5. **Proof sheet for proposals.** `look.py proof A.png B.png ...`: full, 160 and 120 px, grey, and as red-green blind people see it. Value: middle.
   - Refuses: nothing; no GPU.
   - Test: red letters on green of the same lightness vanish in the grey column; one row for each file.
6. **Upright Japanese in `titles` and `cover`.** Field `"upright": true`: columns from right to left, brackets and long marks turned. Value: middle (anime, manga covers).
   - Refuses: Indian scripts and long Latin text.
   - Test: 「二階」 upright has turned brackets; the same words level unchanged.
7. **Credits at a side.** `"place": "left|middle|right"` for kind credits; and the roll says its pixels a frame. Value: middle.
   - Refuses: text beyond the safe edge. FLAG a roll above 7 pixels a frame or a name seen under 4 s.
   - Test: 10 pairs in 22 s at 1344x768 pass, in 8 s flagged.
8. **Print cover and poster file.** `manga.py cover --trim WxH --pages N --paper-mm T [--bleed 3] [--band H]`: guides for back, spine, front, band, barcode; spine = N / 2 x T + cover. Value: low until something is printed.
   - Refuses: no paper thickness. FLAG art under 300 pixels an inch, words outside the safe area.
   - Test: 200 pages, 0.1 mm a sheet of paper: spine 10 mm.

Larger, other roles share them: a flat picture that rides on a moving surface with the hand in front; words that stay on a place in a moving shot or pass behind a person without handmade masks; a hand drawing turned into clean SVG; four-ink preview.
