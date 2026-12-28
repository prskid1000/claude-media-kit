---
id: reader/flow
roles: reader, keeper
formats: all
steps: review
when: A change touches a chain of steps, or many small changes came one after another
gist: Follow one real item through the whole chain, from command to file to next command; most faults live between two correct parts.
words: flow, chain, integration, between scripts, handover, state, file format, step by step, end to end, consistency, pipeline
see: reader/order, reader/risk, reader/bad-inputs, keeper/flow
---
## Do
1. Choose one item: a shot, a page, an asset. Follow it: command, file written, who reads it, what is shown to the producer, what the next agent gets told.
2. At each handover ask: same name, same unit (seconds or frames), same meaning of empty, same order?
3. Old files: take one written before the change. Is it still read? A missing field must not mean "yes".
4. Interrupt it in thought: power off after half of the steps. What is on disk, what does the next start believe?
5. Two at once: two agents, or queue and command. Who wins, does a line get lost? Reading, changing and writing back needs one lock around all three. Do two locks wait for each other, does a long wait undo a good update?
6. The message to the agent is part of the chain. "ok" must mean that something was checked.
7. A setting, a model list or a patch is part of the chain: run the chain once with the real file, not only with the test's own. The cheapest check: start each command once with the real settings and see it answer.
8. The step was replaced: run old and new on the same item and compare what they write.
9. Does the outcome do what the user wanted, or only what was built? Ask at the last step, not at each part.
10. After several changes read the whole file or skill once in one go. Small additions make contradictions that no single change shows.
## Example
Change: `cut` accepts fades as frames. Alone correct. In the chain: the animatic still writes seconds; an old file with 0.5 becomes zero frames; the cut has no fade and prints "ok". Fault: file, line, input 0.5, result hard cut, no warning.
(Invented example.)
## Avoid
- Reading files in alphabetical order.
- Believing a comment that says who calls a function.
- Stopping at the border of one script.
## Decide
A fault between two parts: which side should be repaired? The side that broke the agreement: the giver if it wrote what was not agreed, the taker if it misread. No agreement written down = that is the fault; write it, then test the taker with a file the giver really made.
## With our tools
Grep over `kitlib`, `agents`, `skills`. `tests/test_film.py` goes from `cut` to `deliver` with small made clips.
MISSING: one test that goes the whole way in one run, `studio.py new`, shots, queue, `pick`, `cut`, `deliver`, each step fed only by what the step before wrote.
## Checks
- Was one item followed from first to last step?
- Was a file from before the change tried?
- Does every "ok" stand for a check that ran?
## Sources
- [Google, What to look for in a code review](https://google.github.io/eng-practices/review/reviewer/looking-for.html): see the change in the context of the whole system; things done at once (read)
- [Software Engineering at Google](https://abseil.io/resources/swe-book/html/ch14.html), ch. 14: chained tests, a short start with real settings, built against wanted, old against new (read)
- [Zeller, Asserting Expectations](https://www.debuggingbook.org/html/Assertions.html): agreement between caller and function (read)
- [OWASP Code Review Guide 2.0](https://owasp.org/www-project-code-review-guide/), race conditions: read, change, write (read)
- [ours] old files, break-off, waiting locks, example
