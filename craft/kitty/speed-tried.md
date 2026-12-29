---
id: kitty/speed-tried
roles: kitty, reversy, rechy, bossy
formats: all
steps: make
when: Someone wants pictures, clips or voices to come faster, or a new speed patch, flag, version or trick turns up.
gist: What was already tried or read for speed, with the measured result; look here first and do not test a dead end twice.
words: speed, faster, slow, patch, benchmark, bench, cache, offload, load, unload, memory, attention, compile, TeaCache, dead end, banned, tried, seconds
see: kitty/comfyui, kitty/order, reversy/order
---
## Why
Speed ideas sound alike and come back. Two that looked worth 15 s a picture brought 0 to 1 s when measured [ours, 29 Dec 2026].

## Do
1. Look in the tables. A dead end is tested again only if the model, the card or that part of ComfyUI has changed; write which.
2. Before building: read in the log where the seconds go. An idea can save no more than its part takes.
3. Test on a copy of ComfyUI on another port, main one unloaded: warm-up job, then the same jobs with and without. Same seed; the decoded picture must give the same md5 (`ffmpeg -v error -i X.png -f md5 -`).
4. Under 3 % is noise: drop it. Write the result here the same day, also a bad one, and delete the draft.

**Where the time goes, picture of 4 megapixels, three references, 12 GB laptop card:** about 52 s; 29 s drawing (6 steps), the rest nearly all text model reading order and pictures. Same order with a new seed: 34 s, because the reading is kept.

| Tried here | Result | Verdict |
|---|---|---|
| Keep encoded reference pictures (memo) | 52.2 s with, 52.2 s without; second job 0.9 s; same pictures. Only its VAE half took effect; the text model's half did not | dropped |
| Read all orders first, then draw all | three pictures 163.7 s, singly about 167 s; same pictures | dropped: the reading itself is slow, not the change of models |
| Same order, several seeds, back to back | 54 to 34 s | use it, but a new seed is no cure |
| Four patches for clips (one-pass scale, shared input, merged segments, exact kernels) | 4.4 to 3.9 s a step on clips, frames the same; little for pictures | open: drafts, not switched on; test before long clip work |
| Enlarging in threads (ComfyUI PR 17734) | 53 to 15.5 ms a frame on the processor | open, same |

| Read, not tried | Why not |
|---|---|
| TeaCache, EasyCache, forecast caches, 2-step models, reference pruning | change the picture; the owner allows no loss |
| Other attention backends | the result may differ by backend (PyTorch docs); ours is in use already |
| torch.compile node | switches dynamic memory off; open faults with mixed-precision models |
| Newer PyTorch or CUDA, ComfyUI 0.50 | no measured gain found for our work |
| Pinning memory by hand | can be slower (PyTorch tutorial) |

**Already on:** NVFP4 files, dynamic memory, async loading, pinned memory.
**Costs nothing:** a cooler card. It ran at about 85 C and held itself back; 4 to 8 % is an estimate, not measured.

## Avoid
- Gains from another card, model or number of steps taken as ours.
- One run each: clock and heat alone move it by some percent.

## Checks
- Is the result in the table, with date and seconds?
- Same md5 with and without?

## Sources
- [ours] tests of 28 and 29 Dec 2026, RTX 5070 Ti Laptop, ComfyUI 0.48.
- https://docs.pytorch.org/docs/2.16/generated/torch.nn.functional.scaled_dot_product_attention.html
- https://docs.pytorch.org/tutorials/intermediate/pinmem_nonblock.html
- https://github.com/Comfy-Org/ComfyUI/pull/17734
