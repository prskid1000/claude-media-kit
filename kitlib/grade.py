"""grade: every piece is graded as soon as it is made, beside a real work; the next step stays shut until it passes. So a fault is mended where it began, not five steps later.
Usage: python -X utf8 grade.py ask <item> [<project>]    what is asked about it; a project with "study_of": "<work, author, pages>" (a work that exists, retold for practice, never released as ours) has its own questions for the script
       python -X utf8 grade.py give <project> <item> "<yes @place what; no @place fault -> cure; bad @place .. -> ..>" --beside <real work> --by picky-2|matchy [--blind "won,tie"] | --by owner --owner-said "<words>" [--file <ours>]
       python -X utf8 grade.py open <project>            what waits for a grade, in the order of the work; exit 1 while something does
       python -X utf8 grade.py table <project>           all grades, with those that no longer count
Items: script · an asset (character/ira, voice/ira, place/lab ..) · radio:<scene> the finished voices of a scene (--file) · name:<page> a manga page as sketch · order:<page or scene> what will be asked of the model, read by another one before anything is drawn · page:<page> · pilot the first finished shot (--file) · scene:<scene>
Answers: one for each question, in its order, each with its @place (@0:04, @p3, @scene2, @left eye). Between yes and no is no. "unsure" records nothing: make the test that settles it. The first question is answered blind (real.py --blind) before the others are read.
Letters are made here: A all yes, and neither blind round lost (--blind, once in each order: won|tie|lost) · B all yes · C a no: mend it · D a "bad": the idea or base is wrong, make it anew. A and B open the next step.
Voices, music and radio scenes: no A without the owner's ear, a B says NOT HEARD; ask them one thing at a time (card soundy/measure-or-ear).
Two judges, each alone: script, characters, pilot; and every pass after a refusal of the same content. Who named a fault may not pass the piece later: fresh eyes (picky-2, picky-3).
What stays shut: approving an asset by the crew until it is graded; every picture and panel until script, assets, the scene's voices or the page's sketch passed; all other shots until the pilot passed;
   the next scene or page until the one before passed. A grade is for exactly this content: a change makes it void. Single stills, takes and panels are judged by film.py pick and manga.py pick.
Files: writes projects/<name>/grades.jsonl, library/grades.jsonl. The board for it: real.py.
Exit codes: 0 ok, 1 refused or something open, 2 usage.
Sections: L67-195 content · L196-274 gates · L275-401 grades"""
import hashlib, json, os, re, sys, tempfile, time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gate, lib   # noqa: E402
from lib import No, LIB, PROJECTS, code, lines, load, who as called, crew_args   # noqa: E402

BLIND = "blind beside a real one of the same kind: which would you go on with, which is the made one, by what?"
ASK = {
    "script": ["a cold reader, one reading, book closed: who wants what, against what, how it ends; is there a question he had at a quarter, half and three quarters?", "each scene: what can a camera see that is different at its end? None without",
               "each turn: how do they know it, why can they do it, why not the easy way? Nothing open", "names covered: nine of ten lines go to the right person, nobody explains their own feeling?",
               "no turn rests on fine handwork, glass, a crowd, touching bodies or a talk seen close over 5 s?"],
    "character": [BLIND, "one line names what attracts; does it look like no known person?", "all views side by side: eyes, hairline, ears, jaw, marks, build the same?", "as a black shape at thumb size, beside the cast, told apart?", "clothes and face alone tell age, work, money and time as in the script?"],
    "place": [BLIND, "what would one do here, what happened here before? Is it the story's answer?", "against a plan from above: doors, windows, lamps, side of the light the same in every view?", "door, table and chair fit a person's height?", "all standing places and cameras of its scenes fit in?"],
    "voice": ["without a picture: age within ten years, the right face of three?", "the same sentence as threat, tenderness, lie: do pitch, pace, pauses measurably differ?", "pitch range, words a second, pauses, breath inside the span of real actors?", "no clipping, no room, no hum, one speaker in all samples?"],
    "music": [BLIND, "one theme that comes back and can be told in one line?", "6 to 10 dB below the voice where words are, no tune against them?", "one place of full force, at the turn of the scene?"],
    "radio": ["from the sound's words and times alone: who is there, who wants what, who won?", "waits between lines as in the real scene, some answers before the line ends, no row of equal gaps?", "each line: its wish as a verb and one heavy word, and that word is louder, longer or higher?",
              "the room runs under all lines without a hole, whoever moves makes a sound?", "voices equally far away in one echo, unless somebody walks?"],
    "name": ["a cold reader, reading speed: retells it and never goes back?", "he numbers panels and bubbles: the order as meant?", "one panel clearly the largest, a third of the page, and it is the moment that matters?", "each panel differs from the last by act, person or place, the last one leaves something open?",
             "words fit the bubbles, eight texts at most; faces, looks, working hands stay free?"],
    "order": ["beside the script, sketch or source: the same act, mood, side, number of people and things; nothing added, nothing left out?", "each person: a sheet in exactly these clothes goes with the order, tie, hair, jaw told; every picture that goes with it shows only what it is there for, no second face?",
              "a stranger could draw each extra (age, hair, build), thing (its parts from end to end, or a real reference) and place (country, years, roofs, furniture)?", "each hand: what it holds, how, where the other end is; each look by where irises and lids stand; no word that can be drawn as something else?",
              "light told for every surface, what stays white or brightest is counted; room for the words in shares, in the shape of this panel or picture?"],
    "page": [BLIND, "thinnest and thickest line, greys, share of black inside the span of real pages; no broken or doubled line in faces and hands?", "strip of all heads and hands with the page before: hair, skin, clothes, wounds, things, count the same?", "read in the order of the sketch, and one can say where each person stands?",
             "the strongest place, found within 3 seconds, is the planned one?"],
    "pilot": [BLIND, "a task begun before the first frame, one change in the listener after the word, breath, weight in each stop: all four?", "real.py without a FLAG nobody can explain; the camera stands while they talk?", "face, clothes, things, side of the light as in the approved pictures?",
              "lips and sound within 2 frames, voice in the room of the picture, teeth, tongue, hands right?"],
    "scene": [BLIND, "every cut: a look, word, movement or sound carries it; same side, hands, things?", "without sound: who gained, who lost, at which second?", "each person through the whole scene, first those who do not speak: nobody stands empty?", "one viewing: nowhere to leave, nothing to leave out?"],
}
OTHER = [BLIND, "a cold viewer says what it is, whose and when?", "the same in all views?", "what the script does with it works by its size, weight and make?"]
EAR = ("voice", "music", "sound", "radio")   # figures carry words, waits, levels, clipping; age, accent, feeling, belief need an ear
STUDY = [   # the script of a work that already exists, retold for practice: project.json "study_of". Its story and words are not ours to better
    "five panels or shots picked by you, beside the source: the same people, the same doing, from the same side, the same size in the picture?",
    "every word of the source is there, exactly, in its order, said by the same mouth?",
    "what comes back (clothes, tie, clock, wound, tool) is described once so that it can be drawn, and named the same at each place?",
    "somebody who never saw the source could draw each picture: nobody and nothing seen is left without a name, a place and a look?",
    "the hardest pictures (hands at work, touching bodies, crowds, machines) are named, each with how it will be made?"]
TWO = ("script", "character", "pilot")   # what everything after it stands on
PASS = "AB"
PAINTED = {"colours", "coloured", "coloured_by", "coloured_seen"}   # the colour version comes after the page
LOOSE = PAINTED | {"art", "guessed", "with", "mend", "seen", "of", "heads_art", "seen_by", "heads", "focus", "passed", "front", "effects", "proves"}   # of a page: what comes after its sketch
book = lambda p, i: (LIB if "/" in i else PROJECTS / p) / "grades.jsonl"
sha = lambda b: hashlib.sha256(b).hexdigest()[:16]
kind = lambda i: i.split("/")[0] if "/" in i else i.split(":")[0]


def on(where):
    """Off only for work in the PC's folder for temporary files: the tests of other features."""
    return os.environ.get("MEDIA_GRADES") == "1" or Path(tempfile.gettempdir()).resolve() not in Path(where).resolve().parents


# ---- content: what exactly was graded, by its fingerprint
def inked(d):
    return {k: inked(v) for k, v in d.items() if k not in PAINTED | {"guessed", "proves"}} if isinstance(d, dict) else [inked(x) for x in d] if isinstance(d, list) else d


def bare(x):
    return {k: bare(v) for k, v in x.items() if k not in LOOSE} if isinstance(x, dict) else [bare(v) for v in x] if isinstance(x, list) else x


def shots(p):
    return [load(f) for f in sorted((PROJECTS / p / "shots").glob("*.json"))]


scene = lambda s: str(s.get("scene") or 1)
MADE = {"take", "seen", "seen_by", "seed", "of", "of_pictures", "passed", "proves", "questions", "note", "db"}   # of a shot: what comes after its order, or is never sent


def asked(s):
    """The shot as it is ordered: a first or last picture that its own words "first" and "then" ask for is made later and judged by itself; one given by hand is part of the order."""
    return {k: v for k, v in s.items() if k not in MADE and not (k == "still" and s.get("first") or k == "end" and s.get("then"))}


def pieces(p, n):
    """{panel or shot: the fingerprint of exactly what the model will get for it}: text, pictures, shape, made by the code that sends them."""
    h, out = PROJECTS / p, {}
    f = h / "pages" / f"{n}.json"
    pin = load(h / "project.json").get("assets") or {}
    seen = lambda fs: [sha(Path(x).read_bytes()) if Path(x).is_file() else Path(x).name for x in fs]
    def one(i, sent, plain):
        try:
            x = sent()
        except (No, KeyError, TypeError, ValueError, OSError):   # not yet complete: its own words then
            x = plain
        out[i] = sha(json.dumps([x, {a: pin.get(a) for a in plain.get("assets") or []}], sort_keys=True).encode())
    if f.is_file():
        import manga   # late
        d = {"rows": [], **load(f)}
        try:
            shape = {q["id"]: round(w / x, 2) for q, (_, _, w, x) in manga.boxes(manga.book(p), d)}
        except (No, KeyError, TypeError, ValueError, ZeroDivisionError):
            shape = {}
        for q in manga.panels(d):
            def sent(q=q):
                text, fs = manga.sent(p, n, q)
                return [text, seen(fs), shape.get(q["id"]), [w.get("text") for w in q.get("words") or []]]
            one(q["id"], sent, {**{k: v for k, v in bare(q).items() if k not in ("words", "note", "questions")}, "said": [w.get("text") for w in q.get("words") or []]})
        return out
    import film   # late
    for s in shots(p):
        if scene(s) == str(n):
            def sent(x=asked(s)):
                text, fs = film.prompt(p, x)
                ways = film.first(p, x) if x.get("first") else ("", "", [])
                return [text, seen(fs), ways[1], seen(ways[2]), [seen([h / l["voice"]]) if l.get("voice") else seen([h / l["file"]]) for l in film.talk(x) if l.get("voice") or l.get("file")], [t_ := film.last_order(p, x, ""), seen(t_[1][1:])][1:] + [t_[0]] if x.get("then") else None, x.get("seconds"), x.get("from")]
            one(s["id"], sent, asked(s))
    return out


def sheetless(p, n):
    """What stops an order from passing: a panel or shot that does not say what has no sheet, and a person or thing without one that is seen twice: it comes out different each time."""
    h, seen, out = PROJECTS / p, {}, []
    if (h / "pages" / f"{n}.json").is_file():
        import manga   # late
        all_ = [(f.stem, q, not q.get("art")) for f in manga.pages(p) for q in manga.panels({"rows": [], **load(f)})]
    else:
        all_ = [(scene(s), s, not s.get("take")) for s in shots(p)]
    for at, q, todo in all_:
        i = f"{at} {q.get('id')}"
        if at == str(n) and todo and not isinstance(q.get("guessed"), list):
            out.append(f'{i}: "guessed" lists who and what is seen and has no sheet, drawing or photo with it; [] when all have')
        for x in {str(x).strip().lower() for x in (q.get("guessed") if isinstance(q.get("guessed"), list) else [])}:
            seen.setdefault(x, []).append((i, at == str(n) and todo))
    return out + [f"{x} is in {' and '.join(i for i, _ in w[:4])} without a sheet: arty draws it first, then every panel still to be drawn names it" for x, w in seen.items() if len(w) > 1 and any(t for _, t in w)]


def unread(p, n, i):
    """Why this panel or shot may not be drawn yet: its order was not read by somebody else, or was refused. "" when it may."""
    was = pieces(p, n).get(i)
    r = next((r for r in reversed(lines(book(p, "order:"))) if r["item"] == f"order:{n}" and (r.get("pieces") or {}).get(i) == was), None)
    if not r:
        return f"nobody has read the order of {i} as it is now (order:{n})"
    return "" if r["grade"] in PASS else f"order:{n} has grade {r['grade']}: {r['why'][:300]}"


def ordered(p, n, only):
    for i in only:
        if w := unread(p, n, i):
            raise No(f"shut: {w}. A fresh matchy or picky who did not write it reads it beside the script, sketch or source: manga.py order or film.py prompt shows what is sent; grade.py ask order:{n}; grade.py give {p} order:{n} .. --by matchy")


def joined(h, takes):
    """The part of the cut that shows these takes, with its sounds, counted from its own beginning: another scene may move without touching it."""
    if not (h / "edit.json").is_file():
        return None
    import cutting   # late: only a cut needs it
    e = load(h / "edit.json")
    at, end = cutting.starts(e)
    mine = [k for k, c in enumerate(e["clips"]) if c.get("file") in takes]
    if not mine:
        return None
    a, b = at[mine[0]], [*at, end][mine[-1] + 1]
    return [e["clips"][mine[0]:mine[-1] + 1], [{**x, "at": round(x["at"] - a, 2)} for x in e.get("sounds") or [] if a <= x.get("at", 0) < b]]


def now(p, i, f=None, used=False):
    """The sum of what the item is at this moment, "" when it does not exist."""
    h, k, n = PROJECTS / p, kind(i), i.partition(":")[2]
    if "/" in i:
        d = lib.home(i) / "draft"
        if used or not d.exists():   # used: what the shots take, the approved version; a new draft beside it shuts nothing
            e = lib.home(i) / "asset.json"
            v = load(e)["current"] if e.is_file() else None
            d = lib.home(i) / f"v{v:03d}" if v else d
        return lib.fingerprint(d)[:16] if (d / "data.json").is_file() else ""
    if k == "script":
        return sha(" ".join((h / "script.md").read_text("utf-8").split()).encode()) if (h / "script.md").is_file() else ""
    if k == "order":
        x = pieces(p, n)
        return sha(json.dumps(x, sort_keys=True).encode()) if x else ""
    if k in ("name", "page"):
        g = h / "pages" / f"{n}.json"
        return sha(json.dumps(inked(load(g)) if k == "page" else bare(load(g)), sort_keys=True).encode()) if g.is_file() else ""
    if k == "scene":
        t = {s["id"]: s.get("take") for s in shots(p) if scene(s) == n}
        return sha(json.dumps([t, joined(h, set(t.values()))], sort_keys=True).encode()) if t and all(t.values()) else ""
    f = h / f if f else None
    return sha(f.read_bytes()) if f and f.is_file() else ""


# ---- gates: what stays shut and why
def last(p, i):
    return next((r for r in reversed(lines(book(p, i))) if r["item"] == i), None)


def lacks(p, i, used=False):
    """"" when it passed as it is now, else why it is shut."""
    if "/" in i and (used or not (lib.home(i) / "draft").exists()) and (lib.home(i) / "asset.json").is_file():
        e = load(lib.home(i) / "asset.json")
        if (v := e["versions"].get(str(e["current"])) or {}).get("owner_said") and not v.get("test"):
            return ""
    rs = [r for r in lines(book(p, i)) if r["item"] == i]
    if not rs:
        return f"{i} has no grade"
    r = rs[-1]
    here = [x for x in rs if x["of"] == now(p, i, x.get("file"), used)]
    if not here:
        return f"{i} has changed since its grade {r['grade']}"
    no = max((k for k, x in enumerate(here) if x["grade"] not in PASS), default=-1)
    yes = {x["by"] for x in here[no + 1:]}
    if not yes:
        return f"{i} has grade {here[no]['grade']}: {here[no]['why'][:160]}"
    if (no >= 0 or kind(i) in TWO) and len(yes) < 2 and not any(x.startswith("owner") for x in yes):
        return f"{i} passed once ({', '.join(yes)}); it needs a second judge who does not know the first answer" + (", for it was refused as it stands" if no >= 0 else "")
    return ""


def shut(p, why):
    if why:
        raise No(f"shut: {why}. A fresh picky who did not make it grades it: grade.py ask, grade.py give {p} <item> .. --beside <real work>")


def first_shot(p):
    """The shot whose take was graded as pilot."""
    m = re.match(r"(.+?)-v\d+", Path((last(p, "pilot") or {}).get("file", "")).name)
    return m[1].lower() if m else ""


def asked_for(p, s):
    """The step's name when this kind of work has it and nobody left it out, else nothing: no grade is asked for a step that is not there."""
    import place   # late: it needs this one
    d = load(PROJECTS / p / "project.json")
    return () if d.get("form") and (s not in place.steps(d) or s in d.get("skipped", {})) else (s,)


def before_shot(h, x):
    """Before anything is drawn or filmed for a shot. h: the folder of the work."""
    if not on(h):
        return
    p = code(h)
    ss = shots(p)
    for i in (*asked_for(p, "script"), *(x.get("assets") or []), *([f"radio:{scene(x)}"] if lib.talk(x) and asked_for(p, "radio") else [])):
        shut(p, lacks(p, i, used=True))
    ordered(p, scene(x), [x["id"]])
    if asked_for(p, "pilot") and (w := lacks(p, "pilot")) and x["id"].lower() != first_shot(p):   # the refused first shot itself is the one to mend
        if other := [s["id"] for s in ss if s["id"] != x["id"] and (s.get("still") or s.get("take") or any((h / "stills").glob(f"{s['id']}-*.png")) or any((h / "takes").glob(f"{s['id']}-v*.mp4")))]:
            raise No(f"shut: {w}. {other[0]} is the first shot: finish it, final and sound too, and have it graded beside a real scene before a second one is begun")
    for n in dict.fromkeys(scene(s) for s in ss):
        if n == scene(x):   # later ones never shut an earlier one: both refused, neither could be mended
            break
        if now(p, f"scene:{n}"):
            shut(p, lacks(p, f"scene:{n}"))


def before_panel(h, n, assets=(), only=()):
    if not on(h):
        return
    p = code(h)
    import manga   # late: it needs this one
    for i in (*asked_for(p, "script"), *assets, *([f"name:{n}"] if asked_for(p, "names_pass") else [])):
        shut(p, lacks(p, i, used=True))
    ordered(p, n, only)
    for q in manga.pages(p):
        if q.stem == str(n):
            break
        if (ps := manga.panels(manga.page(p, q.stem))) and all(x.get("seen_by") for x in ps):
            shut(p, lacks(p, f"page:{q.stem}"))


# ---- grades: giving, listing
def asks(p, k):
    return STUDY if k == "script" and p and load(PROJECTS / p / "project.json").get("study_of") else ASK.get(k)


def give(p, i, text, beside, by, file=None, said=None, blind=""):
    if not (PROJECTS / p / "project.json").is_file():
        raise No(f"no project {p}")
    k = kind(i)
    q = asks(p, k) or (OTHER if "/" in i else None)
    if not q or (k in ("radio", "name", "page", "scene", "order")) != (":" in i):
        raise No(f"no item '{i}': see grade.py")
    if by == "owner":
        import film   # late: the owner's words are checked in one place
        by = f"owner: {film.owners(['--owner-said', said or ''], re.sub(r'(^|;)\s*bad\b', r'\1 no', text))}" if said else ""
    elif by.rstrip("-0123456789") not in ("picky", "matchy"):
        by = ""
    if not by:
        raise No("--by picky, --by matchy, or --by owner --owner-said \"<their words>\": nobody grades their own work")
    if by == called(((load(PROJECTS / p / "project.json").get("working") or {}).get(i) or {}).get("by")):
        raise No(f"{by} made this: another one grades it")
    b = Path(beside)
    ours = b.exists() and any(r.resolve() in b.resolve().parents for r in (PROJECTS, LIB))
    if ours or not b.is_file() and not (k in ("script", "name", "order") and len(beside.split()) >= 3):
        raise No("--beside: the file of a real work, not one of ours" + (", or its title and place in words" if k in ("script", "name", "order") else ""))
    if k in ("radio", "pilot") and not file:
        raise No(f"{k}: --file <ours, path in the project>")
    if k == "radio" and Path(file).suffix.lower() not in (".wav", ".flac", ".mp3", ".m4a", ".ogg") or k == "pilot" and not re.fullmatch(r".+-v\d+.*\.(mp4|mov|mkv)", Path(file).name, re.I):
        raise No(f"{k}: --file is " + ("the sound file of the whole scene" if k == "radio" else "the finished take, <shot>-v<n>.mp4"))
    of = now(p, i, file)
    if not of:
        raise No(f"{i} is not there yet" + (", or a shot of it has no passed take" if k == "scene" else ""))
    r = [x.strip() for x in text.split(";") if x.strip()]
    if len(r) != len(q) or not all(re.match(r"(yes|no|bad|unsure)\b.*@ ?\w.*\w \S", x, re.S) for x in r):
        raise No(f"{len(q)} answers wanted, split by ';', each yes, no, bad or unsure with its @place and what is there: " + " | ".join(q))
    if k == "order" and all(x.startswith("yes") for x in r) and (w := sheetless(p, i.partition(":")[2])):
        raise No("this order cannot pass: " + "; ".join(w))
    if odd := [x for x in r if x.startswith("unsure") or x.startswith("yes") and gate.doubt(x)]:
        raise No(f"nothing recorded. Unsure, or a yes with a doubt in it: make the test that settles it, else it is a no: {odd[0]}")
    if odd := [x for x in r if not x.startswith("yes") and "->" not in x]:
        raise No(f"say how it is mended, no @place <fault> -> <cure>: {odd[0]}")
    b2 = [x.strip() for x in blind.split(",") if x.strip()]
    if b2 and (len(b2) != 2 or not set(b2) <= {"won", "tie", "lost"}):
        raise No("--blind \"won|tie|lost, won|tie|lost\": once in each order")
    g = "D" if any(x.startswith("bad") for x in r) else "C" if any(x.startswith("no") for x in r) else "A" if b2 and "lost" not in b2 and (k not in EAR or by.startswith("owner")) else "B"
    if g in PASS and k != "order" and not by.startswith("owner") and any(x["by"] == by and x["grade"] not in PASS for x in lines(book(p, i)) if x["item"] == i):
        raise No(f"{by} named the faults of {i} before: a fresh judge passes it (picky-2, picky-3)")
    why = ("" if k not in EAR or by.startswith("owner") else "measured, NOT HEARD: ") + "; ".join(x for x in r if g in PASS or not x.startswith("yes"))
    row = {"t": round(time.time()), "kind": k, "item": i, "grade": g, "by": by, "beside": beside, "blind": b2, "why": why, "answers": r, "of": of, "project": p, **({"pieces": pieces(p, i.partition(":")[2])} if k == "order" else {}), **({"file": file} if file else {})}
    with lib.locked("grades"):
        f = book(p, i)
        f.parent.mkdir(parents=True, exist_ok=True)
        with f.open("a", encoding="utf-8", newline="\n") as h:
            h.write(lib.broken(f) + json.dumps(row, ensure_ascii=False) + "\n")
    if g not in PASS:
        import learn
        learn.signal("defect", f"{k} graded {g}: {why[:300]}", "grade.py give", who=by[:12], run=p)
    return g, why


def items(p):
    """What this work has by now, in the order of making."""
    h, d = PROJECTS / p, load(PROJECTS / p / "project.json")
    ss = shots(p)
    out = [*(["script"] if (h / "script.md").is_file() and asked_for(p, "script") else []), *sorted(d.get("assets") or {})]
    out += [f"radio:{n}" for n in dict.fromkeys(scene(s) for s in ss if lib.talk(s))] if asked_for(p, "radio") else []
    out += [f"order:{n}" for n in dict.fromkeys(scene(s) for s in ss if not s.get("take"))]
    if ss and asked_for(p, "pilot"):
        out.append("pilot")
    out += [f"scene:{n}" for n in dict.fromkeys(map(scene, ss)) if now(p, f"scene:{n}")]
    for f in sorted((h / "pages").glob("*.json")):
        import manga
        ps = manga.panels({"rows": [], **load(f)})
        out += [*([f"name:{f.stem}"] if asked_for(p, "names_pass") else []), *([f"order:{f.stem}"] if any(not x.get("art") for x in ps) else []), *([f"page:{f.stem}"] if ps and all(x.get("seen_by") for x in ps) else [])]
    return out


def open_(p):
    return [w for i in items(p) if (w := lacks(p, i, used=True))] if on(PROJECTS / p) else []


def table(p):
    """[(kind, item, grade, why, beside, by, time, void)], the newest of each item."""
    out = []
    for i in dict.fromkeys([*items(p), *(r["item"] for r in lines(PROJECTS / p / "grades.jsonl"))]):
        if r := last(p, i):
            out.append((r["kind"], i, r["grade"], r["why"], r["beside"], r["by"], r["t"], r["of"] != now(p, i, r.get("file"))))
    return out


# ---- command line
def main(a):
    o = {}
    for k in ("--beside", "--by", "--file", "--owner-said", "--blind"):
        if k in a[:-1]:
            j = a.index(k)
            o[k] = a[j + 1]
            del a[j:j + 2]
    if len(a) in (2, 3) and a[0] == "ask":
        if a[2:] and not (PROJECTS / a[2] / "project.json").is_file():
            raise No(f"no project {a[2]}")
        print("\n".join(f"{n}. {x}" for n, x in enumerate(asks(a[2] if a[2:] else "", kind(a[1])) or OTHER, 1)))
    elif len(a) == 4 and a[0] == "give":
        g, why = give(a[1], a[2], a[3], o.get("--beside", ""), o.get("--by", ""), o.get("--file"), o.get("--owner-said"), o.get("--blind", ""))
        print(f"{a[2]}: {g}. " + (lacks(a[1], a[2]) or "the next step is open"))
    elif len(a) == 2 and a[0] in ("open", "table"):
        if not (PROJECTS / a[1] / "project.json").is_file():
            raise No(f"no project {a[1]}")
        if a[0] == "open":
            w = open_(a[1])
            print("\n".join(w) or "nothing waits for a grade")
            return 1 if w else 0
        print("\n".join(f"{g}{' VOID' if v else ''}  {i}  beside {b}: {why[:160]} ({by})" for _, i, g, why, b, by, _, v in table(a[1])) or "no grades yet")
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    try:
        import owner
        sys.exit(main(crew_args(owner.enter("grade.py", sys.argv[1:]))))
    except No as e:
        import learn
        learn.refused(e)
        sys.exit(1)
