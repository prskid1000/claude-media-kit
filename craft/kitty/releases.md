---
id: kitty/releases
roles: kitty, bossy, revy
formats: all
steps: make
when: Somebody asks whether a newer ComfyUI is worth it, or a mask, a long shot or a song fails in a way a release has repaired
gist: Read the release list by our own models: a repair of something we use is a reason to update, a new toy is only a note.
words: release, changelog, new version, comfyui 0.49, comfyui 0.50, sam3 repair, tracking crash, context windows, long take, character swap, latent upscaler, birefnet
see: kitty/models, kitty/comfyui, kitty/repair, rechy/tools
---
## Do
1. Know where we stand: commit in `setup/stack.json`; the version number alone is not enough, repairs land between two numbers.
2. Search the list for the names of our models only: H3, SAM3, SeedVR2, YuE2, SDPose, RIFE, Depth Anything. Then for "removed", "deprecated", "default": those can break a graph.
3. Sort each hit: repairs a fault we have, saves memory or time, brings something new. Only the first is a reason by itself.
4. Then the way in `kitty/models`: between productions, one change, same hard shots before and after.
## Decide
State of 28 December 2026. We run 0.48.0 with the commits up to 12 December. Nothing below marked "newer" was tried here.
| Release | What it says | For us |
|---|---|---|
| 0.49.0, newer | SAM3: range of the input, position grid and the memory of a followed object now match the maker's code; following in a clip no longer crashes | the strongest reason to update: `media.py` finds and follows with this model. Masks may change, so try thresholds again |
| 0.49.0, newer | SAM3 finds faces rightly | the face part is already in our commit |
| 0.50.0, newer | H3 single pictures: decoding takes a whole row of tiles in one call | time only |
| 0.50.0, newer | template that swaps the performer of an H3 clip for a person from a portrait, with an extra LoRA | try when a good take has the wrong face; licence first |
| 0.50.0, newer | Wan 2.1 restyles a clip from its first, changed picture and keeps the movement | another model: only if a job asks for it |
| 0.50.0, newer | ACE Music writes the notes, YuE2 plays them | one trial for a language YuE2 sings badly |
| 0.48.0, here | H3 context windows can run one after another; a guide clip is cut to each window | long take that must not jump: one trial against joined takes |
| 0.48.0, here | second BiRefNet for hair and thin edges, gives the matte too | trial beside our cut-out on loose hair |
| 0.48.0, here | YuE2 reads its number of layers from the file; before, a 38-layer file lost ten without a word | an older ComfyUI makes such songs worse in silence |
| 0.44.0, here | enlarger for H3 before decoding; saving as ProRes | trial against SeedVR2 on small faces |
## Avoid
- "Newest" as an argument, or an update in the middle of a film for a toy.
- Taking a line in the list for a proof. It says what was meant, not how it looks.
- Nodes that send the work to a web service: many lines of each release are of that kind and not for this PC.
## With our tools
`setup.py update` goes back by itself when its small test fails. For the SAM3 repair add by hand: one mask of a person, one of a prop, one followed clip with somebody passing in front.
## Checks
- Does the reason name one of our jobs that fails today?
- Were masks compared before and after, not only looked at once?
- Is this table older than three months? Then read the list fresh.
## Sources
- [ComfyUI documentation, Changelog](https://docs.comfy.org/changelog), 0.18 to 0.50.0 of 22 December 2026 (read for our models)
- [ours] the commits of our own copy; the column "for us" is judgement, not trial
