---
id: keeper/models
roles: keeper, researcher, producer
formats: all
steps: make
when: A model, node or ComfyUI should be added, updated or removed
gist: Change tools between productions, one at a time, with a way back and the same hard test shots before and after.
words: model update, comfyui update, install, checkpoint, node, plugin, rollback, disk space, upgrade, new model, remove model, patch
see: researcher/tools, rights/models, keeper/repair, reader/risk
---
## Do
1. Reason: a job that cannot be done, a safety repair, or a fault that is solved there. "New" is no reason.
2. Never while a production is between first take and lock. Pictures of the same scene from two versions differ.
3. Before: note versions, save patches, free space for old and new together, licence read (`rights/models`).
4. Source: maker or a widely used one, with sum. Weights as safetensors; other forms can run code when loaded.
5. Nodes are programs from strangers: read what they load and send, how often they are cared for, how many jobs need them.
6. One change. Then the same test shots with same seeds: old beside new, names off, judged by a critic.
7. Learned settings belong to the old version. After a change they are guesses again.
8. Keep the old one until one whole scene was made with the new one.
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
`fetch.py` (sums, continues), `models.json`, `setup.py check`, `test`, `update`, `save-patch`.
MISSING: a fixed list of hard test shots with stored results of each version.
## Checks
- Is a named production waiting for this change?
- Was the way back tried?
- Did the same shots run before and after?
## Sources
- [Google, Small changes](https://google.github.io/eng-practices/review/developer/small-cls.html): small single changes are easier to judge and to take back (read in part)
- [RMBG-2.0 model card](https://huggingface.co/briaai/RMBG-2.0), [OmniVoice model card](https://huggingface.co/k2-fsa/OmniVoice/raw/main/README.md): licence limits hidden in the model card (read)
- [ours] freeze between first take and lock; same-seed warning
