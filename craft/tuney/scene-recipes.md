---
id: tuney/scene-recipes
roles: tuney, camy, soundy, cutty
formats: film, series, anime, reel
steps: sound, edit
when: You must score a known kind of scene: suspense, chase, letter, quarrel, comedy, reveal, information, or plan the life of one theme.
gist: Tension grows by going softer and quicker, not louder; the loud place is one: after a silence when it is dread, straight out of the rise when it succeeds.
words: suspense music, chase, horror, reveal, comedy, letter, flashback, montage, battle, documentary, love scene, death, theme development, example cue sheet, tension
see: tuney/spotting, tuney/themes, tuney/when-no-music, tuney/instrument-colours, tuney/size-and-sync
---
## Why
Accompanists of silent films scored whole features alone and wrote down what worked. Their taste is old; the direction of each move still helps. Under speech our own rules win: thin, or nothing.
## Do
### Recipes
| Scene | Move | End |
|---|---|---|
| **Suspense** | as danger nears: softer, but notes quicker; no tune, a low held or trembling note | horror: silence, then the act. Rescue: one sharp chord into the theme |
| **Unclear where it leads** | a few free notes, no key settled, wide gaps | first clear chord when he knows |
| **Chase** | one figure repeated; soft is far, louder is nearer | stops when the door shuts; breath |
| **Two places at once** | each place its own piece; each return louder | both become one |
| **Memory** | same cue, down to a whisper | comes back up with the room |
| **Someone tells a violent event** | same cue goes on, louder and faster while he tells, then back | under real speech: only the pulse quickens |
| **Letter read** | theme high and thin, no bass | breaks off at the word |
| **Quarrel** | the couple's dance, bent: wrong bass, too fast | unfinished |
| **News of death** | theme in minor, once, slow; or nothing | place sound |
| **Comedy** | light, short, never behind the gag; the sound effect is the joke | stops dead before the look |
| **Comic mystery** | real suspense manner, one instrument, too serious | a silly true sound |
| **Information, process** | one quiet colour, steady, no show | thins under each fact |
| **Reveal of a place** | one held note, then width | rest |
| **Climax, it succeeds** (leap, rescue, fall) | low trill or roll grows and runs STRAIGHT into the blow, no gap; all players, once | tail or hard end |
| **Climax, dread** (death, horror, nearly missed) | softer, quicker, then silence; the act stands in the gap | the first note comes late, or never |
Speed follows what is done, loudness follows light and distance: a dark room with fast hands is quick and soft.
### Life of one theme: a feature in cues
| Story | Theme |
|---|---|
| couple parts at the station | whole, warm |
| she alone at home | softer, restless, not finished |
| town and marching men | second theme, no trace of the first |
| daily work | neutral, short |
| letter | first theme, high and thin |
| false news of his death | minor, once |
| she is torn between two men | bits, broken by rests, rising |
| party, quarrel | their waltz, twisted |
| before the door opens | silence |
| he stands there | whole again, soft |
| last picture | whole, all players: the only time |
Eleven entries, two themes, one full force. Different keys, one family. That is a plan you can write before any note exists.
## Avoid
- Louder and louder for five minutes. A rumble as wallpaper: the ear tires of it before the scene ends.
- Sad music under the joke of a sad man. Every fall with a slide whistle.
- Taking the table as law: two of these recipes in one film are a style, ten are a parody [ours].
## Example
Suspense, 40 s, lift stuck, he hears steps. 0 to 12: only the fan. 12: one low note, very soft. 20: a second note trembles above it, quicker. 30: softer again, quicker still. 36: all stops. 38: knock. The knock is the loudest thing in the scene, no music on it.
## With our tools
- "Softer and quicker": take one long note cue, bring in a second stem, and let the level fall in steps with `media.py audio curve F --points 0:0,20:-4,40:-9` before you lay it.
- Parallel action: two cues of the same tempo and family, or the joins will jump (flow).
- Never crossfade into the silence before a climax of dread: end at a bar line, `"out": 0.05`, bed stays.
## Checks
- Is it a climax of dread (gap) or of success (no gap)? Which did you lay?
- How often do all play? Only once is right.
- Has the theme a different form in every row of your list?
- Is anything here carrying a scene the actors carry already?
## Sources
- [Musical Accompaniment of Moving Pictures, Lang and West, 1920](https://archive.org/details/musicalaccompani00lang) (read): 2a to 2c, Part II with its worked cue list of 25 entries, 5. Our second table is a shorter, changed version. Gaps in place of music, all lines about speech and sound effects, and the lift scene are [ours].
