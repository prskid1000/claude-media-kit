---
id: reader/faults
roles: reader, keeper, producer
formats: all
steps: review
when: You want to know which mistakes reviews of the kit usually make
gist: The worst review is a quick "clean": it turns an unread change into a trusted one.
words: faults, review mistakes, rubber stamp, nitpick, missed bug, false clean, taste, beginner reviewer, too many comments
see: reader/order, reader/verdict, reader/tests, reader/look-for
---
## Do
| How it looks | Cause | Cure | Card |
|---|---|---|---|
| "clean" after two minutes | read only the changed lines | callers, old files, one bad input | `reader/order` |
| Ten remarks on names, bug missed | began with the surface | design and effect first | `reader/look-for` |
| Tests pass, thing broken | test asks for what the code does, not what it should | break the code, see the test fail | `reader/tests` |
| Same quarrel in each round | taste sold as fault | file, line, input, result, or leave it | `reader/verdict` |
| Reader repaired it alone | seemed quicker | writer repairs, you read | `reader/order` |
| Long change waved through | tired | ask for parts | `reader/order` |
| New rule contradicts old text | only code read | read the instruction files too | `reader/flow` |
| Nobody knows what was not checked | silence | say it in the verdict | `reader/verdict` |
## Avoid
- Passing because the writer sounds sure, or because the producer waits.
- Demanding perfection. If the kit is clearly better afterwards and nothing breaks, pass it and note the rest.
- "I would have done it differently."
## Decide
In doubt whether it is a fault: build the input. If it cannot be built in five minutes, report it as a doubt, not as a fault.
## Flow
Count your own misses: when a bug appears later, look up who read the change and which question would have found it. Add this question to `reader/look-for`.
## With our tools
MISSING: a list "found later" that connects an issue with the review that let it pass, so that our readers' questions improve.
## Checks
- Does the verdict name an input that was tried?
- Is every fault free of taste?
- Were instructions read as well as code?
## Sources
- [Google, The standard of code review](https://google.github.io/eng-practices/review/reviewer/standard.html): better, not perfect; facts over opinions (read)
- [Google, How to write review comments](https://google.github.io/eng-practices/review/reviewer/comments.html): speak of the code, explain why, mark weight (read)
- [SmartBear, Best practices for peer code review](https://smartbear.com/learn/code-review/best-practices-for-peer-code-review/): things left out are the hardest to find; lists help (read, toolmaker)
- [ours] table
