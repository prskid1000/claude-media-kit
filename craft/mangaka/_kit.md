# Wishes of the mangaka for the kit
All in `kitlib/manga.py`, no GPU. Checked on 28 Dec 2026. Struck, exists elsewhere: `look.py seams`, `film.py verdict`, `cuts` in shot files. None of the wishes below exists yet. Numbers marked * are our starting values: set them on passed pages.

1. **The chapter at one look: `manga.py strip <project>`** (value: high)
   - Does: one picture `out/strip.png`: all pages small, as facing pairs in reading direction, page 1 alone, a mark at each turn. Under each: panels, words, texts, share of black, share of the largest panel. A total line for the chapter.
   - Refuses nothing. Notes: three pages in a row without a panel over 35% of the area; four pages with nearly the same panels and words (change under 20%*). Evenness may be meant.
   - Test: six made pages, four equal: one note; one page with a 60% panel among them: none.
   - Cards: rhythm, figures, name-review.

2. **Reveal after the turn** (high)
   - Does: panel key `"reveal": true`; book.json `"first": "single"` or `"pair"` sets which pages follow a turn.
   - Refuses: in `lint`, a reveal on a page that does not follow a turn. Note: an earlier panel on that page is larger. Not for scrolls.
   - Test: reveal in 003 refused, in 002 passes; with `"pair"` the reverse.
   - Cards: page-turn, double-spread.

3. **Framing and hold** (high)
   - Does: `shot` exists as free text; read distance and view out of it (long, medium, close; front, side, back, high, low, tilted); add `"hold": true`.
   - Refuses: `draw` on an empty `note` after the first panel. Notes: neighbours with same people, shot and view without `hold`; a scene of four panels without a long shot; more than two* high, low or tilted panels a chapter; nobody in full figure on a spread.
   - Test: three equal busts give two notes, with `hold` none; an old page without `shot` gives the same result as before.
   - Cards: camera, talk, flow.

4. **Scroll windows** (high)
   - Does: `lint` slides a phone window (width x 2*) down a scroll. `manga.py reel <project> --thumb` makes a silent clip of the strip passing through that window.
   - Refuses nothing. Notes: more than two panels and a bubble in a window (`"talk": true` allows three); ten equal gaps in a row, unless `"even": true`.
   - Test: strip with ten equal gaps noted, varied one not; the clip has the phone's shape and ends on the last panel.
   - Cards: webtoon-scroll, scroll-recipes.

5. **Path of the eye: `manga.py page <project> <page> --path`** (middle)
   - Does: a copy with a numbered line through the bubbles of `place.json`, heads as rings.
   - Refuses nothing. Notes: the line crosses itself, climbs back inside a row, or hops over more than half a page*.
   - Test: bubbles in an S: none; two swapped: a note.
   - Cards: eye-path, bubbles.

6. **Tall panel beside a stack; gap per row** (middle)
   - Does: a cell of a row may be `"stack": [panels]`; a page row may have its own `"gap"` (today only scroll rows have it); layout `tall-stack` in `plan`.
   - Refuses: overlapping shapes; the tall panel on the exit side without `"order_ok": true`.
   - Test: gaps measured 18 inside and 34 between; tall on the exit side refused.
   - Cards: panel-layout, eye-path.

7. **Strip of one person** (middle)
   - Does: `manga.py heads <project> --who <name>`: all measured heads of one person in one row, page and panel below.
   - Refuses: a person without measured heads, with the list of missing panels.
   - Test: two people on three pages give two strips with right labels.
   - Card: consistency.

8. **Scroll panels left and right** (middle)
   - Does: a scroll panel takes `"w"` below 1 and `"side"`; a picture may run behind several panels.
   - Refuses: a panel narrower than a third of the strip*. Test: left and right alternate, bubbles stay inside the strip.

9. **Sound words as shapes** (low, much work)
   - Does: a word bent on a line, growing letters, rough or double edge, cut by the panel.
   - Refuses: a word that covers a measured head. Test: shape follows the given line; `lint` still counts it.

**Small faults:** the help shows `"tone": {"dot": 7}`: at 1600 px and 7.17 inches this is 32 lines an inch, coarse; `research/manga.md` asks for 60, a dot of about 3.7. Correct one of the two. The rule that facing pages never share a layout is too strict: evenness before a peak is a tool.
