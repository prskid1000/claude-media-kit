---
id: critic/ai-tells-voice
roles: critic, sound, producer
formats: film, series, anime, reel
steps: sound, review, release
when: you must judge whether spoken lines or their words would be known as generated, though no agent can hear them
gist: Judge a voice by what can be read and measured, say that nobody listened, and send the invented voices first to a human who speaks that language.
words: voice, speech, dialogue, clone, synthetic, accent, breath, prosody, lip sync, cannot hear, listener, native, Hindi, Bengali
see: sound/tells, critic/blind-spots, critic/blind-test, writer/ai-tells, sound/voice-performance, music/tells
---
## Why
Sound decides more than its share. The same clips were judged better with sound than without (56 against 51%). In a community that hunts for fakes, few comments speak of sound, but three of four that do conclude "AI": voice melody and lips that do not fit.

## Do
**1. Sort the voices by risk**
| Voice | Taken as human | So |
|---|---|---|
| real person, recorded | 62 to 81% | even real ones are doubted |
| copy of a real voice | 58 to 70% | close to real in one clean sentence |
| invented from a description | 39 to 41% | human ear first |

These are single English sentences, cleaned of breath, from a paid service in 2024. Acting, dialogue, Hindi, Bengali and our own voices are untested.

**2. Read and measure** what an agent can:
- words: `look.py check F --script "..."`: missing, doubled, slurred
- lines one after the other: length, pause before each, loudness. Three alike in a row is a metronome
- pauses: do they fall where a person thinks, or at commas?
- breath: is there any sound in the gap before a long line?
- level against picture: a shout with a quiet body, a whisper from the far end of a room
- lips: `look.py close F --at s` on the first and last sound of a line; does the mouth close when the word ends?

**3. Read the words** as text (`writer/ai-tells`): complete sentences in turns, everybody names what they feel, both speak alike, nobody interrupts.

**4. Ask a person** for what remains: one native speaker, 40 s, eyes closed, one question: "Where do you stop believing them?" Then once with picture.

## Avoid
- "The voice sounds natural." You did not hear it. Say "words right, length and gaps uneven, not heard".
- Clean sound as praise. Sound quality told people nothing about real or made, and made them surer.
- A judge who does not speak the language: those who did found fakes a little better (55 against 51%).
- Repairing doubt with music on top.

## Decide
- Words wrong or doubled: new recording, no discussion.
- All lines alike in length and gap: rewrite and edit before a new voice.
- Invented voice in a leading part and no human ear at hand: pass only with "voice not heard" in the verdict.
- Lips and sound disagree: cut to the listener, or remake. Do not move the sound until it half fits.

## Example
"Scene 2, six lines. Words right. Lengths 2.1, 2.0, 2.2, 2.1 s, each after 0.5 s: metronome. At 0:18 she calls across the yard at the level of a whisper. No breath in any gap. FIX: join lines 2 and 3, let him cut her off, breath before line 5. Not heard: Bengali accent, warmth, age of the voice."

## With our tools
- `film.py verdict ... --unseen "acting by ear, accent"` keeps the doubt with the film.
- MISSING: a table of length, gap, level and breath per line.

## Checks
- Is it said that nobody heard it, or who did?
- Do length and pause differ from line to line?
- Does the loudness fit the body and the distance?
- Was an invented voice heard by somebody who speaks the language?

## Sources
- Lavan and others, Voice clones sound realistic (PLOS One 2025), https://doi.org/10.1371/journal.pone.0332692, experiments 1a, 1b, 2: the table and its limits
- Cooke and others, As Good As A Coin Toss (2024), https://arxiv.org/abs/2403.16760, 2.3, 2.4: sound, own language
- Elmas, r/RealOrAI (2026), https://arxiv.org/abs/2605.24287, RQ2: comments on sound
- Chen, Goh (CHI 2026), https://arxiv.org/abs/2602.01284, 4.3: sound quality misleads
- What to measure, and the question for the listener: [ours]
