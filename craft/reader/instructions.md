---
id: reader/instructions
roles: reader, keeper, producer
formats: all
steps: review
when: A change touches an agent, a skill, a help text, a card or a message of a script
gist: Let somebody who knows nothing say what he would do now; where that differs from the intention, the text is at fault, not he.
words: instruction, wording, skill, agent text, help text, unclear, ambiguous, misread, contradiction, plain language, documentation, prompt
see: reader/look-for, reader/flow, reader/order
---
## Do
1. Who reads it, when, and what must he do then? Text for two readers = divide it.
2. Each step: who does what, with a verb, in the order of doing. One action a step; what the script answers stands in the same step.
3. What must be there before step 1? It stands above step 1.
4. Force of the words: must = duty, must not = ban, may = choice, should = advice. "Is checked", "will be approved": by whom?
5. Main rule first, exception after it. Exception of an exception = write two rules.
6. One thing, one name, everywhere. A second name makes the reader look for a second thing.
7. "And/or", "etc.", "if necessary", "quickly", "properly": the writer left the decision to the reader. Ask for the number or the case.
8. A rule that stands in two files will differ one day. One place, others point to it. A pointer that leads to another pointer = fault.
9. Try each named command, as printed.
10. Test by retelling, for texts that lock something or start costly work: give the text to a fresh agent without your explanation and ask "what would you do now, and what not?" No question that yes or no can answer; never "is it clear?"; everybody says yes.
11. A new rule must earn its place: which mistake did happen, how often, what does it cost to remember it at every start? What a script can enforce or lint can find needs no sentence.
## Decide
| Case | Form |
|---|---|
| steps in time | numbered list |
| if this then that, more than two cases | table |
| breaking it does harm | lock in the script; the text only explains |
| short piece needed elsewhere | repeat one sentence, or point to it; not both |
| old text no longer true | delete it, no note "outdated" |
## Avoid
- Words cut until the meaning is gone. Short means fewer things said, not missing links.
- New words for common things, or common words with a new meaning.
- "Do not ... unless not ...". Say when he may.
- Passing a text because you understand it. You know the aim.
## Example
"Takes should be reviewed and approved before the final and/or release." Who, by what, which one? Better: "A `critic` passes each take (`film.py pick ... --by critic`). Only then start the final."
(Invented.)
## With our tools
`care.py lint` checks that named commands and files exist and the length. Meaning, order and contradictions are yours.
## Checks
- Can it be obeyed to the letter and still do harm?
- Does every step name who acts?
- Did you search the same rule in the other files?
## Sources
- [Federal Plain Language Guidelines](https://github.com/GSA/plainlanguage.gov), the whole guide: audience, active voice, must, conditions, same terms, if-then tables, cross-references, retelling test (read in full)
- [Software Engineering at Google](https://abseil.io/resources/swe-book/html/ch10.html), ch. 10: one purpose, needs first, every action numbered, one true place (read); [ch. 8](https://abseil.io/resources/swe-book/html/ch08.html): rules earn their place, tools enforce (read)
- [ours] a fresh agent as test reader; lock before text
