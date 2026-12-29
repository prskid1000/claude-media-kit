---
id: panely/shadow-mirror
roles: panely, arty, inky, picky
formats: manga, webtoon, film, anime
steps: storyboard, make, review
when: A shadow, a reflection in water, a mirror or the pull of perspective looks wrong, or you must check it in a generated picture.
gist: Shadows run away from the light and start at the feet; a reflection hangs straight down, equally long, and shows the underside.
words: shadow, cast shadow, reflection, mirror, water, puddle, wet street, sun, lamp, distortion, wide angle, horizon, perspective check
see: panely/backgrounds, arty/lens-height, arty/light-plan, inky/light
---
## Why
Few readers can say what is wrong, but a shadow in two directions or a reflection that slides away from its owner makes a figure float. These laws are simple enough to check by eye with a ruler.

## Do
**Sun**
- Shadows of upright things on flat ground are parallel in the world. In the picture they meet at one point on the horizon, straight below the sun, or, with the sun behind us, below the point opposite to it.
- Sun exactly at the side: shadows level with the lower edge. Sun in front of us: they come toward us, and we see dark sides. Sun behind us: they run away, and we see lit sides.
- Length: at 45 degrees as long as the thing is high; higher sun shorter, lower sun longer.

**Lamp**
- Shadows spread like a star from the point on the ground straight below the lamp. On a table take the point on the table top, on the floor that of the floor.
- Farther from the lamp, longer shadow.

**Both:** the shadow begins where the thing touches the ground. If it meets a wall it climbs it upright; on steps it breaks at each edge.

**Water and wet ground**
- Measure from the water line below the thing: the same length down as up, straight below, never slanted.
- It is the view from under the water: soles, lower side of the bridge, less of the top. Not a copy turned over.
- A thing back from the bank loses its foot in the reflection, or is not seen at all.
- Ripples stretch the reflection downward and break it. Low eye: more of far things in the water.
- Lines of a reflection run to the same vanishing points as the thing.

**Mirror on a wall:** the image stands as far behind the glass as the thing before it. Hand, parting and scar change sides; a face looking at us in the mirror does not look at itself. A person's own image covers half of his height on the glass, however far he steps back, so a mirror half as tall as he shows all of him.

**Pull of perspective**
- Upright walls lean together only when we look up or down. Eye level: keep them upright.
- Natural seen from about twice the picture's width; from nearer than its width, corners swell. In a small room you may need it: keep heads and hands out of the corners.
- Horizon at a quarter of the height gives sky and air.

## Avoid
- A drop shadow the same for all, or one that starts beside the foot.
- Sun shadows fanning out from a point inside the scene: that is a lamp.
- A wet street that mirrors only lamps, not the people.

## Decide
- Which one first? Decide where the light stands on the floor plan, then all others follow.
- Too hard to get right: overcast light with a soft dark patch under the feet; ripples; a mirror seen from the side.
- Room by day without sun: hardly any cast shadows but on the floor; light thrown back from floor and walls brightens the shutters, the door and the dark side.
- Shadow as story: a person outside the picture enters by the shadow first.

## Example
Evening, bus stop, sun low behind the bus. Three people wait: their shadows come toward us and spread from one point under the sun; each longer than its owner. In the puddle hangs the bus number, dark, upside down, broken by one drop. A fourth shadow lies between theirs, and nobody stands there.

## With our tools
In `picture` name side, height and length: "low sun behind them, long shadows toward the viewer". The model often breaks these laws; check with a ruler on the PNG, then repair by `media.py image inpaint`, or pick a take without the fault. Say "dark wet asphalt with broken reflections" rather than a perfect mirror.
MISSING: a check of shadows or reflections in code.

## Checks
- Do all shadow lines, drawn on, meet in one place for one light?
- Does each shadow and reflection touch its owner's foot or water line?
- Is the reflection as long as its owner, seen from below?
- Does the mirrored person hold the thing in the other hand?

## Sources
- Storey, The Theory and Practice of Perspective, 1910, sections on viewing distance and horizon, Book Fourth on shadows (CXLVII to CLXIII) and reflections (CLXIV to CLXVII), https://www.gutenberg.org/ebooks/20165: the laws. read again; figures not seen
- JAniCA perspective course (JA), https://www.janica.jp/course/perspective/: upright lines, swollen corners. read
- Tatelab textbook, light by hour (JA), https://tatelab.sorajima.jp/textbook: long and short shadows. read
