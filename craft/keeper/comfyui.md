---
id: keeper/comfyui
roles: keeper, researcher, reader
formats: all
steps: make
when: ComfyUI does not start, a node is missing, a model does not load, or pictures come out black or wrong
gist: Suspect the added nodes first, then the model file, then memory; switch off half at a time and read the start log instead of guessing.
words: comfyui error, custom node, import failed, value not in list, deserializing header, black image, vae, out of memory, startup log, workflow, flags, channels
see: keeper/repair, keeper/models, keeper/history, keeper/faults
---
## Do
1. Read the log from the start. A node whose import failed does not stop ComfyUI; it is only missing later.
2. Same job without added nodes (`--disable-all-custom-nodes`). Gone? Then let them in again with `--whitelist-custom-nodes`, half at a time. About fifteen nodes need four rounds.
3. Still there? Small job made of built-in nodes only, dummy picture.
4. Rule out stored results: `--cache-none`. An old result can hide a repair.
5. Code and its packages belong together. New code with old packages is a usual cause; use the exact numbers of its `requirements.txt`, through `setup.py`.
6. After an update compare the flags of `main.py --help` with ours: names change.
7. Report to the maker: versions, card, steps, smallest workflow, log, what changed. Without our prompts and names; sending = owner's yes.
## Decide
| Sign | Look first at |
|---|---|
| "Value not in list" | file missing, other name or other folder |
| "Error while deserializing header" | file cut short or damaged: size and sum |
| channel numbers do not fit (4 against 16) | encoder, picture decoder and model of different families |
| black picture | decoder in half precision; try full, or `--force-upcast-attention` |
| out of memory | other job or program, size, frames; then a smaller form of the model |
| slower after an update | flags and offload to memory, before the model |
| same seed, other picture | other version of node, model or PyTorch; `--deterministic` is slower and promises nothing |
## Avoid
- Nightly builds while a production runs, and a new PyTorch in its first two weeks.
- Installing packages by hand into the environment: the next check knows nothing of it.
- "Speed" flags in the hope of more: many make it slower. Measure one hard shot.
- Listening on anything but 127.0.0.1: the server has no login.
- Reading the workflow inside a picture as proof of origin: it can be edited and lacks models and inputs.
## With our tools
`engine.py start`, `status`, `free`, `node <Class>`; `setup.py check`, `test`, `patch`.
MISSING: starting with chosen nodes only; `engine.py` has fixed flags.
## Checks
- Does the fault appear without added nodes?
- Does the start log name a failed import?
- Do size and sum of the model fit the source?
## Sources
- [ComfyUI documentation](https://docs.comfy.org), Troubleshooting (overview, model issues, custom node issues); Update ComfyUI; Startup flags; Self-hosting; Workflow metadata; System requirements
- Site Reliability Engineering (Google, 2017), ch. 12: halving, simplest case first
