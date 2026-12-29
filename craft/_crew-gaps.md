# Crew gaps: real jobs against our 19 agents and bossy

State 29 December 2026. "Covered" = an agent does it and a card teaches it. "Thin" = somebody is named, but nobody does it well. "Nobody" = no one. "n/a" = no such work here, because nothing is filmed. Cards are in `work/craft/<role>/`; the names were compared with the folders of the other teams on that day.
Lists used: [Follows, 118 film jobs](https://stephenfollows.com/p/who-does-what-on-a-film-set-118-film), [Renlogi, anime credits (Japanese)](https://lenlogi.com/posts/anime-credits-roles-guide), [Tombo Studio, manga assistants (Japanese)](https://www.tttombo.com/chishiki-manga-asisutanto.html), [ASMAC, music jobs](https://asmac.org/about/what-we-do/) (all read at least in part), and the crew table in `research/review.md`.

## What nobody covers, most harmful first
1. **Someone who hears.** Voice director, dialogue editor, mixer, music producer and accent listener all need ears. Our agents measure sound and read numbers. The owner is the only listener. Proposal: a fixed listening sheet of three minutes for the owner at the rough cut; no agent may write "sounds good".
2. **Someone who sees motion.** Agents judge frames. Acting, weight and rhythm in motion are judged from pictures. Proposal: dense frame strips around each cut and gesture, and one human viewing of the joined scene before finals.
3. **Head of the scene (the "1st AD plus episode director").** Shots were given out singly. Nobody owned a scene from question to joined cut. Proposal: one `camy` agent per scene, kept until the scene is joined (`camy/flow`, `bossy/flow`).
4. **Performance (casting, acting coach, voice direction).** Camy, toony and soundy each hold a third of it. Now: camy writes one acting line per beat for picture and voice, `camy/casting` chooses whole persons, `camy/movement` gives each a body, `echoy` directs the voices. Not tried on a production yet.
5. **Story editor / manga editor (担当編集) beside scripty.** Now: a fresh `scripty` with `scripty/story-editor` after beats and draft 1, called in /makey.
6. **Director of photography.** Light and lens are split between camy, arty and fxy; no one answers for the light of the whole scene. Now: a light plan per scene, written by arty, signed by camy (`arty/light-plan`, `camy/lens`).
7. **World research for the story, and a reader from the place.** In /makey since step 2 (`rechy/order`). Still open: a native reader for Bengali and Hindi: the owner or someone they name.
8. **Production runner (制作進行).** Bossy does it by the way. Proposal: state table with "seen in the scene" (`bossy/tracking`).
9. **Test audience and research on it.** Agents play viewers but feel no boredom. Real viewers: the owner's decision (`bossy/test-screening`).
10. **Archivist.** Checks of sums and references (`kitty/integrity`). No second copy: the owner decided against it.
11. **Trailer editor who did not cut the film**, and **publicity** (texts, timing, which viewers). Proposal: a fresh cutty for the trailer (`reels/trailer-structure`).
12. **Colour as own job in anime (色彩設計) and grading.** Now: `arty/scene-colours`, one table for each light. Also: `arty/colour-script`, `inky/colour`, `cutty/colour-match`.
13. **Quality control of the finished file** by someone outside: whole length, phone and speakers, subtitles, loudness. Today a part of `look.py`; see `bossy/lock`.
14. **Translation and access**: checked subtitles, captions with sounds, description for blind viewers. `film.py subs`, `dub` make files; cards `scripty/access`, `picky/proofreading`. Still nobody native reviews the meaning.
15. **Lawyer.** `righty` prepares, does not advise.

One new agent came for 1 to 15, the sound director `echoy`: one who decides and passes, beside one who makes. All else is a card played by a fresh agent, since each new role adds a handover [ours]. Test of echoy: one scene made twice, the owner listens blind; no clear win on two scenes: back to a mode of soundy.

## Film and series
| Real job | Here | Card | State |
|---|---|---|---|
| Producer, line producer, post supervisor | main session | bossy/order, budget, lock | covered |
| Showrunner | main session | bossy/series, bossy/brief | thin: tone was guarded by nobody |
| Production coordinator, AD (schedule) | main session, render.py | bossy/peak-first, tracking | thin |
| 1st AD running the scene | camy | camy/order, bossy/flow | nobody |
| Screenwriter, series writers' room | scripty | scripty/order, scene-turn, episode-two-minutes | covered |
| Script editor, reader | second scripty, picky | scripty/story-editor, picky/script-coverage | covered, not tried |
| Director | camy | camy/order, scene-question | covered |
| Script supervisor | matchy | matchy/lined-script, state-sheet | covered |
| Storyboard, previs | camy | camy/coverage | covered |
| Director of photography, operator | camy, arty | camy/lens, camera-move, arty/light-plan | thin |
| Gaffer, grip, electric | none | arty/lighting | n/a as job, light is thin |
| Production designer, set decorator | posty, arty | posty/production-design, arty/place-sheet | covered |
| Props, food stylist, greens | arty, posty | posty/props-and-papers | thin for food and plants |
| Graphics in the scene | posty | posty/props-and-papers, type-readability | covered |
| Costume, ageing | posty, arty | posty/costume, ageing | covered |
| Hair and make-up | arty | arty/character-sheet, matchy/state-sheet | thin: no own card for skin, sweat, hair over time |
| Casting | camy, echoy, arty | camy/casting | covered, not tried |
| Acting coach | camy | camy/micro-acting, subtext | thin |
| Dialect coach | rechy, soundy | rechy/language | nobody can hear |
| Choreographer, movement director, fight | camy, toony | camy/movement, camy/dance, camy/action-scene | covered, not tried |
| Cultural, military, medical adviser | rechy | rechy/india, period | thin |
| Intimacy, stunts, safety, transport, catering | none | none | n/a; for sensitive scenes the owner decides |
| Location scout | rechy, arty | rechy/place | thin |
| Production sound | none | none | n/a |
| Data wrangler | scripts, kitty | kitty/naming | covered |
| VFX supervisor, compositor, effects | fxy | fxy/order, sit-in, invisible | covered |
| Editor | cutty | cutty/order, cut-point, rhythm | covered |
| Colourist | cutty, fxy | cutty/colour-look, colour-match | thin |
| Titles | posty, cutty | posty/film-titles | covered |
| Sound designer, foley, dialogue edit, mix | soundy | soundy/order, foley, dialogue-editing, mix-and-loudness | thin: cannot hear |
| Voice replacement (ADR), voice director | echoy, soundy | echoy/order, echoy/radio-cut, soundy/voice-performance | thin: cannot hear |
| Composer, music editor | tuney | tuney/spotting, size-and-sync, themes | thin: cannot hear |
| Music supervisor | righty, tuney | righty/music, `film.py cues` | covered |
| Clearance | righty | righty/clearance-file | covered, no pack tool |
| Stills photographer | none | bossy/release-pack | nobody collects stills during making |
| Poster, trailer, publicity | posty, cutty, bossy | posty/poster, reels/trailer-structure | thin |
| Test screening | picky | bossy/test-screening, picky/blind-test | thin: no people |
| Quality control, delivery | look.py, soundy | bossy/lock | thin |
| Archivist | kitty | kitty/masters | one disk, by the owner's decision |

## Anime
| Real job | Here | Card | State |
|---|---|---|---|
| プロデューサー, 制作デスク | main session | bossy/tracking, series | covered |
| 制作進行 (runner) | main session | bossy/tracking | thin |
| 設定制作 (design papers, research) | arty, rechy | rechy/fact-sheet | thin |
| 監督 / 演出 (director, episode director) | camy | camy/order | thin: one role for both; nobody checks each cut against the whole |
| シリーズ構成, 脚本 | scripty | scripty/anime-script | covered |
| 絵コンテ | camy, toony | toony/ekonte | covered |
| キャラクターデザイン, プロップ | arty, posty | arty/character-sheet | covered |
| レイアウト | toony | toony/layout | covered |
| 総作画監督 / 作画監督 (corrects faces to one hand) | fresh arty | arty/drawing-director | covered, not tried |
| 原画, 動画 | toony | toony/key-poses, timing, time-sheet | covered |
| 動画検査 | toony, look.py | toony/between-check | covered, not tried |
| 美術監督, 背景 | arty | arty/background-detail, place-sheet | covered |
| 色彩設計, 色指定, 仕上げ | inky, arty | arty/scene-colours, inky/colour | covered, not tried |
| 3DCG | none | none | nobody; block models would help places and camera |
| 撮影 (compositing) | toony, fxy | toony/satsuei | covered |
| 音響監督, 音響効果 | echoy, soundy | echoy/order, soundy/anime-sound | thin: cannot hear |
| Opening, ending | toony, tuney, cutty | tuney/openings | covered |

## Manga and webtoon
| Real job | Here | Card | State |
|---|---|---|---|
| Mangaka (name, story, acting) | panely, scripty | panely/order, name, acting | covered |
| 担当編集 | second scripty | scripty/story-editor, bossy/manga-editor | covered, not tried |
| Chief assistant (unity of finish) | inky, picky | inky/flow, panely/consistency | thin |
| Background assistant | arty | panely/backgrounds, arty/background-detail | covered |
| Finishing: blacks, tone, effect lines | inky | inky/blacks, tone, effect-lines | covered |
| Crowd (モブ) assistant | arty | none of its own | thin |
| Lettering, sound words | panely, posty | panely/bubbles, sound-words | covered |
| Proofreader (校閲) | picky | none | nobody: text errors, facts, numbers |
| Book and cover designer | posty | posty/manga-cover | covered |
| Print production | inky, manga.py | inky/print-and-screen | thin: no real proof print |
| Webtoon colour, scroll layout | panely, inky | panely/webtoon-scroll | covered |

## Music
| Real job | Here | Card | State |
|---|---|---|---|
| Executive producer, A&R (chooses songs and singer) | main session | tuney/order | nobody chooses among many by ear |
| Songwriter, topliner, lyricist | tuney, scripty | tuney/song-writing, indian-film-songs | covered |
| Composer for picture | tuney | tuney/themes, cue-in-and-out | covered |
| Arranger, orchestrator | tuney | tuney/song-production | thin: the model decides the parts |
| Music producer | tuney | tuney/song-production | thin: cannot hear |
| Vocal producer, singer | tuney, soundy | tuney/faults | nobody: choosing lines from several takes |
| Session players, recording, copyist | none | none | n/a |
| Editor (tuning, timing) | beats.py | tuney/size-and-sync | thin |
| Mix, mastering | soundy | soundy/mix-and-loudness | thin: numbers only |
| Cover, lyric video | posty, cutty | posty/order | covered |
| Rights, cue list, publishing | righty | righty/music | thin |

## Jobs only we have
| Job | Here | Card |
|---|---|---|
| Model and prompt work, queue | camy, toony, kitty | kitty/models, bossy/budget |
| Finding tells of generated work | picky | picky/blind-test, picky/ai-tells-film, bossy/tells |
| Kit repair and second reader | kitty, revy | kitty/repair, revy/order |
| AI labels, licences by region | righty | righty/labels, models, publish-map |
