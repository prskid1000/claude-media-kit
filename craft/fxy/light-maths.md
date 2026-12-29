---
id: fxy/light-maths
roles: fxy, arty
formats: film, series, anime, reel
steps: make, edit, review
when: You blend, blur, glow, add fire or change colours on something with a clear edge.
gist: Light adds in true light values, tones and grain are judged in display values, and a half-clear edge must never be coloured twice.
words: bokeh, defocus, lamps, linear light, gamma, premultiplied, alpha, screen, add, multiply, blend mode, banding, 8 bit, 10 bit, dark fringe, glow, colour space
see: fxy/recipes, fxy/edges, fxy/fire, fxy/sit-in, fxy/grain-lens, fxy/sky-place
---
## Do
- True light values (linear) for: blur, defocus, motion blur, resizing, laying smoke, hair and other half-clear things over a place.
- Display (or log) values for: contrast, grain, keys, small warps and turns with a sharp filter.
- Formulas, a over b, 0 to 1: add a+b; screen a+b-ab; multiply ab; darker min(a,b); lighter max(a,b); over a+b(1-alpha), colour of a already multiplied; difference |a-b|.
- Choose the blend by what the thing does. Gives light and covers nothing: add or screen. Covers: normal with alpha. Takes light: multiply. Darker one wins: skies behind wires.
- Screen is a gentle add: never above white, so two bright things do not burn. It is right only for values from 0 to 1.
- Alpha: divide the colour by the alpha, correct the colour, multiply again, once. Then lay over.
- Lift with an added value for haze; multiply leaves black as black.
- Correct lightness first, then hue, then strength.
- First match to the plate, last give style.
- Shots of a scene that differ: bring them to one neutral state by simple steps, composite, take the steps back.
- **Fade to black with lamps in the picture:** in true light, lamps lifted first. Measured, lamp beside wall, 25, 50, 75% of the way: plain fade 188, 125, 63 for the lamp, 62, 41, 20 for the wall; lifted: the lamp stays 255, 255, 220, the wall is the same. Lamps go out last, as on film.
- Look over a film: first every shot to one neutral state, then one look for all with small trims. Order of the usual standard: scale (gain), offset, power (middle), saturation, always the same, or numbers cannot be handed on. Test the look on a smooth grey ramp: no steps, no colour in the greys.
## Why
Stored pictures are squeezed for the eye. In these values the mean of a lamp and a dark wall is too dark: a lamp out of focus turns into a grey spot. Turning back to linear light is only half of the cure: in a finished 8-bit picture the lamp was cut off at white and its true strength is gone. It must be lifted again before the blur.
## Avoid
- Colour change on an edge already multiplied: light or dark rim.
- Strong pull on 8-bit sky, haze, glow: steps. Hard clip of values above white.
- Hard sharpening resize: dark rings round lamps.
- File to file with loss between steps.
## Decide
- Steps in a soft area: more bits from the start; else fine grain before the last 8-bit file.
- Lamp in the blur looks dull: blur in true light.
- Fire looks like a sticker: black still in it, or laid normally instead of added.
## Example
A street behind her goes out of focus. Measured on small lamps in a dark picture: blurred as it is, the middle of a lamp falls from about 230 to 48; in linear light to 92; in linear light with the lamps lifted 16 times it stays at 255, and dark and grey areas do not change.
## With our tools
`media.py image blend --mode screen`. Our masks and pastes work in 8-bit display values: fine for a hard edge, visible in hair, defocus and glow.
Lamp blur, for a place behind a person (then recipes 4). U = `maxval*pow(val/maxval\,2.2)*(1+15*gt(val\,maxval*0.75))/16`, D = `maxval*pow(min(1\,val/maxval*16)\,0.4545)`:
`ffmpeg -i IN -vf "format=gbrp16le,lutrgb=r=U:g=U:b=U,gblur=9:steps=4,lutrgb=r=D:g=D:b=D,format=gbrp" OUT.png` ; write the formulas in for U and D. White shirts and walls also pass 0.75: mask them or raise the limit.
Fade, SECONDS long: `format=gbrp16le,lutrgb=r=U:g=U:b=U,split[a][b];[a][b]blend=all_expr='A*pow(max(0,1-T/SECONDS),2.2)',lutrgb=r=D:g=D:b=D,format=gbrp`. Not `fade`: it falls back to 8 bits.
MISSING: blend in true light and 10 bits between steps in media.py.
## Checks
- Is a lamp still bright after the blur?
- Rim at half-clear pixels, on dark and on bright ground?
- Steps in sky and haze with contrast raised for the test? A histogram like a comb: too few bits somewhere before.
- Same colour where nothing was changed?
## Sources
- Cinematic Color (Selan), 2 to 4.5: which work in which values, fire as added light, screen as partial add, neutral state, rings, bands; blur after the lamps are cut at white stays dull (read)
- Natron user guide 2.5, merging, premultiplication, grading: once only, offset or multiply, order of corrections; blend formulas in the Merge reference (read)
- Advanced Visual Effects in DaVinci Resolve 20, lesson 2: composite in linear light (read)
- The Visual Effects Guide to DaVinci Resolve 20, lessons 1 and 3: rim after colour work, darker pixel (read)
