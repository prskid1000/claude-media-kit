---
id: keeper/models
roles: keeper, researcher, producer
formats: all
steps: make
when: A model, node or ComfyUI should be added, updated or removed
gist: Change tools between productions, one at a time, with a way back and the same hard test shots before and after.
words: model update, comfyui update, install, checkpoint, node, plugin, rollback, disk space, upgrade, new model, remove model, patch
see: researcher/tools, rights/models, keeper/repair, reader/risk, keeper/comfyui, keeper/integrity
---
## Do
1. Reason: a job that cannot be done, a safety repair, or a fault that is solved there. "New" is no reason. Stable releases only, no nightly builds.
2. Never while a production is between first take and lock. Pictures of the same scene from two versions differ.
3. Before: note versions, save patches, free space for old and new together, licence read (`rights/models`).
4. Source: maker or a widely used one, with exact version and sum written down here. "Newest" at a repository can be another file tomorrow. Weights as safetensors; other forms can run code when loaded.
5. Nodes are programs from strangers: read what they load and send, how often they are cared for, how many jobs need them.
6. Write beforehand what must not get worse (faces, hands, time, memory). One change; a node together with the packages it asks for. Then the same test shots with same seeds: old beside new, names off, judged by a critic.
7. Learned settings belong to the old version. After a change they are guesses again.
8. Keep the old one until one whole scene was made with the new one. Try the way back before you need it.
9. Remove: which jobs, films, assets name it? Without it an old film cannot be made again; keep name, version and sum in its master folder.
## Decide
| Result | Do |
|---|---|
| better in hard shots, slower | use for hard shots only |
| equal | go back; fewer changes |
| better, licence narrower | private work only; owner |
| breaks a patch | repair the patch first, then judge |
## Avoid
- Updating everything at once: then nobody knows what broke.
- Believing that same seed gives the same picture after an update.
- Two models for one job "just in case": space and doubt.
## With our tools
`fetch.py` (continues, compares a sum if `models.json` has one; 4 of 20 entries have a version or sum). It has no help: any word after it other than `status` starts the downloads. Then `models.json`, `setup.py check`, `test`, `update`, `save-patch`.
`setup.py update` puts everything back when its test fails. That test is one small cut-out job and a look for failed imports: pictures and clips you must judge yourself.
MISSING: sums kept in `models.json` for most models; a fixed list of hard test shots with stored results of each version.
## Checks
- Is a named production waiting for this change?
- Was the way back tried?
- Did the same shots run before and after?
## Sources
- [ComfyUI documentation](https://docs.comfy.org), Update ComfyUI; Install custom nodes; System requirements: stable release, code with its packages
- Site Reliability Engineering (Google, 2017), ch. 8 Release engineering: known versions of every part; ch. 13: a way back that was tried; ch. 17: a small test after each change
- [Google, Small changes](https://google.github.io/eng-practices/review/developer/small-cls.html): small single changes are easier to judge and to take back (read in part)
- [RMBG-2.0 model card](https://huggingface.co/briaai/RMBG-2.0), [OmniVoice model card](https://huggingface.co/k2-fsa/OmniVoice/raw/main/README.md): licence limits hidden in the model card (read)
- [ours] freeze between first take and lock; same-seed warning
