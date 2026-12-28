---
id: keeper/masters
roles: keeper, producer, editor, sound, rights
formats: all
steps: release
when: A work is finished and leaves the house, or must be graded, mixed or translated again later
gist: Keep the richest form and its parts so the work can be finished again; what leaves the house carries the AI notice, but not our prompts.
words: archive, master, stems, textless, preservation, delivery, handover, lossless, ffv1, metadata, strip, prompt inside file, codec, long term
see: keeper/naming, keeper/integrity, rights/clearance-file, rights/labels, producer/lock, keeper/faults
---
## Do
1. Keep what is needed to grade, mix, translate or prove again:
   - picture without letters; voice, music and effects apart; captions
   - script, shot files, edit file, picked takes and their stills
   - pinned designs; fonts with licence; rights folder
   - a plain readme: what, when, tool and model versions, how to open
   Manga: pages before lettering, lettering text, print file. Songs: stems, words, chords.
2. Richest first. Small viewing files can be made again from the master, never the other way.
3. Convert once, from the source, not in a chain. Each lossy step stays in the picture; "visually lossless" is lossy too.
4. Keep the original after a conversion until the new file is compared: length, size, frame rate, sound, a watched minute.
5. Clean what leaves. ComfyUI writes prompt and workflow into pictures, sound and video, and a copy without new encoding carries them along. Take the recipe out, then search the finished file for `class_type`. The notice that a work is made with AI is another matter: law and platforms may ask for it inside the file, so it stays or is written new (`rights/labels`).
6. Inside the house keep those data: they are the recipe.
7. Ask the file what it is (`ffprobe`), not its ending.
8. A compromise on quality is allowed if it is written down with its reason.
## Decide
| Use | Form |
|---|---|
| picture to work on again | lossless, each frame by itself; FFV1 in Matroska is open and known to archives; 10 bit if the source has it |
| our present master | H.264 at crf 8: very good, but lossy; enough for reels and tests |
| sound | FLAC or WAV, 24 bit or more |
| viewing | H.264 and AAC in MP4 |
Five seconds of our test film: 8.6 MB as now, 50 MB as FFV1. Worth it for a film meant to be graded again, not for tries.
## With our tools
`film.py deliver` makes web, phone, master without letters, voice, music, effects and captions.
MISSING: list of sums at delivery; lossless form.
The owner decided against further copies on other places: do not propose it.
## Checks
- Does a search for `class_type` in each delivered file find nothing, and is the notice from `rights/labels` still there?
- Could the film be translated without the mixed file?
- Was every delivered file opened and watched, not only made?
## Sources
- Creating and Archiving Born Digital Video (FADGI, 2014), part III: quality, one conversion, lossless, relations, written compromises
- Digital Preservation Handbook (DPC, 2015), File formats and standards; Preservation action
- [ComfyUI documentation](https://docs.comfy.org), Workflow metadata
- [IDA, DIY Digital Preservation (Linda Tadic, 2025)](https://www.documentary.org/sites/default/files/2025-09/DIY%20Digital%20Preservation%20Tips%20for%20Independent%20Producers%20.pdf): parts to keep (read)
- [ours] recipe out, notice in; sizes and leak measured on scratch-lamp v6
