---
id: righty/publish-map
roles: righty, bossy
formats: all
steps: release
when: Someone wants to upload, screen, sell or send a finished work
gist: Decide first where it may be seen; with H3 pictures in it, no worldwide upload without a written permission from the maker.
words: publish, upload, countries, worldwide, youtube, geoblock, region, screening, festival, sell, territory, private, unlisted
see: righty/final-check, bossy/festival, righty/models, righty/labels, righty/age-rating, righty/clearance-file, bossy/release-pack
---
Not legal advice. State: 28 December 2026.
## Do
1. Ask the owner: where, for whom, earning or not. Publishing is always the owner's decision.
   Festivals wanted? Then nothing whole goes online first: an open upload, "unlisted" too, can end the premiere many festivals ask for, and it cannot be taken back. Trailer yes, screener behind a password. Goal first: `bossy/festival`.
2. Make a list of models in the final cut. Take the narrowest region.
3. H3 or H3-Image inside: not for EU, UK, USA, South Korea. A normal upload is open to the world, also "unlisted" with a link.
4. Three honest ways: a) ask the maker in writing: H3: api@minimax.io, subject "MiniMax H3 licensing - authorization request", or for organisations platform.minimax.io/h3-license; H3-Image: platform.minimax.io/console/license; b) limit the countries where the service offers that and check that it works (whether this satisfies the maker is not said in the licence: ask); c) make another version with other models.
5. Then country rules:
| Place | Look at |
|---|---|
| India | IT Rules since 20 Feb 2026: real-looking synthetic picture or sound needs label and data; big platforms ask the uploader and check; certificate for public showing in a cinema, short films too; not for web only; a festival asks the ministry for an exemption, its organiser does this |
| EU | AI Act article 50 for deployers since 2 Aug 2026: tell about deepfakes; milder form for clearly artistic work; the marking duty of tool makers had time until 2 Dec 2026 for older tools |
| Japan | a result is judged like a drawn picture: similar + resting on the work; if it is similar, resting on it can be presumed, and showing is judged anew even if making was fine |
| USA | the human part can be protected, prompts alone not; rights in face and voice differ by state |
6. Then platform rules: `righty/labels`; age and its reason: `righty/age-rating`. Then the folder: `righty/clearance-file`.
## Avoid
- "Nobody will notice". Accounts and later sales depend on it.
- "Only a few people see it": in Japan even one viewer can be the public, and the upload alone is already a use.
- Sending a link to a festival or friend in a closed region: showing is meant too.
- Trailer, poster and stills forgotten: they are results of the same model.
- Selling "all rights" to one place and promising the same to another: write time, place, medium.
## Decide
| Case | Answer |
|---|---|
| only at home, in India | allowed by H3's region; keep the label |
| YouTube, open to all, with H3 | ask the owner, do not do it |
| song made with YuE2, still cover from a free model | possible after label and music check |
| cinema or festival in India | certificate or the festival's exemption: ask the organiser in writing |
| festival in the EU, UK, USA, Korea, with H3 | not without the maker's written yes: do not even send the screener |
## With our tools
The kit never uploads. `film.py deliver` makes the file.
MISSING: a stop in deliver and in the release pack that prints "not for: ..." from the models used.
## Checks
- Is the list of models taken from the job log, not from memory?
- Are poster, trailer and reels covered by the same answer?
- Is the owner's yes for this place written in his words?
## Sources
- [MiniMax H3 licence](https://huggingface.co/MiniMaxAI/MiniMax-H3/raw/main/LICENSE): V.4 and definition of the territory, contact; the maker's licence questions and answers (read 28 December 2026)
- [MeitY, IT Rules 2021, consolidated text of April 2026](https://www.meity.gov.in/static/uploads/2026/04/93820275c4f00a64fd82884731b6dec4.pdf), rules 3(3), 4(1A) (read)
- [Bunka-cho, Copyright Text Reiwa 8 (2026)](https://www.bunka.go.jp/seisaku/chosakuken/seidokaisetsu/pdf/94436101_01.pdf), ch. 7, 13 (AI page) (read, Japanese)
- [WIPO, Rights, Camera, Action! (2022)](https://www.wipo.int/publications/en/details.jsp?id=4611), ch. 2: rights by time, place, medium (read)
- [Usercentrics, EU AI Act Article 50](https://usercentrics.com/knowledge-hub/eu-ai-act-high-risk-delay-article-50-transparency-consent/): dates (read; a vendor's text)
- [NZFC, Short Film Festival Marketing Guide 2025](https://www.nzfilm.co.nz/assets/resources/NZFC-SHORT-FILM-FESTIVAL-MARKETING-GUIDE-2025.pdf): premiere and public links (read by the bossy role)
- [Indian ministry, list of guidelines](https://mib.gov.in/en/documents/notification/acts-policy-guidelines?page=1): "Revised guidelines for exemptions from certification process for film festivals", 7 Aug 2024 (title seen, text not read); web without certificate: law firm pages, search results only
