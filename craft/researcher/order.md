---
id: researcher/order
roles: researcher, producer, writer
formats: all
steps: story, script, design, storyboard
when: A question must be answered before a decision, or a script needs its world checked
gist: Start before the script, answer the question behind the question, and deliver things the crew can use, not a pile of links.
words: order, steps, workflow, research, start, brief, how to research, desk, question, plan, sources, fact finding
see: researcher/world, researcher/question, researcher/source-check, researcher/timeline, researcher/interview, researcher/observe, researcher/fact-sheet, researcher/pictures, researcher/india, researcher/tools
---
## Do
| Step | What | Done when | Card |
|---|---|---|---|
| 1 | Ask what the answer decides. True event: a test sentence that can turn out false | decision, least useful result and end are written | `researcher/question` |
| 2 | Look in `research/*.md`, library, older productions | "we have / we lack" | |
| 3 | One hour wide: an overview, the words of that world, names, three leads. Open sources first; most of it lies open | five search words nobody outside would know | `researcher/source-check` |
| 4 | Table of dates, people and holes; save each page on the day | each line has a source | `researcher/timeline` |
| 5 | Watch the work and the place, on film or in life | the chain of hands is written | `researcher/observe`, `researcher/flow`, `researcher/place` |
| 6 | Someone who did it: questions for the owner to ask | three things no book had | `researcher/interview` |
| 7 | Time, country, speech, food, pictures: the world sheet | district, year, class, season are fixed | `researcher/world`, `researcher/period`, `researcher/india`, `researcher/language`, `researcher/pictures` |
| 8 | Try to break what the plot leans on | two voices that did not copy, or marked LIKELY | `researcher/source-check` |
| 9 | Deliver one page: known, likely, invented, never, three gifts | a second reader opened the sources | `researcher/fact-sheet` |
| 10 | Red pencil on the script, two or three rounds; then design sheets, then the animatic | no open red mark | `researcher/faults` |

Steps 4 to 8 go round: a hole in the table sends you back to 3. Step 6 comes after reading, so that nobody is asked what a book tells.
Stay reachable in making: a new question gets an answer at once, or a time. Lasting facts go into the right `research/*.md`.
## Avoid
- Coming after the design: then truth is a repair.
- A lecture. The crew wants "she would sit on the floor, here is why, here is a picture".
- Changing the story. The writer owns it; you change moves, things, words, and warn when the ground itself is wrong.
- Waiting for the one closed source. Go a step sideways: who else has a copy, who else was there?
## Decide
How much? A reel: steps 1, 3, 9. A song: three true things from the place. A film: all. A series: all once, then 4 and 9 grow by episode. A model or tool: `researcher/tools` instead.
## With our tools
Agent `researcher` with web search and `WebFetch`; `series.py fact` for facts of the story itself.
/produce calls the researcher in step 2, before the script.
## Checks
- Did research start before the script was fixed?
- Has the finished script been read by the researcher?
- Does each delivery say what to do with it?
## Sources
- [Story-Based Inquiry, 2nd ed., M. L. Hunter, UNESCO](https://unesdoc.unesco.org/ark:/48223/pf0000396955): order of test sentence, open sources, table, people, control, ch. 2 to 5 and 8 (read)
- [Ethnography Made Easy, Guttman College](https://academicworks.cuny.edu/nc_oers/37/): watching before asking, chapters Observations, Interviews (read)
- [Todai Shimbun, Kuramoto on 時代考証 (Japanese)](https://www.todaishimbun.org/drkuramoto_20231228/): questions before the script, red pencil, versions (read)
- [Rekishi Kaido, Owada on 時代考証 (Japanese)](https://rekishikaido.php.co.jp/detail/7713): about three rounds with the writer (read in part)
- [GENSEKI, manga artist Sakaue on research (Japanese)](https://magazine.genseki.me/entry/itv_sakaue_20250812): the story sets priorities (read)
- [ours] which steps for which format
