---
id: reader/tests
roles: reader, keeper
formats: all
steps: review
when: A change brings a test, or claims that it needs none
gist: A test counts only if it fails without the change; take the change away on a copy and look.
words: test, unit test, coverage, does it fail, regression, assert, mock, test quality, prove, all.sh, green
see: reader/look-for, reader/order, keeper/repair
---
## Do
1. On a throwaway copy take the repair out and run the new test. Still green = no test.
2. Then break the new code in one sensible way (turn a comparison, return nothing). Does any test notice?
3. Does the test ask for the promise ("no cut shorter than 0.4 s") or only repeat the code's own sum?
4. Real shapes: is the input built like a file the kit truly writes, including an old one?
5. The refusal side: for each "must stop when ..." one test that it stops, and that nothing was changed on disk.
6. Independent: no owner's files, no graphics card, no network, no fixed date, no order between tests.
7. Its message must tell the next agent what broke.
8. Look at what the change should have tested and did not.
## Avoid
- Counting tests. One that fails for the right reason is worth more than ten that never can.
- A stand-in for the very thing under test.
- Loosening a test so that it passes. Ask: which promise was given up, and who agreed?
- "Tested by hand" without command and output.
## Decide
| Case | Answer |
|---|---|
| repair without a test | fault, unless it cannot be tested; then the reason in one line |
| only words changed in an instruction | no test, but try it with a fresh agent if it matters |
| test needs a real render | mark it as a slow test, run by hand, note date and result |
## Example
Repair: titles with two dots lost their end. Test: `name("a.b.mp4") == "a.b"`. Taken out: it fails with "a". Good.
(Invented.)
## With our tools
`sh kitlib/tests/all.sh`; copy the folder to a temporary place first.
MISSING: a run that takes each repair out by itself and reports tests that stay green.
## Checks
- Was the test seen failing?
- Is there a test for the refusal, not only for success?
- Is it free of the owner's files and today's date?
## Sources
- [Google, What to look for in a code review](https://google.github.io/eng-practices/review/reviewer/looking-for.html): tests are code; will they really fail when the code breaks? (read)
- [Google, The standard of code review](https://google.github.io/eng-practices/review/reviewer/standard.html): facts decide (read)
- [ours] table, steps 1 and 2 as fixed duty
