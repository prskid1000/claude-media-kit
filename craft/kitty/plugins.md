---
id: kitty/plugins
roles: kitty, revy, reversy
formats: all
steps: all
when: A job needs a node that does not exist, or one of our own plugins fails or gets old
gist: Our plugins live in the kit, are tested in a ComfyUI of their own, and a copy enters the real one only when a job needs it. The best plugin is the one not written.
words: own plugin, write node, new node, custom node, V3, schema, install, copy, test, comfy_nodes, KitCalm
see: kitty/nodes, kitty/comfyui, reversy/order, reversy/flow, revy/tests
---
## Do
1. Say what goes in, what comes out, and the number that shows it worked. No number, no plugin yet.
2. `engine.py nodes <word>` for the thing it does, in three different words. Write what you looked at into `why_own`.
3. `plugin.py new <name> "<what for>"` gives a small node that works. Change it; name `Kit...`.
4. `check.py`: a case where the node must help, one where it must do nothing, one picture alone. Compare with the input: a check that also passes without the node is none.
5. `plugin.py test <name>`: its own ComfyUI in a throwaway folder, on the processor, about half a minute. The queue goes on beside it.
6. A verb in `media.py`, a row in `MAP.md`, `sh kitlib/tests/all.sh`. The first real job puts it in and starts ComfyUI again by itself.
7. Look at a real take before and after. Then the `revy`.
8. First in one shot of one production, look, then the scene, then all. It needs a switch that turns only this off, so that a bad night does not cost the rest.
## Decide
| What is needed | Way |
|---|---|
| several known nodes in a row | a graph in `media.py`, no plugin |
| a foreign node has a fault | patch: `setup.py save-patch` |
| finished files: cut, colour, sound | FFmpeg or a script |
| arithmetic on pictures inside a job, or on the graphics card | our plugin |
| a new model | not a plugin question: `kitty/models` |
## Example
Walls in clips crawl. Searched for: flicker, temporal, denoise. The core evens out brightness, nothing holds still parts. `KitCalm`: each patch is averaged with the same patch of three frames before and after, less the more it differs. Check: a noisy wall crawls less than half as much; at a hard cut nothing runs over. [ours, built 28 Dec 2026]
## Avoid
- Network, other programs, reading or writing files, loading pickles: `plugin.py lint` refuses them. Files come through ComfyUI's own nodes.
- All frames on the card at once: 124 pictures of a clip do not fit beside a model. Hold only those in reach.
- Changing an input's name or meaning once a job used it. Add a new one with a default.
- An edit in `.comfyui/custom_nodes/kit-...`: that is only the copy; edit in the kit. An edited copy is neither replaced nor removed.
## With our tools
A pass counts for exactly this content and this ComfyUI; after an update `setup.py test` tries every installed plugin again, and the update is undone if one breaks.
MISSING: a comparison of speed on processor and card in the test.
## Checks
- Would the check fail if the node gave its input back unchanged?
- Tried with one picture, with an odd size, with a cut in it?
- Does a long loop stop when the job is broken off (`throw_exception_if_processing_interrupted`)?
## Sources
- [ComfyUI documentation](https://docs.comfy.org), Custom nodes: V3 schema, Lifecycle, Images and masks
- ComfyUI 0.48 source, `nodes.py`, `comfy_extras/nodes_canny.py`: how a plugin is found and what form the core uses (read here)
- Site Reliability Engineering (Google, 2017), ch. 27: first in one place, then everywhere, switch for each novelty (read)
- [ours] the order, the table, the example
