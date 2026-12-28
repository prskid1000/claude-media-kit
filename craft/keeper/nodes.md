---
id: keeper/nodes
roles: keeper, reader
formats: all
steps: all
when: You read, repair or patch the code of a ComfyUI node, or build a job graph by hand
gist: A node is a small class with declared inputs and outputs; most faults are a lost dimension, a wrong order of axes, or a stored result that hides your repair.
words: node code, plugin, patch, INPUT_TYPES, IS_CHANGED, tensor, mask shape, batch, graph json, api format, cache, latent, execution order, python
see: keeper/comfyui, keeper/repair, keeper/models, reader/tests
---
## Do
1. Find the class: the plugin's `__init__.py` gives a table from node name to class (`NODE_CLASS_MAPPINGS`), or, in the newer form, a function `comfy_entrypoint`. If both are there, the table wins and the function is not called.
2. Read four things: inputs, outputs, the function that runs (`FUNCTION`; always `execute` in the newer form), and the function that decides about running again.
3. Print shape, type, smallest and largest value where data comes in and where it goes out. That finds most faults in one run.
4. Repair, then change the seed or an input, so that no stored result answers for you.
5. `setup.py save-patch <name> <title>`, then `setup.py test`. An edit without a patch blocks the next update, and lives only in that one folder.
## Decide
| Data | Order of axes |
|---|---|
| IMAGE | batch, height, width, colour; values 0 to 1 |
| MASK | batch, height, width; no colour axis |
| LATENT | a dict; under `samples`: batch, channels, height, width; video models add time |
| PIL, OpenCV | no batch; 0 to 255; OpenCV has blue first |

| Sign | Cause |
|---|---|
| works with several pictures, fails with one | somewhere a batch of one lost its first axis |
| picture turned on its side or in stripes | channel first and channel last mixed |
| mask works the wrong way round | loading turns transparency over: clear parts become 1 |
| mask is 64 x 64 | the picture had no transparency; this is the empty stand-in |
| "truth value ... ambiguous" | `if x:` on a tensor; use `if x is not None:` |
| "object is not iterable", or one output cut into pieces | `return (image)` without the comma |
| node never runs again | `IS_CHANGED` returns True each time; equal to last time means "unchanged". Give a sum of the file |
| node runs every time | it returns `NaN`, or a random number without a seed input |
| settings outside the limits pass | the node's own `VALIDATE_INPUTS` switches the usual check off for each input it names |
| order of two branches differs from run to run | only links fix the order; never rely on it otherwise |
## Example
A cut-out node fails on single stills, fine on clips. Printed shapes: mask arrives as (height, width). A helper used `squeeze()`, which drops every axis of size one. Repair: name the axis, `squeeze(-1)`. Test: one picture and three, both must give three axes.
## With our tools
Graphs for the engine have the short form: number of a node, `class_type`, `inputs`; a link is `["4", 0]`, node 4, first output. A workflow saved in the page has another form with places and colours; export it there as API. Inputs that grow are written with a dot: `images.image0`.
`engine.py node <Class>` prints inputs and allowed values. The engine fills in defaults, names a missing input before the graphics card works, and gives each run its own file name.
## Avoid
- Holding values in the class between runs; the newer form wipes them.
- Reading a model file or a network address in the input list: it runs each time the list of nodes is asked for.
- Changing the order or names of inputs of a node old jobs use. Add new ones as optional, at the end.
## Checks
- Tried with one and with several pictures, with and without mask?
- Did the node really run, or did a stored result answer?
- Is the edit in a patch file?
## Sources
- [ComfyUI documentation](https://docs.comfy.org), Custom nodes: Properties, Lifecycle, Images and masks, Tensors, Lists, Hidden inputs, V3 migration; Execution model; Workflow API format
- [ours] signs seen from outside, example (invented)
