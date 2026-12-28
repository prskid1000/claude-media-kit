# Inker: wishes for the kit
Checked against `kitlib/manga.py` on 28 Dec 2026: none of these exists yet. All without GPU, all in `manga.py`.

1. **Print and screen from one book. HIGH.** `manga.py book <project> --for print|screen`.
   Does: print = true two-level dots in the drawings, `dot` worked out from `inches` for 60 lines, `scale` 3; screen = no dots, flat greys. Letters stay sharp in both.
   How: in `screened` decide each final pixel by "wave above cut" instead of averaging four sub-pixels; today's half-dark edge pixels make a later cut fall anywhere from 33 to 45% for a 40% grey.
   Refuses: print without `inches`; dots in the screen version; `scale` under 2 with 60 lines.
   Test: flat greys 10, 20, 40, 60% come out within 1 point, only 0 and 255 in the art; the screen file has no dot pattern.
2. **Faces and masks free of dots. HIGH.** `"tone": {"faces": "clear"}` and per panel `"tone": false` or `"tone": {"dot": 5.6, "mask": "file"}`.
   Does: in heads smaller than a set height greys turn white or black; a hatched panel can stay without dots; near and far can have two dot sizes.
   Refuses: `clear` for a panel with people but no `heads`; more than two dot sizes in a book.
   Test: count grey dots inside the head boxes before and after; the box edge must not show; dots of neighbouring areas stay on one grid.
3. **Values on the critic's sheet. HIGH.** `manga.py values <project> [<page>]`.
   Does: strip of the pages in three greys; per panel the share under 30%, middle, over 80%; place of the largest dark and white; whether the hardest contrast touches the frame. Could sit in the mangaka's chapter strip.
   Warns, never refuses (night may be black): under 3% white on a page; two darks of nearly equal size; a panel far from its scene's mean.
   Test: a page drawn all dark must warn, one with a clear leader must not.
4. **Tone greys as a list. MIDDLE.** `"tone": {"levels": [0, 10, 20, 40, 60, 100]}` in place of `steps`.
   Why: `steps` 5 loses 10% and lifts 30% to 40; `steps` 10 allows ten greys where six should be.
   Refuses: more than eight, two closer than 8 points. Test: flat 10% gives 10% ink, 30% goes to the nearer level.
5. **Lint for dots and size. MIDDLE.** `lint` prints lines an inch (`width / inches / dot`), warns for print outside 30 to 70, under 5 px a dot for screens, and `scale` 1 with a fine dot. `slices` and `reel` refuse a toned page, because they resize it, and name the way out. The help example (`dot` 7) should say it is 32 lines at B5.
   Test: dot 7 says 32, 3.7 says 60; a reel of a toned book stops.
6. **Thin lines and closed gaps. MIDDLE.** `manga.py lines <project> [<page>]`: marks on a copy, in red, strokes under 3 px and gaps under 4 px (at 1600 wide; 0.3 and 0.45 mm by `inches`), with their share in heads and elsewhere.
   Warns only: far things may be thin. Test: a chart with lines and gaps of 1 to 5 px; only the small ones marked.
7. **Scene key. MIDDLE.** In book.json `"scenes": {"s1": {"light": "from the left, high, hard", "greys": {"coat": 40}}}`, a panel or page names its scene; the light sentence goes word for word into each prompt.
   Refuses: a scene name that is not there; words like no or without. Test: two panels of one scene hold the same sentence.
8. **Line, black and tone as separate files. LOW** until the drawing model gives clean parts. Would let a wrong grey be changed without a new drawing. Test: joined again, the parts equal the page within 1 of 255.
9. **Strokes by code. LOW.** Impact strokes, black flash, spatter, dry brush, rays cut out of tone, placed by mask. Test: tips tapered, bundles uneven, none inside a head box.
