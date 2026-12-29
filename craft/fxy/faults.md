---
id: fxy/faults
roles: fxy, picky, cutty, arty
formats: film, series, anime, reel
steps: make, review
when: A composite or effect looks false and you must name the cause.
gist: Turn the vague word ("floats", "crunchy", "does not sit") into one measurable cause before you touch anything.
words: faults, fake, floating, pasted, halo, green edge, crunchy, boiling, flicker, does not sit, too strong, looks CGI, cut out, beginner, slides, banding
see: fxy/recipes, fxy/sit-in, fxy/edges, fxy/grain-lens, fxy/tracking, fxy/light-maths, fxy/screens-signs, fxy/sky-place, fxy/rain, fxy/fire, fxy/smoke, fxy/water, fxy/invisible, fxy/flow
---
## Do
Word → cause → cure → card.
- "Floats" → no contact shadow → dark under the edge → sit-in
- "Slides" → bad points followed, or a moving thing among them → steady the shot by the track: does it stand? → tracking
- "Jumps once" → track handed over at one frame → blend old and new over some frames → tracking
- "Does not sit in" → black and white point, then middle, then sharpness → sit-in
- "Cut out" → edge too hard, no light of the ground over it → edges
- "Halo, coloured rim" → colour of the old ground, or colour changed on a half-clear edge → repair the edge colour → edges, light-maths
- "Hair flickers" → key too tight → a calm, slightly softer edge beats a sharp one that comes and goes → edges
- "Boils" → mask differs each frame → fewer points, mask averaged over 3 frames → edges, recipes 4
- "Patch seen after a while" → one frozen frame under changing light → soft edge at that side, or several frames → screens-signs
- "Looks like a sticker" → folds and shadows of the thing lost → screens-signs
- "Crunchy", dark line round lamps → sharpened, hard resize → grain-lens
- "Steps in the sky" → 8-bit, strong pull → light-maths
- "Glow is grey or dull", lamps die in the blur → blurred without lifting the lamps → light-maths
- "Toy, small" → too fast, or too much fine detail on a coarse motion → smoke, fire, water
- "Mush, no form in the smoke" → swirls die → smoke
- "Rain starts now" → element begins at frame 1 → rain, flow
- "Milky after the rain went on" → the element's ground is not black → elements
- "Shimmer on cloth, stripes, near level lines" → slow slide with a coarse resize → larger source, less zoom → grain-lens
- "Far thing too clear" → no air before it → sky-place
- "In front of everything" → no layer covers it → rain
- "Burns nothing" → no fuel, light, smoke → fire
- "Digital, video" → no grain: the words "film grain" in a prompt do nothing (0.31 against 0.51 and 0.64) → in the finish → grain-lens
- "Sandstorm" → grain 1.88, three times real → measure → grain-lens
- "Too much" → 20 to 30% off → invisible
- "Something is odd here" → compare neighbours → flow
## Avoid
- Colour work against a fault of place, size or motion.
- Shrinking the mask until hair is gone.
- Judging at one brightness: lift the picture by several stops for black tones, lower it for lights.
## Decide
- Wrong in the still frame: tones, edges, light. Only in motion: track, speed, boiling. Only in the cut: neighbours.
- Two causes: cure the bigger one alone first.
## Checks
- Has the note a cause, a place and a second?
- Seen brightened, darkened, and in motion at normal speed?
- Do shadows have the same colour and depth in the whole shot when lifted?
- Is the cure smaller than the fault?
- Is the cause measured where it can be (recipes 7)?
## Sources
- Andrea Geremia, Supervisor notes, https://www.andreageremia.it/supervisor_notes.html : supervisor words and causes (read)
- Cinematic Color (Selan), 3.3 to 3.5: stops up and down, flat black patches, ringing, banding (read)
- Blender Manual, tracking, stabilisation, keying, fluid noise: drift, jumps, flickering hair, false scale (read)
- The Visual Effects Guide to DaVinci Resolve 20, lessons 1, 4, 5: rim after colour work, frozen patch, creases (read)
- Advanced Visual Effects in DaVinci Resolve 20, lessons 2, 3, 5: light over the edge, rain already falling, haze (read)
- Fluid Simulation notes (Bridson, Mueller-Fischer), 5: swirls lost (read)
- Secrets behind stock effects elements (VFX Voice), https://vfxvoice.com/the-secrets-behind-stock-effects-elements/ : size, speed, light (read)
