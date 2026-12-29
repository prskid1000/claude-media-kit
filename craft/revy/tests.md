---
id: revy/tests
roles: revy, kitty
formats: all
steps: review
when: A new feature brings its test, or an old test was changed
gist: A test counts only if it fails without the change; take the change away on a copy and look.
words: test, unit test, coverage, does it fail, regression, assert, mock, test quality, prove, all.sh, green, mutation
see: revy/look-for, revy/bad-inputs, revy/order, revy/repair-review, kitty/repair
---
## Do
1. On a throwaway copy take the feature out and run the new test. Still green = no test.
2. Then spoil the new lines one by one: turn a comparison, make an `if` never true, replace a call by `pass`. What nobody notices has no test. Begin with the refusals.
3. A survivor is a question, not yet a fault: some spoiled lines change nothing that matters (a print, a shortcut for speed).
4. Does the test ask for the promise ("no cut shorter than 0.4 s") through the command, as an agent uses it? Or does it repeat the code's own sum, or ask which inner function was called?
5. Real shapes: is the input built like a file the kit truly writes, including an old one?
6. For each "must stop when ..." one test that it stops, and that nothing changed on disk.
7. Alone, in any order, twice in a row: same result. No owner's files, graphics card, network, today's date, waiting time.
8. Readable at one glance: given, when, then; one behaviour; no loops or sums that need a test themselves. Its message says what was wanted, what came, for which input.
9. Each new branch once taken and once not; each loop with none, one and many.
10. What should have been tested and was not? From the promise you find missing code, from the code you find unasked branches. Do both.
## Avoid
- Counting tests or covered lines. Covered means it ran, not that anybody looked at the result.
- A stand-in for the very thing under test, or one kinder than the real thing: it must give the same errors, and stop loudly at what it cannot do.
- Asking "was it called?" where the file on disk could be looked at. That question fits only acts that go outside, like sending.
- A test that fails now and then. After a few people stop believing all of them.
- "Tested by hand" without command and output.
## Decide
| Case | Answer |
|---|---|
| new feature without a test | fault, unless it cannot be tested; then the reason in one line |
| repair of a single bug | no test of its own: fault seen before and gone after, old tests green. A new test for it is one too many |
| clean-up, repair or addition edits an old test | warning: an old test changes only when the promise changes. Which promise, who agreed? |
| only words changed in an instruction | no test; retell it (`revy/instructions`) |
| something heavy is replaced (ComfyUI, ffmpeg, web) | best the real thing in small; then a working small copy tried with the same tests as the real one; last fixed answers. Many fixed answers = the test proves little |
| needs a real render | slow test, run by hand, note date and result |
| new version of a step that makes files | old and new on the same input, compare. First old against old: that much differs by itself |
## Example
Trial on a copy, December 2026: `lint` in `craft.py`, 33 lines spoiled, 23 noticed. Nobody noticed when the checks for length, id, missing head field and empty section were switched off: these four want a test. `save` in `care.py`: 18 spoiled, 16 noticed; the two left do no harm with a second look (a folder made in advance, "nothing to save"). Earlier it could ignore red tests unnoticed; a test written after that trial closed it.
## With our tools
`sh kitlib/tests/all.sh` (touched areas), `all.sh full` (final state); a single bug gets at most a missing case in its feature's test; copy `kitlib` and `agents` to a temporary folder first.
`care.py spoil` takes refusals out one by one and lists those no test noticed; other changed lines you spoil by hand.
## Checks
- Was the test seen failing?
- Was each new refusal switched off once?
- Were old tests changed, and why?
## Sources
- [Zeller and others, The Fuzzing Book](https://www.fuzzingbook.org/html/MutationAnalysis.html), Mutation Analysis: spoiling code, survivors, coverage without checks finds nothing (read)
- [Software Engineering at Google](https://abseil.io/resources/swe-book/html/ch12.html), ch. 11, 12, 14: public ways in, unchanging tests, no logic, unsteady tests, old against new (read)
- [The same, ch. 13](https://abseil.io/resources/swe-book/html/ch13.html): real before small copy before fixed answers (read)
- [The Fuzzing Book, Code Coverage](https://www.fuzzingbook.org/html/Coverage.html): branches, promise and code (read)
- [Google, What to look for in a code review](https://google.github.io/eng-practices/review/reviewer/looking-for.html): will they really fail when the code breaks? (read)
- [ours] table, trial
