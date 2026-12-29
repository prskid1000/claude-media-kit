"""story: one production as a whole: what happened, what is next, what a change touches, what was decided and why, and named states to go back to.
Usage: python -X utf8 story.py next <project>                    each shot or panel that is not finished, with its next step, read from the files; then the whole work
       python -X utf8 story.py line <project> [n] [--about s03]  the last n steps in order: jobs, answers, messages, cuts, the owner's words, decisions
       python -X utf8 story.py time <project>                    where the hours went: GPU, tries and waiting, shot by shot
       python -X utf8 story.py cost [<project>]                  graphics minutes for each finished second or page, and how much of it was refused; without a name: all productions side by side
       python -X utf8 story.py touches <project> <what>          before a change: a shot, line, picture, sound or asset id, and every shot, page, cut and language that uses it
       python -X utf8 story.py decide <project> "<what>" --why "<why>" --by <role> [--assumed]     a choice the next one must not undo by accident; --assumed: taken for granted, the owner sees it
       python -X utf8 story.py brief <project>                   for the owner, in plain words: open questions, what we assumed, what only an ear or eye of theirs can judge
       python -X utf8 story.py table <project>                   every version (language x shape): made, judged, delivered, out of date
       python -X utf8 story.py covered <project>                 the promises of script.md, lines "S1: she never takes off the ring": which shot shows each ("proves": ["S1"] in a shot)
       python -X utf8 story.py fields <project> [<shot, page or panel> ...] [--fields action,camera,line.text]     fields of many shots or panels in one short list; without --fields: which fields each has
       python -X utf8 story.py set <project> <shot or panel> <field>=<value> ... --by <role>     changes fields of the plan (value may be JSON; line.text=...; "field=" takes it out), then says what lint finds. What judges write is not set here
       python -X utf8 story.py fact <project> <type> <who> <shot or page> "<what is true from there on>"     type: look, clothes, prop, place, wound, knows, time, sound · facts <project> [<who>]     all of them, and what is wrong in the list
       python -X utf8 story.py mark <project> <name> | marks <project> | back <project> <name>     keeps all plans under a name; back puts the plans back (after marking the present ones). Takes, approvals, rules and questions stay
Files: reads projects/<name>/ and .state/*.jsonl; writes "decisions" in project.json and .state/wip/<name>/mark-*.
Exit codes: 0 ok, 1 refused or something uncovered, 2 usage.
Sections: L37-120 history · L121-201 cost · L202-253 next · L254-283 touches · L284-324 facts of one work · L325-407 fields · L408-442 decisions · L443-481
versions · L482-549 marks · L550-607 command line"""
import datetime, json, re, shutil, sys, time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib import No, PROJECTS, broken, code, lines, load, save, who as called, crew_args   # noqa: E402
import care, gate, place, render, tune   # noqa: E402

role = lambda t: called(re.sub(r"-\d+$", "", str(t or "")))
PLANS = (".json", ".jsonl", ".md", ".txt", ".abc", ".srt")
STAYS = ("approved", "crew_passed", "rules", "asks", "splits", "faults", "decisions", "gates_off", "working", "did")   # going back never takes back a word


def home(p):
    if not (PROJECTS / p / "project.json").is_file():
        raise No(f"no production {p}")
    return PROJECTS / p


# ---- history: one line out of every record
def stamp(v):
    if isinstance(v, (int, float)):
        return float(v)
    try:
        return datetime.datetime.fromisoformat(str(v)).timestamp()
    except ValueError:
        return 0.0


def item_of(f):
    """s03-v2.mp4 -> s03; 001-p1-v3.png -> 001-p1."""
    return re.sub(r"(-(end|final|up))*(-v\d+)?(-(end|final|up))*(\.\w+)*$", "", Path(f).name)


def made(p):
    """Finished jobs whose result lies in this production."""
    h, out = str(home(p).resolve()).lower(), []
    for r in tune.rows("jobs.jsonl"):
        fs = [Path(m) for m in r.get("made") or [] if str(m).lower().startswith(h + "\\") or str(m).lower().startswith(h + "/")]
        if fs:
            out.append({**r, "files": fs})
    return out


def events(p):
    h, d, out = home(p), load(home(p) / "project.json"), []
    add = lambda t, who, text, item="": out.append((stamp(t), called(who), item, " ".join(str(text).split())))
    js = made(p)
    ids = {j["id"]: j for j in js}
    for j in js:
        add(j["at"], "gpu", f"{j['tag']} {j['files'][0].relative_to(h).as_posix()} in {j['seconds']:.0f} s", item_of(j["files"][0]))
    for v in tune.rows("verdicts.jsonl"):
        if v["job"] in ids and v.get("at"):
            f = ids[v["job"]]["files"][0]
            add(v["at"], called(v.get("by")) or "judge", f"{'PASSED' if v['pass'] else 'refused'} {f.name}" + (f": {v['why']}" if v.get("why") else ""), item_of(f))
    for j in render.jobs():
        if j["project"] == p and j["state"] == "failed" and j.get("ended"):
            add(j["ended"], "queue", f"job {j['id']} failed: {j.get('why', '')}", j["shot"])
    for m in tune.rows("mail.jsonl"):
        if m.get("project") == p:
            add(m["at"], m["from"], f"to {called(m['to'])}: {m['text']}")
    for g, a in d.get("approved", {}).items():
        add(a["on"], "OWNER", f"yes to {g}: {a.get('owner_said', '')}")
    for g, a in d.get("crew_passed", {}).items():
        add(a["on"], called(a["by"]), f"passed {g}: {a['why']}")
    for x in d.get("faults", []):
        if x.get("on"):
            add(x["on"], called(x.get("by", "")), f"fault {x['n']} closed: {x['text']} -> {x.get('proof', '')}")
    for x in d.get("decisions", []):
        add(x["on"], called(x["by"]), f"{'assumed' if x.get('assumed') else 'decided'}: {x['what']}, because {x['why']}")
    for x in d.get("splits", []):
        if x.get("ended"):
            add(x["ended"], called(x.get("by", "")) or "judge", f"discussion {x['n']} " + (f"given up: {x['conceded']}" if x.get("conceded") else f"ended: {x['end']}"), x["item"])
    for f in (h / "out").glob("*.verdict.json"):
        v = load(f)
        add(f.stat().st_mtime, called(v.get("by", "")), f"{'PASSED' if v.get('pass') else 'refused'} the whole {f.name[:-13]}" + (": " + "; ".join(v.get("why", [])) if not v.get("pass") else ""))
    for f in (h / "out").glob("*.cut.json"):
        add(f.stat().st_mtime, "cutty", f"cut {f.name[:-9]}")
    return sorted(out)


def line(p, n=40, about=""):
    r = [e for e in events(p) if not about or about in e[2] or about in e[3]]
    return "\n".join(f"{time.strftime('%d %b %H:%M', time.localtime(t))}  {who}: {text[:220]}" for t, who, _, text in r[-n:])


def times(p):
    js, g = made(p), {}
    for j in js:
        x = g.setdefault(item_of(j["files"][0]), {"gpu": 0, "tries": 0, "first": stamp(j["at"]) - j["seconds"], "last": 0})
        x["gpu"] += j["seconds"]
        x["tries"] += 1
        x["last"] = max(x["last"], stamp(j["at"]))
    if not g:
        return "nothing was made yet"
    all_ = sum(x["gpu"] for x in g.values())
    asks = [a for a in load(home(p) / "project.json").get("asks", []) if a.get("at") and a.get("answered")]
    out = [f"GPU {all_ / 3600:.1f} h in {len(js)} jobs, from {time.strftime('%d %b %H:%M', time.localtime(min(x['first'] for x in g.values())))} to {time.strftime('%d %b %H:%M', time.localtime(max(x['last'] for x in g.values())))}"]
    if asks:
        out.append(f"waited for the owner: {sum(stamp(a['answered']) - stamp(a['at']) for a in asks) / 3600:.1f} h")
    return "\n".join(out + [f"{k}: {x['gpu'] / 60:.0f} min GPU, {x['tries']} tries, {(x['last'] - x['first']) / 3600:.1f} h from first to last" for k, x in sorted(g.items(), key=lambda y: -y[1]["gpu"])[:15]])


# ---- cost: what a finished second or page took
def finished(h):
    """(amount, "s" or "pages") of what is finished: the newest cut that is no animatic, else pages whose every panel has its drawing; (0, "") when nothing is."""
    import measure   # late
    cuts = [f for x in (h / "out").glob("*.cut.json") if "animatic" not in x.name and (f := x.with_name(x.name[:-9])).is_file()]
    if cuts:
        return measure.seconds(max(cuts, key=lambda f: f.stat().st_mtime)), "s"
    done = 0
    for f in h.glob("pages/*.json"):
        try:
            ps = load(f).get("panels") or []
        except ValueError:
            continue
        done += bool(ps) and all(isinstance(q, dict) and q.get("art") for q in ps)
    return done, "pages" if done else ""


def spent(p):
    """The figures of one production, None when no job of it is on record."""
    js, v = made(p), tune.verdicts()
    if not js:
        return None
    g = {"passed": 0, "refused": 0, "open": 0}
    for j in js:
        g[{True: "passed", False: "refused"}.get(v.get(j["id"]), "open")] += j["seconds"] / 60
    d = load(home(p) / "project.json")
    wait = sum(max(0, stamp(a["answered"]) - stamp(a["at"])) for a in d.get("asks", []) if a.get("at") and a.get("answered")) / 3600
    n, unit = finished(home(p))
    return {"kind": d.get("kind", ""), "gpu": sum(g.values()), **g, "jobs": len(js), "things": len({item_of(j["files"][0]) for j in js}), "wait": wait, "n": n, "unit": unit, "tokens": wrote(p)}


def wrote(p):
    """Thousand tokens the agents of this production wrote in the 8 days the page keeps; one that worked for two productions counts half for each. None: not counted."""
    import mail   # late
    try:
        book = load(tune.STATE / "tokens.json")
    except (OSError, ValueError):
        return None
    out = 0
    for f, b in book.items():
        if p in (w := set(mail.works(re.split(r"[\\/]", f)[-1].removeprefix("agent-").removesuffix(".jsonl")))):
            out += sum(c[2] for c in b["hours"].values()) / len(w)
    return out / 1000 or None


def cost(p):
    home(p)   # refuses a name nobody has
    x = spent(p)
    if not x:
        return "nothing was made yet"
    pc = lambda k: f"{x[k]:.0f} min {k if k != 'open' else 'judged by nobody'} ({100 * x[k] / max(x['gpu'], 1e-9):.0f}%)"
    out = [f"{x['gpu']:.0f} min of the graphics card in {x['jobs']} jobs for {x['things']} different things ({x['jobs'] / x['things']:.1f} each)", ", ".join(map(pc, ("passed", "refused", "open")))]
    if x["n"]:
        out.append(f"finished: {x['n']:.0f} {x['unit']}, so {x['gpu'] / x['n']:.1f} min for each {'second' if x['unit'] == 's' else 'page'}")
        like = [(q, y["gpu"] / y["n"]) for q in PROJECTS.homes() if q != p and (y := quiet(q)) and y["kind"] == x["kind"] and y["n"] and y["unit"] == x["unit"]]
        if like:
            out.append(f"others of the kind {x['kind']}: " + ", ".join(f"{q} {c:.1f}" for q, c in sorted(like, key=lambda y: y[1])[:6]))
    else:
        out.append("nothing is finished yet: no cut, no page with all its drawings")
    if x["wait"]:
        out.append(f"waited for the owner: {x['wait']:.1f} h")
    if x["tokens"]:
        out.append(f"the agents wrote {x['tokens']:.0f} thousand tokens for it in the last 8 days")
    return "\n".join(out)


def quiet(p):
    """spent(), None for a production with a damaged file: one of them must not hide the others."""
    try:
        return spent(p)
    except (No, OSError, ValueError, KeyError, TypeError):
        return None


def costs():
    """All productions with work on record, the dearest per finished piece first."""
    xs = [(p, x) for p in PROJECTS.homes() if (x := quiet(p))]
    each = lambda x: x["gpu"] / x["n"] if x["n"] else 0
    return "\n".join(f"{p} ({x['kind']}): " + (f"{each(x):.1f} min for each {'second' if x['unit'] == 's' else 'page'}, {x['n']:.0f} {x['unit']} finished" if x["n"] else "nothing finished") + f"; {x['gpu']:.0f} min in {x['jobs']} jobs, refused {100 * x['refused'] / max(x['gpu'], 1e-9):.0f}%, judged by nobody {100 * x['open'] / max(x['gpu'], 1e-9):.0f}%" for p, x in sorted(xs, key=lambda y: (y[1]["unit"], -each(y[1])))) or "nothing was made yet"


# ---- next: the step of each shot, from the files
def newest(h, folder, stem):
    fs = [(int(m[1]), f) for f in (h / folder).glob(f"{stem}-v*.*") if (m := re.fullmatch(re.escape(stem) + r"-v(\d+)\.(mp4|png)", f.name))]
    return max(fs)[1] if fs else None


def step(p, i, taken, f, d, run):
    """What one shot or panel waits for."""
    here = lambda b: i == b or i.startswith(b + "-")
    if q := next((a for a in d.get("asks", []) if not a.get("answer") and any(here(b) for b in a.get("blocks") or [])), None):
        return f"waits for the owner: question {q['n']}"
    if x := next((x for x in d.get("splits", []) if here(x["item"]) and not x.get("end")), None):
        return f"two judges disagree: studio.py splits {p}"
    if j := next((j for j in run if j["shot"] == i), None):
        return f"job {j['id']} {j['state']}"
    if taken:
        return ""
    if not f:
        return "nothing made yet"
    if old := tune.refusal(f):
        return f"{f.name} was refused ({old['why'][:90]}): another take or another method"
    return f"{f.name} waits for picky"


def next_(p):
    h, d, out = home(p), load(home(p) / "project.json"), []
    run = [j for j in render.jobs() if j["project"] == p and j["state"] in ("waiting", "running")]
    total = 0
    for s in sorted((h / "shots").glob("*.json")):
        total += 1
        if t := step(p, s.stem, load(s).get("take"), newest(h, "takes", s.stem), d, run):
            out.append(f"{s.stem}: {t}")
    for s in sorted((h / "pages").glob("*.json")):
        for q in (q for r in [*load(s).get("rows", []), {"panels": load(s).get("insets", [])}] for q in r.get("panels", [])):
            i, total = f"{s.stem}-{q['id']}", total + 1
            if t := step(p, i, q.get("art") and q.get("seen"), newest(h, "panels", i), d, run):
                out.append(f"{i}: {t}")
    out += [f"outdated: {x}" for x in gate.stale(p)]
    if not (h / "script.md").is_file():
        out.insert(0, "no script.md: scripty")
    elif not total:
        out.insert(0, "a script, but no shot and no page yet: camy or panely")
    elif not out:
        fs = sorted((h / "out").glob("*.mp4")) + sorted((h / "out").glob("*.pdf"))
        last = max(fs, key=lambda f: f.stat().st_mtime, default=None)
        v = load(x) if last and (x := last.with_name(last.name + ".verdict.json")).is_file() else {}
        out.append("all parts are passed: " + ("cut or bind it" if not last else f"{last.name} waits for a picky who sees all of it" if not v else f"{last.name} was refused: {'; '.join(v.get('why', []))}" if not v.get("pass") else "deliver or release it"))
    if (h / "project.json").is_file() and (x := place.left(p)):
        out.append(f"the whole way (place.py flow {p}), next: " + x[0])
    return total, out


# ---- touches: what a change reaches
def touches(p, what):
    h, out, w = home(p), [], what.replace("\\", "/")
    bare = re.sub(r"@v?\d+$", "", w)
    name = lambda x: re.compile(r"(?<![\w-])" + re.escape(x) + r"(?!\w)")
    pat = name(bare)
    shots = {f.stem: load(f) for f in sorted((h / "shots").glob("*.json"))}
    hit = [s for s, x in shots.items() if s == bare or pat.search(json.dumps(x, ensure_ascii=False))]
    more = {s for s, x in shots.items() if x.get("first_from") in hit or any(x.get(k) in hit for k in ("before", "after"))} - set(hit)
    out += [f"shot {s}" + (f": passed {shots[s]['take']}, needs a new look" if shots[s].get("take") else "") for s in hit] + [f"shot {s}: joins one of these, look at the cut between them" for s in sorted(more)]
    for f in sorted((h / "pages").glob("*.json")):
        ps = [q["id"] for r in [*load(f).get("rows", []), {"panels": load(f).get("insets", [])}] for q in r.get("panels", []) if f"{f.stem}-{q['id']}" == bare or pat.search(json.dumps(q, ensure_ascii=False))]
        if ps or f.stem == bare:
            out.append(f"page {f.stem}: {', '.join(ps) or 'all panels'}")
    ids = {bare, *hit}
    for f in sorted(h.glob("*.json")):
        t = f.read_text("utf-8")
        if f.name != "project.json" and any(name(x).search(t) for x in ids):
            e = load(f)
            out.append(f"{f.name}" + (f": cut again ({sum(c.get('shot') in ids or pat.search(json.dumps(c)) is not None for c in e['clips'])} clips), then a new verdict; captions and dubs of it too" if isinstance(e, dict) and e.get("clips") else ""))
    for f in sorted([*(h / "sound").glob("*.json"), *h.glob("*.md")]):
        if pat.search(f.read_text("utf-8")):
            out.append(f.relative_to(h).as_posix())
    if m := re.fullmatch(r"(character|costume|place|prop|voice|music|sound|style|graphic)/[\w-]+", bare):
        for q in sorted(PROJECTS.glob("*/project.json")):
            if (n := code(q.parent)) != p and bare in (load(q).get("assets") or {}):
                out.append(f"other production {n} (its pinned version stays)")
    return out


# ---- facts of one work: what is true from which shot or page on
TYPES = ("look", "clothes", "prop", "place", "wound", "knows", "time", "sound")


def spots(h):
    """Shots and pages in story order."""
    return [f.stem for d in ("shots", "pages") for f in sorted((h / d).glob("*.json"))]


def fact(p, kind, who, at, text):
    h = home(p)
    if kind not in TYPES:
        raise No(f"type: {', '.join(TYPES)}")
    if not who.strip() or len(text.split()) < 2:
        raise No("who it is about, and the fact in two words or more")
    if (xs := spots(h)) and at not in xs:
        raise No(f"no shot or page {at}: {', '.join(xs[:6])} ...")
    f = h / "facts.jsonl"
    with care.locked(f):
        ls = lines(f)
        n = 1 + max((int(m[1]) for x in ls if (m := re.fullmatch(r"F(\d+)", str(x.get("id"))))), default=0)
        with f.open("a", encoding="utf-8") as o:
            o.write(broken(f) + json.dumps({"id": f"F{n}", "type": kind, "who": who, "from_shot": at, "fact": text}, ensure_ascii=False) + "\n")
    return f"F{n} noted" + ("; if later episodes must obey it too: series.py fact" if load(h / "project.json").get("series") else "")


def facts(p, who=""):
    """(lines to read, what is wrong in the list)."""
    h = home(p)
    f, xs = h / "facts.jsonl", spots(h)
    ls = lines(f)
    bad = [f"{x.get('id', '?')}: {w}" for x in ls for w in (
        *(f"no {k}" for k in ("id", "type", "who", "from_shot", "fact") if not x.get(k)),
        *([f"type {x['type']}"] if x.get("type") and x["type"] not in TYPES else []),
        *([f"no shot or page {x['from_shot']}"] if xs and x.get("from_shot") and x["from_shot"] not in xs else []))]
    if f.is_file() and (n := sum(bool(l.strip()) for l in f.read_text("utf-8", "replace").splitlines()) - len(ls)):
        bad.append(f"{n} lines cannot be read")
    at = lambda x: xs.index(x["from_shot"]) if x.get("from_shot") in xs else -1
    return [f"{x.get('id')} {x.get('from_shot')} {x.get('type')}, {x.get('who')}: {x.get('fact')}" for x in sorted(ls, key=at) if not who or who.lower() in str(x.get("who", "")).lower()], bad


# ---- fields: many shots or panels in one list, one changed by command
MINE = ("bossy", "camy", "toony", "panely", "inky", "arty", "scripty", "echoy", "fxy", "posty")
def theirs(way, v, over=""):
    """Fields that pick and the judges write, on the way to a value and inside it; the same words are free where the makers use them. over: the field it lies in."""
    out = set()
    for w in way:
        if not w.isdigit():
            if w in JUDGED and (over, w) not in OURS and not (over and w == "id"):
                out.add(w)
            over = w
    parts = [([k], x) for k, x in v.items()] if isinstance(v, dict) else [([], x) for x in v] if isinstance(v, list) else []
    return out.union(*(theirs(k, x, over) for k, x in parts))


JUDGED = {"take", "art", "seen", "seen_by", "passed", "still", "heard", "id", "of", "of_pictures", "coloured", "coloured_by", "coloured_seen"}
OURS = {("mend", "of"), ("line", "heard"), ("cuts", "still")}   # what is mended, how a voice is heard, the picture of a cut


def items(p):
    """[(name, file, the part of it, the whole file)] of every shot, page and panel."""
    h, out = home(p), []
    for f in sorted((h / "shots").glob("*.json")):
        d = load(f)
        out.append((f.stem, f, d, d))
    for f in sorted((h / "pages").glob("*.json")):
        d = load(f)
        out.append((f.stem, f, d, d))
        out += [(f"{f.stem}-{q['id']}", f, q, d) for r in [*d.get("rows", []), {"panels": d.get("insets", [])}] for q in r.get("panels", [])]
    return out


def at(d, path):
    for k in path.split("."):
        try:
            d = d[int(k)] if isinstance(d, list) else d[k]
        except (KeyError, IndexError, ValueError, TypeError):
            return None
    return d


def fields(p, names, want):
    out, have = [], items(p)
    if gone := [n for n in names if not any(i == n or i.startswith(n + "-") for i, *_ in have)]:
        raise No(f"no {', '.join(gone)} in {p}")
    for i, _, x, whole in have:
        if names and not any(i == n or i.startswith(n + "-") for n in names) or x is whole and "rows" in x and want and not any(at(x, w) is not None for w in want):
            continue
        out.append(f"{i}: " + (" · ".join(f"{w}={json.dumps(v, ensure_ascii=False) if not isinstance(v, str) else v}" for w in want if (v := at(x, w)) is not None) or "-" if want else ", ".join(x)))
    return out


def put(p, name, pairs, by):
    if role(by) not in MINE:
        raise No(f"--by <role>: one of {', '.join(MINE)}")
    with care.locked(f"plan-{p}"):
        x = next((x for x in items(p) if x[0] == name), None)
        if not x:
            raise No(f"no shot, page or panel {name}")
        for t in pairs:
            k, eq, v = t.partition("=")
            if not eq or not re.fullmatch(r"[\w-]+(\.[\w-]+)*", k):
                raise No(f"<field>=<value>, not {t[:40]}")
            *way, last = k.split(".")
            d = x[2]
            for w in way:
                d = d[int(w)] if isinstance(d, list) else d.setdefault(w, {})
            if isinstance(d, list):
                last = int(last)
            try:
                v = json.loads(v)
            except ValueError:
                pass
            if bad := theirs(k.split("."), v):
                raise No(f"{k}: {', '.join(sorted(bad))} is written by pick and the judges, not by hand")
            if v == "":
                d.pop(last, None) if isinstance(d, dict) else d.pop(last)
            else:
                d[last] = v
        save(x[1], x[3])
    import film, manga   # late: both need this file
    return [b for b in (film if x[1].parent.name == "shots" else manga).lint(p) if re.search(rf"\b{re.escape(name.split('-')[0])}\b", b)]


# ---- decisions: why it is so
def decide(p, what, why, by, assumed=False):
    if len(what.split()) < 3 or len(why.split()) < 3 or not re.fullmatch(r"[a-z]+(-\d+)?", by):
        raise No('decide <project> "<what, three words or more>" --why "<why, three words or more>" --by <role>')
    import studio
    n = [0]
    def put(d):
        x = d.setdefault("decisions", [])
        n[0] = len(x) + 1
        x.append({"n": n[0], "on": time.strftime("%Y-%m-%dT%H:%M:%S"), "what": what, "why": why, "by": by, **({"assumed": True} if assumed else {})})
    studio.edit(p, put)
    return n[0]


def brief(p):
    """Only what a person outside the trade can read: no file names in front, no shot codes without words."""
    h, d, out = home(p), load(home(p) / "project.json"), []
    if a := [x for x in d.get("asks", []) if not x.get("answer")]:
        out.append("Questions, each with what we would do:")
        out += [f"{k}. {x['q']}  Choices: {x.get('options', '')}. We would take: {x.get('recommend', '')}" for k, x in enumerate(a, 1)]
    if x := [x for x in d.get("decisions", []) if x.get("assumed")]:
        out.append("We took for granted (say so if one is wrong):")
        out += [f"- {y['what']}, because {y['why']}" for y in x]
    ear = []
    for f in sorted([*(h / "out").glob("*.verdict.json")], key=lambda f: f.stat().st_mtime)[-1:]:
        if u := load(f).get("unseen"):
            ear.append(f"- in {f.name[:-13]}: {u}")
    for f in sorted((h / "shots").glob("*.json")):
        ear += [f"- {load(f).get('take') or f.stem}: {q[4:].strip()}" for q in load(f).get("questions", []) if q.lower().startswith("ear:")]
    if ear:
        out.append("Only your own ear or eye can judge:")
        out += ear
    return "\n".join(out) or "nothing waits for the owner"


# ---- versions: language and shape
def table(p):
    h, out = home(p), []
    for f in sorted(h.glob("*.json")):
        e = load(f)
        if not isinstance(e, dict) or not e.get("clips"):
            continue
        tag = p if f.stem == "edit" else f"{p}-{f.stem}"
        films = [(int(m[1]), x) for x in (h / "out").glob(f"{tag}-v*.mp4") if (m := re.fullmatch(re.escape(tag) + r"-v(\d+)\.mp4", x.name))]
        if not films:
            out.append(f"{f.stem:16} {e.get('size', ''):10} not cut")
            continue
        n, x = max(films)
        k = load(c) if (c := x.with_name(x.name + ".cut.json")).is_file() else {}
        v = load(c) if (c := x.with_name(x.name + ".verdict.json")).is_file() else {}
        old = k.get("plan") not in (None, e) or bool(k.get("sources")) and any(k["sources"].get(a) != b for a, b in gate.sources(h, e).items())
        out.append(f"{f.stem:16} {e.get('size', ''):10} v{n} " + ("OUT OF DATE, " if old else "") + ("passed" if v.get("pass") else "refused" if v else "not judged") + (", delivered" if x.with_suffix("").is_dir() else ""))
        langs = sorted({m[1] for y in (h / "out").glob(f"{tag}.*.srt") if (m := re.fullmatch(re.escape(tag) + r"\.([a-z]{2,3})\.srt", y.name))})
        out += [f"{'':16} captions {l}" + (" OUT OF DATE" if (h / "out" / f"{tag}.{l}.srt").stat().st_mtime < f.stat().st_mtime else "") for l in langs]
    for x in sorted((h / "out").glob("*.pdf")):
        v = load(c) if (c := x.with_name(x.name + ".verdict.json")).is_file() else {}
        old = any(q.stat().st_mtime > x.stat().st_mtime for q in [*(h / "pages").glob("*.json"), *h.glob("book.json")])
        out.append(f"{x.name:27} " + ("OUT OF DATE, " if old else "") + ("passed" if v.get("pass") else "refused" if v else "not judged") + (", released" if x.name in (load(h / "project.json").get("given") or {}).values() or (h / "release" / x.name).is_file() else ""))
    return out


def promises(p):
    """{S1: text} of the script, and which shots or panels show each."""
    f = home(p) / "script.md"
    ps = {m[1]: m[2].strip() for m in re.finditer(r"(?m)^\W*(S\d+): *(\S.*)$", f.read_text("utf-8"))} if f.is_file() else {}
    by = {k: [] for k in ps}
    for g in [*sorted((home(p) / "shots").glob("*.json")), *sorted((home(p) / "pages").glob("*.json"))]:
        x = load(g)
        for name, y in [(g.stem, x), *((f"{g.stem}-{q.get('id')}", q) for r in x.get("rows", []) for q in r.get("panels", []))]:
            for s in y.get("proves") or []:
                by.setdefault(s, []).append(name)
    return ps, by


# ---- marks: named states of all plans
def plans(h):
    return [f for g in ("*", "shots/*", "pages/*", "sound/*") for f in h.glob(g) if f.is_file() and f.suffix in PLANS and f.stat().st_size < 2e6]


def mark(p, name):
    h, to = home(p), care.WIP / p / f"mark-{name}"
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", name) or to.exists():
        raise No(f"mark {name}: small letters, numbers and -, and not used before")
    tmp = to.with_name("part-" + to.name)
    shutil.rmtree(tmp, ignore_errors=True)
    for f in plans(h):
        (tmp / f.relative_to(h)).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(f, tmp / f.relative_to(h))
    tmp.rename(to)
    return len(plans(h))


VERDICT = ("take", "seen", "seen_by", "seed", "of", "of_pictures", "passed")   # what a judge decided about a shot; "still" and "end" are plan and picture in one


def judged(new, was):
    """The plan of that day with the verdicts of today: a take refused since then does not become the passed one again, one passed since then stays."""
    keep = lambda a, b, ks: {**{k: v for k, v in a.items() if k not in ks}, **{k: b[k] for k in ks if k in b}}
    if "rows" in was or "insets" in was:
        now = {q.get("id"): q for r in [*new.get("rows", []), {"panels": new.get("insets", [])}] for q in r.get("panels", [])}
        ks = ("art", "seen", "seen_by", "of")
        ps = lambda qs: [keep(q, now.get(q.get("id"), {}), ks) for q in qs]
        return {**was, **({"rows": [{**r, "panels": ps(r.get("panels", []))} for r in was["rows"]]} if "rows" in was else {}), **({"insets": ps(was["insets"])} if "insets" in was else {})}
    ks = (*VERDICT, *(k for k in ("still", "end") if new.get(k) or isinstance(was.get(k), str)))
    return keep(was, new, ks)


def back(p, name):
    """The plans of that day. A shot planned since then goes out of the way into the mark of today, it is not lost."""
    h, src = home(p), care.WIP / p / f"mark-{name}"
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", name) or not src.is_dir():
        raise No(f"no mark {name}: " + (", ".join(marks(p)) or "none yet"))
    if j := [j["id"] for j in render.jobs() if j["project"] == p and j["state"] in ("waiting", "running")]:
        raise No(f"jobs {j[:6]} of {p} are waiting or running: they were made for the plans of today")
    now = next(n for k in range(1, 99) if not (care.WIP / p / f"mark-{(n := 'before-' + time.strftime('%m%d-%H%M%S') + (f'-{k}' if k > 1 else ''))}").exists())
    mark(p, now)
    was, d = load(src / "project.json"), load(h / "project.json")
    olds = {f.relative_to(src) for f in src.rglob("*") if f.is_file()}
    for r in sorted(olds - {Path("project.json")}):   # first what comes, then what goes: a locked file stops it before anything is lost
        (h / r).parent.mkdir(parents=True, exist_ok=True)
        if r.parts[0] in ("shots", "pages") and r.suffix == ".json":
            then = load(src / r)
            try:
                now_ = load(h / r) if (h / r).is_file() else None
            except ValueError:   # damaged today: often the reason to go back
                now_ = None
            if now_ is None:   # taken out since: its verdict was the last one, unless a judge refused that file later
                now_ = {} if then.get("take") and tune.refusal(h / then["take"]) else then
            save(h / r, judged(now_, then))
        else:
            shutil.copyfile(src / r, h / r)
    for f in plans(h):
        if f.relative_to(h) not in olds:
            f.unlink()   # a copy lies in the mark made a moment ago
    save(h / "project.json", {**{k: v for k, v in was.items() if k not in STAYS}, **{k: d[k] for k in STAYS if k in d}})
    return now


def marks(p):
    return [d.name[5:] for d in sorted((care.WIP / p).glob("mark-*"), key=lambda d: d.stat().st_mtime)]


# ---- command line: verbs
def main(a):
    val = lambda k: a[a.index(k) + 1] if k in a[:-1] else ""
    r = [x for i, x in enumerate(a) if not x.startswith("--") and (not i or a[i - 1] not in ("--why", "--by", "--about", "--fields"))]
    v, p = (r + ["", ""])[:2]
    if v == "next" and len(r) == 2:
        n, out = next_(p)
        print(f"{n} shots or panels, {len(out)} open steps", *out[:60], sep="\n")
    elif v == "line" and len(r) in (2, 3):
        print(line(p, int(r[2]) if len(r) == 3 else 40, val("--about")) or "nothing on record")
    elif v == "time" and len(r) == 2:
        print(times(p))
    elif v == "cost" and len(r) < 3:
        print(cost(p) if p else costs())
    elif v == "touches" and len(r) == 3:
        out = touches(p, r[2])
        print("\n".join(out) or f"nothing in {p} uses {r[2]}")
    elif v == "fields" and len(r) > 1:
        print("\n".join(fields(p, r[2:], [w for w in val("--fields").split(",") if w])) or "nothing planned yet")
    elif v == "set" and len(r) > 3:
        bad = put(p, r[2], r[3:], val("--by"))
        print(f"{r[2]} changed", *(f"lint: {b}" for b in bad[:8]), sep="\n")
        return 1 if bad else 0
    elif v == "fact" and len(r) == 6:
        print(fact(p, *r[2:]))
    elif v == "facts" and len(r) in (2, 3):
        out, bad = facts(p, *r[2:])
        print("\n".join(out + [f"WRONG {x}" for x in bad]) or "no facts yet")
        return 1 if bad else 0
    elif v == "decide" and len(r) == 3:
        print(f"decision {decide(p, r[2], val('--why'), val('--by'), '--assumed' in a)} is on record")
    elif v == "brief" and len(r) == 2:
        print(brief(p))
    elif v == "table" and len(r) == 2:
        print("\n".join(table(p)) or "no cut and no book yet")
    elif v == "covered" and len(r) == 2:
        ps, by = promises(p)
        print("\n".join(f"{k}: {t[:100]} -> {', '.join(by[k]) or 'NO SHOT SHOWS IT'}" for k, t in ps.items()) or "script.md has no lines S1: ...")
        return 1 if any(not by[k] for k in ps) else 0
    elif v == "mark" and len(r) == 3:
        print(f"{mark(p, r[2])} plan files kept as {r[2]}")
    elif v == "marks" and len(r) == 2:
        print("\n".join(marks(p)) or "no mark yet")
    elif v == "back" and len(r) == 3:
        print(f"the plans of {r[2]} are back; those of today are kept as {back(p, r[2])}. Then: story.py next {p}")
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(crew_args(sys.argv[1:])))
    except No as e:
        import learn
        learn.refused(e)
        sys.exit(1)
