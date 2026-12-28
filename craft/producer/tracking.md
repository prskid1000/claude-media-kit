---
id: producer/tracking
roles: producer, continuity, director
formats: film, series, anime, manga, webtoon
steps: make, edit, sound
when: You need the true state of all shots or pages, or work got stuck between two agents
gist: Know every cut by number, content and missing part; percent done is a lie, the list of what is still missing is the truth.
words: status, tracking, progress, shot list, cut table, production manager, seisaku shinko, stuck, missing, overview, kanban, who does what
see: producer/schedule, producer/retakes, producer/peak-first, producer/dailies, producer/budget, keeper/naming
---
## Why
In anime the 制作進行 (production runner) exists so that the state of every cut and every piece of material is known at once. When it is not, the loss appears at the end: sound is made to unfinished pictures.
## Do
1. One table for the whole film. Columns: cut, what happens in ten words, design ready, still, draft, seen in the scene, final, voice, sound, open fault.
2. Read it by column, not by row: a column with many holes is tomorrow's jam.
3. Count backwards from the end. Seconds left / days left = seconds per day. Say it as an instruction: "at this pace we are two days over; two shots more a day".
4. Know the content. You must be able to say what cut 23 is for. Someone who only knows numbers cannot see that 23 and 24 no longer fit.
5. One owner per open item, with the next action and the file. No owner = nobody.
6. Hand work over with the state: what was tried, what failed, which file is good.
   Two weeks before the edit make a day table: for each stage, takes promised that day against takes that came. The first row that falls behind is the talk of the day.
7. Look outwards: which design, answer or song is needed in three days? In a series, read the coming scripts for new places and clothes.
8. Same short talk each day, in this order: state of the shots, problems each with a proposal, what is due next, today's work.
9. A shot falls out of the cut: say it to all at once, and take its waiting jobs out of the queue. A length changes: tell sound and music.
## Avoid
- "Almost done". Allowed words: missing, draft, seen in the scene, final.
- Work files and results in one folder, and changes to a design after shots used it: a studio found both cost more with every shot.
- Reporting that jobs are running. Report what can be watched.
## By format
Manga: table by page: name, faces, background, tone, letters, spread seen. Series: the same table for several episodes, each in another stage; look at the whole board daily.
## With our tools
`studio.py status`, `claim`, `release`, `film.py board`, `crew`, `render.py list`.
MISSING: columns "seen in the scene" and "voice/sound ready"; no countdown (seconds left per day).
## Checks
- Can you name the three things that block the most shots?
- Has every open item one owner and one next step?
- Is any shot called final that was never seen beside its neighbours?
## Sources
- [AJA, Manual for anime production assistants](https://aja.gr.jp/jigyou/ikusei): ch. 5 daily report, dropped cuts, day table before the edit (compositing chart), asset manager reads ahead, state of each cut (read)
- [Sunrise, producer Kawaguchi on production work (Japanese)](https://www.sunrise-world.net/feature/feature.php?id=9110): counting back from the date, cuts per day, knowing each cut's content (read)
- [A-1 Pictures, Misawa on 制作進行 (Japanese)](https://dokidouki.net/?p=1738): know the state of all material at once; protect time for sound (read)
- [Blender Studio, Pipeline proposal 2019](https://studio.blender.org/tools/archive/pipeline-proposal-2019/introduction): unclear approval, naming faults, late design changes break shots (read)
