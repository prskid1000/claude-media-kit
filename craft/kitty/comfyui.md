---
id: kitty/comfyui
roles: kitty, rechy, revy
formats: all
steps: make
when: ComfyUI does not start, a node is missing, a model does not load, or pictures come out black or wrong
gist: Suspect the added nodes first, then the model file, then memory; switch off half at a time and read the start log instead of guessing.
words: comfyui error, custom node, import failed, value not in list, deserializing header, black image, vae, out of memory, startup log, workflow, flags, channels
see: kitty/speed-tried, kitty/repair, kitty/models, kitty/history, kitty/faults, kitty/nodes
---
## Do
1. Read the log from the start. A node whose import failed does not stop ComfyUI; it is only missing later.
2. Same job without added nodes (`--disable-all-custom-nodes`). Gone? Then let them in again with `--whitelist-custom-nodes`, half at a time. About fifteen nodes need four rounds.
3. Still there? Small job made of built-in nodes only, dummy picture.
4. Rule out stored results: `--cache-none`. An old result can hide a repair.
5. Code and its packages belong together. New code with old packages is a usual cause; use the exact numbers of its `requirements.txt`, through `setup.py`.
6. After an update compare the flags of `main.py --help` with ours: names change.
7. Before a second restart copy `.state/logs/comfyui.log`: only one older log is kept.
8. Report to the maker: system, versions of ComfyUI, Python and PyTorch, card and driver, list of nodes, smallest workflow, log, what changed. Without our prompts and names; sending = owner's yes.
## Decide
| Sign | Look first at |
|---|---|
| "Value not in list" | file missing, other name or other folder; just copied in: ask again, or restart |
| "Error while deserializing header" | file cut short or damaged: size and sum; also a full disk while it was fetched |
| "mat1 and mat2 shapes cannot be multiplied" | text encoder or control model belongs to another family |
| channel numbers do not fit (4 against 16) | encoder, picture decoder and model of different families |
| black picture | picture decoder in half precision (`--fp16-vae`); try full, or `--force-upcast-attention` |
| out of memory | in this order: other job or program, `engine.py free`, fewer frames or smaller size, decoding in tiles, smaller form of the model. GGUF saves memory but can be more than twice as slow as int8 |
| slower after an update | flags and offload to memory, before the model. `--lowvram` does nothing while dynamic memory is on (the default on Nvidia) |
| same seed, other picture | other version of node, model or PyTorch; `--deterministic` is slower and promises nothing |
## Avoid
- Nightly builds while a production runs, and a new PyTorch in its first two weeks.
- Several new nodes at once. One that pins an exact package version can break those that came before it; the last one in wins.
- Installing packages by hand into the environment: the next check knows nothing of it.
- "Speed" flags in the hope of more: many make it slower. Measure one hard shot.
- Listening on anything but 127.0.0.1: the server has no login.
- Reading the workflow inside a picture as proof of origin: it can be edited and lacks models and inputs.
## With our tools
`engine.py start`, `status`, `free`, `node <Class>`; `setup.py check`, `test`, `patch`. While it runs, a browser or `curl` on `http://127.0.0.1:8199` shows `/system_stats`, `/queue`, `/history/<id>` and `/object_info/<Class>` (inputs and allowed values of a node).
MISSING: starting with chosen nodes only; `engine.py` has fixed flags.
## Checks
- Does the fault appear without added nodes?
- Does the start log name a failed import?
- Do size and sum of the model fit the source?
## Sources
- [ComfyUI documentation](https://docs.comfy.org), Troubleshooting (overview, model issues, custom node issues); Update ComfyUI; Startup flags; Server routes; Self-hosting; Workflow metadata; System requirements
- Site Reliability Engineering (Google, 2017), ch. 12: halving, simplest case first
