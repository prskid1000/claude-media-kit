---
id: critic/verdict
roles: critic, producer
formats: all
steps: review, release
when: you must decide pass, fix or reject for a scene, film, chapter, reel or script
gist: Good everywhere scores zero: pass only when something is great, nothing is weak, and you would put your name to it in front of paying viewers.
words: pass, reject, fix, score, decision, good enough, approve, standard, bar, recommend, consider, rating
see: critic/bar, critic/dullness, critic/refusal-notes, critic/compare-real
---
## Why
Film curators who see thousands of shorts found that their real enemy is not the bad but the good. They score five things: concept, emotion, craft, innovation, memorability. Weak takes a point away, good gives nothing, great gives one. Only a sum above zero is shown. A faultless, forgettable film ends at zero and is refused. That is exactly the case we let through. Of about 250 films a month they pass 17% to a second look and show 4%: a pass is an exception.

## Do
1. Score each: -1, 0 or +1, with the second, page or line that proves it. No proof, no +1.
   - **Concept**: could a viewer tell it in one line, and would they?
   - **Emotion**: what did it do to me, where?
   - **Craft**: picture, acting, sound, flow
   - **Innovation**: what have I not seen before?
   - **Memorability**: what is left an hour later?
2. **PASS** [ours, stricter than theirs]: sum +2 or more, no -1, all fixed questions answered yes, and `critic/dullness` and `critic/bar` passed.
3. **FIX**: sum +1 or better, and the weak points can be repaired without a new story. Name them.
4. **REJECT**: sum 0 or below, or emotion at -1. It goes to the writer, not to the shot.
5. **ASK**: only money, rights, privacy, deleting, publishing.
6. Split the judgement when useful: "script no, this lead yes, keep her".

Then the name test: a reader who recommends puts their own judgement on the line, so it is rare. Would you?

## Avoid
- Adding small yes-answers up to a pass.
- Pass because the tries or the time are used up. Then the honest word is "best so far, not passed, because ...".
- A softened standard after the third round. Read the first brief again.
- Harshness as proof of work: if it is great, say so plainly and where.

## Decide
- A single take: fixed questions only, this card does not apply.
- Torn between FIX and REJECT: imagine the fault gone. Would you now want to see it? No: reject.

## Example
Judged on the script only: reel, 12 s, a rain cloud follows a girl. Concept +1 (sun everywhere, rain on her alone, 0:00). Emotion 0. Craft 0. Innovation 0. Memorability +1 (flower sneezes the cloud out, 0:09). Sum +2, no weak: pass, if flow and tells hold.
Tea film. Concept 0, emotion 0, craft 0, innovation -1, memorability -1. Sum -2: reject.

## With our tools
- `film.py verdict <project> "concept +1 @0:04 why; ..." --strong ... --unseen ... --by critic`: `film.py deliver` asks for it, and again after each new cut.
- MISSING: the same for `manga.py book`.

## Checks
- Has each +1 its second or page?
- Is any part at -1?
- Would I show it unprompted to a stranger?

## Sources
- Short of the Week, The Curation Problem, https://www.shortoftheweek.com/news/the-curation-problem-how-to-do-submissions-right/: five attributes, -1, 0, +1, above zero is a yes (read)
- Short of the Week, Greatness: Why Good Isn't Good Enough, https://www.shortoftheweek.com/news/greatness-why-good-isnt-good-enough/: good follows the rules and is forgotten (read)
- Matt Tabak (former studio executive), Script Coverage, https://screenwritingconsultant.com/blog/script-coverage/: pass, consider, recommend; script and writer judged apart (read)
- Black List and Nicholl readers, Kinolime podcast 47 (transcript), https://blog.kinolime.com/articles/what-black-list-and-nicholl-readers-look-for-in-screenwriting-competitions-podcast: a recommend makes the reader feel something and stays (read)
