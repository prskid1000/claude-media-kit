---
id: soundy/measure-or-ear
roles: soundy, picky, matchy, tuney, bossy
formats: all
steps: sound, review, release
when: You must grade a voice, a scene, a song or a mix and cannot hear; or a figure says FLAG or OK and you wonder what it proves.
gist: A figure can prove a fault but never a beauty; know which faults each figure sees, and send belief, age, accent, feeling and tune to the owner's ear.
words: measure, cannot hear, meter, flag, threshold, limit, false alarm, proof, objective, subjective, evidence, not heard, noise floor, loudness range, wait, pitch
see: soundy/grading, soundy/listening-sheet, picky/ai-tells-voice, picky/compare-real, soundy/faults
---
## Why
The broadcast standard still calls listening the most reliable measure of quality. In 98 graded mixes only two of 51 figures went along with taste, both weakly: livelier level (0.26) and too much side sound (-0.32); not one figure of tone colour did (De Man).
## Do
1. Say for each question which column it belongs to, before you measure.
2. Measure the fault, not the whole: line by line, second by second. An average hides it.
3. Compare with three or more real scenes of the same kind. Outside all of them: a fault. Outside one: look there, no more.
4. A FLAG needs a second and a cause. No FLAG is no pass.
5. Write "measured, not heard" and name what is left for the ear.
## Decide
### Who can answer
| Question | A figure | The ear |
|---|---|---|
| words right | yes: `look.py check --script`, in its language | accent, natural stress |
| answers in time | yes: from the times of the lines | whether a long wait is meant |
| room under and between words | yes: hole, duck, level | whether it is this place |
| too soft, too loud, over full scale | yes | whether it disturbs |
| speech clear over the bed | mostly: `audio clear` | with a tired ear, on a phone |
| same person in all lines | a hint: `voice same`, pitch | yes |
| moods differ | only that they differ | which mood it is |
| age, face, charm, threat, lie | no | yes |
| breath | that there is one | whether a body made it |
| song: right notes, whole end | yes: `song follows`, `song ended` | a tune one hums, a voice one loves |
| real or made | no | yes, blind |
### Limits
| Measure | Limit | From |
|---|---|---|
| wait before another speaker | middle 0.35 s or less; over 0.6 s needs a reason in the script | [ours]; a real drama scene: middle 0.12, longest 0.34 |
| the same in life | middle 0.1 s; between two longer turns 0, over a third overlap | Heldner, 8 hours of Swedish talk |
| voice over room | 20 to 25 dB, no change after a word | [ours], one real scene 23 |
| lead voice in a song | 3 LU under the whole mix, about 1 to 4.5 | De Man, 64 mixes of 8 songs, pop to jazz, none Indian |
| echo in a song | about 14 LU under the mix; rather too little | De Man |
| film: whole over speech | 5 LU at most | mix-and-loudness |
## Avoid
- Tone, warmth or feeling read out of a spectrum. A mean over the scene as proof for each line.
- The real work as judge without checking it: real files break our rules too.
## Example
### Tried on 29 Dec 2026
One real scene of 64 s, seven faults planted one at a time, then `real.py`'s sound rules beside the untouched scene:
| Planted | real.py | What did show it |
|---|---|---|
| no room between words | FLAG | also `look.py`: silences |
| nine waits 1.5 s longer | silent | loudness range 12 to 20 LU; list of waits |
| room ducked 9 dB | silent | level just after a word against 1 s later |
| one line 9 dB down | silent | loudness range 12 to 17; level for each line |
| tops cut flat, then turned down | silent, `look.py` too | share of samples at the very top |
| nothing over 3.5 kHz | silent | share of sound over 4 kHz |
| noise 8 dB under the voice | silent | voice over room 24 to 16 dB: only a rise is flagged |

And eight untouched minutes of two real films against each other: false FLAG in 32% (room), 21% (silent time), 25% (wait) of pairs. The real scene itself got HARD for clipping. So one partner is too few, and silence of the tool means little.
## Checks
- Is each grade tied to a figure with a second, or marked "ear"?
- Were at least three real scenes beside it?
- Was the figure once tried on a planted fault?
## Sources
- Towards a better understanding of mix engineering, De Man, 2017 (link: _sources, 12), 4.1, 4.2, table 6.1 (read): taste against figures, voice level, echo.
- ITU-R BS.1534-3, 2015 (link: _sources, 8), 2 (read): listening first.
- [Very short utterances and timing in turn-taking, Heldner and others, 2011](https://www.isca-archive.org/interspeech_2011/heldner11_interspeech.pdf) (read): waits and overlaps. Free talk, not drama.
- Table "who can answer", the planted faults and limits marked so: [ours].
