---
id: animator/loops
roles: animator, effects
formats: anime, series, reel, song
steps: make, review
when: Something repeats in a drawn cut: flag, curtain, smoke, water, rain, wheel, crowd, hair in wind.
gist: A loop must close without a jump and must not show its beat: few unequal drawings, one main wave that travels, now and then a break in the order.
words: loop, cycle, repeat, flag, cloth, curtain, steam, smoke, water, rain, snow, wheel, wind, hair, crowd, seamless, flicker, ping-pong
see: animator/walk, animator/timing, animator/spend-drawings, animator/tells, effects/smoke, effects/water, effects/rain
---
## Do
- Test the join first: last drawing to first must be a step like the others, no skip, no stop, never backwards.
- Give one form the lead: in a flag one large fold is born at the pole, travels and dies at the loose end; small folds ride on it.
- In a flag the next fold must be born at the pole before the old one has left the free end, else the cloth goes flat once a round. For a big flag put in one extra drawing now and then.
- Falling water: move each mark by less than half the distance to the next one. More, and the eye joins it to the mark above and the water climbs.
- Trembling, humming, a ringing bell: two drawings with slightly different wavy lines, in turn. Lightning: grows in three drawings, then one white frame, then dark.
- Take an odd number of drawings and unequal spacing; an even set beats like a clock.
- Rough counts from hand work: flag five to seven, hanging cloth about three, steam, water and exhaust three to five.
- Break the order now and then, or leave a gap, so the eye does not learn it.
- Rain, snow, crowd: two or three sheets of different length and speed over each other. They meet rarely, so nobody finds the repeat.
- Give the eye a mark where nothing can be seen to move: a scratch on the wheel, a kink in the taut rope, a leaf on the river.
- A long landscape for a run: quiet and even, so the repeat hides; one striking thing passes once in a while, on its own layer.
- Name the cause: wind from which side, how strong. All loops of the scene obey it.
## Avoid
- There-and-back loops for things that have a direction: smoke, water, flags, walks. They run backwards half the time. Good only for what truly swings.
- A strong shape in a short loop: the face in the crowd that nods every second.
- Hair that sways in a closed room.
## Decide
- Cut under two seconds: three drawings or none.
- Loop seen for more than about three rounds: add a second sheet, break the order, or cut away.
- Loop competes with the face: slower, paler, or stop it.
## Example
A hospital window. The curtain has five drawings and lifts twice; then it hangs for two seconds while she reads. When it lifts again the paper moves in her hand. The pause made it wind and not a loop.
## With our tools
`anime.py cycle A B C --hold 3 --seconds N`; `--back` only for swinging things. Pictures must be alike except for the moving part. Loops of different length become separate files under `layers`. Rain, smoke and water have their own cards at effects.
Pause and broken order (tested): write a picture several times, `cycle A B C C C C B D --hold 3`. Only the first picture may not come again in the list, so begin with one used once a round. One long row of three uneven rounds is better than a short round played three times.
## Checks
- Watch four rounds: can you clap to it?
- Is the join invisible at normal speed?
- Do all moving things agree on the wind?
- Does anything run backwards?
## Sources
- Lutz, Animated Cartoons (1920), chapter VII on loops and inanimate things: joins, odd numbers, unequal spacing, flag, cloth, water, rope, wheel; counts for 16 frames a second; chapter VIII: trembling, lightning, long landscape (read)
- [ours] the limits of two seconds and three rounds, the half distance for falling marks, the white frame
