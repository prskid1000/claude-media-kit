---
id: critic/ai-tells-film
roles: critic, director, artist, sound, editor
formats: film, series, reel
steps: make, edit, sound, review, release
when: you hunt for what gives a live-action clip or scene away as generated
gist: Look first where nobody directed: people behind, hands between actions, the second after the line, the join, the room's sound; "too perfect" is itself a tell.
words: AI, generated, tells, uncanny, plastic skin, hands, eyes, background people, warping, too perfect, artefact, fake, giveaway
see: critic/blind-test, critic/acting, critic/flow, writer/ai-tells, critic/blind-spots
---
## Why
People find fakes less often than they think: in one test 52.6% of modern ones, on silent 5 s clips of one speaker. Time works against us: from one still to 8 s, detection rose from 58% to 75%, and clips with people were caught more often than clips without. A joined scene gives more away still: sound, story. Those who do find them say two things: "this breaks how things behave" and "everything looks too perfect".

## Do
Look in this order; that the first five decide most is [ours]:

| Where | Tell | Real one | Avoid by |
|---|---|---|---|
| Story | nobody wants anything | a will | `writer/ai-tells` |
| Joins | each shot starts from rest | movement goes across | longer takes, cut in motion |
| Rhythm | equal lengths, equal pauses | uneven | cut by interest |
| Listener | blank or nodding | small late reactions | direct the listener with a task |
| Sound | clean voice in no room, bed breaks at cuts | one room, near and far | one bed, same room on all voices |
| People behind | freeze, loop, walk to nowhere, melt | errands of their own | none, or few with a task, out of focus |
| Hands | count, merging, grip without weight | pressure, fumbling | object already held; cut on the grip |
| Eyes | aimed past the partner, no small jumps | search the face | give a point to look at |
| Skin, hair | wax, even light, no asymmetry | pores, flaws, stray hair | texture and flaw in the asset |
| Physics | liquid, cloth, smoke, steps without weight | cause, delay | keep short, hide the start |
| Detail | signs, buttons, tools that mean nothing | made for use | plain surfaces, real object as reference |
| Picture | centred, shallow focus, golden light, slow push in | camera placed for a reason | camera cause for each move |
| Between shots | cup, light, ring, age drift | stays | locked assets, one place |

**Still frame**, five questions: body (hands, eyes, teeth, limbs that merge)? finish (wax, one part sharper or brighter)? use (could this object work, is it held rightly)? physics (all shadows, each mirror)? culture (would these people do and wear this, here, then)?

**Clips grown from a still** were caught most in one test (79%; pure text to video 43%; older tools): there the first second and the start of motion deserve the closest look.

Method: once at speed, once with the eye only on the edges, once on the hands, once with sound alone. Then `look.py close` on doubts only.

## Avoid
- Calling every softness a tell. About a quarter of real clips were called fake in that test. Ask: would a real camera, lens or actor do this?
- Judging by polish or picture quality: the weakest cue in one test (right in under half the cases) and the one that made people too sure.
- Curing by grain and blur over all: it hides texture, not behaviour.

## Decide
- Tell in an unimportant corner: crop, cover, cut earlier.
- Tell in the turn of the scene: remake.
- Same tell twice: write around it.

## With our tools
Probably not yet avoidable, say it openly: long unbroken acting between two people with real listening; crowds; contact (embrace, fight, passing things); fine liquid; dialect and breath in Hindi and Bengali voices; the same face through extreme angles.

## Checks
- Do people in the background live on when the talk begins?
- Does one room sound run through all shots?
- Do hands press, slip and correct as with weight?
- Is there something imperfect that has a reason?
- After each line, does the mouth stop and the person go on thinking?

## Sources
- DF26: We Cannot Tell Fake From Real Anymore, https://arxiv.org/html/2609.07369v1: detection rates, conditions of the test (read)
- How do people watch AI-generated videos of physical scenes, https://arxiv.org/pdf/2602.03374: physics and stability; "everything looks too perfect" (read)
- Peter D. Marshall, notes on Judith Weston's Directing Actors, https://filmdirectingcoach.substack.com/p/take-3-my-notes-on-directing-actors-77d: listening as the root of flat scenes (read)
- Davodi, Barrington, Farid, Cooper (Berkeley 2026), Perceptual Judgments of Video Authenticity, results 3.1 to 3.3
- Sarfraz, Karim, Kim, Synthetic Realities (IASDR 2025), https://arxiv.org/abs/2611.01990, results 4.1 to 4.3
- Kamali and others, How to Distinguish AI-Generated Images from Authentic Photographs (Northwestern 2024), https://arxiv.org/abs/2406.08651, sections 1 to 5: the five questions
- Chen and Goh, Multimodal Strategies in Deepfake Videos Detection (CHI 2026), https://arxiv.org/abs/2602.01284, 4.3: which cues help
- The table: [ours], from our failures; its body, finish and physics rows agree with Kamali
