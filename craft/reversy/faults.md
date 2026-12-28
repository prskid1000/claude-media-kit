---
id: reversy/faults
roles: reversy, keeper, reader
formats: all
steps: all
when: You want to know how findings about foreign code or models usually go wrong
gist: The usual mistake is a guess that sounds like a fact: a name, a comment or a page was read, not what the code does.
words: faults, mistakes, wrong finding, guess, proof, misread, tensor, model does not load, wrong keys, plugin trap
see: reversy/order, reversy/flow, keeper/nodes, keeper/comfyui
---
## Do
| How it looks | Cause | Cure |
|---|---|---|
| "It uses optical flow", it does not | name of a folder or an input | show the line that computes it |
| Plan is right, our result is dark or pale | range: 0 to 1 against -1 to 1, or 0 to 255 | write range and order of axes at every step |
| Result shifted by half a pixel | resize with other corners | name the resize method and its corner setting |
| Works on one frame, trembles on clips | theirs keeps something from frame to frame | look for values stored outside the function |
| "Their model is better" | their example went through a second step | read the whole workflow with `xray.py flow` |
| A model file does not load | parts have another prefix, or a packed number format | `xray.py same` against one that loads; compare shapes, then names |
| Same shapes, wrong pictures | another training: noise schedule, prediction type | notes in the head, its own loader's settings |
| Finding is true for an old version | page and code of different dates | write commit or version beside the claim |
| Our copy is slow | steps that ran on the graphics card moved to the processor | note where each step runs |
| Tool installs packages at its start | start code of the plugin | say so in the plan; one more reason not to install it |
## Avoid
- "Probably" without the word guess.
- One example as a proof: take a second one that would show the opposite.
- Finding five other interesting things. One question, one answer; the rest is one line each.
## Decide
Not solved after an hour: hand over what is proved, name the open point and the test that would settle it. The producer decides whether it is worth more.
## With our tools
MISSING: a run that takes the numbers out of the middle of a foreign node; it would mean running it. We compare only what goes in and comes out of our own.
## Checks
- Which claim would change the plan if it were wrong? Prove that one first.
- Is range, order of axes and version written down?
## Sources
- [ComfyUI documentation](https://docs.comfy.org), Images and masks, Tensors: axes and ranges
- [ComfyUI wiki: model files](https://github.com/comfyanonymous/ComfyUI): the core finds out the kind of a model by names and shapes of its parts (`comfy/model_detection.py`, read here)
- [ours] all rows of the table
