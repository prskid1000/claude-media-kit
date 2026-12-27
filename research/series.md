# Series and shorts from one shared asset library: what the media kit needs

Written 2026-12-27. Research only: nothing was installed, downloaded as a model, or generated.

How to read the claims:
- `[S#]` = taken from that source. No mark = my own design choice or arithmetic.
- **Unverified** = I could not confirm it from a source I opened.
- Web pages and papers were read through a page reader that extracts answers. For S4-S11 it covered the paper text up to a length limit, so some appendices were not read. The H3 prompt guide, MiniMax skills and model cards were read as raw text.
- Paper scores are the authors' own, mostly judged by other AI models, and none was measured on MiniMax H3.

This report fits above `film.md`, `anime.md` and `manga.md` in this folder. They keep their own shot, take and page files. This one adds the shared library, the series memory and the shorts.

## Short answer

1. **One library, many productions.** Films, episodes, shorts and comics never copy a character or place. They point to an id and a version.
2. **Approved versions never change.** A new look is a new version. Finished episodes stay on the version they were made with.
3. **Consistency comes from good reference pictures and tracked state, not from training.** No character LoRA by default.
4. **Track state as events** ("Mira's left hand is bandaged from ep02 scene 4"). The agent gets only the facts one scene needs.
5. **Make shorts natively in 9:16.** Crop from an episode only when the subject fits.
6. **No new model is required.** One 0.155 GB LoRA is optional.

## 1. Sources

33 sources opened and read.

| # | Source | Date | What it shows | What we take |
|---|---|---|---|---|
| S1 | [OpenUSD asset structure principles](https://docs.omniverse.nvidia.com/usd/latest/learn-openusd/independent/asset-structure-principles.html) | n.d. | One entry file per asset, relative paths, variants for discrete choices, whole-number versions, never repair a published version, never reuse a retired name | The library rules. We do not need the USD format |
| S2 | [Kitsu: TV show productions](https://kitsu.cg-wire.com/recipes/for-tvshows/) | n.d. | Assets can be linked to an episode before shots exist; global assets can be used in several productions | Episode asset list made at outline stage |
| S3 | [Kitsu: managing assets](https://kitsu.cg-wire.com/guides/production/manage-assets/) | n.d. | "Ready for" state per shot task; a page listing every shot that uses an asset; delete archives first | `ready_for`, `where`, `retire` |
| S4 | [EntityBench / EntityMem](https://arxiv.org/html/2605.15199) | May 2026 | 140 episodes, 2,491 shots. In hard episodes the longest gap before something reappears averages 33.5 shots. Separate checked references per entity raised face fidelity from 0.452 to 0.740, but objects were slightly worse (0.601 vs 0.618) | One checked reference set per entity; props need extra care |
| S5 | [EvoState](https://arxiv.org/html/2606.16184v2) | 2026 | State = name, text, pictures, link to base identity. Without memory, outfit score fell from 0.935 to 0.556. Picking the best of several tries did not replace state tracking | Look variants linked to one identity; update state from the finished take |
| S6 | [CANVAS](https://arxiv.org/html/2604.13452v1) | Apr 2026 | Planned appearance, place and prop states. Without the main character pictures, face consistency fell from 4.18 to 2.55; without background reuse, background score fell 50-57% | Plan state before drawing; save a place after first use |
| S7 | [EvoMA](https://arxiv.org/html/2612.00098) | Dec 2026 | Add states, never overwrite; pick at most one state per entity per shot; check a change before saving it | Append-only state log |
| S8 | [GroundShot](https://arxiv.org/html/2606.20799v1) | Jun 2026 | Protected main reference; extras must match identity and add a new angle. Making the best-reference shot first helped (0.426 vs 0.355 without) | Protected masters; render order differs from story order |
| S9 | [MACRO](https://arxiv.org/html/2603.25319) | Mar 2026 | Qwen-Image-Edit-2511 customisation score by reference count: 8.27 (1-3), 4.55 (4-5), 1.15 (6-7), 0.69 (8-10). Strong closed models drop far less | Keep references few until H3 is tested |
| S10 | [ConWriter](https://arxiv.org/html/2608.05169) | Aug 2026 | Fixed canon apart from changing state; before/after/forbidden conditions per scene; capped retrieval. Errors fell about 51-87% where direct writing had errors, at roughly 3 times the tokens in one test | Scene contracts and the context pack |
| S11 | [Lost in Stories](https://arxiv.org/html/2603.05890v1) | Mar 2026 | Fact/detail and timeline errors dominate; errors grow with length and cluster at 40-60% of the story | Check facts and dates by code; extra check at mid-season |
| S12 | [MiniMax H3 card](https://huggingface.co/MiniMaxAI/MiniMax-H3) | upd. 2026-11-24 | 4-15 s, 24 fps, short side 768, includes 9:16; 9 images, 3 videos, 3 audio clips, 12 files in total; 11 stable speech languages; the prompt-improving system is not open | Hard limits; Claude must do the prompt writing |
| S13 | [H3 reference prompt guide](https://huggingface.co/MiniMaxAI/MiniMax-H3/raw/main/docs/VIDEO_PROMPT_WRITING_GUIDE_ref_en.md) | 2026 | Six fixed sections; people, places, clothes, props and styles are all `<Subject N>`; one subject can use several pictures; style stated before Shot 1 | How library data becomes a prompt |
| S14 | [MiniMax H3-Image card](https://huggingface.co/MiniMaxAI/MiniMax-H3-Image) | upd. 2026-11-16 | Up to 16 references, about 4-20 MP, 6 steps, no negative prompt | Makes all sheets and variants |
| S15 | [FastH3 Omni NVFP4](https://huggingface.co/FastVideo/FastH3-Omni-NVFP4-QAD-Comfy) | 2026 | 8 steps with image, video and audio references | Drafts and style tests |
| S16 | [H3 reference LoRA on 12 GB](https://note.com/sepiablue/n/n67e809a90956?hl=en) | 2026-08-16 | 1,000 steps in about 2 h 51 min, about 7.4 GB VRAM. Face, hair and uniform looked the same without the LoRA | No default character LoRA |
| S17 | [MiniMax 3D short skill](https://github.com/MiniMax-AI/MiniMax-H3/tree/main/skills/3d-animation-short-generator) | 2026 | Order: story, labelled character cards, people-free place cards, shot table, clips. Fixed landmarks; continuity handoff; approval gates; warns that changing locked designs means redoing later stages | Sheets, landmarks, gates |
| S18 | [MiniMax papercraft skill](https://github.com/MiniMax-AI/MiniMax-H3/tree/main/skills/papercraft-stop-motion-explainer) | 2026 | A style described by material, depth layers, stepped motion and a banned list | Style pack fields |
| S19 | [OmniVoice card](https://huggingface.co/k2-fsa/OmniVoice) | 2026 | 600+ languages, clone from a sample plus its text, voice design, non-commercial weights | Voice asset fields |
| S20 | [H3-Image outpaint LoRA](https://huggingface.co/ausboss/MiniMax-H3-Image-Outpaint-LoRA) | 2026 | 0.155 GB. Plain H3-Image moved the original picture in 6 of 16 tests; with the LoRA 0 of 16 (author's test) | Optional 16:9 to 9:16 still extension |
| S21 | [ComfyUI issue 14896](https://github.com/Comfy-Org/ComfyUI/issues/14896) | Sep-Oct 2026 | Approve references first; stable ids; save graph, models, seeds and inputs per revision. One comment may be AI-written and the issue author sells a handbook | Supports the run record |
| S22 | [Axis AI: vertical drama](https://www.axisaistudios.com/blog/comfyui-for-vertical-drama-production-the-node-workflow-that-combines-character-style-and-motion) | Aug or Dec 2026 (page conflicts) | A 70-episode run used one versioned reference pack. Studio's own promotion | Pin the pack for a season |
| S23 | [Google AutoFlip](https://research.google/blog/autoflip-an-open-source-framework-for-intelligent-video-reframing/) | Feb 2020 | Per shot: still, pan or track; smooth path; pad if required subjects do not fit; weak on cartoon faces and edge text | Reframe method, with SAM 3.1 as detector |
| S24 | [YouTube: three-minute Shorts](https://support.google.com/youtube/answer/15424877?hl=en) | n.d. | Square or vertical, up to 3 minutes; over 1 minute with an active claim is blocked | Spec table |
| S25 | [YouTube: upload Shorts](https://support.google.com/youtube/answer/10059070?hl=en) | n.d. | Maximum 1080p; title up to 100 characters | Spec table |
| S26 | [YouTube: thumbnails](https://support.google.com/youtube/answer/72431?hl=en) | n.d. | Custom Shorts thumbnail through Studio, 9:16, 2160x3840 recommended, verified account | Cover preset |
| S27 | [Google Ads: vertical safe zone](https://support.google.com/google-ads/answer/9128498?hl=en) | n.d. | Official drawing at 1080x1920: clear 288 top, 672 bottom, 48 left, 192 right. I read the numbers in the image file | Safe box. It is for ads |
| S28 | [Meta: Instagram Reels video ads](https://www.facebook.com/business/ads-guide/update/video/instagram-reels) | n.d. | 9:16, 1440x2560; clear 14% top, 35% bottom, 6% each side | Safe box. It is for ads |
| S29 | [TikTok: in-feed ads](https://ads.tiktok.com/help/article/tiktok-auction-in-feed-ads) | Jun 2026 | 9:16, at least 540x960, up to 500 MB and 10 minutes. Safe zone depends on caption length; templates to download, no numbers. Live page timed out, so I read a 2026-08-09 archived copy | Spec table |
| S30 | [AdaptlyPost: Reel size](https://adaptlypost.com/blog/instagram-reel-size) | 2026 | Reports Instagram Help: at least 720 px and 30 fps, cover 420x654, cover fixed after upload; centre square used in the feed | Second-hand; Instagram's own page would not show its text |
| S31 | [ScreenWeaver: series bible](https://www.screenweaver.ai/blog/tv-series-bibles-essential-components-2026) | 2026 | Bible parts and lengths; lock the pilot first; every episode must move the season | Bible shape. Vendor blog |
| S32 | [Morphic: microdrama structure](https://morphic.com/resources/guides/filmmakers/microdrama-script-structure) | n.d. | 90 s: hook 0-3, setup 3-25, turn 25-65, escalation 65-82, cliffhanger 82-90; one turn per episode | Vertical serial template. Vendor blog |
| S33 | [Otsu Labs: ones, twos, threes](https://www.otsulabs.com/blog/animating-on-1s-2s-3s-in-animation) | n.d. | TV anime mostly on threes, faster action on twos or ones; layers may differ | Cadence field |

Seen only as search excerpts, so used as leads, not evidence: animation "main pack" (series-wide) versus episode pack; a shared 360-degree picture for reverse angles of a room.

## 2. Asset library

### What studios do, reduced to one person and an agent

| Studio idea | Our version |
|---|---|
| Tracking server (Kitsu, ftrack, ShotGrid) | JSON files plus an index that can be rebuilt. No server |
| Main pack and episode pack | `scope: "series"` or `"ep03"` on each asset |
| Task states per department | One `state` and one `ready_for` list |
| Publishing | `lib approve` makes a read-only numbered version |
| Casting or breakdown page | Asset list in each episode, checked against shots |
| Layout, model and look departments | One entry file per asset, pictures beside it |

ftrack and ShotGrid documentation was not opened; those names come from the task.

### Folders

```text
D:/Media/
  library/
    characters/mira/
      asset.json               entry file: points to the current version
      v001/  character.json  face.png  front.png  three_quarter.png  side.png  back.png  expressions.png
      v002/  ...
      drafts/                  free to change, never used by a final render
    costumes/  places/  props/  voices/  music/  sounds/  styles/  graphics/
    approvals.jsonl            who approved what, when, file hashes
    index.sqlite               search and where-used; rebuilt at any time
  series/lantern-bay/
    series.json                settings and pinned asset versions
    bible.md                   short, for people
    canon.jsonl                fixed facts
    state.jsonl                what changed, where, from which scene
    threads.json               promises, secrets, running jokes
    season-01/
      arc.json
      ep01/  outline.json  script.fountain  assets.json  colour.json  recap.json
             shots/ takes/ edit.json ...   (same layout as film.md)
  shorts/lantern-bay-0001/     short.json  shots/ takes/ edit.json covers/ out/
```

The library is separate from every series, so one voice, place or style can serve several shows.

### Ids

- `kind/name`, lower-case ASCII with hyphens: `character/mira`. Display names can be in any language.
- Exact version: `character/mira@2`. Variant: `character/mira@2#rain-coat`.
- Shot id: `lantern-bay/s01e03/sc04/sh020`. Number by tens so shots can be inserted.
- An id is never reused, even after the asset is retired [S1].

### Entry file, same for every kind

```json
{
  "id": "character/mira",
  "kind": "character",
  "name": "Mira",
  "scope": "series",
  "current": 2,
  "versions": {
    "1": {"state": "retired", "replaced_by": 2},
    "2": {"state": "locked", "ready_for": ["still", "draft", "final"], "content_hash": "sha256:..."}
  },
  "tags": ["lead", "lantern-bay"]
}
```

### One example per asset kind

**Character** (`character.json`)

```json
{
  "id": "character/mira", "version": 2,
  "look_text": "a woman of about 30, oval face, short black bob with a white streak on her left side, brown eyes, small scar through the right eyebrow",
  "never_change": ["white streak is on HER left", "scar on right eyebrow", "no glasses"],
  "height_cm": 168, "body": "slim, slightly rounded shoulders",
  "manner": "moves quickly, avoids eye contact when lying",
  "refs": {
    "face": "face.png", "front": "front.png", "three_quarter": "three_quarter.png",
    "side": "side.png", "back": "back.png", "expressions": "expressions.png"
  },
  "default_costume": "costume/mira-dock-jacket@1",
  "looks": {
    "base": {"from_age": 30},
    "age-12": {"derived_from": "base", "refs": {"face": "age12-face.png"}, "keep": ["eye colour", "left streak", "face shape"]}
  },
  "voice": "voice/mira@1",
  "styles_checked": ["style/anime-soft@1", "style/live-coastal@1"],
  "source": {"run": "runs/8f21.json", "rights": "generated"}
}
```

**Costume**

```json
{
  "id": "costume/mira-dock-jacket", "version": 1, "worn_by": ["character/mira"],
  "look_text": "yellow waxed jacket, brass buttons, navy trousers, black ankle boots",
  "never_change": ["four brass buttons", "patch on HER right sleeve"],
  "refs": {"front": "front.png", "back": "back.png", "detail": "patch.png"},
  "states": {
    "clean": {}, "wet": {"text": "soaked, darker cloth", "ref": "wet.png"},
    "torn-sleeve": {"text": "left cuff torn", "ref": "torn.png"}
  }
}
```

**Place**

```json
{
  "id": "place/harbour-cafe", "version": 1,
  "look_text": "small harbour cafe, green tiled counter, three round tables, large sea-facing window",
  "layout": {"north": "window", "east": "counter", "south": "door", "west": "blue wall with clock"},
  "landmarks": ["round clock on blue wall", "red kettle on counter", "crack in lower right window pane"],
  "plates": [
    {"id": "wide-from-door", "camera": "south looking north", "file": "wide-n.png"},
    {"id": "reverse", "camera": "north looking south", "file": "wide-s.png"},
    {"id": "counter", "camera": "west looking east", "file": "counter.png"},
    {"id": "clock-wall", "camera": "east looking west", "file": "clock.png"}
  ],
  "light_versions": {
    "day": {"key": "window, cool white", "plates": {"wide-from-door": "day-n.png"}},
    "night": {"key": "warm lamps, dark window", "plates": {"wide-from-door": "night-n.png"}}
  },
  "safe_9x16": {"wide-from-door": [0.34, 0.66]},
  "sound_bed": "sound/harbour-cafe-room@1",
  "people_in_refs": false
}
```

**Prop**

```json
{
  "id": "prop/brass-lantern", "version": 1,
  "look_text": "hand-sized brass lantern, six glass sides, dent on the base",
  "size_cm": [12, 12, 22], "exact": true,
  "refs": {"front": "front.png", "side": "side.png", "in_hand": "in-hand.png", "cutout": "cutout.png"},
  "states": {"unlit": {}, "lit": {"ref": "lit.png"}, "broken": {"ref": "broken.png", "permanent": true}},
  "owner_at_start": "character/mira"
}
```

**Voice**

```json
{
  "id": "voice/mira", "version": 1,
  "sample": "sample.wav", "sample_text": "The exact words spoken in the sample.",
  "description": "low, dry, quick; softer when afraid",
  "emotions": {"neutral": "sample.wav", "angry": "angry.wav", "whisper": "whisper.wav"},
  "language": "en", "speed": 1.0,
  "say": {"Aoife": "EE-fa"},
  "rights": "designed voice", "consent": "not needed"
}
```

**Music theme**

```json
{
  "id": "music/mira-theme", "version": 1, "file": "theme.wav",
  "bpm": 84, "key": "D minor", "length_s": 48.0,
  "motif": {"start_s": 0.0, "end_s": 5.7, "meaning": "Mira remembers her brother"},
  "versions": {"full": "theme.wav", "sting": "sting.wav", "sad": "sad.wav"},
  "loop": {"start_s": 5.7, "end_s": 28.6},
  "used_for": ["opening", "secret revealed"]
}
```

**Sound**

```json
{
  "id": "sound/lantern-light", "version": 1, "file": "light.wav",
  "type": "motif", "length_s": 1.2, "peak_db": -3.0,
  "rule": "play every time the lantern lights, never for another object",
  "alternates": ["light-2.wav", "light-3.wav"]
}
```

**Graphic** (title, logo, captions, end card). Text is drawn by code, not by a model.

```json
{
  "id": "graphic/lantern-bay-title", "version": 1,
  "template": "title.svg", "font": "fonts/title.ttf", "font_licence": "OFL",
  "colours": {"text": "#F4E8C8", "shadow": "#13202B"},
  "shapes": {"16:9": "title-16x9.svg", "9:16": "title-9x16.svg"},
  "duration_s": 3.0
}
```

**Style**: see section 5.

**Colour script** (`colour.json`, belongs to an episode)

```json
{
  "episode": "s01e03",
  "scenes": [
    {"scene": "sc01", "mood": "safe", "colours": ["#E9C46A", "#2A9D8F"], "contrast": "low", "light": "warm morning"},
    {"scene": "sc04", "mood": "betrayed", "colours": ["#13202B", "#7A1E1E"], "contrast": "high", "light": "cold window, one red lamp"}
  ]
}
```

**Run record** (made automatically for every generated file)

```json
{
  "run": "8f21", "job": "still",
  "inputs": [{"asset": "character/mira@2", "file": "face.png", "sha256": "...", "role": "identity"}],
  "prompt_hash": "...", "graph_hash": "...", "model_hash": "...", "loras": [], "seed": 4182, "size": [1344, 768],
  "output": {"file": "sh020-v03.png", "sha256": "..."}, "checks": {"face": "pass"}, "seconds": 0
}
```

### Versions and approval

States: `draft -> candidate -> approved -> locked -> retired`.

| State | Meaning | Who may set it |
|---|---|---|
| draft | Being tried | Agent |
| candidate | Passed automatic checks, shown to the user | Agent |
| approved | User said yes; files become read-only | User only |
| locked | A series or episode depends on it | Automatic when an episode is locked |
| retired | Not offered for new work; files stay | User only |

Rules:
1. Never edit an approved version. Make `v003`.
2. An approval stores the file hashes. If a file differs, the approval no longer counts.
3. A series pins versions in `series.json`. An episode copies those pins when its script is locked.
4. New approved versions do not enter existing episodes by themselves.
5. Final renders refuse assets below `approved`. Drafts may use candidates and are marked.
6. Retire, do not delete. `lib clean` lists unused drafts and asks before removing them.

### Where-used

Do not maintain this by hand. Every run record names its inputs, so `lib where character/mira@2` reads the index and lists stills, shots, episodes, shorts and covers. It also lists planned uses from `assets.json`.

### Change-impact rule

1. Compare the old and new version field by field.
2. Follow run records from the changed file to everything made from it.
3. Mark each result with the lightest correct action.
4. Show count and measured render time. Change nothing until the user chooses.

| Change | Mark | Do not touch |
|---|---|---|
| Notes, tags, display name | Nothing | Everything |
| New picture, costume, state or voice emotion added | Nothing existing | Old shots |
| Face, hair, body, never-change item | Every visible use: remake stills and video | Off-screen dialogue |
| One costume | Shots wearing that costume | Other costumes |
| Place layout or landmark | Shots whose view contains it | Close-ups without it |
| Place light version | Shots at that time of day | Other times |
| Voice sample | All lines by that voice, then shots with visible speech | Silent shots |
| Pronunciation | Lines containing the word | Other lines |
| Music or sound | Mix and export only, unless cuts follow its beat | Pictures |
| Title or caption design | Export only | Generated shots |
| Style core (medium, line, light) | New style version; all visual shots | Voice and script |
| Style finish (grade, grain) | Finish and export only | Generated shots |
| Canon fact | Scenes that cite it; text check first | Scenes before it became true |

Choices offered: **keep old** (default for released episodes), **use from episode N**, or **replace everywhere**. Once episodes are released, a story reason or a new variant is usually cheaper than rebuilding.

## 3. Keeping things consistent

### Which method

| Method | Use | Evidence |
|---|---|---|
| Separate reference pictures | **Default** for people, places, clothes and props | Large gains in S4-S8 |
| Editing a master with H3-Image | **Default** way to make angles, ages, clothes and shot stills. Always edit from the master, never from an edit of an edit | S14; the chain rule is my precaution |
| Character LoRA | Last resort: a non-human shape or special movement that fails after reference fixes | Little gain for one 2D character [S16] |
| Style LoRA | Only when a style pack fails its test and the style will be used for a season | About 3 h on 12 GB for that run [S16]; style result **unverified** |
| Text embeddings (textual inversion) | No | I found no H3 support; **unverified** |
| Face or picture similarity scores | For checking, not generating | High similarity can reward static, uniform pictures [S4] |

A LoRA must also be tested on the reduced (pruned) NVFP4 files. S16 did not test that.

### How many references

Library sheets can hold many pictures. A shot should receive few.

| Shot | Starting set |
|---|---|
| One-person close-up | Face, plus costume only if visible: 1-2 |
| One person in a place | Face, body with costume, matching place plate: 3 |
| Two people | One body or face each, one place, one key prop: 3-4 |
| Three or more people | Build and approve one composed still first; then use it plus the smallest faces needed |
| Video voice | One clean sample per visible speaker |

H3 accepts nine images [S12], but acceptance is not proof of quality. S9 shows one older open model collapsing above three. **H3's own drop-off is unverified** and is the first test to run: the same shot with 2, 4, 6 and 9 pictures.

Say what each picture is for and what to ignore: "Subject 1's face and hair come from Picture 1; ignore its background." H3's guide allows several pictures for one subject [S13]. Crop pictures to their purpose. Use separate view files for generation and keep labelled sheets for people to read; labels may leak into video, although MiniMax's own skill uses labelled cards [S17].

### Characters

- Drawn characters: fix silhouette, colour areas, line weight, face proportions and side of asymmetrical marks. Check colours by region.
- Photoreal characters: fix face from three angles under soft light, age and skin marks. Check face similarity only when the face is large and front-facing enough.
- Another style is a new look of the same identity, approved separately. Do not feed a photo face into an anime shot and hope for a match.
- Ageing, disguise, injury and costume are linked variants. The base identity stays unchanged [S5].
- Write left and right as the **character's own**. Mirroring for a short is forbidden if asymmetrical marks or readable text are visible.

### Places

- Make a wide view first, then edit it into a reverse and two side views. Keep people out [S17].
- Write a simple compass layout and 3-6 fixed landmarks. Select the plate that matches the camera direction.
- Make day, evening and night versions from the same plate, not from new text prompts.
- If reverse views disagree, use a grey-box room in Blender or a simple drawn plan as a layout reference. This is a fallback; Blender was not checked on this machine.
- When a shot shows a new, good angle, save it as a candidate view. It must match the master and add something new [S8].

### Props

Props were weaker in S4. For a story prop, pass its picture in every shot where it is readable, use an approved still with the prop already in the hand, and check state (lit, broken, missing). Screens, letters and logos should be composited by code.

### Continuity state

`state.jsonl` holds changes, one per line. The current state is found by replaying events in **story-time order**, so flashbacks work.

```json
{"id":"ev-0041","story_time":"day03T18:20","source":"s01e02/sc04","subject":"character/mira","field":"injury.left_hand","from":"none","to":"bandaged","until":"healed event","visible":true,"status":"confirmed"}
```

Fields: injury, costume and its condition, hair, held or owned props, place, knowledge ("knows Tom lied"), relationship, weather, time. Before a shot, `state at` supplies the start state. After an approved take, the agent compares picture and plan. A visible accident is ignored, fixed or promoted to canon only by user choice.

Record knowledge separately from truth. "Tom took the lantern" and "Mira knows Tom took it" are two facts.

## 4. Series and episode pipeline

### Writing files

| File | Holds | Size rule |
|---|---|---|
| `bible.md` | Premise, tone, world rules, story engine, leads, banned things | Aim for 2-4 pages. Pitch bibles are often 15-25 [S31], but ours is a working file |
| `canon.jsonl` | One fact per line with source and first true time | Never pasted whole into context |
| `arc.json` | Question, turning points, ending, purpose of each episode | One line per episode |
| `threads.json` | Setup, clues, promised payoff, last touched, status | Flag open threads untouched for 3 episodes |
| `recap.json` | Five lines on what happened, plus shots useful for a recap | Made from the finished cut, not the plan |

```json
{"id":"fact-0113","fact":"The ferry does not run on Sundays","subject":"world/ferry","from":"always","source":"s01e01/sc03/line12","kind":"world","status":"locked"}
```

```json
{
  "episode": "s01e03", "length_s": 180, "job": "Mira learns Tom lied",
  "cold_open": {"seconds": 12, "question": "Why is the lantern lit?"},
  "a_story": ["wants the ferry log", "Tom blocks her", "finds his signature"],
  "b_story": ["Ana hides the cafe debt", "Mira notices"],
  "c_story": [],
  "ending": {"type": "reveal", "question": "Who signed for the second passenger?", "answered_in": "s01e04"},
  "scenes": [
    {"id": "sc04", "needs": ["Mira has lantern", "Tom is in cafe"], "changes": ["Mira knows Tom lied"], "must_not": ["reveal brother is alive"]}
  ]
}
```

### Keeping memory small

For each scene, `series pack` builds one short file:
1. Scene purpose, needs, changes and must-not list.
2. Present characters: fixed look, voice manner, current state and what they know.
3. Place and present props.
4. The last two linked scenes, plus relevant open threads.
5. At most 20 facts, selected by exact ids first and then words.
6. Style version and time limit.

Target: 1,500-2,500 tokens. This number is my starting limit, not a researched optimum. If required facts do not fit, stop and split the scene; do not silently drop them. No vector database is needed for one show; ids and SQLite text search are simpler.

After writing, check facts, dates, places, names, knowledge and object ownership. Only an accepted scene updates memory [S10]. Run one full season check at the midpoint because errors cluster there [S11].

### Lengths

| Format | Plan | A/B/C stories |
|---|---|---|
| Vertical serial | 60-90 s, one turn [S32] | A only |
| Web episode | 2-5 min; my recommended first format | A, small B |
| Short cartoon | About 11 min; usual TV slot, **unverified here** | A and B |
| Half-hour slot | About 22 min; usual TV length, **unverified here** | A, B and optional C |

Start with a 2-3 minute pilot. At an average of 5 seconds per shot, 3 minutes is 36 shots, 11 minutes is 132 and 22 minutes is 264. Multiply by measured time and tries on this laptop before agreeing to a season.

### Stages

| # | Stage | Output | Checks | User approval |
|---|---|---|---|---|
| 0 | Series brief | `series.json` | Format, length, language, style, audience | In one message |
| 1 | Style test | `style/...` | Section 5 test | **Gate A: look** |
| 2 | Bible and arc | `bible.md`, `canon.jsonl`, `arc.json`, `threads.json` | Each episode changes the season; ending exists | **Gate B: story** |
| 3 | Main pack | Main cast, places, props, voices, theme | Views agree; silhouettes differ; two-person height test; voice text correct | **Gate C: cast, places, voices** |
| 4 | Pilot | Full short pilot | Film or anime checks | **Gate D: pilot.** Then lock season pins |
| 5 | Episode outline | `outline.json`, `assets.json` | State needs true; new assets listed | Approve in groups of 3-5 |
| 6 | Script | `script.fountain` | Continuity, speaking time, hook and ending | **Gate E: script** |
| 7 | Episode pack | Missing costumes, props, places; `colour.json` | All needed assets approved | One picture sheet |
| 8 | Shots, voices and animatic | Files from `film.md` or `anime.md` | Start/end state, view direction, length | **Gate F: animatic** |
| 9 | Make shots | Takes | Automatic review; state check | Only failed or uncertain shots |
| 10 | Edit, sound, finish | Master, captions, stems | Technical check, theme and style versions | **Gate G: final episode** |
| 11 | Close episode | Confirmed state, `recap.json`, reusable plates | No unresolved state conflict | None |
| 12 | Shorts and teaser | Section 6 | Section 6 | One batch sheet |

Production rules:
- Write outlines for the full arc before final-rendering episode 2. Write scripts in small groups so later ones can learn from the pilot.
- Render by shared place, light and cast to save setup. Keep story order for shots that inherit a visible end state.
- Make the clearest view of a new entity first, then other shots [S8].
- Reuse openings, end cards, place exteriors, room sound and music stings. Track reuse so the same shot does not appear too often.
- A recap is made after the new script is known: 15-30 seconds, only facts needed today. Use real shots and new narration, not regenerated versions of old scenes.
- Cold open: begin with a question or action, then title. Ending: a changed situation, reveal, decision or deadline. Do not use the same type three times in a row.

## 5. Style packs

A style pack is a recipe plus proof pictures, not a single adjective.

Required parts:
- `prompt`: medium, material, shape, line, texture. It opens the H3 description [S13].
- `refs`: 3-6 approved pictures with **different** people and places, so content does not leak.
- `picture`: lens feel, light, colours, contrast.
- `motion`: frame cadence, camera, acting, permitted effects.
- `finish`: grain, line treatment and grade done by code.
- `sound`: room tone, effects, music and voice manner.
- `avoid`: visible failures. H3-Image has no negative prompt [S14], so turn these into positive wording and checks.
- `settings`: tested models, sizes, seeds and optional LoRA.

Cadence is written as frame holds inside a 24 fps file. Hold frames in the edit when needed. A blind hold also makes camera moves jerky; `anime.md` describes the separate-camera solution.

The colours and settings below are starting proposals and have not been generated. `refs` are planned file names.

### Six filled examples

**1. Live-action coastal drama**

```json
{
  "id": "style/live-coastal", "version": 1,
  "prompt": "live-action coastal drama, natural skin texture, practical locations, restrained performances, real fabric weight",
  "refs": ["face-window.png", "street-overcast.png", "room-lamps.png"],
  "picture": {"lens": "35 mm places, 50-85 mm faces", "light": "one clear source, soft fill", "colours": ["#23323D", "#B9A68A", "#D8D3C5"], "contrast": "medium"},
  "motion": {"hold": 1, "camera": "locked or slow handheld", "acting": "small eye and hand movements", "blur": "natural"},
  "finish": {"grain": "fine", "sharpen": 0},
  "sound": {"room": "real room tone in every scene", "effects": "natural", "music": "sparse piano and low strings", "voice": "close, quiet"},
  "avoid": ["plastic skin", "constant camera drift", "perfect symmetrical faces"],
  "settings": {"draft": "FastH3 Omni", "final": "H3 Ref2VA", "loras": []}
}
```

**2. 3D cartoon**

```json
{
  "id": "style/3d-toybox", "version": 1,
  "prompt": "stylised 3D animated family comedy, large simple silhouettes, soft rounded forms, tactile cloth, expressive brows",
  "refs": ["two-heights.png", "kitchen-day.png", "night-lamp.png"],
  "picture": {"lens": "28-50 mm feel", "light": "large warm key, clear rim light", "colours": ["#FFB84C", "#3AAFA9", "#EF6F6C"], "contrast": "medium"},
  "motion": {"hold": 1, "camera": "simple pushes and pans", "acting": "anticipation, stretch, overshoot, settle", "blur": "light"},
  "finish": {"grain": "none", "sharpen": 0},
  "sound": {"room": "clean", "effects": "rounded comic accents", "music": "pizzicato and woodwinds", "voice": "lively, clear"},
  "avoid": ["realistic pores", "stiff poses", "hard plastic skin"],
  "settings": {"draft": "FastH3 Omni", "final": "H3 Ref2VA", "loras": []}
}
```

**3. 2D cartoon**

```json
{
  "id": "style/2d-flat-pop", "version": 1,
  "prompt": "flat 2D animated comedy, bold even dark outline, simple geometric shapes, solid colour fills, plain graphic backgrounds",
  "refs": ["pose-sheet.png", "street-flat.png", "expression-close.png"],
  "picture": {"lens": "flat staging, little depth", "light": "one-step shadow only when needed", "colours": ["#1F1F2E", "#FFD23F", "#EE4266", "#3BCEAC"], "contrast": "high"},
  "motion": {"hold": 2, "fast_hold": 1, "camera": "mostly locked", "acting": "strong key poses, quick changes, long holds", "blur": "none; drawn smears"},
  "finish": {"grain": "none", "flatten_colours": true},
  "sound": {"room": "very light", "effects": "short exaggerated cartoon sounds", "music": "small jazz group", "voice": "fast, distinct characters"},
  "avoid": ["3D shading", "gradients", "changing outline width"],
  "settings": {"draft": "FastH3 Omni", "final": "H3 Ref2VA", "loras": []}
}
```

**4. Anime**

```json
{
  "id": "style/anime-soft", "version": 1,
  "prompt": "hand-drawn 2D anime television drama, thin dark brown lines, two-tone cel shadows, detailed painted backgrounds",
  "refs": ["face-two-light.png", "classroom-day.png", "town-sunset.png"],
  "picture": {"lens": "35-50 mm feel, selected long-lens close-ups", "light": "clear shadow edge, soft sky glow", "colours": ["#40303A", "#F2C6A0", "#6EA4BF", "#F28482"], "contrast": "medium"},
  "motion": {"hold": 3, "fast_hold": 2, "impact_hold": 1, "camera": "smooth pan or still", "acting": "held poses, hair and cloth follow through", "blur": "none on lines"},
  "finish": {"glow": "light", "grain": "very fine"},
  "sound": {"room": "quiet detailed ambience", "effects": "selective, crisp", "music": "piano, strings, soft synth", "voice": "expressive, close"},
  "avoid": ["3D faces", "smooth in-between motion everywhere", "extra hair clumps"],
  "settings": {"draft": "FastH3 Omni", "final": "H3 Ref2VA without turbo", "loras": []}
}
```

**5. Papercraft stop-motion** (material and movement terms follow S18)

```json
{
  "id": "style/paper-stage", "version": 1,
  "prompt": "handmade papercraft stop-motion on a miniature stage, layered card with visible cut edges, folds, fibres and hinged joints",
  "refs": ["puppet-hands.png", "four-layer-forest.png", "paper-room-night.png"],
  "picture": {"lens": "macro miniature, slight shallow focus", "light": "small physical lamp, real shadows between layers", "colours": ["#D9A566", "#59735B", "#F2E3C6", "#A64B3C"], "contrast": "medium"},
  "motion": {"hold": 2, "slow_hold": 3, "camera": "small stepped slides", "acting": "stepped nudges, short pauses, slight rebound", "blur": "none"},
  "finish": {"frame_light_variation": "very small", "grain": "none"},
  "sound": {"room": "close tabletop", "effects": "paper rustle, card taps", "music": "toy piano, plucked strings", "voice": "warm narrator"},
  "avoid": ["smooth CG motion", "plastic", "flat paper texture without thickness"],
  "settings": {"draft": "FastH3 Omni", "final": "H3 Ref2VA", "loras": []}
}
```

**6. Painterly comic**

```json
{
  "id": "style/ink-gouache", "version": 1,
  "prompt": "moving painted comic, rough black brush contours, opaque gouache colour blocks, visible dry-brush paper texture",
  "refs": ["portrait-shadow.png", "city-rain.png", "action-silhouette.png"],
  "picture": {"lens": "graphic wide and extreme close-up", "light": "large black shadow shapes", "colours": ["#111111", "#C8553D", "#F2D7A0", "#4B7F8C"], "contrast": "very high"},
  "motion": {"hold": 3, "fast_hold": 2, "camera": "parallax slides, strong stills", "acting": "graphic pose to pose", "blur": "brush streaks"},
  "finish": {"paper_overlay": "fixed to screen, low", "halftone": "none"},
  "sound": {"room": "minimal", "effects": "hard, sparse", "music": "drums and distorted bass", "voice": "near, dry narration"},
  "avoid": ["photo skin", "texture boiling every frame", "generated speech balloons"],
  "settings": {"draft": "FastH3 Omni", "final": "H3 Ref2VA", "loras": []}
}
```

### Style test

1. Make 8 stills: close-up, two people, full body, hands with prop, room by day, same room at night, exterior and action. Use content that is absent from the style pictures.
2. Repeat with two seeds.
3. Make 4 short drafts: speech, walk, fast action and camera move.
4. Run three checks: style match, prompt match, and content leakage from the references.
5. Measure colours, contrast, line width where relevant, and changed-frame pattern.
6. Show one blind contact sheet to the user, including one earlier approved pack for comparison.
7. Accept only if all four videos fit and at least 14 of 16 stills fit. This threshold is my proposal.
8. Repeat a small set after any model, LoRA, sampler or graph change. A changed result needs a new style version.

## 6. Shorts and reels

### Native or cut from an episode?

| Case | Choice |
|---|---|
| New joke, hook, tutorial, character moment | Native 9:16 |
| Single-person episode shot; subject fits the central area | Smart crop |
| Two faces far apart | New 9:16 shot from the same assets, or stacked crops |
| Wide action, edge text or important scenery | New shot; padding is the last choice |
| Trailer | Mix: strong episode shots plus native title and hook |

A 9:16 crop keeps only 31.6% of a 16:9 frame's width. From 1920x1080 it is about 607x1080, then needs about 1.78 times enlargement. From H3's 1344x768 it is only 432x768. Native 768x1344 keeps far more detail, so plan important social shots during episode shot listing (`also_9x16: true`).

### Pipeline

| # | Stage | Output | Check | Approval |
|---|---|---|---|---|
| 1 | Batch ideas | `batch.json`, 10 ideas | One idea each; not all the same hook | Choose ideas |
| 2 | Script | `short.json` | Understandable without episode; spoken time fits; opening and ending | Group approval |
| 3 | Source choice | Native, crop or mixed for each shot | Subject boxes fit | None |
| 4 | Stills and voice | 9:16 stills, lines | Faces and props in safe box | Contact sheet |
| 5 | Make or reframe | Takes or crop paths | Identity, state, no cropped heads | None |
| 6 | Edit and captions | `edit.json`, `captions.ass`, `.srt` | Caption text equals script; pace; loop join | None |
| 7 | Cover | 9:16 plus centre-square and 420x654 previews | Face/title readable in each crop | With final |
| 8 | Export | One clean master, one captioned master, platform files | Size, length, rights, safe area | **One batch sheet** |

```json
{
  "id": "lantern-bay-0001", "purpose": "character moment", "series": "lantern-bay",
  "spoiler_until": "s01e03", "length_s": 28,
  "assets": ["character/mira@2", "place/harbour-cafe@1", "style/anime-soft@1"],
  "hook": {"at_s": 0, "picture": "lantern lights by itself", "words": "It only does this when he lies."},
  "beats": [{"at_s": 0, "job": "hook"}, {"at_s": 3, "job": "setup"}, {"at_s": 11, "job": "turn"}, {"at_s": 22, "job": "payoff"}],
  "ending": {"type": "loop", "last_matches_first": true},
  "captions": "graphic/captions-main@1", "cover": {"frame_s": 1.4, "title": "He lied"},
  "targets": ["youtube", "instagram", "tiktok"]
}
```

### Craft rules

These are working habits unless marked. Platform pages opened did not state an ideal hook time or cut speed.

- Frame one already contains the subject, action or question. No logo opening.
- Make the idea clear within about 3 seconds; S32 uses 0-3 s for the hook.
- One idea and one turn. Change picture, information or emotion when attention needs it; do not cut on a fixed timer.
- For a first batch use 15-35 seconds. For a serial use 60-90 seconds.
- Use close and medium shots. Keep eyes around the upper third but inside the safe box.
- Captions: 1-2 lines, about 2-5 words per group, no more than about 32 characters per line. Use known script text and Whisper only for timing. Keep a clean `.srt`.
- Loop with matching action, picture, sentence or sound. Trim the repeated join frame. Do not force a loop when a cliffhanger is stronger.
- It must work with sound off, but still have a designed sound mix.
- Cover: one face or object, up to about four words, no spoiler. Draw text by code.
- Vary the hook: action, contradiction, question, reveal, unusual object, failed attempt. Test two different openings on the same body when useful.

### Smart reframing

1. Detect cuts. Never calculate one crop path across a cut.
2. Use SAM 3.1 to find named people, animals, props and drawn faces. Take the speaker from the shot file. This avoids AutoFlip's reported cartoon weakness [S23], but SAM's quality on our drawings must be tested.
3. Mark subjects as required or useful. Speaker's eyes, active hands and story prop are required.
4. Try still first, constant pan second, tracking last. Smooth the path and limit speed.
5. If required boxes do not fit, choose stacked crops, new shot, extended still or padding, in that order.
6. Remove burned captions before reframing by using the clean master. Draw new captions afterwards.
7. Check crop bounds, head room, sudden path changes and required-box coverage at 100% of frames.

No separate reframing model is needed. OpenCV or ffmpeg can apply the saved crop path.

### Current specification table

| | YouTube Shorts | Instagram Reels | TikTok |
|---|---|---|---|
| Shape | Square or vertical; use 9:16 [S24] | Ads: 9:16 [S28]. Organic range 1.91:1-9:16, second-hand [S30] | Ads: 9:16 recommended [S29] |
| Picture size | Up to 1080p [S25] | Ads recommend 1440x2560 [S28]; 720 px organic minimum, second-hand [S30] | Ads: at least 540x960 [S29] |
| Length | Up to 3 min [S24] | Ads: up to 15 min [S28]. Organic: 3 min for recommendation and 20 min limit appeared only in search excerpts, **unverified** | Ads: up to 10 min [S29]; organic limit not verified |
| Clear areas for 1080x1920 | Ads: top 288, bottom 672, left 48, right 192 [S27] | Ads: top 269, bottom 672, sides 65 [S28] | No published numbers in text; use TikTok's downloaded template [S29] |
| Frame rate | Not stated on pages read | 30 fps minimum is second-hand [S30] | Not stated on page read |
| Cover | Custom 9:16; 2160x3840 recommended; verified account [S26] | 420x654; cannot change later, second-hand [S30] | Not verified |
| Music | Most library songs up to 90 s; some 30/60 s. Active claim on a Short over 1 min blocks it [S24] | Ads: original or Meta library music; licensed music not allowed [S28] | Check account rights; not verified |

**One shared safe box at 1080x1920:** x 120-888, y 288-1248 (768x960 px). It satisfies the YouTube and Meta ad margins. The extra left margin is a precaution. It is not a guarantee for TikTok. These ad margins are stricter than ordinary posts may need. Keep critical text and faces inside it; pictures still fill the full screen.

**Export preset:** 1080x1920, H.264, yuv420p, square pixels, constant frame rate, AAC stereo 48 kHz, fast start. From native 768x1344, scale to 1097x1920 and crop to 1080 wide. Keep the 24 fps master. Make a separate 30 fps Instagram file only if its upload check needs it; repeated frames can make pans uneven, so inspect it. Keep subtitles separate where the platform supports them.

### Batch production

- Batch by shared place, costume and light. Generate one approved still group, all voices, all drafts, then finals.
- Use one `batch.json`; stop only the failed short, not the full queue.
- For 10 shorts, aim for 5 native character moments, 3 episode-based clips and 2 story hooks. This mix is a starting plan.
- Check repeated first lines, gestures, camera moves and endings across the batch.
- Record platform results manually later. Do not add account access or automatic publishing to the first version.

### Trailers and teasers

| Type | Length | Shape |
|---|---|---|
| Teaser | 10-20 s | One mystery, one image, title |
| Episode promo | 15-30 s | Hook, problem, three shots, unanswered question |
| Season trailer | 45-90 s | World, want, obstacle, rising trouble, title, final surprise |

Lengths are proposals. Every clip carries a `spoiler_until` mark. Build 16:9 and 9:16 edits separately. Use real episode shots; mark trailer-only shots so continuity does not treat them as canon.

## 7. Scripts and verbs

Three small commands. They call the shared image, video, voice, song, mask, upscale and review scripts already proposed by other reports.

| Verb | Does | GPU |
|---|---|---|
| `lib new`, `lib import` | Make a draft asset with correct fields and file hashes | No |
| `lib sheet` | Plan and make standard views, costume, state or light variants | Through image script |
| `lib check` | Missing fields/views, wrong size, changed approved file, name or hash conflict | Optional |
| `lib show`, `lib find` | Short text and contact sheet; exact or text search | No |
| `lib approve`, `lib retire` | Freeze or retire after an explicit user answer | No |
| `lib where`, `lib impact` | List uses; list exact remake work and measured time | No |
| `lib index`, `lib clean` | Rebuild search; list unused drafts | No |
| `lib style-test` | Run the fixed style set and make a comparison sheet | Yes |
| `series new`, `series status`, `series next` | Create, show state and name next step | No |
| `series pin` | Set or upgrade asset versions from a chosen episode | No |
| `series fact`, `series state` | Add/check canon; replay state at a scene | No |
| `series pack` | Make the short context file for one scene or shot | No |
| `series check` | Facts, dates, names, knowledge, threads, state and assets | No |
| `series close` | Save confirmed end state and recap after approval | No |
| `short new`, `short batch` | Make and validate shorts; run a safe queue | Mixed |
| `short pick` | Suggest strong episode moments using transcript, shots and spoiler limits | No |
| `short reframe` | Subject tracks, crop path, quality report | SAM |
| `short caption`, `short cover`, `short export` | Captions, cover previews, platform files and checks | Whisper for timing |

Build order:
1. `lib new/check/approve/index/where` and the run record.
2. `lib sheet/style-test`.
3. `series pack/check/state/pin`.
4. Native shorts, captions and export.
5. `lib impact`, then `short reframe`.

Shared library functions should be used by film, anime and manga. Their existing `cast`, `places`, `design` and `characters.json` files should become version references with local overrides, not second masters.

Protection rules:
- Validate every data file before GPU work.
- Write to a temporary file, then replace, so a crash does not leave half a file.
- Use one GPU lock across all commands.
- Only the user can approve. `--yes` must not bypass approval.
- Keep paths relative to `D:/Media` and file names plain ASCII.

## 8. Model gaps

**Required addition: none.**

| Need | Current solution | Addition |
|---|---|---|
| Sheets, variants, plates | H3-Image | None |
| Shared characters and styles | H3 references | None. Test before any LoRA |
| Voice library | OmniVoice; H3 voice reference | None. H3's card lists 11 stable languages [S12]; use OmniVoice for others and test lip match |
| Series memory and search | JSON plus SQLite | None |
| Subject tracking for vertical crop | SAM 3.1 plus code | None |
| Caption timing | Whisper large-v3-turbo plus script text | None |
| Extending approved stills to another shape | Make a new H3-Image still | **Optional:** [outpaint LoRA](https://huggingface.co/ausboss/MiniMax-H3-Image-Outpaint-LoRA), 155 MB. VRAM not stated; it loads on H3-Image, so test on 12 GB. Community source, not official |
| Exact first and last frame | Outside this report | `anime.md` recommends H3 FL2VA. This series layer does not require it |

Do not add the outpaint LoRA until at least five real stills fail with plain H3-Image. It extends still pictures, not video. Its author tested the int8 file, not our NVFP4 file.

**Licences:** H3's card points users in the USA, EU, UK and South Korea to a separate application, and its licence notes describe a regional limit. OmniVoice weights are non-commercial. Check the actual licence before monetising or publishing for a business; this report is not legal advice.

## 9. Known failures

| Failure | Cause | Avoid it |
|---|---|---|
| Face slowly changes over a season | New pictures made from earlier generated frames | Protected master; edit from it; compare every episode to version 1 |
| Finished episode changes unexpectedly | Uses "latest" | Pin exact versions |
| Too much work after a small edit | Whole asset counted as changed | Compare fields and used files |
| Wrong costume or healed wound | Base picture used without state | State query before every shot; costume picture in the set |
| Scar changes side | Mirror or camera-left wording | Character's own left/right; no mirroring |
| Prop changes shape or owner | Weak object reference; text-only memory | Prop picture, in-hand still, ownership event |
| Room rearranges in reverse view | One front plate only | Four views, landmarks and compass |
| Style picture copies its person or room | Style reference has repeated content | Different subjects; say style only; leakage test |
| Two characters merge | Many or unclear references | Separate roles, fewer pictures, composed still |
| Identity score passes but shot is dull or wrong | Similarity rewards sameness | Also check action, prompt and expression |
| Agent invents old facts | Whole-story context or loose summary | Facts with source ids and a small scene pack |
| Character knows a secret too early | Truth and knowledge mixed | Knowledge events |
| Contradiction enters memory | Drafts saved as truth | Only accepted scenes update canon |
| Setup is forgotten | No thread list | Warning after three untouched episodes |
| Voice changes between episodes | New sample or settings | Pin sample, words, model and speed |
| Style changes after an update | Model or graph changed | Fixed style test and recorded hashes |
| Crop jumps between faces | Detector followed frame by frame | Shot-level mode and smooth path |
| Captions covered by buttons | Text placed at bottom edge | Safe box and platform preview |
| Loop stutters | First and last frame repeated | Trim one join frame |
| Short spoils the story | Clip chosen only for excitement | `spoiler_until` check |
| Library becomes office work | Too many states and fields | Require only fields used by a script or check |

## 10. Open doubts and first tests

1. H3 reference count: same shot with 2, 4, 6 and 9 pictures, three seeds. Select the per-shot limit from this.
2. Four place views from H3-Image: do landmarks remain in the same relative position?
3. One character in live-action, 3D and anime looks: how much identity survives?
4. Labelled sheet versus separate clean views: which gives better faces, and does text leak?
5. FastH3 draft versus H3 final: does passing a draft predict a good final?
6. SAM 3.1 tracking on cartoons, back views and crossing characters.
7. OmniVoice samples across five episodes and in languages outside H3's stable list.
8. Full time per approved second on this laptop. No season estimate is honest before this.
9. TikTok's downloaded safe template and Instagram organic rules must be checked while signed in or in a normal browser. I could not read both in full.
10. LoRA behaviour on pruned NVFP4 H3 files remains unverified.

**Smallest useful trial:** 2 characters, 1 place, 1 prop, 1 style, a 60-second scene, then two native shorts from the same library. Afterwards change the costume and confirm that `lib impact` lists only the affected shots.
