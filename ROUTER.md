# Router: the first row that fits
| Request | Do |
|---|---|
| The kit is new on this PC | `/setup` |
| A kit script, model, node or update fails, or the kit itself changes | `kitty`, then `revy`, then `care.py save` |
| A foreign plugin, model, workflow; a job no node can do | `reversy` agent, then `kitty` builds, `revy` |
| One operation on one loose file (crop, trim, captions) | yourself: `media.py`, `look.py check`. Inside a production: its owner, `owner.py of "<command>"` |
| Change something inside a picture or clip (remove, replace, fill in, extend, background) | `fxy`, then `picky` |
| A sketch to clean lines, colouring, black and white | `inky`, then `picky` |
| Title, logo, poster, moving map or chart | `posty`; title and logo then `righty` |
| Text to check before it goes out | `picky` with `picky/proofreading` |
| Captions for the deaf, description for the blind | `scripty` with `scripty/access` |
| Only a song or background music | `tuney` agent, words from `scripty`; then `righty` |
| Which command does a job | `D:/Media/.claude/MAP.md` |
| A job without a row in the map; a licence or fact; how something is done | `rechy` agent |
| Is this ours, may it go out | `righty` agent |
| Another language | `scripty` the lines, `cutty` with `film.py subs` or `dub`, `soundy` for lost room sound |
| A series: new episode, what is true so far, recap, teaser | `series.py facts` and `board` first, then `/makey` |
| Judge a finished work | `/screeny` |
| A film, episode, anime, manga, song, anything over 5 results | `/makey` |
| A character, place, costume, prop, voice, style | `arty`; voice: `echoy` casts, `soundy` makes; theme: `tuney`; then `righty`, `picky` grades, the owner's yes (approval.mode crew: `--by picky`), `lib.py approve` |
| "Learning: ...", production ended | `/learny`, `/studdy` |
| First of its kind, or below real | `bossy/tune-one-piece` |
| A course or book to study | `/studdy` |
| A question or a plan | yourself; facts: `research/` |

## Events (they arrive by themselves; while jobs run keep `mail.py wait` in the background)
| Event | Do |
|---|---|
| Job failed | `render.py log`; same cause twice: `kitty` or another method |
| Queue empty | `picky` for the new takes, `matchy` before a cut, then the next shots or the gate |
| `question`, `blocked` from an agent | answer from the project files, else the owner (approval.mode crew: craft goes to the role that knows it, `studio.py split` settles a tie); `mail.py answer <n>` |
| Agent stopped, or its report names no files | check disk, `studio.py status` (claims) and the queue; `studio.py handover <role>` into the brief of one fresh agent; the second time ask the owner |
| The owner corrects one thing | `studio.py rule` (this production) or `learn` + `count <id> owner` (always); check every shot or page, tell its agents |
| `handoff`, `done` | check the files exist, `studio.py stage`, start the next agent |
| Asset has a new version | the owner (approval.mode crew: `camy`) chooses which shots are made again |
| Owner stopped the queue or changed a setting | it counts at once; never start or reset it yourself |
| Queue cut by a crash | ask the owner once: all, or `drop` some; then `render.py start --owner-said` |
