---
id: critic/order
roles: critic, producer
formats: all
steps: story, script, storyboard, make, edit, sound, review, release
when: you are asked to judge anything and must choose what to look at and in what order
gist: Judge pull first, faults second: first the whole at normal speed as a viewer, then the joins, last the single pictures; no pass without named strengths.
words: review, order, steps, judge, start, checklist, gate, approve, what first, process, quality check
see: critic/dullness, critic/verdict, critic/flow, critic/compare-real, critic/refusal-notes
---
## Why
Our critic answered yes/no questions about hands and sweaters, all yes, and passed a dull film. The questions were right for a clip and blind for a film.

## Do
**At the script** (cheapest place to refuse): `critic/script-coverage`. A dull story stops here.
**At the animatic**: `critic/dullness`, with voices, before GPU time. Refuse again if it sags.
**At a take**: the shot's fixed questions, as your role file says. This never says anything about the film.
**At the joined scene**: `critic/flow`, then `critic/acting`.
**At the finished work**, in this order:
1. Say what you will not be able to judge: `critic/blind-spots`.
2. First viewing, whole, no stops, no notes on faults. Afterwards write from memory: the story in two sentences, what stays, where you drifted.
3. `critic/dullness`: the curve.
4. By format: `critic/short-jury`, `critic/episode-judge`, `critic/reel-judge`, `critic/anime-judge`, `critic/manga-editor`.
5. `critic/compare-real`: beside a released work.
6. Only now faults: `critic/ai-tells-film` or `critic/ai-tells-drawn`.
7. `critic/verdict`, `critic/refusal-notes`.
**Before release**: `critic/blind-test`.

## Avoid
- Beginning with faults: you will repair a film nobody wants.
- Reading script or intentions before the first viewing of a cut.
- Judging what you wrote, made or repaired.

## Decide
- Pull fails: stop, no list of small faults. It goes back to the writer or director.
- Pull holds, a fault breaks it: name at most three.

## With our tools
- `film.py animatic`, `look.py check`, `sheet`, `close`.
- MISSING: `film.py pick` stores answers for one shot only. There is no recorded verdict on a scene or a film, so `film.py deliver` cannot ask for one.

## Checks
- Did I see the whole before any part?
- Is the pull judged before the faults?
- Did I say what I could not check?

## Sources
- Matt Tabak (former studio executive), Script Coverage, https://screenwritingconsultant.com/blog/script-coverage/: coverage answers: is it worth our time (read)
- Short of the Week, Greatness: Why Good Isn't Good Enough, https://www.shortoftheweek.com/news/greatness-why-good-isnt-good-enough/: avoiding the bad does not make a film great (read)
- StudioBinder on Walter Murch's Rule of Six, https://www.studiobinder.com/blog/walter-murch-rule-of-six/: feeling outweighs all technical reasons for a cut (read)
- The order: [ours]
