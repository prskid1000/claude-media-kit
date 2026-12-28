---
id: effects/light-maths
roles: effects, artist
formats: film, series, anime, reel
steps: make, edit, review
when: You blend, blur, glow, add fire or change colours on something with a clear edge.
gist: Light adds in true light values, tones and grain are judged in display values, and a half-clear edge must never be coloured twice.
words: linear light, gamma, premultiplied, alpha, screen, add, multiply, blend mode, banding, 8 bit, 10 bit, dark fringe, glow, colour space
see: effects/edges, effects/fire, effects/sit-in, effects/grain-lens, effects/sky-place
---
## Do
- True light values (linear) for: blur, defocus, motion blur, resizing, laying smoke, hair and other half-clear things over a place.
- Display values for: contrast, grain, keys, steadying by features.
- Choose the blend by what the thing does. Gives light and covers nothing: add or screen. Covers: normal with alpha. Takes light: multiply. Darker one wins: skies behind wires.
- Screen is a gentle add: never above white, so two bright things do not burn. It is right only for values from 0 to 1.
- Alpha: divide the colour by the alpha, correct the colour, multiply again, once. Then lay over.
- Lift with an added value for haze; multiply leaves black as black.
- Correct lightness first, then hue, then strength.
- First match to the plate, last give style.
- Shots of a scene that differ: bring them to one neutral state by simple steps, composite, take the steps back.
## Why
Stored pictures are squeezed for the eye. In these values the mean of a lamp and a dark wall is too dark: a lamp out of focus turns into a grey spot instead of a bright disc.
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
A street behind her goes out of focus. Blurred as it is, the lamps become milky dots. Squared up to true light, blurred and brought back, each is a clean bright disc and she stands in an evening.
## With our tools
`media.py image blend --mode screen`. Our masks and pastes work in 8-bit display values: fine for a hard edge, visible in hair, defocus and glow.
MISSING: blend in true light and 10 bits between steps.
## Checks
- Is a lamp still bright after the blur?
- Rim at half-clear pixels, on dark and on bright ground?
- Steps in sky and haze with contrast raised for the test?
- Same colour where nothing was changed?
## Sources
- Cinematic Color (Selan), 2 and 3.3 to 3.5: which work in which values, fire as added light, screen as partial add, neutral state, rings, bands (read)
- Natron user guide 2.5, merging, premultiplication, grading: once only, offset or multiply, order of corrections (read)
- Advanced Visual Effects in DaVinci Resolve 20, lesson 2: composite in linear light (read)
- The Visual Effects Guide to DaVinci Resolve 20, lessons 1 and 3: rim after colour work, darker pixel (read)
