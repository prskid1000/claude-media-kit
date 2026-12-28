---
id: critic/ai-tells-still
roles: critic, artist, designer, director
formats: all
steps: design, make, review, release
when: you judge one photographic still, asset picture, poster or first frame for signs of generation
gist: Ask five things of a still in a fixed order: bodies, finish, use of things, physics, custom; look longest at use, for there viewers miss most and time helps most.
words: photo, still, poster, first frame, asset, portrait, group, reflection, shadow, fingers, teeth, wax, clothes, zoom, real photo
see: critic/ai-tells-film, critic/ai-tells-drawn, artist/tells, critic/blind-test
---
## Why
In a test with 50,000 people chosen AI pictures were found 76% of the time and real photographs believed 74%. One second of looking gave 72%, twenty seconds 82%. A poster or a held shot is looked at long; a reel frame is not.

## Do
Zoom on each. First at the size a viewer gets, then in parts.
1. **Bodies.** Count fingers, nails, limbs. Follow each limb to its own body; in groups look for hands and legs that merge. Pupils round and level? Teeth apart from lip and tongue? Neck, knee, ear plausible? Known person: ear, nose bridge, distance of the eyes against the asset.
2. **Finish.** Skin like wax, hair like silk or blown while all else is still, face lit differently from the room, one part sharper or brighter, a cut-out edge, smudges where two things meet.
3. **Use.** Would each thing work: stairs that arrive, strings that are taut, a handle that is joined, a mirror one can stand before? Is it held as people hold it? Straps, buttons, checks and seams go on? Letters readable, in the right type for the place?
4. **Physics.** Find all shadows: do they point the same way from one sun, does each belong to a thing? Each mirror, window, puddle and jug shows the same scene, clothes and direction? Straight lines straight?
5. **Custom.** Would these people do and wear this, here, in that year? Uniform, badge, gesture, smile, distance. Needs somebody who knows the place.
6. **Echo of the order.** A word of the prompt grown over everything: striped shirts and striped wallpaper, a team colour on every hem, the same face twice.

**Where to spend the time**
| Picture | Risk |
|---|---|
| one face, plain blurred ground | least; hardest to tell, also for real photos |
| whole figure, hands, things | higher |
| posed group; small faces behind | most places for a fault: zoom on every small face |

## Avoid
- One sign as proof. Retouching, fashion light, lens bend, fish-eye, compression and odd design give the same look in real photographs.
- Finger counting alone. Viewers talk mostly of bodies (61% of comments); faults of use were the commonest in the harder pictures (59%) and named by only 21%.
- "It has several faults, so everybody will see it." One picture with three kinds of fault still fooled 62%, because each was quiet.

## Decide
- Fault in a corner: repair or crop, then look at the whole again.
- Fault in face, hand or the thing the story needs: another picture.
- Nothing works after several tries: the order is too hard. Simplify it. In the test some prompts gave believable pictures again and again, others never.
- Always choose from several. The picked picture beat 84% of unpicked ones from the same prompt.

## Example
"Poster v3. Bodies: fine. Finish: her face is lit from the left, the street from the right [0.42,0.18,0.2,0.2]. Use: bag strap runs into the jacket [0.55,0.5,0.1,0.2]. Physics: puddle shows no umbrella. FIX: strap and puddle by local edit; the face light needs a new picture."

## With our tools
- `look.py zoom PICTURE --part x,y,w,h` for each part, `look.py mark` for the boxes, `look.py same A.png --to FACE.png` for the likeness, `look.py board` to set versions side by side.

## Checks
- Were hands, eyes, ears, hems, letters and small faces seen enlarged?
- Does every shadow and reflection fit one light and one scene?
- Could each object be used as shown?
- Did I ask whether a real photograph could look like this?

## Sources
- Kamali and others, How to Distinguish AI-Generated Images (Northwestern 2024), https://arxiv.org/abs/2406.08651, sections 0.3 and 1 to 5: the five groups, false friends, echo of the prompt
- Kamali and others, Characterizing Photorealism (CHI 2025), https://arxiv.org/abs/2502.11989, 5.1 to 5.8: all numbers; image models of 2024, so today's are harder
- Order of the zoom and the table's advice: [ours]
