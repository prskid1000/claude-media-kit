---
id: effects/smoke
roles: effects, animator, artist, director
formats: film, series, anime, reel, manga
steps: storyboard, make, edit, review
when: Steam, smoke, dust, fog or haze is in the shot.
gist: Smoke has a source, a wind and a size; it slides, rolls or hangs, and only one of these at a time tells the story.
words: smoke, steam, fog, haze, dust, mist, cigarette, tea steam, clouds, atmosphere, volumetric, god rays, looks fake
see: effects/elements, effects/recipes, effects/fire, effects/flow, effects/sit-in, artist/figure-ground, animator/camera-moves, animator/loops
---
## Do
- Three kinds: thin and sliding (tea, cigarette), thick and rolling (fire, blast, dust), hanging (haze, fog). Decide.
- Source: narrow and quick at the start, wider and slower, then only a change of brightness. It thins fast at first, the last rest hangs long.
- Hot air also climbs from any hot thing without smoke: the haze above a stove bends.
- One air in the scene: the window draws it left in all shots. People passing leave a swirl.
- Size: fine quick threads are small; large rolls turn slowly. Speed gives the size away first.
- Drive: heat lifts, own weight and cooling pull down. Cold mist and dust sink and creep; warm steam climbs, also over a hot road or stove.
- It slides along walls and round people, never through. A closed room fills.
- Swirls live on. Clear borders between smoke and air, above all in large clouds; soft all over looks like cheap calculation.
- A moving source gives its motion to the smoke.
- Seen by light behind it before dark. In front light it is a grey veil.
- Takes contrast from what lies behind: lifts black there, not on the near person.
- Drawn: sliding smoke with inner lines; rolling smoke by shadow shapes only. One large drawing in three tones, slid slowly, gives a wide bank. Order of layers: haze, smoke, fire, thing.
- Steam of a drink: weak, broken, gone within a hand's length or two; pulled when the cup moves; stops when tea is cold. ([ours])
## Avoid
- Fine detail upon a coarse slow motion: a huge cloud turns into a small one.
- The same steam loop on each cup, straight up in wind.
- Haze as general beauty, with beams from no window. Flat haze of one colour: it has patches, warm toward the light, cool away from it.
- Smoke without end: a room fills or it draws off.
- White smoke with a hard, cut line (clear swirls are right, a cut mask is not).
## Decide
- For depth only: slight haze between two layers, still, no particles.
- To hide: smoke passes the lens and the cut lies in it. Once in a film.
- Time: short steam means hot now, none means he has waited. Use as a clock.
- Model makes a boiling mass: smaller and thinner, lit from behind; or a real or drawn loop laid on.
## Example
He waits. First shot: steam bends to the door. Third: weaker. Fifth: a skin on the tea, no steam, and the door opens: haze of the street rolls in along the floor. No clock was shown.
## With our tools
`layers`: haze picture with soft alpha between place and person, slow slide. For a clip: name source, direction, amount. For drawn: `anime.py cycle`.
Moving haze and fog without a model: card elements, laid behind the person by recipes 1.
MISSING: steam and rolling smoke as ready loops.
## Checks
- Where does it come from, where does it go?
- Same draught in all shots?
- Speed right for its size?
- Lifted black behind it, clean in front?
- Does the loop show in the time of the shot?
- Does steam change with time in the scene?
## Sources
- Fluid Simulation notes (Bridson, Mueller-Fischer), 5 and 1: heat and weight, sliding along walls, swirls and sharp borders lost by calculation, volume stays (read)
- Blender Manual, fluid, gas and noise: swirl amount, false scale by fine detail, moving source, fade fast then slow (read)
- Ozawa Kazunori, smoke (Genkosha, Japanese), https://genkosha.pictures/movie/19091928111 : inner lines for sliding, shadow for rolling, one drawing in three tones slid, order of layers (read)
- Secrets behind stock effects elements (VFX Voice), https://vfxvoice.com/the-secrets-behind-stock-effects-elements/ : scale by speed, elements lit as the plate (read)
- Andrea Geremia, Supervisor notes, https://www.andreageremia.it/supervisor_notes.html : atmosphere and scale as notes (read)
