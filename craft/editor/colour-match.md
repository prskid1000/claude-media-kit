---
id: editor/colour-match
roles: editor, artist, critic, continuity
formats: film, series, anime, reel
steps: edit
when: Light, skin or colour jumps from shot to shot inside a scene
gist: Match brightness first, then white and grey, then contrast, colour strength and skin, to a shot that holds the whole place.
words: colour match, color grading, jumps, different colours, white balance, exposure, skin tone, shot matching, cast, waveform, too green, brightness
see: editor/colour-numbers, editor/colour-look, editor/flow, continuity/light
---
## Why
A viewer reads a jump in light as another time or place. Clips from a model differ even with the same words, and they are finished pictures: little room to pull.
## Do
1. Cut locked, all clips same size and rate. Group the shots by place AND light: window side and lamp side of one room are two groups.
2. HERO of each group: a sound wide or medium shot that holds most of the light, people and place, looks like most of the others (least change), or is nearest to the wished look. Not a close-up, not simply the most beautiful.
3. Brightness: black, white, and above all faces.
4. Neutrals: first find a thing that truly is grey or white (wall, shirt, paper). Look at shadows and lights apart; a cast often sits in one only.
5. Contrast and strength of colour. Still "different"? It is usually the middle tones.
6. Skin: the same person must be the same in each shot.
7. Compare the SAME surface in both shots (ceiling, coat, floor, cheek). Leave out what only one shot holds: a window, a fire. Aim for the same relation of light, middle and dark, not for equal whole pictures.
8. `look.py seams`, then play the scene. Neighbours matter most; after a change of scene more difference is allowed.
## Avoid
- A look before matching. A look over the unmatched.
- Judging single shots, or only by eye: the last picture colours the next.
- Judging a clip by its first frame, or trusting an automatic match unseen.
- Making sunset, candle or night neutral or bright: there is no grey in them to find.
## Decide
- Few odd shots: change only them. Many: all to the hero. Every clip from another source: balance each one first, then the hero.
- Light changes during the scene (dawn): give the shots between a part of the correction, so that it moves in steps.
- Direction or hardness of light differs: no grade repairs this. Other take, or cut to something else between.
- One shot far off, crushed or burnt out: make it again from a still that already has the colours; or bring the others a little toward it.
- After the look one clip sticks out, bluer and darker than both neighbours: correct that clip, not the look.
## Example
Kitchen, five clips. The third is cooler and flat. Faces measure darker; lift brightness: half the difference is gone. Then warmth; then a little contrast. Now the fourth looks too red beside it, which it was all the time.
## With our tools
`"match_to": "s01"` for the film, `match: false` for a clip meant to differ, `look` per clip for the rest: what each does, its limits and how to measure one surface: `editor/colour-numbers`. A file with several places: one hero for all pulls night toward day; give the other places `match: false` and a `look`.
MISSING: `match_to` per place; shadows and lights apart; matching by a face or one shared surface.
## Checks
- Side by side: same person, same skin in every shot of the scene?
- Rows of `look.py seams`: is the light of picture 2 that of picture 3?
- No bands in sky and wall, no burnt faces?
## Sources
- Fissoun, The Colorist Guide to DaVinci Resolve 20, lesson 1 and 2: order, hero, neutral things, relation not equality, shared surfaces; 5: night; 7: groups, whole clip, steps between two lights, back to the clip after the look (read)
- [Frame.io Workflow Guide](https://workflow.frame.io/guide): hero from wide or representative shots, next scene next hero (read in part)
- [SkillVeris, Color-matching clips from different models](https://www.skillveris.com/blog/color-matching-clips-from-different-ai-models): order, neighbours first, limits of generated files (read)
- [CinApex, Shot matching](https://cinapex.pro/shot-matching-davinci-resolve/): contrast and middle tones as hidden cause (read in part)
- [Pushing Pixels, interview with colourist Norman Nisbet](https://www.pushing-pixels.org/2017/04/09/the-art-and-craft-of-color-grading-interview-with-norman-nisbet.html): varying hardness and temperature make continuity hard (read in part)
