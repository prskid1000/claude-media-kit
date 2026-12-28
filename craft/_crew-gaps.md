# Crew gaps: real jobs against our 17 agents and the producer

State 28 December 2026. "Covered" = an agent does it and a card teaches it. "Thin" = somebody is named, but nobody does it well. "Nobody" = no one. "n/a" = no such work here, because nothing is filmed. Cards are in `work/craft/<role>/`; the names were compared with the folders of the other teams on that day.
Lists used: [Follows, 118 film jobs](https://stephenfollows.com/p/who-does-what-on-a-film-set-118-film), [Renlogi, anime credits (Japanese)](https://lenlogi.com/posts/anime-credits-roles-guide), [Tombo Studio, manga assistants (Japanese)](https://www.tttombo.com/chishiki-manga-asisutanto.html), [ASMAC, music jobs](https://asmac.org/about/what-we-do/) (all read at least in part), and the crew table in `research/review.md`.

## What nobody covers, most harmful first
1. **Someone who hears.** Voice director, dialogue editor, mixer, music producer and accent listener all need ears. Our agents measure sound and read numbers. The owner is the only listener. Proposal: a fixed listening sheet of three minutes for the owner at the rough cut; no agent may write "sounds good".
2. **Someone who sees motion.** Agents judge frames. Acting, weight and rhythm in motion are judged from pictures. Proposal: dense frame strips around each cut and gesture, and one human viewing of the joined scene before finals.
3. **Head of the scene (the "1st AD plus episode director").** Shots were given out singly. Nobody owned a scene from question to joined cut. Proposal: one `director` agent per scene, kept until the scene is joined (`director/flow`, `producer/flow`).
4. **Performance (casting, acting coach, voice direction).** Director, animator and sound each hold a third of it. Nobody decides one acting line for face, body and voice together. Proposal: the director writes one acting line per beat, which both picture and voice job receive.
5. **Story editor / manga editor (担当編集) beside the writer.** The critic refuses at the end; nobody asks questions in the middle. Proposal: a second `writer` agent as partner (`producer/manga-editor`, `critic/script-coverage`).
6. **Director of photography.** Light and lens are split between director, artist and effects; no one answers for the light of the whole scene. Proposal: a light plan per scene, written by the artist, signed by the director (`artist/light-plan`, `director/lens`).
7. **World research for the story, and a reader from the place.** The researcher was asked for models only. Proposal: a step in /produce before the script (`researcher/order`); a native reader for Bengali and Hindi: the owner or someone he names.
8. **Production runner (制作進行).** Producer does it by the way. Proposal: state table with "seen in the scene" (`producer/tracking`).
9. **Test audience and research on it.** Agents play viewers but feel no boredom. Real viewers: the owner's decision (`producer/test-screening`).
10. **Archivist with a second drive.** All work stands on one disk (`keeper/masters`).
11. **Trailer editor who did not cut the film**, and **publicity** (texts, timing, which viewers). Proposal: a fresh editor agent for the trailer (`reels/trailer-structure`).
12. **Colour as own job in anime (色彩設計) and grading.** A table of colours per light (day, evening, lamp) for each character does not exist as a file. Cards: `artist/colour-script`, `inker/colour`, `editor/colour-match`.
13. **Quality control of the finished file** by someone outside: whole length, phone and speakers, subtitles, loudness. Today a part of `look.py`; see `producer/lock`.
14. **Translation and access**: checked subtitles, captions with sounds, description for blind viewers. `film.py subs`, `dub` make files, nobody reviews the meaning. No card.
15. **Lawyer.** `rights` prepares, does not advise.

No new agent is needed for 1 to 15 [ours]: a new role adds another handover. Better a longer-lived director per scene, a second writer, and cards for the rest.

## Film and series
| Real job | Here | Card | State |
|---|---|---|---|
| Producer, line producer, post supervisor | main session | producer/order, budget, lock | covered |
| Showrunner | main session | producer/series, producer/brief | thin: tone was guarded by nobody |
| Production coordinator, AD (schedule) | main session, render.py | producer/peak-first, tracking | thin |
| 1st AD running the scene | director | director/order, producer/flow | nobody |
| Screenwriter, series writers' room | writer | writer/order, scene-turn, episode-two-minutes | covered |
| Script editor, reader | critic | critic/script-coverage | thin: only as judge |
| Director | director | director/order, scene-question | covered |
| Script supervisor | continuity | continuity/lined-script, state-sheet | covered |
| Storyboard, previs | director | director/coverage | covered |
| Director of photography, operator | director, artist | director/lens, camera-move, artist/light-plan | thin |
| Gaffer, grip, electric | none | artist/lighting | n/a as job, light is thin |
| Production designer, set decorator | designer, artist | designer/production-design, artist/place-sheet | covered |
| Props, food stylist, greens | artist, designer | designer/props-and-papers | thin for food and plants |
| Graphics in the scene | designer | designer/props-and-papers, type-readability | covered |
| Costume, ageing | designer, artist | designer/costume, ageing | covered |
| Hair and make-up | artist | artist/character-sheet, continuity/state-sheet | thin: no own card for skin, sweat, hair over time |
| Casting | director, artist, sound | director/performance, sound/voice-performance | nobody decides face and voice together |
| Acting coach | director | director/micro-acting, subtext | thin |
| Dialect coach | researcher, sound | researcher/language | nobody can hear |
| Choreographer, fight | director, animator | animator/key-poses, director/blocking | nobody: no card for dance or fights |
| Cultural, military, medical adviser | researcher | researcher/india, period | thin |
| Intimacy, stunts, safety, transport, catering | none | none | n/a; for sensitive scenes the owner decides |
| Location scout | researcher, artist | researcher/place | thin |
| Production sound | none | none | n/a |
| Data wrangler | scripts, keeper | keeper/naming | covered |
| VFX supervisor, compositor, effects | effects | effects/order, sit-in, invisible | covered |
| Editor | editor | editor/order, cut-point, rhythm | covered |
| Colourist | editor, effects | editor/colour-look, colour-match | thin |
| Titles | designer, editor | designer/film-titles | covered |
| Sound designer, foley, dialogue edit, mix | sound | sound/order, foley, dialogue-editing, mix-and-loudness | thin: cannot hear |
| Voice replacement (ADR), voice director | sound | sound/voice-performance | thin: cannot hear |
| Composer, music editor | music | music/spotting, size-and-sync, themes | thin: cannot hear |
| Music supervisor | rights, music | rights/music | thin: no cue list |
| Clearance | rights | rights/clearance-file | covered, no pack tool |
| Stills photographer | none | producer/release-pack | nobody collects stills during making |
| Poster, trailer, publicity | designer, editor, producer | designer/poster, reels/trailer-structure | thin |
| Test screening | critic | producer/test-screening, critic/blind-test | thin: no people |
| Quality control, delivery | look.py, sound | producer/lock | thin |
| Archivist | keeper | keeper/masters | nobody makes the second copy |

## Anime
| Real job | Here | Card | State |
|---|---|---|---|
| プロデューサー, 制作デスク | main session | producer/tracking, series | covered |
| 制作進行 (runner) | main session | producer/tracking | thin |
| 設定制作 (design papers, research) | artist, researcher | researcher/fact-sheet | thin |
| 監督 / 演出 (director, episode director) | director | director/order | thin: one role for both; nobody checks each cut against the whole |
| シリーズ構成, 脚本 | writer | writer/anime-script | covered |
| 絵コンテ | director, animator | animator/ekonte | covered |
| キャラクターデザイン, プロップ | artist, designer | artist/character-sheet | covered |
| レイアウト | animator | animator/layout | covered |
| 総作画監督 / 作画監督 (corrects faces to one hand) | critic, continuity | critic/anime-judge | nobody: faults are refused, not redrawn to the sheet |
| 原画, 動画 | animator | animator/key-poses, timing, time-sheet | covered |
| 動画検査 | look.py, critic | animator/faults | thin |
| 美術監督, 背景 | artist | artist/background-detail, place-sheet | covered |
| 色彩設計, 色指定, 仕上げ | inker, artist | inker/colour, artist/colour-script | thin: no colour table per light |
| 3DCG | none | none | nobody; block models would help places and camera |
| 撮影 (compositing) | animator, effects | animator/satsuei | covered |
| 音響監督, 音響効果 | sound | sound/anime-sound | thin: cannot hear |
| Opening, ending | animator, music, editor | music/openings | covered |

## Manga and webtoon
| Real job | Here | Card | State |
|---|---|---|---|
| Mangaka (name, story, acting) | mangaka, writer | mangaka/order, name, acting | covered |
| 担当編集 | producer or second writer | producer/manga-editor, critic/manga-editor | nobody sits in the middle |
| Chief assistant (unity of finish) | inker, critic | inker/flow, mangaka/consistency | thin |
| Background assistant | artist | mangaka/backgrounds, artist/background-detail | covered |
| Finishing: blacks, tone, effect lines | inker | inker/blacks, tone, effect-lines | covered |
| Crowd (モブ) assistant | artist | none of its own | thin |
| Lettering, sound words | mangaka, designer | mangaka/bubbles, sound-words | covered |
| Proofreader (校閲) | critic | none | nobody: text errors, facts, numbers |
| Book and cover designer | designer | designer/manga-cover | covered |
| Print production | inker, manga.py | inker/print-and-screen | thin: no real proof print |
| Webtoon colour, scroll layout | mangaka, inker | mangaka/webtoon-scroll | covered |

## Music
| Real job | Here | Card | State |
|---|---|---|---|
| Executive producer, A&R (chooses songs and singer) | main session | music/order | nobody chooses among many by ear |
| Songwriter, topliner, lyricist | music, writer | music/song-writing, indian-film-songs | covered |
| Composer for picture | music | music/themes, cue-in-and-out | covered |
| Arranger, orchestrator | music | music/song-production | thin: the model decides the parts |
| Music producer | music | music/song-production | thin: cannot hear |
| Vocal producer, singer | music, sound | music/faults | nobody: choosing lines from several takes |
| Session players, recording, copyist | none | none | n/a |
| Editor (tuning, timing) | beats.py | music/size-and-sync | thin |
| Mix, mastering | sound | sound/mix-and-loudness | thin: numbers only |
| Cover, lyric video | designer, editor | designer/order | covered |
| Rights, cue list, publishing | rights | rights/music | thin |

## Jobs only we have
| Job | Here | Card |
|---|---|---|
| Model and prompt work, queue | director, animator, keeper | keeper/models, producer/budget |
| Finding tells of generated work | critic | critic/blind-test, critic/ai-tells-film, producer/tells |
| Kit repair and second reader | keeper, reader | keeper/repair, reader/order |
| AI labels, licences by region | rights | rights/labels, models, publish-map |
