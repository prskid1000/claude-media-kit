---
id: continuity/series-state
roles: continuity, writer, director, keeper
formats: series, anime, manga, webtoon
steps: script, storyboard, review
when: Facts, looks or habits must hold over episodes or chapters
gist: Keep one record in story time of what is, who knows it and since when; read it before each new script.
words: series continuity, episodes, facts, canon, timeline, who knows, contradictions, wound heals, season, plot hole, story time
see: continuity/chapters, continuity/wounds, continuity/story-days, continuity/state-sheet, continuity/order, director/series
---
## Why
Fans remember. And between episodes there is time: hair grows, wounds heal, trust changes. "Everything as before" is as wrong as "everything new".
## Do
- For each fact: what, value, from which story time, source (episode, scene).
- Truth apart from KNOWLEDGE: "the lock is broken" and "Ana knows it" are two entries.
- Between episodes write how much time has passed and what it did to people, clothes, place, season.
- Habits and speech count: how he calls her, how he holds the cup.
- Threads: open questions with last touch; mention or close.
- Before a script: give the writer the state at the start. After it: collect changes; a new value needs a cause.
- Check the whole season once at its middle: in a study of long machine-written stories errors of fact and time gathered at 40 to 60 percent of the length.
- When an old picture and a record differ, look at the released episode: it is the truth.
## Avoid
- Recording all. Take what can come back.
- Mending a contradiction silently in later episodes. Decide: explain, use or leave.
## Decide
- Contradiction seen by all: give it a reason inside the story.
- By nobody: leave it, and record the later value.
- Flashback: sort by story time, not by episode.
## Example
E2: he says he cannot swim. E5: he jumps into the lake. Record finds it in the script. Choice: he nearly drowns, and now she knows that he lied for her sake.
## With our tools
`series.py fact ... --why`, `facts <series> <episode>`, `check`, `thread`. A useful record has: story day and hour, episode and scene, who, which thing, from, to, until when, seen on screen or only told.
`check` compares `before` and `after` of shots between episodes, asset versions, threads silent for more than three episodes, facts changed without `--why`. It does not know who knows what: write that as a fact too (`"ana" "knows lock is broken" "since the market"`).
## Checks
- Does each changed value have a cause on screen or a gap in time?
- Does nobody act on what they cannot know?
- Are clothes and season right for the days that have passed?
## Sources
- [DGA Quarterly, interview Dan Attias (2018)](https://www.dga.org/craft/dgaq/issues/1803-summer-2018/dga-interview-dan-attias): complete knowledge of what went before is the ground of trust; old details returned with meaning (read in part)
- [Lowerated, Continuity in film](https://www.lowerated.com/post/continuity-in-film): story day apart from shooting day; wounds before the fight (read)
- [Lost in Stories (2026)](https://arxiv.org/html/2603.05890v1): where errors gather in long generated stories (only summary seen, in our series research)
- [ours] truth and knowledge apart; how to treat contradictions
