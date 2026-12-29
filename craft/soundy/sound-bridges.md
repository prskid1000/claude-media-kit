---
id: soundy/sound-bridges
roles: soundy, echoy, cutty, camy, scripty
formats: film, series, anime, reel
steps: storyboard, edit, sound
when: Two shots or scenes must be joined and the picture alone does not lead from one to the other.
gist: Let the next scene be heard before it is seen, or the last one linger; choose a sound that also says something about the change.
words: sound bridge, J cut, L cut, prelap, early sound, late sound, scene change, transition, join scenes, overlap, lead in, match sound
see: soundy/flow, soundy/silence, cutty/flow, tuney/cue-in-and-out
---
## Why
A bridge can run out of the old scene into the new one or arrive ahead of its picture. It stresses that two scenes belong together (Yale). An early sound also raises a small question that the next picture answers; that pull hides the cut.
## Decide
- Same place, talk goes on: overlap the voice.
- New place, same feeling: carry the bed or music out and let it die under the new bed.
- New place, a turn: bring the new sound in early, then cut on it.
- Past and present: let one sound change into another with the same rhythm, as Thom's mill shear turning into rail clatter.
- A voice of the past over the present (sonic flashback) makes a motive clear. Use it rarely.
- Shock: no bridge. Cut picture and all sound together, so the hole is felt. It works because the others overlap.
## Do
- Bring the early sound in low, as if from behind the picture, and reach full level at the cut.
- Pick a sound the first scene could almost contain. The viewer places it wrongly, then the cut corrects them.
- What grows slowly is taken as the same thing going on; what jumps is taken as new and turns the head. So glide in to hide a cut, start hard to mark one.
- Two places can share one sound: in Thelma & Louise clattering dishes join a restaurant and a kitchen, two lives under one weight.
- Let the old bed fade under the new for a moment longer than feels tidy.
## Avoid
- The whoosh at each change: it announces the cut that you want to hide.
- A bridge on every scene change. Three in a row become a trick.
## Example
A tailor cuts cloth. The snip of the scissors goes on, quicker, over her thoughtful face; cut: it is a barber's scissors around her son's ears. One rhythm, two places, and we know whom she thought of.
## With our tools
- Separate file: `"at"` earlier than the cut, `"in": 0.8`, `"out"`. From a take: `early`, `late` (seconds) in the clip.
- `media.py audio through --what wall` on the first part gives "heard from the next room"; put the clean version at the cut.
- Volume line inside one sound: `media.py audio curve F --points 0:-14,3:-14,4:0` (second:dB) before you lay it. It moves with the file: a changed cut needs a new one. MISSING: the same in edit.json.
## Checks
- Does the bridge tell something beyond "next scene"?
- Is the source seen or clear within a few seconds of the cut?
- Is there no whoosh that only covers a cut?
## Sources
- [Yale Film Analysis, Part 5: Sound](https://filmanalysis.yale.edu/sound/) (read): bridge, sonic flashback, nonsimultaneous sound. [Designing a Movie for Sound, Randy Thom, 1999, university course copy](https://people.willamette.edu/~gorr/classes/ids252/lectures/DesigningSoundRandyThom.pdf) (read): a sound that changes over a time border.
- [Sound Design, Barbara Flückiger, 7th ed. 2023, German](https://library.oapen.org/handle/20.500.12657/76523), chapters 8 and 10 (read in full): slow change against jump, the dishes.
- The decision list and the seconds are [ours].
