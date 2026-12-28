---
id: rights/models
roles: rights, producer, researcher, keeper, music, sound
formats: all
steps: design, make, release
when: You choose a model for a production or want to publish or earn with its results
gist: Read five lines of each licence before use: who may use it, where results may be shown, may one earn, what must be written, what ends it.
words: model licence, license, commercial use, non-commercial, minimax h3, yue2, omnivoice, stable audio, rmbg, allowed, earn money, region
see: rights/publish-map, rights/labels, rights/claims, keeper/models, researcher/tools
---
Not legal advice. State: 28 December 2026.
## Do
1. Open the licence at the maker's own page, not a summary and not a repackaged copy. Save text, link, date.
2. Note: person or company, income limit, countries, use of results, forbidden uses, words to display, what ends the permission.
3. Compare with the plan for the finished work, not with today's test.
4. A chain is as free as its strictest part: picture model + voice model + background remover + music.
5. Read again on the day of release.
## Decide
| Tool | What we found |
|---|---|
| MiniMax H3 (text of 2 Aug 2026) | results may not be used or shown in EU, UK, USA, South Korea (V.4); public results need a clear notice that a machine made them; "MiniMax H3" shown on the surface of commercial products that use the model (whether a film counts is unclear: put it into the credits); no copying of a person without consent, no false content to harm or to sway elections; own permission above 20 million dollars a year; the maker claims nothing in results and gives no promise for them |
| H3-Image (10 Nov 2026) | same kind and regions, the prompt helper model too; permission when all yearly income of you and your firms passes 1 million dollars, or when offering a service; asked at platform.minimax.io/console/license |
| Both | permission ends on the day you sue anybody by claiming that the model or a result infringes your right (VI.3); you answer for claims of others against the maker; the maker may change the forbidden uses: read exhibit A again |
| YuE2 (16 Sept 2026) | the maker's GitHub text lets private creators publish, sell and license songs, also for clients; no fee, credit welcome; no deceiving imitation; companies need a licence. The copy at Hugging Face shows only non-commercial: keep the GitHub text with date |
| OmniVoice | weights non-commercial (they come from non-commercial speech data), code free; no cloning without permission. Its sound part has its own licence. Whether the limit reaches each sound file is unsettled: treat as "do not earn" |
| RMBG-2.0 | non-commercial; paid licence for business. BiRefNet (MIT) does the same job without this limit |
| Stable Audio 3 | results are yours as far as law allows; commercial use needs registration; ends above 1 million dollars a year |
| SAM 3.1 | wide permission, no military use |
| SeedVR2, Whisper | Apache 2.0: free, also commercial |
Other models: `research/rights.md`, licence table.
## Avoid
- "Open source" as an answer. Weights, code and results can have three different rules.
- A faster or smaller copy of H3 taken as free: the mother licence goes with it.
- "Non-commercial" read as "I earn little". Adverts beside a clip may already be earning; ask the owner.
- The maker's paid web service mixed up with the weights at home: its terms and countries differ, and it is not local work.
- Asking for the exception too late. The maker says the closed regions are "not yet"; organisations ask by its web form, others by the address in the licence.
## With our tools
`models.json` lists models, `render.py` log names the model of each job.
MISSING: licence facts (regions, earning, words to show) as fields in `models.json`, and a command "may this production be shown in ...?" that reads them from the log.
## Checks
- Is every model used in the final cut in the list, also mask, upscale and voice?
- Is the strictest rule named as the rule of the whole film?
- Is a saved copy of each licence with date in the folder?
## Sources
All opened 28 December 2026.
- [MiniMax H3 licence](https://huggingface.co/MiniMaxAI/MiniMax-H3/raw/main/LICENSE), [MiniMax H3-Image licence](https://huggingface.co/MiniMaxAI/MiniMax-H3-Image/raw/main/LICENSE): sections III to VI, exhibit A (read)
- [YuE2 model licence, GitHub](https://raw.githubusercontent.com/multimodal-art-projection/YuE/main/MODEL_LICENSE) (read; compared with the Hugging Face copy)
- [OmniVoice model card](https://huggingface.co/k2-fsa/OmniVoice/raw/main/README.md), [RMBG-2.0 model card](https://huggingface.co/briaai/RMBG-2.0), model cards of SeedVR2, Whisper, BiRefNet, licence of SAM (read)
- [Stability AI Community License](https://stability.ai/community-license-agreement): registration, limit, results (read in part)
