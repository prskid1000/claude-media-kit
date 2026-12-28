---
id: editor/tells
roles: editor, critic, producer
formats: film, series, reel
steps: edit, review, release
when: The cut is nearly done and must stand unnoticed among real released films
gist: Use only the seconds that hold, break the even rhythm, give the scene one room and one light, then test blind.
words: ai look, tells, fake, generated, real film, compare, blind test, detect, seams, too clean, five seconds
see: director/tells, editor/flow, editor/rhythm, editor/sound-over-cut, editor/colour-look, editor/cut-point
---
## Why
Viewers look for violations, and more time helps them find some. The editor decides how long each picture can be examined and whether they are busy with the story meanwhile.
## Do
- Find in each take the second in which it breaks; end before it, with a story reason.
- Look at each shot three times: story; slow; everything but the main person.
- Hide the clip length: mix 1 s with 12 s; join takes where the action is one.
- Give imperfection of life: a word over a word, a step before the picture, a look too long.
- Room, distance and body in the voice: far is far. No voice without breath and place.
- Same grain and sharpness for all; one clip sharper than its neighbours stands out.
- Signs, screens and letters: by code (`titles`, `overlays`) or out.
## Avoid
- One long proud shot full of small breaks.
- Slow motion and music to give weight to nothing.
- Hiding everything by quick cuts: then nobody can care.
## Decide
- A break in the most important second: remake; no trick.
- A break at the edge: small crop, then grain.
- A break only we see after ten times: note it and go on.
## Example
Handshake: palms melt at 1.3 s. Use 0.4 to 1.1, cut to the older man's face, the dry sound of hands and cloth goes on, back to the wide as they let go.
## With our tools
The blind test: put 3 of ours among 6 real clips of the same kind, equal size and loudness; an agent or person who does not know says which are made, and WHERE they saw it. Fix what they name. Real clips only for this test; never into the film.
MISSING: this test as a command; a report of sharpness and grain per clip.
Probably not avoidable yet: long unbroken acting in close-up with speech; crowds; matching gesture from two angles.
Order: `look.py seams`, blind test, then `film.py verdict` by a fresh `critic`; in `--unseen` stands what nobody could judge.
## Checks
- Is each clip cut before its first break?
- Do lengths, rooms and sharpness not betray clip borders?
- Was the blind test done, by someone else, with sound?
## Sources
- [SI or Not, How to tell if a video is SI (reports Davodi et al. 2026, Shi et al. 2026)](https://siornot.com/blog/how-to-tell-if-a-video-is-si/): search for violations, longer viewing, where errors sit, too clean sound, three viewings (read; the studies themselves: only summary seen)
- [SkillVeris, Color-matching clips from different models](https://www.skillveris.com/blog/color-matching-clips-from-different-ai-models): grain as common texture (read)
- [ours] the editor's measures and the test; not yet tried on our films
