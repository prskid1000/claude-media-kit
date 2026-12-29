---
id: picky/ai-tells-film
roles: picky, camy, arty, soundy, cutty
formats: film, series, reel
steps: make, edit, sound, review, release
when: you hunt for what gives a live-action clip or scene away as generated
gist: Look first where nobody directed: people behind, hands between actions, the second after the line, the join, the room's sound; "too perfect" is itself a tell.
words: AI, generated, tells, uncanny, plastic skin, hands, eyes, background people, warping, too perfect, artefact, fake, giveaway
see: picky/blind-test, picky/ai-tells-still, picky/ai-tells-voice, picky/acting, picky/flow, scripty/ai-tells, picky/blind-spots, camy/micro-acting
---
## Why
Viewers do not check whether something is real; they look for a violation, and time gives them more chances. From one still to 8 s, detection rose from 58% to 75%; clips with people were caught more often than clips without. Newer models are harder: on silent 5 s clips of one speaker people found 53%. A joined scene with sound and story gives away more than any of these tests.

## Do
Look in this order; the order is [ours]:

| Where | Tell | Real one | Avoid by |
|---|---|---|---|
| Story | nobody wants anything | a will | `scripty/ai-tells` |
| Joins | each shot starts from rest | movement goes across | action running at both ends of each take, cut in motion |
| Rhythm | equal lengths, equal pauses | uneven | cut by interest |
| Listener | blank or nodding | small late reactions | give the listener a task |
| Sound | clean voice in no room, bed breaks at cuts | one room, near and far | one bed, same room on all voices |
| People behind | freeze, loop, melt, vanish and come back | errands of their own | none, or few with a task, out of focus |
| Hands | count, merging, grip without weight | pressure, fumbling | object already held; cut on the grip |
| Eyes | aimed past the partner, wander during talk, long close-up without a blink | hold the partner, blink on a thought | give a point to look at |
| Iris, teeth | iris grey or green for some frames; teeth a grid or one white bar | the same all through | `look.py face` on every close shot that speaks; cut before it |
| Lips and voice | mouth open too soon, shut while it is loud; worst at an open "aa" | open with the sound | `look.py face --voice` at the first word and one m, b or p; over 1 frame early or 2 late: move the picture in the cut |
| Skin, hair | wax, even light; hair blows in still air | pores, flaws, stray hair | texture and flaw in the asset |
| Physics | a thing changes colour or number while the eye is on the main event; liquid and cloth without weight | cause, delay | keep short, few things |
| Detail | signs, buttons, tools that mean nothing | made for use | plain surfaces, real object as reference |
| Picture | centred, shallow focus, golden light, slow push in | camera placed for a reason | a cause for each move |
| Between shots | cup, light, ring, age drift | stays | locked assets, one place |

**Four passes**: at speed; only the edges and the side events; only hands and eyes; sound alone. In an eye study those who missed the error had been looking elsewhere, at the main event. Then `look.py close` on doubts only.

**First second of a clip grown from a still**: look twice at how movement starts. Such clips were the easiest to catch in one 2025 test (79%; pure text to video 43%). A 2026 test with newer models found the reverse, clips from a still were the harder ones. So it is a place to check, not a verdict on the method.

## Avoid
- Calling every softness a tell. About a quarter of real clips are called fake; real landscapes half the time. Ask: would a real camera, lens or actor do this?
- Judging by picture polish or sound quality: right in about half the cases, and they made people too sure. Faces and bodies were the best cue (84%), background a weak one (58%).
- Curing by grain and blur over all: it hides texture, not behaviour.

## Decide
- Tell in an unimportant corner: crop, cover, cut earlier.
- Tell in the turn of the scene: remake.
- Same tell twice: write around it.
- Only seen when frames are stepped: note it, go on.
- Iris and teeth in a draft are a few pixels: cut around them, no new take. The final gets `look.py face` again and is refused for them.

## With our tools
Probably not yet avoidable, say it openly: long unbroken acting between two people; crowds; contact (embrace, fight, passing things); fine liquid; dialect and breath in Hindi and Bengali voices; the same face through extreme angles.

## Checks
- Do people in the background live on when the talk begins?
- Does one room sound run through all shots?
- Do hands press, slip and correct as with weight?
- Is there something imperfect that has a reason?
- After each line, does the mouth stop and the person go on thinking?

## Sources
- Davodi, Barrington, Farid, Cooper, Perceptual Judgments of Video Authenticity (Berkeley 2026), https://hfarid.org/downloads/publications/cvprw26a.pdf, 3.1 to 4: time, people, search for violations
- DF26 (2026), https://arxiv.org/abs/2609.07369, 6.1 and 6.5: 53% and 76%; clips from a still harder
- Sarfraz and others, Synthetic Realities (2025), https://arxiv.org/abs/2611.01990, 4.1, 4.2
- Shi and others, How do people watch AI-generated videos (2026), https://arxiv.org/abs/2602.03374: missed errors
- Chen, Goh (CHI 2026), https://arxiv.org/abs/2602.01284, 4.3: cues, on face swaps of known people
- Blinks and looks: `camy/micro-acting`. Table: [ours], from our failures
