---
id: rights/order
roles: rights, producer
formats: all
steps: all
when: You check a production for rights and want the right question at the right step
gist: Check at four doors: idea, design, material going in, publishing; the later a problem is found, the more finished work dies with it.
words: order, steps, rights check, clearance, workflow, gate, legal, copyright, when to check, licence, originality, start
see: rights/idea-title, rights/design-compare, rights/references, rights/models, rights/people-voices, rights/music, rights/things-in-frame, rights/record, rights/publish-map, rights/labels, rights/clearance-file
---
Not legal advice: working knowledge for a crew, checked on 28 December 2026.
## Do
1. Idea: search title, names, core situation: `rights/idea-title`. Based on a real event, person or older work? Stop and ask.
2. Before pictures: what may go in as reference and what may stand in a prompt: `rights/references`.
3. Design: look at the picture alone, then compare: `rights/design-compare`. After approval, each new view of a character is looked at again for logos and lettering.
4. Voices and faces: `rights/people-voices`. Songs, words, melodies: `rights/music`.
5. Tools: is the model allowed for this use and this country? `rights/models`. Do it before the first take, since a finished film cannot change its model.
6. During making: what stands in the frame by chance? `rights/things-in-frame`.
7. All along: keep who chose what and why: `rights/record`.
8. Release: country and use: `rights/publish-map`; label: `rights/labels`; the folder that proves it all: `rights/clearance-file`.
9. After release: complaints: `rights/claims`.
## Avoid
- One big check at the end.
- "It is AI, so it is free" and "it is ours because we made it". Both can be wrong at once.
- An answer without a list of what was NOT checked.
## Decide
| Level | Meaning |
|---|---|
| clear | nothing found with the named searches; not "legal" |
| look | second look or owner's question open |
| change | say exactly what must change |
| ask the owner | consent, money, publishing, real person |
## With our tools
`lib.py rights <id> <level> --closest --why` before each approval. Full tables and sources: `research/rights.md`.
MISSING: `film.py deliver` does not ask for a rights answer for the country of publishing.
## Checks
- Was the model's licence compared with the planned countries before the first take?
- Is there an answer with a named closest work for each design?
- Does the report list what could not be checked?
## Sources
- [Kelly Insurance, E&O clearance procedures](https://kellyinsurancegroup.com/film-production-television-producers-errors-omissions-clearance-procedures/): clearance starts at the script and goes on during production (read)
- [Boring, Film E&O clearance requirements](https://boring.insure/guides/film-e-and-o-clearance-requirements): evidence for each step, also for generated work (read)
- [ours] four doors
