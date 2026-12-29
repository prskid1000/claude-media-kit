---
id: reversy/order
roles: reversy, kitty, bossy
formats: all
steps: all
when: Something foreign must be understood: a plugin, a node, a model file, a workflow, a picture that somebody else's tool made
gist: Ask one question, look for the answer from outside to inside, prove it on a small case, write a plan that somebody else can build from.
words: order, steps, reverse engineer, how does it work, foreign plugin, node, model file, safetensors, gguf, workflow, start
see: kitty/speed-tried, reversy/flow, reversy/faults, kitty/plugins, kitty/nodes, kitty/models
---
## Do
1. Write the question in one sentence: "How does it hold the face while the light changes?" Not "understand the plugin".
2. Do we have it? Search the running ComfyUI for the thing it does, not for its name. A node of the core is better than any plugin.
3. From outside: help text, inputs and outputs, licence, what it downloads. Often this answers the question.
4. Find the one function that works on the data. Follow the data, not the files: where does the picture come in, what shape has it, what leaves?
5. Write each step as arithmetic, without its names: "mean over 7 frames, weight falls with the difference".
6. Prove it: a small input with a known answer. A grey wall with noise, one white dot, two frames that are equal.
7. Which steps matter? Leave one out in thought or in our own test graph. Much code only loads, resizes and shows.
8. Plan, then handoff. You do not build.
By need: `reversy/faults` (you want to know how findings about foreign code or models usually go wrong)
## Decide
| What lies there | Look with |
|---|---|
| plugin, node | `xray.py plugin`, `xray.py node`, then the named lines |
| model file: which kind, does it fit our loader | `xray.py model`, `xray.py same` with one we know |
| a picture or clip with a workflow inside | `xray.py flow` |
| a pickle (.ckpt, .pt, .pth, .bin) | never open: ask for the safetensors form |
| a compiled part (.pyd, .dll, .so) | stop: the owner decides, we do not use it |
## Example
Question: why does an upscaler keep skin and ours not? Its node has a second output, a mask of flat parts. The function takes the local spread of each patch and mixes less sharpening where it is small. Plan: core nodes can do it, blur, difference, mask. No plugin needed. (Invented example.)
## Avoid
- Reading the whole repository from the first file to the last.
- Trusting the description on its page: read what the code does.
- Installing it "to see": its start code runs with all your rights.
## With our tools
`xray.py` never runs what it reads. `engine.py run <graph.json>` tries an idea on nodes we have.
## Checks
- Can kitty build it from the plan without opening the original?
- Is every claim marked proved or guess?
- Was the core of ComfyUI searched first?
## Sources
- [ComfyUI documentation](https://docs.comfy.org), Custom nodes: what a node declares and when its code runs
- [Safetensors format](https://github.com/huggingface/safetensors): the head is plain JSON and can be read without loading the numbers
- [ours] the order of steps, the example, the rule on compiled parts
