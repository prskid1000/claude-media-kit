---
id: righty/references
roles: righty, arty, toony, posty, camy, tuney
formats: all
steps: design, storyboard, make
when: You put a picture, clip, sound or name into a prompt or a workflow
gist: What goes in decides what you can defend later: use our own, licensed or old material, and never a name of a living artist, brand or character.
words: prompt, reference image, ip adapter, style of, in the style, moodboard, image to image, training, lora, artist name, tracing, stock photo
see: righty/design-compare, righty/record, righty/permissions, rechy/pictures, righty/people-voices
---
Not legal advice.
## Do
1. Sort each reference in three heaps: may go into the model (own, bought with that right, free licence, out of protection); may be looked at only (film stills, photos of others, books); must not be used.
2. For the "look only" heap write in words what you learned: light from low left, wet stone, faded blue. The words go in, not the picture.
3. Style: describe parts (line weight, colour range, flatness, decade), not a person or studio. Style itself is hardly protected; naming a person points to intention and brings features of his works.
4. Start from our own sketch, blocking or photo whenever possible. It shows what humans gave, and it gives us the staging we want.
5. Tracing a photo of somebody else can touch his right even as a drawing; so can one single frame of a film, or a flat thing made solid (India, s. 14). Take your own photo or build the view from several.
6. Check references for faces of real people, tattoos, logos, art on the wall.
   Practice remakes of real scenes or pages: only from works whose licence allows it, only in `D:/Media/work/reference`, never pinned, delivered or shared.
7. Write file, source, licence, date for each thing that goes in.
8. Saving a picture is already a copy. India frees private study, criticism and news; Japan frees own private use, and using a work inside while asking its owner for permission. Neither covers a finished film. Knowingly saving from a pirate site is unlawful in Japan even at home.
9. Never remove a maker's mark or rights data from a file: an offence in India (s. 65B).
10. Your own words count too: a disguised description of a famous figure ("yellow electric mouse") brings the figure as surely as its name.
11. No output of the H3 models may be used to train or improve another model. A LoRA from H3 pictures is not allowed.
## Avoid
- "Just for a test": the test look becomes the design.
- A LoRA from one living artist's works: Japan's office says this may be judged as aiming at his expression, and the freedom to analyse data then does not cover it.
- Prompting a negative with a character's name: the name is then in the log.
- Fan art or game models as pose reference without a licence.
## Decide
| Reference | In? |
|---|---|
| owner's photo without people | yes |
| owner's photo with people | owner and the person agree |
| museum picture marked free, artist dead long | yes; check the photo's own licence |
| film still | look only |
| screenshot of a map or street service | look only |
## With our tools
The job log keeps prompt and input files: `render.py`. It shows what went in.
MISSING: a source and licence field per input file; the log knows the path, not the right.
## Checks
- Can you name source and licence of each picture that went in?
- Is there any person, studio, brand or work in the prompts?
- Was a model trained with another model's output?
## Sources
- [Abe & Partners, Generative AI copyright litigation 2026, Japan](https://abe-legal.jp/en/news/generative-ai-copyright-litigation-2026): image-to-image or a character's name in the prompt speaks for reliance (read)
- [MiniMax H3 licence](https://huggingface.co/MiniMaxAI/MiniMax-H3/raw/main/LICENSE): V.3 no use of outputs to improve other models (read 28 December 2026)
- [US Copyright Office, Copyright and AI, Part 2](https://www.copyright.gov/ai/Copyright-and-Artificial-Intelligence-Part-2-Copyrightability-Report.pdf), ch. II, expressive inputs (read in full); [Part 1](https://www.copyright.gov/ai/Copyright-and-Artificial-Intelligence-Part-1-Digital-Replicas-Report.pdf), ch. III: style itself is free, copied parts of works are not (read)
- [Indian Copyright Act 1957, as on 15 June 2026](https://indiacode.gov.in/server/api/core/bitstreams/696240f0-b1ef-42f3-972d-9d03b1a6066f/content), ss. 14, 52(1)(a), 65B (read); [Bunka-cho, Copyright Text Reiwa 8 (2026)](https://www.bunka.go.jp/seisaku/chosakuken/seidokaisetsu/pdf/94436101_01.pdf), ch. 13, arts. 30, 30-3, 30-4 (read, Japanese)
