---
id: soundy/material-and-meaning
roles: soundy, camy, scripty, posty
formats: film, series, anime
steps: script, sound
when: You order or describe a sound and get something general, or you want wind, water, metal, glass or a rumble to say something about the story.
gist: Describe a sound by source, movement, material, tone and place; then choose the material whose feeling fits, and vary it slightly at every return.
words: describe sound, prompt for sound effect, material, metal, water, rain, wind, thunder, glass, wood, rumble, unidentified sound, door, layers, symbol
see: soundy/creature-sounds, soundy/effects-choice, soundy/foley, soundy/hearing, soundy/rooms
---
## Why
We hear the stuff a thing is made of faster than the thing itself. One study counted 24 933 sounds in feature films: each good door there was one certain door, not "door". That detail is what reads as real, and material is where feeling enters without being noticed.
## Do
### Order a sound: five questions
1. **What** sounds? 2. **What moves**, how fast, how hard? 3. **Which material**, both partners (shoe *and* floor)? 4. **How**: a verb that sounds like it (rattle, hiss, thud), high or low, even or uneven? 5. **Where**: near, far, behind what, in which room?
"Door" becomes: heavy steel door, slow, hinge whines high, latch falls dull, long bare corridor, far.
### Build it in parts
Fire = dull flutter + mid bubbling + hiss + crackle on top. Thunder = sharp cracks + rolling low noise + echoes; far away only the low part, late (3 s a kilometre). Breaking pane = one broad blow, then high pieces falling. Helicopter = blade beat, turbine whine, engine. Make the parts apart, and one part alone can return as a memory of the whole.
### Change it
Slower = larger, heavier. Lower part added = weight. Cut off the attack = nobody can name it. Large objects sound low, small ones high, hollow ones loud.
### Let it return
Same kind of sound, never the same file: a plain repeat stops being heard, a small variation keeps the ear awake. Three doors alike, the fourth heavier: that is a climb.
## Decide
| Material | Tends to say |
|---|---|
| wind | nerves, being lost, danger; soft in leaves: peace. It changes all the time |
| flowing, lapping water | love, ease, life |
| rain, puddles, dripping | cold, failing love, decay |
| metal | hardness, power, prison, attack |
| wood | home, craft, people |
| thunder | judgement, menace; there is no cosy thunder |
| breaking glass | loss: heard in a fifth of all death scenes counted |
| low rumble, no source | threat felt in the body |
| high thin whine | alarm, strain |

- These are habits of mostly American films. In India the first rain is joy and relief: ask who is hearing it.
- **Sound without a name:** a question to the viewer. Fear grows as long as it stays open. Use it where not knowing is the scene; give the answer, or a reason for none. Creature: let us hear it long before we see it.
- **Weather is a choice, not a fact.** A desert may be silent for an hour; wind comes when the hero begins to break.
## Avoid
- All signs at once (thunder, creak, howl): that is parody.
- Low rumble under every serious scene: phones do not play it, and it wears out.
## Example
A marriage in three kettles. New: water sings, lid taps lightly. Year five: the same kettle, lid rattles, nobody lifts it. Last: a dry metal tick as it cools.
## With our tools
- `sfx make --text` with the five answers, "single" for one event; parts as separate files, then `audio mix --gains`. `audio speed --by 0.7` for larger, `audio pitch`, `trim` to take the attack.
- Variations: another `--seed`, or pitch by half a tone.
## Checks
- Does the order name both materials and the place?
- Is each return a variation?
- Could a stranger say what the material makes him feel?
## Sources
- [Sound Design, Barbara Flückiger, 7th ed. 2023, German](https://library.oapen.org/handle/20.500.12657/76523), chapters 3, 6, 9, 11, 13 to 15 (read, working parts): five questions, doors, nameless sounds, parts, series, materials and counts.
- [MIT 21M.380 Sound Design, Hollerweger, 2016](https://ocw.mit.edu/courses/21m-380-music-and-technology-sound-design-spring-2016/), lectures 13 to 24 (slides read): specify, take apart, thunder. Indian rain and the kettle are [ours].
