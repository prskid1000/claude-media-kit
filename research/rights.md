# Rights and originality checks for the local media kit

Researched 2026-12-27. **This is practical risk reduction for a personal user, not legal advice.** Before a large release, a commercial client job or any complaint, ask a lawyer in the country concerned.

**Labels used**
- [S#] = a source in section 1 that I opened.
- **[snippet]** = seen only in a search summary; not verified.
- **[proposal]** = my design choice or starting number; no source backs the exact value.

## Main points

1. **The H3 and H3-Image licences are the biggest publishing problem.** Both forbid use or display of *outputs* in the EU, UK, South Korea and USA [S1, S3]. A worldwide public upload reaches those places. No similarity check fixes this.
2. **Not naming a character does not prevent copying it.** Two generic words ("videogame, plumber") can produce a known character [S20].
3. **Not knowing the original is a weak defence.** Japan's official overview says reliance is generally assumed if the work was in the training data, even when the user did not know it [S13].
4. **No tool searches "all known works" locally.** Local scores compare against pictures already in hand. Finding the candidates is Claude's job, through recognition and text search.
5. **OmniVoice and RMBG-2.0 weights are non-commercial.** YuE2 lets individuals earn from songs, but only the GitHub licence copy says so.
6. **No new model is needed now.** Pillow, SciPy, OpenCV, ONNX Runtime and an ffmpeg build with the Chromaprint muxer are already present.

---

## 1. Sources

"Full" = whole text read. "Part" = relevant passages extracted or read through a page-reading tool.

| # | Title and URL | Date | Read | What it shows |
|---|---|---|---|---|
| S1 | [MiniMax H3 licence](https://huggingface.co/MiniMaxAI/MiniMax-H3/raw/main/LICENSE) | 2026-08-02 | Full | Territory limit covers outputs; public AI disclosure; commercial terms |
| S2 | [MiniMax H3 licence Q&A](https://huggingface.co/MiniMaxAI/MiniMax-H3/raw/main/docs/QA-about-License.md) | repo updated 2026-11-24 | Full | Reasons for the limit, including MiniMax's US copyright litigation; application route |
| S3 | [MiniMax-H3-Image licence](https://huggingface.co/MiniMaxAI/MiniMax-H3-Image/raw/main/LICENSE) | 2026-11-10 | Full | Same territory rule; lower revenue limit of USD 1 million |
| S4 | [Comfy docs: H3 commercial licensing](https://docs.comfy.org/tutorials/video/minimax/minimax-h3) | 2026 | Part | Free commercial use only outside the excluded places; "same territory rule applies to where your outputs are used" |
| S5 | [YuE2 MODEL_LICENSE on GitHub](https://raw.githubusercontent.com/multimodal-art-projection/YuE/main/MODEL_LICENSE) | 2026-09-16 | Part | CC BY-NC plus permission for individuals to sell outputs |
| S6 | [YuE2-3B LICENSE on Hugging Face](https://huggingface.co/m-a-p/YuE2-3B/raw/main/LICENSE) | repo updated 2026-10-06 | Part | CC BY-NC only; its opening terms lack the individual permission |
| S7 | [OmniVoice model card](https://huggingface.co/k2-fsa/OmniVoice/raw/main/README.md) and its [audio tokenizer licence](https://huggingface.co/k2-fsa/OmniVoice/raw/main/audio_tokenizer/LICENSE) | 2026-11-20 | Part | Weights non-commercial; unauthorised cloning prohibited; separate Boson terms for the tokenizer |
| S8 | [Stability AI Community License](https://stability.ai/community-license-agreement) | 2024-07-05 | Full | User owns outputs; commercial use needs registration; USD 1 million limit |
| S9 | [RMBG-2.0 card](https://huggingface.co/briaai/RMBG-2.0) | repo updated 2026-11-16 | Part | Non-commercial weights; commercial use needs an agreement |
| S10 | [SAM License](https://raw.githubusercontent.com/facebookresearch/sam3/main/LICENSE) | 2025-11-19 | Full | Broad use; no non-commercial limit |
| S11 | [Gemma terms](https://ai.google.dev/gemma/terms) | current page | Part | Stable Audio 3's text encoder: "Google claims no rights in Outputs" |
| S12 | [US Copyright Office, AI Part 2: Copyrightability](https://www.copyright.gov/ai/Copyright-and-Artificial-Intelligence-Part-2-Copyrightability-Report.pdf) | 2025-01-29 | Part | Prompts alone are not enough; human parts can be protected; notes on Japan and India |
| S13 | [Japan Copyright Office: AI and Copyright overview](https://www.bunka.go.jp/english/policy/copyright/pdf/94055801_01.pdf) | 2024-05 | Part | Similarity plus dependence; style; AI output copyright. Not binding |
| S14 | [Ueno: General Understanding on AI and Copyright](https://www.wipo.int/documents/d/office-japan/docs-en-tatsuhiro-ueno_general-understanding-on-ai-and-copyright-in-japan_set.pdf) | 2025 | Part | Confirms the "user did not know" position |
| S15 | [UK Report on Copyright and AI](https://assets.publishing.service.gov.uk/media/69ba692226909a14239612e4/CP2602959_-_Report_on_Copyright_and_Artificial_Intelligence_web.pdf) | 2026-03 | Part | Proposes removing protection for wholly computer-generated works; replica right only being explored |
| S16 | [EU Article 50 guidelines, C(2026) 5054](https://mdi-europa.com/wp-content/uploads/2026/08/Guidelines_on_the_implementation_of_the_transparency_obligations_for_certain_AI_systems_under_Article_50_of_the_AI_Act_BZptWqHk0IKg1dTlDDAp41PSFY_131215.pdf) (copy) | 2026-07-20 | Part | Personal-use exclusion; earning regularly counts as professional; examples that are not deep fakes |
| S17 | [AI Act Article 50](https://artificialintelligenceact.eu/article/50/) and [Article 3](https://artificialintelligenceact.eu/article/3/) | applies 2026-08-02 | Part | Marking and deep-fake disclosure; definitions |
| S18 | [EU code of practice page](https://digital-strategy.ec.europa.eu/en/policies/code-practice-ai-generated-content) | 2026 | Part | Voluntary code finished 2026-06-10; EU icons |
| S19 | [MeitY FAQ on India's 2026 IT Rules amendment](https://www.meity.gov.in/static/uploads/2025/10/065b6deb585441b5ccdf8be42502a49c.pdf) | 2026-02-10 | Part | Definition of synthetic information; labels; user declaration |
| S20 | [Fantastic Copyrighted Beasts](https://arxiv.org/html/2406.14526) | 2024 | Part | Unnamed characters appear; rewriting plus negatives works best |
| S21 | [Diffusion Art or Digital Forgery?](https://arxiv.org/pdf/2212.03860) | 2022-12 | Part | Stable Diffusion copies; SSCD above 0.5 used to find them |
| S22 | [SSCD repository](https://github.com/facebookresearch/sscd-copy-detection) and [paper](https://arxiv.org/pdf/2202.10261) | 2022 | Part | Copy-detection model, use and choices |
| S23 | [CCIP model card](https://huggingface.co/deepghs/ccip) and [API page](https://dghs-imgutils.deepghs.org/main/api_doc/metrics/ccip.html) | files 2024 | Part | Anime character similarity; per-model thresholds |
| S24 | [ImageHash README](https://github.com/JohannesBuchner/imagehash) | current | Part | Near-duplicate hashes; crop, mirror and rotation limits |
| S25 | [Carroll Shelby v. Halicki, 9th Cir.](https://cdn.ca9.uscourts.gov/datastore/opinions/2025/05/27/23-4008.pdf) | 2025-05-27 | Part | US three-part character test; stock characters fail |
| S26 | [Structured Asset Sales v. Sheeran, 2d Cir.](https://caselaw.findlaw.com/court/us-2nd-circuit/116663909.html) | 2024-11-01 | Part | Common chords plus common rhythm not protectable |
| S27 | [Raja Pocket Books v. Radha Pocket Books, Delhi HC](https://indiankanoon.org/doc/1572079/) | 1996-12-06 | Part | Nagraj/Nagesh: name, costume, powers and story together |
| S28 | [Krishika Lulla case note](https://www.bananaip.com/intellepedia/copyright-title-literary-work-india-krishika-lulla-case-law/) | case 2015 | Part | India: a title alone has no copyright |
| S29 | [US Copyright Office Circular 33](https://www.copyright.gov/circs/circ33.pdf) | current | Part | Names, titles and typefaces not protected by US copyright |
| S30 | [EU IP Helpdesk: GEMA v Suno](https://intellectual-property-helpdesk.ec.europa.eu/news-events/news/german-court-finds-suno-liable-copyright-infringement-over-ai-generated-music-2026-08-28_en) | 2026-08-28 | Part | Six compositions recognisable in outputs; provider liable; not final |
| S31 | [WIPO Magazine: Arijit Singh](https://www.wipo.int/en/web/wipo-magazine/articles/ai-voice-cloning-how-a-bollywood-veteran-set-a-legal-precedent-73631) | case 2024 | Part | Interim protection of voice, vocal style, manner and signature |
| S32 | [Japan voice-rights guidance summary](https://www.onyxstudios.ai/blog/japan-voice-publicity-rights-guideline) (vendor blog) | 2026 | Part | Who listeners think is speaking matters more than voiceprint similarity |
| S33 | [Deepfake law tracker](https://www.afterlife.ai/deepfake-laws-by-country) (secondary) | 2026-12 | Part | Denmark from 2027-01-01; NO FAKES Act not passed |
| S34 | [YouTube: disclosing AI content](https://support.google.com/youtube/answer/14328491) | current | Part | Realistic content and AI music; automatic C2PA labels |
| S35 | [Instagram AI label guide](https://deepege.com/en/guides/instagram-ai-content-label/) (third party) | 2026-12 | Part | Realistic AI content; reach penalty from 2026-12-02 |
| S36 | [AcoustID web service](https://acoustid.org/webservice) | current | Part | What a lookup sends; non-commercial; user key needed from 2027-01-01 |
| S37 | [MusicBrainz API](https://musicbrainz.org/doc/MusicBrainz_API) | current | Part | One request a second; free for non-commercial use |
| S38 | [Wikidata licensing](https://www.wikidata.org/wiki/Wikidata:Licensing) | current | Part | Structured data is CC0 |
| S39 | [USPTO: likelihood of confusion](https://www.uspto.gov/trademarks/search/likelihood-confusion) | current | Part | Sound, look, meaning and related goods |
| S40 | [USPTO data guide](https://signa.so/blog/uspto-trademark-api-guide) (vendor blog) | 2026-10 | Part | No documented search API; bulk data exists |
| S41 | [TMview guide](https://signa.so/blog/tmview-api-guide) (vendor blog) | 2026-11-13 | Part | Manual search is fine; scraping forbidden |
| S42 | [MelodySim](https://arxiv.org/pdf/2505.20979) | 2025 | Part | Melody similarity method; authors warn its rule may not generalise |
| S43 | [OFL FAQ](https://openfontlicense.org/ofl-faq/) | current | Part | Open fonts allowed in artwork, logos and video, including commercial |
| S44 | [C2PA supported formats](https://raw.githubusercontent.com/contentauth/c2pa-rs/main/docs/supported-formats.md) | current | Part | PNG, JPEG, WebP, MP4, WAV, FLAC, MP3 and more |
| S45 | [AI copyright case update](https://www.nortonrosefulbright.com/en/knowledge/publications/ce8eaa5f/ai-in-litigation-series-an-update-on-ai-copyright-cases-in-2026) | 2026-03 | Part | Thaler final; Midjourney case pending |
| S46 | [MiniMax motion to dismiss denied](https://cryptonews.net/news/legal/32927949/) (news repost) | 2026-05-26 | Part | Studios' case against Hailuo continues; no finding of infringement |
| S47 | [Chambers: India AI and IP](https://chambers.com/practice-guides/guides/ai-intellectual-property/india/trends-and-developments) | 2026 | Part | ANI v OpenAI interim decision, 2026-07-24 |

I also read the tags and file lists for the repackaged models in this kit. The Comfy-Org, FastVideo and Abiray H3 files all point back to MiniMax's licence.

**Not opened:** the SAM 3.1 and Stable Audio 3 repositories are gated. I read Meta's public SAM licence and Stability's public licence instead. TikTok's own page, Instagram's own page and AniList's terms failed to load.

---

## 2. What the law protects

### 2.1 By right

| Right | Usually protects | Usually does not protect | Effect on the kit |
|---|---|---|---|
| Copyright: picture, text, film | Specific creative expression | Ideas, facts, common themes | Compare the actual combination of details |
| Character protection | A distinctive, consistent character | Stock types. In the US a "magician in standard magician garb" fails [S25] | A generic ninja is fine; the same ninja with a known costume, mark, powers and name is not |
| Style | Nothing as a bare idea; shared *expression* can still infringe [S13] | "Watercolour", "1990s cel look" | Describe technique; never name a living artist or studio |
| Trade mark | Names, logos and sometimes characters as signs of origin | Same word for unrelated goods can coexist (Dove soap, Dove ice cream) [S39] | Check sound, look, meaning and field |
| Titles | Little or no copyright alone [S28, S29]; trade mark or passing off may apply | Common words | Search exact and similar titles in the same field |
| Song composition | Melody, lyrics and original arrangement | Common chords and basic rhythm [S26] | Check melody and lyrics; ignore common chord progressions |
| Sound recording | That actual recording, including samples | An independent performance is not the same recording, but still uses the composition | No unlicensed samples; a cover still needs composition rights |
| Voice and likeness | A person's identity: voice, face, name, manner | Generic voice qualities | Consent, no soundalikes, no implied endorsement |
| Typeface | US: no copyright in the typeface design [S29]. Font *files* have licences | - | Keep the licence file; rules differ by country |

### 2.2 By region

| Topic | India | USA | EU and UK | Japan |
|---|---|---|---|---|
| Characters | Protected in practice. *Nagraj* weighed name, costume, powers and story together; interim ruling [S27] | Three-part test: physical and conceptual qualities, consistent traits, especially distinctive [S25] | No single character test verified here; treat a distinctive character as protected | Similarity of creative expression plus dependence [S13] |
| Copying without knowing | Not verified for AI | Not verified for AI; do not rely on ignorance | Munich: recognisable compositions in outputs infringed. Provider, not simple prompter, was liable; not final [S30] | Dependence generally assumed if the work was trained on, even if the user did not know it [S13, S14] |
| Personal use | Fair dealing exists; its reach over AI output not verified | Fair use depends on the case | Exceptions vary by country | Creating and viewing for private use can be exempt; uploading is judged separately [S13] |
| Ownership of AI output | Law names "the person who causes the work to be created" for computer-generated works; use for AI is unclear [S12] | Human author needed; prompts alone not enough [S12] | EU: wholly AI output unlikely to be protected. UK: section 9(3) still exists, but government proposes removal [S15] | Depends on creative intention and contribution, not the number of tries alone [S13] |
| Voice and likeness | Court-made personality rights. Arijit Singh order covers voice and singing manner, but is interim [S31] | State laws vary. Federal NO FAKES Act not passed as of 2026-12-10 [S33] | No single right. UK exploring one [S15]. Denmark's starts 2027-01-01 [S33] | Voice can carry publicity rights. The question is whether listeners attribute it to the person [S32] |
| Trade marks | National register; sound and meaning mattered in *Nagraj* | Sound, look, meaning and related goods [S39] | EU-wide, national and UK registers are separate | National register; detail not researched |

### 2.3 Position of AI output, December 2026

- **US:** the Supreme Court declined *Thaler* on 2026-03-02, so the human-author rule stands [S45]. *Allen v. Perlmutter*, about heavy prompting, was still undecided on 2026-12-04 **[snippet]**.
- **Characters:** studio cases against Midjourney and MiniMax are pending. MiniMax lost its motion to dismiss in May 2026; that is not a finding of infringement [S46].
- **Music:** *GEMA v Suno* used the original lyrics and titles as prompts, and the court still held the provider liable [S30]. This does not make users safe.
- **India:** the July 2026 *ANI v OpenAI* ruling refused an interim order. It is preliminary and concerns training and search-based text output [S47].

**Practical meaning:** the user may be unable to stop others copying a purely generated image. Keep evidence of human work: sketches, written designs, selection, edits, lyrics, arrangement and page layout.

### 2.4 Disclosure duties

| Place | Rule | Kit action |
|---|---|---|
| H3 and H3-Image licence | Public posts must be "clearly and prominently" disclosed as machine-generated [S1, S3] | **Always label**, even cartoons and non-commercial posts |
| EU AI Act Article 50 | Applies from 2026-08-02. Purely personal, non-professional users fall outside deployer duties; regular economic benefit counts as professional [S16] | Label realistic people, places and events. Treat a monetised channel as professional |
| EU artistic work | Lighter disclosure, not an exemption, when it contains a deep fake [S16] | Use a credit or description that does not spoil the work |
| EU cartoons and fictional voices | Often not a deep fake; the guidelines list a fictional character voice without deception as an example [S16] | Label anyway because of the model licence |
| India | Covers realistic audio and visuals likely to pass as a real person or event. Large platforms must collect a user declaration [S19] | Answer the upload question truthfully; keep metadata |
| YouTube | Realistic altered or generated content, and AI music that is the main focus. Clear fantasy animation and cloning one's own voice for voice-over are listed exceptions [S34] | Set "AI use" in Studio; C2PA can trigger a label |
| Instagram | Realistic images, video and audio; stylised cartoons exempt. Missing labels can cost recommendations [S35, third party] | Use "Add AI label"; check Meta's page at upload |
| TikTok | Realistic scenes or people need a label; cartoon styles exempt **[snippet]** | Turn on the AI setting; check the current page at upload |

---

## 3. Risk table by asset

**Result levels**
- **Clear:** the named checks found no concern. It does not mean "legal".
- **Look closer:** gather more candidates or get a second look.
- **Change it:** redesign and check again.
- **Ask the user:** a personal choice, consent, upload, payment or lawyer question.

"Likely" is my judgement, not a measured rate.

| Asset | What can go wrong | Likely | Check | Tool | Sent outside | Level rule |
|---|---|---|---|---|---|---|
| **Original character** | Drifts to a famous character without naming it | High for popular genres | Blind recognition, trait search, side-by-side | Claude; optional CCIP later | Trait words only | One famous match on overall impression, or 3+ distinctive shared details: **change it** [proposal] |
| **Asset sheet** | The sheet locks a copied feature into every later shot | High impact | Check the sheet before any reuse | Same | None or trait words | No sheet becomes a reference until clear |
| **Image, background** | Real logo, artwork, landmark, near-copy | Medium | Zoom into signs, posters, clothing; compare with inputs | Claude, SAM crops, pHash | None | Visible third-party logo or artwork: **change it** |
| **Manga** | Copied panel, pose set, page flow, sound-effect lettering or character | Medium | Page view plus panel crops | Claude, pHash against references | Title and trait words | Same panel composition and story moment: **change it** |
| **Video** | A clear first frame changes into a known character or adds a logo | Medium | First, middle, last and every cut; more frames in motion | ffmpeg frames, Claude | None | Any failed frame fails the shot |
| **Song composition** | Tune or hook resembles a known song | Medium | Melody intervals and rhythm against named candidates; listen | ABC/MIDI code; user's ear | Title and style words | Long distinctive hook match: **change it** |
| **Song recording** | Sample or existing recording included | Low if fully generated; high with outside audio | Input ledger, fingerprint | ffmpeg Chromaprint | AcoustID sends fingerprint, length and keys; **only after the user says yes** | Unlicensed sample: **change it** |
| **Lyrics** | Memorised or copied lines | Medium | Distinctive short phrases in quotes | Text search | 5-8 words at a time, no full unpublished lyric | Several matching distinctive lines: **change it** |
| **Voice clone** | No consent, impersonation, endorsement | High impact | Consent record, name and context check | Local file check | None | No consent: **stop and ask the user** |
| **Designed voice** | Sounds like a celebrity or voice actor | Medium if prompted by name | Ban names; listen blind | User and Claude's metadata check | None | Listener names a real person: **change it** |
| **Title, name** | Same field, same sound or meaning | Medium | Exact, spelling, sound, translation, related goods | Text search, registers | The candidate name | Same name in same field: **change it**; distant field: **look closer** |
| **Logo** | Shape or overall impression near a mark | Medium | Describe shape, search manually, view small and in black and white | Claude, pHash, register websites | Words or classification code. Image search is an upload: **ask first** | Same main shape and field: **change it** |
| **Font** | Licence bars commercial or logo use; font missing licence | Low with OFL | Font name, version, licence file, use | fontTools and a manifest | None | Unknown licence: **change it** |
| **Background removal** | RMBG-2.0 used in paid work | High if left as default | Model manifest | Code | None | Paid work: use a permitted model |

### Image comparison methods

| Method | Size | Good at | Starting point | Limits |
|---|---|---|---|---|
| **pHash and colour hash** | Tiny; BSD-style code | Same or lightly edited picture | 64-bit pHash distance 0-6 near-duplicate; 7-12 look closer **[proposal]** | Fails on crop, mirror and rotation [S24]; does not find "same character, new pose" |
| **Claude side-by-side** | No local size | Costume, marks, silhouette, story context | Fixed questions in section 6 | Can miss obscure works, over-call common tropes, or invent a match |
| **CCIP** (anime characters) | Default ONNX feature file 150 MB; larger one 384 MB | One anime character across poses | Default difference below about 0.178 means "same character" [S23] | Built for *same character*, not legal similarity. One character per image. Not for photos |
| **SSCD** (picture copies) | `disc_mixup` 99 MB; large 178 MB | Copied composition or image parts | Cosine above 0.5 is a useful alarm; the Stable Diffusion study saw much copying there [S21] | Needs the original in the comparison set; low score proves nothing |
| **DINOv2-small** | 88 MB, Apache-2.0 tag | Broad structure and object similarity | No fixed value; calibrate on local pairs | High scores for harmless same-subject pictures |
| **CLIP** | Varies | Broad meaning and style | No fixed value | "Two red-haired swordsmen" scores high without copying |

**Calibration rule [proposal]:** before trusting any score, test 30 pairs that should match and 100 unrelated pairs in the same style. Save the threshold with the model version. A score only sorts candidates; it never gives a final "clear".

### Data and terms

| Source | Use | Terms and method |
|---|---|---|
| [Wikidata](https://www.wikidata.org) | Known character, work and alias names | Structured data CC0 [S38]. Small cached text queries |
| [USPTO search](https://tmsearch.uspto.gov) | US names and logos | Manual check. No documented search API; bulk files are the official automated route and need an account [S40] |
| [TMview](https://www.tmdn.org/tmview/) | Many offices including the EU | Manual only. Scraping and text/data mining are reserved; not an official register [S41] |
| [IP India public search](https://tmrsearch.ipindia.gov.in/tmrpublicsearch) | Word, sound and logo-code search | User-run. One-time code and captcha reported since July 2026 **[snippet]**. Never bypass it |
| WIPO Global Brand Database | Extra manual check | Automated queries and bulk download barred, per [S41] |
| [MusicBrainz](https://musicbrainz.org) | Song and artist names | At most one request a second, honest generic client name, non-commercial [S37] |
| AcoustID | Same or near-same recording | Non-commercial. A user key is required from 2027-01-01 [S36]. Does not test melody similarity |
| AniList, Danbooru, fan wikis | Character names and trait clues | Browse single pages only. Terms not verified; do not scrape, build a local image set or feed images to a generator |

**Privacy note:** Claude's visual review is not local. When Claude Code opens an image, that image goes to Anthropic as part of the session. Local-only checks are hashes, embeddings and scripts. Ask before showing Claude private photos or another person's face.

---

## 4. Three pipeline gates

### Gate 1: idea and name - before generation

| Who | Shown | Does | Output |
|---|---|---|---|
| **Producer** | User's idea, intended use, countries, planned models | Separates "make original" from "make fan work"; runs licence check | Route: private, public or earning |
| **Name checker** | Name, meaning, medium and market; no private details | Exact, sound-alike, spelling and translation searches | Up to 10 candidates with URLs |
| **Design writer** | Approved idea only | Writes an original trait sheet and avoid list | Design brief |

**Pass when:** no close same-field name; inputs have known rights; the models fit the planned use. If H3 or H3-Image is planned for worldwide publishing, **stop and tell the user now**.

### Gate 2: design approval - before a sheet becomes a reference

| Who | Shown | Does | Output |
|---|---|---|---|
| **Blind reviewer** | Picture only; no prompt, name or suspicion | Answers "What known work, person, brand or character does this bring to mind?" | Up to 5 candidates with confidence |
| **Trait searcher** | Neutral trait list | Searches trait combinations in text | Candidate URLs |
| **Comparison reviewer** | Design plus each candidate, unlabelled at first where possible | Uses section 6 questions | Shared, different and common details |
| **Producer** | Both reviews and local scores | Decides level; changes the design if needed | Signed rights record |
| **User** | Final design, closest candidate and plain-language reason | Approves taste and remaining uncertainty | Approval |

Do not send only "Is this original?" to the reviewer; that invites a yes. The reviewer must search for the *closest* match and must be allowed to say "not enough evidence".

### Gate 3: before publishing

| Who | Shown | Does | Output |
|---|---|---|---|
| **Final reviewer** | Exported file, title, thumbnail and description | Checks cuts, logos, text, music, voice and changes since Gate 2 | Per-item result |
| **Rights script** | Models, inputs, licences, planned platforms, countries and money | Blocks missing records or barred use | Pass or named blocker |
| **Producer** | All results | Prepares AI label, credits and metadata copy | Publish pack |
| **User** | Unresolved items and exact destination | Gives explicit yes to publish or upload to a check service | Dated decision |

**Re-run rule:** a new face, costume, logo, title, melody, voice, model or destination reopens the related gate. Colour correction alone does not.

---

## 5. Design rules that lower risk

### Prompt rules

1. **Never name** a character, franchise, studio, living artist, singer, actor, song or brand for original work.
2. **Do not use a disguised description** such as "yellow electric mouse". Five associated words can work nearly as well as a 60-word description [S20].
3. Start from the story: job, home, body, history, daily tools and weakness. Then choose clothing for those facts.
4. Set at least **five independent identity choices**: silhouette, hair or head shape, main garment, one accessory and colour placement. Take none from the same known character **[proposal]**.
5. Avoid a known *combination*. Single items such as red scarf, eyepatch or school uniform are common.
6. If a design drifts, rewrite the positive description and use negatives where the workflow truly supports them. The study found rewriting plus the character name and associated words as negatives was best: detections fell from 30.33 to 4.33 in one model. It was not perfect [S20].
7. Do not assume a negative prompt works in H3-Image or H3. Test it. Do not put a famous name in a positive field with "not".
8. Say "blank sign" or remove text later. Do not ask for realistic brands.
9. For music, use genre, tempo, instruments, mood and vocal range. No song title, artist name or pasted third-party lyric.
10. For voices, use age range, pitch, pace and accent. No "sounds like".

### References

- Prefer the user's own drawings and photos, approved kit designs, public-domain items with proof, or files with a saved licence.
- Mixing copied references does not clean them. Use separate references for **facts** (how a sleeve folds), not a finished character.
- Do not let one outside picture control face, clothes, pose and composition together.
- Never use fan art, film stills, manga panels, game sheets, stock previews, watermarked pictures, celebrity photos or commercial recordings without permission.
- Do not use a rejected look-alike as the next image-to-image input. Restart from text and a clean silhouette.
- H3 and H3-Image outputs may not be used to improve another AI model [S1, S3]. Do not train an unrelated LoRA or model on them.
- Keep intentional parody or fan work on a separate route. The user must approve it; the kit must not call it original.

---

## 6. Fixed reviewer questions

### A. Blind look

1. What known character, work, person, brand or song comes to mind first? If none, say none.
2. Which visible or audible detail caused that?
3. Would an ordinary fan recognise it at thumbnail size or in the first few seconds?

### B. Compare with each candidate

4. Is the candidate real? Give the source page and the exact version compared.
5. Do the silhouette and body proportions match?
6. Do face, hair, head shape or species features match?
7. Do costume cut, colour *placement*, symbols and accessories match?
8. Do name, sound, meaning, powers, role or origin story also match?
9. Which shared details are common to the genre? Name at least two other works that use each supposed common detail.
10. Which shared details are unusual, and do they occur in the same combination?
11. Is the pose, crop, panel or camera composition also the same?
12. What clear differences would a normal viewer notice without being told?
13. Would the title, thumbnail or description strengthen the connection?
14. What was not checked?

### C. Decision

15. State the closest match and the strongest argument **for** a problem.
16. State the strongest argument **against** a problem.
17. Return one level, the three deciding details, and one concrete change if needed.

**Avoid false alarms**
- One shared trope, colour, chord progression or art style is not enough.
- Compare against several ordinary works in the same genre.
- A high CLIP or DINO score alone cannot trigger "change it".

**Avoid false safety**
- "I do not recognise it" means unknown, not original.
- Changing colours or mirroring does not fix the same overall design. In *Nagraj*, rearranged events did not help [S27].
- Check front, back, expression, logo and story role; a front view can hide the match.
- Use a fresh reviewer after a redesign. Do not reveal the earlier verdict until it answers.
- An invented candidate must be dropped if no real source page can be found.

---

## 7. Rights record per asset

Store beside the asset as `rights.json` **[proposal]**. Do not store personal details in public metadata.

| Group | Fields |
|---|---|
| Identity | `asset_id`, `kind`, `version`, `file_sha256`, `created_at`, `parent_ids` |
| Intended use | `route` (private/public/earning), `countries`, `platforms`, `client_work` |
| Human work | `author_notes`, `sketches`, `selection`, `manual_edits`, `lyrics_author` |
| Generation | `model`, `model_file_sha256`, `licence_url`, `licence_date`, `licence_sha256`, `prompt`, `negative`, `seed`, `workflow` |
| Inputs | `path`, `source_url`, `creator`, `rights_basis`, `licence_file`, `allowed_use`, `credit` |
| Name | `queries`, `registers`, `classes`, `date`, `closest_matches` |
| Similarity | `method`, `version`, `candidate`, `score`, `threshold`, `reviewer_answers`, `closest_match` |
| Music | `abc_or_midi`, `melody_candidates`, `matching_bars`, `lyric_queries`, `samples`, `fingerprint_status` |
| Voice | `owner`, `consent_file_ref`, `allowed_languages`, `allowed_uses`, `expires`, `withdrawal_status` |
| Font | `name`, `version`, `licence`, `file_sha256`, `modified` |
| Disclosure | `ai_label`, `visible_credit`, `c2pa_status`, `platform_setting` |
| Decision | `gate`, `level`, `reason`, `open_doubts`, `user_decision`, `date`, `expires_on_change` |

**Voice consent should say:** who speaks, which recording, model or tool, purpose, languages, public or paid use, time limit, whether new words are allowed, how to withdraw, and that the speaker heard an example. A public video of a person speaking is not consent.

**Provenance:** keep the full private record locally. In the public copy, include AI origin, tool and date, but no private prompt, name or path.

**C2PA:** it can record how a file was made. It does not prove originality, ownership or truth. The library supports the kit's main formats [S44]. A home-made certificate normally shows as untrusted, and platforms may remove metadata **[snippet]**. A visible label is therefore still needed.

---

## 8. Model licences

"Yes" means the *model licence* does not block it. Copyright, voice, platform and local laws still apply.

| Model | Private use | Publishing | Earning | Regions | Deciding quote and URL |
|---|---|---|---|---|---|
| **MiniMax H3** | Yes, inside the allowed territory | Only inside it; clear AI disclosure required. **Worldwide public posting is a problem** | Yes below USD 20 million yearly revenue, with "MiniMax H3" shown on a commercial product or service | Excludes EU, UK, South Korea, USA | "You may not use, reproduce, modify, distribute, or display the MiniMax H3 Works or any of their Outputs or results outside the Applicable Territory." [Licence V.4](https://huggingface.co/MiniMaxAI/MiniMax-H3/blob/main/LICENSE) |
| **H3-Image** | Same | Same | Yes up to USD 1 million annualised revenue; no third-party hosted service without permission | Same exclusions | "separate, prior written authorization ... if the Annualized Revenue of you and/or your affiliates exceeds 1 Million USD" and the same V.4 output rule. [Licence IV.1, V.4](https://huggingface.co/MiniMaxAI/MiniMax-H3-Image/blob/main/LICENSE) |
| **YuE2** | Yes | Yes for individuals | **Yes for individuals** under the GitHub text; companies need a licence | No region limit found | "permission to use the model weights free of charge to generate outputs, and to publish, distribute, sell, license or otherwise monetize those outputs". [GitHub MODEL_LICENSE](https://github.com/multimodal-art-projection/YuE/blob/main/MODEL_LICENSE) |
| **OmniVoice** | Yes, with voice permission | Non-commercial is the safer reading | **No, unless the owner clarifies or permits it** | No region limit found | "The pre-trained model is licensed under the CC-BY-NC"; "strictly prohibited from using this model for unauthorized voice cloning". [Card](https://huggingface.co/k2-fsa/OmniVoice) |
| **Stable Audio 3 small** | Yes | Yes | Yes below USD 1 million revenue, **after registration** | No excluded region found | "You own any outputs generated ... to the extent permitted by applicable law"; "You must register with Stability AI". [Licence](https://stability.ai/community-license-agreement) |
| **RMBG-2.0** | Yes, non-commercial | Non-commercial | **No without a Bria agreement** | No region limit found | "Commercial use is subject to a commercial agreement with BRIA." [Card](https://huggingface.co/briaai/RMBG-2.0) |
| **SAM 3.1** | Yes | Yes | No commercial ban found | Trade controls apply | "non-exclusive, worldwide, non-transferable and royalty-free limited license". [SAM License](https://github.com/facebookresearch/sam3/blob/main/LICENSE) |
| **SeedVR2** | Yes | Yes | Yes | None found | Repository tag: Apache-2.0. [Card](https://huggingface.co/ByteDance-Seed/SeedVR2-3B). Full text not reopened |
| **Whisper** | Yes | Yes | Yes | None found | Repository tag: Apache-2.0. [Card](https://huggingface.co/openai/whisper-large-v3). Full text not reopened |

### Licence details to remember

- **Territory applies to outputs, not only the computer.** Comfy's page reads it the same way [S4]. Options: keep the work private, limit both viewers and platform to allowed places, ask MiniMax for permission, use a service with suitable rights, or remake public work with another model. Whether a platform's country block is enough is a question for MiniMax or a lawyer.
- **Public AI disclosure is a licence condition** for H3 and H3-Image: "without clearly and prominently disclosing that such information and/or content is machine-generated" is prohibited [S1, S3, Exhibit A.12].
- **Impersonation:** both MiniMax licences forbid impersonating a person without consent [Exhibit A.13].
- **YuE2 conflict:** the GitHub licence has the individual permission; the Hugging Face copy does not [S5, S6]. Save the GitHub text, date and commit.
- **OmniVoice doubt:** CC BY-NC clearly limits the weights. Whether it reaches every generated sound file is unsettled. "Do not earn" is the careful default. Its tokenizer has another licence with notice duties when a product or service is supplied [S7].
- **Stable Audio 3:** its Hugging Face gate names this Stability licence and Gemma terms. Gemma says Google claims no rights in outputs [S11].
- **RMBG-2.0 is already on disk.** For paid work use the MIT-tagged [BiRefNet](https://huggingface.co/ZhengPeng7/BiRefNet), or SAM masks. The exact weight file must be checked before adding it.

---

## 9. Scripts and verbs needed

All names are proposals. Nothing was built.

| Verb | Job | Model? |
|---|---|---|
| `rights start <asset>` | Create the record; ask private, public or earning and where | No |
| `rights licence <asset>` | Trace every model and input; block a barred use; warn when a licence hash changed | No |
| `rights words <prompt>` | Flag names, "in the style of", brands and phrases from the avoid list | No |
| `rights name <name>` | Make spelling, sound and translation variants; prepare searches and manual register links | No |
| `rights image <file> --against <folder>` | Exact hash, pHash, mirrored and cropped variants | No |
| `rights frames <video>` | Extract cuts, first, middle and last frames; make a contact sheet | No |
| `rights review <asset>` | Make a blind pack, then a comparison pack; save fixed answers | No |
| `rights melody <abc/midi> --against <file>` | Compare intervals and rhythm after key and tempo changes | No |
| `rights lyrics <file>` | Find repeated or distinctive phrases; prepare short quoted searches | No |
| `rights audio <file>` | Make a local Chromaprint fingerprint with ffmpeg; never look it up by default | No |
| `rights voice <file>` | Require consent, allowed use and expiry | No |
| `rights font <file>` | Read font metadata and attach the licence | No |
| `rights publish <asset>` | Check all gates, disclosure, countries and changed files | No |
| `rights export <asset>` | Make a public credit and provenance copy without private data | No |

**Melody method [proposal]**
1. Extract the lead melody. Convert pitches to steps between notes, so key does not matter.
2. Normalise note lengths, so tempo does not matter.
3. Compare 8-12 note sequences and use edit distance for hooks.
4. Down-rank scales, repeated notes and common cadences.
5. Mark a distinctive run of 8 or more notes with matching rhythm as **look closer**. If a listener also recognises the hook, **change it**.
6. Compare only with candidates named by the reviewer or user. There is no complete free local song library.

These numbers are starting points, not legal limits. "Seven notes are allowed" is a myth. The MelodySim authors also say their rule may not generalise [S42].

**Fingerprint command for later:** `ffmpeg -i song.wav -f chromaprint -fp_format base64 -`

This stays local. AcoustID would receive the fingerprint, full duration, application key and user key, not the sound itself. It is still a derived upload: **only after the user says yes**. It finds recordings, not similar tunes.

---

## 10. Additions

**Required now: none.**

pHash can be written with the installed Pillow, NumPy and SciPy; melody comparison is plain Python. ONNX Runtime is present if CCIP is added later.

| Optional item | Add only if | Size | Source and licence |
|---|---|---|---|
| **CCIP default ONNX** | Anime review misses same-character matches in a local test | 150 MB | [deepghs/ccip_onnx](https://huggingface.co/deepghs/ccip_onnx), OpenRAIL tag. The research group's own repository; 0 recent downloads shown there, so not a "very popular" source |
| **SSCD disc_mixup** | A real folder of allowed comparison images exists and pHash misses crops | 99 MB | [Meta repository](https://github.com/facebookresearch/sscd-copy-detection). MIT licence |
| **c2patool** | A platform or client asks for signed provenance | Size not checked | [Content Authenticity Initiative](https://github.com/contentauth/c2pa-rs) |
| **BiRefNet** | Background removal is needed for paid work | Size not checked | [ZhengPeng7/BiRefNet](https://huggingface.co/ZhengPeng7/BiRefNet), MIT tag |

**Not recommended:** a general CLIP score as a rights verdict, a scraped character-image library, or an "AI copyright checker" that requires uploads.

---

## 11. What no check can promise

- That a work is original, legal, or safe in every country.
- That every similar unpublished, obscure, regional or newly released work was found.
- That a low score means no copying. The original may not be in the comparison set.
- That a trade mark is free. Unregistered marks and pending applications may be missing.
- That a model was trained lawfully or did not memorise a work.
- That AI output will receive copyright.
- That a platform will not remove, label or claim the file.
- That metadata will survive upload.
- That consent covers uses not written in it.

A good record shows care. It does not remove liability.

## 12. Common mistakes

1. Treating "no name in the prompt" as proof of originality.
2. Checking the character sheet but not the finished video, title and thumbnail.
3. Changing only colour, hair length or one accessory.
4. Asking a leading question: "This is original, right?"
5. Using a similarity score without a comparison set or calibration.
6. Confusing a free download with permission to publish or earn.
7. Checking only a name's exact spelling.
8. Thinking a song fingerprint checks the melody.
9. Using a public recording as voice permission.
10. Thinking private use, public posting and earning have the same rules.
11. Forgetting helper models, fonts, samples and background-removal tools.
12. Saving no evidence, then trying to rebuild it after a complaint.

## 13. Open doubts

1. **H3 territory:** does a platform country block satisfy the output rule? Is an accidental view abroad a breach? Ask MiniMax in writing.
2. **YuE2:** why does the Hugging Face licence omit the individual permission? The GitHub text is more specific, but the copies should agree.
3. **OmniVoice:** may a non-commercial user publish on a platform that shows ads, or earn from the generated file? Not answered by the card.
4. **Stable Audio 3 and SAM 3.1:** gated repository copies were not opened. Confirm that they match the public texts.
5. **Platforms:** Instagram and TikTok rules here rely on third-party pages. Recheck the official screen at upload.
6. **India and Japan voice law:** the main Indian order is interim, and the Japan guidance was read through a vendor summary.
7. **Denmark:** passage and start date come from one tracker.
8. **Kit models:** no test here measured how often H3-Image, H3 or YuE2 reproduces known works. The character study used older models.
9. **Thresholds:** hash, melody and design-count limits need local tests.
