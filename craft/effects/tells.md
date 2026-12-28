---
id: effects/tells
roles: effects, critic, editor, director
formats: film, series, anime, reel, song
steps: edit, review, release
when: You check a finished clip or film for signs that a machine made it.
gist: Look at the seams of time: things that change when nobody touches them, clips that start and end, and grain that stands still.
words: AI video, tells, morphing, flicker, warping, seams, generated, real or AI, melting, distinguish, too smooth, physics, uncanny, artifacts
see: effects/recipes, effects/faults, effects/grain-lens, effects/edges, animator/tells, artist/tells, effects/flow
---
## Do
What a professional sees → cure. Last word: can we avoid it today?
Time
- Things appear, vanish or change behind a passing arm → compare first, middle, last; other part of the take; still place under the person. Mostly.
- Texture swims on walls, leaves, cloth → still ground, shorter, small sizes. Partly.
- Clip starts from rest and settles at the end → use the middle, act under way. Yes.
- Same length of all cuts → editing. Yes.
- All motion soft, slightly slow, as if in water → real speed by `speed`, hits, sound. Partly.
Matter
- No weight: foot slides, cup gives way, liquid stays level → end picture, short, contact outside the frame. Partly.
- Effect does nothing to its place: rain without splash, fire without light → cards. Yes, with work.
- Hands pass through things → close-up of the grip from another still. Partly.
Picture
- No moving grain at all (our clips hardly have any), or frozen grain, waxy after upscale → grain-lens. Yes.
- Black tone and sharpness jump from clip to clip → flow, `match_to`, whole-film `look`. Yes.
- Edge around a person of a new place → edges. Partly.
- Lamp trembles in brightness without cause → measure, choose other take. Mostly.
Sound
- Silence between clips, room changes at each cut → one bed. Yes; sound's card.
## Avoid
- Blur, heavy grain, old-film look over all, to hide. Viewers have learned to be suspicious of it. [ours]
- Showing the weak part long because it was hard work.
- Judging clip by clip only: many tells are between clips.
## Decide
- Seen at normal speed at first viewing: refuse or cut away before it.
- Seen on the second viewing off the middle: repair if cheap.
- Only by stepping: note.
- Cannot be avoided by our means: change the shot, not the standard.
## Example
Three rounds [ours]. 1: whole film, once, no stop, write only seconds where you felt something. 2: these seconds, slowly. 3: no sound, look only at the edges of the frame and the people behind. Most finds come from round 3.
## With our tools
`look.py check` for seams, stops and flicker, `look.py sheet` dense at the noted seconds, `look.py same`. Critic who has not seen the prompts.
MISSING: map of change in the parts that should stand still (background under a mask), as a heat picture for each clip.
MISSING: whole-film report: cut lengths, share of still frames, black tone and grain jumps at each cut.
## Checks
- Round 1: any second noted by a fresh viewer?
- Is every thing in the first frame still the same in the last?
- Do background people act, each by an own aim?
- Does weight arrive: foot, cup, body?
- Do two clips next to each other share black tone, grain and room sound?
## Sources
- Critique of AI animation (note, Japanese, one writer), https://note.com/koukoku_miruyo/n/n9ab04a2358ac : crawling grounds, changing traits, short clips help (read)
- Togetter, viewers on AI anime (Japanese, public comments, weak), https://togetter.com/li/2623782 : viewers' list of tiring motion (read)
- Compositing tech check (Compstart), https://compstart.pro/lessons/tech-check : neighbours, grain, black tone, exposure tests (read)
- Andrea Geremia, Supervisor notes, https://www.andreageremia.it/supervisor_notes.html : boiling, crunchy, floating as professional words (read)
- [ours] which tells we can avoid today; test again with each model
