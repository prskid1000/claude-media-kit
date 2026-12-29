"""ready: what must be there before an operation runs. Whoever makes a thing asks here first; the door of every making script asks again and refuses.
Usage: python -X utf8 ready.py "<command>"            each thing that must be there first: there, or missing and who makes it. For instance: ready.py "film.py cut tide-e03"
       python -X utf8 ready.py list                   the table: thing or command, the steps before it
       python -X utf8 ready.py lint                   operations whose results no row here knows
Three guards stand before every operation inside a production: owner.py (whose work is it), this one (is everything there), grade.py (is the step before it passed, was the order read).
Only steps that this kind of work has count (place.py flow <p>); a step left out with a reason (place.py skip) counts as done. Tries (work/), notes, checks and looking need nothing.
What goes in is checked too: a file a judge refused, or a drawn sheet nobody approved, is no material for the next hand.
Files: none of its own. Steps and their proofs: place.py.
Exit codes: 0 all there, 1 something is missing, 2 usage.
line
Sections: L18-188 the table"""
import hashlib, re, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib import LIB, PROJECTS, No, code, load   # noqa: E402

# ---- the table: before a thing is made, before a command runs
WORDS = ("script", "words", "brief", "lines_written", "picture_list")   # whichever of these the kind of work has
THINGS = {
    "note": (), "trial": (), "check": (), "footage": (), "mask": (), "guide": (), "cutout": (),   # material and helpers: their own sources are checked
    "design": WORDS, "plate": WORDS, "line": (*WORDS, "voices"), "radio": (*WORDS, "cast"), "effect": WORDS, "room": WORDS, "music": WORDS, "score": WORDS,
    "still": ("script", "cast", "shots"), "take": ("script", "cast", "shots"), "panel": ("script", "cast"),
    "song": WORDS, "stem": WORDS, "title": WORDS, "look": ("stills",), "text": WORDS,
    "mix": ("lock", "dialogue", "music"), "master": ("mix",), "sub": ("script", "lock"), "cut": ("takes",), "poster": ("cast",), "cover": ("cast",), "picture": (*WORDS, "guide", "sketches_drawn"), "book": ("pages", "proof"),
}
COMMANDS = {
    ("film.py", "plan"): ("script", "cast"), ("film.py", "animatic"): ("script", "shots"), ("film.py", "start"): ("shots",), ("film.py", "cues"): ("lock",), ("film.py", "subs"): ("lock",), ("film.py", "dub"): ("lock",),
    ("film.py", "deliver"): ("lock", "mix", "whole"), ("film.py", "go"): ("script", "cast", "shots"), ("film.py", "shoot"): ("script", "cast", "shots"), ("film.py", "cut"): ("shots",),
    ("manga.py", "plan"): ("script",), ("manga.py", "draw"): ("script", "cast"), ("manga.py", "colour"): ("colours",), ("manga.py", "book"): ("pages",), ("manga.py", "slices"): ("pages",), ("manga.py", "reel"): ("pages",),
    ("series.py", "recap"): ("shots",), ("series.py", "teaser"): ("takes",), ("series.py", "join"): ("lock",), ("words.py", "lyrics"): WORDS, ("beats.py", "snap"): ("assembly",), ("gate.py", "release"): ("whole",),
}
PINNED = {"still": "style", "take": "style", "panel": "style", "plate": "style", "poster": "style", "cover": "style", "line": "voice"}   # the sheet of the whole work that goes with each such thing: one look, one voice
NONE = {   # they judge, plan or arrange what is there; their material is checked all the same
    "manga.py": "page heads words pick", "film.py": "shape trial pick verdict", "anime.py": "talk blink cycle", "series.py": "add arc fact manner new thread", "words.py": "cover", "beats.py": "fit", "cutting.py": "follow",
    "gate.py": "verdict step unstep phone did", "grade.py": "give",
}


# ---- the steps before it
def before(p, k, t, item=""):
    """[(step, there, what, who, what is missing)] for a command and the thing it makes, in the order of this very work."""
    import place   # late
    d = load(PROJECTS / p / "project.json")
    if not d.get("form"):   # from before the steps existed
        return []
    flow = list(place.steps(d))
    want = [s for s in flow if s in {*COMMANDS.get(k, ()), *THINGS.get(t, ())}]
    if t in ("design", "title", "cover", "poster", "music"):   # a thumbnail or theme that comes before the script in this kind of work needs no script
        made = place.THINGS[t][0].replace("{p}", p).replace("{i}", item or "x").replace("{n}", "1") + (".flac" if t == "music" else ".png")
        first = next((n for n, s in enumerate(flow) if "/" in place.STEPS[s][2] and re.fullmatch(place.STEPS[s][2], made)), len(flow))
        want = [s for s in want if flow.index(s) < first]
    test = t == "line" and item.startswith("read-")   # the read-through is held before a voice is cast
    want = [s for s in want if not (test and s == "voices")]
    fs, out = place.files(p), []
    if (kind := "" if test else PINNED.get(t) or ("style" if k in (("film.py", "go"), ("film.py", "shoot"), ("manga.py", "draw")) else "")) and "cast" in flow and "cast" not in d.get("skipped", {}):
        ok = any(a.startswith(kind + "/") for a in d.get("assets") or {})
        out.append((f"{kind} sheet", ok, f"the {kind} of this work as an approved, pinned asset", "echoy, soundy" if kind == "voice" else "arty, inky", "" if ok else f"lib.py new {kind}/<name>, lib.py facts {kind}, approve, studio.py pin"))
    for s in want:
        ok, why = (True, "") if s in d.get("skipped", {}) else place.done(p, s, d, fs)
        out.append((s, ok, place.STEPS[s][0], place.who_does(s, d), why))
    return out


# ---- the material
def approved(p):
    """The sums of all files of the versions this production has pinned."""
    out = set()
    for a, v in (load(PROJECTS / p / "project.json").get("assets") or {}).items():
        k, n = a.split("/")
        out |= {total(f) for f in (LIB / f"{k}s" / n / f"v{int(v):03d}").glob("*") if f.is_file()}
    return out


def total(f):
    return hashlib.sha256(Path(f).read_bytes()).hexdigest()


def material(p, a):
    """Faults of the files that go into a command: refused by a judge, or a sheet nobody approved."""
    import tune   # late
    h, out, ok = (PROJECTS / p).resolve(), [], None
    for n, x in enumerate(a):
        if n < 3 or a[n - 1] == "--out" or not isinstance(x, str) or len(x) > 400 or not re.search(r"\.(png|jpe?g|webp|mp4|mov|mkv|wav|flac|mp3)$", x, re.I) or not Path(x).is_file():
            continue
        f = Path(x).resolve()
        if r := tune.refusal(f):
            out.append(f"{f.name} was refused: {str(r.get('why'))[:120]}")
        elif h in f.parents and f.relative_to(h).as_posix().startswith("design/"):
            ok = approved(p) if ok is None else ok
            if total(f) not in ok:
                out.append(f"{f.name} is a sheet nobody approved: into its asset with lib.py put <kind>/<name> <role>=<file>, righty, grade.py give, lib.py approve, studio.py pin")
    return out


def sheets(p):
    """The same for the sheets a book sends with its panels."""
    f = PROJECTS / p / "book.json"
    if not f.is_file():
        return []
    ok = approved(p)
    return [f"{x} ({a}) is a sheet nobody approved: lib.py put {a} ink=<file>, righty, grade.py give {a}, lib.py approve, studio.py pin" for a, fs in (load(f).get("drawn") or {}).items() for x in fs if (g := PROJECTS / p / x).is_file() and total(g) not in ok]


# ---- the guard
def named(a):
    """The item a command makes: its name after --goes, or the file's name without its version."""
    val = lambda o: a[a.index(o) + 1] if o in a[:-1] else ""
    return val("--goes").split("/", 2)[-1] if val("--goes").count("/") >= 2 else re.sub(r"-v\d+.*$", "", Path(val("--out")).stem) if val("--out") else ""


def lacks(a, h, t):
    """What is missing before this command may run, a sentence for each; [] = go."""
    import owner   # late
    k, p = owner.verb(a), code(h)
    if not k or not (h / "project.json").is_file() or k in owner.FREE or t in ("trial", "check", "note"):
        return []
    item = named(a)
    out = [f"{what} ({who}); {why}" for _, ok, what, who, why in before(p, k, t, item) if not ok]
    loose = k[0].endswith(".py") or t in ("design", "mask", "cutout", "guide") or owner.FIXED.get(k) in ("fxy", "inky")   # a sheet grows from its own drafts, a refused piece is what the repairers are there for
    out += inside(p, a, t)
    return out + ([] if loose else material(p, a)) + (sheets(p) if k == ("manga.py", "draw") else [])


MADE = ("poster", "cover", "plate", "picture", "still")   # pictures whose order somebody writes by hand


def inside(p, a, t):
    """The sheets this work has pinned and the order speaks of, but does not send: the model then invents them."""
    pins = load(PROJECTS / p / "project.json").get("assets") or {}
    files = lambda x: {total(f) for f in (LIB / f"{x.split('/')[0]}s" / x.split("/")[1] / f"v{int(pins[x]):03d}").glob("*") if f.is_file() and f.suffix != ".json"}
    if a[1:3] == ["voice", "clone"] and t == "line" and "--ref" in a[:-1] and Path(a[a.index("--ref") + 1]).is_file() and (vs := [x for x in pins if x.startswith("voice/")]):
        return [] if any(total(a[a.index("--ref") + 1]) in files(x) for x in vs) else [f"the sample is none of the pinned voices ({', '.join(vs)}): --ref takes the file of the library"]
    if a[1:3] != ["image", "make"] or t not in MADE:
        return []
    text = a[a.index("--text") + 1] if "--text" in a[:-1] else ""
    text = Path(text[1:]).read_text("utf-8") if text.startswith("@") and Path(text[1:]).is_file() else text
    sent = {total(x) for n, x in enumerate(a) if n > 2 and isinstance(x, str) and len(x) < 400 and re.search(r"\.(png|jpe?g|webp)$", x, re.I) and Path(x).is_file()}
    out = []
    for x in pins:
        k, n = x.split("/")
        if k in ("character", "costume", "prop", "place", "style") and (k == "style" or re.search(rf"\b{re.escape(n).replace('-', '[- ]')}\b", text, re.I)) and not files(x) & sent:
            out.append(f"{x} is {'the look of the whole work' if k == 'style' else 'named in the text'}, but its picture is not sent: add the file from library/{k}s/{n}/v{int(pins[x]):03d}/ and say what <Picture n> is for")
    return out


def gaps():
    """Things of the tables and commands that make something, but have no row here."""
    import owner, place   # late
    free = {(s, v) for s, x in NONE.items() for v in x.split()}
    making = [k for k in (*owner.FIXED, *owner.SHARED) if k[0].endswith(".py") and k[0] != "lib.py"]
    steps = {s for x in (*THINGS.values(), *COMMANDS.values()) for s in x}
    return [f"ready.py: no row for {t}" for t in place.THINGS if t not in THINGS] + [f"ready.py: no row for {' '.join(k)}" for k in making if k not in COMMANDS and k not in free] + [f"ready.py: no step {s}" for s in sorted(steps - set(place.STEPS))]


# ---- command line
def main(a):
    import owner   # late
    if a == ["list"]:
        for k, v in (*((f"a {t}", v) for t, v in THINGS.items()), *((" ".join(k), v) for k, v in COMMANDS.items())):
            print(f"{k}: {', '.join(v) or 'nothing'}")
        return 0
    if a == ["lint"]:
        print("\n".join(gaps()) or "every thing and command has its row")
        return int(bool(gaps()))
    if len(a) != 1:
        print(__doc__)
        return 2
    c = a[0].split()
    c = c[1:] if c and c[0].startswith("python") else c
    c = owner.flat(c if c and c[0].endswith(".py") else ["media.py", *c])
    h, t = owner.thing(c)
    if not h or not (h / "project.json").is_file():
        print("outside a production: nothing is asked")
        return 0
    for s, ok, what, who, why in before(code(h), owner.verb(c), t, named(c)):
        print(f"{'there  ' if ok else 'MISSING'} {s}: {what}" + ("" if ok else f"\n        who: {who}; {why}"))
    bad = lacks(c, h, t)
    print("\n".join([f"MISSING {x}" for x in bad if "nobody approved" in x or "was refused" in x] + ["not yet" if bad else "go"]))
    return int(bool(bad))


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except No as e:
        print(f"NO: {e}", file=sys.stderr)
        sys.exit(1)
