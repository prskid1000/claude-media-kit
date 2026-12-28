---
id: animator/satsuei
roles: animator, effects, artist
formats: anime, series
steps: make, edit, review
when: Figure and background are ready and must become one picture (compositing, satsuei).
gist: First lay everything together raw and judge it; then add as few layers of light and air as bind figure and place.
words: satsuei, compositing, composite, glow, diffusion, flare, para, cel shading, sticker look, does not sit, light, grain, layers, blur
see: effects/sit-in, artist/figure-ground, artist/light-plan, animator/layout, animator/time-sheet, effects/grain-lens
---
## Why
A drawn figure has flat paint and hard lines, the place has soft painted tones. Satsuei joins them. The best work is heavy and still does not look processed.
## Do
1. Raw composite by the sheet: order, timing, camera. Repair position now; compositors do push cels and backgrounds a little to better the picture.
2. Colour of the figure for the hour and place, as chosen paint, not as a filter laid over. A veil of colour looks like a sheet on top; yellow light with reddish shadows needs new paints.
3. Contact: shadow under feet, cup and elbows.
4. Shadow first, then light. Light works only when something is dark.
5. Air: haze between layers, nearest dark and rich, far pale.
6. Blur: decide small, middle, large for each layer, the same in all cuts of that size.
7. Light that shines through or spills over an edge, only from a source in the scene.
8. Finish for the whole film: soft glow, one colour set, grain last.
## Avoid
- Glow, dust and flare as a cure for weak drawing.
- Strong diffusion in one cut and none in the next.
- Particles in each cut.
- Black lines at full strength in a bright, hazy place.
## Decide
- Figure like a sticker: contact shadow, black level of line and paint, then edge light, then haze.
- Muddy: remove effects until it is clear, add back one.
- Night: keep faces readable by a named source (window, sign), not by raising all.
## With our tools
- `layers` for figure, front, place; `look` for the whole film (glow, colours, grain in this order), a small `look` for one cut; `match_to` for one common colour.
- Local light: paint it into the still by edit, or a soft white layer over it.
MISSING: blend modes (screen, multiply) for layers in edit.json, so shadow and light pass can be own layers over moving pictures.
MISSING: blur strength per layer with named steps S, M, L.
## Checks
- Was the raw composite passed before effects?
- Is there a dark contact where anything touches anything?
- Does each glow have a source in the scene?
- Are the darkest tones of figure and place alike?
- Effects switched off: is the picture still good?
## Sources
- Izutsui, Satsuei course 3 (Anime Style, Japanese), https://animestyle.jp/2016/02/22/9799/ : blur steps, light notes, moving cels for a better picture (read)
- Izutsui and Tsuda talk on compositing (Japanese), https://mapdate.net/post-0055/ : raw composite first, then light, flare, diffusion (read)
- Araki Tetsuro interview (fullfrontal), https://fullfrontal.moe/荒木哲郎/ : light needs shadow; heavy work that looks like none (read)
- Ishiguro on colour design (Real Sound, Japanese), https://realsound.jp/movie/2024/05/post-1670331.html : paint for the hour, veil of colour looks laid on (read)
- Jarrett Martin, How anime is made, https://www.jarrettmartin.jp/how-anime-is-made-republished/ : colours chosen by place and time, one look for the film (read)
