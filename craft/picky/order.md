---
id: picky/order
roles: picky, bossy
formats: all
steps: story, script, storyboard, make, edit, sound, review, release
when: you are asked to judge anything and must choose what to look at and in what order
gist: Judge pull first, faults second: first the whole at normal speed as a viewer, then the joins, last the single pictures; no pass without named strengths.
words: review, order, steps, judge, start, checklist, gate, approve, what first, process, quality check
see: picky/grading, picky/bar, picky/dullness, picky/verdict, picky/flow, picky/film-form, picky/refusal-notes, picky/test-audience
---
## Why
Picky answered yes/no questions about hands and sweaters, all yes, and passed a dull film. The questions were right for a clip and blind for a film.

## Do
**At the script** (cheapest place to refuse): `picky/script-coverage`, `picky/bar` 1 to 3, then `picky/richness` on each scene. A dull story stops here.
**At the animatic**: `picky/dullness`, with voices, before GPU time. Refuse again if it sags.
**At each step that opens the next** (`grade.py`): `picky/grading`; a judge new to the kind first `picky/judge-check`.
**At the stills**, whole scene in a row, before any take: lips closed? feeling one step under the peak? action not begun? irises, hands right at full size? light like its neighbour? people as many as in the shot file?
**At a take**: first, beside the real partner, same size, names hidden (`real.py --blind`): which of the two is acted [not tried]? Is she alive? Then the shot's fixed questions.
**At the joined scene**: `picky/flow`, `picky/bar`, `picky/acting`, then `picky/film-form` when it is correct and still empty.
**At the finished work**, in this order:
1. Say what you will not be able to judge: `picky/blind-spots`.
2. First viewing, whole, no stops, no notes on faults. Afterwards write from memory: the story in two sentences, what stays, where you drifted, what you felt. Then ask of each feeling: what on the screen made it? A feeling is the start of a judgement, not its proof.
3. `picky/dullness`: the curve. A second viewing, with stops, only now: find the choices behind what you felt (`picky/film-form`).
4. By format: `picky/short-jury`, `picky/episode-judge`, `picky/reel-judge`, `picky/anime-judge`, `picky/manga-editor`.
5. `picky/compare-real`: beside a released work.
6. Only now faults: `picky/ai-tells-film`, `picky/ai-tells-voice`, stills and posters `picky/ai-tells-still`, drawings `picky/ai-tells-drawn`; words `scripty/ai-tells`, songs `tuney/tells`.
7. `picky/verdict`, `picky/refusal-notes`.
**Before release**: `picky/blind-test`; with people at hand `picky/test-audience`.

Through sheets and strips: `picky/looking`.
Measured in seconds, no card needed: `video bad-frames`, `flashes`, `drift`, `in-step`, `words-safe`, `versus`; `image cutout-check`, `twins`; `audio drift`.
## Avoid
- Beginning with faults: you will repair a film nobody wants.
- Reading script or intentions before the first viewing of a cut.
- Passing by frames and figures. They may refuse; a pass needs a person at normal speed, else write "not seen moving".
- Judging what you wrote, made or repaired.

## Decide
- Pull fails: stop, no list of small faults. It goes back to scripty or camy.
- Pull holds, a fault breaks it: name at most three.

## With our tools
- Cutty's animatic; `look.py check`, `sheet`, `close`, `seams` for every cut.
- What look.py missed and you or the owner saw: `tune.py miss <clip> <second> "<what>"`; `tune.py misses` tries them all again. A planted-fault copy where you named something else: a second look, then `tune.py real` or `unreal`.
- `film.py pick` stores the answers for one shot, `film.py verdict` the judgement of the whole cut; `film.py deliver` refuses without it.

## Checks
- Did I see the whole before any part?
- Is the pull judged before the faults?
- Did I say what I could not check?

## Sources
- Matt Tabak (former studio executive), Script Coverage, https://screenwritingconsultant.com/blog/script-coverage/: coverage answers: is it worth our time (read)
- Short of the Week, Greatness: Why Good Isn't Good Enough, https://www.shortoftheweek.com/news/greatness-why-good-isnt-good-enough/: avoiding the bad does not make a film great (read)
- StudioBinder on Walter Murch's Rule of Six, https://www.studiobinder.com/blog/walter-murch-rule-of-six/: feeling outweighs all technical reasons for a cut (read)
- Mariah Larsson, Film Appreciation, Critical Evaluation, and Scholarship (Alphaville 14, 2017), https://www.alphavillejournal.com/Issue14/Dossier.pdf: from "does it appeal to me" to "by what", and doubt about one's own gut
- Russell Sharman, Moving Pictures, ch. 2 How to Watch a Movie, https://uark.pressbooks.pub/movingpictures/: style works unseen, so it has to be looked for
- Pull before faults, and the place of each card: [ours]
