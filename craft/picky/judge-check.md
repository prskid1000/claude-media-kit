---
id: picky/judge-check
roles: picky, bossy
formats: all
steps: review
when: a new judge begins, a new kind of piece is graded, everything passes, two judges disagree, or the owner refuses what was passed
gist: A judge is tested before being trusted: known good and known bad pieces come unmarked into the pile, and whoever passes a bad one or refuses a real one does not grade that day.
words: calibration, anchors, known bad, control, drift, lenient, severe, agreement, trust the judge, everything passes, shelf
see: picky/grading, picky/blind-test, picky/blind-spots, picky/faults, picky/compare-real
---
## Why
Steady is not right. Of 21 language models tested as judges, two gave nearly the same answers each time and still leaned strongly to one side of the board. Judges that see pictures can also mark without looking: with the picture replaced by black, their marks fell on average by less than a third of what they should. And they tend to like what their own model wrote: our scripts are written and judged by one family of models.

## Do
**The shelf** (one per kind: script, face, voice, sketch page, page, scene) [sizes ours, after 6 or 7 anchors in the exam study]
- 2 real, clearly good; 1 real, ordinary but published.
- 2 of ours the owner refused, his words kept apart.
- 1 just below the line: the most useful one, it shows where B ends.
- Choose pieces that are even in all respects. One brilliant and broken in turns teaches nobody the line. Two judges agree on each label; the owner's word stands above both.
- What the crew shows a judge as an example never serves as a test.

**Test before work**, at the start of a day, with each new kind, after about four hours
1. Four unmarked pieces from the shelf, mixed order, by the questions of `picky/grading`.
2. Passes a refused one: out for this kind. Refuses a real one: look which question did it.
3. One more set. Fails again: no grading that day, another judge.

**During work**: one known piece hidden among every ten to twenty; as we make few, at least one a day [ours]. The judge is told that such pieces exist, not when.

**Every month**
- Old grades again, without the old letter. Moved up: the bar has slid.
- Share of A and B for each judge and question. A question that never got a C asks nothing: sharpen it or drop it. A judge far above the others is lenient, until a look at the pieces says otherwise.
- Agreement: do not trust "85% the same". Where nearly all pass, two who never look agree nearly always. Count only the pieces that at least one of them refused.

## Decide
How much does a clean test prove? If no bad piece was passed, the true share let through may still be [ours, calculated, 95%]:

| Bad pieces shown | 3 | 6 | 10 | 20 | 29 |
|---|---|---|---|---|---|
| may still pass, up to | 63% | 39% | 26% | 14% | 10% |

So collect the results over weeks; three right answers are no licence.
- Two agents of one model are not two witnesses: they miss the same things. For script and pilot take another kind of proof as the second: a cold retelling, a measure, a person.
- The owner refuses what was passed: it goes on the shelf the same day, and the question that would have caught it into `grade.py`.
- All judges fail the same shelf piece: the label or the question is bad, not the judges.

## Avoid
- Obvious rubbish as the bad piece: everybody finds it.
- Telling a judge to be strict. That moves all letters down and sees no more.
- Changing the bar in the middle of a project without grading the older pieces again.

## Example
Shelf "page": two pages of a published volume, one plain page of the same, our two refused pages, one with a fine drawing and no main panel. A judge passes the last one for its lines: halo. He does it again with another set: matchy grades today. [made up]

## With our tools
- `tune.py control <good clip>` and `tune.py answer`: planted faults in clips. `tune.py checkers`: machine against picky.
- MISSING: the same for pages, scripts and voices; a list of grades by judge.

## Checks
- When was this judge last tested on this kind, and with what result?
- Has he ever refused a real work, or passed a refused one?
- Which question has never refused anything?

## Sources
- ETS, Best Practices for Constructed-Response Scoring (2021), 4.2, 4.6, 4.7, 4.9: anchors, tests, hidden known pieces, drift
- ETS, Monitoring Individual Rater Performance for the TOEIC tests (TC2-09): day test, second failure, four hours, lenient judges
- Norman, Rivera, Hughes (2026), https://arxiv.org/abs/2606.19544: steady but biased; agreement without chance
- Lee, Park, Im, MM-JudgeBias (2026), https://arxiv.org/abs/2604.18164, table 2, 4.3: marks without the picture, liking one's own
- Ofqual, Marking reliability studies 2017 (2020), 1.3, 2.3: how anchors are chosen
