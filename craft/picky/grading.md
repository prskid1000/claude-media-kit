---
id: picky/grading
roles: picky, matchy, bossy
formats: all
steps: story, script, design, storyboard, make, edit, sound, review
when: you grade one step (script, asset, voice, sketch page, page, pilot, scene) and the next step waits for it
gist: Look blind first, write what is there before any letter, let the worst answer count, and send every borderline pass to a second judge who has not seen the first.
words: grade, letter, rubric, jury, second judge, agreement, halo, order, borderline, rounding up, pass mark, step
see: picky/judge-check, picky/compare-real, picky/verdict, picky/blind-spots, picky/manga-editor, picky/script-coverage
---
## Why
Judges differ even when trained: examiners who ranked the same essays agreed with their chief at only about 0.6. What makes a verdict firm is several independent looks, a shared picture of "good" and "just not good enough", and a check of the judge. No clever scale replaces these.

## Do
1. **Cold.** You did not make it, and you know neither the tries, nor older grades, nor who made it.
2. **Blind.** Ours and the real one as A and B, then a fresh judge with the sides changed. Ask: which would you go on with? which is the made one, by what place? A choice that flips with the sides is a tie. Alike in kind, size and language, or the words covered: else the board tells you which is ours.
3. **The real one first.** Answer each question for the real work, with its place, then for ours. The real one fails a question? The question is wrong or does not fit: report it, do not grade by it.
4. **Evidence before letter.** Per question: what is seen or measured, page, second or box; only then the letter. No place: no A and no B.
5. **One question at a time**, each as if the others did not exist. Beautiful light does not repair a wrong hand. Several pieces: one question over all pieces, then the next one.
6. **Letters** [ours]: A = it held against the real one in both orders. B = one weakness, named, that a viewer at normal speed would not notice. C = a viewer notices, and it can be mended. D = the idea or base is wrong. Between B and C is C.
7. **Not seen, not heard = "unsure".** It never counts as yes. Say which test would settle it.
8. The lowest answer counts. Never a mean: a strong picture would buy a dull story free.

## Decide
**A second judge, alone, without the first one's words** [cases ours]: script, pilot, each main character, last scene; any B; any unsure; any C given before that is a pass now; every fifth other pass.
- Both pass: open. Both refuse: mend.
- One passes, one refuses: stays shut. Each shows the place. Seen by both now: refuse. Still split: a third, fresh, decides; the split is written down.
- Do not talk until both have written. A public film fund works so: two experts mark alone, then agree on one mark, and a panel takes what they cannot settle.

**Pairs or letters?** Pairs to choose between versions and to find the distance to real work. Questions with letters to open a step, because they say what to mend. A true ranking by pairs needs about ten comparisons for every piece: too dear for one page.

**A fault, or only not my taste?** In a magazine's jury a work with clear faults went through because it had one strength no other had. Refuse for the missing strength first; a fault that costs the reader nothing is a note.

## Avoid
- "Beside the last version it is much better." The partner is the real one.
- Letting the judge who wrote the cure also give the pass. They check that the fault is gone; a fresh one grades.
- Asking judges again until one says yes on an unchanged piece.
- Judging ten in a row in the same order: in a song contest with drawn places later singers were ranked higher. Shuffle, and look at the first two again at the end.

## Example
Page 7, "is one panel clearly the main one?" Real: yes, lower left, about 40% of the page. Ours: two of equal size, top and bottom, the eye goes to the cup first. C: two main panels -> the cup to a third of its size. The drawing is better than on page 6; that is not asked here. [made up]

## With our tools
- `real.py <ours> <real> --blind`, then without `--blind` for the FLAG lines; `grade.py ask`, `grade.py give`.
- `real.py --blind` hides only the names. We tried it with our English page and a Japanese one: known at one glance, so nothing was proved.

## Checks
- Did I write the place before the letter?
- Would I give the same letter had I seen this one first?
- Is each B a weakness I could show to somebody?

## Sources
- Ofqual, Marking reliability studies 2017 (2020), Open Government Licence: agreement, anchors, several judges
- ETS, Best Practices for Constructed-Response Scoring (2021), 4.7, 4.8, 6.3: halo, hidden origin, third rating
- Kinnear, Jones, Davies, Comparative judgement (2025): ten comparisons a piece
- Zheng and others (2023), https://arxiv.org/abs/2306.05685, 3.4: both orders, else a tie
- EACEA, Guide for Experts, TV programming (2019), 4.6: two alone, then together
- Shonen Jump+ jury minutes 2019 (Japanese), https://rookie.shonenjump.com/etc/kaigi01_chorensai
- Antipov, Pokryshevskaya, Order effects in song contests (2017)
