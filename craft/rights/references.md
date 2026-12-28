---
id: rights/references
roles: rights, artist, animator, designer, director, music
formats: all
steps: design, storyboard, make
when: You put a picture, clip, sound or name into a prompt or a workflow
gist: What goes in decides what you can defend later: use our own, licensed or old material, and never a name of a living artist, brand or character.
words: prompt, reference image, ip adapter, style of, in the style, moodboard, image to image, training, lora, artist name, tracing, stock photo
see: rights/design-compare, rights/record, researcher/pictures, rights/people-voices
---
Not legal advice.
## Do
1. Sort each reference in three heaps: may go into the model (own, bought with that right, free licence, out of protection); may be looked at only (film stills, photos of others, books); must not be used.
2. For the "look only" heap write in words what you learned: light from low left, wet stone, faded blue. The words go in, not the picture.
3. Style: describe parts (line weight, colour range, flatness, decade), not a person or studio. Style itself is hardly protected; naming a person points to intention and brings features of his works.
4. Start from our own sketch, blocking or photo whenever possible. It shows what humans gave, and it gives us the staging we want.
5. Tracing a photo of somebody else can touch his right even as a drawing. Take your own photo or build the view from several.
6. Check references for faces of real people, tattoos, logos, art on the wall.
7. Write file, source, licence, date for each thing that goes in.
8. No output of the H3 models may be used to train or improve another model. A LoRA from H3 pictures is not allowed.
## Avoid
- "Just for a test": the test look becomes the design.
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
- [US Copyright Office, Copyright and AI part 2](https://www.copyright.gov/ai/Copyright-and-Artificial-Intelligence-Part-2-Copyrightability-Report.pdf): own expressive input can count as human authorship (read in part)
