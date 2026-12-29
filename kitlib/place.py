"""place: where everything belongs: every kind of work with its name, folders and steps, and the folder and file name of every result.
Usage: python -X utf8 place.py kinds                       every kind of work: what it belongs to, how its folder is named
       python -X utf8 place.py kind <kind>                 one kind: its folders, its steps in order, what is given out at the end
       python -X utf8 place.py things                      every kind of file: folder, name, what for
       python -X utf8 place.py path <project>/<thing>/<item>     the next free path without suffix, for --out. The same words after --goes in media.py do it in one step
       python -X utf8 place.py flow <project>              every step of this work: done, open or left out, and who does it
       python -X utf8 place.py skip <project> <step> "<why it is not needed here>" --by <role>
       python -X utf8 place.py did <project> <step> "<what was found>" --by <role>     the note that proves a step
       python -X utf8 place.py check <project>             files that lie where nothing belongs, or are named wrong
Names: studio.py new builds both. The folder is for people: projects/Tide/Season 1/Episode 3 - Arrival/. The short name is for commands: tide-s01-e03. What is given out is named for people too: "Tide - Season 1 Episode 3 - Trailer.mp4". Files at work: <what>-v<n>, a new version never replaces an old one. A result of a trial: work/<kind>/.
media.py --goes again: the next version of the file it changes.
Files: reads projects/<name>/; writes "skipped" in project.json.
Exit codes: 0 ok, 1 refused or something in a wrong place, 2 usage.
Sections: L21-134 names · L135-268 files · L269-289 flows · L290-322 kinds · L323-419 types · L420-828 steps"""
import json, re, sys, time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib import INSIDE, No, PROJECTS, ROOMS, bench, load, locked, own as its, owned, save, code as short, crew_args   # noqa: E402

# ---- names: a work inside its series, album or campaign
UNITS = {"season": "s{:02d}", "volume": "v{:02d}", "week": "w{:02d}", "issue": "i{:03d}", "episode": "e{:02d}", "chapter": "c{:03d}", "track": "t{:02d}", "part": "p{:d}", "edition": "ed{:d}"}
TOPS = ("series", "album", "campaign", "collection")   # a work that holds others
slug = lambda t: re.sub(r"[^a-z0-9]+", "-", str(t).lower()).strip("-")


def name(kind, word, w, eps=""):
    """The folder's name: what it belongs to, then its numbers from large to small, then its own title where the number alone says too little. eps: how the series numbers its episodes."""
    top = next((w[k] for k in TOPS if w.get(k)), "") or w.get("cut_from", "")
    base, own = top or word, word if top and word != "-" else ""
    end = "-".join((eps if k == "episode" and eps else f).format(w[k]) for k, f in UNITS.items() if w.get(k))
    if end and own in (end, f"{top}-{end}") or own == top:
        own = ""
    if KINDS[kind].get("number") and end:   # an episode, a chapter: its title is inside, the number is enough
        own = ""
    if not top and end and base.endswith("-" + end):
        end = ""
    if own and own.startswith(top + "-"):
        own = own[len(top) + 1:]
    n = "-".join(x for x in (base, end, own) if x and x != "-")
    if not n:
        raise No("it needs a name")
    if n == top:
        raise No(f"it would have the name of {top}: give it a number (--{' --'.join(KINDS[kind].get('may', ()) or ('part',))}) or a word of its own")
    return n


SAYS = {"season": "Season", "volume": "Volume", "week": "Week", "issue": "Issue", "episode": "Episode", "chapter": "Chapter", "track": "Track", "part": "Part", "edition": "Edition"}
SHELVES = ("season", "volume", "week")   # these are folders of their own


def readable(t):
    """A title as the name of a file or folder: what Windows forbids or a command stumbles over is left out."""
    t = re.sub(r"\s*:\s+", " - ", str(t)).replace("'", "\u2019").replace("&", " and ")
    t = " ".join(re.sub(r"[\x00-\x1f<>\"*?#%$;,=`!^{}\[\]]", "", re.sub(r"[/\\|:]+", "-", t)).split())
    if len(t) > 60:
        t = t[:61].rsplit(" ", 1)[0]
    t = t.strip(" .-")
    return t + " (work)" if re.fullmatch(r"(?i)con|prn|aux|nul|(com|lpt)\d", t) else t


def title(word, w, n=""):
    """Its own title in words, "" where it has none."""
    if w.get("title"):
        return readable(w["title"])
    top = next((w[k] for k in TOPS if w.get(k)), "") or w.get("cut_from", "")
    nums = [f.format(w[k]) for k, f in UNITS.items() if w.get(k)]
    x = word if word != "-" else ""
    if top and x.startswith(top + "-"):
        x = x[len(top) + 1:]
    x = re.sub(r"(^|-)" + "-".join(nums) + "$", "", x) if nums else x
    return "" if x in (n, top) and top or x in nums else readable(" ".join(y[:1].upper() + y[1:] for y in x.split("-")))


def numbers(w, ks=tuple(UNITS)):
    return " ".join(f"{SAYS[k]} {w[k]}" for k in ks if w.get(k))


def home(n, word, w):
    """The folder of a new work, named for people: inside what it belongs to, seasons, volumes and weeks as folders, then number and title."""
    top = next((w[k] for k in TOPS if w.get(k)), "") or w.get("cut_from", "")
    own_, h = title(word, w, n), PROJECTS / top if top else PROJECTS
    shelves = [f"{SAYS[k]} {w[k]}" for k in SHELVES if w.get(k)] if top else []
    last = numbers(w, [k for k in UNITS if not top or k not in SHELVES])
    if shelves and not last and not own_:
        last = shelves.pop()
    x = " - ".join(y for y in ((last, own_) if top else (own_, last)) if y) or n
    if top and x.lower() in INSIDE:   # "Work" would be the work folder of the series
        x += " (title)"
    d = (h / "/".join([*shelves, x])) if top else type(h.parent)(h, x)
    while d.exists():
        d = d.with_name(f"{d.name} ({n})")
    return d


def says(p):
    """How people call this work: "Tide - Season 1 Episode 3 - Arrival"."""
    d = p if isinstance(p, dict) else load(PROJECTS / p / "project.json")
    top = next((d[k] for k in TOPS if d.get(k)), "") or d.get("cut_from", "")
    t, nums = title(d.get("word", d["name"]), d, d["name"]), numbers(d)
    if not top:
        return " - ".join(x for x in (t, nums) if x) or d["name"]
    f = PROJECTS / top / "project.json"
    return " - ".join(x for x in (says(load(f)) if f.is_file() and top != d["name"] else readable(top), nums, t) if x)


def given(p, name, taken=()):
    """The name under which a file of out/ is given out: tide-s01-e03-poster-2x3-v4.png -> "Tide - Season 1 Episode 3 - Poster 2x3.png". One that is taken: with its version."""
    stem, _, suf = name.rpartition(".")
    m = re.fullmatch(rf"(?:{re.escape(p)}(?![a-z0-9])-?)?(.*?)-?(?:(?<![a-z0-9])v(\d+))?(\.[a-z]{{2,3}}(?:-[a-z]+)?)?", stem, re.I)
    x = m[1].strip("-_. ")
    x = f"Page {int(x)}" if x.isdigit() else " ".join(x.replace("_", "-").split("-"))
    base = " - ".join(y for y in (says(p), readable(x[:1].upper() + x[1:])) if y)
    out, low = f"{base}{m[3] or ''}.{suf}", {t.lower() for t in taken}
    return f"{base} (version {m[2]}){m[3] or ''}.{suf}" if out.lower() in low and m[2] else out


def rename(p):
    """After a new title the folder follows, as long as nothing has been made: later the records of the makers would point to nothing. True: it has the new name."""
    d, h = load(PROJECTS / p / "project.json"), PROJECTS / p
    if any(f.name not in KEEPS for f in its(h)) or any(h in x.parents for x in PROJECTS.homes().values()):
        return False
    if any(x.startswith(str(h.resolve()).lower() + "\\") for x in promised()):   # a waiting job writes into the old folder
        return False
    to = home(p, d.get("word", p), d)
    if to.name == h.name or to.name == f"{h.name} ({p})":
        return True
    try:
        h.rename(to)
    except OSError:   # somebody has it open
        return False
    return True


# ---- files: every thing, its folder and name
# {p} the project, {i} the item (a shot, page, name), {n} the version
THINGS = {
    "note": ("notes/{i}.md", "research, breakdown, sound plan, texts for the people who work on it"),
    "design": ("design/{i}-v{n}", "a try for a character, costume, place, prop; the chosen one goes into the library with lib.py put"),
    "still": ("stills/{i}-v{n}", "the first picture of a shot; its last one: <shot>-end"),
    "take": ("takes/{i}-v{n}", "a shot that moves"),
    "panel": ("panels/{i}-v{n}", "one drawing of a page: <page>-<panel>"),
    "line": ("sound/{i}-v{n}", "a spoken line: the line's name; in another language <line>-<language>"),
    "effect": ("sound/fx-{i}-v{n}", "one sound: a door, a step"),
    "room": ("sound/room-{i}-v{n}", "how a place sounds when nobody speaks"),
    "music": ("sound/music-{i}-v{n}", "music for a scene, or a theme"),
    "radio": ("sound/radio-{i}-v{n}", "a scene that is only heard"),
    "stem": ("sound/stem-{i}-v{n}", "one part of a mix or song: voice, drums"),
    "mix": ("sound/mix-{i}-v{n}", "everything together, before the master"),
    "song": ("takes/{i}-v{n}", "a version of a song, a chapter read aloud, a recorded episode"),
    "score": ("scores/{i}-v{n}", "notes: abc, midi, a printed sheet"),
    "mask": ("parts/mask-{i}-v{n}", "white = this part; still or moving"),
    "cutout": ("parts/cutout-{i}-v{n}", "a person or thing without its background"),
    "guide": ("parts/guide-{i}-v{n}", "lines, pose, depth that a model follows"),
    "plate": ("parts/plate-{i}-v{n}", "a background, texture, sky"),
    "title": ("parts/title-{i}-v{n}", "a title, name card, bubble, map, counter as its own picture"),
    "look": ("parts/look-{i}-v{n}", "a colour table"),
    "footage": ("footage/{i}-v{n}", "filmed or recorded by the owner; never changed"),
    "cut": ("out/{p}-{i}-v{n}", "a cut for a place or length: 9x16, trailer, teaser, recap, reel, ad-6s, square"),
    "poster": ("out/{p}-poster-{i}-v{n}", "poster, by shape: 2x3, 27x40"),
    "picture": ("out/{p}-picture-{i}-v{n}", "a finished picture that is the work itself: of a set, a topical one, a retouched photo"),
    "cover": ("out/{p}-cover-{i}-v{n}", "cover, thumbnail: front, back, 16x9, 1x1"),
    "sub": ("out/{p}.{i}", "subtitles: the item is the language: hi, en"),
    "text": ("out/{p}-{i}.md", "handout, description, tagline, credits, show notes"),
    "master": ("out/{p}-{i}-master-v{n}", "the finished sound: song, album side, episode"),
    "book": ("out/{p}-{i}-v{n}", "a bound or cut book: print, scroll, a language"),
    "check": ("work/checks/{i}-v{n}", "boards, marked faults, sheets, measured pictures"),
    "trial": ("work/trials/{i}-v{n}", "a try of no shot"),
}
WAYS = {"again": "the next version of the file it changes, in the same folder: --goes again", "film": "its own place, written by the command: out/<project>-v<n>.mp4", "pages": "its own place, written by the command: out/<page>.png, out/<project>.pdf",
        "plan": "into the plan files of the production (shots/, pages/, lines/, edit.json)", "library": "library/<kind>s/<name>/ with lib.py put", "says": "no file: it prints the answer", "none": "not done here"}
KEEPS = ("project.json", "script.md", "edit.json", "book.json", "series.json", "facts.jsonl", "grades.jsonl", ".name")
PLACES = ROOMS - {"characters", "places", "props", "measure", "tools"}


def split(t):
    m = re.fullmatch(r"([a-z0-9][a-z0-9-]*)/([a-z]+)/([\w.-]+)", t)
    if not m or m[2] not in THINGS:
        raise No(f"{t}: <project>/<thing>/<item>, for instance tide-s01-e03/still/s04. Things: {' '.join(THINGS)}")
    if not (PROJECTS / m[1] / "project.json").is_file():
        raise No(f"no production {m[1]}")
    return m.groups()


def promised():
    """The files that waiting jobs and commands at work will still write, without suffix."""
    import render   # late
    f, now = render.Q / "names.json", time.time()
    try:
        return render.coming() | {k for k, t in load(f).items() if now - t < DAY} if f.is_file() else render.coming()
    except (OSError, ValueError, AttributeError):
        return render.coming()


def hold(f, on=True):
    """A command at work keeps the name of its result, so that no other one takes it; on=False: done, the file itself holds it now."""
    import render   # late
    n, k, now = render.Q / "names.json", str(Path(f).resolve()).lower(), time.time()
    with locked("names"):
        try:
            d = load(n) if n.is_file() else {}
        except ValueError:
            d = {}
        d = {x: t for x, t in d.items() if now - t < DAY and x != k}
        save(n, {**d, k: now} if on else d)
    return f


def choose(fn):
    """fn(taken) names a file: two that ask at the same moment get two names."""
    with locked("choose-name"):
        return hold(fn(promised()))


def free(folder, stem, taken=()):
    """The next number nobody has, whatever the ending; side files count too: a-v2.txt belongs to a-v2. taken: what others will write."""
    ns = [int(m[1]) for f in (folder.iterdir() if folder.is_dir() else ()) if (m := re.match(re.escape(stem) + r"-v(\d+)(?!\d)", f.name, re.I))]
    head = str((folder / stem).resolve()).lower() + "-v"
    ns += [int(t[len(head):]) for t in taken if t.startswith(head) and t[len(head):].isdigit()]
    return folder / f"{stem}-v{max(ns, default=0) + 1}"


def path(t, taken=()):
    """Where the next result of this kind goes, without suffix."""
    p, k, i = split(t)
    f = PROJECTS / p / THINGS[k][0].replace("{p}", p).replace("{i}", i)
    return free(f.parent, f.name[:-len("-v{n}")], taken) if f.name.endswith("-v{n}") else f


def again(src, taken=()):
    """The next version of a file, beside it. What is fixed stays: the library makes versions of its own, footage and what was given out are never touched."""
    f = Path(src).resolve()
    if not (x := owned(f)) or "/" not in x[1]:
        raise No(f"--goes again is for files in a production's folders, not {f.name}: --goes <project>/<thing>/<item>")
    if (d := x[1].split("/")[0]) in ("release", "footage"):
        raise No(f"{d}/ is never changed: --goes {short(x[0])}/<thing>/<item>")
    if re.fullmatch(re.escape(short(x[0])) + r"(-.+)?\.[a-z]{2,3}(-\w+)?", f.stem) and f.suffix in (".srt", ".vtt", ".ass"):
        raise No(f"{f.name}: subtitles keep one name, film.py subs writes them anew; a try of your own goes to --goes {short(x[0])}/trial/<item>")
    return free(f.parent, re.sub(r"-v\d+$", "", f.stem), taken)


def goes(a):
    """The words of a media.py command, with --out in place of --goes. The name is kept for it (hold) until its maker lets go."""
    a = [str(x) for x in a]
    if "--goes" not in a[:-1]:
        return a
    if "--out" in a:
        raise No("--goes or --out, not both")
    i = a.index("--goes")
    v, rest = a[i + 1], a[:i] + a[i + 2:]
    if v == "again":
        src = next((x for x in rest[2:] if Path(x).suffix and Path(x).is_file()), None)
        if not src:
            raise No("--goes again: which file does it change?")
        f = choose(lambda taken: again(src, taken))
    else:
        if not THINGS[split(v)[1]][0].endswith("-v{n}") and (old := next((x for x in path(v).parent.glob(path(v).name + "*") if x.is_file()), None)):
            raise No(f"{old.name} is there and has no versions: change it itself, or --out if it may go")
        f = choose(lambda taken: path(v, taken))
    f.parent.mkdir(parents=True, exist_ok=True)
    return [*rest, "--out", str(f)]


def trial(kind, verb, files):
    """The place of a result nobody named: work/<kind>/<file>-<verb>-v1, -v2 ..."""
    return choose(lambda taken: free(bench(kind, *files), f"{Path((files or [verb])[0]).stem}-{verb}" if files else verb, taken))


# ---- flows: the steps of each family in the order real productions keep them (about 230 works read on 29 Dec 2026; reasons: craft card bossy/flows)
def but(steps, **k):
    """The same steps with some of them replaced by one, by several or by none."""
    if lost := [x for x in k if x not in steps]:
        raise KeyError(f"no step {lost}")
    return tuple(y for x in steps for y in ((x,) if x not in k else (k[x],) if isinstance(k[x], str) else k[x]))


FINISH = ("lock", "dialogue", "rooms", "effects", "music", "grade", "mix", "captions", "whole", "deliver", "pack", "learn")   # nothing of this before the picture is locked
FILM = ("works", "outline", "script", "read", "trials", "breakdown", "cast", "shots", "board", "soundplan", "themes", "radio", "animatic", "orders", "pilot", "stills", "takes", "continuity", "assembly", "test", "pickups", *FINISH)
DRAWN = ("works", "outline", "script", "read", "breakdown", "cast", "colours", "shots", "board", "soundplan", "themes", "radio", "animatic", "orders", "pilot", "lines", "layouts", "stills", "takes", "continuity", "assembly", "retakes", "lips", *FINISH)
WORDLESS = but(DRAWN, script=(), outline=("outline", "script"), read=(), radio=(), lines=(), lips=(), dialogue=(), captions=())
SHORT = ("ideas", "script", "cast", "shots", "animatic", "orders", "stills", "takes", "continuity", "assembly", "lock", "effects", "music", "mix", "captions", "whole", "deliver", "pack", "learn")
MANGA = ("works", "outline", "script", "breakdown", "cast", "names", "names_pass", "colours", "orders", "sample", "cover", "panels", "pages", "proof", "book", "whole", "pack", "learn")
SERIES = ("works", "season", "beats", "bible", "format", "canon", "cast", "standing", "theme", "scripts_all", "first_part", "parts_done", "whole_season", "pack", "learn")
SERIAL = but(SERIES, scripts_all=("blocks", "stock"))
SONG = ("works", "brief", "words", "sketches", "songs", "voice", "mix", "master", "versions", "whole", "pack", "learn")
PLAY = ("works", "outline", "script", "voices", "read", "record", "assembled", "rooms", "effects", "music", "mix", "master", "chapters", "whole", "pack", "learn")
CLIP = ("song_in", "songmap", "script", "cast", "shots", "orders", "pilot", "stills", "animatic", "takes", "continuity", "assembly", "lock", "grade", "captions", "whole", "deliver", "pack", "learn")
FACE = ("poster-2x3", "cover-16x9")

# ---- kinds: every kind of work we make
# base: how the scripts treat it. needs, may: what it belongs to. number: the number alone is its name. steps: names of STEPS. pack: files given out, <thing>-<item>
KINDS = {
    "film": {"say": "a film, short or long, any look", "base": "film", "may": ("part", "edition"), "steps": FILM, "pack": (*FACE, "cut-trailer", "cut-reel", "cut-ad", "cut-square", "text-handout", "text-description", "text-tagline")},
    "documentary": {"say": "real facts, told or shown", "base": "film", "may": ("part", "edition"), "steps": but(FILM, works=("works", "facts", "log"), trials=(), lock=("lock", "facts_again", "narrator")), "pack": (*FACE, "cut-trailer", "text-sources", "text-description")},
    "anime": {"say": "a drawn film that stands alone", "base": "anime", "may": ("part", "edition"), "steps": DRAWN, "pack": (*FACE, "cut-trailer", "cut-reel", "text-description")},
    "series": {"say": "holds episodes, seasons, reels or the volumes of a manga", "base": "series", "may": ("edition",), "steps": SERIES, "pack": (*FACE, "cut-trailer", "text-description")},
    "episode": {"say": "one episode of a series, filmed or drawn: its steps follow the kind of its series", "base": "episode", "needs": ("series", "episode"), "may": ("season", "week", "part", "edition"), "number": True, "steps": but(FILM, works="so_far", trials=(), themes=(), pilot=(), pickups=("pickups", "recap")), "pack": ("cover-16x9", "cut-teaser", "text-description")},
    "short": {"say": "a reel or short, upright", "base": "short", "may": ("series", "campaign", "season", "week", "episode", "part"), "steps": SHORT, "pack": ("cover-9x16", "text-description")},
    "ad": {"say": "an advert, in several lengths and shapes", "base": "film", "may": ("campaign", "week", "part"), "steps": ("brief", *but(SHORT, ideas=("ideas", "claims"), animatic=("music", "animatic"), lock=("lock", "grade"), music=())), "pack": ("cut-6s", "cut-15s", "cut-30s", "cut-9x16", "cut-1x1", "text-description")},
    "trailer": {"say": "a trailer or teaser made as a work of its own", "base": "film", "needs": ("cut_from",), "may": ("part",), "steps": ("brief", "found", "music", "radio", "tries", "test", "cards", "assembly", "lock", "mix", "captions", "whole", "deliver", "pack", "learn"), "pack": ("cover-16x9", "cut-9x16")},
    "music-video": {"say": "pictures for a finished song", "base": "film", "may": ("album", "track", "edition"), "steps": CLIP, "pack": ("cover-16x9", "cut-reel", "text-description")},
    "lyric-video": {"say": "the words of a song in time", "base": "film", "may": ("album", "track"), "steps": ("song_in", "songmap", "directions", "tries", "assembly", "whole", "deliver", "pack", "learn"), "pack": ("cover-16x9",)},
    "motion": {"say": "moving titles, charts, maps, loops", "base": "film", "may": ("campaign", "week", "part"), "steps": ("brief", "directions", "frames", "music", "assembly", "whole", "deliver", "learn"), "pack": ()},
    "edit": {"say": "cut from the owner's own footage: event, travel, talk", "base": "film", "may": ("series", "season", "episode", "week", "part", "edition"), "steps": ("brief", "footage", "log", "story", "music", "assembly", "lock", "dialogue", "grade", "mix", "captions", "whole", "deliver", "pack", "learn"), "pack": ("cover-16x9",)},
    "manga": {"say": "a chapter of a manga, or one that stands alone", "base": "manga", "may": ("series", "volume", "chapter", "edition"), "number": True, "steps": but(MANGA, colours=()), "pack": ("cover-front", "poster-2x3", "text-description")},
    "webtoon": {"say": "an episode read by scrolling, in colour", "base": "manga", "may": ("series", "season", "week", "episode"), "number": True, "steps": but(MANGA, book="scroll"), "pack": ("cover-1x1", "text-description")},
    "strip": {"say": "a short comic of a few panels, daily or weekly", "base": "manga", "may": ("series", "volume", "week", "issue"), "number": True, "steps": ("ideas", "script", "cast", "names", "names_pass", "orders", "panels", "pages", "proof", "whole", "learn"), "pack": ()},
    "comic": {"say": "a comic issue, read left to right", "base": "manga", "may": ("series", "volume", "issue", "edition"), "number": True, "steps": MANGA, "pack": ("cover-front", "text-description")},
    "picture-book": {"say": "an illustrated book for children or adults", "base": "manga", "may": ("series", "volume", "edition"), "steps": but(MANGA, outline=(), breakdown=()), "pack": ("cover-front", "cover-back", "text-description")},
    "album": {"say": "holds songs in an order", "base": "series", "may": ("volume", "edition"), "steps": ("works", "order", "parts_done", "joins", "whole", "pack", "learn"), "pack": ("cover-1x1", "text-notes")},
    "song": {"say": "one song", "base": "song", "may": ("album", "track", "edition"), "steps": SONG, "pack": ("cover-1x1", "text-description")},
    "score": {"say": "the music of a film or game, cue by cue", "base": "song", "may": ("album", "track", "cut_from", "edition"), "steps": ("brief", "sketches", "cues", "songs", "stems", "mix", "master", "whole", "pack", "learn"), "pack": ("cover-1x1",)},
    "podcast": {"say": "one episode of a told story", "base": "song", "may": ("series", "season", "episode", "week", "part"), "number": True, "steps": ("works", "facts", "script", "voices", "read", "record", "assembled", "music", "mix", "master", "chapters", "transcript", "whole", "pack", "learn"), "pack": ("cover-1x1", "text-notes")},
    "audiobook": {"say": "a book read aloud, chapter by chapter", "base": "song", "may": ("series", "volume", "chapter", "part", "edition"), "number": True, "steps": ("text_rights", "prepare", "voices", "first_minutes", "record", "proof", "master", "chapters", "whole", "pack", "learn"), "pack": ("cover-1x1",)},
    "radio-play": {"say": "a play that is only heard", "base": "song", "may": ("series", "season", "episode", "part"), "number": True, "steps": PLAY, "pack": ("cover-1x1", "text-description")},
    "sounds": {"say": "a pack of effects, rooms or voices", "base": "other", "may": ("collection", "volume", "part"), "steps": ("brief", "list", "effects", "contents", "whole", "pack", "learn"), "pack": ("cover-1x1", "text-description")},
    "pictures": {"say": "pictures of any sort; better one of poster, illustration-set, retouch", "base": "other", "may": ("campaign", "collection", "volume", "week", "part"), "steps": ("brief", "sketches_drawn", "finished", "whole", "learn"), "pack": ()},
    "campaign": {"say": "holds adverts, reels, posters, week by week", "base": "series", "may": ("edition",), "steps": ("brief", "one_idea", "calendar", "cast", "lead", "parts_done", "learn"), "pack": ()},
    "collection": {"say": "holds pictures, sounds or works that belong together", "base": "series", "may": ("volume", "edition"), "steps": ("brief", "parts_done", "whole", "learn"), "pack": ()},
    "other": {"say": "anything without a row here", "base": "other", "may": ("series", "campaign", "collection", *UNITS), "steps": ("brief", "finished", "whole", "learn"), "pack": ()},
}

# ---- types: the finer kinds, each like one of the above with its own length, number of parts and look
# like, say, runs (one part), holds (parts of a season), eps (how a part is numbered), look, steps where they differ
TYPES = {
    "feature-film": ("film", "a long film for the cinema or home", "80 to 150 min, Indian epics up to 190", "", "", "real"),
    "short-film": ("film", "a story in one sitting, for festivals", "10 to 25 min, at most 40 with credits", "", "", "real"),
    "silent-film": ("film", "no spoken word: faces, movement, music, title cards", "3 to 90 min", "", "", "real", but(FILM, read=(), radio=(), assembly=("assembly", "cards"), dialogue=())),
    "musical": ("film", "the people sing what they cannot say", "20 to 160 min, 5 to 10 songs", "", "", "real", but(FILM, script=("script", "numbers", "dance"))),
    "song-film": ("film", "a story film with some songs and dances, as Indian films have", "90 to 180 min, 4 to 7 songs", "", "", "real", but(FILM, script=("script", "numbers", "dance"))),
    "experimental-film": ("film", "an idea or a feeling instead of a plot", "1 to 90 min", "", "", "any", but(FILM, outline="rule", script=(), read=(), cast=(), radio=(), breakdown=(), dialogue=())),
    "concert-film": ("film", "a performance from several cameras", "20 to 120 min", "", "", "real", ("brief", "order", "song_in", "songmap", "cast", "shots", "orders", "pilot", "stills", "takes", "continuity", "assembly", "lock", "grade", "captions", "whole", "deliver", "pack", "learn")),
    "photo-film": ("film", "still pictures, a voice and sound", "3 to 30 min", "", "", "real", but(FILM, trials=(), pilot=(), takes=())),
    "documentary-film": ("documentary", "a long one", "40 to 100 min", "", "", "real"),
    "documentary-short": ("documentary", "a short one", "up to 40 min", "", "", "real"),
    "teaser": ("trailer", "a mood and one question, hardly any plot", "30 to 90 s", "", "", "as its film"),
    "tv-series": ("series", "a story in seasons", "40 to 55 min", "8 to 13", "", "real"),
    "web-series": ("series", "made for the net", "5 to 20 min, as long as the story needs", "5 to 10", "", "real"),
    "mini-series": ("series", "one story, told to its end", "40 to 70 min", "3 to 10", "", "real"),
    "daily-serial": ("series", "a serial on every weekday, numbered straight through, no seasons; every part ends on a question", "20 to 22 min, in Japan 15", "5 or 6 a week", "e{:04d}", "real", SERIAL),
    "telenovela": ("series", "a serial with a planned end", "30 to 60 min", "about 150, 5 or 6 a week", "e{:03d}", "real", SERIAL),
    "sitcom": ("series", "the same people and rooms, a new trouble every time", "20 to 25 min", "10 to 22", "", "real"),
    "anthology": ("series", "a new story and new people every time, one mood", "20 to 90 min", "3 to 10", "", "real"),
    "micro-drama": ("series", "upright, for the phone, a turn every minute, the big one around part 10", "1 to 2 min", "30 to 100", "e{:03d}", "real", SERIAL),
    "reel-series": ("series", "upright reels with one host, place or idea", "15 to 90 s", "1 to 5 a week", "e{:03d}", "any", ("works", "format", "cast", "standing", "blocks", "stock", "first_part", "parts_done", "learn")),
    "docu-series": ("series", "one real subject in parts", "30 to 60 min", "3 to 10", "", "real", but(SERIES, season=("facts", "season"), canon=())),
    "talk-series": ("series", "talks with guests, one form every time", "15 to 60 min", "10 to 25", "", "real", ("works", "format", "cast", "standing", "theme", "first_part", "parts_done", "pack", "learn")),
    "podcast-series": ("series", "talks or stories to hear", "15 to 65 min", "6 to 13", "", "none", ("works", "season", "format", "cast", "theme", "first_part", "parts_done", "whole_season", "pack", "learn")),
    "radio-serial": ("series", "a play in parts, only heard", "13 to 50 min", "6 to 12, daily ones 6 a week", "", "none", but(SERIES, standing=())),
    "anime-series": ("series", "drawn, with opening and ending of 90 s each as works of their own", "24 min, 21 of them story", "11 to 13 a quarter, 24 to 26 for two", "", "anime", but(SERIES, theme=("colours", "theme", "opening"))),
    "anime-weekly": ("series", "drawn, runs on for years, two or three stories in one part", "24 min", "one a week", "e{:04d}", "anime", but(SERIAL, theme=("colours", "theme", "opening"))),
    "anime-mini": ("series", "drawn, a few minutes each", "3 to 8 min", "13", "", "anime"),
    "anime-film": ("anime", "a drawn film for the cinema", "80 to 130 min; 45 to 155 exist", "", "", "anime"),
    "anime-short": ("anime", "one drawn idea", "2 to 30 min", "", "", "anime"),
    "anime-opening": ("music-video", "opening or ending of a series: a song, the people, a promise", "90 s; of a film up to 150 s", "", "", "anime"),
    "ova": ("series", "drawn, outside television, alone or beside a series", "25 to 90 min", "1 to 10", "", "anime"),
    "cartoon-series": ("series", "drawn in clean flat shapes; two stories in one part are e01 with --part 1 and 2", "5, 7, 11 or 2 x 11 min", "10 to 52", "", "flat 2D", but(SERIES, theme=("colours", "theme"))),
    "adult-cartoon": ("series", "drawn, for grown-ups, led by the script", "22 min", "10 to 22", "", "flat 2D", but(SERIES, theme=("colours", "theme"))),
    "wordless-cartoon": ("series", "drawn, told by movement and sounds alone", "6 or 7 min", "15 to 40", "", "any drawn", but(SERIES, theme=("colours", "theme"))),
    "cartoon-film": ("anime", "a long cartoon", "65 to 100 min", "", "", "flat 2D"),
    "cartoon-short": ("anime", "one joke or one feeling, often without words", "3 to 8 min", "", "", "flat 2D", WORDLESS),
    "cutout-cartoon": ("anime", "flat figures with joints, moved part by part (video puppet)", "2 to 65 min", "", "", "paper cut-out", but(DRAWN, colours=("colours", "figures"))),
    "3d-cartoon": ("anime", "round modelled figures, soft light", "5 to 100 min", "", "", "3D cartoon"),
    "stop-motion": ("anime", "clay or puppets, twelve pictures a second", "2 to 90 min; in a series 7", "", "", "clay, puppets", but(DRAWN, colours=("colours", "figures"))),
    "kids-song": ("anime", "a rhyme for small children: big shapes, a line that comes back; the song comes first", "1.5 to 4 min", "", "", "flat 2D or 3D", ("brief", "words", "child_check", "song_in", "songmap", "cast", "colours", "shots", "board", "animatic", "orders", "stills", "takes", "continuity", "assembly", "retakes", "lock", "effects", "mix", "captions", "whole", "deliver", "pack", "learn")),
    "learning-cartoon": ("series", "teaches one thing in each part", "3 to 11 min", "15 to 40", "", "flat 2D or 3D", but(SERIES, season=("goal", "season"), theme=("colours", "theme"))),
    "motion-comic": ("anime", "comic or manga pages that move a little, with voices", "3 to 30 min", "", "", "drawn", ("brief", "script", "voices", "lines", "cutouts", "animatic", "orders", "takes", "assembly", "lock", "rooms", "effects", "music", "mix", "captions", "whole", "deliver", "pack", "learn")),
    "manga-series": ("series", "chapters gathered in volumes, counted straight through", "18 to 45 pages, weekly about 20", "8 to 11 chapters a volume", "", "black and white", but(SERIES, scripts_all="stock", standing=(), theme=(), whole_season=(), format=())),
    "webtoon-series": ("series", "weekly, scrolled, in colour", "about 70 pictures", "30 to 100", "e{:03d}", "colour", but(SERIES, scripts_all="stock", theme=(), whole_season=(), format=())),
    "comic-series": ("series", "issues gathered in volumes, read left to right", "20 to 32 pages", "5 or 6 issues a volume; a limited one ends, 4 to 12", "", "colour", but(SERIES, scripts_all="stock", theme=(), whole_season=(), format=())),
    "one-shot": ("manga", "a manga that is complete in one go", "16 to 60 pages, on the web up to 140", "", "", "black and white"),
    "educational-manga": ("manga", "explains one subject through a story", "30 to 200 pages", "", "", "any", but(MANGA, works=("works", "facts"), proof=("proof", "facts_again"))),
    "yonkoma": ("strip", "four panels: opening, going on, turn, end", "2 strips a page, 4 to 8 pages", "8 to 16 strips a chapter", "", "black and white"),
    "newspaper-strip": ("strip", "one joke in a row", "3 or 4 panels", "one a day, a wide one in colour on Sunday", "", "ink, Sunday colour"),
    "single-panel": ("strip", "one picture and one line", "1 panel", "", "", "ink"),
    "graphic-novel": ("comic", "one long story as a book", "80 to 300 pages", "", "", "colour or ink"),
    "european-album": ("comic", "a large hard book, clean line, many panels a page; hooks at the page turn", "46 to 62 pages", "", "", "clear line, flat colour"),
    "photo-comic": ("comic", "panels from photo-like pictures, several tries each", "24 pages, 5 panels each", "", "", "real"),
    "wordless-comic": ("comic", "told without a word", "8 to 130 pages", "", "", "any"),
    "childrens-book": ("picture-book", "read aloud to a child, one medium throughout", "32 pages, sometimes 40", "", "", "any"),
    "illustrated-novel": ("picture-book", "a finished novel with pictures ordered from its text", "200 to 300 pages; cover, 2 or 3 colour pictures, 5 to 10 in black and white", "", "", "anime or drawn", ("works", "script", "picture_list", "cast", "cover", "sketches_drawn", "finished", "pages", "proof", "book", "whole", "pack", "learn")),
    "art-book": ("picture-book", "the best pictures of a work with short notes", "40 to 200 pages, a number that divides by four", "", "", "any", ("brief", "select", "names", "gaps", "cover", "pages", "proof", "book", "whole", "pack", "learn")),
    "single": ("album", "one song and its versions", "2.5 to 5 min", "1 to 3 songs", "", "none"),
    "ep": ("album", "a small record", "3 to 5 min a song", "3 to 6 songs", "", "none"),
    "long-album": ("album", "a whole record", "35 to 50 min", "8 to 14 songs; an Indian film album 5 to 7", "", "none"),
    "soundtrack": ("album", "the music of a film or series; Indian films: songs and score apart, the songs first", "1 to 5 min a piece", "10 to 50 pieces", "", "none"),
    "devotional": ("music-video", "a prayer or hymn with calm pictures", "3 to 12 min", "", "", "real or drawn"),
    "talk-podcast": ("podcast", "a talk after a plan of questions, cut afterwards", "30 to 60 min", "", "", "none", ("brief", "questions", "voices", "record", "assembled", "music", "mix", "master", "chapters", "transcript", "whole", "pack", "learn")),
    "explainer": ("motion", "explains one thing with drawings and a voice", "30 to 180 s, on the net up to 15 min", "", "", "flat 2D", ("brief", "facts", "script", "directions", "voices", "record", "sketches_drawn", "frames", "animatic", "assembly", "lock", "effects", "music", "mix", "facts_again", "captions", "whole", "deliver", "pack", "learn")),
    "title-sequence": ("motion", "the opening titles of a work", "20 to 90 s", "", "", "any"),
    "web-video": ("film", "one long video for the net: title and thumbnail come first", "8 to 30 min", "", "", "any", ("promise", "facts", "script", "risks", "cast", "record", "radio", "shots", "orders", "stills", "takes", "assembly", "test", "lock", "music", "grade", "mix", "facts_again", "captions", "whole", "deliver", "pack", "learn")),
    "vlog": ("edit", "own days, told by the one who lived them", "5 to 15 min", "", "", "own footage"),
    "event-film": ("edit", "a wedding, a festival: a long film, a highlight, a reel", "highlight 4 to 8 min", "", "", "own footage"),
    "topical": ("pictures", "a picture and a line about today, out the same day", "1 picture", "several a week", "", "one steady style", ("ideas", "finished", "whole", "learn")),
    "poster": ("pictures", "one picture that promises the work", "1 picture in several shapes", "", "", "any", ("brief", "lines_written", "sketches_drawn", "colours", "finished", "whole", "learn")),
    "illustration-set": ("pictures", "pictures of one world by one guide", "5 to 300 pictures", "", "", "one guide", ("brief", "guide", "picture_list", "sketches_drawn", "finished", "together", "whole", "learn")),
    "retouch": ("pictures", "the owner's photos made better, the originals untouched", "", "", "", "as it is", ("brief", "footage", "limits", "finished", "compare", "whole", "learn")),
}
UPRIGHT = ("micro-drama", "reel-series", "short")
for t, (like, say, runs, holds, eps, look, *own) in TYPES.items():
    KINDS[t] = {**KINDS[like], "like": like, "say": say, "runs": runs, "holds": holds, "eps": eps, "look": look, **({"steps": own[0]} if own else {})}
KINDS["anime-opening"]["may"] = ("series", *KINDS["anime-opening"]["may"])
KINDS["explainer"]["pack"] = KINDS["web-video"]["pack"] = ("cover-16x9", "text-description", "text-sources")

EPISODE = but(DRAWN, works="so_far", themes=(), pilot=(), colours=(), lips=("lips", "recap"))
EPISODES = {   # the steps of one episode, by the kind of its series; without a row: KINDS["episode"]
    **dict.fromkeys(("anime-series", "anime-weekly", "anime-mini", "ova", "cartoon-series", "adult-cartoon"), EPISODE),
    "learning-cartoon": but(EPISODE, outline=("goal", "outline"), read=("read", "child_check")),
    "wordless-cartoon": but(WORDLESS, works="so_far", themes=(), pilot=(), colours=()),
    "sitcom": but(KINDS["episode"]["steps"], read=("read", "jokes"), recap=()),
    "anthology": FILM,
    "docu-series": but(KINDS["documentary"]["steps"], works="so_far", themes=(), pilot=()),
    "micro-drama": but(SHORT, ideas=("so_far", "outline"), lock=("lock", "part_check")),
    "reel-series": SHORT,
    "talk-series": ("brief", "questions", "cast", "record", "shots", "orders", "stills", "takes", "assembly", "lock", "grade", "mix", "captions", "whole", "deliver", "pack", "learn"),
}
DRAWN_LOOK = ("anime-series", "anime-weekly", "anime-mini", "ova", "cartoon-series", "adult-cartoon", "wordless-cartoon", "learning-cartoon")


# ---- steps: what each step is, who does it, which files show it
OUT = r"out/(?!.*(animatic|board|assembly|rough))[^/]*"
SOUND = r"\.(flac|wav)"
# name: (what, who, a pattern of files or a word of done())
STEPS = {
    # before: idea, words, plan
    "brief": ("what it must do, for whom, lengths and shapes, what must not be in it", "bossy", r"notes/brief\.md"),
    "ideas": ("eight or more, one line and one rough picture each; somebody else chooses", "scripty, bossy", r"notes/ideas\.md"),
    "one_idea": ("the one sentence and the one picture that carry all pieces", "scripty, posty", r"notes/idea\.md"),
    "promise": ("title and three thumbnails before the script: would you click, and does it keep its word", "posty, arty, scripty", r"(design|out)/.*(thumb|cover).*"),
    "works": ("three similar works, how ours differs, rights of the idea", "rechy, righty", r"notes/works\.md"),
    "so_far": ("the last parts read again: what is known, what is open, what is new here", "matchy, scripty", r"notes/so-far\.md"),
    "facts": ("every claim with its source, seen by somebody else than the writer", "rechy", r"notes/facts\.md"),
    "facts_again": ("the same check on the finished words and pictures; what was made up is said to be so", "rechy, righty", r"notes/facts-again\.md"),
    "claims": ("each promise of the advert with its proof", "righty, rechy", r"notes/claims\.md"),
    "goal": ("one sentence: what the child can do afterwards", "rechy, scripty", r"notes/goal\.md"),
    "rule": ("instead of a plot: one means, one question, what is forbidden", "camy, scripty", r"notes/rule\.md"),
    "log": ("all given footage or archive heard, seen, timed, chosen; none given: skip it", "cutty, rechy", r"notes/log\.md"),
    "story": ("theme, opening, end, and the sentences and moments that carry it", "cutty, scripty", r"notes/story\.md"),
    "outline": ("one or two lines for each scene, the last picture named; passed before a line is written", "scripty, picky", r"notes/outline\.md"),
    "script": ("written, read cold by a stranger", "scripty", "grade script"),
    "questions": ("the plan of the talk: questions, order, what must be told", "scripty", r"notes/questions\.md|script\.md"),
    "read": ("the whole script heard in rough voices, what drags is written anew, heard again", "soundy, scripty, picky", r"sound/read-.*"),
    "jokes": ("every joke marked, the weak ones written anew, two readings of the best", "scripty, picky", r"notes/jokes\.md"),
    "child_check": ("age, fear, nothing dangerous to copy", "rechy, picky", r"notes/child-check\.md"),
    "words": ("the words or, without words, the brief of the music; in another language written anew, not translated", "scripty, tuney", r"script\.md|notes/lyrics.*\.md|scores/.*"),
    "numbers": ("each song: why here, three tunes, one chosen, a guide track with its beats", "tuney, scripty", r"sound/music-.*"),
    "dance": ("the movement tried as simple figures to the guide track, counted in bars", "camy", r"parts/guide-.*|takes/dance.*"),
    "trials": ("the three hardest shots tried; the script then fits what we can do", "camy, fxy, scripty", r"notes/trials\.md"),
    "risks": ("what could spoil it, each with a trial and a second way", "bossy", r"notes/risks\.md"),
    "breakdown": ("everything the script needs, scene by scene; what can be made together", "bossy", r"notes/breakdown\.md"),
    "found": ("the best lines and, watched without sound, the best pictures of the film, with times; what may not be shown", "cutty", r"notes/found\.md"),
    "cast": ("people, places, props, voices: chosen, cleared, locked in the library, pinned; in an episode only what is new", "camy, arty, echoy, soundy, righty", "assets"),
    "voices": ("who speaks: one saved sample for each, chosen, cleared, locked, pinned", "echoy, soundy", "assets"),
    "colours": ("the colours of each place and mood, all scenes or pages side by side as small blocks", "arty, inky, cutty", r"design/colours.*|parts/look-.*"),
    "figures": ("the figures in parts: joints, hands, mouths, one test walk", "arty, toony", r"design/.*(puppet|figure).*"),
    # a series as a whole
    "season": ("what each part tells, the threads between them, the end", "scripty", r"notes/season\.md"),
    "beats": ("every part as a row of beats, endings first, read cold in one go", "scripty, picky", r"notes/beats.*\.md"),
    "bible": ("the world, its rules, how camera and sound behave: series.py new, manner", "scripty, camy", r"series\.json"),
    "format": ("what is the same every time and what is free", "scripty, camy", r"notes/format\.md"),
    "canon": ("birthdays, ties, wounds, secrets, who knows what since when; grows with each part", "matchy", r"notes/canon\.md"),
    "standing": ("places and light that come back, made once from every side they need", "arty, bossy", r"notes/by-place\.md"),
    "theme": ("the music that belongs to it", "tuney", r"sound/music-.*"),
    "opening": ("opening and ending as works of their own: studio.py new anime-opening .. --series", "toony, cutty", "child anime-opening"),
    "scripts_all": ("all scripts of the season, then a second round from the first part with the end known", "scripty, picky", r"notes/scripts-read\.md"),
    "blocks": ("the parts of one week, or ten short ones, planned, written and made together", "scripty, bossy", r"notes/(week|block).*\.md"),
    "stock": ("nothing goes out before so many finished parts lie ready; dates", "bossy", r"notes/calendar\.md"),
    "first_part": ("one part finished and judged before the others begin; what changes", "bossy, picky", r"notes/first-part\.md"),
    "calendar": ("which piece appears in which week, with free places", "bossy", r"notes/calendar\.md"),
    "lead": ("the piece the others grow from, passed; its pictures in the library", "bossy", r"notes/lead\.md"),
    "parts_done": ("every work it holds is finished", "bossy", "parts"),
    "whole_season": ("all parts seen in a row: repeats, threads left lying, loudness, colour", "picky, matchy, cutty", r"notes/season-watch\.md"),
    # shots
    "shots": ("every shot planned, with its questions", "camy", r"shots/[^/]+\.json"),
    "board": ("a drawing for every shot, seen in a row: film.py board", "arty, camy", r"out/.*board.*|out/board/.*"),
    "soundplan": ("what is heard in each scene and why", "echoy", r"notes/sound\.md"),
    "themes": ("own music from the script on, for the animatic; the cues come after the lock", "tuney, echoy", r"sound/music-.*"),
    "radio": ("each scene as sound alone, with stand-in voices", "soundy, echoy", r"sound/radio-.*"),
    "animatic": ("the whole work before its takes; a stranger tells it back, it is mended, then frozen", "cutty, picky", r"out/.*animatic.*\.mp4"),
    "pilot": ("one finished shot with people who talk: look, way and sound proved", "camy, soundy, cutty", "grade pilot"),
    "lines": ("the final voices, after the animatic is frozen: the lips follow them", "echoy, soundy", rf"sound/(?!fx-|room-|music-|radio-|mix-|read-|stem-).*{SOUND}"),
    "layouts": ("frame, size of the figures, the empty background of every shot", "arty, camy", r"stills/.*(layout|bg).*"),
    "stills": ("the first picture of every shot", "camy, arty", "still"),
    "takes": ("every shot has its chosen take; each goes into the running cut the same day", "camy, fxy", "take"),
    "cutouts": ("figures cut out of the panels, the hole filled, mouths made", "inky, fxy", r"parts/cutout-.*"),
    "continuity": ("after the stills and after the takes: faces, clothes, things, light against the plan and the part before", "matchy", r"notes/continuity\.md"),
    # cut
    "assembly": ("the whole work in one piece, rough sound", "cutty", r"out/(?!.*(animatic|board|recap|teaser|trailer|pilot|cutdown|part-))[^/]*\.mp4"),
    "tries": ("three really different ones, one chosen, then rounds on it", "cutty, picky", r"notes/tries\.md"),
    "cards": ("a card only where a viewer without it fails", "scripty, posty", r"parts/title-.*"),
    "test": ("somebody who knows nothing sees it and tells it back: who wants what, where it was dull", "picky, scripty", r"notes/test.*\.md"),
    "retakes": ("every fault of the coloured cut with the step it came from; all rows closed", "picky, toony", r"notes/retakes\.md"),
    "lips": ("every speaking shot against its voice: look.py", "toony, picky", r"notes/lips\.md"),
    "pickups": ("the few new shots or lines the test asks for, or: none, and why", "camy, scripty", r"notes/pickups\.md"),
    "recap": ("what the viewer must still know (series.py recap); the first part: skip it", "cutty", r"out/.*recap.*\.mp4"),
    "part_check": ("a hook in three seconds, one turn, a question at the end, faces readable on a phone", "picky", r"notes/part-check\.md"),
    "lock": ("length and order stand; from here on no picture moves", "cutty, bossy", r"notes/lock\.md"),
    # sound and finish, on the locked picture
    "narrator": ("the final voice, on the locked picture", "scripty, soundy", r"sound/.*narrat.*"),
    "dialogue": ("speech cleaned, bad lines again, the room under every hole", "soundy, echoy", r"sound/.*(dialogue|speech|clean).*"),
    "rooms": ("the sound of every place", "soundy", r"sound/room-.*"),
    "effects": ("steps, doors, cloth, everything that is touched", "soundy", r"sound/fx-.*"),
    "music": ("the cues, each with its second and its reason", "tuney, echoy", r"sound/music-.*"),
    "grade": ("one colour for the whole work: match_to and look in edit.json", "cutty, camy", "edit match_to|look"),
    "mix": ("voices, music, effects first apart, then together; heard small and loud, and what was changed", "soundy, echoy", r"notes/mix\.md|sound/mix-.*"),
    "captions": ("subtitles in every language that was asked for", "scripty, cutty", r"out/.*\.srt|out/[^/]+/captions.*\.srt"),
    # books
    "names": ("every page or spread sketched with its real words", "panely", r"pages/[^/]+\.json"),
    "names_pass": ("all sketches read in one go by somebody who did not draw them, mended, passed", "picky, panely", "every name:"),
    "orders": ("what the model will be asked, page by page or scene by scene, read by somebody who did not write it, before anything is drawn", "panely, camy, toony, matchy", "every order:"),
    "sample": ("one page finished in every respect", "panely, inky, picky", "one page:"),
    "cover": ("several tries, one chosen, with the title", "posty, arty", r"out/.*cover.*"),
    "panels": ("every panel has its chosen drawing: first the form, then the finish", "panely, inky", "panel"),
    "pages": ("every page finished; the letters are a layer of their own", "panely", r"out/\d+\.png"),
    "proof": ("typing, right speaker, reading order, against the script or text (picky/proofreading)", "picky, matchy, scripty", r"notes/proof\.md"),
    "book": ("bound: PDF and CBZ", "panely", r"out/(?!.*(sample|proof|sketch|names|board))[^/]*\.(pdf|cbz)"),
    "scroll": ("one long page, cut for the reader", "panely", r"out/scroll.*"),
    "picture_list": ("one order for each picture: scene, people, clothes, shape", "scripty, arty", r"notes/pictures\.md"),
    "select": ("which pictures, and why", "posty, arty", r"notes/select\.md"),
    "gaps": ("the pictures that are still missing are made; the list with each closed: place.py did", "arty", r"notes/gaps\.md"),
    # heard
    "sketches": ("several short tunes; somebody else than the maker chooses by ear", "tuney, echoy", r"takes/.*sketch.*"),
    "songs": ("full versions of the chosen one", "tuney", rf"takes/(?!.*sketch).*{SOUND}"),
    "voice": ("every line heard against the words, faulty ones repaired", "soundy, scripty", r"notes/voice\.md"),
    "versions": ("without voice, short, other languages, as asked; none asked: skip it", "tuney, soundy", rf"out/.*(instrumental|short|radio|karaoke|version).*{SOUND}"),
    "stems": ("each cue in its parts", "soundy", r"sound/stem-.*"),
    "cues": ("where music plays on the locked cut, or the moods a series needs", "tuney, echoy", r"notes/cues\.md"),
    "order": ("a first order early, the last one when all are heard; what is left out", "tuney", r"notes/order\.md"),
    "joins": ("pauses, soft changes, one loudness for all", "soundy, tuney", r"out/.*master.*"),
    "song_in": ("the finished song it is made for", "tuney", r"sound/music-.*"),
    "songmap": ("beats, words, parts in seconds: beats.py find, words.py times", "cutty, tuney", r"notes/songmap\.md"),
    "record": ("every line or chapter spoken; each heard after the line before it", "soundy, echoy", rf"(sound|takes)/(?!read-|fx-|room-|music-|stem-|mix-|radio-).*{SOUND}"),
    "assembled": ("speech alone in one piece: the story is judged here", "soundy, echoy", r"sound/.*(dry|speech|assembl).*"),
    "text_rights": ("we may read this text aloud", "righty", r"notes/rights\.md"),
    "prepare": ("the whole text read; names, how they are spoken, who speaks", "scripty, echoy", r"notes/speaking\.md"),
    "first_minutes": ("the first 15 minutes finished and passed", "soundy, picky", r"notes/first-minutes\.md"),
    "master": ("loudness and ends; the same for all parts", "soundy, tuney", r"out/.*master.*\.(flac|wav|mp3)"),
    "chapters": ("marks to jump to", "soundy, tuney, cutty", r"notes/chapters\.md"),
    "transcript": ("all that is said, in writing", "scripty", r"out/.*transcript.*\.(txt|md)|out/.*\.srt"),
    "list": ("the wanted sounds, how many of each", "soundy, echoy", r"notes/list\.md"),
    "contents": ("speaking names, a table of all files", "soundy", r"notes/contents\.md"),
    # pictures and moving letters
    "directions": ("three clearly different ones, one chosen, with its letters", "posty", r"notes/direction\.md"),
    "frames": ("the piece as finished-looking stills", "posty, arty", r"(stills|parts)/(?!.*(mask|matte|depth|pose)).*|design/.*(frame|still).*"),
    "lines_written": ("ten lines for it, one chosen", "scripty", r"notes/lines\.md"),
    "sketches_drawn": ("many small layouts, notes joined into one answer", "posty, arty", r"design/.*(sketch|layout|thumb).*"),
    "guide": ("people, clothes, places, colours, light that hold for all", "arty", r"notes/guide\.md"),
    "limits": ("what may be changed and what not, in the owner's words", "bossy", r"notes/limits\.md"),
    "footage": ("the owner's own recordings or photos, copied and never changed", "cutty", r"footage/.*"),
    "finished": ("the pieces themselves", "posty, arty, fxy", OUT),
    "together": ("all side by side, small: do they belong to one world", "picky", r"notes/together\.md"),
    "compare": ("before and after at full size", "fxy, picky", r"notes/compare\.md"),
    # out
    "whole": ("a picky who did not make it sees or hears all of it", "picky", "verdict"),
    "deliver": ("web, phone, master, separate sound: film.py deliver", "cutty", r"out/[^/]+/master\.mkv"),
    "pack": ("everything that goes out with it", "posty, cutty, scripty", "pack"),
    "learn": ("what went wrong became a change of the kit; then studio.py stage <name> finished", "bossy", "end"),
}
DAY = 86400
ENDS = ("finished", "released", "done")
PARTS = ("scripts_all", "blocks", "stock", "first_part", "parts_done", "whole_season", "order", "joins", "learn")   # of a series: its poster may go out before the last episode is made
LAST = ("whole", "deliver", "pack", "learn")   # what cannot be there before the work goes out


def steps(d):
    """The steps of this very work: an episode follows its series, a later chapter begins with what was before."""
    k = form(d)
    top = PROJECTS / str(d.get("series") or "") / "project.json"
    if k["base"] == "episode" and d.get("series") and top.is_file():
        k = {"steps": EPISODES.get(load(top).get("form"), k["steps"])}
    elif d.get("series") and (d.get("chapter") or d.get("episode") or d.get("issue") or 1) > 1:
        return tuple("so_far" if s == "works" else s for s in k["steps"])
    return k["steps"]


def who_does(s, d):
    """Drawn works have toony where filmed ones have camy."""
    top = PROJECTS / str(d.get("series") or "") / "project.json"
    drawn = form(d)["base"] == "anime" or d.get("series") and top.is_file() and load(top).get("form") in DRAWN_LOOK
    return ", ".join(dict.fromkeys(STEPS[s][1].replace("camy", "toony").split(", "))) if drawn else STEPS[s][1]


def form(d):
    return KINDS.get(d.get("form") or d.get("kind"), KINDS["other"])


def folders(kind):
    """The folders a work of this kind starts with: those its own steps and pack write into."""
    k, out = KINDS[kind], {"notes", "out", "release", "work"}
    for s in {*k["steps"], *(x for v in EPISODES.values() for x in v if kind == "episode")}:
        t = STEPS[s][2]
        out |= {x for x in PLACES if re.search(rf"(?<![\w/]){x}(?=[/|)])", t)} | {"grade pilot": set(), "still": {"stills"}, "take": {"takes"}, "panel": {"panels"}, "assets": {"design"}}.get(t, set())
    return sorted(out | ({"parts", "sound"} if "assembly" in k["steps"] else set()) | ({"pages", "panels", "fonts"} if k["base"] == "manga" else set()) | ({"scores"} if "songs" in k["steps"] else set()))


def files(p):
    h = PROJECTS / p
    return [x for f in its(h) if not (x := f.relative_to(h).as_posix()).startswith("work/") and x != ".name"]


def missing(p, d, fs):
    """The pieces of the pack that lie nowhere: [name]."""
    out = []
    for x in form(d)["pack"]:
        k, _, i = x.partition("-")
        head = re.escape(THINGS[k][0].split("/", 1)[1].replace("{p}", p).replace("{i}", i).split("-v{n}")[0])
        if not any(re.match(r"(out|release)/" + head, f) for f in fs):
            out.append(f"{k} {i}".strip())
    return out


def done(p, s, d, fs):
    """(done, what is missing) of one step, from the files."""
    t, h = STEPS[s][2], PROJECTS / p
    if t in ("still", "take"):
        xs = [(f.stem, load(f)) for f in sorted((h / "shots").glob("*.json"))]
        left = [i for i, x in xs if not (x.get("take") or t == "still" and x.get("still"))]
        return bool(xs) and not left, f"{len(left)} of {len(xs)}: {', '.join(left[:6])}" if xs else "no shots yet"
    if t == "panel":
        import manga   # late: heavy
        xs = [(f"{f.stem}-{q['id']}", q) for f in sorted((h / "pages").glob("*.json")) for q in manga.panels({"rows": [], **load(f)})]
        left = [i for i, q in xs if not q.get("art")]
        return bool(xs) and not left, f"{len(left)} of {len(xs)}: {', '.join(left[:6])}" if xs else "no pages yet"
    if t.startswith("grade "):
        import grade   # late
        if (i := t.split()[1]) == "script" and "script.md" not in fs:
            return False, "no script.md"
        why = grade.lacks(p, i)   # the script needs two judges
        return not why, f"{why}: grade.py ask {i}" if why else ""
    if t.startswith(("every ", "one ")):   # pages that were graded
        import grade   # late
        way, head = t.split()
        ps = [f.stem for f in sorted((h / "pages").glob("*.json"))] or ([*dict.fromkeys(str(load(f).get("scene") or 1) for f in sorted((h / "shots").glob("*.json")))] if head == "order:" else [])
        bad = [x for x in ps if grade.lacks(p, head + x)]
        return (bool(ps) and not bad, f"{len(bad)} of {len(ps)} pages without A or B: grade.py ask {head}<page>") if way == "every" else (len(bad) < len(ps), f"no page with A or B: grade.py ask {head}<page>")
    if t.startswith("edit "):
        return any(re.search(rf'"({t[5:]})"\s*:', (h / f).read_text("utf-8", "replace")) for f in fs if re.fullmatch(r"edit[\w-]*\.json", f)), f"not in edit.json: {t[5:]}"
    if t.startswith("child "):
        xs = [x for f in PROJECTS.glob("*/project.json") if (x := load(f)).get("series") == p and x.get("form") == t[6:]]
        return any(x.get("stage") in ENDS for x in xs), f"no finished {t[6:]} with --series {p}"
    if t == "assets":
        return bool(d.get("assets")), "nothing pinned: studio.py pin"
    if t == "verdict":
        import gate   # late
        scroll = []   # read by scrolling: every drawn strip is the work, a cover is not
        xs = [f for f in fs if re.fullmatch(rf"out/{re.escape(p)}[^/]*\.(pdf|cbz)", f)] if "book" in steps(d) else scroll if (scroll := [f for f in fs if form(d)["base"] == "manga" and re.fullmatch(r"out/\d+\.png", f)]) else [f for f in fs if re.fullmatch(rf"out/{re.escape(p)}-v\d+\.\w+", f)] if {"deliver", "lock"} & set(steps(d)) else [f for f in fs if re.fullmatch(rf"out/{re.escape(p)}-v\d+\.\w+", f)] or [f for f in fs if f.startswith("out/") or form(d)["base"] == "other" and f.split("/")[0] in ("sound", "parts", "design")]
        num = lambda f: int(m[1]) if (m := re.search(r"-v(\d+)\.\w+$", f)) else 0
        new = {}
        for f in xs:
            if f + ".verdict.json" in fs or f in scroll or (num(f) or "book" in steps(d)) and not re.search(r"\.(json|txt|md|srt)$", f):
                k = re.sub(r"-v\d+(?=\.\w+$)", "", f)
                new[k] = max(new.get(k, f), f, key=num)
        def passed(f):   # the newest version of each; a pass for an older one says nothing about it
            v = load(h / (f + ".verdict.json")) if f + ".verdict.json" in fs else {}
            return bool(v.get("pass")) and v.get("sum", gate.total_(h / f)) == gate.total_(h / f)
        left = sorted(f for f in new.values() if not passed(f))
        if new and not left:
            return True, ""
        return False, f"nobody has passed {', '.join(left[:3]) or 'the whole work'} as it is now: picky, then gate.py verdict {p}"
    if t == "pack":
        m = missing(p, d, fs)
        return not m, "not there: " + ", ".join(m)
    if t == "parts":
        xs = [load(f) for f in PROJECTS.glob("*/project.json")]
        xs = [x for x in xs if p in [x.get(k) for k in TOPS]]
        left = [x["name"] for x in xs if x.get("stage") not in ENDS]
        return bool(xs) and not left, f"{len(left)} of {len(xs)}: {', '.join(left[:4])}" if xs else "it holds nothing yet"
    if t == "end":
        return d.get("stage") in ENDS, "/learny, then studio.py stage"
    if s == "lines":   # every line of every shot, once shots say who speaks
        import lib   # late
        ls = [l.get("file", "") for f in sorted((h / "shots").glob("*.json")) for l in lib.talk(load(f))]
        gone = [x for x in ls if not x or not (h / x).is_file()]
        if ls:
            return not gone, f"{len(gone)} of {len(ls)} lines without a recording: film.py go"
    bare = lambda f: re.sub(rf"(?<=/){re.escape(p)}(?:-(?=[a-z])|(?=[-.]))", "", f)   # a word in the work's own name proves nothing
    hit = [f for f in fs if re.fullmatch(t, bare(f))]
    if s == "music" and hit and "lock" in steps(d) and "lock" not in d.get("skipped", {}):   # an early theme is not the music of the finished cut
        lock = h / "notes" / "lock.md"
        if not lock.is_file() or not any((h / f).stat().st_mtime > lock.stat().st_mtime for f in hit):
            return False, "no music since the lock: tuney fits it to the locked cut; if the early one stays as it is, place.py skip says why"
    if s == "pages" and hit and any((h / "pages").glob("*.json")):   # a sketch leaves a picture in out/ too
        ok, why = done(p, "panels", d, fs) if "panels" in STEPS else (True, "")
        if not ok:
            return False, f"panels without a drawing: {why}"
    if s == "finished" and not hit:
        return False, f"wants a file: --goes {p}/{'poster' if form(d) is KINDS.get('poster') else 'picture'}/<name>"
    if hit and all(f.endswith(".md") and (h / f).stat().st_size < 20 for f in hit):
        return False, f"{hit[0]} is empty"
    return bool(hit), wants(p, t)


def wants(p, t):
    """The file that proves a step, in words somebody can type: made from its pattern."""
    if t.startswith("out/.*") and (k := next((k for k in ("cover", "poster", "master") if k in t), "")):
        return f"wants a file: --goes {p}/{k}/<name>"
    x = re.split(r"\|(?![^(]*\))", t)[0]
    x = re.sub(r"\(\?!(?:[^()]|\([^()]*\))*\)", "", x).replace(r"\.", "\0")
    x = re.sub(r"\(([^()|]*)\|[^()]*\)", r"\1", x)
    x = re.sub(r"\[\^/\]\+|\.\*|\[\^/\]\*", "<name>", x).replace(r"\d+", "001").replace("\0", ".")
    x = re.sub(r"<name>([a-z]+)(?:<name>)?(?=$|\.)", r"<name>-\1", re.sub(r"(<name>)+", "<name>", x))
    x = re.sub(r"(?<=[a-z])<name>$", "", x)
    for k, (f, _) in sorted(THINGS.items(), key=lambda y: y[0] not in x):   # what media.py makes gets its place by --goes; a cover is a cover before it is a cut
        head, i = f.split("{i}")[0].replace("{p}", p), x.replace("out/<name>", f"out/{p}-<name>")
        if f.endswith("-v{n}") and k not in ("song", "take", "check", "trial", "line") and i.startswith(head) and "/" not in i[len(head):] and (head.count("-") or k in ("design", "score", "cut", "panel", "still")) and "." not in i[len(head):].replace(".flac", ""):
            return f"wants a file: --goes {p}/{k}/{re.sub('[.]flac$', '', i[len(head):]).strip('-') or '<name>'}"
    return f"wants {x}"


def flow(p):
    """[(step, "done" | "open" | "left out", what, who, note)] in the order of the work."""
    d, fs, out = load(PROJECTS / p / "project.json"), files(p), []
    for s in steps(d):
        what, who = STEPS[s][0], who_does(s, d)
        if x := d.get("skipped", {}).get(s):
            out.append((s, "left out", what, who, f"{x['why']} ({x['by']})"))
        else:
            ok, why = done(p, s, d, fs)
            out.append((s, "done" if ok else "open", what, who, "" if ok else why))
    return out


def left(p, late=True):
    """The open steps in words. late=False: only what must be there before the work may go out. A production from before the steps existed has none."""
    if not load(PROJECTS / p / "project.json").get("form"):
        return []
    no = () if late else (*LAST, *(PARTS if form(load(PROJECTS / p / "project.json"))["base"] == "series" else ()))
    return [f"step {s} is open: {what} ({who}); {note}" for s, st, what, who, note in flow(p) if st == "open" and s not in no]


def skip(p, s, why, by):
    import studio   # late: it needs this file
    d = load(studio.file(p))
    if s not in steps(d):
        raise No(f"{p} has no step {s}: {' '.join(steps(d))}")
    if s in ("whole", "script") or not by:
        raise No(f"{s} is never left out" if by else "--by <role>")
    if len(why.split()) < 4:
        raise No("say why it is not needed here, in a few words more")
    studio.edit(p, lambda d: d.setdefault("skipped", {}).__setitem__(s, {"why": why, "by": by}))


def did(p, s, text, by):
    """The note that proves a step, for those who write no files: judges and rights. A second one goes below the first."""
    d = load(PROJECTS / p / "project.json")
    if s not in steps(d):
        raise No(f"{p} has no step {s}: {' '.join(steps(d))}")
    if by not in (*who_does(s, d).split(", "), "bossy"):
        raise No(f"{s} is the work of {who_does(s, d)}: --by one of them")
    f = wants(p, STEPS[s][2]).removeprefix("wants ").replace("<name>", "") if "/" in STEPS[s][2] else ""
    if not re.fullmatch(r"notes/[\w.-]+\.md", f):
        raise No(f"{s} is proved by more than a note: place.py flow {p}")
    if len(text.split()) < 4:
        raise No("say what was found, in a few words more")
    f = PROJECTS / p / f
    f.parent.mkdir(exist_ok=True)
    with open(f, "a", encoding="utf-8", newline="\n") as h:
        h.write(f"## {time.strftime('%Y-%m-%d %H:%M')}, {by}\n{text.strip()}\n\n")
    return f


def check(p):
    """Files that no table knows: a folder of its own, a loose file, a version without number."""
    out = []
    want = {r[0].split("/")[0] for r in THINGS.values()}
    for f in files(p):
        a = f.split("/")
        if len(a) == 1 and f not in KEEPS and not re.fullmatch(r"(edit|book)-[\w-]+\.json|project\.damaged-.*|[\w-]+\.jsonl", f):
            out.append(f"{f}: loose; notes/, or work/ for a trial")
        elif len(a) > 1 and a[0] not in PLACES:
            out.append(f"{f}: no folder {a[0]}/: {' '.join(sorted(PLACES))}")
        elif len(a) == 2 and a[0] in want - {"notes", "out", "design", "sound", "footage", "scores"} and not re.search(r"-v\d+(?!\d)", a[1]) and Path(f).suffix in (".png", ".mp4"):
            out.append(f"{f}: no version: <name>-v<n>")
    return out


# ---- command line
def main(a):
    a, by = crew_args(a), None
    if "--by" in a[:-1]:
        by = a[a.index("--by") + 1]
        del a[a.index("--by"):a.index("--by") + 2]
    v = a[0] if a else ""
    if v == "did" and len(a) == 4:
        if not by:
            raise No("--by <role>")
        print(did(a[1], a[2], a[3], by))
        return 0
    if v == "kinds":
        for k, x in KINDS.items():
            if x.get("needs") == ("cut_from",):
                x = {**x, "may": ("series",)}   # shown like one that belongs to a title
            w = {u: 1 for u in (*x.get("needs", ()), *x.get("may", ())) if u in UNITS and u not in ("edition", "part")}
            top = next((t for t in (*x.get("needs", ()), *x.get("may", ())) if t in TOPS), "")
            more = "; ".join(y for y in (x.get("runs"), x.get("holds") and f"a season: {x['holds']}", x.get("look") and f"look: {x['look']}") if y)
            print(f"{k}: {x['say']}" + (f" ({more})" if more else "") + f". projects/{name(k, 'word', {**({top: 'title'} if top else {}), **w})}/" + (f"  needs --{' --'.join(x['needs'])}".replace("_", "-") if x.get("needs") else ""))
    elif v == "kind" and len(a) == 2 and a[1] in KINDS:
        k = KINDS[a[1]]
        print(f"{a[1]}: {k['say']}" + "".join(f"; {w} {k[x]}" for x, w in (("runs", "one part"), ("holds", "a season"), ("look", "look")) if k.get(x)), f"folders: {' '.join(x + '/' for x in folders(a[1]))}", *(f"{i}. {s}: {STEPS[s][0]} ({STEPS[s][1]})" for i, s in enumerate(k["steps"], 1)), "given out: " + (", ".join(k["pack"]) or "the work itself"), *([f"one episode of it: {' > '.join(EPISODES.get(a[1], KINDS['episode']['steps']))}"] if KINDS[a[1]]["base"] == "series" and "parts_done" in k["steps"] and not re.search("manga|comic|webtoon|podcast|radio|album|collection|campaign", a[1]) and k.get("holds") and "song" not in k["holds"] else []), sep="\n")
    elif v == "things":
        print(*(f"{k}: {t}   {say}" for k, (t, say) in THINGS.items()), *(f"{k}: {say}" for k, say in WAYS.items()), sep="\n")
    elif v == "path" and len(a) == 2:
        print(path(a[1]))
    elif v == "flow" and len(a) == 2:
        import studio
        studio.file(a[1])
        print(*(f"{'x' if st == 'done' else '-' if st == 'left out' else ' '} {s}: {what} ({who})" + (f"   {note}" if note else "") for s, st, what, who, note in flow(a[1])), sep="\n")
    elif v == "skip" and len(a) == 4:
        skip(a[1], a[2], a[3], by)
        print("left out:", a[2])
    elif v == "check" and len(a) == 2:
        import studio
        studio.file(a[1])
        x = check(a[1])
        print(*(x or ["everything lies where it belongs"]), sep="\n")
        return int(bool(x))
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except No as e:
        print("REFUSED:", e)
        sys.exit(1)
