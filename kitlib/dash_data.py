"""dash_data: every figure of the dashboard, counted from the records on disk. Only reads; no server, no page, no GPU work.
Usage: python -X utf8 dash_data.py <part>     its figures as JSON; parts: flags now productions work machine speed library crew engine settings
In code: the same names as functions. What the machine says this moment (graphics card, memory, ComfyUI) lies in LIVE; dash.py fills it.
A record that is damaged is left out, a figure that nobody recorded is None and the page says so. Exit codes: 0 ok, 2 usage.
Files: reads .state, projects, library; writes only .state/flags-told.json (flags bossy was told).
Sections: L26-139 reading · L140-254 records · L255-344 answers · L345-409 time · L410-555 now · L556-806 productions · L807-1242 shelf · L1243-1321 grades ·
L1322-1374 work · L1375-1508 machine · L1509-1596 speed · L1597-1618 library · L1619-1750 crew · L1751-1782 engine · L1783-1790 settings · L1791-1892 flags ·
L1893-1936 live"""
import ctypes, json, os, re, shutil, statistics, subprocess, sys, threading, time
from collections import Counter
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import care, conf, gate, grade, learn, place, render, story, studio   # noqa: E402
from lib import INSIDE, LIB, No, PROJECTS, ROOT, code, who as called   # noqa: E402

HERE, STATE, HOUR, DAY = Path(__file__).resolve().parent, render.STATE, 3600, 86400
KINDS = {"picture": "Pictures", "clip": "Clips", "voice": "Voices", "sound": "Sounds", "song": "Songs", "finish": "Finishing"}
PICS, CLIPS, AUDIO = (".png", ".jpg", ".jpeg", ".webp"), (".mp4", ".webm"), (".flac", ".wav", ".mp3", ".ogg")
OVER = ("refused", "finished", "done", "released", "dropped")   # stages after which nobody works on it
LIVE = {}
NOW = time.time


# ---- reading: a file is read again only when its size or time changed
_kept, _rows, _trees = {}, {}, {}


def stamp(p):
    try:
        s = os.stat(p)
        return s.st_size, s.st_mtime_ns
    except OSError:
        return None


def kept(p, fn=None):
    """What fn makes of the file, else its JSON; None when it is missing or damaged."""
    s, old = stamp(p), _kept.get((p, fn))
    if not old or old[0] != s:
        try:
            v = None if s is None else fn(p) if fn else json.loads(Path(p).read_text("utf-8"))
        except (OSError, ValueError, KeyError, TypeError, AttributeError):
            v = None
        if v is None and s and old and NOW() - s[1] / 1e9 < 5:   # being written this moment: the last good answer
            return old[1]
        old = _kept[p, fn] = (s, v)
    return old[1]


def rows(name):
    """The rows of a .jsonl record. It only grows, so only the new end is read."""
    p = STATE / name
    s = stamp(p)
    if s is None:
        return []
    old = _rows.get(name)
    if old and old["s"] == s:
        return old["all"]
    with p.open("rb") as h:
        head = h.read(64)
        if not old or s[0] < old["to"] or head[:len(old["head"])] != old["head"]:
            old = {"to": 0, "good": []}
        h.seek(old["to"])
        new = h.read()
    def read(ls):
        out = []
        for l in ls:
            try:
                r = json.loads(l)
            except ValueError:   # half a line after a crash
                continue
            if isinstance(r, dict):
                out.append(r)
        return out
    cut = new.rfind(b"\n") + 1
    good = old["good"] + read(new[:cut].splitlines())
    _rows[name] = {"s": s, "head": head, "to": old["to"] + cut, "good": good, "all": good + read([new[cut:]])}
    return _rows[name]["all"]


_made = {}


def once(name, key, fn):
    """fn() again only when the key changed: for what is worked out from several records."""
    if name not in _made or _made[name][0] != key:
        _made[name] = (key, fn())
    return _made[name][1]


def ts(at):
    try:
        return datetime.fromisoformat(at).timestamp()
    except (TypeError, ValueError):
        return 0.0


def num(x, d=0.0):
    return float(x) if isinstance(x, (int, float)) and not isinstance(x, bool) else d


def rel(p, base=None):
    """projects/... or library/... of a file of the kit, "" for every other place."""
    try:
        r = Path(os.path.normpath(Path(base or ROOT, p))).relative_to(ROOT)
    except (ValueError, TypeError):
        return ""
    return r.as_posix() if r.parts and r.parts[0].lower() in ("projects", "library") else ""


def tree(d, every=4):
    """{path inside d: (bytes, time)} of all files."""
    old = _trees.get(d)
    if old and NOW() - old[0] < every:
        return old[1]
    out, todo = {}, [(str(d), "")]
    while todo:
        x, pre = todo.pop()
        try:
            with os.scandir(x) as it:
                it = list(it)
                if pre and pre.split("/")[0].lower() not in INSIDE and any(f.name in ("project.json", "series.json") for f in it):   # an episode in the folder of its series
                    continue
                for f in it:
                    if f.name.startswith((".", "__")):
                        continue
                    if f.is_dir(follow_symlinks=False):
                        todo.append((f.path, f"{pre}{f.name}/"))
                    elif f.is_file(follow_symlinks=False):
                        s = f.stat()
                        out[pre + f.name] = (s.st_size, s.st_mtime)
        except OSError:
            pass
    _trees[d] = (NOW(), out)
    return out


# ---- records: jobs, queue and productions in one shape
def kind(tag):
    a, _, b = tag.partition(".")
    if a in ("image", "video"):
        return {"image": "picture", "video": "clip"}[a] if b in ("make", "edit", "inpaint", "outpaint", "extend", "set") else "finish"
    return {"voice": "voice", "sfx": "sound", "song": "song"}.get(a, "sound" if tag == "audio.sfx" else "finish")


def log():
    """Every job of the graphics card, oldest first. "at" in the record is its end."""
    def job(r):
        t = ts(r.get("at"))
        if not t or not isinstance(r.get("tag"), str):
            return None
        fs = list(dict.fromkeys(x for m in r.get("made") or [] if isinstance(m, str) and (x := rel(m))))
        return {"id": str(r.get("id") or ""), "t": t, "s": max(0.0, num(r.get("seconds"))), "tag": r["tag"], "size": str(r.get("size") or ""), "mb": num(r.get("peak_mb")), "ok": bool(r.get("ok")),
                "error": str(r.get("error") or ""), "kind": kind(r["tag"]), "files": fs, "project": next((x for f in fs if (x := owner(f)[0])), ""), "raw": r}
    rs = rows("jobs.jsonl")
    return once("log", (id(rs), len(rs)), lambda: [j for r in rs if (j := job(r))])


def queue():
    """Every job file of the queue. "end": when it was last written, which is its end once it is done or failed."""
    out = []
    try:
        with os.scandir(render.Q) as it:
            fs = [(f.name, f.path, f.stat().st_mtime) for f in it if re.fullmatch(r"\d+\.json", f.name)]
    except OSError:
        return []
    for _, p, t in sorted(fs):
        j = kept(p)
        if isinstance(j, dict) and isinstance(j.get("cmd"), list) and len(j["cmd"]) and all(isinstance(c, str) for c in j["cmd"]) and isinstance(j.get("id"), int) and j.get("state") in ("waiting", "running", "done", "failed"):
            out.append({"project": "", "shot": "", "added": "", "cwd": "", "cause": "", **j, "end": t})
    return out


def target(j):
    """Where a queue job writes, without suffix, inside projects/ or library/."""
    c = j["cmd"]
    return rel(c[c.index("--out") + 1], j["cwd"] or None) if "--out" in c[:-1] else ""


def verdicts():
    """{job: True or False}; the last answer counts."""
    rs = rows("verdicts.jsonl")
    return once("verdicts", (id(rs), len(rs)), lambda: {r["job"]: r["pass"] for r in rs if isinstance(r.get("job"), str) and isinstance(r.get("pass"), bool)})


def makers():
    """{file: the job that made it last}."""
    js = log()
    return once("makers", (id(js), len(js)), lambda: {f: j for j in js if j["ok"] for f in j["files"]})


PROJECTS.strict = False   # the page reads only
base_of = lambda p: rel(PROJECTS / p) + "/"
_homes, _owners, _looked = {}, {}, [0.0]


def owner(f):
    """(production, path inside it) of a path like projects/Tide/Season 1/Episode 3/out/a.mp4; ("", "") for every other. One that is gone: its first folder."""
    if not f.startswith("projects/"):
        return "", ""
    if f in _owners:
        return _owners[f]
    xs = f.split("/")
    def look():
        return next(((p, "/".join(xs[k:])) for k in range(len(xs) - 1, 1, -1) if (p := _homes.get("/".join(xs[:k]).lower()))), None)
    x = look()
    if (not x or x[1].split("/")[0].lower() not in INSIDE) and time.monotonic() - _looked[0] > 2:   # perhaps a new production
        _looked[0] = time.monotonic()
        projects()
        x = look()
    if x:
        _owners[f] = x
    return x or ((xs[1], "/".join(xs[2:])) if len(xs) > 2 else ("", ""))


def projects():
    out, hs = {}, []
    for d in sorted(PROJECTS.glob("*/")):
        x, n = kept(str(d / "project.json")), code(d)
        if isinstance(x, dict) and n not in out:
            hs.append((rel(d).lower(), n))
            out[n] = {"kind": "other", "idea": "", "stage": "", "next": "", "assets": {}, **x, "name": n, "say": sure(place.says, {**x, "name": n}) or n, **{k: [y for y in x.get(k) or [] if isinstance(y, dict)] for k in ("faults", "asks", "splits")}, "approved": x.get("approved") or {}, "gates_off": x.get("gates_off") or []}
    if _homes != dict(hs):
        _homes.clear()
        _homes.update(hs)
        _owners.clear()
    return out


def say(p):
    """How people call a production: its title, never its short name."""
    return projects().get(p, {}).get("say") or p


def shots(p):
    out = []
    for f in sorted(tree(PROJECTS / p)):
        if f.startswith("shots/") and f.endswith(".json") and f.count("/") == 1 and isinstance(x := kept(str(PROJECTS / p / f)), dict):
            out.append({**x, "id": str(x.get("id") or f[6:-5])})
    return out


def pages(p):
    """[(page, its panels)] of a manga."""
    out = []
    for f in sorted(tree(PROJECTS / p)):
        if f.startswith("pages/") and f.endswith(".json") and f.count("/") == 1 and isinstance(x := kept(str(PROJECTS / p / f)), dict):
            ps = [q for r in x.get("rows") or [] if isinstance(r, dict) for q in r.get("panels") or []] + (x.get("insets") or [])
            out.append((f[6:-5], [q for q in ps if isinstance(q, dict)]))
    return out


# ---- answers: what picky said
def refusals():
    """[(time, file name, [(question, answer)])] from the kit's own notes: a refused take leaves "<file> fails: question -> no ...". """
    out = []
    for r in rows("signals.jsonl"):
        m = re.match(r"(\S+\.(?:mp4|png|flac|wav)) fails: (.+)", str(r.get("text") or ""), re.S)
        if m:
            t = re.split(r"\. Bad luck \(", m[2])[0]
            out.append((num(r.get("t")), m[1], [(a.strip(), b.strip()) for x in re.split(r"; (?=[A-Z][^;]*? -> )", t) for a, _, b in [x.partition(" -> ")]]))
    return out


def refused():
    """[(time, file name, [(question, answer)], file or "")]: the notes name only the file, so its place is given only when it is sure whose it is."""
    def work():
        no, by, out = {i for i, ok in verdicts().items() if not ok}, {}, []
        for f, j in makers().items():
            if j["id"] in no:
                by.setdefault(f.rsplit("/", 1)[1], []).append((f, j))
        for t, name, qa in refusals():
            fs = [(f, j) for f, j in by.get(name, []) if j["t"] <= t + 1]
            if len(fs) > 1:   # the same name in several productions: the question must stand in the shot
                own = lambda f: json.dumps([s.get("questions") for s in shots(owner(f)[0])], ensure_ascii=False)
                fs = [(f, j) for f, j in fs if qa and json.dumps(qa[0][0], ensure_ascii=False)[1:-1] in own(f)]
            out.append((t, name, qa, fs[0][0] if len(fs) == 1 else ""))
        return out
    return once("refused", tuple(stamp(STATE / n) for n in ("signals.jsonl", "verdicts.jsonl", "jobs.jsonl")), work)


said_at = lambda: (*(stamp(STATE / n) for n in ("signals.jsonl", "verdicts.jsonl", "jobs.jsonl")), stamp(render.Q))   # when somebody last made or judged something


def causes():
    """{result of a queue job, without suffix: what was wrong with it}: the next try of the same shot says it in its --why."""
    out, last = {}, {}
    for j in queue():
        k = j["project"], j["shot"], j.get("step", ""), tuple(j["cmd"][:2])
        if (t := target(j).lower()) and all(k[:2]):
            if j["cause"] and k in last:
                wrong, _, new = map(str.strip, str(j["cause"]).partition("->"))
                out[last[k]] = wrong + (f" (the next try: {new})" if new else "")
            last[k] = t
    return out


def reasons():
    """{file: why it was refused}, only the sure ones: picky's notes, the verdict itself, a discussion about the file, the --why of the next try."""
    rs = refused()
    def work():
        said, by, out = {}, causes(), {}
        for r in rows("verdicts.jsonl"):
            if r.get("pass") is False and isinstance(r.get("why"), str):
                said[r.get("job")] = "; ".join(b.strip() or a.strip() for x in re.split(r"; (?=[A-Z][^;]*? -> )", r["why"]) for a, _, b in [x.partition(" -> ")])
        for n, d in projects().items():
            for x in d["splits"]:
                no = [str(y.get("why") or "") for y in x.get("said") or [] if isinstance(y, dict) and y.get("v") == "no"]
                if no and isinstance(x.get("file"), str):
                    out[f"projects/{n}/{x['file']}"] = no[-1]
        v = verdicts()
        for f, j in makers().items():
            if v.get(j["id"]) is False and (t := said.get(j["id"]) or by.get(os.path.splitext(f)[0].lower())):
                out[f] = t
        return out | {f: "; ".join(b or a for a, b in qa) for _, _, qa, f in rs if f}
    return once("reasons", said_at(), work)


def judged(f, picked=()):
    """(state, why) of a file: good, refused or open."""
    j = makers().get(f)
    v = verdicts().get(j["id"]) if j and j["id"] else None
    if f in picked:
        return "good", "chosen for the film" if v is None else "passed and chosen"
    return ("good", "picky passed it") if v else ("refused", reasons().get(f, "")) if v is False else ("open", "nobody judged it")


def chosen(p):
    """Files of a production that somebody chose for a shot or a page. Lying in a cut is no answer."""
    b = base_of(p)
    out = {f"{b}{s[k]}" for s in shots(p) for k in ("take",) if isinstance(s.get(k), str)}
    out |= {f"{b}{f}" for s in shots(p) for f in s.get("passed") or {}}
    out |= {f"{b}{q['art']}" for _, ps in pages(p) for q in ps if isinstance(q.get("art"), str)}
    return out


def clips(p):
    """The takes that lie in the cut."""
    e = kept(str(PROJECTS / p / "edit.json"))
    return {c["file"] for c in (e.get("clips") if isinstance(e, dict) else None) or [] if isinstance(c, dict) and isinstance(c.get("file"), str)}


# ---- time: hours, days, what ran side by side
def union(xs):
    out = []
    for a, b in sorted(x for x in xs if x[1] > x[0]):
        if out and a <= out[-1][1]:
            out[-1][1] = max(out[-1][1], b)
        else:
            out.append([a, b])
    return out


def minus(xs, ys):
    """What of the spans xs lies in none of ys; both from union()."""
    out = []
    for a, b in xs:
        for c, d in ys:
            if d <= a or c >= b:
                continue
            if c > a:
                out.append([a, c])
            a = max(a, d)
            if a >= b:
                break
        if a < b:
            out.append([a, b])
    return out


def edges(span="day", now=None):
    """The borders of 24 clock hours or 7 days, the last one is now."""
    now = now or NOW()
    l = time.localtime(now)
    if span == "day":
        h = time.mktime((*l[:4], 0, 0, 0, 0, -1))
        return [h - HOUR * i for i in range(23, -1, -1)] + [h + HOUR]
    return [time.mktime((l[0], l[1], l[2] - i, 0, 0, 0, 0, 0, -1)) for i in range(6, -2, -1)]


def spread(xs, es):
    """Seconds of the spans in each bucket."""
    out = [0.0] * (len(es) - 1)
    for a, b in xs:
        for i in range(len(out)):
            if a < es[i + 1] and b > es[i]:
                out[i] += min(b, es[i + 1]) - max(a, es[i])
    return out


def spans(js):
    return [(j["t"] - j["s"], j["t"]) for j in js]


def idle(now=None):
    """Spans in which jobs waited and none ran. A done job's start is its end minus its seconds."""
    now, wait, busy = now or NOW(), [], spans(log())
    for j in queue():
        a, s = ts(j["added"]), num(j.get("seconds"))
        b = {"waiting": now, "running": num(j.get("started"), now)}.get(j["state"], j["end"] - s)
        if a:
            wait.append((a, b))
        if j["state"] != "waiting":
            busy.append((b, now if j["state"] == "running" else j["end"]))
    return minus(union(wait), union(busy))


# ---- now: the running job and the next ones
OPTS = ("--size", "--seconds", "--mp", "--aspect", "--steps")


def shape(j):
    c = j["cmd"]
    return tuple(c[:3]), tuple(c[c.index(o) + 1] if o in c[:-1] else "" for o in OPTS)


def usual(j, js):
    """(seconds, number of like jobs, how like they are): the middle of the last 20 done ones; (None, 0, "") without any."""
    a, b = shape(j)
    done = [(x, shape(x)[1]) for x in js if x["state"] == "done" and num(x.get("seconds")) > 0 and x["id"] != j["id"] and "without its worker" not in str(x.get("why")) and shape(x)[0] == a]
    def big(o):   # picture points times seconds of film
        m = re.fullmatch(r"(\d+)x(\d+)", o[0])
        return int(m[1]) * int(m[2]) * float(o[1]) if m and re.fullmatch(r"\d+(\.\d+)?", o[1]) else 0
    ways = [(lambda o: o == b, None, "same work, same size"), (lambda o: o[:3] == b[:3], None, "same work, same size")]
    if me := big(b):
        ways += [(lambda o: o[0] == b[0] and big(o), big, "same picture size, reckoned to this length"), (big, big, "other sizes, reckoned to this size and length")]
    few = (None, 0, "")
    for like, unit, words in [*ways, (lambda o: True, None, "same work, other sizes")]:
        xs = [x["seconds"] / unit(o) * me if unit else x["seconds"] for x, o in done if like(o)][-20:]
        if len(xs) > 2:   # one or two may have waited for the graphics card: take more, less alike ones
            return statistics.median(xs), len(xs), words
        if xs and not few[1]:
            few = statistics.median(xs), len(xs), words
    return few


def limit(j, js):
    """The learned limit in seconds, from a like job whose size the log knows."""
    led = kept(str(STATE / "limits.json"))
    m = {os.path.splitext(f)[0].lower(): x for f, x in makers().items()}
    for x in reversed([x for x in js if x["state"] == "done" and shape(x) == shape(j)]):
        g = m.get(target(x).lower())
        if g and isinstance(led, dict) and isinstance(v := led.get(f"{g['tag']}|{g['size']}"), dict):
            return num(v.get("value")) or None
    return None


def source(j):
    """(file, what it is) of the picture a job starts from, ("", "") when it has none."""
    c = j["cmd"]
    cand = [(c[c.index("--first") + 1], "first picture of this take")] if "--first" in c[:-1] else []
    cand += [(x, "a picture it works from") for x in c[3:] if x.lower().endswith(PICS)]
    for x, words in cand:
        if (r := rel(x, j["cwd"] or None)) and (ROOT / r).is_file():
            return r, words
    return "", ""


def picture(j):
    """(file, what it is) to show for a job."""
    f, words = source(j)
    if f:
        return f, words
    fs = [f for f, m in makers().items() if j["project"] and m["project"] == j["project"] and f.lower().endswith(PICS + CLIPS) and m["kind"] != "finish"]
    f = next((f for f in reversed(fs) if (ROOT / f).is_file()), "")
    return f, "the last thing made for this production" if f else ""


def text_of(j):
    """The words a job draws from: --text, or the file it names inside a production."""
    c = j["cmd"]
    t = c[c.index("--text") + 1] if "--text" in c[:-1] else ""
    if t.startswith("@"):
        r = rel(t[1:], j["cwd"] or None)
        t = (kept(str(ROOT / r), lambda p: Path(p).read_text("utf-8", "replace")) or "") if r else ""
    return t.strip()[:3000]


def words_of(j):
    """A queue job in plain words."""
    c = j["cmd"]
    names = {("image", "make"): "new picture", ("image", "edit"): "changed picture", ("image", "inpaint"): "painted-over part", ("video", "make"): "new clip", ("video", "extend"): "longer clip", ("video", "upscale"): "larger clip", ("voice", "clone"): "spoken line",
             ("voice", "design"): "new voice", ("sfx", "make"): "sound effect", ("song", "make"): "song", ("image", "mask"): "mask"}
    return names.get(tuple(c[1:3]), " ".join([c[0].removesuffix(".py"), *(x for x in c[1:3] if re.fullmatch(r"[a-z-]+", x))]))


job_kind = lambda j: kind(".".join(j["cmd"][1:3])) if j["cmd"][0] == "media.py" else "finish"


def now():
    js, t = queue(), NOW()
    w = kept(str(render.WORKER))
    w = w if isinstance(w, dict) and {"pid", "born"} <= set(w) else None
    on, stop = render.alive(w), render.STOP.exists()
    held = {j["project"] for j in js if j["state"] == "waiting" and render.stopped(j["project"])}
    run = next((j for j in js if j["state"] == "running"), None)
    out = {"on": on, "stop": (render.STOP.read_text("utf-8", "replace") if stop else ""), "charge": render.CHARGE.exists(), "power": render.power(), "count": Counter(j["state"] for j in js), "run": None, "next": [], "held": sorted(held), "end": None, "unknown": 0, "live": LIVE}
    at = t
    if run:
        s, n, like = usual(run, js)
        gone = max(0.0, t - num(run.get("started"), t))
        left = None if s is None else max(0.0, s - gone)
        f, what = picture(run)
        out["run"] = {"id": run["id"], "project": run["project"], "shot": run["shot"], "kind": job_kind(run), "words": words_of(run), "gone": gone, "usual": s, "n": n, "like": like, "left": left, "limit": limit(run, js), "file": f, "what": what, "step": run.get("step", ""),
                      "cause": str(run.get("cause") or ""), "text": text_of(run), "alive": render.alive(run.get("child")) if isinstance(run.get("child"), dict) else None, "started": num(run.get("started")), "opts": {o[2:]: v for o, v in zip(OPTS, shape(run)[1]) if v}}
        at = t + (left or 0)
        out["unknown"] += s is None
    for j in sorted((j for j in js if j["state"] == "waiting" and j["project"] not in held), key=lambda j: (not j.get("first"), j["id"])):
        s, n, like = usual(j, js)
        out["next"].append({"id": j["id"], "project": j["project"], "shot": j["shot"], "words": words_of(j), "kind": job_kind(j), "usual": s, "n": n, "like": like, "file": source(j)[0], "start": at, "sure": not out["unknown"], "cause": str(j.get("cause") or ""), "first": bool(j.get("first"))})
        at += s or 0
        out["unknown"] += s is None
    if run or out["next"]:
        out["end"] = at
    return out


def live(frames):
    """What the stage plays: {run, jobs of the last hour with their start picture and result, frames [number, time, job, step, of]}. frames: Tape.list()."""
    js, t = queue(), NOW()
    made = {os.path.splitext(f)[0].lower(): f for f in makers()}
    out, run = [], None
    for j in js:
        if j["state"] == "waiting" or j["state"] != "running" and t - j["end"] > HOUR:
            continue
        on = j["state"] == "running"
        a = num(j.get("started"), t) if on else j["end"] - num(j.get("seconds"))
        out.append({"id": j["id"], "project": j["project"], "shot": j["shot"], "words": words_of(j), "kind": job_kind(j), "start": round(a, 2), "end": None if on else round(j["end"], 2), "ok": j["state"] != "failed",
                    "src": source(j)[0], "out": made.get(target(j).lower(), "") if j["state"] == "done" else "", "tag": ".".join(j["cmd"][1:3]), "pid": (j.get("child") or {}).get("pid"), "script": j["cmd"][0] != "media.py"})
        if on:
            s, n, like = usual(j, js)
            c = LIVE.get("comfy") or {}
            run = {"id": j["id"], "usual": s and round(s, 1), "n": n, "like": like, "step": x if c.get("steps_at", 0) >= a and (x := c.get("steps")) and x[0] > 0 and x[1] > 1 else None}   # 0 of 1 is the loader, not the drawing
    fs, other = [], {}
    for f in frames:
        x = [j for j in out if j["start"] <= f["at"] <= (j["end"] or t) + 1]
        j = next((j for j in x if j["pid"] and j["pid"] == f["pid"]), None) or next((j for j in x if j["tag"] == f["tag"]), None) or next((j for j in x if j["script"]), None)
        if not j:   # work that did not come through the queue
            j = other.setdefault(f["pid"], {"id": f"x{f['pid']}", "project": "", "shot": "outside the queue", "words": words_of({"cmd": ["media.py", *str(f["tag"]).split(".")]}), "kind": kind(str(f["tag"])), "start": f["at"] - 1, "end": f["at"], "ok": True, "src": "", "out": ""})
            j["end"] = f["at"]
        fs.append([f["n"], round(f["at"], 2), j["id"], f["step"], f["of"]])
    keep_ = ("id", "project", "shot", "words", "kind", "start", "end", "ok", "src", "out")
    return {"run": run, "jobs": [{k: j[k] for k in keep_} for j in sorted([*out, *other.values()], key=lambda j: j["start"])], "frames": fs}


def soon():
    """The files whose small pictures a page asks for next, the most wanted first."""
    js, new = queue(), [x["file"] for x in work(n=24)["items"]]
    shelves()   # worked out before somebody opens the tab
    src = lambda state: [source(j)[0] for j in js if j["state"] == state][:6]
    return [f for f in dict.fromkeys([*src("running"), *new[:6], *src("waiting"), *new[6:]]) if f]


# ---- productions: rows, stages, the inside of one
PATHS = {"film": ("Idea", "Script", "Design", "Storyboard", "Takes", "Cut", "Sound", "Final", "Release"), "manga": ("Idea", "Script", "Design", "Layout", "Panels", "Pages", "Final", "Release"), "song": ("Idea", "Lyrics", "Versions", "Final", "Release")}


def path(d):
    """[(stage, reached, what shows it)] from what lies on disk."""
    p, fs = d["name"], tree(PROJECTS / d["name"])
    n = lambda pat: sum(bool(re.fullmatch(pat, f, re.I)) for f in fs)
    e = kept(str(PROJECTS / p / "edit.json"))
    films, script = n(r"out/(?!.*animatic)[^/]*\.mp4"), n(r"script\.md")
    passed = any(isinstance(v := kept(str(PROJECTS / p / f)), dict) and v.get("pass") is True for f in fs if f.startswith("out/") and f.endswith(".verdict.json"))
    good = passed or "final" in d["approved"] or d["stage"] in ("finished", "released", "done")
    pack = n(r"release/[^/]+\.\w+") + n(r"out/[^/]*-release-[^/]*\.mp4")
    show = {"Idea": (bool(d["idea"]), "the idea is written"), "Script": (script, "script.md"), "Design": (x := n(r"(design|refs)/.*\.png") + len(d["assets"]), f"{x} design pictures and fixed library entries"),
            "Final": (good, "passed as a whole"), "Release": (pack, f"{pack} files to give out")}
    if d["kind"] == "manga":
        a, b, c = n(r"pages/[^/]*\.json"), n(r"panels[^/]*/[^/]*\.png"), n(r"out/\d+\.png")
        show |= {"Layout": (a, f"{a} pages planned"), "Panels": (b, f"{b} drawings"), "Pages": (c, f"{c} finished pages"), "Release": (pack + n(re.escape(f"out/{p}") + r"\.(pdf|cbz|epub)"), "the book file")}
    elif d["kind"] == "song":
        a = n(r"(takes|out|songs|sound)/[^/]*\.(flac|wav|mp3)")
        show |= {"Lyrics": (script + n(r"[^/]*lyrics[^/]*") + n(r"[^/]*\.abc"), "words or notes"), "Versions": (a, f"{a} recordings")}
    else:
        a, b, c = n(r"shots/[^/]*\.json"), n(r"stills/[^/]*\.png"), n(r"takes/[^/]*\.mp4")
        show |= {"Storyboard": (a + b, f"{a} shots planned, {b} stills"), "Takes": (c, f"{c} takes"), "Cut": (films, f"{films} cuts"), "Sound": (films and isinstance(e, dict) and len(e.get("sounds") or []), "the cut has its sounds")}
    return [(s, bool(show[s][0]), show[s][1] if show[s][0] else "nothing there yet") for s in PATHS.get(d["kind"], PATHS["film"])]


VERSION = re.compile(r"(.+?)-v(\d+)$")


def takes(p):
    """{shot: [files, oldest first]} of the clips in takes/."""
    out = {}
    for f in tree(PROJECTS / p):
        if f.startswith("takes/") and f.count("/") == 1 and f.lower().endswith(CLIPS) and (m := VERSION.fullmatch(f[6:].rsplit(".", 1)[0])):
            out.setdefault(m[1], []).append((int(m[2]), f))
    return {k: [f for _, f in sorted(v)] for k, v in sorted(out.items())}


def progress(d):
    """(finished, all, what is counted, takes made, takes kept)."""
    p = d["name"]
    fs, tk = tree(PROJECTS / p), takes(p)
    made, inside = sum(map(len, tk.values())), clips(p)
    if d["kind"] == "manga":
        ps = [q for _, x in pages(p) for q in x]
        drawn = [f for f in fs if re.fullmatch(r"panels[^/]*/[^/]*-v?\w*\d+\.png", f)]
        art = [q["art"] for q in ps if isinstance(q.get("art"), str) and q["art"] in fs]
        return len(art), len(ps) or None, "panels", len(drawn), len(set(art))
    if d["kind"] == "song":
        a = [f for f in fs if re.fullmatch(r"(takes|out|songs|sound)/[^/]*\.(flac|wav|mp3)", f)]
        return None, None, "versions", len(a), None
    ss = shots(p)
    if not ss:   # nobody wrote shot files: only the names of the takes are known
        return sum(any(f in inside for f in v) for v in tk.values()) if inside else None, len(tk) or None, "shots that have takes", made, len(inside & set(fs)) if inside else None
    got = [s for s in ss if isinstance(s.get("take"), str) and s["take"] in fs]
    return len(got), len(ss), "shots", made, len({s["take"] for s in got} | (inside & set(fs)))


def poster(p):
    fs = tree(PROJECTS / p)
    new = lambda pat: max((f for f in fs if re.fullmatch(pat, f)), key=lambda f: fs[f][1], default="")
    pick = [s["take"] for s in shots(p) if isinstance(s.get("take"), str) and s["take"] in fs]
    f = new(r"release/[^/]*\.(png|jpg)") or new(r"panels/(?!.*(?:mask|-colour-))[^/]*\.png") or new(r"out/0*1\.png") or (pick[0] if pick else "") or new(r"out/(?!.*animatic)[^/]*\.mp4") or new(r"stills/[^/]*(?<!mask)(?<!sheet)\.png") or new(r"panels/[^/]*\.png") or new(r"(design|refs)/[^/_]*\.png")
    return f"{base_of(p)}{f}" if f else ""


def tried():
    """{(production, kind): {(shot, step): [right, open, jobs]}}: the same count as render.py tries."""
    v, said = verdicts(), {}
    for j in log():
        if j["id"] in v:
            said |= {os.path.splitext(str(m))[0].lower(): v[j["id"]] for m in j["raw"].get("made") or []}
    g = {}
    for j in queue():
        c = j["cmd"]
        if j["project"] and j["shot"] and c[0] == "media.py" and len(c) > 2 and c[2] in render.MAKES:
            g.setdefault((j["project"], c[1]), {}).setdefault((j["shot"], j.get("step", "")), []).append(j)
    ans = lambda j: said.get(os.path.normpath(Path(j["cwd"], j["cmd"][j["cmd"].index("--out") + 1])).lower()) if "--out" in j["cmd"][:-1] else None
    return {k: {s: [len(x) == 1 and ans(x[0]) is True, len(x) == 1 and ans(x[0]) is None, len(x)] for s, x in q.items()} for k, q in g.items()}


def share(qs):
    """(right at the first try, all, not judged yet)."""
    return sum(x[0] for x in qs), len(qs), sum(x[1] for x in qs)


def rested(d, busy):
    """Why nobody works on it any more, "" for a live one."""
    if d["name"] in busy:
        return ""
    return d["stage"] if d["stage"] in OVER else "test" if re.match(r"(test|again\d*|scratch)-", d["name"]) else ""


def productions():
    js, q, es, out, first = log(), queue(), edges(), [], {}
    for (p, _), x in tried().items():
        first.setdefault(p, []).extend(x.values())
    busy = Counter(j["project"] for j in q if j["state"] in ("waiting", "running"))
    for n, d in projects().items():
        mine = [j for j in js if j["project"] == n]
        way = path(d)
        seen = max((i for i, x in enumerate(way) if x[1]), default=0)
        last = max([t for _, t in tree(PROJECTS / n).values()] + [j["t"] for j in mine] + [0])
        out.append({"name": n, "title": d["say"], "kind": d["kind"], "form": d.get("form") or d["kind"], "idea": str(d["idea"]), "stage": str(d["stage"]), "next": str(d["next"]), "path": way, "seen": seen, "rest": rested(d, busy),
                    "progress": progress(d), "strip": spread(spans(mine), es), "made": [sum(j["ok"] and j["kind"] != "finish" and es[i] <= j["t"] < es[i + 1] for j in mine) for i in range(24)], "kinds": {k: s for k in KINDS if (s := sum(j["s"] for j in mine if j["kind"] == k))}, "first": share(first.get(n, [])), "hours": sum(j["s"] for j in mine) / HOUR, "jobs": len(mine), "open": points(n), "last": last, "poster": poster(n), "queued": busy[n],
                    "asks": [a for a in d["asks"] if not a.get("answer")]})
    return {"rows": sorted(out, key=lambda x: (bool(x["rest"]), not x["queued"], -x["last"])), "edges": es, "lost": sum(j["s"] for j in js if not j["project"]) / HOUR}


def sure(fn, *a):
    """An answer of story.py or gate.py; None when a damaged file stops them."""
    try:
        return fn(*a)
    except (No, OSError, ValueError, KeyError, TypeError, AttributeError, IndexError):
        return None


def like(n, *more):
    """A key that changes when a file of this production changes."""
    return hash(frozenset(tree(PROJECTS / n).items())), *more


def points(n):
    """What still stands between this production and its release (gate.py open), None when it cannot be read."""
    return once(("points", n), like(n, stamp(STATE / "steps.json")), lambda: sure(gate.points, n))


def waits(n):
    """{shot or panel: its next step} and the steps of the whole, as story.py next says it. Slow the first time: dash.py asks early."""
    js = [(j["id"], j["state"]) for j in queue() if j["project"] == n]
    mine = [j["id"] for j in log() if j["project"] == n]
    def work():
        one, whole = {}, []
        for x in (sure(story.next_, n) or (0, []))[1]:
            i, _, t = x.partition(": ")
            if re.fullmatch(r"[\w-]+", i) and i not in ("outdated",):
                one[i] = t
            else:
                whole.append(x)
        return one, whole
    return once(("waits", n), like(n, tuple(js), tuple(verdicts().get(i) for i in mine)), work)


def effort(n):
    """{shot or panel: [jobs that drew or spoke, seconds of the graphics card]}, by story.py's own reading of the records."""
    def work():
        g = {}
        for j in sure(story.made, n) or []:
            x = g.setdefault(story.item_of(j["files"][0]), [0, 0.0])
            x[0] += kind(j["tag"]) != "finish"
            x[1] += num(j.get("seconds"))
        return g
    return once(("effort", n), (stamp(STATE / "jobs.jsonl"), n), work)


COLS = {"film": (("still", "Picture", "The first picture of the shot; the number: how many were made"), ("still_ok", "passed", "Picky said yes to the picture"), ("take", "Takes", "The moving shot; the number: how many were made"), ("take_ok", "passed", "A take was chosen"), ("sound", "Voice", "The spoken line lies on the disk; empty: nobody speaks here"), ("cut", "In the film", "It lies in the newest cut")),
        "manga": (("take", "Drawn", "The number: how many drawings were made"), ("take_ok", "passed", "A drawing was chosen"), ("cut", "On the page", "The finished page holds it"))}


def board(d):
    """[(scene or page, [{id, file, cells {column: (state, number, why)}, jobs, seconds, next}])]. States: made, good, refused, open, old, run, wait, none, na."""
    n, fs = d["name"], tree(PROJECTS / d["name"])
    base, eff, (nexts, whole) = base_of(n), effort(n), waits(n)
    old = " ".join(sure(gate.stale, n) or [])
    run = {}
    for j in queue():
        if j["project"] == n and j["state"] in ("running", "waiting"):
            c = "still" if j["cmd"][1:2] == ["image"] and d["kind"] != "manga" else "sound" if j["cmd"][1:2] == ["voice"] else "take"
            if run.get((j["shot"], c), ("",))[0] != "run":
                run[j["shot"], c] = "run" if j["state"] == "running" else "wait", f"job {j['id']} " + ("runs now" if j["state"] == "running" else "waits in the queue")
    vs = {}
    for f in fs:
        if re.fullmatch(r"(stills|takes|panels)/[^/]+\.(png|mp4)", f) and not re.search(r"(mask|sheet)\.png$", f):
            vs.setdefault((f.split("/")[0], story.item_of(f)), []).append(f)
    newest = lambda a, i: sorted(vs.get((a, i), []), key=lambda f: fs[f][1])
    def ok(f, taken, words):
        """The answer about the newest file, or about the one that was taken."""
        if taken:
            return ("old", 0, "passed, but the shot was changed since") if re.search(rf"(?<![\w-]){re.escape(taken)} was passed", old) else ("good", 0, words)
        if not f:
            return "none", 0, "nothing to judge yet"
        s, why = judged(base + f, ())
        return s, 0, why
    def row(i, cells, f):
        for (a, c), (s, why) in run.items():
            if a == i and c in cells:
                cells[c] = s, cells[c][1], why
        e = eff.get(i, [0, 0.0])
        return {"id": i, "file": base + f if f else "", "cells": cells, "jobs": e[0], "seconds": e[1], "next": nexts.get(i, "")}
    made = lambda xs, more=0: ("made", max(len(xs), more), many(max(len(xs), more))) if xs or more else ("none", 0, "nothing made yet")
    many = lambda k: f"{k} made"
    out = {}
    if d["kind"] == "manga":
        for pg, ps in pages(n):
            page = fs.get(f"out/{pg}.png")
            for q in ps:
                i = f"{pg}-{q.get('id')}"
                art = q["art"] if isinstance(q.get("art"), str) and q["art"] in fs else ""
                xs = newest("panels", i)
                f = art or (xs[-1] if xs else "")
                on = ("none", 0, "no finished page yet") if not page or not art else ("good", 0, f"in page {pg}") if page[1] >= fs[art][1] else ("old", 0, "the page is older than this drawing")
                out.setdefault(f"Page {pg.lstrip('0') or pg}", []).append(row(i, {"take": made(xs or ([art] if art else [])), "take_ok": ok(f, art if q.get("seen") or art and judged(base + art)[0] == "good" else "", "picky passed it for the page"), "cut": on}, f))
        return list(out.items()), whole
    e = kept(str(PROJECTS / n / "edit.json"))
    clips_ = [c for c in (e.get("clips") if isinstance(e, dict) else None) or [] if isinstance(c, dict) and isinstance(c.get("file"), str)]
    ss = shots(n) or [{"id": i} for i in takes(n)]
    for s in ss:
        i = s["id"]
        a, b = newest("stills", i), newest("takes", i)
        still = s["still"] if isinstance(s.get("still"), str) and s["still"] in fs else ""
        take = s["take"] if isinstance(s.get("take"), str) and s["take"] in fs else ""
        used = [c["file"] for c in clips_ if c.get("shot") == i or story.item_of(c["file"]) == i]
        core = lambda f: re.sub(r"[.-](up|final|fixed)[\w-]*(?=\.\w+$)", "", f)   # a larger or repaired copy of a take is that take
        cells = {"still": made(a or ([still] if still else [])), "still_ok": ok(still or (a[-1] if a else ""), still if take or still in (s.get("passed") or {}) else "", "passed" if still in (s.get("passed") or {}) else "a passed take was made from it"),
                 "take": made(b), "take_ok": ok(b[-1] if b else "", take, "chosen for the film"),
                 "sound": ("na", 0, "nobody speaks here") if not isinstance(s.get("line"), dict) else ("good", 0, str(s["line"].get("text") or "")[:200]) if s["line"].get("file") in fs else ("none", 0, "the line is not spoken yet"),
                 "cut": ("none", 0, "not in the cut") if not used else ("old", 0, f"the cut uses {used[0]}, not the chosen take") if take and core(take) not in map(core, used) else ("good", 0, "in the cut")}
        out.setdefault(f"Scene {s['scene']}" if s.get("scene") else "", []).append(row(i, cells, take or (b[-1] if b else "") or still or (a[-1] if a else "")))
    return list(out.items()), whole


def versions(n):
    """[{name, language, shape, state, text, captions}] from story.py table: every cut and book."""
    out = []
    for l in once(("versions", n), like(n), lambda: sure(story.table, n)) or []:
        if m := re.match(r"\s+captions (\w+)(.*)", l):
            if out:
                out[-1]["captions"].append(m[1] + (" (out of date)" if m[2] else ""))
        elif m := re.match(r"(\S+)\s+(?:(\d+)x(\d+)\s+)?(.+)", l):
            w, h = int(m[2] or 0), int(m[3] or 0)
            t = m[4].strip()
            out.append({"name": m[1], "shape": "book" if m[1].endswith(".pdf") else "?" if not w else "wide 16:9" if w > h * 1.2 else "phone 9:16" if h > w * 1.2 else "square", "text": t, "captions": [],
                        "v": (re.match(r"v\d+", t) or [""])[0], "state": "none" if t == "not cut" else "old" if "OUT OF DATE" in t else "refused" if "refused" in t else "open" if "not judged" in t else "good", "out": "delivered" in t or "released" in t})
    return out


def production(n):
    """The inside of one production."""
    d = projects().get(n)
    if not d:
        return None
    fs, base = tree(PROJECTS / n), base_of(n)
    groups, whole = board(d) if d["kind"] != "song" else ([], [])
    songs = [base + f for f in sorted(fs, key=lambda f: -fs[f][1]) if re.fullmatch(r"(takes|out|songs|sound)/[^/]*\.(flac|wav|mp3)", f)] if d["kind"] == "song" else []
    pack = [{"file": base + f, "size": s, "at": t} for f, (s, t) in sorted(fs.items()) if f.startswith("release/") and f.count("/") == 1 or re.fullmatch(r"out/[^/]*\.(pdf|cbz|epub)", f)]
    ps, by = sure(story.promises, n) or ({}, {})
    return {"d": d, "groups": groups, "cols": COLS.get(d["kind"], COLS["film"]), "whole": whole, "songs": [{"file": f, "state": (j := judged(f, chosen(n)))[0], "why": j[1]} for f in songs], "pack": pack, "script": "script.md" in fs, "proof": [base + f for f in sorted(fs) if re.fullmatch(r"faults/[^/]*\.png", f)],
            "open": points(n), "versions": versions(n), "decisions": [x for x in d.get("decisions") or [] if isinstance(x, dict)], "promises": [(k, t, by.get(k) or []) for k, t in ps.items()], "events": once(("events", n), like(n, stamp(STATE / "mail.jsonl")), lambda: sure(story.events, n)) or []}


# ---- shelf: what belongs to which shot, page or asset of a production
PARTS = {"cuts": "Finished and cuts", "versions": "Versions", "stems": "Stems", "video": "Lyric video", "characters": "Characters", "places": "Places", "props": "Props", "voices": "Voices", "scenes": "Scenes", "pages": "Pages", "sounds": "Sounds and music", "parts": "Masks, titles, plates, notes", "release": "Release pack", "other": "Other files"}
PLURAL = {"character": "characters", "place": "places", "prop": "props", "voice": "voices"}
BOOKS = (".pdf", ".cbz", ".epub")
HELP = re.compile(r"(^|[._/-])(mask|sheet|sheets|review|raw|seams|match|close|crop|contact_sheet|tmp|refs?)([._-]|$)|(mask|sheet)\.png$|panels/.*-colour-v\d+\.|out/.*\.colour\.", re.I)   # made on the way to something, never the thing itself
PLAN = re.compile(r"(floor|_)?(plan|board|casting|rooms|sheets?|animatic|contact)", re.I)
PEOPLE, SPOTS = re.compile(r"(man|woman|boy|girl|couple|child|people|crowd|oldman)s?$"), re.compile(r"(room|hut|house|office|street|well|hall|landing|lab|place|tree|roof|yard|lake|shop|pantry)s?$")
VIEWS = ("face", "front", "wide", "main", "master", "three", "side", "back")
slug = lambda t: re.sub(r"[^\w.-]+", "-", str(t).strip()).strip("-") or "x"
bare = lambda t: re.fullmatch(r"(\w+ )?\d*", str(t)) is not None   # "2", "season 1": a number is no name


def file_kind(f, taken=()):
    """The kind of work a file is, by the job that made it; a numbered try that was only put together counts like a drawn one."""
    j, x = makers().get(f), f.lower()
    if f in taken:
        return "picture" if x.endswith(PICS) else "clip" if x.endswith(CLIPS) else "voice"
    if re.fullmatch(r"out/.*\.mp4", owner(f)[1]):
        return "cut"
    if HELP.search(owner(f)[1] or f.split("/", 2)[-1]):
        return "finish"
    if j and j["kind"] != "finish":
        return j["kind"]
    if x.endswith(AUDIO):
        return "sound" if "/fx-" in x or not re.search(r"(cast|sample|voice|line|dry|/l\d)", x) else "voice"
    if j and not re.search(r"/(stills|takes|panels[^/]*)/", f):
        return "finish"
    return "picture" if x.endswith(PICS) else "clip" if x.endswith(CLIPS) else "finish"


def levels(xs):
    """Leaves out a level with one member and no name: a single film does not show "season 1". xs: [[(key, label), ...]] of one part."""
    for i in range(max(map(len, xs), default=0)):
        ks = {x[i] for x in xs if len(x) > i}
        if len(ks) == 1 and bare(next(iter(ks))[1]):
            return levels([x[:i] + x[i + 1:] for x in xs])
    return xs


def shot_finder(n, ss, js, fs):
    """file -> the ids of its shots. First what the shot files say, then the jobs, then the names of files that are sure, last the name alone."""
    ids, sure_, stems = [s["id"] for s in ss], {}, {}
    def tell(f, i):
        sure_.setdefault(f.lower(), {})[i] = 1
        if re.match(r"(stills|takes)/", f):
            stems.setdefault(story.item_of(f), Counter())[i] += 1
    known = lambda t: next((i for i in ids if i == t), None) or next((i for i in sorted(ids, key=len, reverse=True) if re.match(re.escape(i) + r"(?![a-zA-Z0-9])", t)), None)
    end = lambda t: x[0] if len(t) > 1 and len(x := [i for i in ids if i.endswith(t)]) == 1 else None
    label = lambda t: known(t := re.sub(r"^(still|take|line|shot)-", "", t)) or end(t)
    for s in ss:
        for f in [s.get(k) for k in ("still", "end", "take")] + [s["line"].get("file") if isinstance(s.get("line"), dict) else None] + list(s.get("passed") or {}):
            if isinstance(f, str) and f:
                tell(f, s["id"])
    lines = {re.sub(r"-(loud|mix|dry)$", "", story.item_of(s["line"]["file"])): s["id"] for s in ss if isinstance(s.get("line"), dict) and isinstance(s["line"].get("file"), str)}
    base = len(base_of(n))
    for j in js:
        if not (i := label(str(j["shot"]))):
            continue
        if t := target(j)[base:]:
            tell(t, i)
        for a in j["cmd"][3:]:
            if a.lower().endswith(PICS) and re.match(r"(?i)stills/", r := rel(a, j["cwd"] or None)[base:]):
                tell(r, i)
    def of(f):
        name, folder, stem = f.rsplit("/", 1)[-1], f.split("/")[0], re.sub(r"^board-", "", story.item_of(f))
        if x := sure_.get(f.lower()) or sure_.get(os.path.splitext(f)[0].lower()):
            return list(x)
        if folder == "sound":
            i = lines.get(stem) or next((lines[k] for k in sorted(lines, key=len, reverse=True) if re.match(re.escape(k) + r"(?![a-zA-Z0-9])", name)), None)
            return [i] if i else []
        if folder in ("stills", "takes"):
            i = known(stem) or (max(stems[stem], key=stems[stem].get) if stem in stems else None) or end(stem) or known(re.sub(r"[_.].*", "", stem)) or end(re.sub(r"(?<=\d)[a-z]$|-.*", "", stem))
            i = i or next((i for i in sorted(ids, key=len, reverse=True) if folder == "takes" and re.match(re.escape(i) + r"\d", stem)), None)
            return [i] if i else []
        i = known(stem)   # any other folder: only a name that says clearly "shot"
        return [i] if i and re.match(r"[a-z]+\d{2}", i) else []
    return of


def wanted(n):
    """{asset: the shots or pages that name it} of one production."""
    out = {}
    for s in shots(n):
        for a in {*(s.get("assets") or []), s["line"].get("who") if isinstance(s.get("line"), dict) else None}:
            if isinstance(a, str) and "/" in a:
                out.setdefault(a, []).append(s["id"])
    for p, x in pages(n):
        for a in dict.fromkeys(a for q in x for a in [*(q.get("assets") or []), *(w.get("who") for w in q.get("words") or [] if isinstance(w, dict))] if isinstance(a, str) and "/" in a):
            out.setdefault(a, []).append(f"page {p.lstrip('0') or p}")
    return out


def episodes(n):
    x = kept(str(PROJECTS / n / "series.json"))
    return [y for y in (x.get("episodes") if isinstance(x, dict) else None) or [] if isinstance(y, dict) and isinstance(y.get("project"), str) and y["project"] != n and (PROJECTS / y["project"]).is_dir()]


def asset_finder(ids, told):
    """name of a design picture -> the asset. ids: the assets that shots, pages and the production name. told: {file: asset} from book.json."""
    by = {i.split("/", 1)[1]: i for i in ids if "/" in i and not i.startswith("voice/")}
    def of(f, voices=()):
        if f in told:
            return told[f]
        t = re.sub(r"^(cast|crop|mask|ref|test|lines?|voice)-", "", story.item_of(f))
        for a in sorted(by, key=len, reverse=True):
            if re.match(re.escape(a) + r"(?![a-z])", t):
                return by[a]
        one = re.sub(r"\d+[a-z]?$", "", re.split(r"[-_.]", t)[0]).lower()
        rest, near = t[len(one):], [a for a in by if len(one) > 2 and one in a.split("-")]
        if len(near) > 1 and "wide" in rest:
            near = [a for a in near if by[a].startswith("place/")]
        if len(near) == 1:
            return by[near[0]]
        if not one or PLAN.match(one) or PLAN.search(t):
            return None
        if f.count("/") > 1 and not f.startswith("stills/design/") or len(one) < 3 or HELP.search(f):   # an old or helper picture of nothing we know
            return None
        if one in voices or PEOPLE.search(one) or re.search(r"[-_](face|heads|sitting)", rest) and not SPOTS.search(one):
            return f"character/{one}"
        return f"place/{one if SPOTS.search(one) or 'wide' in rest else t}" if SPOTS.search(t) or SPOTS.search(one) or "wide" in rest else f"prop/{one}"
    return of


def pack_part(f):
    x = f.rsplit("/", 1)[-1].lower()
    return next((g for g, p in (("Trailer", r"trailer|teaser|(^|-)ad-.*mp4"), ("Posters", "poster|title"), ("Covers", "cover"), ("Handout", "handout|press|leaflet"), ("Texts", r"\.(srt|txt|md|vtt)$|text"), ("Film and book", r"\.(mp4|pdf|cbz|epub|flac|wav|mp3)$")) if re.search(p, x)), "Pictures")


def marks():
    """{production: what the job record and the judges say about its files}, short: a new job of one production leaves the others as they are."""
    js, v, r = log(), verdicts(), reasons()
    def work():
        out = {}
        for j in js:
            out.setdefault(j["project"], []).append((j["id"], v.get(j["id"]), *(r.get(f) for f in j["files"][:1])))
        return {p: hash(tuple(x)) for p, x in out.items()}
    return once("marks", said_at(), work)


def shelf(n, q=None, every=4):
    """Everything of one production, one entry for each thing: [{id, path [(key, label)], what, name, files, main, state, why, busy, ...}], in the order of PARTS. every: how old the look at the folder may be."""
    q = [j for j in (queue() if q is None else q) if j["project"] == n]
    tree(PROJECTS / n, every)
    return once(("shelf", n), (hash(frozenset(_trees[PROJECTS / n][1].items())), marks().get(n), tuple((j["id"], j["state"]) for j in q), stamp(LIB)), lambda: sure(_shelf, n, q) or [])


def shelves(p=""):
    """{production: its shelf}, the folder of p looked at anew."""
    q = queue()
    return {n: shelf(n, q, 4 if n == p else 25) for n in projects()}


def _shelf(n, js):
    d, base, all_ = projects()[n], base_of(n), _trees[PROJECTS / n][1]
    fs = {f: t for f, (_, t) in all_.items() if f.lower().endswith(PICS + CLIPS + AUDIO + BOOKS) or f.startswith("release/") and f != "release/list.json"}
    ss, pg, out, left = shots(n), pages(n), [], set(fs)
    picked, busy = {f[len(base):] for f in chosen(n)}, {}
    b = kept(str(PROJECTS / n / "book.json"))
    b = b if isinstance(b, dict) else {}
    new = lambda xs: sorted(xs, key=lambda f: -fs[f])
    def put(part, way, what, i, name, files, main="", **more):
        """main: the chosen file; without one the newest real try."""
        files = [f for f in dict.fromkeys(files) if f in fs]
        left.difference_update(files)
        if what in ("shot", "panel") and main not in fs:   # a spoken line alone is no picture of the shot
            main = next((f for f in files if not f.startswith("sound/") and not HELP.search(f)), "-")
        ks = {f: file_kind(base + f, {base + p for p in picked | {main}}) for f in files}
        main = main if main in fs else "" if main == "-" else next((f for f in files if ks[f] != "finish"), files[0] if files else "")
        s, why = ("open", "nothing made yet") if not main else cut_state(base + main) if ks.get(main) == "cut" else judged(base + main, {base + p for p in picked})
        out.append({"id": i, "part": part, "way": way, "what": what, "name": name, "files": [base + f for f in files], "kinds": {base + f: k for f, k in ks.items()}, "main": base + main if main else "", "state": s, "why": why, "marks": {base + f: cut_state(base + f)[0] if k == "cut" else judged(base + f, {base + p for p in picked})[0] for f, k in ks.items()}, "at": max((fs[f] for f in files), default=0), "project": n, "busy": None, "text": "", "info": "", "say": "", **more})
        return out[-1]
    seq = [s for s in ss] or [{"id": i} for i in takes(n)]
    of = shot_finder(n, seq, js, fs)
    lost = sorted({m[1] for f in fs if re.fullmatch(r"takes/[^/]+\.mp4", f) and not of(f) and (m := VERSION.fullmatch(f[6:-4]))}) if ss else []   # takes of shots that were joined, split or dropped
    if lost:
        seq += [{"id": i, "lost": 1} for i in lost]
        of = shot_finder(n, seq, js, fs)
    for j in js:
        if j["state"] in ("running", "waiting") and busy.get(j["shot"], ("",))[0] != "run":
            busy[re.sub(r"^still-", "", str(j["shot"]))] = ("run" if j["state"] == "running" else "wait"), f"job {j['id']}, {words_of(j)}: " + ("runs now" if j["state"] == "running" else "waits in the queue")
    song = d["kind"] == "song"
    # books first: a panel or a page has its number in the name
    shot_of, mine = {}, {}
    if pg:
        ps = {f"{p}-{q.get('id')}" for p, x in pg for q in x}
        for f in fs:
            m = re.search(r"(?<!\d)(\d{3})(?:-(p\d+\w*))?(?=[-_.])", f.rsplit("/", 1)[-1])
            if m and not f.startswith(("release/", "tmp/")):
                i = f"{m[1]}-{m[2]}" if m[2] else m[1]
                shot_of[f] = i if i in ps else m[1] if m[1] in dict(pg) else None
    for f in fs:
        if not shot_of.get(f) and not f.startswith("release/"):
            for i in of(f):
                mine.setdefault(i, []).append(f)
    # cuts and books
    group = {}
    if not song:
        for f in new(fs):
            if f.startswith("out/") and f.lower().endswith(CLIPS + BOOKS) and "-release-" not in f:
                x = f.split("/")[1] if f.count("/") > 1 and VERSION.fullmatch(f.split("/")[1]) and not re.search(r"-v\d+\.", f) else f.rsplit("/", 1)[-1].rsplit(".", 1)[0]   # out/<cut>-v6/phone.mp4 is a form of that cut
                group.setdefault((m[1] if (m := VERSION.fullmatch(x)) else x) + ("" if f.lower().endswith(CLIPS) else " (book)"), []).append(f)
        for g, xs in group.items():
            xs.sort(key=lambda f: f.count("/"))
            help_ = [f for f in fs if f.startswith("out/") and f not in xs and not shot_of.get(f) and f.lower().endswith(PICS + AUDIO) and any(f.rsplit("/", 1)[-1].startswith(x.rsplit("/", 1)[-1].rsplit(".", 1)[0] + ".") or f.startswith(x.rsplit(".", 1)[0] + "/") for x in xs)]
            passed = next((f for f in xs if cut_state(base + f)[0] == "good"), "")
            put("cuts", [], "cut", g, d["say"] if g == n else g, xs + new(help_), passed or xs[0], info=(m[0] if (m := re.search(r"v\d+$", (passed or xs[0]).rsplit(".", 1)[0])) else ""), book=g.endswith("(book)"), old=bool(passed and passed != xs[0]))
        out.sort(key=lambda x: (bool(x["book"]) != (d["kind"] == "manga"), x["state"] != "good", re.search("animatic|test|trailer|reel|blind", x["name"]) is not None, -x["at"]))
    else:
        for part, pat in (("stems", r"(.*/)?stems?/.*|.*[-_.]stem[-_.].*"), ("video", r".*\.(mp4|webm)"), ("versions", r"(takes|out|songs|sound)/.*\.(flac|wav|mp3|ogg)")):
            for f in new(f for f in fs if f in left and re.fullmatch(pat, f, re.I)):
                put(part, [], "sound" if part != "video" else "cut", f, f.rsplit("/", 1)[-1], [f])
    # people, places, things and their voices
    named = wanted(n)
    eps = [y["project"] for y in episodes(n)]
    for e in eps:   # a series holds what several of its episodes need, an episode what only it needs
        for a, xs in wanted(e).items():
            named.setdefault(a, []).extend(f"{e} {x}" for x in xs)
    home = next((x for x in projects() if n in [y["project"] for y in episodes(x)]), "")
    shared = Counter(a for y in episodes(home) for a in wanted(y["project"])) if home else {}
    if eps:
        named = {a: xs for a, xs in named.items() if len({x.split(" ")[0] for x in xs}) > 1}
    ids = {a: len(xs) for a, xs in named.items() if shared.get(a, 0) < 2}
    pins = d["assets"] if isinstance(d["assets"], dict) else {}
    told = {f: a for a, xs in (b.get("drawn") or {}).items() for f in xs if isinstance(f, str)}
    lib = {x["id"]: x for x in once("lib", int(NOW() // 5), library)}
    voiced = {re.sub(r"^voice-", "", m[1]): 1 for f in fs if (m := re.match(r"sound/(.+?)-(cast|sample)", f))}
    voiced |= {re.sub(r"\d+$", "", re.split(r"[-_.]", f.rsplit("/", 1)[-1])[0]): 1 for f in fs if re.search(r"^(design|refs)/[^/]*[-_](face|heads)", f)}
    of_asset, own, voice = asset_finder({*named, *pins, *told.values()}, told), {}, {}
    for f in new(fs):
        if f not in left or shot_of.get(f) or any(f in x for x in mine.values()):
            continue
        folder = f.rsplit("/", 1)[0].split("/")
        if m := re.match(r"sound/(.+?)-(cast|sample)", f):
            voice.setdefault(m[1], []).append(f)
        elif folder[0] in ("design", "refs", "cast") or folder[:2] == ["stills", "design"] or folder == ["stills"]:
            if (a := of_asset(f, voiced)) and (folder != ["stills"] or a in ids or a in pins):
                own.setdefault(a, []).append(f)
    bare_ = [a for a in ids if a.startswith("place/") and a not in own]   # a place without a picture gets the one most of its shots were drawn from
    for a in bare_:
        c = Counter(b for j in js for x in j["cmd"][3:] if x.lower().endswith(PICS) and j["shot"] in named[a] for b, fs_ in own.items() if b not in ids and b.startswith("place/") and rel(x, j["cwd"] or None)[len(base):] in fs_)
        if c and c.most_common(1)[0][1] >= 3:
            own[a] = own.pop(c.most_common(1)[0][0])
    front = lambda f: (bool(HELP.search(f)), next((i for i, v in enumerate(VIEWS) if v in f.rsplit("/", 1)[-1]), 9), -fs[f])
    for a in sorted({*ids, *pins, *own, *(f"voice/{v}" for v in voice)}, key=lambda a: (-ids.get(a, 0), a)):
        k, _, name = a.partition("/")
        if k not in PLURAL:
            continue
        xs, x = voice.get(name, []) if k == "voice" else own.get(a, []), lib.get(a)
        use = named.get(a, []) if k != "voice" else [s["id"] for s in ss if isinstance(s.get("line"), dict) and str(s["line"].get("who")).endswith("/" + name)]
        t = put(PLURAL[k], [], "asset", name, name, xs, min(xs, key=front, default=""), use=use, kind=k, asset=a, views=[])
        if x and (a in pins or k == "voice"):
            t |= {"main": next((x["files"][v] for v in (*VIEWS, "sample") if v in x["files"]), t["main"]), "views": list(x["files"].values()), "text": x["text"]}
            t["files"] = t["views"] + t["files"]
            t["kinds"] |= {f: "voice" if k == "voice" else "picture" for f in t["views"]}
            t |= {"state": "good", "say": f"locked v{pins.get(a) or x['current']}", "why": "a fixed version of the library" + (f", {x['test']}" if x["test"] else "")} if x["current"] else {"state": "open", "say": "draft", "why": "a draft in the library, not locked yet"}
        else:
            t["info"] = "draft"
    # shots, in the order of the film; pages and panels in reading order
    way = lambda *xs: [(slug(l), l) for l in xs if l]
    word = lambda w, v: "" if v in (None, "") else f"{w} {v}" if re.fullmatch(r"\d+\w?", str(v)) else str(v)
    for s in seq if not song and (seq and (not pg or ss)) else []:
        i, xs = s["id"], new(mine.get(s["id"], []))
        take, still = (s[k] if isinstance(s.get(k), str) and s[k] in fs else "" for k in ("take", "still"))
        clips_, pics = [f for f in xs if f.startswith("takes/") and f.lower().endswith(CLIPS)], [f for f in xs if f.startswith("stills/") and not HELP.search(f)]
        first, last_ = still or next((f for f in pics if "end" not in f), ""), s["end"] if isinstance(s.get("end"), str) and s["end"] in fs else ""
        order = [f for f in (take, *clips_, first, last_, *pics) if f]
        t = put("scenes", way("Not in the shot list") if s.get("lost") else way(word("Act", s.get("act")) or word("Sequence", s.get("sequence")), word("Scene", s.get("scene"))), "shot", i, i, order + xs, take or next(iter(clips_), "") or first, text=str(s.get("action") or ""), use=[a.split("/")[1] for a in s.get("assets") or [] if "/" in str(a)], ends=[base + f for f in (first, last_) if f], tries=len(clips_ or pics), of="takes" if clips_ else "pictures")
        t["busy"] = next((v for k, v in busy.items() if k == i or s.get("still") is None and k.startswith(i + "-") or len(k) > 1 and i.endswith(k)), None)
        if t["main"] and t["state"] == "good" and not clips_:
            t["say"] = "picture good"
    vols, one = b.get("volume") or d.get("volume"), b.get("chapter") or d.get("chapter")
    for p, x in pg:
        y = kept(str(PROJECTS / n / "pages" / f"{p}.json"))
        w = way(word("Volume", y.get("volume") or vols), word("Chapter", y.get("chapter") or one)) + [(p, f"Page {p.lstrip('0') or p}")]
        have, inner = {}, []
        for f in fs:
            if f in left and (shot_of.get(f) or "").split("-")[0] == p:
                have.setdefault(shot_of[f], []).append(f)
        for q in x:
            i = f"{p}-{q.get('id')}"
            xs, art = new(have.get(i, [])), q["art"] if isinstance(q.get("art"), str) and q["art"] in fs else ""
            tries_ = [f for f in xs if re.match(r"panels[^/]*/", f) and not HELP.search(f)]
            t = put("pages", w, "panel", i, f"{p.lstrip('0') or p}, panel {str(q.get('id')).lstrip('p')}", [f for f in (art, *tries_) if f] + xs, art or next(iter(tries_), ""), text=str(q.get("picture") or q.get("action") or ""), tries=len(tries_), of="drawings", use=[a.split("/")[1] for a in q.get("assets") or [] if "/" in str(a)])
            t["busy"] = busy.get(i)
            if art and q.get("seen") and t["state"] != "good":
                t |= {"state": "good", "why": "picky passed it for the page"}
            inner.append(out.pop())
        xs = sorted(have.get(p, []), key=lambda f: (f.count("/") > 1 or HELP.search(f) is not None, not f.startswith("out"), "-v" in f.split("/")[0], -fs[f]))
        t = put("pages", w, "page", p, f"Page {p.lstrip('0') or p}", xs, xs[0] if xs else "", spread=y.get("spread") is True, text="; ".join(q["text"] for q in inner if q["text"]), panels=[q["main"] for q in inner if q["main"]], done=(sum(q["state"] == "good" for q in inner), len(inner)))
        if not t["main"] and t["panels"]:
            t["main"] = t["panels"][0]
        if xs and not xs[0].startswith("out"):
            t["info"] = "rough"
        st = {q["state"] for q in inner if q["main"]}
        t["state"], t["why"] = ("good", "every panel is chosen") if inner and t["done"][0] == len(inner) else ("refused", "refused: " + ", ".join(q["name"] for q in inner if q["state"] == "refused")) if "refused" in st else ("open", f"{t['done'][0]} of {len(inner)} panels chosen")
        t["busy"] = next((q["busy"] for q in inner if q["busy"]), None)
        out.extend(inner)
    # sounds, the pack, the rest
    group = {}
    for f in new(f for f in fs if f in left and f.startswith("sound/")):
        group.setdefault(re.sub(r"-(cut|trim|mix|loud)$|-t?\d+$|(?<=[a-z])\d+$", "", re.sub(r"-(cut|trim|mix|loud)$", "", story.item_of(f))), []).append(f)
    for g, xs in group.items():
        put("sounds", [], "sound", g, g, xs)
    pack = [f for f in fs if f.startswith("release/")] + [f for f in fs if re.fullmatch(r"out/[^/]*-release-[^/]*\.mp4", f)]
    for t in [t for t in out if t["part"] == "cuts" and re.search(r"(^|[-_])reel([-_]|$)", t["name"])]:   # it stands at the film and in the pack
        out.append({**t, "part": "release", "way": way("Reels")})
    for f in sorted(pack, key=lambda f: (pack_part(f), f)):
        put("release", way(pack_part(f)), "file", slug(f), f.rsplit("/", 1)[-1], [f], f, size=all_[f][0])
    for x in projects().values():   # a reel cut from this film
        if x.get("cut_from") == n:
            put("release", way("Reels"), "production", x["name"], x["say"], [], text=str(x["idea"]), go=x["name"])
    for f in new(left):
        folder = f.rsplit("/", 1)[0] if "/" in f else "top folder"
        put("parts" if folder.split("/")[0] in ("parts", "scores", "footage", "notes") else "other", way(folder.replace("/", " / ")), "file", slug(f), f.rsplit("/", 1)[-1], [f], f, size=all_[f][0])
    for part in PARTS:
        xs = [x for x in out if x["part"] == part]
        for x, w in zip(xs, levels([x["way"] for x in xs])):
            x["way"] = w
    at = {k: i for i, k in enumerate(PARTS)}
    return sorted(out, key=lambda x: at[x["part"]])


def stacks():
    """The productions as they belong together: [{key, label, name (a production) or "", kids}]. A series holds its seasons and episodes, an album its songs; a level with one unnamed member is left out."""
    ps, inside, tops = projects(), {}, {}
    for n in ps:
        for i, y in enumerate(episodes(n), 1):
            if y["project"] in ps:
                inside[y["project"]] = n, [("season", y.get("season"))], i, "Episode"
    for n, d in ps.items():
        top = next((str(d[k]) for k in place.TOPS if d.get(k)), "")
        if n not in inside and top and top != n:
            w = next((w for w in ("episode", "chapter", "issue", "track", "part") if d.get(w)), "")
            inside[n] = top if top in ps else "@" + slug(top), [(k, d.get(k)) for k in ("season", "volume", "week")], d.get(w) or 0, w.capitalize()
            if top not in ps:
                tops.setdefault("@" + slug(top), top)
    def node(k, label, name, level=0):
        mine = [(c, ws, i, w) for c, (p, ws, i, w) in inside.items() if p == k]
        ways = levels([[(slug(f"{a} {v}"), f"{a} {v}" if re.fullmatch(r"\d+", str(v)) else str(v)) for a, v in ws if v not in (None, "")] for _, ws, _, _ in mine])
        kids, by = [], {}
        for (c, _, i, w), way in sorted(zip(mine, ways), key=lambda x: ([y[0] for y in x[1]], x[0][2] if isinstance(x[0][2], (int, float)) else 0, x[0][0])):
            at, key = kids, k if k.startswith("@") else "@" + k
            for a, l in way:
                key += "." + a
                if key not in by:
                    by[key] = {"key": key, "label": l[:1].upper() + l[1:], "name": "", "kids": []}
                    at.append(by[key])
                at = by[key]["kids"]
            t = sure(place.title, ps[c].get("word") or c, ps[c], c) or ""
            l = " - ".join(x for x in (f"{w} {i}" if w and i else "", str(t)) if x) or c
            at.append(node(c, l, c, level + 1) if level < 3 else {"key": c, "label": l, "name": c, "kids": []})
        return {"key": k, "label": label, "name": name, "kids": kids}
    return [node(n, ps[n]["say"], n) for n in ps if n not in inside or inside[n][0] == n] + [node(k, l, "") for k, l in tops.items()]


def library_things():
    out = []
    for x in library():
        k = PLURAL.get(x["kind"], x["kind"])
        fs = [f for v, f in sorted(x["files"].items(), key=lambda y: VIEWS.index(y[0]) if y[0] in VIEWS else 9)]
        out.append({"id": x["name"], "part": k, "way": [], "what": "asset", "name": x["name"], "files": fs, "kinds": {f: "voice" if f.lower().endswith(AUDIO) else "picture" for f in fs}, "marks": {}, "main": next(iter(fs), ""), "state": "good" if x["current"] else "open", "say": f"locked v{x['current']}" if x["current"] else "draft", "why": x["test"] or ("locked " + x["on"] + (f", passed by {x['by']}" if x["by"] else "") if x["current"] else "not locked yet"),
                    "at": 0, "project": "", "busy": None, "text": x["text"], "info": "", "views": fs, "kind": x["kind"], "asset": x["id"], "use": [p for p, _, _ in x["use"]]})
    at = list(PARTS)
    return sorted(out, key=lambda x: (at.index(x["part"]) if x["part"] in at else 99, x["name"]))


def view(t, k="", v=""):
    """The thing as the filters show it, None when it does not fit. k: a kind of work, "" = all but finishing."""
    fs = [f for f in t["files"] if (t["kinds"].get(f, "finish") == k if k else t["kinds"].get(f, "finish") != "finish")]
    if t["files"] and not fs and (k or t["what"] not in ("page", "cut", "production") and t["part"] != "release") or k and not fs:
        return None
    if t["main"] and k and t["main"] not in fs:   # the same thing, by its newest file of this kind
        s = t["marks"].get(fs[0], t["state"])
        t = {**t, "main": fs[0], "state": s, "why": reasons().get(fs[0], "") if s == "refused" else "", "say": ""}
    return {**t, "shown": fs or t["files"]} if v in ("", t["state"]) else None


key_of = lambda t: [t["part"], *(a for a, _ in t["way"]), *([] if t["what"] == "page" else [t["id"]])]


def as_thing(n, label=""):
    """A production as one card: in a series, an album, a pack."""
    d = projects()[n]
    done, all_, what, _, _ = progress(d)
    f = poster(n)
    point = next((str(y.get("point") or "") for x in projects() for y in episodes(x) if y["project"] == n), "")
    return {"id": n, "part": "episodes", "way": [], "what": "production", "name": label or d["say"], "files": [f] if f else [], "kinds": {f: "cut"} if f else {}, "marks": {}, "main": f, "state": "good" if all_ and done == all_ else "open", "say": f"{done or 0} of {all_ or 0} {what}", "why": "", "at": 0, "project": n, "busy": None, "text": point or str(d["idea"]), "info": str(d["stage"]), "use": [], "go": n}


def stack(k, xs=None):
    """The entry of stacks() with this key, None without one."""
    for x in stacks() if xs is None else xs:
        if x["key"] == k or (x := stack(k, x["kids"])):
            return x
    return None


def under(x):
    """The productions of a stack, with their names in it."""
    return [y for k in x["kids"] for y in ([(k["name"], k["label"])] if k["name"] else under(k))]


def shelf_view(node="", k="", v="", all_=None):
    """What stands on the right for a node "production/part/.../thing": {things, kinds, states, names [(node, label)], one: the thing itself or None}. A node that is gone: the thing of that name, else the production."""
    p, *rest = [x for x in node.split("/") if x] or [""]
    all_ = shelves(p) if all_ is None else all_
    x = stack(p) if p not in ("", "library") else None
    ts = library_things() if p == "library" else [as_thing(*y) for y in under(x)] + all_.get(p, []) if x else all_.get(p, [])
    hit = [t for t in ts if key_of(t)[:len(rest)] == rest]
    if rest and not hit:
        hit = [t for t in ts if t["id"] == rest[-1]][:1]
        rest = key_of(hit[0]) if hit else []
        hit = hit or ts
    one = next((t for t in hit if rest and key_of(t) == rest), None)
    names = [(p, "Library" if p == "library" else x["label"] if x else p)]
    for i, a in enumerate(rest):
        names.append(("/".join([p, *rest[:i + 1]]), PARTS.get(a, a) if i == 0 else dict(hit[0]["way"]).get(a, hit[0]["name"])))
    if not rest:
        hit = [t for t in hit if t["part"] != "other"]
    if not one:
        hit = [t for t in hit if t["what"] != "panel"]   # a page stands for its panels until it is opened
    see = lambda k_, v_: [x for t in hit if t is not one or len(hit) == 1 for x in [view(t, k_, v_)] if x]
    kinds, states = Counter(), Counter(x["state"] for x in see(k, ""))
    for t in hit:
        for a in set(t["kinds"].values()):
            kinds[a] += bool(view(t, a, v))
    return {"things": see(k, v), "kinds": kinds, "states": states, "names": names, "one": one, "node": "/".join([p, *rest]), "other": 0 if rest else sum(t["part"] == "other" for t in ts)}


def find(node):
    p, *rest = [x for x in node.split("/") if x] or [""]
    if rest == [] and p in projects():
        return as_thing(p)
    return next((t for t in (library_things() if p == "library" else shelf(p) if p in projects() else []) if key_of(t) == rest), None)


# ---- grades: how good each piece is beside a real work, by grade.py
STEPS = {"script": "Script", "character": "Characters", "voice": "Voices", "place": "Places", "prop": "Props", "music": "Music", "name": "Page sketches", "order": "Orders", "radio": "Voices of a scene", "pilot": "First shot", "still": "Stills", "take": "Takes", "panel": "Panels", "page": "Pages", "scene": "Scenes", "work": "Whole work"}
stem = lambda f: re.sub(r"\.[a-z0-9]{2,4}$", "", re.split(r"[/:\\]", str(f))[-1].lower())


def grade_table(n):
    """[(kind, item, grade, why, beside, by, t, void)], the newest of each item; n "" = the library. The one place that asks grade.py."""
    own, lib_ = str(PROJECTS / n / "grades.jsonl"), str(LIB / "grades.jsonl")
    if not stamp(own) and not stamp(lib_):
        return []
    def work():
        if n:
            rs = grade.table(n)
        else:
            rs = [(r["kind"], r["item"], r["grade"], r["why"], r["beside"], r["by"], r["t"], r["of"] != grade.now("", r["item"])) for r in {r["item"]: r for r in rows(lib_)}.values()]
        return [(k, i, g, str(w or ""), re.split(r"[/\\]", str(b or ""))[-1], called(y), t, v) for k, i, g, w, b, y, t, v in rs if g in ("A", "B", "C", "D")]
    return once(("grades", n), (stamp(own), stamp(lib_), hash(frozenset(tree(PROJECTS / n, 20).items())) if n else 0, int(NOW() // 60)), lambda: sure(work) or [])


def grades_of(t):
    """The rows for one card, the step that counts most first; None when nobody grades such a thing by itself."""
    n, rs = t["project"], grade_table(t["project"])
    one = "voice" if t["what"] == "voice" else {v: k for k, v in PLURAL.items()}.get(t["part"], t["part"])
    ks = {"page": ("page", "name"), "asset": (one,), "voice": (one,), "production": ("work", "script"), "cut": ("work",)}.get(t["what"])
    names = {stem(t["id"]), stem(t["name"])}
    if t["what"] in ("shot", "panel"):
        names |= {stem(f) for f in t["files"]}
        return sorted((r for r in rs if r[0] in ("take", "still", "panel") and stem(r[1]) in names or r[0] == "pilot" and pilot(n) in t["files"]), key=lambda r: ("pilot", "take", "still", "panel").index(r[0])) or None
    return None if ks is None else sorted((r for r in rs if r[0] in ks and (stem(r[1]) in names or t["what"] == "production")), key=lambda r: ks.index(r[0]))


def pilot(n):
    r = next((r for r in reversed(rows(str(PROJECTS / n / "grades.jsonl"))) if r.get("item") == "pilot"), {})
    return f"{base_of(n)}{r['file']}" if isinstance(r.get("file"), str) else None


def can():
    """What the crew can make, from place.py: [(kind, what it is, its length, its finer types, [(step, what, who)])], the finer types after their kinds with no types of their own."""
    of = lambda t: next((k for k in place.KINDS if k not in place.TYPES and k == place.TYPES[t][0]), "")
    name = lambda s: s.replace("_", " ")
    return [(k.replace("-", " "), v["say"], place.TYPES[k][2] if k in place.TYPES else "", None if k in place.TYPES else [t.replace("-", " ") for t in place.TYPES if of(t) == k], [(name(s), *place.STEPS[s][:2]) for s in v["steps"]]) for k, v in place.KINDS.items()]


def grade_map(node, all_):
    """The heat rows of a production, a series or a volume: [(node, name, {step: [(item, row or None, node of its thing)]})]. Nothing for a work without any grade."""
    p, *rest = node.split("/")
    x, out = stack(p), []
    for n, label in ([(p, "All episodes")] if p in all_ else []) + under(x) if x and x["kids"] else [(p, p)] if p in all_ else []:
        rs = {r[1]: r for r in grade_table(n)}
        if not rs:
            continue
        at, vol = {}, {}
        for t in all_[n]:
            k = {"voice": "voice", "page": "page"}.get(t["what"]) or {v: k for k, v in PLURAL.items()}.get(t["part"])
            at.setdefault((k, stem(t["id"])), "/".join([n, *key_of(t)]))
            if t["what"] == "page":
                vol[stem(t["id"])] = next(((f"{n}/{t['part']}/{a}", b) for a, b in t["way"] if b.startswith("Volume")), None)
        lines = {}
        for i in dict.fromkeys([*(once(("grade items", n), int(NOW() // 60), lambda: sure(grade.items, n)) or []), *rs]):
            k = grade.kind(i)
            lines.setdefault(vol.get(stem(i)) if k in ("page", "name") else None, {}).setdefault(k, []).append((i if ":" not in i and "/" not in i else re.split("[/:]", i, maxsplit=1)[1], rs.get(i), at.get(("page" if k == "name" else k, stem(i)), n)))
        for v, row in lines.items():
            if not rest or v and v[0] == node:
                out.append((v[0] if v else n, v[1] if v else label, {k: row[k] for k in [*STEPS, *row] if k in row}))
    return out


def pieces(n, all_):
    """What a production is made of, step by step: [(step, [(thing, its tries, its grade or None)])]. Helper files and the pack stay out."""
    out = {}
    for t in all_.get(n, []):
        if t["what"] not in ("asset", "voice", "shot", "panel", "page", "cut") or t["part"] in ("release", "other"):
            continue
        k = {"panel": "Panels", "shot": "Shots"}.get(t["what"]) or PARTS.get(t["part"], t["part"])
        tries = t.get("tries") or sum(x != "finish" and not f.lower().endswith(BOOKS) for f, x in t["kinds"].items())
        out.setdefault(k, []).append((t, tries, next(iter(grades_of(t) or ()), None)))
    return list(out.items())


# ---- work: the newest files, one file
def work(k="", p="", v="", n=60):
    """The newest things made, one tile for each file; k: kind, p: production, v: good, refused or open. {items, counts, more}."""
    seen, all_, picks = set(), [], {}
    for j in reversed(log()):
        for f in j["files"][:4] if j["ok"] else []:
            if f in seen or not f.startswith("projects/") or not f.lower().endswith(PICS + CLIPS + AUDIO):
                continue
            seen.add(f)
            q = f.split("/", 2)
            if len(q) < 3 or q[2] not in tree(PROJECTS / q[1], 20):
                continue
            all_.append({"file": f, "kind": j["kind"], "project": q[1], "at": j["t"], "s": j["s"], "job": j})
    for d in projects():
        for f, (_, t) in tree(PROJECTS / d, 20).items():
            if re.fullmatch(r"out/[^/]*-v\d+\.mp4", f):
                all_.append({"file": f"projects/{d}/{f}", "kind": "cut", "project": d, "at": t, "s": None, "job": None})
    for x in all_:
        if x["project"] not in picks:
            picks[x["project"]] = chosen(x["project"])
        x["state"], x["why"] = cut_state(x["file"]) if x["kind"] == "cut" else judged(x["file"], picks[x["project"]])
    hit = lambda x, a, b, c: (x["kind"] == a if a else x["kind"] != "finish") and b in ("", x["project"]) and c in ("", x["state"])
    all_.sort(key=lambda x: -x["at"])
    items = [x for x in all_ if hit(x, k, p, v)]
    return {"items": items[:n], "all": len(items), "kinds": Counter(x["kind"] for x in all_ if hit(x, x["kind"], p, v)), "projects": Counter(x["project"] for x in all_ if hit(x, k, "", v)), "states": Counter(x["state"] for x in all_ if hit(x, k, p, ""))}


def cut_state(f):
    v = kept(str(ROOT / (f + ".verdict.json")))
    if not isinstance(v, dict) or "pass" not in v:
        return "open", "nobody judged this cut as a whole, or no record of it"
    return ("good", f"passed by {called(v.get('by'))}") if v["pass"] else ("refused", "; ".join(map(str, v.get("why") or [])))


def item(f):
    """All that is known about one file, and its earlier takes."""
    p = owner(f)[0]
    j, name, suf = makers().get(f), f.rsplit("/", 1)[1].rsplit(".", 1)[0], os.path.splitext(f)[1].lower()
    s = stamp(ROOT / f)
    if not s:
        return None
    is_cut = bool(re.fullmatch(r"out/[^/]*\.mp4", owner(f)[1]))
    state, why = cut_state(f) if is_cut and not j else judged(f, chosen(p) if f.startswith("projects/") else ())
    m, folder, old = VERSION.fullmatch(name), f.rsplit("/", 1)[0], []
    if m and f.startswith("projects/"):
        for g in tree(PROJECTS / p):
            g = f"{base_of(p)}{g}"
            if g.rsplit("/", 1)[0] == folder and g.lower().endswith(suf) and (k := VERSION.fullmatch(g.rsplit("/", 1)[1].rsplit(".", 1)[0])) and k[1] == m[1]:
                old.append((int(k[2]), g, *(cut_state(g) if is_cut else judged(g, chosen(p)))))
    r = j["raw"] if j else {}
    return {"file": f, "project": p if f.startswith("projects/") else "", "bytes": s[0], "at": s[1] / 1e9, "state": state, "why": why, "job": j, "prompt": str(r.get("prompt") or ""), "seed": r.get("seed"), "settings": r.get("settings") or {}, "takes": sorted(old)}


# ---- machine: disk and the hours grid
def disk(rs=None):
    """(GB free, hours until full or None, hours the record covers): only when it shrank over at least three hours."""
    free = care.free()
    rs = [r for r in (rows("machine.jsonl") if rs is None else rs) if NOW() - num(r.get("t")) < DAY and num(r.get("disk")) > 0]
    if len(rs) < 2 or (h := (rs[-1]["t"] - rs[0]["t"]) / HOUR) < 3:
        return free, None, h if len(rs) > 1 else 0
    lost = (rs[0]["disk"] - rs[-1]["disk"]) / h
    return free, free / lost if lost > 0.05 else None, h


def grid(span="day"):
    """{measure: {kind: [one figure for each bucket]}}, with the rows "all" and "idle" in minutes."""
    es, js = edges(span), log()
    n = len(es) - 1
    js = [j for j in js if j["t"] > es[0] and j["t"] - j["s"] < es[-1]]
    out = {"edges": es, "minutes": {}, "made": {}, "vram": {}, "failed": {}}
    for k in KINDS:
        mine = [j for j in js if j["kind"] == k]
        out["minutes"][k] = [s / 60 for s in spread(spans(mine), es)]
        inside = [[j for j in mine if es[i] <= j["t"] < es[i + 1]] for i in range(n)]
        out["made"][k] = [sum(j["ok"] for j in x) for x in inside]
        out["vram"][k] = [max((j["mb"] for j in x), default=0) / 1024 for x in inside]
        out["failed"][k] = [sum(not j["ok"] for j in x) for x in inside]
    out["minutes"]["all"] = [s / 60 for s in spread(union(spans(js)), es)]   # jobs side by side count once
    out["minutes"]["idle"] = [s / 60 for s in spread(idle(), es)]
    return out


def machine():
    js, day = log(), edges("week")[-2]
    today = [j for j in js if j["t"] >= day]
    busy = sum(spread(union(spans(js)), [day, NOW()]))
    free, full, known = disk()
    q = Counter(j["state"] for j in queue())
    return {"live": LIVE, "free": free, "total": shutil.disk_usage(ROOT).total / 1e9, "full": full, "known": known, "jobs": len(today), "failed": sum(not j["ok"] for j in today), "busy": busy, "since": NOW() - day, "waiting": q["waiting"], "running": q["running"], "warn": conf.get("disk.warn"), "stop": care.STOP, "power": render.power()}


def ranges():
    """[{name, a, b, s {kind: seconds}, busy, made, film, good, refused, lost, failed, idle}] for today, yesterday, 7 days, 30 days, all."""
    es, t, js, v, idl = edges("week"), NOW(), log(), verdicts(), idle()
    out = []
    for name, a, b in (("Today", es[-2], t), ("Yesterday", es[-3], es[-2]), ("7 days", t - 7 * DAY, t), ("30 days", t - 30 * DAY, t), ("All", js[0]["t"] - js[0]["s"] if js else t, t)):
        here, ended = [j for j in js if j["t"] > a and j["t"] - j["s"] < b], [j for j in js if a <= j["t"] < b]
        no = [j for j in ended if v.get(j["id"]) is False]
        made = [j for j in ended if j["ok"] and j["kind"] != "finish"]
        out.append({"name": name, "a": a, "b": b, "s": {k: sum(spread(spans([j for j in here if j["kind"] == k]), [a, b])) for k in KINDS}, "busy": spread(union(spans(here)), [a, b])[0], "made": len(made), "film": sum(film_seconds(j) or 0 for j in made if j["kind"] == "clip"),
                    "good": sum(v.get(j["id"]) is True for j in ended), "refused": len(no), "lost": sum(j["s"] for j in no), "failed": sum(not j["ok"] for j in ended), "idle": spread(idl, [a, b])[0]})
    return out


def memory():
    """{gpu, ram, disk: ([(name, GB, what it is)], GB in all) or None}: what holds the memory now, the last part is free."""
    g, r, d, c = LIVE.get("gpu") or {}, LIVE.get("ram"), LIVE.get("disk"), LIVE.get("comfy") or {}
    out = {"gpu": None, "ram": None, "disk": None}
    if g.get("used") is not None and g.get("total"):
        used, total = g["used"] / 1024, g["total"] / 1024
        held, spare = (min(x, used) for x in (c.get("vram") if c.get("up") else None) or (0, 0))
        xs = [("Models, other programs", used - held, "The card does not tell which program holds how much. While a job runs nearly all of it is the model")]
        xs += [("Working memory", held - min(spare, held), "What ComfyUI calculates with now"), ("Kept ready", min(spare, held), "ComfyUI holds it for the next step")] if held else []
        out["gpu"] = xs + [("Free", total - used, "")], total
    if r:
        me = comfy_gb(r[0])
        out["ram"] = ([("ComfyUI", me, "Its own memory with the models it keeps locked for the graphics card. Counted: what it asked for, at most what is in use without the other programs and Windows")] if me else []) + [("Other programs", r[0] - me, "Windows, browser, Claude Code and all others: all that is in use and not of ComfyUI"), ("Free", r[1] - r[0], "")], r[1]
    if d:
        u = shutil.disk_usage(ROOT)
        out["disk"] = [(n, x / 1e9, t) for n, x, t in d] + [("Other files", max(0, u.used - sum(x for _, x, _ in d)) / 1e9, "Everything on this disk that is not of the kit"), ("Free", u.free / 1e9, "")], u.total / 1e9
    return out


def folders():
    """[(name, bytes, what it is)] of the kit's folders. Slow: dash.py asks now and then."""
    def deep(d):
        n = 0
        for a, _, fs in os.walk(d):
            for f in fs:
                try:
                    n += os.lstat(os.path.join(a, f)).st_size
                except OSError:
                    pass
        return n
    c = ROOT / ".comfyui"
    return [("Models", deep(c / "models"), "The weights of all models"), ("Productions", deep(PROJECTS), "projects/ with every take"), ("Library", deep(LIB), "Characters, places, voices"),
            ("Trials, leftovers", sum(deep(d) for d in (c / "output", c / "temp", c / "input", ROOT / ".claude" / ".runtime")), "The kit's temporary folder and those of ComfyUI")]


def processes():
    """{pid: (working set, private part of it, private bytes)} in GB, from one question to Windows that needs no rights; {} elsewhere."""
    if os.name != "nt":
        return {}
    n, out, at = ctypes.c_ulong(1 << 20), {}, 0
    while True:
        b = ctypes.create_string_buffer(n.value + (1 << 16))
        r = ctypes.windll.ntdll.NtQuerySystemInformation(5, b, len(b), ctypes.byref(n)) & 0xFFFFFFFF
        if r != 0xC0000004:   # the list outgrew the room
            break
    while not r:   # SYSTEM_PROCESS_INFORMATION, 64 bit: next at 0, private working set 8, pid 80, working set 144, private bytes 200
        q = lambda o: int.from_bytes(b[at + o:at + o + 8], "little")
        out[q(80)] = q(144) / 2**30, q(8) / 2**30, q(200) / 2**30
        if not (step := int.from_bytes(b[at:at + 4], "little")):
            break
        at += step
    return out


def kernel_gb():
    """GB that Windows itself keeps locked."""
    m = (ctypes.c_size_t * 14)()   # PERFORMANCE_INFORMATION: 9 is the locked part in pages, 10 the size of a page
    m[0] = ctypes.sizeof(m)
    return m[9] * m[10] / 2**30 if ctypes.windll.kernel32.K32GetPerformanceInfo(m, ctypes.sizeof(m)) else 0


def comfy_gb(used):
    """GB of memory that the running ComfyUI holds, 0 when it does not run. Its models lie in locked memory, which the working set does not show:
    so its private bytes count, at most what is in use and belongs neither to another program nor to Windows."""
    try:
        pid, born = ((STATE / "engine.pid").read_text().split() + ["0"])[:2]
        ps = processes() if str(render.born(pid)) == born else {}
        if not (me := ps.pop(int(pid), None)):
            return 0
        return min(used, max(me[0], min(me[2], used - kernel_gb() - sum(x[1] for x in ps.values()))))
    except (OSError, ValueError, AttributeError):
        return 0


def lines(key, n=144):
    """The last 24 hours of one figure of the machine, n means; None where the page did not run."""
    t0, b = NOW() - DAY, [[] for _ in range(n)]
    for r in rows("machine.jsonl"):
        if isinstance(r.get(key), (int, float)) and 0 <= (i := int((num(r.get("t")) - t0) * n // DAY)) < n:
            b[i].append(r[key])
    return [sum(x) / len(x) if x else None for x in b]


# ---- speed: time of each kind, first try, refusals
def film_seconds(j):
    """Seconds of film in a clip job: its size ends with the number of frames, 24 a second."""
    m = re.fullmatch(r"\d+x\d+x(\d+)", j["size"]) if j["tag"].startswith("video.") else None
    return int(m[1]) / 24 if m else None


SIZES = (("small", 0.55, "under 0.55 million picture points, like 864x480"), ("middle", 1.2, "up to 1.2 million, like 1344x768"), ("large", 2.2, "up to 2.2 million, like 1888x1056"), ("very large", 1e9, "more than 2.2 million"))


def by_col(by="size", all_=False):
    """({kind of work: {size or day: [jobs]}}, the days): the cells of the time table."""
    es, g = edges("week"), {}
    names = [time.strftime("%a %d", time.localtime(t)) for t in es[:-1]]
    for j in log():
        m = re.match(r"(\d+)x(\d+)", j["size"])
        big = int(m[1]) * int(m[2]) / 1e6 if m else None
        col = next((names[i] for i in range(7) if es[i] <= j["t"] < es[i + 1]), None) if by == "day" else next(n for n, top, _ in SIZES if big < top) if big else "no picture"
        if col and (all_ or j["kind"] != "finish"):
            g.setdefault(j["tag"], {}).setdefault(col, []).append(j)
    return g, names


pace = lambda j: j["s"] / f if (f := film_seconds(j)) else j["s"]   # seconds for one second of film, or for one piece


def speed(by="size", all_=False):
    """How long one second of film, one picture, one line or one sound takes: {rows: [{tag, unit, cells}], cols}."""
    led = kept(str(STATE / "limits.json"))
    led, (g, names) = led if isinstance(led, dict) else {}, by_col(by, all_)
    def one(tag, js):
        good = [pace(j) for j in js if j["ok"]]
        mid = statistics.median(good) if good else None
        slow = learn.quantile(good, 0.9) if len(good) >= 10 else None
        ls = {j["size"]: num(l.get("value")) for j in js if isinstance(l := led.get(f"{tag}|{j['size']}"), dict)}
        return {"usual": mid, "slow": slow, "hang": bool(slow and mid and slow > 2.5 * mid), "jobs": len(js), "failed": sum(not j["ok"] for j in js), "vram": max(j["mb"] for j in js) / 1024, "total": sum(j["s"] for j in js), "limits": ls, "sizes": Counter(j["size"] for j in js if j["size"]).most_common(3)}
    out = [{"tag": t, "kind": kind(t), "unit": "for 1 s of film" if t.startswith("video.") and any(film_seconds(j) for x in c.values() for j in x) else "each", "cells": {k: one(t, x) for k, x in c.items()}, "total": sum(j["s"] for x in c.values() for j in x)} for t, c in g.items()]
    order = names if by == "day" else [n for n, _, _ in SIZES] + ["no picture"]
    return {"rows": sorted(out, key=lambda r: -r["total"]), "cols": [c for c in order if any(c in r["cells"] for r in out)]}


WHY = (("Hands, faces or bodies not as asked", r"finger|hand\b|hands|thumb|\barm|limb|\bleg|eye|eyebrow|lips|mouth|face"), ("Person, clothes or thing not as approved", r"raincoat|trouser|cloth|hair|kurta|sleeve|same (person|one)|picture has|asset"),
       ("Letters, marks or a frame where none belong", r"letter|writing|\bmark|stamp|\bframe|logo|\btext\b"), ("Wrong number of things", r"\b(one|two|three|four|five|many|several|extra|second)\b"), ("Movement or timing not as asked", r"@|before|after|still (falls?|there)|stop|start"), ("Light or colour", r"light|dark|colou?r|grey|white|warm"))


def why_of(q, a):
    """The heading a refusal belongs to, by the words of its answer."""
    return next((w for w, pat in WHY if re.search(pat, re.sub(r"^no @? ?[\d.]*", "", a) or q, re.I)), "Something else")


def quality():
    v, js = verdicts(), log()
    bad = [j for j in js if v.get(j["id"]) is False]
    why, where = {}, {}
    for t, name, qa, f in refused():
        for q, a in qa:
            s = why_of(q, a)
            why.setdefault(s, []).append((t, name, q, a))
            where.setdefault(owner(f)[0], {}).setdefault(s, []).append((t, name, q, a))
    first = [{"project": p, "kind": k, "share": share(list(q.values())), "jobs": sum(x[2] for x in q.values())} for (p, k), q in tried().items()]
    import tune   # late: only here
    best = [(tag, t) for tag in sorted({j["tag"] for j in js if j["id"] in v}) if (t := tune.table(tag))] if js else []
    lost = {}
    for j in bad:
        lost[j["kind"]] = lost.get(j["kind"], 0) + j["s"]
    return {"why": sorted(why.items(), key=lambda x: (x[0] == "Something else", -len(x[1]))), "first": sorted(first, key=lambda x: -x["jobs"]), "where": where, "lost": lost, "all": sum(j["s"] for j in js if j["kind"] != "finish"), "best": best, "enough": tune.ENOUGH, "tune": conf.get("learn.tune"), "bench": bench(), "misses": misses()}


def bench():
    """[(job, seconds before, seconds after, likeness or None, words)] of tune.py bench show, [] without a bench."""
    import tune   # late: only here
    d = Path(tune.WORK) / "kit" / "bench"
    if not d.is_dir():
        return []
    ls = once("bench", (tuple(sorted((x.name, x.stat().st_mtime) for x in d.iterdir())), stamp(STATE / "jobs.jsonl")), lambda: (sure(tune.benches) or "").splitlines()[1:])
    out = []
    for l in ls:
        n, _, t = l.partition(": ")
        s, k = [float(x) for x in re.findall(r"(\d+) s,", t)], re.search(r"likeness ([\d.]+)", t)
        out.append((n, s[0] if s else None, s[1] if len(s) > 1 else None, float(k[1]) if k else None, t))
    return out


def misses():
    """Faults the machine check did not see, kept as examples: [(what, second, day)]."""
    return [(str(x.get("what", "")), num(x.get("at")), str(x.get("on", ""))) for f in sorted((STATE / "misses").glob("*.json")) if isinstance(x := kept(str(f)), dict)]


# ---- library: characters, places, voices
def library():
    ps = projects()
    use = {}
    for p, d in ps.items():
        for i, n in (d["assets"] or {}).items() if isinstance(d["assets"], dict) else []:
            use.setdefault(i, []).append((p, n, [s["id"] for s in shots(p) if i in (s.get("assets") or [])]))
    out = []
    for f in sorted(LIB.glob("*/*/asset.json")):
        e = kept(str(f))
        if not isinstance(e, dict):
            continue
        i, cur = str(e.get("id") or f"{f.parent.parent.name[:-1]}/{f.parent.name}"), int(num(e.get("current")))
        where = f.parent / (f"v{cur:03d}" if cur else "draft")
        x = kept(str(where / "data.json"))
        x = x if isinstance(x, dict) else {}
        fs = {r: rel(where / n) for r, n in (x.get("files") or {}).items() if isinstance(n, str) and (where / n).is_file()}
        v = (e.get("versions") or {}).get(str(cur)) or {}
        out.append({"id": i, "kind": i.split("/")[0], "name": i.split("/")[-1], "current": cur, "draft": (f.parent / "draft").exists(), "text": str(x.get("text") or ""), "files": fs, "use": use.get(i, []), "test": str(v.get("test") or v.get("unconfirmed") or ""), "by": str(called(v.get("passed_by")) or ("the owner" if v.get("owner_said") else "")), "on": str(v.get("on") or x.get("made") or ""), "rights": x.get("rights") or {}, "made_by": x.get("made_by") or {}})
    return out


# ---- crew: agents, tokens, lessons
USAGE = re.compile(rb'"id":"(msg_\w+)".*?"usage":\{(.*?)"output_tokens":(\d+)')


def count_tokens(files, book, now=None):
    """Adds what is new in Claude Code's own logs to book {log: {to, role, last, hours: {hour: [new text read, stored text read again, written]}}}. Only numbers and times are taken, no text."""
    now = now or NOW()
    for f, role in files:
        k, s = str(f), stamp(f)
        b = book.get(k)
        if not s or b and b["to"] >= s[0]:
            continue
        b = book[k] = b or {"to": 0, "role": role, "last": "", "hours": {}}
        with open(f, "rb") as h:
            h.seek(b["to"])
            for l in h:
                if not l.endswith(b"\n"):
                    break
                b["to"] += len(l)
                if b'"type":"assistant"' not in l or not (m := USAGE.search(l)):
                    continue
                i, t = m[1].decode(), re.search(rb'"timestamp":"([\d:T.-]+)Z"', l)
                if i == b["last"] or not t:   # one answer is written in several rows
                    continue
                b["last"] = i
                n = lambda key: int(x[1]) if (x := re.search(rb'"' + key + rb'":(\d+)', m[2])) else 0
                hour = str(int(datetime.fromisoformat(t[1].decode() + "+00:00").timestamp() // HOUR))
                c = b["hours"].setdefault(hour, [0, 0, 0])
                for a, x in enumerate((n(b"input_tokens") + n(b"cache_creation_input_tokens"), n(b"cache_read_input_tokens"), int(m[3]))):
                    c[a] += x
        b["hours"] = {h: c for h, c in b["hours"].items() if int(h) * HOUR > now - 8 * DAY}
    return book


def tokens(book):
    """[(role, [written tokens by hour, 24], [new, again, written] in 24 h)], most first."""
    h0, g = int(NOW() // HOUR) - 23, {}
    for b in book.values():
        for h, c in b["hours"].items():
            if 0 <= (i := int(h) - h0) < 24:
                r = g.setdefault(called(b["role"]), ([0] * 24, [0, 0, 0]))
                r[0][i] += c[2]
                for a in range(3):
                    r[1][a] += c[a]
    return sorted(((k, *x) for k, x in g.items()), key=lambda r: -r[2][2])


BOOK = {}


_minds, _mind_lock = {}, threading.Lock()


def mind(f):
    """What an agent's log says of its thinking and doing: {"thoughts": the last five [(t, text)], "said": its last commands and words, "task"}. Only the new end is read; results of tools are never touched."""
    s = stamp(f)
    with _mind_lock:
        m = _minds.get(str(f))
        if not s or m and m["s"] == s:
            return m
        if not m or s[0] < m["to"]:
            m = {"to": max(0, s[0] - 600000), "thoughts": [], "said": []}
        with open(f, "rb") as h:
            h.seek(m["to"])
            new = h.read()
        cut = new.rfind(b"\n") + 1
        for l in new[:cut].splitlines():
            if b'"assistant"' not in l:
                continue
            try:
                r = json.loads(l)
                bs = r["message"]["content"] if r.get("type") == "assistant" else ()
            except (ValueError, KeyError, TypeError, AttributeError):   # the first line may be cut
                continue
            for b in bs if isinstance(bs, list) else ():
                if not isinstance(b, dict):
                    continue
                if b.get("type") == "thinking" and (x := str(b.get("thinking") or "").strip()):
                    t = str(r.get("timestamp") or "")
                    m["thoughts"].append((ts(t.replace("Z", "+00:00")) or s[1] / 1e9, x))
                elif b.get("type") == "tool_use" and isinstance(b.get("input"), dict):
                    m["said"].append(" ".join(v for v in b["input"].values() if isinstance(v, str))[:6000])
                elif b.get("type") == "text":
                    m["said"].append(str(b.get("text") or "")[:6000])
        m = _minds[str(f)] = {"s": s, "to": m["to"] + cut, "thoughts": m["thoughts"][-5:], "said": m["said"][-12:]}
        return m


def minds():
    """{(role, task): mind of its newest log} for the agents that are shown as living."""
    want = {(r[0], r[1]) for r in LIVE.get("agents") or [] if r[2] in ("working", "stopped")}
    if not want:
        return {}
    def logs():
        out = {}
        for f in studio.agents(None, 12):   # the newest first
            m = kept(str(f.with_name(f.stem + ".meta.json"))) or {}
            out.setdefault((called(m.get("agentType", "?")), m.get("description", "")), f)
        return out
    at = once("agent logs", (int(NOW() // 15), frozenset(want)), lambda: sure(logs) or {})
    return {k: m for k in want if k in at for m in [mind(at[k])] if m}


def making(task, said):
    """The shot, page or asset an agent works on, by the newest of its commands or words that names one; None when none does."""
    ps, texts = projects(), [*reversed(said), task]
    now = next((p for x in texts for p in sorted(ps, key=len, reverse=True) if re.search(rf"(?<![\w-]){re.escape(p)}(?![\w-])", x)), None)
    for x in texts:
        p = next((p for p in sorted(ps, key=len, reverse=True) if re.search(rf"(?<![\w-]){re.escape(p)}(?![\w-])", x)), now)
        if not p:
            return None
        ws = set(re.findall(r"[\w-]+", x)) | {re.sub(r"-v\d+$", "", w) for w in re.findall(r"[\w-]+", x)}
        pages_ = {m.zfill(3) for m in re.findall(r"\bpage (\d+)", x, re.I)}
        best = [t for t in shelf(p, None, 25) if t["what"] in ("shot", "panel", "page", "asset") and (t["id"] in ws and (t["what"] != "asset" or f"{t['part']}/{t['id']}" in x) and (t["what"] != "page" or t["id"] in pages_) or t["what"] == "page" and t["id"] in pages_)]
        if best:
            return min(best, key=lambda t: ("shot", "panel", "page", "asset").index(t["what"]))
    return None


def crew():
    sig = stamp(STATE / "signals.jsonl"), stamp(STATE / "issues.json")
    return {"agents": LIVE.get("agents"), "minds": {k: (m["thoughts"], sure(making, k[1], m["said"])) for k, m in (sure(minds) or {}).items()}, "tokens": tokens(dict(BOOK)) if BOOK else None, "mail": [{**r, "from": called(r.get("from")), "to": called(r.get("to"))} for r in rows("mail.jsonl") if isinstance(r.get("text"), str)][-30:][::-1],
            "issues": once("issues", sig, lambda: [(s, g["weight"], len(g["rows"]), g["about"], g["kind"], g["text"], (x or {}).get("what", "")) for s, g, x in learn.issues()[:12]]),
            "lessons": lessons()}


def lessons():
    xs = kept(str(STATE / "lessons.json"))
    xs = [x for x in xs if isinstance(x, dict) and not x.get("retired") and x.get("text")] if isinstance(xs, list) else []
    return sorted(({"id": x.get("id"), "about": x.get("about", ""), "text": x["text"], "owner": bool(x.get("owner")), "with": x.get("with") or [0, 0], "without": x.get("without") or [0, 0], "hits": x.get("hits", 1), "rule": bool(learn.proven(x))} for x in xs), key=lambda x: (not x["rule"], -x["hits"], -(x["id"] or 0)))


# ---- engine: models and programs
USES = {"sound effects": r"sfx\.|audio\.sfx", "text encoder": r"(image|video)\.(make|edit|inpaint|outpaint|extend)", "image": r"image\.(make|edit|inpaint|outpaint)", "masks": r"(image|video)\.mask", "video": r"video\.(make|extend|edit)", "video, fast": r"video\.(make|extend|edit)", "upscale": r"(image|video)\.upscale", "music": r"song\.",
        "karaoke, stems": r"audio\.stems", "voices": r"voice\.", "cutouts": r"image\.cutout", "speech to text": r"audio\.transcribe"}   # kind of work in models.json -> its jobs in the log


def commit(git):
    """The commit a repo stands at, read from its files; None when they do not say."""
    text = lambda p: Path(p).read_text("utf-8").strip()
    h = kept(str(git / "HEAD"), text) or ""
    if h.startswith("ref: "):
        h = kept(str(git / h[5:]), text) or next((l.split()[0] for l in (kept(str(git / "packed-refs"), text) or "").splitlines() if l.endswith(" " + h[5:])), "")
    return h if re.fullmatch(r"[0-9a-f]{40}", h) else None


def engine():
    es, models, js, base = edges("week"), kept(str(HERE / "models.json")), log(), ROOT / ".comfyui"
    out = []
    for m in models if isinstance(models, list) else []:
        fs = [f"{m['folder']}/{f}" for f in m["files"]] if "files" in m else [m.get("to", m["file"])]
        have = [s[0] for f in fs if (s := stamp(base / "models" / f))]
        part = sum(s[0] for f in fs if (s := stamp(base / "models" / (f + ".part"))))
        use = [j for j in js if re.match(USES[m["job"]], j["tag"])] if m["job"] in USES else None
        out.append({"name": m["repo"].split("/")[1] if "files" in m else fs[0].rsplit("/", 1)[1], "job": m["job"], "from": m.get("repo") or m.get("url", ""), "size": sum(have), "part": part, "here": len(have) == len(fs), "uses": None if use is None else len(use), "week": None if use is None else [sum(es[i] <= j["t"] < es[i + 1] for j in use) for i in range(7)], "last": use[-1]["t"] if use else None})
    stack, own = kept(str(HERE.parent / "setup" / "stack.json")) or {}, kept(str(STATE / "plugins.json"))
    own = own if isinstance(own, dict) else {}
    repos = []
    for n, r in (stack.get("repos") or {}).items():
        head = commit((base / n if n == "ComfyUI" else base / "custom_nodes" / n) / ".git")
        repos.append({"name": n, "pinned": r.get("commit", ""), "here": head, "patches": [p.name for p in sorted((HERE.parent / "setup" / "patches" / n).glob("*.patch"))]})
    return {"live": LIVE.get("comfy") or {}, "python": stack.get("python", ""), "repos": repos, "plugins": [(n, os.path.lexists(base / "custom_nodes" / f"kit-{n}")) for n in sorted(own)], "models": sorted(out, key=lambda m: -m["size"]), "edges": es, "since": js[0]["t"] if js else None}


# ---- settings: values and their log
def settings():
    g, log_ = {}, rows("settings.jsonl")
    for k, (area, d, allowed, what) in conf.ALL.items():
        g.setdefault(area, []).append({"key": k, "default": d, "value": conf.get(k), "allowed": allowed, "what": what, "log": [r for r in log_ if r.get("key") == k][-3:]})
    return g


# ---- flags: what needs somebody
def flags():
    """[{id, level, what, since, help, project, list}]: ACT needs the owner, CREW needs bossy, WATCH is good to know. list: what one flag stands for."""
    out, js, t = [], queue(), NOW()
    ps = productions()["rows"]
    rest = {p["name"] for p in ps if p["rest"]}
    def add(level, i, what, since=None, help_="", project="", list_=(), of=()):
        out.append({"id": i, "level": level, "what": what, "since": since, "help": help_, "project": project, "list": [*list_], "of": [*of] or [i]})
    for p in ps:
        for a in p["asks"]:
            add("ACT", f"ask-{p['name']}-{a.get('n')}", f"Question for you: {a.get('q', '')} {a.get('options', '')}".strip(), ts(a.get("at")) or None, f"Recommended: {a.get('recommend') or 'nothing'}. Tell bossy your answer", p["name"])
    for d in projects().values():
        for x in d["splits"]:
            if x.get("owner") and not x.get("end"):
                add("ACT", f"split-{d['name']}-{x.get('n')}", f"Two judges disagree and it is your choice: {x.get('q', '')}", None, "Tell bossy yes or no", d["name"])
    again = {target(j): j["id"] for j in js if j["state"] in ("done", "waiting", "running") and target(j)}
    no = {}
    for j in js:
        if j["state"] == "failed" and again.get(target(j), 0) < j["id"] and j["project"] not in rest:
            if Path(j["cmd"][0]).name == "look.py":   # the check worked, its answer is no: one flag for all of them
                no.setdefault(j["project"], []).append(j)
                continue
            add("CREW", f"job-{j['id']}", f"Job {j['id']} failed: {words_of(j)} {j['shot']}. {last_line(j['id'])}".replace(" .", "."), j["end"], f"Bossy runs render.py retry {j['id']}, or drops it", j["project"])
    for p, xs in no.items():
        rows_ = [f"{Path(x['cmd'][2]).name if len(x['cmd']) > 2 else x['id']}: {last_line(x['id'])} (job {x['id']})" for x in reversed(xs)]
        add("CREW", f"checks-{p}", f"{len(xs)} check{'s' * (len(xs) > 1)} said no: {rows_[0]}", max(x["end"] for x in xs), "Bossy has it made again, then render.py drop <job>", p, rows_ if len(xs) > 1 else (), [f"job-{x['id']}" for x in xs])
    n = now()
    wait, r = len(n["next"]), n["run"]
    lose = [j for j in js if j["state"] == "running" and isinstance(j.get("child"), dict) and not render.alive(j["child"])]
    if n["stop"] and (wait or r and not n["on"]):
        add("ACT" if not n["on"] else "WATCH", "stopped", f"{'You' if n['stop'] == 'owner' else 'The kit'} stopped the queue, {wait} jobs wait", (stamp(render.STOP) or (0, 0))[1] / 1e9 or None, "Press Start queue under NOW")
    elif not n["on"] and lose:
        add("ACT", "cut", f"A crash or restart cut job {lose[0]['id']} in the middle, {wait} more wait", num(lose[0].get("started")) or None, "Press Start queue under NOW: the cut job runs again")
    elif not n["on"] and wait and not n["charge"]:
        add("CREW", "worker", f"{wait} jobs wait and nobody works on them", max(j["end"] for j in js), "Bossy runs render.py start, or press Start queue under NOW")
    if n["held"]:
        add("WATCH", "held", f"Stopped by your word: {', '.join(x or 'everything' for x in n['held'])}", None, "Tell bossy to go on")
    if w := care.free() <= conf.get("disk.warn"):
        add("ACT", "disk", f"Only {care.free():.0f} GB free on the disk" + (", the queue starts nothing big" if care.free() < care.STOP else ""), None, "Ask bossy what may go (care.py disk)")
    c = LIVE.get("comfy") or {}
    if r and n["on"] and c and not c.get("up") and t - num(c.get("since"), t) > 60 and r["gone"] > 60:
        add("CREW", "engine", "ComfyUI does not answer while a job runs", c.get("since"), "Bossy runs engine.py stop, then engine.py start")
    if r and r["usual"] and r["gone"] > 2 * r["usual"] and r["gone"] > 60:
        hang = r["limit"] and r["gone"] > r["limit"]
        add("CREW" if hang else "WATCH", "slow", f"Job {r['id']} ({r['words']} {r['shot']}) runs {r['gone'] / 60:.0f} min, usual are {r['usual'] / 60:.1f}", r["started"], "It may hang, or another program uses the graphics card" , r["project"])
    if LIVE.get("code"):
        add("CREW", "code", f"New kit code cannot be read, this page still runs the old one: {LIVE['code']}", None, "Bossy repairs that file")
    if n["charge"]:
        add("ACT", "battery", f"The queue waits for the battery ({n['power'][0]}%)" if n["power"] else "The queue waits for the battery", (stamp(render.CHARGE) or (0, 0))[1] / 1e9 or None, "Plug in the laptop's own charger")
    elif w := weak_charger():
        add("ACT", "charger", f"The charger does not keep up: battery {w[0]:.0f} to {w[1]:.0f}% in {w[2]:.0f} min although plugged in", None, "Plug the laptop's own charger straight into the wall; Fn+Q for performance")
    return sorted(out, key=lambda f: (("ACT", "CREW", "WATCH").index(f["level"]), -(f["since"] or 0)))


def weak_charger(rs=None):
    """(from, to, minutes) when the battery went down on the charger, else None. A USB-C charger once kept the card at 45 of 140 W for a whole night."""
    rs = [r for r in (rows("machine.jsonl") if rs is None else rs) if NOW() - num(r.get("t")) < 2400 and r.get("bat") is not None]
    for i in range(len(rs) - 1, -1, -1):   # only since it was plugged in
        if not r_plug(rs[i]):
            rs = rs[i + 1:]
            break
    if len(rs) < 2 or rs[-1]["t"] - rs[0]["t"] < 600 or rs[0]["bat"] - rs[-1]["bat"] < 2:
        return None
    return rs[0]["bat"], rs[-1]["bat"], (rs[-1]["t"] - rs[0]["t"]) / 60


def r_plug(r):
    return bool(r.get("plug"))


def flag_news(levels=("CREW",)):
    """The flags of these levels that no session was told yet, one line each: for the hooks of bossy. Each is told once, and again when it opens anew."""
    f = render.Q.parent / "flags-told.json"
    try:
        had = {x for x in json.loads(f.read_text("utf-8")) if isinstance(x, str)}
    except (OSError, ValueError, TypeError):
        had = set()
    fs = [x for x in flags() if x["level"] in levels and not render.stopped(x["project"])]
    of = {k for x in fs for k in x["of"]}   # each job by itself: one check dropped and another failed is news
    new = [x for x in fs if not had >= {*x["of"]}]
    if of != had:
        f.write_text(json.dumps(sorted(of)), "utf-8")
    return "\n".join(f"- {x['project'] + ': ' if x['project'] else ''}{x['what'][:200]}. {x['help']}" for x in new)


def last_line(i):
    """What a job said at its end; of a check the faults, not its last line about what nobody checked."""
    ls = [l.strip() for l in (kept(str(render.Q / f"{i:05d}.log"), lambda p: Path(p).read_text("utf-8", "replace")[-3000:]) or "").strip().splitlines() if l.strip()]
    hard = [l[5:] for l in ls if l.startswith("HARD ")]
    return (" · ".join(sorted(hard, key=lambda l: not l.startswith("words"))) or ls[-1])[:240] if ls else "It left no message"


def note_flags(fs, was, now=None):
    """The rows for flags.jsonl since the last look: what opened, what closed. was: {id: row} and is brought up to date."""
    now, new = now or NOW(), {f["id"]: f for f in fs}
    out = [{"t": now, "do": "opened", **{k: f[k] for k in ("id", "level", "what", "project")}} for i, f in new.items() if i not in was]
    out += [{"t": now, "do": "closed", **{k: f.get(k, "") for k in ("id", "level", "what", "project")}} for i, f in was.items() if i not in new]
    was.clear()
    was.update(new)
    return out


# ---- live: graphics card, memory, steps
def gpu():
    """What nvidia-smi says, {} without it."""
    try:
        r = subprocess.run(["nvidia-smi", "--query-gpu=name,utilization.gpu,memory.used,memory.total,temperature.gpu,power.draw", "--format=csv,noheader,nounits"], capture_output=True, text=True, timeout=10, creationflags=render.HIDE).stdout.splitlines()[0].split(",")
    except (OSError, IndexError, subprocess.SubprocessError):
        return {}
    f = lambda x: float(x) if re.fullmatch(r"\s*[\d.]+\s*", x) else None
    return {"name": r[0].strip(), **dict(zip(("busy", "used", "total", "temp", "watt"), map(f, r[1:])))} if len(r) == 6 else {}


def ram():
    """(GB used, GB in all), None elsewhere than on Windows."""
    if os.name != "nt":
        return None
    class M(ctypes.Structure):
        _fields_ = [("n", ctypes.c_ulong), ("load", ctypes.c_ulong), *((x, ctypes.c_ulonglong) for x in ("total", "free", "a", "b", "c", "d", "e"))]
    m = M()
    m.n = ctypes.sizeof(M)
    return ((m.total - m.free) / 2**30, m.total / 2**30) if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)) else None


def steps(entries):
    """(step, of, seconds since) from ComfyUI's own log lines, None when no bar is open."""
    for x in reversed(entries):
        m = re.findall(r"(\d+)/(\d+) \[", str(x.get("m", "")))
        if "Prompt executed" in str(x.get("m", "")):
            return None
        if m:
            return int(m[-1][0]), int(m[-1][1]), NOW() - ts(x.get("t"))
    return None


def main(a):
    f = {"flags": flags, "now": now, "productions": productions, "work": work, "machine": lambda: {**machine(), "grid": grid(), "ranges": ranges(), "memory": memory()}, "speed": speed, "quality": quality, "library": library, "crew": crew, "engine": engine, "settings": settings}
    if len(a) != 1 or a[0] not in f:
        print(__doc__)
        return 2
    print(json.dumps(f[a[0]](), ensure_ascii=False, indent=1, default=str))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
