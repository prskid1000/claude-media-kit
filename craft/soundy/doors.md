---
id: soundy/doors
roles: soundy, scripty, cutty
formats: film, series, anime
steps: script, sound
when: Someone comes, goes, is locked in or listens at a door; or a room has no sound of its own.
gist: No two doors sound alike: each says its material, its weight, the force of the hand and the room behind it, and a row of doors can tell the story.
words: door, lock, key, latch, hinge, slam, squeak, gate, shutter, knock, enter, leave, prison, threshold, handle
see: soundy/material-and-meaning, soundy/foley, soundy/rooms, soundy/threat-scene, soundy/sound-bridges
---
## Why
Doors are among the most frequent effects in films: 8 to 12 of every hundred counted in three features from 1930 to 1991. The oldest used a few recordings again and again; in the newest nearly every one of 62 is its own. That is a cheap way to a real place: a door carries the room, the hand and the danger in one second.
## Do
- Describe it by five things: material, weight, force of the hand, lock, room it falls shut in. "Thin tin door, kicked, no lock, bare yard."
- Build it as an event with parts: handle, latch gives, hinge, air, blow, latch, tail in the room. Which part is the news? A quarrel ends on the blow; a secret on the latch.
- The hand is the actor: the same door shut by the one who is angry, and by the one who does not want to wake the child.
- One door for each place that returns, and keep it. Vary force and speed each time, never the same file twice.
- Give one sound to one person or one trail only. In a well-known thriller the squeaking door belongs to the murderer's track; the metal of the cell returns at his storehouse and ties the two places.
- A row: three alike, the fourth heavier or later. When the small hatch in the talk then has the same tone, the threat has come into the conversation.
- Open door: the sound of the next room comes in before the person does; shut: it is cut off. That change matters more than the blow.
## Avoid
- A squeak in every old house. A library slam with its own hall.
- Repeating one file: it reads as stylised, which is right only if meant.
## Decide
- Nobody listens to it and it says nothing: soft, or left out.
- Seen near: all parts. Off screen: blow and tail only, with the room between.
- Not seen at all: a door heard and then steps that do not come is a scene for a person alone.
## Example
Rented room, three evenings. He comes: key turns twice, door falls shut by itself. Second: key once, held by hand, laid shut. Third: the key searches and finds no hole; her eyes go to the chain. No word about his drinking.
## With our tools
- `media.py sfx make --text "heavy wooden door, closed gently by hand, latch clicks, small bare room, single"`; take the parts out with `audio trim`, lay each at its own `at`. Variants: another `--seed`, `audio pitch` by half a tone.
- Next room: its bed with `audio through --what wall`, crossed to the clean bed at the first open gap.
## Checks
- Could someone tell two doors of the film apart with eyes closed?
- Does the hand's mood sound in it?
- Does the room tone change when it opens and closes?
## Sources
- [Sound Design, Barbara Flückiger, 7th ed. 2023, German](https://library.oapen.org/handle/20.500.12657/76523), chapter 3 (read again, December 2026): counts in The Big House, Wilson and The Silence of the Lambs, five properties, the murderer's squeak, the row of doors.
- Parts in time, next room, three evenings: [ours].
