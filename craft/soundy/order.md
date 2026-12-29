---
id: soundy/order
roles: soundy, echoy, bossy, cutty, camy
formats: film, series, anime, reel
steps: script, storyboard, sound, review
when: You start the sound of any film, episode or reel and need the sequence of steps.
gist: Plan in the script, voices before pictures, sounds against the final cut in the order speech, place, body, story sounds, music; then balance, loudness, separate tracks, and a full check.
words: sound order, workflow, where to start, sound plan, sound pass, steps, spotting, sound list, checklist, deliver, stems
see: soundy/grading, soundy/voice-session, soundy/threat-scene, soundy/creature-sounds, soundy/flow, soundy/faults, soundy/listening-sheet, tuney/spotting
---
By need: `soundy/clean-joins` (you cut) · `soundy/creature-sounds` (a creature) · `soundy/hearing` (you need to know what the ear will notice) · `soundy/indian-sound` (the story is set in India or is spoken in an Indian language) · `soundy/threat-scene` (a scene of danger)
## Why
Sound added to a finished cut can only follow it. A scene gives sound a part when the script leaves someone time to listen, a source is shown once in close-up, and the talk is not wall to wall (Thom). In the mix the order matters too: what comes first sets the measure for the rest.
## Do
### Before the pictures
1. **Script.** From echoy's plan (`echoy/order`; none there: ask, or write it yourself): the two or three sounds of this place, who is listening, the sound that carries the story, where it is quiet. Cards: room-tone-and-ambience, point-of-view, effects-choice, silence.
2. **Storyboard.** Mark each cut that sound must carry (sound-bridges), each face that listens, each source that needs one clear picture.
3. **Voices.** Lines marked by echoy (line-reading), order them (voice-session, voice-performance), choose the best takes. A real voice: recording-a-voice.
4. **Radio cut** under the animatic: voices, bed, steps, key sound, graded as one scene, whole, before any picture (grading); echoy passes it. Judge time and joins here, where a change costs nothing.
### Against the final cut
5. **Picture is fixed.** Retakes are swapped in first; later changes move every hit. Then one list: second, sound, who or what makes it, why, on which track. Lay each effect half a second longer than needed.
6. **Speech.** Place, build, smooth, fill (dialogue-editing); one tone for each person (voice-tone). It must hold alone.
   A flawed recording: `media.py audio de-hum`, `de-click`, `de-clip`, `de-pop`, `de-breath`, `de-room`, `de-wind`; one wrong word: `voice fix-word`; stumbles: `voice drop-fillers`.
7. **Place.** One bed for each place, longer than the scene, 20 to 25 dB under the voice, heard on a phone too, never ducked.
8. **Body.** From echoy's spotting list: each step, cloth, handle, chair, or a written "no" (foley). Muted takes are silent until you do it.
9. **Story sounds.** The few to be noticed, exact in time.
10. **Space.** One room for all in it (rooms, perspective-and-space); phones, doors, thoughts (treated-voices).
11. **Music** last, against the finished sound (tuney/spotting).
### Mix and hand over
12. **Thin out** the busiest five seconds (density).
13. **Balance:** inside a track, between tracks, between groups; speech first (mix-and-loudness). Start: bed peaks about -20 dBFS, music of a scene about -18, side talk 6 to 7 dB under the main talk. Then loudness, with one gain (loudness-by-platform).
14. **Tracks:** full mix, speech alone, music and effects without speech.
15. **Play each file through** from first to last second, then judge the joined scene: flow, faults, tells. Ask the owner's ears with a listening-sheet.
## Decide
- A new sound that is hard to make: listen to a real one, write what it consists of, choose the way (made, layered, recorded), make it, compare with the real one, go back.
- Short reel: steps 1, 3, 6, 9, 11, 13, 15. Action without talk: story sounds before place.
- No time: leave out sounds, not steps 6, 13 and 15.
## With our tools
Joins `look.py seams`. Voices `media.py voice`, effects `media.py sfx make`, room `media.py audio through`, placing in `sounds` of edit.json, `cutting.py check`, cutty builds (`film.py cut`) and gives the tracks out (`film.py deliver`), words `look.py check --script`.
## Checks
- Does every scene have its four sound lines before clips are ordered?
- Was the picture final before the exact sounds were laid?
- Does speech hold alone?
- Were all delivered files checked over their full length, and is it said who listened?
## Sources
- [Fairlight Audio Guide to DaVinci Resolve 20, Plummer](https://documents.blackmagicdesign.com/UserManuals/DaVinci-Resolve-20-Fairlight-Audio-Post.pdf), chapters 1 to 3, 7, 9, 10 (read): list with names, start values;: speech finished alone, order of balance, separate tracks, playing them through.
- [Manual for production assistants, AJA, 2020, Japanese](https://aja.gr.jp/jigyou/ikusei) (sound parts read): voices after the cut, final pictures before dubbing, retakes first. We record voices earlier, since our mouths follow the voice.
- [MIT 21M.380 Sound Design, Hollerweger, 2016](https://ocw.mit.edu/courses/21m-380-music-and-technology-sound-design-spring-2016/), lectures 2 and 13 (read in full): from real example to comparison.
- [Designing a Movie for Sound, Randy Thom, 1999, university course copy](https://people.willamette.edu/~gorr/classes/ids252/lectures/DesigningSoundRandyThom.pdf) (read): planning from the script. [Jason Swanscott on Foley, Edinburgh Napier University](https://blogs.napier.ac.uk/sounddesign/2026/06/22/foley-sound-performance/) (read in part): the body groups. The short order for reels is [ours].
