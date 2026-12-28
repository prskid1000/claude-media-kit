---
id: writer/scene-for-takes
roles: writer, director, continuity
formats: film, series, anime, reel
steps: script, storyboard
when: you turn a scene into pages that our clip model will play
gist: Write the scene as one continuous event with its cuts inside it, not as a table of one action and one line for each clip.
words: shot list, clip, take, 5 seconds, 15 seconds, one action per shot, multi shot, coverage, script format, H3
see: writer/flow, writer/dialogue, director/flow
---
## Why
Our tea film: 7 planned shots of 4 or 5 s, one action or one line in each, each action finished. In the later cut 7 of 10 shots last 3.5 to 5.5 s; in three real short films only 15 to 28% do [ours, measured by cut detection]. The even table was in the script before any clip was made. That is the "new animation every 5 seconds".

## Do
1. Write the scene as prose: what happens without a stop, with speech in it.
2. Mark **where the viewer's interest moves** (to a hand, to the listener). Those are the cuts. Lengths follow and will differ widely.
3. Group cuts into **stretches of unbroken time** of 4 to 15 s. One stretch is one take where the kit allows it.
4. Start each stretch in the middle of an action, end it before the action is done.
5. For each stretch write the state going in and out: hands, breath, mood, where they look.
6. Lines may cross a cut. The listener's face can carry the end of a line.
7. Keep one place, one light, two or three people for a whole scene.

## Avoid
- Tables with equal seconds. A row for each line.
- A thought as an action ("realises"). Write the visible part.
- Several difficult actions at the same moment in one stretch: contact, pouring, handing over. Put the hard one just before or after a cut.
- Naming what must stay outside the picture; the model draws it.

## Decide
- Scene carried by talk: 1 or 2 long takes with cuts inside, plus one or two inserts.
- Scene carried by action: shorter takes, each with one difficult thing.
- 15 s joined take: about 27 spoken words fit, by the tests in research/film.md 2.1.

## Example
Stretch A, 11 s, three cuts inside: Noor is already winding wool from Dida's hands. Wide; close on Dida's thumbs, which stop; Noor, still winding, "You've gone tight." / stretch B, 6 s, one shot: Dida lets the wool slip and does not pick it up / insert, 1.5 s: the ball rolls out through the door. Lengths 11, 6, 1.5, not 5, 5, 5.

## With our tools
- MISSING: `film.py` writes one shot into a clip; a take with several cuts needs a scene file with cut times (a fix is being tested). Until then plan long single takes with moving people, and inserts.
- `film.py animatic` with real voices shows the lengths before any GPU time.

## Checks
- Do the lengths differ clearly, with no three neighbours alike?
- Does any stretch start or end with people standing still and done?
- Is the state in the same as the state out before it?

## Sources
- Satyajit Ray interviewed by James Blue, Film Comment, https://www.filmcomment.com/article/interview-satyajit-ray/: speech and action together; choosing and cutting make it art (read)
- David Mamet, memo to the writers of The Unit, https://nofilmschool.com/2010/10/david-mamet-drama-a-memo-the-unit-writers: write what they literally do (read)
- OpenMicroDrama, How to Write a Micro Drama Script, https://openmicrodrama.com/guides/writing-a-micro-drama-script: write only what a video model can show; name the reaction (read)
- Measurements: D:/Media/work/reference/_measure, 28 Dec 2026, credits included; ten shots of ours are few [ours]
