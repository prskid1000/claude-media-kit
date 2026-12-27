# Manga, comics and webtoons with an AI agent and local models

Research date: 2026-12-27. No model was downloaded and nothing was installed. H3-Image has not been run on this laptop, so every statement about its manga quality is from other people's tests.

## Decision in short

- **Draw panels one at a time and let code build the page.** In the MangaFlow tests, whole-page generation got the panel count right in 28-44% of cases; separate panels placed by code got 100% (by construction).
- **Never let the image model write the words.** Bubbles, dialogue and most sound effects are vector/text layers added at the end.
- **Add no image model now.** Start with H3-Image. Anima is the only one worth a trial, and only if H3-Image fails the test in section 5.
- **Making new manga needs no extra model.** Translating existing pages needs two small ones: a page detector (0.19 GB) and a Japanese reader (0.44 GB).
- **Correction to the brief: H3-Image has no official mask inpainting yet**, and its model card does not mention outpainting. Both need a crop-edit-paste script (section 5).
- **Licence warning:** the H3-Image licence excludes the EU, UK, South Korea and USA, and applies that to outputs too. Check this before publishing on a worldwide platform.

## 1. Sources

All 36 rows were opened. Most web pages were read through a fetch tool that extracts answers from the page, so exact wording should be rechecked before quoting. "n.d." = no date seen. arXiv dates come from the paper number.

| # | Title and URL | Date | What it shows | What we take |
|---|---|---|---|---|
| 1 | [MangaFlow paper](https://arxiv.org/html/2605.28173v1) | 2026-05 | Plan, memory, layout, panels, compose, letter. Panel count 100% vs 27.9% (Gemini) and 44.2% (FLUX.2) for whole pages. Character score 0.582 to 0.619 with stored references | The overall pipeline |
| 2 | [MangaFlow code](https://github.com/flare200020/MangaFlow) | 2026-08 | Apache-2.0, 5 stars. Editable bundle: raw panels, geometry, lettering kept apart. Local editor | Keep layers separate; read its layout and text code before writing ours |
| 3 | [DiffSensei](https://arxiv.org/html/2412.07589) | 2024-12 | SDXL manga panels with character and dialogue boxes. Similar characters fuse. Text is not drawn | Do not add: old base, about 71 GB repo |
| 4 | [ExpoComic](https://arxiv.org/html/2612.40830) (first half read) | 2026-12 | Locked descriptions for each entity; validate and repair the storyboard. Failures: printed IDs, garbled text, merged characters | Locked character text; no IDs in prompts; panel-level redraw |
| 5 | [ComicCrafter PR 51](https://github.com/galak06/ComicCrafter/pull/51) | 2026-12 | Reject a bubble nearer to the wrong person. Wrong side fell from 150 to 13 of 400 random layouts | The nearest-speaker rule |
| 6 | [Manga Page Parser](https://arxiv.org/html/2611.34006) | 2026-11 | Linking words to speakers: 92.5% with the best closed model, 71.9% with an open 27B model | Speaker names in translated pages need review |
| 7 | [Manga2Animate paper](https://arxiv.org/html/2610.26851) | 2026-10 | Panels to script to storyboard to video, with several candidates and a reviewer. Direct manga-to-video treats panels as frames | Animate one panel per clip |
| 8 | [Manga2Animate page](https://annchenn.github.io/Manga2Animate) | n.d. | Links a code repo (contents not checked) | Reference only |
| 9 | [MangaNinja](https://arxiv.org/html/2501.08332v1) | 2025-01 | Reference colouring on Stable Diffusion 1.5 | Do not add: old base, 8.4 GB |
| 10 | [MangaColour](https://github.com/1Dreamer666/MangaColour) | n.d. | Take only colour from the model and keep the original lightness, so lines, text and tones stay sharp | Use this trick with H3-Image |
| 11 | [H3-Image official repo](https://github.com/MiniMax-AI/MiniMax-H3-Image) | 2026-11 | Up to 16 references; ratio 1:3 to 3:1; 6 steps; mask inpainting "not yet supported" | Limits for the panel script |
| 12 | [H3-Image licence](https://huggingface.co/MiniMaxAI/MiniMax-H3-Image/raw/main/LICENSE) | 2026-11 | Excluded territories; no training other models on outputs | Licence note |
| 13 | [H3-Image in ComfyUI guide](https://freakyjolly.com/minimax-h3-image-comfyui/) | 2026 | 12-16 GB cards: start at 2-4 MP with 64 GB RAM. An estimate, not a test | Start at 4 MP |
| 14 | [20 H3-Image workflows](https://dev.to/ai-ksk/minimax-h3-image-in-comfyui-20-workflows-from-4-bit-quantization-to-16mp-output-aen) | 2026-12 | Masked edit = generate, then paste only the masked area back | The inpaint method |
| 15 | [H3-Image anime test](https://lilting.ch/en/articles/minimax-h3-image-gguf-m1-max) | 2026-11 | Good hands at 4 MP, fused fingers at 1 MP. Style drifts with seed. Wants sentences, not tags | Never below about 4 MP; lock style text |
| 16 | [Outpaint LoRA](https://huggingface.co/ausboss/MiniMax-H3-Image-Outpaint-LoRA) | n.d. | Plain H3 moved the picture in 6 of 16 tests; with the LoRA, 0 of 16 (author's test) | Optional 0.155 GB add-on |
| 17 | [H3 ControlNet experiment](https://huggingface.co/akhaliq/MiniMax-H3-Image-Fun-Controlnet-Union-2.0) | n.d. | The video ControlNet does not steer H3-Image | No exact pose or line control today |
| 18 | [Character swap LoRA](https://huggingface.co/akatz-ai/MiniMax-H3-Image-Character-Swap-LoRA) | n.d. | Swap a character while keeping pose; has an official ComfyUI template; works near 1 MP | A repair option, not a default |
| 19 | [Anima card](https://huggingface.co/circlestone-labs/Anima) | 2026-12 | 2B anime model, tags and sentences, up to 1536 px. No reference-image support mentioned | Trial only if H3 fails |
| 20 | [Anima vs Illustrious test](https://lilting.ch/en/articles/wai-anima-anima-ecosystem-evolution) | 2026 | Illustrious tune obeys tags better; Anima models change costume colours | Neither solves consistency |
| 21 | [MangaScreen](https://github.com/ashukae/ComfyUI-MangaScreen) | 2026-10 | MIT. Lines, flat tones and blacks as separate layers; one page-aligned 45 degree dot screen | The tone method |
| 22 | [Koharu](https://github.com/koharu-rs/koharu) | 2026-12 | Local translator, 7.2k stars; detects, reads, cleans, letters; exports CBZ/PDF/PSD | Backup app for heavy translation |
| 23 | [Koharu agent tools](https://github.com/koharu-rs/koharu/blob/main/crates/koharu-agent/README.md) | 2026-12 | MCP tools: get_page, edit, run, wait, view | Claude could drive it |
| 24 | [Koharu page detector](https://huggingface.co/mayocream/koharu-layout-highres) | 2026-11 | Finds text, sound effects, bubbles, panels with masks. Box AP 0.85 text, 0.56 sound effects. No reading order | Recommended for translation |
| 25 | [BallonsTranslator](https://github.com/dmMaze/BallonsTranslator/blob/dev/README_EN.md) | 2026-12 | GPL-3.0, 5.4k stars, has a headless mode | Second backup |
| 26 | [Blambot lettering grammar](https://blambot.com/pages/comic-book-grammar-tradition) | n.d. | Tail aims at the mouth, stops 50-60% of the way; barred I only for the pronoun and acronyms | Lettering checks |
| 27 | [Blambot licence](https://blambot.com/pages/licensing) | n.d. | Free for non-profit and indie comics in print or flattened images; other uses are paid | Prefer open fonts |
| 28 | [Lettering guide](https://blankcomic.com/blog/comic-lettering-guide) | n.d. | Diamond-shaped text, even padding, no crossed tails | Lettering checks |
| 29 | [MangaForge name guide](https://mangaforge.jp/guides/manga-storyboard/) | n.d. | 4-7 panels a page; typical Japanese page has 8 text blocks and 92 characters; reveal after the turn | Page limits |
| 30 | [Clip Studio: plot to storyboard](https://tips.clip-studio.com/en-us/articles/2970) | older | Split the plot over pages, choose one focus panel per page, build around it | Layout rule |
| 31 | [Manga page sizes](https://konyomi.com/blog/manga-page-size) | n.d. | B5, B4, B6 sizes, safe frame, 600 dpi for line art | Page presets |
| 32 | [Webtoon export sizes](https://bublate.com/guides/webtoon-export-sizes) | 2026 | WEBTOON: 800x1280 px, 2 MB per image, 20 MB and 100 images per episode | Webtoon preset |
| 33 | [Webtoon paneling](https://litmemo.com/en/blog/webtoon-paneling) | n.d. | Gaps: 200 px in a scene, 600-1000 px for a scene change (at 800 px wide) | Scroll rhythm |
| 34 | [ComicInfo fields](https://anansi-project.github.io/docs/comicinfo/documentation) | n.d. | `Manga=YesAndRightToLeft` sets reading direction | CBZ export |
| 35 | [EPUB 3.3](https://www.w3.org/TR/epub-33/) (parts read) | current | One fixed-size page per item; `rtl` page direction; left/right spread marks | EPUB export |
| 36 | [tonepress](https://github.com/Abhay27273/tonepress) and [OpenManga](https://github.com/pr0h0/OpenManga) | 2026 | tonepress is a design, not working code. OpenManga is a working Apache-2.0 app with move-off-faces, checks and exports | Template IDs instead of coordinates; tone at final size; skip work whose input hash is unchanged |

Also checked directly:

- **ComfyUI 0.48.0 source on this laptop.** H3-Image runs natively. `MiniMaxH3ImageConditioning` takes references as `<Picture n>`; no H3-Image mask node was found. The generic masked-latent path may work but is untested.
- **Hugging Face file lists** for model sizes, and the Google Fonts repository for font licences.
- **Two small tests on this laptop:**
  - Headless Chrome drew a transparent 1600x1200 bubble with vertical Japanese, furigana and upright numbers in 1.8 s.
  - A 600 dpi, 60-line screen gave the exact ink coverage asked for (18% and 42%). Shrunk to 800 px wide, it kept a strong false dot pattern instead of smooth grey.

Not read: the 302.AI H3-Image review (its search extract mentions a manga test) and a Civitai H3-Image inpaint pack. Both returned HTTP 403.

## 2. Pipeline

### Page rules

- **Even pages carry the reveal.** In a right-to-left book page 1 is on the left, so even pages are on the right and appear after a turn. In a left-to-right book even pages also appear after a turn.
- **Reading order** in a right-to-left book: rows top to bottom, right to left inside a row. The first speaker goes top right.
- **Panels:** 4-7 a page, one focus panel, no four-corner crossings. The gutter between rows should be wider than the gutter inside a row.
- **Words:** warn above 8 text blocks a page. For English, a first limit of 25 words a bubble is our own guess, to be tuned.

### Size presets

| Preset | Trim | Canvas | Notes |
|---|---|---|---|
| B5 doujinshi/magazine | 182x257 mm | 188x263 mm with 3 mm bleed = 4441x6213 px at 600 dpi | Safe frame 150x220 mm |
| B6 tankobon-like | 128x182 mm | 3024x4299 px at 600 dpi, before bleed | Real books vary by a few mm |
| Colour print | same | 350 dpi | |
| Screen | n/a | 1600 px wide | Tone made again at this size |
| Webtoon | n/a | Work at 1600 px wide, export 800 px | Slices up to 1280 px tall, under 2 MB |

Ask the actual printer for bleed and safe area before a print run.

### Stages

| Stage | Input | Output file | Tool | Automatic check | Retry rule | User approves |
|---|---|---|---|---|---|---|
| 1. Plot | Idea | `story.md`, `book.json` | Claude | Page count, direction and size set | Rewrite once | **Yes: story** |
| 2. Characters and style | Story | `characters.json`, `refs/*.png` | Claude + H3-Image | Front, side, back, face expressions and outfit exist; characters look different in silhouette | 3 seeds, then change the text | **Yes: this locks the look** |
| 3. Name (storyboard) | Story, characters | `pages/NNN.json`, `name.pdf` with boxes and real dialogue | Claude + code | Reveals on even pages, panel and word limits, every speaker known, shot sizes vary | Repair only the failed page | **Yes: the most important gate, before any drawing** |
| 4. Layout | Page JSON | Panel polygons in page JSON | Code templates | No overlap, inside the page, correct order, panel ratio 1:3 to 3:1 | Next template | With the name |
| 5. Draw panels | Panel text, refs | `panels/ID/raw-vN.png` | H3-Image, 4 MP, clean grey art, "no text, no bubbles, no border" | Right people, count, action, hands, empty bubble space, no stray writing (Claude looks; SAM counts people) | 2 new seeds, then a targeted edit, then simplify the shot, then ask | Contact sheet per page |
| 6. Repair | Bad area | `raw-vN+1.png` | SAM mask, crop, H3 edit, paste back | Pixels outside the mask are identical; seam looks clean | 2 tries, then redraw | No |
| 7. Ink and tone | Raw panel at final size | `panels/ID/ink.png`, `tone.png` | Code; SeedVR2 for enlargement | Only black and white values; faces not muddy; blacks not above a set share | Change white/black points, no redraw | One sample page |
| 8. Letter | Page, dialogue | `pages/NNN.svg` | Code + headless Chrome; SAM for heads | Text fits, no face covered, nearest head is the speaker, tails do not cross, order correct, inside safe frame | Try other spots, then text shapes, then smaller font to the minimum, then shorten the line | No |
| 9. Build page | Panels, SVG | `pages/NNN.png` | Code | Size, dpi, no empty panel | Fix the input | **Yes: finished pages** |
| 10. Read-through | All pages | `check.json` | Claude reads pages without the script and retells the story | Retelling matches the plot | Fix the page that was misunderstood | Final book |
| 11. Export | Pages | PDF, CBZ, EPUB, slices | Code | Page count, direction, file limits; reopen each file | Rebuild | No |

**Order on the GPU:** encode all prompts of a batch first, then draw. The text encoder is 15.7 GB and the image model 12.5 GB, so neither fits fully in 12 GB; switching for each panel wastes load time. Actual speed here is unmeasured.

### Character consistency

1. One locked description per character, pasted unchanged into every prompt.
2. References in a fixed order with a stated job: "`<Picture 1>` is Aki's face and hair, `<Picture 2>` is her school outfit."
3. Two or three characters per panel at most. For more, draw a wide shot with small figures or join separate drawings.
4. Use approved sheets as references, not the last panel. Chaining panels lets errors build up.
5. Make look-alikes differ in hair shape, height and black/white areas, because colour is lost.

### Bubble placement

1. SAM finds heads and bodies; Claude names which head belongs to whom. Estimate the mouth at the lower third of the head box.
2. Forbidden area: heads plus a margin, hands and key objects. Bodies cost points but are allowed.
3. Lay out the text first in a diamond shape, then size the bubble around it with equal padding.
4. Test positions on a grid. Reject any that touch a forbidden area, leave the safe frame, or are nearer to another head than to the speaker's.
5. Score: reading order, distance to speaker, empty background, closeness to the panel edge.
6. The tail curves toward the mouth and stops 50-60% of the way. No tails for narration. Dots for thought, spikes for shouts, dashed outline for whispers.
7. If nothing fits, crop wider or shorten the line. Do not cover a face.

Bubbles may cross gutters. SVG keeps the text editable.

**Sound effects:** lettered in a display font with rotation, warp and outline, under or over the figure using the SAM mask. A drawn effect from H3-Image is an option for a big one; check its spelling by eye.

### Fonts

All below are in the official Google Fonts repository under the SIL Open Font License. Keep the licence file with each font.

| Use | Fonts |
|---|---|
| English dialogue | Comic Neue, Comic Relief, Patrick Hand |
| English sound effects | Bangers |
| Japanese dialogue | Shippori Antique, Zen Antique, Noto Sans JP, Noto Serif JP, Zen Maru Gothic |
| Japanese sound effects | Dela Gothic One, Reggae One, Rampart One, Potta One, RocknRoll One |

Blambot fonts such as Anime Ace look more like published comics. They are free for non-profit and indie comics, but other uses need a paid licence.

### Black and white, and tone

- Ask H3-Image for clean ink lines with flat grey shading. Do not ask for dots: they shimmer and break when resized.
- Enlarge first, then make lines pure black, limit greys to white, light, dark and black, and apply **one** dot screen aligned to the whole page.
- Start values from MangaScreen: white above 0.80, black below 0.30, light tone 18%, dark tone 42%, 45 degrees.
- For 600 dpi print use about 60 lines per inch, which is 10 px a dot. For screens keep at least 5 px a dot, or use plain grey.
- Keep the grey master. Never shrink a finished dot page. Save as PNG, not JPEG.
- Speed lines, focus lines and gradients are easy to draw in code.

### Colouring

Give H3-Image the page and one approved colour sheet per character. Then keep the original lightness and take only colour from the result. H3-Image can shift the picture slightly, so align the result first and reject it if lines do not match. Clear white bubbles back to white. This combination is our design; it has not been tested.

### Translating an existing page

1. Detect panels, bubbles, text and sound effects.
2. Sort into reading order; Claude checks it.
3. Read Japanese with manga-ocr. Claude checks the text against the image.
4. Claude translates with the whole chapter, character voices and a word list in view. Mark uncertain speakers.
5. Clean: plain bubbles are filled with their background colour in code. Text over art uses an H3-Image edit on a crop, pasted back through the mask.
6. Letter with the same script as new pages. Tall Japanese bubbles need short English lines or a wider bubble.
7. Keep sound effects and add a small translation beside them, unless the user wants them redrawn.

### Webtoon

- One vertical strip, right-to-left rules off, at most two panels per phone screen and three bubbles per panel.
- Gaps at 800 px wide: 200 px in a scene, 600-1000 px for a scene change, longer before a reveal.
- Text is 12-30 px at 800 px wide. Aim for the upper half.
- Cut slices only in empty rows, never through a bubble.
- A page manga is not a webtoon after slicing. Reflow the panels and letter again.

### Motion comic and anime

- **Motion comic:** use the unlettered panels. Split figure and background with SAM, fill behind the figure, move layers slowly, then add bubbles in time with the voice. Needs no new model.
- **Anime clip:** give the chosen video model one unlettered panel as the first frame and one simple action. Outpaint tall panels to 16:9 first. Never feed a whole page. Make several takes and keep the best.
- Put text on afterwards, because video models bend letters.

## 3. Data files

Plain JSON in one project folder. Finished work is skipped when its input hash has not changed.

```text
book.json  characters.json  story.md  words.json
refs/<character>/*.png
pages/001.json  001.svg  001.png
panels/001-03/raw-v1.png  mask-*.png  ink.png  tone.png  run.json
out/book.pdf  book.cbz  book.epub  webtoon/001.png
```

| File | Fields |
|---|---|
| `book.json` | title, language, direction (`rtl`, `ltr`, `scroll`), size preset, dpi, bleed, safe frame, style text, colour mode, fonts, tone settings, page list, approvals (stage, date, hash) |
| `characters.json` | id, name, locked look, height, outfits (id, text, reference), reference images and what each shows, voice/speech style, must-not-change list, bubble font, approved |
| `pages/NNN.json` | page, side (left/right), purpose, reveal yes/no, focus panel, template, panels, bubbles, state |
| Panel | id, order, polygon, bleed edges, shot, camera angle, place, time, action, characters (id, outfit, position, expression), empty space for bubbles, prompt, references in order, chosen version, state, notes |
| `run.json` | input hash, model file, seed, size, steps, LoRAs, prompt sent, output, checks passed/failed, try number |
| Bubble | id, order, panel, kind (speech, thought, shout, whisper, narration, sound), speaker, text, original text, font, size, box, shape, mouth point, tail points, layer above/below, locked by user |
| `words.json` | term, translation, note (translation only) |

Panel states: `planned`, `drawn`, `checked`, `failed`, `approved`. An approval stores the hash, so changing the input cancels it. A user-locked bubble is never moved by code.

## 4. Scripts

One `manga.py` with verbs, using the kit's shared image, mask and video scripts.

| Verb | Does | GPU |
|---|---|---|
| `new` | Make the project and page files from a preset | No |
| `check` | Test the JSON: order, reveals, word limits, missing speakers, bad geometry; show the next step | No |
| `name` | Build the rough storyboard PDF with boxes and dialogue | No |
| `sheet` | Make character reference sheets | H3-Image |
| `draw [page or panel]` | Draw missing panels and contact sheets; `--redo` for a new version | H3-Image |
| `fix panel "change"` | Mask, crop, edit, paste back | SAM, H3-Image |
| `tone` | Lines, greys, blacks, dots, speed lines | No |
| `letter` | Place bubbles, tails and sound effects; write SVG | SAM once per panel |
| `build` | Join panels and lettering into pages | No |
| `export pdf/cbz/epub/webtoon` | Write and recheck output | No |
| `read` | Detect, order and read an existing page into the same JSON | Small models |
| `clean` | Remove old text | H3-Image only over art |
| `colour` | Colour pages from character sheets | H3-Image |
| `motion` | Layered pan or send single panels to the video script | SAM, video model |

**Build first:** `new`, `check`, `name`, `sheet`, `draw`, `tone`, `letter`, `build`, `export`. That makes a complete book. Then `fix`, then translation, colour and motion.

**Libraries:** Pillow, OpenCV, NumPy, fontTools and Transformers are already in the ComfyUI Python environment. Use installed Chrome for lettering: Pillow here has no Raqm, so it cannot do advanced text shaping. Chrome can also make the PDF; CBZ and EPUB are zip files that Python can write.

**Export details:** CBZ names are zero-padded in reading order, with `ComicInfo.xml` and `Manga=YesAndRightToLeft`. EPUB uses `pre-paginated`, a page size in every page and `page-progression-direction="rtl"`. Its `mimetype` file goes first and uncompressed (from a search result; that spec section was not read).

## 5. Model gaps

| Need | Recommendation | Size | VRAM | Source |
|---|---|---|---|---|
| Draw manga panels | **None**: H3-Image | Already chosen | Weights offload to RAM; peak on 12 GB unknown | [files](https://huggingface.co/Comfy-Org/MiniMax-H3-Image) |
| Local repair | **None**: SAM, crop, H3 edit, paste | 0 | Same | Method: source 14 |
| Extend a panel | **None at first.** Draw at the right ratio. If needed, outpaint LoRA | 0.155 GB | Small addition | [LoRA](https://huggingface.co/ausboss/MiniMax-H3-Image-Outpaint-LoRA); community, 12k downloads |
| Black/white and tone | **None**: code | 0 | 0 | Method: source 21 |
| Heads for bubbles | **None**: SAM 3.1 | Already chosen | Already chosen | Test on stylised faces |
| Colouring | **None**: H3-Image + keep lightness | 0 | Same | Method: source 10 |
| Find text and bubbles on existing pages | **Add only for translation:** koharu-layout-highres | 0.186 GB | Not published | [model](https://huggingface.co/mayocream/koharu-layout-highres), Apache-2.0. 13k downloads, from a 7.2k-star project |
| Read Japanese | **Add only for translation:** manga-ocr-base | 0.444 GB | Not published; small | [model](https://huggingface.co/kha-white/manga-ocr-base), Apache-2.0, 183k downloads |
| Clean text over art | **None**: H3 edit. Fallback lama-manga | 0.204 GB | Not published | [model](https://huggingface.co/mayocream/lama-manga), MIT; few downloads |
| Anime image model | **None now.** Trial candidate: Anima | 4.18 + 1.19 + 0.25 GB = 5.63 GB | 8 GB claimed by a blog, unverified | [model](https://huggingface.co/circlestone-labs/Anima), 3.1M downloads |

**Why not Anima, Illustrious or NoobAI now**

- H3-Image takes character sheets directly. Anima's card mentions no reference-image input, so each character would probably need a trained LoRA.
- Anima works up to about 1536 px, below what a large print panel needs.
- Its strengths are anime style, artist tags and speed from a much smaller model.
- Its licence is non-commercial for the model; its card says generated images may be used commercially.
- NoobAI was not tested in any source read. No source compared any of these with H3-Image on black-and-white manga.

**Test that decides it:** draw the same 8 panels with H3-Image: close-up, two people talking, running, fight, hands, crowd, room, and a silent wide shot. Use two characters and 3 seeds. If fewer than 6 have a usable result, or the look is not manga after two style-text revisions, try Anima. A good split would then be Anima for the rough pose and H3-Image for the final character edit.

**Skip:** DiffSensei, MangaNinja, MangaColour's FLUX set, Sketch2Manga (old bases, large, or already covered). The H3 ControlNet does not work on H3-Image.

**Koharu app** is worth installing only if translating whole volumes becomes regular. It is popular, local and Claude can drive it through MCP.

**Risk:** the page detector is an RF-DETR model. That package is not installed, and its support for Python 3.14 is unverified. ComfyUI's RT-DETR node uses COCO class names and is not a confirmed loader for it. If it fails, try SAM with "speech bubble" and "text", or use Koharu.

## 6. Known failures

| Failure | How to avoid it |
|---|---|
| Whole-page generation gives the wrong number of panels | Draw panels separately; code owns the page |
| Garbled words or printed character IDs | Ask for no text; use names, never IDs, in prompts |
| Characters change between panels | Locked text, approved sheets, few people per panel |
| Two similar characters merge | Different outlines and hair; state left/right; max three people |
| Style changes with each seed | Same style text and a style reference in every prompt; approve a sample page |
| Bad hands | About 4 MP, never 1 MP; then a hand crop edit |
| Edit changes the whole picture or moves it | Paste back only the masked area; compare pixels outside it |
| Exact pose ignored | Pose reference image; simplify the action; no working ControlNet today |
| Bubble covers a face or points to the wrong person | Head masks and nearest-speaker test |
| No room for words | Plan empty space in the name; letter roughly before drawing |
| Tail touches the face | Stop at 50-60% |
| Dot pattern ripples | One screen at final size; separate print and screen versions |
| Muddy grey page | Four tone levels and solid blacks |
| Reveal seen early | Even page after the turn; check spreads side by side |
| Mirrored right-to-left page | Never flip art; use the direction setting |
| CBZ opens in the wrong direction | ComicInfo tag; some readers may ignore it |
| Text over a webtoon cut | Slice only on empty rows |
| Every panel is a medium close-up | Check shot sizes; include wide shots and panels without people |
| Wrong speaker in translation | Mark confidence; user reviews uncertain lines |
| Endless retries | Limits above, then ask the user with the best two versions |
| Video animates page borders | One clean panel per clip |

## Open doubts

1. H3-Image quality for black-and-white manga. No test was found.
2. H3-Image speed and peak memory on this 12 GB laptop with NVFP4 files. No test was found.
3. SAM 3.1 accuracy on manga heads, small faces and animals.
4. Whether H3-Image colour edits stay aligned well enough for the keep-lightness method.
5. RF-DETR on Python 3.14.
6. Licence position if work is shown in the excluded countries. The text covers outputs; this is not legal advice.
7. Page-size, webtoon and name rules come mostly from tool makers' guides, not publishers.
