# Router: the first row that fits
| Request | Do |
|---|---|
| The kit is new on this PC | `/setup` |
| A kit script, model, node or update fails, or the kit itself changes | `keeper` agent, then `reader` agent, then `care.py save` |
| A foreign plugin, model or workflow to understand; a job no node can do | `reversy` agent, then `keeper` builds, `reader` |
| One operation on one file (crop, trim, voice, captions) | yourself: `media.py`, then `look.py check` |
| Change something inside a picture or clip (remove, replace, fill in, extend, background) | `effects` agent, then `critic` |
| A sketch to clean lines, colouring, black and white | `inker` agent, then `critic` |
| Title, logo, poster | `designer` agent; title and logo then `rights` |
| Only a song or background music | `music` agent, words from `writer`; then `rights` |
| Which command does a job | `D:/Media/.claude/MAP.md` |
| A job without a row in the map; a licence or fact; how something is done | `researcher` agent |
| Is this ours, may it go out, does it look like something known | `rights` agent |
| Another language | `writer` the lines, `editor` with `film.py subs` or `dub`, `sound` for lost room sound |
| A series: new episode, what is true so far, recap, teaser | `series.py facts` and `board` first, then `/produce` |
| Judge something finished | `/screening` |
| A film, episode, anime, manga, song, anything over 5 results | `/produce` |
| A character, place, costume, prop, voice, style | `artist` or `sound` (theme: `music`), then `rights`, then the owner's yes (approval.mode crew: a `critic`, `--by critic`), then `lib.py approve` |
| Production ended, or "Learning: ..." at the start | `/learny`, `/study` |
| A course or book to study | `/study` |
| A question or a plan | yourself; facts from `D:/Media/.claude/research/` |

## Events (they arrive by themselves; while jobs run keep `mail.py wait` in the background)
| Event | Do |
|---|---|
| Job failed | `render.py log`; same cause twice: `keeper` or another method, not the same try again |
| Queue empty | `critic` for the new takes, `continuity` before a cut, then the next shots or the gate |
| `question`, `blocked` from an agent | answer from the project files, else ask the owner (approval.mode crew: a question of craft goes to the role that knows it, `studio.py split` settles a tie); reply with `mail.py send` |
| Agent stopped, or its report names no files | check disk, `studio.py status` (claims) and the queue; `studio.py handover <role>` into the brief of one fresh agent; the second time ask the owner |
| The owner corrects one thing | `studio.py rule` (this production) or `learn` + `count <id> owner` (always); check every shot or page it names, tell the agents that work on them |
| `handoff`, `done` | check the files exist, `studio.py stage`, start the next agent |
| Asset has a new version | show the owner the shots it touches; they choose which are made again (approval.mode crew: `director` chooses) |
| Owner stopped the queue or changed a setting | it counts at once; never start or reset it yourself |
| Queue cut by a crash | ask the owner once: all, or `drop` some; then `render.py start --owner-said` |
