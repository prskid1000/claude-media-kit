---
id: producer/green-light
roles: producer
formats: film, series, anime, manga, webtoon, song
steps: design, storyboard, make
when: You are about to spend many hours of the graphics card on a plan
gist: Green light means "we can finish this well", not "we like it"; if it does not fit, change script, time and budget together.
words: green light, go, feasible, can we make it, scope, too big, approve budget, risk, start production, reduce, realistic
see: producer/budget, producer/peak-first, producer/animatic-gate, producer/script-gate
---
## Why
Taste and feasibility are two questions. In one film school the script is approved first by its teachers; the green light comes later, from others, only for safety and for being able to finish. Funded films go further: a guarantor outside the film checks script, plan and budget, then watches the work. In our kit one mind does both, so ask one after the other, and let a fresh agent who made nothing read the page.
## Do
1. First answer the story question (`producer/script-gate`). A dull film that fits the budget is still refused.
2. Put on one page, before the day of decision: seconds, shots, new designs, speaking shots, hard things, hours from `studio.py estimate`, free disk space, spare time.
3. Prove each hard thing with a test at draft size. "The model should be able to" is not a proof.
4. List what must come from the owner: money, consent, private pictures. Ask now, all at once.
5. If it is too big: cut places first, then people, then shots. Cut whole scenes before thinning each one [ours]. A useful frame for a first talking film, from a school: 6 to 8 minutes, three people, three places at most.
   Look at what the last film of this length really used (`render.py tries`), not at what it planned.
6. Write the way out: what will we do if the hardest shot fails after its tries?
7. Write the trip wire: at which overrun somebody else takes the decision. A guarantor of real films may take over a production that runs over without good reason; ours: a fresh `critic` decides stop, cut or go on when a scene has used one and a half times its hours [ours].
8. Say yes, no, or yes after this change. "Let us start and see" is a no.
## Decide
| Finding | Answer |
|---|---|
| Hard thing not tested | no, test first |
| Estimate above the time we have | cut scenes, then ask again |
| More than one unproven method | keep one; do the other in a study |
| No reserve left in the plan | no: a tenth stays free |
| Ending depends on the hardest shot | change the staging now |
## Avoid
Small studios fail by scope. Blender's small open film was set to about two minutes and four months, with few technical problems on purpose.
## Flow
The light can be taken back. After the joined drafts of the peak scene ask again: would we start this today? If a cold viewer does not care, go back to the script and keep the designs; do not repair pictures of a scene nobody wants. Hours already spent are no reason to go on. A stopped film gets a line on why, and its assets stay in the library.
## By format
Series: green light is for the season's shared parts and episode 1. Manga: number of pages, number of crowd panels, number of new places.
## With our tools
`studio.py estimate <tag> <size> <times>`; `care.py disk`.
MISSING: one command that turns a shot list into total hours with the usual share of repeats.
## Checks
- Is there a tested result for every hard thing?
- Is the plan B for the worst shot written down?
- Would we still say yes if everything took half again as long?
## Sources
- [The Business of Film, Open University](https://www.open.edu/openlearn/history-the-arts/film/the-business-film/altformat-printable): week 2, stages where a project may be dropped; week 6, completion guarantee, taking over a film that overran (read)
- [UGA MFA Film, production handbook](https://mfafilm.uga.edu/wp-content/uploads/2023/09/UGA-MFA-FTV_PROD-HANDBOOK_v10_REV_POTTER_06_26_23_NL-2.pdf): part II, limits of the second film, two separate approvals, file handed in ahead, what happens when it is not affordable (read)
- [Blender Studio, Announcing Pet Projects](https://studio.blender.org/blog/announcing-pet-projects-a-new-open-movie/): scope chosen small, few technical challenges (read)
- [ours] table and one-new-method rule
