---
id: editor/colour-match
roles: editor, artist, critic, continuity
formats: film, series, anime, reel
steps: edit
when: Light, skin or colour jumps from shot to shot inside a scene
gist: Match brightness first, then white and grey, then contrast, colour strength and skin, to a shot that holds the whole place.
words: colour match, color grading, jumps, different colours, white balance, exposure, skin tone, shot matching, cast, waveform, too green, brightness
see: editor/colour-look, editor/flow, continuity/light
---
## Why
A viewer reads a jump in light as another time or place. Clips from a model differ even with the same words, and they are finished pictures: little room to pull.
## Do
1. Cut locked, all clips same size and rate.
2. HERO: a sound wide or medium shot that holds most of the light, people and place, looks like most of the others, or is nearest to the wished look. Not a close-up, not simply the most beautiful. Next scene, next hero.
3. Brightness: black, white, and above all faces.
4. Neutrals: wall, shirt, paper. Look at shadows and lights apart; a cast often sits in one only.
5. Contrast and strength of colour. Still "different"? It is usually the middle tones.
6. Skin: the same person must be the same in each shot.
7. Compare the SAME surface in both shots (wall, coat, cheek). Whole-picture measures of a wide and a close view must differ.
8. Play the scene. Neighbours matter most; after a change of scene more difference is allowed.
## Avoid
- A look before matching. A look over the unmatched.
- Judging single shots, or only by eye: the last picture colours the next.
- Judging a clip by its first frame, or trusting an automatic match unseen.
- Forcing sunset to grey. Strong pulls: bands in sky and walls.
## Decide
- Few odd shots: change only them. Many: all to the hero. Every clip from another source: balance each one first, then the hero.
- Places to start, not rules, on a scale of 100: deepest shadow 5 to 10, highest light under 90, lit side of skin 50 to 75.
- Light changes during the scene (dawn): give the shots between a part of the correction, so that it moves in steps.
- Direction or hardness of light differs: no grade repairs this. Other take, or cut to something else between.
- One shot far off: make it again from a still that already has the colours.
- Crushed or burnt out: bring the others a little toward it, or remake.
## Example
Kitchen, five clips. The third is cooler and flat. Faces measure darker; lift brightness: half the difference is gone. Then warmth; then a little contrast. Now the fourth looks too red beside it, which it was all the time.
## With our tools
`"match_to": "s01"` for the film; per clip `look` with light, contrast, color, warmth; `match: false` for a clip meant to differ. A file with several places needs care: one hero for all pulls a night scene toward the day.
MISSING: `match_to` per scene; shadows and lights apart; matching by the face or one shared surface; a sheet of measured brightness and skin per clip. Today the whole picture is averaged: a close-up beside a wide is pulled wrongly, look at it.
## Checks
- Side by side: same person, same skin in every shot of the scene?
- Played through: no cut where the light seems switched?
- No bands, no burnt faces?
## Sources
- Fissoun, The Colorist Guide to DaVinci Resolve 20, lesson 1 and 2: order, starting values, choice of hero, three ways to match, scopes as guide; 7: play the whole clip, grades between two lights (read)
- [Frame.io Workflow Guide](https://workflow.frame.io/guide): hero from wide or representative shots, next scene next hero (read in part)
- [SkillVeris, Color-matching clips from different models](https://www.skillveris.com/blog/color-matching-clips-from-different-ai-models): order, hero shot, neighbours first, limits of generated files (read)
- [CinApex, Shot matching](https://cinapex.pro/shot-matching-davinci-resolve/): brightness first, contrast and middle tones as hidden cause, skin line (read in part)
- [Interview with colourist Christoph Hanisch](https://hkzero851997457.wordpress.com/2020/12/04/color-grading-interview-with-christoph-hanisch/): basic correction scene by scene (read)
- [Pushing Pixels, interview with colourist Norman Nisbet](https://www.pushing-pixels.org/2017/04/09/the-art-and-craft-of-color-grading-interview-with-norman-nisbet.html): hardness and colour temperature that vary make continuity hard (read in part)
