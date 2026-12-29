---
id: righty/final-check
roles: righty, bossy, picky
formats: all
steps: release
when: The final files exist and somebody wants to show, send or upload them
gist: One hour with the finished files, not with the plan: tools, people, sound, signs, words, label, place, then one dated answer with its holes.
words: before publishing, last check, upload, checklist, publish gate, final cut, release, sign off, go or no go, poster, trailer
see: righty/publish-map, righty/labels, righty/age-rating, righty/clearance-file, righty/models, righty/things-in-frame, bossy/festival, kitty/masters
---
Not legal advice.
## Do
1. **Take the real files**: film, reels, trailer, poster, thumbnail, title, description. Note file name, date, place, public or earning.
2. **Goal.** Festivals wanted? Then the whole film stays offline (`bossy/festival`). Stop here if that is not answered.
3. **Tools.** From the job log, not from memory: which model made each picture, clip, voice, song, cut-out? Open each licence again today. Take the strictest one for the whole work (`righty/models`). H3 inside and the place open to the EU, UK, USA or South Korea: "ask the owner".
4. **First look without knowledge.** A fresh picky sees the film once, without plan or names: whom, which film, brand or song does it remind you of, and at which second?
5. **Picture.** `look.py sheet` for the whole film, `look.py seams` for each cut, `look.py zoom` on signs, shirts, screens, papers. Read each word. Models put new logos into the middle of a take: the still was clean, the clip need not be.
6. **People.** Each face and voice: designed, or with a paper that covers this work, this place, today's date?
7. **Sound.** Go through the cue list with the edit file: does each sound in the cut have a line? Temp music gone? A person with ears names what the hook reminds of.
8. **Words.** Title in all spellings once more; names of places and shops; credits as the papers promise.
9. **Label.** In the picture, in the credits, in the post text, the platform's field; a song for India: spoken notice in front (`righty/labels`). Age line with its reason: `righty/age-rating`.
10. **File data.** `ffprobe -v error -show_format -show_streams <file>`: no prompt, path or private name; search stills and songs for `class_type`.
11. **Small files.** Poster, thumbnail and trailer get steps 3 to 9 again. They are seen by more people than the film.
12. **Answer.** One level, one line per hole, what could not be checked. Then the owner says yes for this file and this place in his own words.
## Decide
| Found | Answer |
|---|---|
| real person without paper; model bars the place; foreign recording | stop |
| one readable brand, one wrong credit | repair, look at that spot again |
| song reminds one listener of a hit | second listener; the same song named: change the hook |
| label missing | add, no discussion |
| something not checkable by us (melody, a script nobody reads) | write it down, ask the owner |
| nothing found | "clear for <file>, <place>, <use>, <date>; not checked: ..." |
How long the answer holds: until file, place, use or a licence changes.
## Example
Short film, 90 s, for a festival in Kolkata and later the web. Festival: H3 region allows India, label in the picture and credits, organiser asks for the certificate exemption: go. Web, open to all: no, H3 bars four regions. The owner chooses: write to the maker, or a second version with other models. The trailer had a cola sign at 0:07 that the film no longer has: repaired.
## Avoid
- Checking the project folder instead of the files.
- "Nothing found" without the list of what was looked at.
- One yes for "everywhere".
## With our tools
`film.py deliver` refuses a cut nobody judged and files that still hold a prompt; it does not know countries, labels or consents.
MISSING: a stop for these in deliver.
## Checks
- Does the answer name the file, place, use and date?
- Were trailer, poster and thumbnail looked at on their own?
- Did a fresh pair of eyes look before reading anything?
- Is the list of what was not checked written down?
## Sources
- [Kelly Insurance, E&O clearance procedures](https://kellyinsurancegroup.com/film-production-television-producers-errors-omissions-clearance-procedures/): all points before first showing, extras cleared like the film (read)
- [Boring, Film E&O clearance requirements](https://boring.insure/guides/film-e-and-o-clearance-requirements): questions about AI work, who looked at each shot (read)
- [Abe & Partners, Japan (26 Oct 2026)](https://abe-legal.jp/en/news/generative-ai-copyright-litigation-2026): showing is judged anew, check before it leaves the house (read)
- [MiniMax H3 licence](https://huggingface.co/MiniMaxAI/MiniMax-H3/raw/main/LICENSE), V.4, exhibit A (read)
- [ours] order of the steps, the example
