---
id: cutty/choose-or-stop
roles: cutty, picky, camy, arty, bossy
formats: all
steps: make, edit, review
when: Several takes, stills or cuts of one thing lie there: which one, make more, or none of them
gist: Read the job first, compare the used seconds side by side, test the winner between its neighbours; the same fault twice ends the seeds, not the search.
words: choose, best of several, compare takes, variants, seeds, how many tries, when to stop, none good enough, make more, reject all, runner-up, selects, circled take
see: cutty/takes, cutty/priorities, picky/order, picky/compare-real, bossy/retakes, bossy/peak-first
---
## Why
Which is best, and is the best good: two questions. A row of weak takes also has a winner. And who looks without knowing the job picks the liveliest face, even where the scene needs a quiet one.
## Do
1. THE JOB, before any picture: what must the viewer know or feel here, which seconds are used, what stands before and after. One sentence. Not yet: old notes on faults.
2. FIRST LOOK: each whole, no stops, one line of feeling. Refused ones too.
3. OUT: whatever fails a "must" inside the used seconds. A fault outside them does not count.
4. SIDE BY SIDE: only the used seconds, the same second in one column. Then once more in the opposite order: late ones tend to score better.
5. TWO LEFT: put each between its real neighbours, 10 s before to 5 s after. The better scene wins, not the better clip [not tried].
6. SAY WHY in one sentence, with a second and against the runner-up: "2 over 3: at 1.4 she decides before she speaks". Only "fewer faults"? Then "None of them".
7. Somebody else passes it. Choosing and passing are two jobs.
## Avoid
- Finding reasons between twins. If you cannot point at the second where two differ, they are one take.
- More seeds because the choice is hard: then they are equal, take one.
## Decide
**Stop making more**
| Seen | Then |
|---|---|
| One passes and lives between its neighbours | stop, ordinary shot. Peak of the film: a set of 3 agreed beforehand, choose, stop |
| Same must fails twice | no third seed: change the method |
| Wrong place, side, count or who holds what | change after the FIRST: sketch, first or last picture, or split the shot |
| Odd finger, texture, one bad frame | a new seed is right |
| New ones look like the old | the still decides: change it |
| Three tries, none passes | stop and think, even if the queue allows more |

Cost of a good one = minutes per try / share that passes: 2 minutes at 1 in 7 is 14. Is a new still, a crop or a cut cheaper? Do it.

**None of them is good enough** when one is true:
- all fail the same must [this list: ours];
- the best is only the least bad: nobody can name a second worth keeping;
- the scene is as good or better without the shot;
- beside a real shot with the same job it falls off at once.

Then, cheapest first: shorter piece; the line over a listener or from outside the picture; another order; drop the shot; other method; the owner sees the best one with what is wrong. Never lower the question so that a take passes. A new JOB for the take is allowed: write new questions and have it judged again.
## Example
A woman's answer, take 3, refused: a snarl instead of cold. The line was then laid outside the picture, and 0.96 s of the same take, lips closed, head beginning to turn, passed under new questions.
Six takes of an old man, four nearly alike, two of them practically the same file: and still a reason was found to prefer one.
## With our tools
- `film.py trial <project> <shot> 3`: a set at once, only the seed differs. `film.py shoot --why "<wrong -> different>"`.
- `look.py sheet <take> --from s --to s` for each with the same numbers; `look.py board` for up to 16 stills; faces: `look.py face`, `look.py same`.
- In the scene: each take in a copy of `edit.json`, `film.py cut <project> <name>`, `look.py seams`.
- `film.py pick` passes or refuses ONE take; it does not compare. `real.py <ours> <real> --blind`, then `grade.py`: is the best good? C = mend, D = anew.
- Agents see frames, not movement: say so.
MISSING: rows of all takes at the same second; a warning for twins.
## Checks
- Was the job read before the first picture?
- Is there a sentence why this one beats the runner-up, with its second?
- Was the winner seen between its neighbours?
- After two equal faults: new method, not new seed?
## Sources
- [Orikawa, how OK and NG are decided (Japanese)](https://note.com/karufu/n/n6cf085058917): the best single take can lose to the one that joins better; OK is decided in the edit (read)
- [Negron on Project Hail Mary, 2026](https://borisfx.com/blog/aotc/): a fast version first shows what is missing (read)
- [Bhatnagar, Best-of-N (2026)](https://arxiv.org/abs/2611.33232), 1, 5, 6: people found a right picture among 3 for 76% of prompts without a position, among 8 for only 52% with one; a model that picks also lets its own mistakes pass (read; not our models)
- [Beyhaghi and Cai, Pandora's box (2023)](https://arxiv.org/abs/2308.12242), 1: stop when what you hold beats what another look is worth after its cost (read)
- [Antipov and Pokryshevskaya, order effects (2017)](https://doi.org/10.1017/S1930297500006288): later singers ranked higher in one contest, weakly in another; remedy: reverse the order (read)
- [ours] limits of two and three tries, the four signs, the ladder. Our verdicts to 29 Dec 2026: pictures passed at try 1, 2, 3: 11 of 110, 8 of 57, 6 of 28; at try 4 and 5: 1 of 20
