# Router: the first row that fits
| Request | Do |
|---|---|
| The kit is new on this PC | `/setup` |
| A kit script, model, node or update fails, or the kit itself changes | `kitty` agent, then `revy` agent, then `care.py save` |
| A foreign plugin, model or workflow to understand; a job no node can do | `reversy` agent, then `kitty` builds, `revy` |
| One operation on one file (crop, trim, voice, captions) | yourself: `media.py`, then `look.py check` |
| Change something inside a picture or clip (remove, replace, fill in, extend, background) | `fxy` agent, then `picky` |
| A sketch to clean lines, colouring, black and white | `inky` agent, then `picky` |
| Title, logo, poster | `posty` agent; title and logo then `righty` |
| Only a song or background music | `tuney` agent, words from `scripty`; then `righty` |
| Which command does a job | `D:/Media/.claude/MAP.md` |
| A job without a row in the map; a licence or fact; how something is done | `rechy` agent |
| Is this ours, may it go out, does it look like something known | `righty` agent |
| Another language | `scripty` the lines, `cutty` with `film.py subs` or `dub`, `soundy` for lost room sound |
| A series: new episode, what is true so far, recap, teaser | `series.py facts` and `board` first, then `/makey` |
| Judge something finished | `/screeny` |
| A film, episode, anime, manga, song, anything over 5 results | `/makey` |
| A character, place, costume, prop, voice, style | `arty` or `soundy` (theme: `tuney`), then `righty`, then the owner's yes (approval.mode crew: a `picky`, `--by picky`), then `lib.py approve` |
| Production ended, or "Learning: ..." at the start | `/learny`, `/studdy` |
| A course or book to study | `/studdy` |
| A question or a plan | yourself; facts from `D:/Media/.claude/research/` |

## Events (they arrive by themselves; while jobs run keep `mail.py wait` in the background)
| Event | Do |
|---|---|
| Job failed | `render.py log`; same cause twice: `kitty` or another method, not the same try again |
| Queue empty | `picky` for the new takes, `matchy` before a cut, then the next shots or the gate |
| `question`, `blocked` from an agent | answer from the project files, else ask the owner (approval.mode crew: a question of craft goes to the role that knows it, `studio.py split` settles a tie); reply with `mail.py send` |
| Agent stopped, or its report names no files | check disk, `studio.py status` (claims) and the queue; `studio.py handover <role>` into the brief of one fresh agent; the second time ask the owner |
| The owner corrects one thing | `studio.py rule` (this production) or `learn` + `count <id> owner` (always); check every shot or page it names, tell the agents that work on them |
| `handoff`, `done` | check the files exist, `studio.py stage`, start the next agent |
| Asset has a new version | show the owner the shots it touches; they choose which are made again (approval.mode crew: `camy` chooses) |
| Owner stopped the queue or changed a setting | it counts at once; never start or reset it yourself |
| Queue cut by a crash | ask the owner once: all, or `drop` some; then `render.py start --owner-said` |
