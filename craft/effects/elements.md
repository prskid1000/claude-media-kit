---
id: effects/elements
roles: effects, animator, editor, director
formats: film, series, anime, reel, song
steps: make, edit
when: You need falling rain, snow, dust, haze or fog as a layer of its own that runs through a whole scene.
gist: Make weather once as a film on black, without a model, long enough for the scene; three depths with their own size and speed, then lay it behind the people.
words: rain layer, snow, dust, fog, haze, mist, particles, overlay, loop, black background, stock, element, generate rain, procedural, weather
see: effects/recipes, effects/rain, effects/smoke, effects/flow, effects/fire, animator/loops
---
## Why
The model gives each clip other rain, across faces and starting anew. A layer of ours has one speed and one slant for all cuts, stays off the dry places and costs seconds, no GPU.
## Do
**Rain, one depth, two commands** (frame 864x480; sheet four frames high, so a pattern comes back late)
1. Dots: `ffmpeg -f lavfi -i "color=gray:s=432x960,format=gray,noise=c0s=60:c0_seed=5,lut=c0=255*gt(val\,236)" -frames:v 1 dots.png`
2. Fall: `ffmpeg -loop 1 -framerate 24 -i dots.png -vf "scale=864:1920:flags=bilinear,format=gray,scroll=v=-0.0229:h=0.009,dblur=angle=100:radius=16,crop=864:480:0:700,lut=c0=val*8,format=yuv420p" -t 60 -crf 14 mid.mp4`
- Three depths:

| | dots sheet | limit | v | h | radius | gain |
|---|---|---|---|---|---|---|
| far | 864x1920 | 232 | -0.0135 | 0.0053 | 7 | 4 |
| middle | 432x960 | 236 | -0.0229 | 0.009 | 16 | 8 |
| near | 108x240 | 240 | -0.0417 | 0.0163 | 34 | 7 |

- Another seed for each depth. Higher limit = fewer drops. v = pixels a picture / 1920 (here 26, 44, 80), minus is down.
- Slant: angle 90 falls straight; 100 leans ten degrees to the left. h = pixels a picture x tan(lean) / 864; without the h part drops lean one way and fall another. For a lean to the right: angle 80, h negative.
- Put together: far and middle by screen for behind the person; near apart, blurred by `gblur=2`, over all, at 0.3 or less, rarely.
- Drizzle: far only. Downpour: limits 5 lower, haze behind it.
- A sheet can have an empty strip: look at one picture, take another seed.
**Snow**: middle sheet, angle 90, radius 1, gain 2, v -0.0035, h 0.001, then `gblur=1.5`; a second depth with h turned round. **Dust in a beam**: far sheet, angle 90, limit 245, radius 1, gain 2, v -0.0004, h 0.0002, only inside a soft mask of the beam.
**Haze, fog**: `ffmpeg -f lavfi -i "perlin=s=300x120:r=24:octaves=4:persistence=0.5:xscale=1.6:yscale=2.5:tscale=0.12:random_mode=seed:seed=4" -vf "scale=1200:480:flags=bicubic,crop=864:480:t*8:0,eq=contrast=1.8:brightness=-0.1,format=yuv420p" -t 40 -crf 14 fog.mp4`
- `t*8` is the draught, pixels a second to the left; 40 s need 320 spare pixels at the side. yscale nearer to xscale: rounder clouds, no bars.
- Lay at 0.2 to 0.35; its mask wide and soft (`gblur=6` and more), denser with distance.
**Flame, smoke, splash**: a real or model-made one before pure black, standing camera, nothing cut off at the border; one good loop serves the production.
**Lay it on**: recipes 1. For a scene of six cuts give the element another start in each: `-ss` 2, then 2 plus the length of the cuts before, so it runs on.
## Avoid
- The near sheet over a face or a line of dialogue.
- The same strength in wide and near shot: near shots have it blurred and larger behind.
- Element on a ground that is not black: the whole place gets milky. Test: YAVG of an empty corner must be the black of video, 16.
## Decide
- Camera moves: only haze and rain far away; else a still camera.
- Rain before a bright sky: leave it out, show wet ground.
- Drawn film: rain as drawings by `anime.py cycle`, or this layer with fewer, harder lines and `every: 2`.
## Checks
- Does it fall in the direction it leans?
- Can you find the repeat within the shot?
- Is it off the dry places and off the face?
- Does anything get wet or react (card rain)?
## Sources
- Advanced Visual Effects in DaVinci Resolve 20 (Allen, Scoppettuolo), lessons 3 and 5: drop speed spread, slant of ten degrees, start two seconds in, less blur, screen; uneven fog from noise (read)
- [ours] all commands and numbers made and looked at as pictures on 28 Dec 2026; not yet used in a finished film
