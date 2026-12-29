---
id: bossy/order
roles: bossy
formats: all
steps: all
when: You start a production or lost the thread of where it stands
gist: Spend the time where change is cheap: idea, script and moving storyboard; every later step only carries out what these already prove.
words: order, steps, workflow, start, pipeline, plan, gates, what next, process, production, begin, checklist, stage
see: bossy/tune-one-piece, bossy/flows, bossy/idea, bossy/script-gate, bossy/breakdown, bossy/schedule, bossy/animatic-gate, bossy/peak-first, bossy/green-light, bossy/dailies, bossy/retakes, bossy/test-screening, bossy/lock, bossy/release-pack
---
By need: `bossy/faults` (a production is late) · `bossy/notes` (you must tell a maker what does not work)
## Why
Money is given in stages, and after each stage a project may be dropped without shame. Finishing a weak idea is the dearest mistake.
## Do
1. Idea: the feeling at the end, who it is for, three similar works and what sets ours apart: `bossy/idea`. Title: `righty/idea-title`. **May stop here.**
2. Research question for scripty before the script: `rechy/order`.
3. Script in stages: one page of story, read aloud, rewrite, lock. A reader who knows only the page answers at 25, 50 and 75 % what he wants to know now, in a file of the project: `bossy/script-gate`. No answer: no design, no picture. **May stop here.**
4. Number the scenes. Breakdown, one row per scene: `bossy/breakdown`; mark peak and hardest thing: `bossy/peak-first`.
5. Plan backwards from the date, hours by weight, a tenth kept free: `bossy/schedule`, `bossy/budget`.
6. Crew talk: one page, what this film is and is not: `bossy/brief`.
7. Designs with a rights answer. List the 3 to 5 stills the release will need: `bossy/release-pack`.
8. Moving storyboard with voices and rough sound: `bossy/animatic-gate`. Last cheap place to change the story.
9. Green light, asked apart from taste: `bossy/green-light`. **May stop here.**
10. Hardest scene first, as a whole joined scene in drafts. Look at it before anything else is made: `bossy/flow`. ONE work at a time: ours had ten begun in two days and 52 seconds passed.
11. Whole scenes to one maker each; joined look daily: `bossy/dailies`, `bossy/tracking`. Repairs in rounds: `bossy/retakes`.
12. First cut without music, second with rough music, then people: `bossy/test-screening`, `bossy/tells`.
13. Lock, then speech, rooms, effects, music, colour, mix, titles: `bossy/lock`.
14. On a real phone: `gate.py phone`. Release pack, then rights for the place: `bossy/release-pack`, `righty/publish-map`. Festival wanted: `bossy/festival` BEFORE anything goes online, and which countries at step 1.
15. Archive in order. Look back: what cost most tries, what was refused, why nobody saw it earlier.
## Avoid
Going to pictures because the script "works on paper". Our tea film passed every technical check and was refused as dull [ours].
## By format
- Song: idea = hook line and feeling; storyboard = demo with a guide voice.
- Manga: storyboard = name (rough pages). The peak page is drawn first, not page 1.
- Series: steps 1 to 7 once for the season, then per episode: `bossy/series`.
## With our tools
`studio.py new`, `stage`, `approve`, `status`, `estimate`. The gates in the kit are script, design, storyboard, rough, final.
While it runs: `studio.py crew` (who works on what), `mail.py open` (questions without an answer), `mail.py log`; `story.py line <name>` (what happened), `studio.py title`, `mode`. A question came back: `studio.py answer`; a dispute about a thing nobody wants any more: `studio.py concede`; a mended fault: `studio.py fixed` by its judge. Before you pass a report on: `claims.py <name> "<report>"` (files, passes and jobs against the disk). What a second or page has cost: `story.py cost [<name>]`; how far off the times were: `studio.py estimates`. Before a risky turn of the plan: `story.py mark <name> <word>`; `story.py marks` lists them, `story.py back` returns.
MISSING: an idea gate in `studio.py`; today the first gate is the finished script.
## Checks
- Is the wanted feeling at the end written in one sentence?
- Was "stop" a real choice at steps 1, 3 and 9?
- Was the moving storyboard watched at full speed, with sound, before the first take?
## Sources
- [The Business of Film, Open University](https://www.open.edu/openlearn/history-the-arts/film/the-business-film/altformat-printable): week 2 stages of development, week 5 making (read)
- [Dermer, Short Film Pre-Production](https://openbooks.fitchburgstate.edu/preproduction/): ch. 11, 12 locked script, breakdown, schedule; stunts put at the beginning (read)
- [UGA MFA Film, production handbook](https://mfafilm.uga.edu/wp-content/uploads/2023/09/UGA-MFA-FTV_PROD-HANDBOOK_v10_REV_POTTER_06_26_23_NL-2.pdf): parts II, III, gates before spending, two cuts (read)
- [AJA, Manual for anime production assistants](https://aja.gr.jp/jigyou/ikusei): order from script to archive (read)
- [ours] the tea film; step 15's three questions
