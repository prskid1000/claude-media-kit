"""gate: what still stands between a cut and the outside, what changed since somebody said yes, and what differs between two cuts.
Usage: python -X utf8 gate.py open <project> [<name>]       every open point before film.py deliver: faults, questions, disputes, gates, rules, takes nobody passed. deliver refuses while one is left
       python -X utf8 gate.py stale <project>               takes passed for a shot that has changed since: they need a new look, or a new take
       python -X utf8 gate.py changes <project> <n> <m> [<name>]     cut n against cut m: clips, lengths, sounds, titles. For "change only this": anything else in the list is a mistake
       python -X utf8 gate.py verdict <project> <file> "concept +1 @p3 why; emotion +1 @p7 why; craft 0 why; new 0 why; stays 0 why" --strong "@p1 ..; @p4 ..; @p7 .." --unseen "<what you could not judge>" --by picky [--rules "R1 yes @p2 .."] | --owner-said "<words>"
                 the whole work, when it is no film: a book, scroll, song, poster. @p3 a page, @0:12 a second, @title a place. For a film: film.py verdict
       python -X utf8 gate.py release <project> <file> ...     books, songs, posters, trailers' pictures as clean copies in release/: judged, no open point, without our prompts in them, marked as made with AI, with a list of their sums
       python -X utf8 gate.py step "<what must be done before every release>" --owner-said "<words>" | steps | unstep <n> --owner-said "<words>"     the owner's own steps, for all productions
       python -X utf8 gate.py did <project> <n> "<what was done, where to see it>" --by <role>     one of these steps is done for this production; without it nothing leaves
       python -X utf8 gate.py phone <file>          puts a finished file on the owner's phone (adb, already paired) and opens it: small screen, real speaker
Files: reads projects/<name>/; writes <file>.verdict.json beside the judged file, release/ and release/list.json; .state/steps.json.
Exit codes: 0 nothing open, 1 something is, 2 usage.
Sections: L171-251 verdict · L252-350 release · L351-487 compare"""
import hashlib, json, re, shutil, sys, zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib import No, PROJECTS, lines, load, patient, save, who as called, crew_args   # noqa: E402

JUDGED = ("action", "camera", "look", "sound", "line", "cuts", "clothes", "words", "pictures", "assets", "questions", "sides")   # what a take is judged against; not: where the cut begins, notes
STILL = ("first", "assets", "clothes", "look", "sides", "questions")   # a first picture; the last one also "then"
PANEL = ("shot", "picture", "assets", "clothes", "look", "questions")
POINTS = ("concept", "emotion", "craft", "new", "stays")
NOTE = "Made with AI: generated pictures, voices and music"   # in the tags of everything that leaves the house
LEAK = re.compile(r"class_type|\\*\"(?:prompt|workflow)\\*\"", re.I)   # a ComfyUI graph in the tags of a file
BUT = re.compile(r"\b(but|except|although|though|however|apart from|slightly|a bit|almost|nearly|cannot tell|can't tell|could not|couldn't|not (?:tested|seen|checked|visible|sure|judged))\b", re.I)


def doubt(t):
    """"yes, but her hand has six fingers" is no yes. "She turns, but does not speak, as asked" is one."""
    last = list(BUT.finditer(t := re.sub(r"\b(almost|nearly|slightly) (at|before|after|to the end)\b", "", t, flags=re.I)))[-1:]
    asked = r"as (asked|written|planned|wanted|in the (script|shot|board|picture))\b"
    after = t[last[0].start():] if last else ""
    return bool(last) and (not re.search(r"\b" + asked, after, re.I) or bool(re.search(r"(\bnot|n't|\bnever|\bhardly|\bbarely|\bless)(\s+\w+){0,3}\s+" + asked, after, re.I)))   # it excuses only what stands before it: "as asked, but her hand ..." is a doubt


def shown(p, x, keys=JUDGED):
    """One number for what a shot asks for, with the versions of its people and places."""
    pins = load(PROJECTS / p / "project.json").get("assets", {})
    return hashlib.sha256(json.dumps([{k: x[k] for k in keys if x.get(k)}, {a: pins.get(a) for a in x.get("assets") or []}], sort_keys=True).encode()).hexdigest()[:12]


def stale(p):
    out = []
    for f in sorted((PROJECTS / p / "shots").glob("*.json")):
        x = load(f)
        if x.get("take") and x.get("of") and x["of"] != shown(p, x):
            out.append(f"{f.stem}: {x['take']} was passed for this shot as it was before; its words, questions or assets have changed since: film.py pick again, or a new take")
        for pic, was in (x.get("of_pictures") or {}).items():
            if pic in (x.get("still"), x.get("end")) and was != shown(p, x, STILL if pic == x.get("still") else (*STILL, "then")):
                out.append(f"{f.stem}: the picture {pic} was passed for other words or assets: judge it again, or a new one")
    for f in sorted((PROJECTS / p / "pages").glob("*.json")):
        for q in (q for r in [*load(f).get("rows", []), {"panels": load(f).get("insets", [])}] for q in r.get("panels", [])):
            if q.get("art") and q.get("of") and q["of"] != shown(p, q, PANEL):
                out.append(f"page {f.stem} {q.get('id')}: {q['art']} was passed for this panel as it was before: manga.py pick again, or draw it anew")
    return out


def files(e):
    """Every file a cut names, in order, once."""
    out = []
    def walk(x):
        if isinstance(x, dict):
            for k, v in x.items():
                if isinstance(v, str) and re.search(r"\.\w{2,5}$", v) and k not in ("text", "note"):
                    out.append(v)
                walk(v)
        elif isinstance(x, list):
            for v in x:
                walk(v)
    walk(e)
    return list(dict.fromkeys(out))


def sources(h, e):
    """{file: its sum} of everything the cut was made from."""
    out = {}
    for n in files(e):
        if (f := h / n).is_file():
            with f.open("rb") as b:
                out[n] = hashlib.file_digest(b, "sha256").hexdigest()[:16]
    return out


def loose(p, name="edit"):
    """Clips in the cut that are not the take their shot was passed with."""
    out, h = [], PROJECTS / p
    for c in load(h / f"{name}.json").get("clips", []):
        s, f = c.get("shot"), str(c.get("file") or "")
        g = h / "shots" / f"{s}.json"
        if s and f.startswith("takes/") and g.is_file():
            t = load(g).get("take")
            base = lambda x: re.sub(r"[.-](up|final|fixed)[\w-]*(?=\.\w+$)", "", str(x))   # an upscaled or repaired copy of that take
            if base(t) != base(f) or not t:
                out.append(f"{s}: the cut uses {f}, " + (f"passed is {t}" if t else "nobody has passed a take of it"))
    return out


def print_(f):
    with Path(f).open("rb") as h:
        return hashlib.file_digest(h, "sha256").hexdigest()[:16]


def word(d, item, f):
    """The last word of the judges or the owner about exactly this file, by its content: (yes, no or unclear, when it was asked), None without one. An old discussion names no file: its yes counts for the shot, its no for nothing."""
    import film   # late: it brings this one in
    out, mine = [], ""
    for x in d.get("splits", []):
        end, t = str(x.get("end") or ""), x.get("ended") or x.get("at", "")
        if end == "owner":
            a = next((a for a in d.get("asks", []) if a.get("split") == x["n"] and str(a.get("answer") or "").strip()), None)
            end, t = ("yes" if film.agreed(a["answer"]) else "unclear", a.get("answered") or t) if a else ("", t)   # "no problem, keep it" is no plain no
        if not end or not x.get("of") and (item != x["item"] or not end.startswith("yes")):
            continue
        mine = mine or print_(f)
        if x.get("of", mine) == mine:
            out.append((t, x["n"], "yes" if end.startswith("yes") else end, x.get("at", "")))
    clear = [v for v in out if v[2] != "unclear"]
    if clear and max(clear)[2] == "no":   # an unclear answer lifts no refusal
        return max(clear)[2:]
    return max(out)[2:] if out else None


def points(p, name="edit"):
    """Every open point, the ones that stop the delivery."""
    h = PROJECTS / p
    d = load(h / "project.json")
    out = [f"fault {x['n']} is open: {x['text'][:140]}" for x in d.get("faults", []) if not x.get("fixed")]
    out += [f"question {x['n']} waits for the owner: {x['q'][:140]}" for x in d.get("asks", []) if not x.get("answer")]
    out += [f"two judges disagree about {x['item']}: {x['q'][:120]}" for x in d.get("splits", []) if not x.get("end")]
    import manga   # late too
    used = [(f.stem, x.get(k), x.get("seen_by") if k == "take" else x.get("passed", {}).get(x.get(k))) for f in sorted((h / "shots").glob("*.json")) for x in [load(f)] for k in ("still", "end", "take") if isinstance(x.get(k), str)]
    used += [(f"{f.stem}-{q['id']}", q.get("art"), q.get("seen_by")) for f in sorted((h / "pages").glob("*.json")) for q in manga.panels({"rows": [], **load(f)})]
    said = {"no": "ended with no", "unclear": "went to the owner, whose answer is no plain yes"}
    out += [f"{i}: the discussion about {t} {said[v[0]]}, and it is still in use" for i, t, by in used if t and not str(by).startswith("owner") and (h / t).is_file() and (v := word(d, i, h / t)) and v[0] in said]
    import studio   # late: it is the heavier one
    for g in studio.GATES:
        if g in ("storyboard", "rough") and d.get("kind") in ("song", "other") or g == "rough" and d.get("kind") == "manga":   # they have none
            continue
        yes = d.get("approved", {}).get(g)
        if g not in d.get("gates_off", []) and g != "final" and not yes:
            out.append(f"the owner has not said yes to: {g}")
        elif yes and yes.get("of") and g in ("script", "design") and yes["of"] != studio.content(p, g):
            out.append(f"{g} has changed since the owner's yes")
    out += [f"the owner's step {n} before every release is not done: {t}" for n, t in steps().items() if d.get("did", {}).get(n, {}).get("step") != t]
    import story
    ps, by = story.promises(p)
    out += [f"the script promises {k}, no shot shows it: {t[:120]}" for k, t in ps.items() if not by[k]]
    import grade, place
    out += [*grade.open_(p), *place.left(p, late=False)] if grade.on(h) else []
    return out + (loose(p, name) if (h / f"{name}.json").is_file() else []) + stale(p)


def rules(p):
    """The owner's rules. One file had them as one long text, and each letter counted as a rule."""
    r = (p if isinstance(p, dict) else load(PROJECTS / p / "project.json")).get("rules") or []
    if isinstance(r, str):
        try:
            r = json.loads(r)
        except ValueError:
            r = [r]
    return [str(x) for x in (r if isinstance(r, list) else [r])]


def unasked(p, v):
    """Rules the owner gave after the verdict."""
    n = len(rules(p))
    return [] if called(v.get("by")) == "owner" or len(v.get("rules") or {}) >= n else [f"the owner gave {n} rules, the verdict answers {len(v.get('rules') or {})}: judge again with --rules"]


# ---- verdict: the whole work, any kind
def second(t, most):
    """"@1:04" or "@64" as seconds, None without one inside the film."""
    m = re.search(r"@(?:(\d+):)?(\d+(?:\.\d+)?)", t)
    s = int(m[1] or 0) * 60 + float(m[2]) if m else None
    return s if s is not None and s <= most else None


def spot(t, most):
    """Where in a work without seconds: @p3, @title."""
    m = re.search(r"@(p\d+|[a-z][\w-]*)", t, re.I)
    return None if not m or (re.fullmatch(r"p\d+", m[1], re.I) and most and not 1 <= int(m[1][1:]) <= most) else m[1].lower()


def weigh(p, marks, strong, unseen, by, answers, most, where=second):
    """What one viewer who did not make it says. Good everywhere is zero and does not pass (craft picky/verdict)."""
    if by.rstrip("-0123456789") not in ("picky", "matchy"):
        raise No("--by picky or --by matchy: nobody passes their own work, and the owner speaks through --owner-said")
    eg = "@0:04" if where is second else "@p3"
    got, bare = {}, lambda t: re.sub(r"@[\w:.-]+", "", t).strip()
    for x in filter(None, (y.strip() for y in marks.split(";"))):
        m = re.fullmatch(r"(\w+) ([+-]1|0)\b(.*)", x, re.S)
        if not m or m[1] not in POINTS or m[1] in got:
            raise No(f"'{x}': write each of {', '.join(POINTS)} once, as \"concept +1 {eg} why; emotion 0 why; ...\"")
        if not bare(m[3]):
            raise No(f"{m[1]}: say why")
        if m[2] == "+1" and where(m[3], most) is None:
            raise No(f"{m[1]} +1 needs the place that proves it, inside the work: {eg}")
        got[m[1]] = [int(m[2]), m[3].strip()]
    if miss := [x for x in POINTS if x not in got]:
        raise No(f"nothing said about {', '.join(miss)}")
    best = [x.strip() for x in strong.split(";") if x.strip()]
    if not unseen.strip():
        raise No("--unseen \"<what you could not judge: acting by ear, accent, ...>\"")
    want, told = rules(p), {}
    for x in filter(None, (y.strip() for y in answers.split(";"))):
        m = re.fullmatch(r"R?(\d+) (yes|no)\b\W*(.+)", x, re.S | re.I)
        if not m or not 1 <= int(m[1]) <= len(want):
            raise No(f"'{x}': write \"R1 yes {eg} what shows it; R2 no {eg} what breaks it\"")
        told[m[1]] = [m[2].lower(), x.split(None, 2)[2]]
    if miss := [f"R{k}: {r}" for k, r in enumerate(want, 1) if str(k) not in told]:
        raise No(f"the owner's rules need an answer each, --rules \"R1 yes {eg} what shows it; ...\":\n" + "\n".join(miss))
    total = sum(v[0] for v in got.values())
    why = [f"{k} is weak: {v[1]}" for k, v in got.items() if v[0] < 0] + ([f"the sum is {total:+d}, +2 passes: nothing wrong is not enough"] if total < 2 else [])
    why += [f"breaks the owner's rule '{want[int(k) - 1]}': {v[1]}" for k, v in told.items() if v[0] == "no"]
    if len({s for x in best if (s := where(x, most)) is not None and bare(x)}) < 3:
        why.append("fewer than three strengths, each with its own " + ("second" if where is second else "place"))
    return {"pass": not why, "by": by, "marks": got, "strong": best, "rules": told, "unseen": unseen, "why": why}, total


def total_(f):
    with Path(f).open("rb") as b:
        return hashlib.file_digest(b, "sha256").hexdigest()


def inside(p, name):
    h = (PROJECTS / p).resolve()
    f = next((x for x in (h / name, h / "out" / name, Path(name)) if x.is_file()), None)
    if not f or not f.resolve().is_relative_to(h):
        raise No(f"{name}: no such file in the project")
    return f.resolve()


def verdict(p, name, marks, strong, unseen, by, owner=None, answers=""):
    import film, media
    f = inside(p, name)
    out, was = f.with_name(f.name + ".verdict.json"), {}
    if out.is_file():
        was = load(out)
    base = {"sum": total_(f), "before": was.pop("before", []) + ([was] if was else [])}
    if owner is not None:
        if by or marks or strong or unseen:
            raise No("--owner-said stands alone: never together with marks or --by")
        v, t = {"pass": True, "by": "owner", "said": film.yes(owner, f.name) + ("" if film.heard(owner) else " (unconfirmed: these words are in no message of the owner here)")}, 0
    else:
        timed = f.suffix.lower() in (".mp4", ".mkv", ".mov", ".webm", ".wav", ".flac", ".mp3", ".m4a", ".ogg")
        v, t = weigh(p, marks, strong, unseen, by, answers, media.probe(f)["seconds"] if timed else len(list((PROJECTS / p / "pages").glob("*.json"))) if f.suffix.lower() in (".pdf", ".cbz") else 0, second if timed else spot)
    save(out, {**base, **v})
    return v["pass"], "; ".join(v.get("why", [])) or f"passed by {called(v['by'])}" + (f", {t:+d}. Not judged: {unseen}" if called(v["by"]) != "owner" else f": {v['said']}")


# ---- release: clean copies
def listed(p, fs):
    """The exact files that left the house: the owner's last yes counts for these and no others."""
    h = PROJECTS / p
    l = h / "release" / "list.json"
    l.parent.mkdir(exist_ok=True)
    save(l, {**(load(l) if l.is_file() else {}), **{f.relative_to(h).as_posix(): total_(f)[:16] for f in fs}})
    if load(h / "project.json").get("did"):   # the owner's steps count for one release: the next one needs them again
        import studio
        studio.edit(p, lambda d: d.pop("did", None))


def note(p, names):
    """Which file of out/ each name in release/ stands for."""
    import studio   # late
    studio.edit(p, lambda d: d.setdefault("given", {}).update(names))


def pdf_note(f):
    """Our words as a last addition to the file, as the PDF format provides for: nothing before it changes."""
    x = f.read_bytes()
    at, root, size = re.findall(rb"startxref\s+(\d+)", x)[-1:], re.findall(rb"/Root\s+(\d+ \d+ R)", x)[-1:], re.findall(rb"/Size\s+(\d+)", x)[-1:]
    if not (at and root and size):
        raise No(f"{f.name}: this PDF has another build than ours (no plain index at its end), the AI note cannot be added")
    if b"/Encrypt" in x:
        raise No(f"{f.name} is locked with a password, the AI note could not be read in it: save it without")
    n, info = int(size[0]), re.findall(rb"/Info\s+(\d+) (\d+) R", x)[-1:]
    own = re.findall(rb"(?<!\d)%s %s obj(.*?)endobj" % info[0], x, re.S)[-1:] if info else []   # its own title, not the last chapter's
    old = re.findall(rb"/Title\s*(\((?:\\.|[^\\)])*\)|<[0-9A-Fa-f]+>)", own[0])[:1] if own else []
    body = b"\n%d 0 obj\n<< /Subject (%s) /Keywords (AI-generated) %s>>\nendobj\n" % (n, NOTE.encode(), b"/Title " + old[0] + b" " if old else b"")
    start = len(x) + 1
    return body + b"xref\n%d 1\n%010d 00000 n \ntrailer\n<< /Size %d /Root %s /Info %d 0 R /Prev %s >>\nstartxref\n%d\n%%%%EOF\n" % (n, start, n + 1, root[0], n, at[0], len(x) + len(body))


def release(p, names):
    import media, place
    h, fs, to = PROJECTS / p, [inside(p, n) for n in names], {}
    if out := points(p):
        raise No(f"{len(out)} points are open:\n" + "\n".join(out))
    for f in fs:
        v = load(x) if (x := f.with_name(f.name + ".verdict.json")).is_file() else {}
        if f.with_name(f.name + ".cut.json").is_file():
            raise No(f"{f.name} is a film: film.py deliver {p}")
        if f.suffix.lower() in (".webp", ".avif", ".gif", ".tif", ".tiff", ".bmp", ".heic"):
            raise No(f"{f.name}: the AI note cannot be written into this kind of file: save it as png or jpg")
        if v.get("sum") != total_(f):
            raise No(f"nobody has judged {f.name} as it is now: picky looks at all of it, then gate.py verdict {p} {f.name}")
        if not v.get("pass"):
            raise No(f"{f.name} was refused by {called(v.get('by'))}: " + "; ".join(v.get("why", [])))
        if bad := unasked(p, v):
            raise No(f"{f.name}: {bad[0]}")
        to[f] = place.given(p, f.name, [x.name for x in (h / "release").glob("*")])
        if (h / "release" / to[f]).exists():
            raise No(f"release/{to[f]} is there already: give the new one its own name")
    if len({t.lower() for t in to.values()}) < len(fs):
        raise No("two of the files have the same name")
    (h / "release").mkdir(exist_ok=True)
    done = []
    for x in (h / "release").glob("part-*"):   # what a refused run left
        x.unlink()
    for f in fs:
        o, tmp = h / "release" / to[f], h / "release" / ("part-" + f.name)
        if f.suffix.lower() == ".png":
            from PIL import Image, PngImagePlugin
            im, tag = Image.open(f), PngImagePlugin.PngInfo()
            tag.add_text("Comment", NOTE)
            keep = {k: im.info[k] for k in ("dpi", "icc_profile", "transparency") if k in im.info}
            im.load()
            im.info = {}
            im.save(tmp, pnginfo=tag, **keep)
        elif f.suffix.lower() in (".mp4", ".mov", ".mkv", ".webm", ".wav", ".flac", ".mp3", ".m4a", ".ogg"):
            media.ff("-i", f, "-map", "0", "-map_metadata", -1, "-map_metadata:s", -1, "-c", "copy", "-metadata", f"comment={NOTE}", tmp)
        elif f.suffix.lower() == ".pdf":
            tmp.write_bytes(f.read_bytes() + pdf_note(f))
        elif f.suffix.lower() == ".cbz":
            with zipfile.ZipFile(f) as a, zipfile.ZipFile(tmp, "w") as b:
                for i in a.infolist():
                    x = a.read(i)
                    if LEAK.search(x.decode("latin-1")):
                        b.close()
                        tmp.unlink()
                        raise No(f"{f.name}: {i.filename} in it still holds our prompt or workflow")
                    b.writestr(i.filename, x.replace(b"</ComicInfo>", f"<Notes>{NOTE}</Notes></ComicInfo>".encode()) if i.filename == "ComicInfo.xml" else x)
                b.comment = NOTE.encode()
        elif f.suffix.lower() in (".jpg", ".jpeg"):   # a comment segment right behind the head; the picture is not packed again
            x = f.read_bytes()
            tmp.write_bytes(x[:2] + b"\xff\xfe" + (len(NOTE) + 2).to_bytes(2, "big") + NOTE.encode() + x[2:])
        else:
            shutil.copyfile(f, tmp)
        if LEAK.search(tmp.read_bytes().decode("latin-1")):
            tmp.unlink()
            raise No(f"{f.name} still holds our prompt or workflow: save it as png and release that")
        patient(lambda: tmp.rename(o))   # a player or the page may hold it for a moment
        done.append(o)
    listed(p, done)
    note(p, {to[f]: f.name for f in fs})
    return done


# ---- compare: what is small, what changed between two cuts
def steps():
    from engine import STATE
    f = STATE / "steps.json"
    return load(f) if f.is_file() else {}


def step(v, x, said):
    """step or unstep: only with the owner's words."""
    import film
    from engine import STATE
    film.yes(said, x) if said else None
    if not said:
        raise No("only the owner sets a step: --owner-said \"<their words>\"")
    d = steps()
    if v == "step":
        d[str(max([0, *map(int, d)]) + 1)] = x
    elif d.pop(x, None) is None:
        raise No(f"no step {x}")
    STATE.mkdir(parents=True, exist_ok=True)
    save(STATE / "steps.json", d)
    return d


def did(p, n, what, by):
    import studio
    if n not in steps() or len(what.split()) < 4 or not re.fullmatch(r"[a-z]+(-\d+)?", by):
        raise No('did <project> <number of the step> "<what was done, where to see it, four words or more>" --by <role>')
    studio.edit(p, lambda d: d.setdefault("did", {}).update({n: {"what": what, "by": by, "step": steps()[n]}}))


def phone(f):
    import subprocess
    f = Path(f)
    if not f.is_file():
        raise No(f"no file {f}")
    run = lambda *a: subprocess.run(["adb", *a], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=300)
    try:
        ds = [l.split()[0] for l in run("devices").stdout.splitlines()[1:] if l.strip().endswith("device")]
    except (OSError, subprocess.TimeoutExpired):
        raise No("adb does not answer")
    if len(ds) != 1:
        raise No(f"{len(ds)} phones are connected, one is needed: adb connect <address of the phone>")
    to = "/sdcard/Movies/" + re.sub(r"[^A-Za-z0-9._-]", "-", f.name)
    if (r := run("-s", ds[0], "push", str(f), to)).returncode:
        raise No(f"not on the phone: {r.stderr.strip()[-200:]}")
    kind = {".mp4": "video/mp4", ".mp3": "audio/mpeg", ".flac": "audio/flac", ".pdf": "application/pdf", ".png": "image/png", ".jpg": "image/jpeg"}.get(f.suffix.lower(), "*/*")
    run("-s", ds[0], "shell", "am", "start", "-a", "android.intent.action.VIEW", "-d", "file://" + to, "-t", kind)
    return to


def small(p):
    """What nobody must repair, but somebody should have seen before the end."""
    out = []
    for f in sorted((PROJECTS / p / "shots").glob("*.json")):
        x = load(f)
        for q, a in zip(x.get("questions", []), str(x.get("seen") or "").split(";")):
            if q.lower().startswith("nice:") and a.strip().lower().startswith("no"):
                out.append(f"{f.stem}: {q[5:].strip()} -> {a.strip()}")
    return out


def changes(p, a, b, name="edit"):
    h, tag = PROJECTS / p, p if name == "edit" else f"{p}-{name}"
    plan = []
    for n in (a, b):
        f = h / "out" / f"{tag}-v{int(n)}.mp4.cut.json"
        k = load(f) if f.is_file() else {}
        if not k.get("plan"):
            raise No(f"{tag}-v{n}: " + ("no such cut" if not f.is_file() else "cut before versions were kept, nothing to compare"))
        plan.append(k)
    out, (x, y) = [], [k["plan"] for k in plan]
    say = lambda c: ", ".join(f"{k} {json.dumps(v, ensure_ascii=False)}" for k, v in c.items())
    for kind, key in (("clips", lambda c: c.get("shot") or c.get("file") or c.get("card") or "clip"), ("sounds", lambda c: c.get("file", "sound")), ("titles", lambda c: c.get("text", "title")), ("overlays", lambda c: c.get("file", "overlay"))):
        def named(cs):
            seen, r = {}, {}
            for c in cs or []:
                k = str(key(c))
                seen[k] = seen.get(k, 0) + 1
                r[k + (f" ({seen[k]})" if seen[k] > 1 else "")] = c
            return r
        u, v = named(x.get(kind)), named(y.get(kind))
        out += [f"- {kind[:-1]} {k} is gone" for k in u if k not in v] + [f"+ {kind[:-1]} {k} is new: {say(v[k])}" for k in v if k not in u]
        for k in (k for k in u if k in v and u[k] != v[k]):
            out.append(f"~ {kind[:-1]} {k}: " + "; ".join(f"{z} {json.dumps(u[k].get(z), ensure_ascii=False)} -> {json.dumps(v[k].get(z), ensure_ascii=False)}" for z in dict.fromkeys([*u[k], *v[k]]) if u[k].get(z) != v[k].get(z)))
        if [k for k in u if k in v] != [k for k in v if k in u]:
            out.append(f"~ the order of the {kind} is another one")
    out += [f"~ {k}: {json.dumps(x.get(k), ensure_ascii=False)} -> {json.dumps(y.get(k), ensure_ascii=False)}" for k in dict.fromkeys([*x, *y]) if k not in ("clips", "sounds", "titles", "overlays") and x.get(k) != y.get(k)]
    s, t = (k.get("sources", {}) for k in plan)
    return out + [f"~ {k} has the same name and other content" for k in s if k in t and s[k] != t[k]]


def main(a):
    if len(a) in (2, 3) and a[0] == "open":
        out = points(*a[1:])
        print("\n".join([*(f"OPEN {x}" for x in out), *(f"small: {x}" for x in small(a[1]))]) or "nothing is open")
    elif len(a) == 2 and a[0] == "stale":
        out = stale(a[1])
        print("\n".join(out) or "every passed take fits its shot")
    elif len(a) in (4, 5) and a[0] == "changes":
        print("\n".join(changes(*a[1:])) or "the two cuts are the same")
        return 0
    elif a[:1] == ["release"] and len(a) > 2:
        print(*release(a[1], a[2:]), sep="\n")
        return 0
    elif a == ["steps"]:
        print("\n".join(f"{n}: {t}" for n, t in steps().items()) or "the owner has no steps of their own")
        return 0
    elif len(a) == 4 and a[0] in ("step", "unstep") and a[2] == "--owner-said":
        print("\n".join(f"{n}: {t}" for n, t in step(a[0], a[1], a[3]).items()) or "no step left")
        return 0
    elif len(a) == 6 and a[0] == "did" and a[4] == "--by":
        did(a[1], a[2], a[3], a[5])
        print("noted")
        return 0
    elif len(a) == 2 and a[0] == "phone":
        print(f"on the phone: {phone(a[1])}")
        return 0
    elif a[:1] == ["verdict"] and len(a) > 3:
        val = lambda k: a[a.index(k) + 1] if k in a[:-1] else ""
        ok, t = verdict(a[1], a[2], "" if a[3].startswith("--") else a[3], val("--strong"), val("--unseen"), val("--by"), val("--owner-said") if "--owner-said" in a else None, val("--rules"))
        print("PASS" if ok else "REFUSED", t)
        return 0 if ok else 1
    else:
        print(__doc__)
        return 2
    return 1 if out else 0


if __name__ == "__main__":
    try:
        import owner
        sys.exit(main(crew_args(owner.enter("gate.py", sys.argv[1:]))))
    except No as e:
        import learn
        learn.refused(e)
        sys.exit(1)
