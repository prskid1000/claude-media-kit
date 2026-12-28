---
id: revy/faults
roles: revy, kitty, bossy
formats: all
steps: review
when: You want to know which mistakes reviews of the kit usually make
gist: The worst review is a quick "clean": it turns an unread change into a trusted one.
words: faults, review mistakes, rubber stamp, nitpick, missed bug, false clean, taste, beginner reviewer, too many comments
see: revy/order, revy/verdict, revy/tests, revy/look-for, revy/repair-review, revy/instructions, revy/risk, revy/bypass, revy/bad-inputs, revy/delete
---
## Do
| How it looks | Cause | Cure | Card |
|---|---|---|---|
| "clean" after two minutes | read only the changed lines | callers, old files, one bad input | `revy/order` |
| Ten remarks on names, bug missed | began with the surface | design and effect first | `revy/look-for` |
| Fault comes back in another place | symptom repaired, revy asked no cause | cause as a sentence, search its brothers | `revy/repair-review` |
| Tests pass, thing broken | lines ran, nobody checked the result | spoil the lines, see a test fail | `revy/tests` |
| Old test was adjusted, promise gone | revy looked at scripts only | read changed tests first | `revy/tests` |
| Lock is good, another road is open | read the lock, not the roads | ten ways past it | `revy/bypass` |
| "Every line is there", nothing was compared | empty input not tried | run it with nothing | `revy/bad-inputs` |
| Second run or a wrong path wipes a file | deletion read only for the good case | empty list, link, output equal to input | `revy/delete` |
| Repair passes, new fault beside it | only the reported case tried again | read the new state whole | `revy/repair-review` |
| "clean" stands for a state nobody read | edited in between, newer state number taken | the state you read, else read again | `revy/verdict` |
| Agent obeys and does harm | revy knew the aim and read it in | let a fresh agent retell it | `revy/instructions` |
| Same quarrel in each round | taste sold as fault | file, line, input, result, or leave it | `revy/verdict` |
| New faults in every round | faults given piece by piece | read to the end, then answer once (a wrong design at once) | `revy/verdict` |
| Revy repaired it alone | seemed quicker | writer repairs, you read | `revy/order` |
| Long change waved through | tired | ask for parts | `revy/order` |
| New rule contradicts old text | only code read | read the instruction files too | `revy/flow` |
| Nobody knows what was not checked | silence | say it in the verdict | `revy/verdict` |
## Avoid
- Passing because the writer sounds sure, or because bossy waits.
- Demanding perfection. If the kit is clearly better afterwards and nothing breaks, pass it and note the rest.
- "I would have done it differently."
- Trusting a checking program as a reader. It finds patterns; it does not know what was meant.
## Decide
In doubt whether it is a fault: build the input. If it cannot be built in five minutes, report it as a doubt, not as a fault.
## Flow
Count your own misses: when a bug appears later, look up who read the change and which question would have found it. Add this question to `revy/look-for`; can a script ask it, then a check in the script.
## With our tools
MISSING: a list "found later" that connects an issue with the review that let it pass, so that our readers' questions improve.
## Checks
- Does the verdict name an input that was tried?
- Is every fault free of taste?
- Were instructions and changed tests read as well as code?
## Sources
- [Google, The standard of code review](https://google.github.io/eng-practices/review/reviewer/standard.html): better, not perfect; facts over opinions (read)
- [Software Engineering at Google](https://abseil.io/resources/swe-book/html/ch09.html), ch. 9, 11, 12: piecemeal answers, small changes, coverage, changed old tests (read)
- [Zeller, Introduction to Debugging](https://www.debuggingbook.org/html/Intro_Debugging.html): symptom repairs (read)
- [OWASP Code Review Guide 2.0](https://owasp.org/www-project-code-review-guide/), ch. 5, 6: limits of scanning programs, other places of the same hole (read)
- [Federal Plain Language Guidelines](https://github.com/GSA/plainlanguage.gov), Test: readers say "clear" and do something else (read)
- [ours] revy who repairs, rule in two files, the four rows on nothing, second run, new fault, state; the count of our own misses
