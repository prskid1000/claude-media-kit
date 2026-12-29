---
id: righty/people-voices
roles: righty, soundy, arty, bossy, rechy
formats: all
steps: design, make, release
when: A face, voice, name or typical manner could belong to a real person
gist: No real person without written consent for this use; a nearly alike voice or walk counts too, and unknown people have the same claim.
words: consent, voice clone, likeness, personality rights, celebrity, face, deepfake, real person, privacy, sound alike, actor, relative
see: righty/references, righty/permissions, righty/record, soundy/order, righty/claims
---
Not legal advice. State: 28 December 2026.
## Do
1. Ask of each face and voice: made from words, or from a person? Look into the job's inputs, not into memory.
2. From a person: written consent on its own page, in plain words: who, which recording, which work, what the copy will say or do, where shown, earning or not, until when, how to take it back. The US office suggests five or ten years at most and no sale for ever; works finished in that time may stay out, new ones need a new yes. A line hidden in a long contract is not enough: the US actors' union wants a sheet of its own, or a clause that stands out.
3. Children: better not at all. The US office asks for extra protection, such as an end at 18.
4. Keep the consent beside the voice. A second production needs a new yes.
5. Without a person: describe age, breath, place, tempo. Never "like" somebody.
6. Test the result with a fresh judge: "whom does it remind you of?" We cannot hear, so the owner or another person must do it. Same for faces, at full size.
7. Dead persons: families and studios may still act. USA (July 2024): 27 states protect the dead, Virginia 20 years, Indiana 100, Tennessee as long as the name is used. India, Japan: not settled in our texts. Ask.
8. Politics, sex, crime, illness with a real person: no.
9. By country:
| Place | Picture |
|---|---|
| India | courts, not one law: name, picture, voice, manner, once a name in a film title; most orders are first orders, not final law; since 2026 judges refuse too wide claims and leave room for satire and news. A false, deceiving copy of a real person is forbidden by the IT Rules; platforms act within 2 hours when the person complains of nudity, sex or impersonation |
| Japan | no written law; courts know a right to one's picture and a right to a famous name's pull; limits unclear, so ask the person or agency |
| USA | state by state; even a robot that only called a TV host to mind was enough for a claim; a general law was asked for in 2024 |
10. A performer recorded by us: written yes for the film; the right to be named and not be distorted stays, and so does a share when the film earns (India, ss. 38A(2), 38B; Japan: performers have both name and integrity rights). Changing his voice with a model is more than cutting: ask for it by name.
## Avoid
- "He agreed on the phone."
- "He is not famous": harm to private people counts just as much.
- "No money in it": hurting and cheating copies are wrong without income too.
- A look-alike as a joke in the background.
## Decide
| Case | Answer |
|---|---|
| owner's own voice | his written yes for this work |
| friend's voice, private film | written yes |
| old recording of a grandparent | ask the owner and the family |
| "a tired train announcer, about 50" | free, test for resemblance |
## With our tools
`lib.py` voice assets: designed or from a sample. A sample is never "clear" without the owner.
`lib.py approve` refuses a voice without `consent` on record: `lib.py set <id> consent="designed"`, or who, what for, until when. A face from a photo is not stopped by a field: look into the job's inputs.
Consent sheet: "I, ..., give my voice (recording of ...) for the film ... It may say the attached lines, in Bengali and English. Shown: ... Earning: yes/no. Until: ... No other work, no training of a model. I heard a sample. I can take it back for new uses by ... Date, signature."
MISSING: consent as a file with end date and allowed productions, checked before `render.py add`.
## Checks
- Do the inputs show that no person stands behind it?
- Does the consent name this work, this place and an end date?
- Has a human listened for resemblance?
## Sources
- [US Copyright Office, Copyright and AI, Part 1](https://www.copyright.gov/ai/Copyright-and-Artificial-Intelligence-Part-1-Digital-Replicas-Report.pdf), ch. II.A and II.B.3 (read)
- [Bunka-cho, Copyright Text Reiwa 8 (2026)](https://www.bunka.go.jp/seisaku/chosakuken/seidokaisetsu/pdf/94436101_01.pdf), page on portrait rights (read, Japanese)
- [Indian Copyright Act 1957, as on 15 June 2026](https://indiacode.gov.in/server/api/core/bitstreams/696240f0-b1ef-42f3-972d-9d03b1a6066f/content), ss. 38 to 38B; [MeitY, IT Rules, April 2026](https://www.meity.gov.in/static/uploads/2026/04/93820275c4f00a64fd82884731b6dec4.pdf), rule 3(2), 3(3) (read)
- [Cyril Amarchand (May 2026)](https://disputeresolution.cyrilamarchandblogs.com/2026/05/personality-rights-in-india-in-the-age-of-ai/), [MyCrave](https://www.mycrave.co.in/ip-knowledge-bank/personality-rights-india-deepfakes/) (2026): Indian orders up to September 2026 (read)
