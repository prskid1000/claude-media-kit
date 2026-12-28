---
id: rights/labels
roles: rights, producer, editor, designer
formats: all
steps: release
when: You publish anything made or changed with AI and must decide on the label
gist: Label it, clearly and before the viewer wonders; the rules differ by platform and country, an honest label is never the mistake.
words: ai label, disclosure, synthetic, made with ai, watermark, metadata, youtube, instagram, tiktok, india it rules, transparency, deepfake
see: rights/publish-map, rights/models, keeper/masters, producer/release-pack, producer/tells
---
Not legal advice. State: 28 December 2026.
## Do
1. Default: say it in the credits and in the text of the post, and switch on the platform's own field. H3 asks for a clear notice in public in any case.
2. Fill the platform's field:
| Platform | Needs a label | Free |
|---|---|---|
| YouTube | looks real and is not; music made with AI as main thing | clearly unreal, drawn, own cloned voice, upscaling, thumbnail |
| Instagram | real-looking video and sound; since 2 Dec 2026 photo-like pictures too; without label no recommendation | drawn |
| Facebook | video and sound that look real | |
| TikTok | real-looking (rules of 24 Sept 2026) | anime and art styles |
3. India (rule 3(3) and 4(1A), in force since 20 Feb 2026), for sound or picture that seems real and shows a person or event. The rules bind the services (sites, and tools offered to others), not the film maker directly; we meet them so that the upload stays up:
| Kind | What the service must see to |
|---|---|
| picture, video | a label in the picture, easy to notice |
| pure sound | spoken notice placed in front |
| file | permanent data and a unique mark, as far as technically possible; nobody may remove label or data |
| uploader | big platforms must ask you, check and label: answer truthfully |
   Not meant: normal editing, colour, noise removal, compression, as long as the meaning stays. Drawn work that nobody takes for real does not fit the wording (our reading).
   A draft in the ministry's text of April 2026 wants the label visible during the whole length; it carries no number or date, comments closed on 7 May. No final order found on 28 December 2026: look again. A small line over the whole length meets both texts. A fixed size of 10 percent stood only in the draft of 2025.
4. EU (AI Act, art. 50, since 2 Aug 2026): whoever uses AI in his work and shows a deepfake says so, clearly, at the latest at the first showing. For plainly artistic or invented work it is enough to say that such material is in it, in a way that does not spoil the work. Purely private use is outside; a channel that earns regularly is not private.
   USA, Japan: no general duty found in our texts; platform and model licence count.
5. Notice stays, recipe goes. The words "made with AI", the tool's name and the date stay in every public file, also after compressing or cutting reels. Prompts, seeds, workflow, paths come out: `keeper/masters`.
6. Say it plainly: "Pictures and voices made with AI tools; story and direction by ...". Bengali: "ছবি ও কণ্ঠ এআই দিয়ে তৈরি". Hindi: "चित्र और आवाज़ें एआई से बनी हैं". A reader of the language checks it. Commercial product with H3: also "MiniMax H3".
## Avoid
- Hiding the notice in the last line. Viewers often share before they doubt.
- Believing the label harms: YouTube says the label alone does not reduce reach or income. Mass-made template work does, and leaving out the label again and again can cost video or income.
- A spoken notice only at the end of a song.
## Decide
Drawn film on YouTube: field not required; our maker's licence still asks for a notice. Photo-like film: field, notice in the picture, data.
## With our tools
Small line in the picture, in edit.json: `"titles":[{"kind":"top","scale":0.4,"text":"Made with AI","at":0,"to":<length of the film>}]`; end card: a `credits` title. Look with `look.py sheet` that it covers no face.
`film.py deliver` refuses files that still hold a prompt; it writes no notice into the file data, and `master.mkv` has no letters, so no notice at all: say it to whoever gets the master.
Stills, songs and reels that never went through deliver: search them for `class_type` before they leave.
MISSING: a label step that writes the notice into the file data and a spoken notice in front of songs.
## Checks
- Is there a notice in the work itself, not only in the post?
- Was today's rule page opened, or only this card?
- Does the song file for India begin with its notice?
## Sources
- [MeitY, IT Rules 2021, consolidated text of April 2026](https://www.meity.gov.in/static/uploads/2026/04/93820275c4f00a64fd82884731b6dec4.pdf), rules 2(1)(wa), 3(3), 4(1A), footnotes on the draft (read); [law.asia, India IT Rules 2026](https://law.asia/india-it-rules-2026-ai-synthetic-media-compliance/): still a proposal in November (snippet)
- [YouTube Help, Disclosing AI use](https://support.google.com/youtube/answer/14328491), [YouTube Help, Channel monetization policies](https://support.google.com/youtube/answer/1311392) (read)
- [Kompozy](https://kompozy.io/guides/instagram-facebook-ai-content-labeling-requirements), [Oakgen](https://oakgen.ai/blog/ai-influencer-disclosure-rules-by-platform): Instagram, Facebook, TikTok (read, third parties; the official pages could not be opened)
- [AI Act, article 50](https://artificialintelligenceact.eu/article/50/), paragraphs 2, 4, 5 (read); private use and earning channels: Commission guidelines of July 2026, from research/rights.md
