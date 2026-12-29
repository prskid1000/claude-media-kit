---
id: revy/repair-review
roles: revy, kitty
formats: all
steps: review
when: The change says it repairs a fault
gist: A repair is proven when its cause explains the fault, removing the cause removes it, and the same mistake was looked for elsewhere.
words: bug fix, repair, root cause, symptom, patch, special case, regression, came back, diagnosis, why did it fail
see: kitty/repair, revy/tests, revy/bad-inputs, revy/order
---
## Do
1. Ask for the cause as a sentence: because X, at Y happens Z. Two proofs belong to it: X is wrong by itself, and X makes Z. One alone is a guess.
2. Make the fault happen on a copy of the old state, with the reported input. Never seen failing = not known to be repaired. Make the input smaller while the same error stays (`revy/bad-inputs`).
3. Follow the value back: from the wrong output to the place where it was first wrong. The repair belongs there, not where it was noticed.
4. Whose fault? The caller broke the condition (repair the caller) or the function broke its promise (repair the function).
5. Bad data already on disk? The repaired script still reads yesterday's file. Who mends or refuses it?
6. Search the same pattern in all scripts. Someone who erred once in one way did it twice.
7. Does the script now stop this early and loudly, or do it right by itself? A single bug gets no test of its own; the old tests stay green.
8. It is slower or bigger than before: was it measured, before and after? No guess at the slow place.
9. Anything else in the change? Out: a repair holds only the repair.
## Decide
| You see | It means |
|---|---|
| `if name == "s07"`, one input treated apart, or the wanted answer written in | symptom hidden, cause alive |
| a wider `except`, a longer wait, a second try | same |
| a limit loosened, a test softened | a promise was given up: who agreed? |
| several small changes "to be safe" | nobody knows which one helped; ask for one |
| forgotten prints, commented lines | the writer was still searching |
| it works for one item and not for another | compare the two runs step by step; the first difference is a lead, not yet the cause |
| the second or third repair of the same place | the design is wrong there; ask for that, not for a fourth |
| "cannot repeat it" | no repair yet; better a message that tells more next time |
## Example
Fault: the film has no sound at the end. Repair: `cut` adds one second of silence. Reading back: the music file was measured in frames, taken as seconds. The silence hides it; the captions are still wrong. Verdict: symptom. Cause in the measuring place; two more callers have it.
(Invented.)
## Avoid
- Believing a repair because the fault did not come again once.
- Judging the cause from the error's last line only.
- Passing a repair whose cause you cannot repeat in your own words.
## With our tools
`care.py old <file>` shows earlier states of a production's file. The kit's git holds the last good state: `git bisect run` finds the change that broke it, on a copy, with a script that ends with 0 = good, 1 = bad, 125 = this state cannot be judged (will not start). Forget 125 and it names the wrong change.
## Checks
- Did the fault happen on the old state and not on the new?
- Do both proofs exist, wrong and causing?
- Were the brothers of the fault searched?
## Sources
- [Zeller, The Debugging Book](https://www.debuggingbook.org/html/Intro_Debugging.html), Introduction to Debugging: chain from mistake to failure, both proofs before a repair, similar places, signs of guessing (read)
- [Zeller, Asserting Expectations](https://www.debuggingbook.org/html/Assertions.html): conditions of caller and function, bad data that fails later (read)
- [Zeller, Isolating Failure-Inducing Changes](https://www.debuggingbook.org/html/ChangeDebugger.html): bisect with exit codes 0, 1, 125 (read)
- [Zeller, Reducing Failure-Inducing Inputs](https://www.debuggingbook.org/html/DeltaDebugger.html) and [Statistical Debugging](https://www.debuggingbook.org/html/StatisticalDebugger.html): smaller input, good run against bad run (read)
- [ours] repeated repair, measuring
- [Software Engineering at Google](https://abseil.io/resources/swe-book/html/ch09.html), ch. 9: a repair holds nothing else (read); that it brings a test of its own is their rule, not ours
