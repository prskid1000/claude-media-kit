---
id: soundy/voice-session
roles: soundy, echoy, bossy, scripty, toony
formats: film, series, anime, reel
steps: script, make, sound
when: You run the recording or the making of all voices of a scene, a dub or replacement lines, and want few rounds.
gist: Prepare a numbered line list with times, wants and sounds; do one character at a time; rehearse, three takes, note each at once, then vary only the part that fails.
words: voice session, recording session, afureko, ADR, dubbing session, line list, cue sheet, takes, retakes, beeps, count-in, pre-roll, casting, audition, sound director, order of recording
see: soundy/grading, soundy/voice-performance, soundy/line-reading, soundy/recording-a-voice, soundy/voice-tone, scripty/dub-lines, bossy/dailies
---
## Why
Most retakes come from the list, not from the voice: no scene before the line, wrong distance, unknown names. A line made alone also drifts away in tone from its neighbours.
## Do
### Before
1. **Line list:** number, in, out, person, words, to whom, how far away, what the body does, what was just said, status. Also cries, breaths, effort, laughter: they are lines.
2. **Names and foreign words** with their sound, once, at the top.
3. **Audition** with three lines of the real script: a calm one, one of the hardest, one to a partner. Ask each for a second way ("older, rougher"): who cannot follow is out. Judge with eyes closed, the chosen voices one after the other: three good ones may sound alike.
4. **Picture.** The person must see where he is and what he does. The first episode needs it most, since the figures are found there; a drawing in colour helps more than lines.
### In the session
5. **One person at a time**, scenes in story order; shouting and crying last, or the throat is gone for the rest.
6. **Run-up of about 6 s** before the line, 2 s after it: he hears the partner's line and falls into the breath.
7. **Start sign.** Three short beeps and one higher on the start, a stripe running over the picture, or nothing: ask which he likes.
8. Rehearse once. Three takes in a row, each noted at once: good, nearly, no, and why.
9. **One note at a time**, as an aim ("make her stay"), not a tune to copy. Second note only when the first is in.
10. Only the end fails: record from the last breath on, not all of it.
11. Read the next line in too: the cut may want the overlap.
### After
12. Choose inside the scene, against the picture. Mark a second choice. Record 30 s of the room.
## Decide
- Quarrel or chatter: partners together, if two microphones do not hear each other; else let the second hear the first.
- Voices before pictures (our way with speaking faces): the animatic takes the place of the film.
- After five takes worse and worse: go on, return later with another sentence before it.
## Avoid
- Reading a line to him as it should sound. Praise for "natural" when you mean "small".
- All lines of the film on one day in one mood. Louder as cure for flat.
## Example
Dub, 14 lines of a mother. List shows six are said over her shoulder while she cooks: hands get a pan and a spoon. Lines 1 to 9 in order, three takes each. Line 11, the cry, comes last. Line 4 fails only on the name: that end alone, twice.
## With our tools
- Made voices follow the same list: one reference for each mood, line before as context, two takes, note, change words or reference, not the seed.
- The human: beeps from `ffmpeg -f lavfi -i "sine=f=1000:d=0.1"`, the last one f=2000. A run-up picture: `video trim` 6 s before the line.
- `media.py audio split` parts a long recording at its pauses; `audio match-tone F --to REF` for one spoken later.
- `look.py check --script` for the words; feeling needs ears.
## Checks
- Has each line a partner, a distance and an action?
- Are breaths and cries on the list?
- Is each take noted, with a reason?
- Were the choices heard inside the scene?
- Is consent on record for each human voice?
## Sources
- [Fairlight Audio Guide to DaVinci Resolve 20, Plummer](https://documents.blackmagicdesign.com/UserManuals/DaVinci-Resolve-20-Fairlight-Audio-Post.pdf), chapter 4 (read in full): list, run-up 6 s and 2 s, beeps 1 and 2 kHz, wishes of actors, one figure at a time, rehearsal, three takes and their marks, the end alone.
- [Manual for production assistants, AJA, 2020, Japanese](https://aja.gr.jp/jigyou/ikusei) (voice recording read): coloured picture, above all for episode one.
- [Interview with sound director Masafumi Mima, Japan Foundation, Japanese](https://www.jff.jpf.go.jp/article/masafumimima/) (read): situation before tune. [Palermo, Directing Radio Plays 2](https://ruyasonic.com/prd_dir_2.htm) and [Aketagawa on auditions, Japanese](https://anime.eiga.com/news/column/aketagawa_oto/106058/) (read): second way, group. Three lines, order of strain and one note at a time: [ours].
