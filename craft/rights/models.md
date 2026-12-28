---
id: rights/models
roles: rights, producer, researcher, keeper, music, sound
formats: all
steps: design, make, release
when: You choose a model for a production or want to publish or earn with its results
gist: Read four lines of each licence before use: who may use it, where results may be shown, may one earn, what must be written.
words: model licence, license, commercial use, non-commercial, minimax h3, yue2, omnivoice, stable audio, rmbg, allowed, earn money, region
see: rights/publish-map, rights/labels, keeper/models, researcher/tools
---
Not legal advice. State: 28 December 2026.
## Do
1. Open the licence at the maker's own page, not a summary and not a repackaged copy. Save text, link, date.
2. Note: person or company, income limit, countries, use of results, forbidden uses, words to display, end of permission.
3. Compare with the plan for the finished work, not with today's test.
4. A chain is as free as its strictest part: picture model + voice model + background remover + music.
5. Read again on the day of release.
## Decide
| Tool | What we found |
|---|---|
| MiniMax H3 (2 Aug 2026) | results may not be used or shown in EU, UK, USA, South Korea; machine-made must be told clearly; "MiniMax H3" shown on commercial products; own permission above 20 million dollars a year |
| H3-Image (10 Nov 2026) | same kind and regions; permission above 1 million dollars or when offering a service |
| YuE2 | the maker's GitHub text lets private creators publish and sell their songs; the copy at Hugging Face shows only non-commercial. Keep the GitHub text with date |
| OmniVoice | weights non-commercial; no copying of voices without permission |
| RMBG-2.0 | non-commercial; paid licence for business |
| Stable Audio 3 | outputs are yours as far as law allows; commercial use needs registration; ends above 1 million dollars a year |
Other models in use: `research/rights.md`, licence table.
## Avoid
- "Open source" as an answer. Weights, code and results can have three different rules.
- "Non-commercial" read as "I earn little". Adverts beside a clip may already be earning; ask the owner.
- Asking for the exception too late. For regions outside, the maker names a contact for a written permission.
## With our tools
`models.json` lists models, `render.py` log names the model of each job.
MISSING: licence facts (regions, earning, words to show) as fields in `models.json`, and a command "may this production be shown in ...?" that reads them from the log.
## Checks
- Is every model used in the final cut in the list?
- Is the strictest rule named as the rule of the whole film?
- Is a saved copy of each licence with date in the folder?
## Sources
- [MiniMax H3 licence](https://huggingface.co/MiniMaxAI/MiniMax-H3/raw/main/LICENSE), [MiniMax H3-Image licence](https://huggingface.co/MiniMaxAI/MiniMax-H3-Image/raw/main/LICENSE): region, display, income, contact (read)
- [YuE2 model licence, GitHub](https://raw.githubusercontent.com/multimodal-art-projection/YuE/main/MODEL_LICENSE): permission for private creators, 16 Sept 2026 (read; compared with the Hugging Face copy)
- [OmniVoice model card](https://huggingface.co/k2-fsa/OmniVoice/raw/main/README.md), [RMBG-2.0 model card](https://huggingface.co/briaai/RMBG-2.0), [Stability AI Community License](https://stability.ai/community-license-agreement): non-commercial weights; registration (read)
