---
id: rights/design-compare
roles: rights, artist, designer, mangaka, critic
formats: all
steps: design, review
when: A character, costume, logo, poster or place design waits for its rights answer
gist: Look at the picture before any text, write what comes to mind, then compare feature by feature with the closest work and judge the sum.
words: similar, copy, looks like, character design, compare, originality, resemble, substantial similarity, known character, too close, infringement, reverse search
see: rights/references, rights/idea-title, rights/things-in-frame, rights/record, artist/order
---
Not legal advice.
## Do
1. Open the picture alone. Write in one minute: what does it remind me of? A brief read first makes you blind.
2. Describe it in neutral words and search these words with "character", "anime", "game", "comic", "mascot".
3. Take the closest three. Compare: outline, hair, face marks, clothes cut, colours, tool or weapon, pose, story role, name.
4. Judge in two passes. First take away what is free: the idea, the type, what each figure of this kind must have. Compare what is left, trait by trait. Then look once as a normal viewer with half a memory: same overall impression? One shared trait is a type; the same rare combination is a copy.
5. How strong is the known figure? The more it is drawn out (always the same body, habits, tool, manner), the wider it is protected; that holds for a car or a robot too. A vague one that changes each time is hardly protected.
6. For each trait called "common", name two other works that have it. Cannot: it is rare. Then say the strongest argument for a copy and the strongest against.
7. Test: cover the name. Would a fan of the closest work ask "is this ...?"
8. If too close, change what carries recognition: outline and main sign first, colour second. Moving a stripe is no change.
9. Look again at the finished set of views, in colour, with title lettering.
10. Write level, closest work with link, what was compared, what you could not search.
## Avoid
- Calling tropes copies: school uniform, spiky hair, round robot.
- "Nobody meant to copy": memory plays tricks, and in the USA copying without knowing it still counts. With a model the same: we cannot show that it never saw the work.
- Counting what is different. What was taken decides, not how much else is ours.
- Using a detector number as a verdict. Low similarity to one set of pictures says nothing about the rest.
- Uploading unpublished pictures to a search service: owner's yes first.
## Decide
Law asks different questions in different places. Japan: are the special features of the expression directly felt in ours, and did ours rest on it? USA: was it copied (known + alike), and was too much of the protected part taken, in the eyes of a normal viewer. India: does somebody who saw both get an unmistakable impression of a copy?
| Japan, state 26 Oct 2026 | Resting on the work |
|---|---|
| the user knew it, named it or put its picture in | yes |
| not known, but the model was trained on it | normally presumed; the user must show the opposite |
| neither | no: chance |
Nobody here knows the training data, so the second row is our case. No Japanese court had yet decided an AI infringement case squarely.
Clothes (USA): the cut of a dress is hardly protected; a pattern or emblem that could stand alone as a picture is, and a famous set of colours and marks can be a trade mark. One sheet serves all: sameness of special features, and what went in. Logos and marks ask another question: would people think it comes from the same house?
## With our tools
`lib.py rights`; look.py finds copies inside our own library only. Method notes: `research/rights.md`, design gate.
MISSING: picture search on this PC against a set of known characters; we depend on what the agent happens to know, and its knowledge ends.
## Checks
- Was the first impression written before the brief was read?
- Is the closest work named, even when far?
- Was the finished colour sheet judged, not only the sketch?
## Sources
- [Abe & Partners, Generative AI copyright litigation 2026, Japan](https://abe-legal.jp/en/news/generative-ai-copyright-litigation-2026): similarity and reliance, three cases, advice on records (read)
- [Duke, Intellectual Property casebook, 6th ed. (2024)](https://web.law.duke.edu/cspd/casebook/), ch. 12: characters, two-part test, unconscious copying; ch. 7: confusion of marks; ch. 3, 5, 11: uniforms and clothes (read in part)
- [Bunka-cho, Copyright Text Reiwa 8 (2026)](https://www.bunka.go.jp/seisaku/chosakuken/seidokaisetsu/pdf/94436101_01.pdf), ch. 13, page on AI (read, Japanese)
- [Raja Pocket Books v. Radha Pocket Books, 1996, judgment](https://indiankanoon.org/doc/1572079/): judging the sum with imperfect memory; a ban until trial, not a final judgment (read)
- [ours] first look without text
