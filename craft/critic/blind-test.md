---
id: critic/blind-test
roles: critic, producer
formats: all
steps: review, release
when: before release, or when you want proof that nobody can tell ours from real work
gist: Hide one of ours among three matched real ones, let a fresh judge pick it and say by what; count over many rounds and trust only repeated, located tells.
words: blind test, turing test, distinguish, real or AI, pick ours, forced choice, indistinguishable, detect, fair test, control
see: critic/ai-tells-film, critic/ai-tells-drawn, critic/compare-real, critic/blind-spots
---
## Why
A critic who knows the origin finds what they expect: in an eye study people's looking followed their belief about a clip, not its truth. And people doubt real things too: in one large test 24% of real clips were called fake, and a community trained in spotting called real things fake more and more as the year went on.

## Do
**Prepare** (producer, or an agent that will not judge)
1. One *round* = 4 pieces: 1 ours, 3 real from different makers. Whole joined scenes of 20 to 60 s, or pairs of pages.
2. Match: kind (live, drawn, 3D), language or none, place and light, number of people, length to the second, size, frame rate, sharpness, loudness, compression. Remove titles, logos, burnt captions, page numbers. Run all four through the same last export.
3. Only openly licensed or lawfully held works. Leave out what the judge may know by heart; a model knows famous films.
4. Names A to D in random order, neutral file names, no metadata. Keep the key in a file the judge is not shown.
   The company changes the verdict: the same real voices were taken as human 81% of the time beside weak fakes, 62% beside good ones. So keep one set of real pieces for versions you want to compare.
5. Some rounds hold **no** piece of ours. Tell the judge that this can happen.

**Judge** (fresh agent or person who never saw our project)
6. Ask in this order:
   - Which would you go on watching? Rank all.
   - Do you recognise any? (Then drop that round.)
   - Which one is generated, or none? How sure, 50 to 100?
   - By what? Second and place, and what a real one would show there.

**Count**
7. With 4 pieces chance is 1 in 4; with 2 it is 1 in 2. We count as *told apart* (one-sided, 5% level) from [ours, calculated]:

| Rounds | 1 of 4: right | 1 of 2: right |
|---|---|---|
| 8 | 5 | 7 |
| 12 | 7 | 10 |
| 20 | 9 | 15 |
| 30 | 13 | 20 |

   Count also how often real pieces are accused. A judge who calls everything fake finds all of ours and proves nothing.
8. Below that means "not told apart in N rounds", never "indistinguishable". Few rounds prove little. Ten pieces of one film are not ten proofs.
9. A **tell** counts when two judges name the same place, or when it is named in ours clearly more often than in real ones. Repair that; make a new round with new real pieces.
10. Pull is judged as well: ours last in "go on watching" is a failure even if nobody detects it.

## Avoid
- Ours against masterpieces, or against bad ones. One pair and a cheer.
- Telling the judge what our usual faults are.
- Taking a sure voice for a right one: people were equally sure of real and fake.
- The same judge after they learned the answer.

## Decide
- Judge finds ours by genre, language or grain, not by a fault: the set was unfair; match again.
- Judges disagree: two or three votes were no better than one in a study of posts; four or more reasoned ones were (85%). Ask four or say "open".
- Judge names faults mainly in real pieces: too eager; do not act on that list.

## Example
Round 7: A real, B ours, C real, D real. "B, 80%: at 0:14 the man behind stops walking when the talk begins." Seen also in round 3. Tell confirmed: people in the background. Next task for the director.

## With our tools
- `tune.py control` hides planted faults in a good clip: use it to test the critic first.
- An agent judges frames and measured sound, not motion as seen. Its "not found" is weaker than a person's. No person looked: report "not tested by human eyes".
- MISSING: a command that matches, shuffles, keeps the key and counts; enough real pieces (`critic/compare-real`).

## Checks
- Were all pieces matched and exported alike?
- Did the judge know nothing about ours?
- Were there enough rounds for the claim made?
- Has each tell a second and a place?

## Sources
- DF26: We Cannot Tell Fake From Real Anymore, https://arxiv.org/html/2609.07369v1: real clips taken as fake 24%, fakes found 52.6%; short silent clips of one speaker only (read)
- How do people watch AI-generated videos of physical scenes, https://arxiv.org/pdf/2602.03374: looking follows belief; trust in "too perfect" and in physics (read)
- Elmas, Collaborative AI Detection in r/RealOrAI (2026), https://arxiv.org/abs/2605.24287, RQ1 and RQ3: growing false alarms, four voices
- Lavan and others, Voice clones sound realistic (PLOS One 2025), https://doi.org/10.1371/journal.pone.0332692, experiments 1 and 2: the company changes the verdict
- Chen and Goh, Multimodal Strategies in Deepfake Videos Detection (CHI 2026), https://arxiv.org/abs/2602.01284, 4.1: sureness
- Baseline probabilities for two-alternative forced choice, https://scispace.com/pdf/baseline-probabilities-for-two-alternative-forced-choice-3khglfwow3.pdf: very few trials per person make chance look like skill (only summary seen)
