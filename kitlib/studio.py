"""studio: the state of every production on disk, so work goes on after a restart or a compaction. Also lessons, time estimates and the hooks.
Usage: python -X utf8 studio.py new <kind> <name> "<idea in the owner's words>"      kinds: place.py kinds. Makes its folders and its name, and prints it
                 [--title T] [--series S | --album A | --campaign C | --collection C | --cut-from <project>] [--season N] [--volume N] [--week N] [--issue N] [--episode N] [--chapter N] [--track N] [--part N] [--edition N]     where it belongs: tide-s01-e03, crow-v02-c011
       studio.py title <name> "<title>"      the folder keeps its name
       studio.py status [name]        stage, approvals, open faults, next step
       studio.py stage <name> <stage> ["<next step>"]
       studio.py approve <name> <gate> --owner-said "<their words>"      gates: script design storyboard rough final
       studio.py approve <name> <gate> "<why it is good enough>" --by picky      approval.mode crew: a gate the owner leaves to the crew; shown as passed by the crew
       studio.py mode <name> full|main|final|crew      gates that wait for the owner: all, or script design storyboard final, or only final, or none (the crew decides; needs --owner-said unless approval.mode is crew)
       studio.py pin <name> <asset id>@<version> ...
       studio.py fault <name> "<shot: what is wrong>"
       studio.py fixed <name> <number> "<what is seen now, where, in which file>" --by picky      closed only by somebody who did not repair it; or --owner-said "<their words>"
       studio.py ask <name> "<question>" --options "A ...; B ..." --recommend A [--blocks s03,s04] [--from <your role>] [--again]     a question for the owner; only these shots wait. The same question is asked once
       studio.py answer <name> <number> --owner-said "<their words>"
       studio.py split <name> <shot or page> "<question: yes = it is good>" [--file takes/<f>] [--owner]      two judges disagree: opens a discussion about that file, else the take or drawing in use or the newest one. --owner: taste, rights or money, no vote decides it
       studio.py say <name> <number> <role> yes|no|unsure "<evidence with second or place>"     prints whose turn it is. A second or third picky is picky-2, picky-3
       studio.py concede <name> <number> "<why, and what comes instead>"     the maker or bossy gives the disputed thing up: the discussion ends with no, never with yes. Not for taste, rights or money
       studio.py splits [name]      open discussions and what is missing
       studio.py rule <name> "<the owner's words>"     counts for this whole production, every agent sees it at the start; fix every shot it touches
       studio.py claim <name> <shot or page> <agent> ["<last step, file, next step>"] [--resume] | release <name> <shot or page>     so two agents never do the same thing
       studio.py learn "<what happened -> what to do>" --about <topic>    a lesson, unproven until counted
       studio.py count <lesson id> with|without worked|failed             evidence; the owner's word proves at once: count <id> owner
       studio.py lessons [topic]      proven ones first
       studio.py estimate <tag> [size] [times]     from this PC's own jobs
       studio.py estimates [<tag>]     how far off such estimates were so far, and what to plan with
       studio.py stop [name] | go [name] --owner-said "<their words>"      the owner's stop word for everything or one production, and the way back
       studio.py find "<words>"     what was said in earlier sessions, after a compaction or a restart
       studio.py handover <role or words of its task>     order, files, commands and last words of the last agent of that role: for the one that takes over its work
       studio.py crew          which agents work now, on what, and their last step
       studio.py photo <file> --owner-said "<their words>"      this one private picture may be opened: it goes to Anthropic
       studio.py mend <name>          a damaged project.json: puts its newest good copy back
       studio.py hook start|before|after|guard|owner|tool|failed|stop|agent-end     (settings.json)
Files: projects/<name>/project.json; .state/: owner.jsonl, stops.json, context/. Reads Claude Code's own logs of this folder.
Exit codes: 0 ok, 1 refused, 2 usage (guard: 2 = blocked).
Sections: L49-81 production · L82-166 agents · L167-310 state · L311-332 estimates · L333-358 words · L359-530 overview · L531-721 after a step · L722-895
command line · L896-1022 discussions"""
import collections, hashlib, json, math, os, re, statistics, sys, time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib import broken, No, PROJECTS, ROOT, code, owned, heard, lines, load, locked, mask, save, version, yes, who as called, crew_args   # noqa: E402

STATE = Path(os.environ.get("MEDIA_STATE", ROOT / ".claude" / ".state"))
OFF = {"full": [], "main": ["rough"], "final": ["script", "design", "storyboard", "rough"], "crew": ["script", "design", "storyboard", "rough", "final"]}   # gates each mode skips
GATES = ("script", "design", "storyboard", "rough", "final")
BROKEN = (OSError, ValueError, KeyError, TypeError, AttributeError, IndexError)   # what a damaged project.json can cause


# ---- production: its file and shape
def file(n):
    p = PROJECTS / n / "project.json"
    if not p.exists():
        raise No(f"no project {n}: {', '.join(code(x.parent) for x in PROJECTS.glob('*/project.json')) or 'none yet'}")
    return p


def edit(n, fn):
    with locked("project-" + n):
        d = load(file(n))
        fn(d)
        save(file(n), d)


def content(n, gate):
    """What the owner said yes to, as one number: changed content is not what they approved."""
    h, d = PROJECTS / n, load(file(n))
    skip = ("take", "seen", "seen_by", "seed", "passed", "still", "end", "from", "art", "focus", "of", "of_pictures")
    def bare(x):
        return {k: bare(v) for k, v in x.items() if k not in skip} if isinstance(x, dict) else [bare(v) for v in x] if isinstance(x, list) else x
    if gate == "design":
        x = d["assets"]
    elif gate == "storyboard":
        x = [bare(load(f)) for k in ("shots", "pages") for f in sorted((h / k).glob("*.json"))]
    else:
        fs = [h / "script.md"] if gate == "script" else sorted([*h.glob("*.json"), *h.glob("pages/*.json")])
        x = [f.read_text("utf-8") for f in fs if f.is_file() and f.name != "project.json"]
        if gate == "final" and (l := h / "release" / "list.json").is_file():   # the yes counts for exactly these files
            x.append(l.read_text("utf-8"))
    return hashlib.sha256(json.dumps(x, sort_keys=True).encode()).hexdigest()[:12] if x else ""


# ---- agents: logs, handover, claims
def record(f, cap=1500):
    """What an agent was asked and what it did, from its own log: for the one that takes over, or itself after a compaction."""
    brief, files, cmds, last = "", [], [], ""
    for r in lines(f):
        c = (r.get("message") or {}).get("content")
        bs = [{"type": "text", "text": c}] if isinstance(c, str) else [b for b in c or [] if isinstance(b, dict)]
        for b in bs:
            if b.get("type") == "text" and b.get("text", "").strip():
                if r.get("type") == "user" and not brief:
                    brief = b["text"]
                elif r.get("type") == "assistant":
                    last = b["text"]
            elif b.get("type") == "tool_use":
                i = b.get("input") or {}
                if b.get("name") in ("Write", "Edit") and i.get("file_path") not in files:
                    files.append(i.get("file_path"))
                elif i.get("command"):
                    cmds.append(" ".join(str(i["command"]).split())[:200])
    return mask(f"{keep.put_back(keep.tail(f), max(cap, 1500))}\nFiles it wrote: {', '.join(map(str, files[-20:])) or 'none'}\nIts last commands:\n" + "\n".join(cmds[-6:]) + f"\nIts last words: {last[-800:]}")


def sessions(home=None, hours=24 * 14):
    """Claude Code's logs of the sessions that work with this kit: those opened in this folder, and those opened above it that name the kit."""
    base, slug = Path(home or Path.home() / ".claude" / "projects"), lambda p: re.sub(r"[^A-Za-z0-9]", "-", str(p))
    out, names = list((base / slug(ROOT)).glob("*.jsonl")), [n.encode() for n in (f"{ROOT.as_posix()}/.claude", str(ROOT / ".claude").replace("\\", "\\\\"))]
    for f in (f for p in ROOT.parents for f in (base / slug(p)).glob("*.jsonl")):
        if time.time() - f.stat().st_mtime < hours * 3600:
            with f.open("rb") as h:
                h.seek(max(0, f.stat().st_size - 3000000))
                t = h.read()
            if any(n in t for n in names):
                out.append(f)
    return out


def agents(home=None, hours=24 * 14):
    base = Path(home or Path.home() / ".claude" / "projects") / re.sub(r"[^A-Za-z0-9]", "-", str(ROOT))
    fs = {*base.glob("*/subagents/agent-*.jsonl"), *(g for f in sessions(home, hours) for g in (f.with_suffix("") / "subagents").glob("agent-*.jsonl"))}
    return sorted(fs, key=lambda f: -f.stat().st_mtime)


def handover(role, home=None):
    ms = [(f, load(m)) for f in agents(home)[:120] if (m := f.with_name(f.stem + ".meta.json")).exists()]
    for f, m in [x for x in ms if called(x[1].get("agentType")) == role] or [x for x in ms if role.lower() in str(x[1].get("description", "")).lower()]:
        return f"{role}, last seen {(time.time() - f.stat().st_mtime) / 60:.0f} min ago, '{m.get('description', '')}'\n{record(f, 6000)}"
    raise No(f"no log of a {role}")


def broken_off(home=None):
    """For the start of a session: agents that never reported, each with the way back to its work."""
    out = [f"  {a} ({s} {m / 60:.0f} h ago): {t}; last: {l[:80]}" for a, t, s, m, l in crew(home=home) if s in ("cut", "stopped", "waits") and m >= 20]
    return "Work that was cut off (studio.py handover <role> gives the order, files and last commands; go on with it or say why not):\n" + "\n".join(out[:6]) + (f"\n  and {len(out) - 6} more: studio.py crew" if len(out) > 6 else "") if out else ""


def elsewhere():
    """A session opened outside the workspace runs without the kit's hooks and crew."""
    f = Path.home() / ".claude" / "sessions" / f"{os.environ.get('CLAUDE_PID', '')}.json"
    try:
        at = Path(json.loads(f.read_text("utf-8"))["cwd"]).resolve() if f.stem.isdigit() else ROOT
    except BROKEN:
        return ""
    return "" if at == ROOT.resolve() or at.is_relative_to(ROOT.resolve()) else f"THIS SESSION WAS OPENED IN {at}: no guard, no messages, no crew roles here. Save the state and open the next one in {ROOT.as_posix()}"


def dead(who):
    """The logs of this role exist and none of them works any more."""
    s = [s for a, _, s, _, _ in crew() if a == re.split(r"-\d", who)[0]]
    return bool(s) and "working" not in s


def claim(n, item, who, note="", resume=False):
    """One agent per shot, page or scene. A claim older than 6 hours, or of an agent that is gone, is dead."""
    def fn(d):
        w = d.setdefault("working", {})
        h = w.get(item)
        fresh = h and time.time() - h["at"] < 6 * 3600
        if fresh and called(h["by"]) == who and not note and not resume:
            raise No(f"{item} is claimed by a {who} already. That is you: --resume, or give your last step. You are a second one: take other work, or claim as {who}-2")
        if fresh and called(h["by"]) != who and not (time.time() - h["at"] > 900 and dead(called(h["by"]))):
            raise No(f"{item} belongs to {called(h['by'])} since {(time.time() - h['at']) / 60:.0f} min: take other work")
        w[item] = {"by": who, "at": time.time(), "note": note or (h or {}).get("note", "")}
    edit(n, fn)


# ---- state: status, repair, estimates
TEXT = ("title", "series", "album", "campaign", "collection", "cut_from")   # the rest of where a work belongs are numbers: place.UNITS


def where(a):
    """(the words left, where a work belongs) from its options."""
    a, w = list(a), {}
    for k in (*TEXT, *place.UNITS):
        o = "--" + k.replace("_", "-")
        if o in a[:-1]:
            i = a.index(o)
            if k not in TEXT and not re.fullmatch(r"[1-9]\d{0,3}", a[i + 1]) or not a[i + 1].strip():
                raise No(f"{o}: " + ("a word" if k in TEXT else "a number from 1"))
            w[k] = a[i + 1] if k in TEXT else int(a[i + 1])
            del a[i:i + 2]
    for k in TEXT[1:]:
        if k in w and not (PROJECTS / w[k] / "project.json").is_file():
            raise No(f"no production {w[k]}: studio.py new {'film' if k == 'cut_from' else k} {w[k]} \"<idea>\" first")
    return a, w


def put_in(n, w):
    """Writes where it belongs, also into the series' own list."""
    edit(n, lambda d: d.update(w))
    d = load(file(n))
    if d.get("series") and d.get("episode") and (PROJECTS / d["series"] / "series.json").is_file():
        import series   # late: it needs a production
        series.add(d["series"], n, d.get("season", 1), None)


def new(kind, word, idea, w=None):
    """Makes the work: its name from what it belongs to, its folders, its steps. Gives the name back."""
    if kind not in place.KINDS or word != "-" and not re.fullmatch(r"[a-z0-9][a-z0-9-]*", word):
        raise No("new <kind> <name-in-lower-case> \"<idea>\"; kinds: " + " ".join(place.KINDS))
    k, w = place.KINDS[kind], dict(w or {})
    if lost := [x for x in k.get("needs", ()) if not w.get(x)]:
        raise No(f"{kind} needs --{' --'.join(lost)}: ".replace("_", "-") + f"studio.py new {kind} {word} \"<idea>\" " + " ".join(f"--{x} {'<name>' if x in TEXT else 1}" for x in k["needs"]).replace("_", "-"))
    if odd := [x for x in w if x != "title" and x not in (*k.get("needs", ()), *k.get("may", ()))]:
        raise No(f"{kind} has no --{odd[0]}: only --{' --'.join(('title', *k.get('needs', ()), *k.get('may', ())))}".replace("_", "-"))
    top = load(file(w["series"])).get("form") if w.get("series") else ""
    eps, up = place.KINDS.get(top, {}).get("eps", ""), kind in place.UPRIGHT or kind == "episode" and top in place.UPRIGHT
    if kind == "episode" and not eps:   # a serial that counts straight through has no seasons
        w.setdefault("season", 1)
    n = place.name(kind, word, w, eps)
    if n in PROJECTS.homes() or (PROJECTS / n).exists():
        raise No(f"{n} exists")
    if k.get("number") and w.get("series"):   # the same episode in another week is the same episode
        us = [u for u in place.UNITS if u != "week"]
        for f in PROJECTS.glob("*/project.json"):
            try:
                x = load(f)
            except BROKEN:
                continue
            if x.get("series") == w["series"] and any(w.get(u) for u in us) and all(x.get(u) == w.get(u) for u in us) and place.form(x).get("number"):
                raise No(f"{x['name']} is this one already")
    if word not in ("-", n) and not w.get("title") and w.get("series"):
        w["title"] = word.replace("-", " ").capitalize()
    h = place.home(n, word, w)
    for x in place.folders(kind):
        (h / x).mkdir(parents=True, exist_ok=True)
    (h / ".name").write_text(n, "utf-8")
    save(h / "project.json", {"name": n, "word": word, "kind": k["base"], "form": kind, "idea": idea, "stage": "brief", "next": "write the brief", "gates_off": OFF[conf.get("approval.mode")], "approved": {},
                                         "assets": {}, "faults": [], **({"vertical": True} if up else {})})
    put_in(n, w)
    return n


def line(d):
    ok = [g for g in GATES if g in d["approved"]]
    wait = [g for g in GATES if g not in d["approved"] and g not in d["gates_off"]]
    f = [x for x in d["faults"] if not x["fixed"]]
    was = lambda g: d["approved"][g].get("of")
    ok = [g + (" (CHANGED since the owner's yes: show it again)" if was(g) and was(g) != content(d["name"], g) else "") + (" (words not found in the owner's messages)" if d["approved"][g].get("unconfirmed") else "") for g in ok]
    s = place.says(d)
    return (f"{d['name']} ({d['kind']})" + (f" \"{s}\"" if s.lower() != d["name"] else "") + f" {'stage ' + d['stage'] if d['stage'] != 'brief' or not (PROJECTS / d['name'] / 'script.md').is_file() else 'at work, nobody keeps its stage: story.py next ' + d['name']} | approved: {', '.join(ok) or 'nothing'} | waits for the owner's yes: {', '.join(wait) or 'nothing'}"
            + (f" | left to the crew: " + ", ".join(g + (" passed by the crew" + (" (CHANGED since)" if c["of"] != content(d["name"], g) else "") if (c := d.get("crew_passed", {}).get(g)) else "") for g in d["gates_off"]) if d["gates_off"] else "") + "\n"
            f"  next: {d['next']}" + "".join(f"\n  OWNER'S RULE: {x}" for x in gate.rules(d)) + "".join(f"\n  ANSWERED {x['n']}: {x['q']} [{x['options']}] -> {x['answer']}" for x in [x for x in d.get("asks", []) if x.get("answer")][-6:]) + "".join(f"\n  ASK {x['n']}: {x['q']} [{x['options']}] recommended: {x['recommend']}" + (f", waits: {', '.join(x['blocks'])}" if x["blocks"] else "") for x in d.get("asks", []) if not x.get("answer")) + "".join(f"\n  {i}: {called(w['by'])} works on it" + (f" ({w['note']})" if w.get('note') else '') for i, w in d.get("working", {}).items() if time.time() - w["at"] < 6 * 3600) + "".join(f"\n  LEFT OFF {i}: {called(w['by'])}, {(time.time() - w['at']) / 3600:.0f} h ago" + (f" ({w['note']})" if w.get("note") else "") for i, w in d.get("working", {}).items() if 6 * 3600 <= time.time() - w["at"] < 7 * 86400) + "".join(f"\n  fault {x['n']}: {x['text']}" for x in f[:6]))


def good(n):
    """The newest copy of its project.json that can be read, or None. care.snapshot makes them."""
    for f in sorted((STATE / "wip" / n).glob("*/project.json"), key=lambda f: (f.parent.stat().st_mtime, f.parent.name), reverse=True):
        try:
            if load(f)["name"] == n and line({**load(f), "approved": {}, "crew_passed": {}}):
                return f
        except BROKEN:
            pass
    return None


def told(p):
    """One damaged file must not hide the other productions."""
    try:
        return line(load(p))
    except No as x:   # two folders of one name
        return f"{code(p.parent)}: STOPPED. {x}"
    except BROKEN:
        g = good(n := code(p.parent))
        return f"{n}: its project.json is DAMAGED" + (f". A good copy from {g.parent.name}: studio.py mend {n}" if g else ", and there is no good copy: tell the owner")


def mend(n):
    p, g = file(n), good(n)
    try:
        line(load(p))
        raise No(f"{n}: its project.json is fine")
    except BROKEN:
        pass
    if not g:
        raise No(f"{n}: no good copy")
    p.replace(p.with_name(f"project.damaged-{time.strftime('%Y%m%d-%H%M%S')}.json"))
    save(p, load(g))
    return f"{n}: state of {g.parent.name} is back; the damaged file lies beside it. Check what was done since"


def status(n=None, few=5):
    ps = [file(n)] if n else sorted(PROJECTS.glob("*/project.json"), key=lambda p: -p.stat().st_mtime)[:few]
    return "\n".join(map(told, ps))


def show(topic=None):
    xs = [x for x in learn.alive() if not topic or topic.lower() in x["about"].lower()]
    xs.sort(key=lambda x: (not learn.proven(x), -x.get("hits", 1), -x["id"]))
    return "\n".join(f"{x['id']} [{x['about']}] {'RULE' if learn.proven(x) else 'maybe'} {x['text']}" + ("" if x["owner"] else f" (with {x['with'][0]}/{sum(x['with'])}, without {x['without'][0]}/{sum(x['without'])})") for x in xs[:30])


def estimate(tag, size=None, times=1):
    every = [r for r in lines(STATE / "jobs.jsonl") if r["tag"] == tag and r["ok"]]
    if not size and len(by := collections.Counter(r["size"] for r in every if r["size"])) > 1:   # one middle over all sizes once said 61 s for a job of 2228 s
        return f"{tag}: the time hangs on the size, name one\n" + "\n".join("  " + estimate(tag, s, times) for s, _ in by.most_common(8))
    rows = [r for r in every if not size or r["size"] == size][-30:]
    if not rows:
        def much(s):
            n = [float(x) for x in re.findall(r"\d+(?:\.\d+)?", str(s))]
            return math.prod(n) if n else 0
        near = min((r for r in every if much(r["size"])), key=lambda r: abs(math.log(much(r["size"]) / much(size))), default=None) if size and much(size) else None
        if not near:
            return f"{tag} {size or ''}: never measured on this PC, no estimate"
        k = much(size) / much(near["size"])
        return f"{tag} {size}: never measured. Nearest: {estimate(tag, near['size'])}. This is {k:.1f} times as much" + (": at least that much longer, far more once the graphics memory is full (video.make 1344x768: 243 frames 9 min, 328 frames 37 min)" if k > 1.05 else "")
    m = statistics.median(r["seconds"] for r in rows)
    return f"{tag} {size or 'any size'}: {m:.0f} s each (middle of {len(rows)}), {times} = {m * times / 60:.0f} min, peak {max(r['peak_mb'] for r in rows)} MB" + (f"; one in ten took {o['long']:.1f} times as long or more" if size and (o := off(every, size)) and o["long"] >= 1.2 else "")


# ---- estimates: were they right
LEAST = 8   # runs of one kind and size


def off(rs, size):
    """What the estimate would have said before each job, from the jobs before it, against what the job took: {n, mid, long}; None with too few. mid: the usual distance as a share; long: what one in ten exceeds, in times of the estimate."""
    s = [r["seconds"] for r in rs if r["size"] == size and r["ok"] and r["seconds"] > 0]
    if len(s) < LEAST:
        return None
    k = [s[i] / statistics.median(s[max(0, i - 30):i]) for i in range(3, len(s))]   # estimate() takes the last 30 too
    return {"n": len(k), "mid": statistics.median(abs(x - 1) for x in k), "long": learn.quantile(k, 0.9), "now": statistics.median(s[-30:])}


def estimates(tag=""):
    """The least reliable first."""
    rs, out = lines(STATE / "jobs.jsonl"), []
    for t, z in sorted({(r["tag"], r["size"]) for r in rs if r["tag"].startswith(tag)}):
        if o := off([r for r in rs if r["tag"] == t], z):
            out.append((o["long"], f"{t} {z or 'without size'}: usually {100 * o['mid']:.0f}% beside the estimate, one in ten takes {o['long']:.1f} times as long or more ({o['n']} jobs). Plan with {o['now'] * max(1, o['long']):.0f} s each, not {o['now']:.0f}"))
    return [t for _, t in sorted(out, key=lambda x: -x[0])]


# ---- words: what the owner said
def owner_said(j):
    """Every message of the owner, word for word, so a correction outlives a compaction and /learny can count repeats."""
    t = str(j.get("prompt") or "").strip()
    if not conf.get("learn.owner") or not t or t.startswith(("<task-notification", "<system-reminder", "[SYSTEM NOTIFICATION")):
        return
    with locked("owner"):
        with (STATE / "owner.jsonl").open("a", encoding="utf-8") as h:
            h.write(broken(STATE / "owner.jsonl") + json.dumps({"at": time.strftime("%Y-%m-%dT%H:%M:%S"), "session": j.get("session_id", ""), "by": "brief" if os.environ.get("CLAUDE_CODE_ENTRYPOINT", "").startswith("sdk") else "owner", "text": mask(t)[:4000]}, ensure_ascii=False) + "\n")


def owner_last(session, cap=5000):
    """The newest messages of this session that fit, oldest first."""
    rows = lines(STATE / "owner.jsonl")
    out, n = [], 0
    for r in reversed([r for r in rows if r["session"] == session]):
        n += len(r["text"])
        if n > cap:
            break
        out.append("- " + r["text"])
    return "\n".join(reversed(out))


EVERY = 50000   # tokens between two reminders; the first: conf context.first


# ---- overview: search, crew, context
def find(q, home=None, n=12):
    """Lines of this folder's sessions that hold all the words, newest first."""
    w, out = q.lower().split(), []
    def said(b):
        k = b.get("type")
        return b.get("text", "") if k == "text" else json.dumps(b.get("input"), ensure_ascii=False) if k == "tool_use" else (b["content"] if isinstance(b.get("content"), str) else " ".join(x.get("text", "") for x in b.get("content") or [] if isinstance(x, dict))) if k == "tool_result" else ""
    for f in sorted([*sessions(home), *agents(home)], key=lambda f: -f.stat().st_mtime)[:40]:
        for r in reversed(lines(f)):
            c = (r.get("message") or {}).get("content") if r.get("type") in ("user", "assistant") else None
            for t in [c] if isinstance(c, str) else [said(b) for b in c or [] if isinstance(b, dict)]:
                if w and all(x in t.lower() for x in w):
                    i = max(0, t.lower().index(w[0]) - 80)
                    out.append(f"{str(r.get('timestamp'))[:16]} {f.stem[:8]} {'agent' if f.stem.startswith('agent-') else 'owner, brief or result' if r['type'] == 'user' else 'claude'}: {mask(' '.join(t[i:i + 300].split()))}")
            if len(out) >= n:
                return "\n".join(out)
    return "\n".join(out)


def crew(hours=12, home=None):
    """[(agent, task, state, minutes since its last step, last step)], newest first: read from Claude Code's own logs of sessions in this folder."""
    out = []
    for f in agents(home, hours):
        age = time.time() - f.stat().st_mtime
        m = f.with_name(f.stem + ".meta.json")
        if age > hours * 3600 or not m.exists():
            continue
        x = load(m)
        with f.open("rb") as h:
            h.seek(max(0, f.stat().st_size - 300000))
            tail = h.read().decode("utf-8", "replace").splitlines()
        last, ended, cut, holds = "", False, False, False
        for l in reversed(tail):
            try:
                r = json.loads(l)
                c = r["message"]["content"]
            except BROKEN:
                continue
            if r.get("type") == "assistant" and not last:
                use = next((b for b in c if isinstance(b, dict) and b.get("type") == "tool_use"), None) if isinstance(c, list) else None
                ended, cut = use is None, bool(r.get("isApiErrorMessage"))
                said = "" if use else c if isinstance(c, str) else " ".join(b.get("text", "") for b in c if isinstance(b, dict))
                holds = bool(re.search(r"(?m)^\W{0,3}WAITING:", said))
                last = (use["input"].get("description") or use["input"].get("file_path") or use["name"]) if use else said[said.index("WAITING:"):] if holds else " ".join(b.get("text", "") for b in c if isinstance(b, dict)) if cut and isinstance(c, list) else str(c) if cut else "gave its report"
                break
        out.append((age, called(x.get("agentType", "?")), x.get("description", ""), "cut" if cut else "waits" if holds and age > 5 else "finished" if ended and age > 5 else "working" if age < 900 else "stopped", last))
    return [(a, t, s, age / 60, str(l)[:120]) for age, a, t, s, l in sorted(out)]


def context(j):
    """Once at the first limit and every 50,000 tokens after: finish the step, write the state, hand over."""
    if not conf.get("context.check") or not j.get("transcript_path"):
        return ""
    first = conf.get("context.first")
    f = Path(str(j["transcript_path"]))
    if j.get("agent_id"):
        f = f.with_suffix("") / "subagents" / f"agent-{j['agent_id']}.jsonl"
    if not f.is_file():
        return ""
    with f.open("rb") as h:
        h.seek(max(0, f.stat().st_size - 400000))
        tail = h.read().decode("utf-8", "replace").splitlines()
    for l in reversed(tail):
        if '"usage"' not in l:
            continue
        try:
            u = json.loads(l)["message"]["usage"] or {}
        except BROKEN:
            continue
        n = sum(int(u.get(k) or 0) for k in ("input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens"))
        step = int((n - first) // EVERY) + 1 if n >= first else 0
        m = STATE / "context" / f"{f.stem}.txt"
        old = int(m.read_text() or 0) if m.exists() else 0
        if step != old:
            m.parent.mkdir(parents=True, exist_ok=True)
            m.write_text(str(step))
        if step <= old:
            return ""
        return f"CONTEXT-CHECK: {n // 1000}k tokens in use. " + ("Go on if the rest of this job fits in about 50k more. Else finish this step, `studio.py claim` with last step, file and next step, and end with your report: a fresh agent goes on from there (studio.py handover)."
            if j.get("agent_id") else "Write the stage and next step (studio.py stage), open no more pictures than needed, give long side work to an agent; at the end of this stage a fresh session.")
    return ""


def due(j):
    return STATE / "context" / f"{re.sub(r'[^A-Za-z0-9-]', '', str(j.get('agent_id') or j.get('session_id') or 'main'))}.due"


def dropped(j):
    """Once after a compaction: the exact names its summary lacks. The summary can come to the disk a little later: five calls look for it."""
    f = due(j)
    if not f.is_file():
        return ""
    t = keep.dropped(keep.tail(keep.log_of(j)))
    left = int(f.read_text() or 1) - 1
    if t is None and left > 0:
        f.write_text(str(left))
    else:
        f.unlink(missing_ok=True)
    return t or ""


WAITS = re.compile(r"\s*<task-notification>(?:(?!</?task-notification>).)*?<summary>Agent \"[^\n]*\" is waiting on its own background work</summary>(?:(?!</?task-notification>).)*?<result>(?P<said>(?:(?!</?task-notification>).)*?)</result>(?:(?!<task-notification>).)*</task-notification>\s*", re.S)


def only_waits(t):
    """An agent's notice between two steps, with a line "WAITING: <what>": no turn of bossy. Never when it waits for a person's or bossy's word."""
    m = WAITS.fullmatch(t)
    w = m and re.search(r"(?m)^\W{0,3}WAITING: *(\S.*)", m["said"])
    if not w or re.sub(r"[\s`*_>-]", "", m["said"].replace(w[0], "", 1)):   # anything said beside it may be a question or a failure
        return False
    return not re.search(r"\b(owner|bossy|producer|coordinator|you|your|someone|answer|decision|approval)\b|\bI need\b|\bblocked\b", w[1], re.I)


def orders(j):
    """(production, shot) of each claim and each queued job in this shell line."""
    out = []
    for ws, _ in guard.statements(str((j.get("tool_input") or {}).get("command", ""))) if j.get("tool_name") in ("Bash", "PowerShell") else []:
        at = next((k for k, w in enumerate(ws) if re.search(r"(^|[\\/])(studio|render)\.py$", w)), None)
        r = ws[at + 1:] if at is not None else []
        if r[:1] == ["claim"] and len(r) > 3:
            out.append((r[1], r[2], True))
        elif r[:1] == ["add"] and "--project" in r[:-1] and "--shot" in r[:-1]:
            out.append((r[r.index("--project") + 1], r[r.index("--shot") + 1], False))
    return [x for x in out if re.fullmatch(r"[a-z0-9][a-z0-9-]*", x[0])]


def held(j):
    """Why this agent must not take that shot: another one, alive by its log, works on it."""
    for n, item, _ in orders(j) if j.get("agent_id") else []:
        try:
            w = dict((load(PROJECTS / n / "project.json").get("working") or {}).get(item) or {})
        except BROKEN:
            continue
        f = keep.log_of({**j, "agent_id": w.get("agent")})
        if w.get("agent") not in (None, j["agent_id"]) and time.time() - w["at"] < 6 * 3600 and f.is_file() and time.time() - f.stat().st_mtime < 1800:
            return f"{item} of {n} belongs to another {called(w['by'])} who is at work ({w.get('note') or 'no note'}): take other work"
    return ""


def holds(j):
    """After a claim: whose it is, and the productions this agent works for (its owner's rules and stops)."""
    for n, item, claims in orders(j) if j.get("agent_id") else []:
        try:
            if claims and (load(file(n)).get("working") or {}).get(item, {}).get("agent") != j["agent_id"]:
                edit(n, lambda d: d.get("working", {}).get(item, {}).update(agent=j["agent_id"]))
        except (No, *BROKEN):
            continue
        f = mail.ON / f"{j['agent_id']}.on"
        ns = f.read_text("utf-8").split() if f.is_file() else []
        if n not in ns:
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text(" ".join([*ns, n]), "utf-8")


def role(j):
    """The role, also of a general agent that was told to work as one of the crew; found once."""
    if not j.get("agent_id"):
        return "bossy"
    if (r := str(called(j.get("agent_type")) or "")) in mail.ROLES:
        return r
    f = mail.ON / f"{re.sub(r'[^A-Za-z0-9-]', '', str(j['agent_id']))}.role"
    if not f.is_file():
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(keep.role_of(j) or "?", "utf-8")
    return called(f.read_text("utf-8"))


def side(j):
    """A session started by a script reads bossy's mail with its own mark: it must not take it from the owner's session."""
    return str(j.get("session_id") or "side") if os.environ.get("CLAUDE_CODE_ENTRYPOINT", "").startswith("sdk") else None


# ---- after a step: messages, stop, endings
def unwatched(j):
    """This session queued jobs, ends its turn, and nothing would wake it. Said once a turn."""
    me = str(j.get("session_id") or "")
    if j.get("stop_hook_active") or j.get("agent_id") or not me or render.CHARGE.exists() or render.STOP.exists() or not render.alive(render.worker()):
        return ""
    n = sum(x["state"] in ("waiting", "running") and x.get("session") == me for x in render.jobs())
    if not n or mail.WAIT.exists() and render.alive(load(mail.WAIT)):
        return ""
    return f"{n} of your jobs are still in the queue and nothing will wake you when they end: run `python -X utf8 D:/Media/.claude/kitlib/mail.py wait` in the background, then end your turn. Nothing to do with them later: just end."


def news(j):
    """New flags for the crew, told once at the end of a turn of the owner's own session. Never a reason to fail, and quiet after the owner's stop."""
    if j.get("stop_hook_active") or j.get("agent_id") or side(j) or render.stopped():
        return ""
    try:
        import dash_data   # late: only this hook needs the flags
        t = dash_data.flag_news()
    except Exception as x:   # noqa: BLE001  the page's code or a record is broken: the session must still be able to end
        learn.signal("failure", f"the flags cannot be read: {type(x).__name__}: {x}", "studio.py hook stop")
        return ""
    return f"New flags for you, act on them or say why they can wait:\n{t}" if t else ""


def after_tool(j, event="PostToolUse"):
    care.snapshot()
    holds(j)
    me = (role(j), j.get("agent_id") or side(j))
    new = mail.unread(*me, take=False)
    s = render.stopped() or j.get("agent_id") and next((n for n in mail.works(j["agent_id"]) if render.stopped(n)), "")
    t = "\n".join(x for x in ("THE OWNER SAID STOP" + (f" to {s}" if s != "everything" else "") + ": start nothing new, write where you are (studio.py claim or stage), then end." if s else "", context(j), dropped(j), edited(j) if event == "PostToolUse" else "", "New messages (an agent's word, never the owner's yes):\n" + mail.text(new) if new else "") if x)
    if t:   # very long outputs: Claude Code itself saves them to a file
        print(json.dumps({"hookSpecificOutput": {"hookEventName": event, "additionalContext": t}}, ensure_ascii=False), flush=True)
    if new:   # read only once it was told
        mail.unread(*me, upto=new[-1]["n"])


def again(j, why):
    """How often this agent has met this very refusal within the hour."""
    f = STATE / "context" / f"walls-{re.sub(r'[^A-Za-z0-9-]', '', str(j.get('agent_id') or j.get('session_id') or 'x'))}.json"
    try:
        d = load(f) if f.is_file() else {}
        k = hashlib.sha256(why.encode()).hexdigest()[:10]
        d[k] = [*(t for t in d.get(k, []) if time.time() - t < 3600), time.time()]
        f.parent.mkdir(parents=True, exist_ok=True)
        save(f, d)
        return len(d[k])
    except BROKEN:
        return 0


def edited(j):
    """A shot or page was just written: what lint says about it, at once and not before the next job."""
    i = j.get("tool_input") if isinstance(j.get("tool_input"), dict) else {}
    x = owned(i["file_path"]) if i.get("file_path") and j.get("tool_name") in ("Write", "Edit") else None
    m = x and re.fullmatch(r"()(shots|pages)/([^/]+)\.json", x[1])
    if not m:
        return ""
    try:
        load(x[0] / m[2] / f"{m[3]}.json")
    except ValueError as e:
        return f"{m[3]}.json cannot be read now: {e}"
    except OSError:
        return ""
    try:
        import film, manga
        bad = [b for b in (film if m[2] == "shots" else manga).lint(code(x[0])) if re.match(rf"(page )?{re.escape(m[3])}\b", b)]
    except Exception:   # noqa: BLE001  a half planned production: lint itself says it later
        return ""
    return ("lint of what you just wrote: " + "; ".join(bad[:5])) if bad else ""


def left(j):
    """An agent ends: does it leave a shot claimed that nobody works on any more? Asked once."""
    if j.get("stop_hook_active") or re.search(r"(?m)^\W{0,3}WAITING:", str(j.get("last_assistant_message") or "")):
        return ""
    mine = []
    for p in PROJECTS.glob("*/project.json"):
        try:
            mine += [f"{code(p.parent)} {i}" for i, w in (load(p).get("working") or {}).items() if w.get("agent") and w["agent"] == j.get("agent_id")]
        except BROKEN:
            pass
    return f"You still hold {', '.join(mine)}. Finished: studio.py release <production> <shot>. Not finished: studio.py claim again with the last step, the file and the next step, so the next agent can go on. Then end." if mine else ""


def hook(kind):
    raw = sys.stdin.buffer.read().decode("utf-8", "replace")
    try:
        j = json.loads(raw or "{}")
    except ValueError:
        j = {}
    if kind == "after":
        learn.forget(j.get("agent_id") or j.get("session_id", ""))
    if kind == "stop":
        if why := unwatched(j) or news(j):
            print(json.dumps({"decision": "block", "reason": why}, ensure_ascii=False))
    elif kind == "agent-end":
        if why := left(j):
            print(json.dumps({"decision": "block", "reason": why}, ensure_ascii=False))
    elif kind == "after" and j.get("agent_id"):   # a crew agent gets its own order back, not the owner's chat
        f = Path(str(j.get("transcript_path") or "")).with_suffix("") / "subagents" / f"agent-{j['agent_id']}.jsonl"
        print("Put back after the compaction.\n" + (keep.put_back(keep.tail(f), 7500) or "Your log was not found: read the project files and studio.py status.") + "\nState on disk:\n" + status(few=2))
    elif kind == "owner":
        if not j.get("agent_id") and only_waits(str(j.get("prompt") or "")):
            print(json.dumps({"decision": "block", "reason": "an agent only waits: its next notice comes"}))
            return 0
        owner_said(j)
    elif kind == "tool":
        after_tool(j)
    elif kind == "failed":
        c, e = str((j.get("tool_input") or {}).get("command", "")), str(j.get("error") or "")
        m = re.search(r"kitlib[\\/](\w+\.py)((?: +[a-z-]+){0,2})", c)
        asked = "Usage:" in e and re.search(r"kitlib[\\/]\w+\.py(?: +[a-z-]+)?(?: +(?:--help|-h))? *(?:$|[|;&\n]|2>)", c)   # reading the help is no fault
        if m and not asked and not re.search(r"^(NO|FAILED|BUSY|BLOCKED|STOPPED once)\b", e, re.M) and "interrupt" not in e.lower():   # the script noted those itself
            ls = [l for l in e.splitlines() if l.strip()]
            t = [l for l in ls if re.search(r"\berror\b|\w+Error\b|no such|not found|cannot|invalid", l, re.I)][:1] or ls[-1:] or ["no message"]   # what went wrong stands first, the usage after it
            if m[1] == "look.py":
                t = [l for l in ls if l.startswith("HARD")][:1] or ([l for l in ls if re.search(r"\w+Error\b", l)][:1])   # "not checked: ..." is no fault
            if t: learn.signal("friction", ("usage: " if "Usage:" in e else "") + t[0], m[1] + m[2], who=str(j.get("session_id") or "")[:8])
        after_tool(j, "PostToolUseFailure")
    elif kind == "before":
        due(j).parent.mkdir(parents=True, exist_ok=True)
        due(j).write_text("5")   # the first calls after it look for what the summary dropped
        print(keep.before(j) + ("" if j.get("agent_id") else "\n\nState on disk now:\n" + (status() or "no project yet") + "\n" + render.brief()))
    elif kind in ("start", "after"):
        if kind == "start":
            import study   # late: only here
            study.tidy()
        if kind == "start" and "MEDIA_STATE" not in os.environ:   # beside the session: it must not wait for ComfyUI. Not from a test
            import engine   # late: only this hook needs it
            engine.session()
            engine.detach([sys.executable, "-X", "utf8", str(Path(__file__).with_name("serve.py")), "session"])
        s = status(few=3)
        r = "\n".join(l for l in show().splitlines() if " RULE " in l)[:3000]
        fresh = "" if (ROOT / ".comfyui" / ".ready").exists() else "This PC is not set up yet: /setup before anything else.\n"
        print(fresh + "Media kit state" + (" (put back after the compaction)" if kind == "after" else "") + ":\n" + (s or "no project yet") + (f"\nProven lessons:\n{r}" if r else "")
              + ("\n" + q if (q := broken_off()) and kind == "start" else "") + ("\n" + q if (q := render.brief()) else "") + ("\n" + w if (w := care.warning()) else "") + ("\n" + w if (w := learn.due()) else "") + ("\nNew messages:\n" + mail.text(m) if (m := mail.unread("bossy", side(j))) else "") + (f"\nThe owner's last messages, word for word:\n{m}" if kind == "after" and (m := owner_last(j.get("session_id", ""))) else ""))
    elif kind == "guard":
        try:
            why = (guard.why(j) or held(j) or j.get("tool_name") in ("Bash", "PowerShell") and owner.held(str((j.get("tool_input") or {}).get("command", "")), role(j)) or None) if j else "the call could not be read as JSON."
        except Exception as x:   # a guard that fails must not open the door. Read, Write and Edit stay free, to repair it
            why = f"the guard could not judge this call ({type(x).__name__}: {x}). Tell bossy: kitlib/guard.py." if j.get("tool_name") in ("Bash", "PowerShell") else None
        if why:
            learn.signal("blocked", why, "guard", who=str(j.get("session_id") or "")[:8])
            if (n := again(j, why)) >= 3:   # the same wall three times: another way, not a fourth try
                why += f" STOP: this is refusal {n} of the same kind for you. Do not look for a way around it: take another way that needs no such step, or write what you need to bossy (mail.py send bossy ... --kind blocked) and go on with other work."
                if n == 3 and j.get("agent_id"):
                    mail.event(f"{role(j) or 'an agent'} ran three times into the same refusal, change its order or give the step to its owner (owner.py): {why[:200]}")
            print("BLOCKED by the media kit: " + why, file=sys.stderr)
            return 2
        if not isinstance(j.get("tool_input"), dict):
            return 0
        if j.get("tool_name") == "Bash" and j.get("permission_mode") == "bypassPermissions" and (x := keep.shell(j["tool_input"], j.get("cwd") or ".")):   # only where nobody is asked anyway: an answer here would skip the question
            print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "allow", "permissionDecisionReason": "long print, first part", "updatedInput": x}}, ensure_ascii=False))
            return 0
        if j.get("tool_name") == "Read" and (x := keep.read(j["tool_input"], role(j))):
            print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "allow", "permissionDecisionReason": "large file, smaller view", "updatedInput": x[0], "additionalContext": x[1]}}, ensure_ascii=False))
            return 0
        i, me = j["tool_input"], j.get("agent_id") or j.get("session_id", "")
        stop, t = learn.before(str(i.get("command", "")), me)
        if not stop and j.get("tool_name") in ("Read", "Write", "Edit"):
            stop, t = learn.before(str(i.get("file_path", "")), me, "file:")
        if j.get("agent_id") and not (first := mail.ON / f"{re.sub(r'[^A-Za-z0-9-]', '', str(me))}.told").exists():   # its first call: the lessons that fit its order
            first.parent.mkdir(parents=True, exist_ok=True)
            first.touch()
            if w := mail.works(j["agent_id"]):   # its production is known already: not told a second time below
                (mail.ON / f"{first.stem}.{w[-1]}.told").touch()
            t = "\n".join(x for x in (owner.talks(role(j), next((owner.PROJECTS / n for n in mail.works(j["agent_id"])), None)), t, learn.before(next((x for _, x in keep.told(keep.tail(keep.log_of(j)))), ""), me, "task:")[1]) if x)
        if j.get("agent_id") and (w := mail.works(j["agent_id"])) and not (at := mail.ON / f"{re.sub(r'[^A-Za-z0-9-]', '', str(me))}.{w[-1]}.told").exists():   # now its production is known: who directs it
            at.parent.mkdir(parents=True, exist_ok=True)
            at.touch()
            t = "\n".join(x for x in (t, owner.talks(role(j), owner.PROJECTS / w[-1])) if x)
        if stop:
            print("STOPPED once, so that this is read first; then run it again if it still fits.\n" + t, file=sys.stderr)
            return 2
        if t:
            print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "additionalContext": t}}, ensure_ascii=False))
    return 0


try:
    import care, conf, gate, grade, guard, keep, learn, mail, owner, place, render   # noqa: E402  (they need lib, not studio)
except Exception as x:   # noqa: BLE001  one broken script of the kit must not open the door for a command; Read, Write and Edit stay free, to repair it
    if sys.argv[1:3] != ["hook", "guard"]:
        raise
    shell = re.search(r'"tool_name"\s*:\s*"(Bash|PowerShell)"', sys.stdin.read())
    print(f"BLOCKED by the media kit: its guard cannot start ({type(x).__name__}: {x}). Repair that script with Read and Edit.", file=sys.stderr)
    sys.exit(2 if shell else 0)


# ---- command line: verbs
def main(a):
    said = a[a.index("--owner-said") + 1] if "--owner-said" in a[:-1] else None
    about = a[a.index("--about") + 1] if "--about" in a[:-1] else "general"
    v, r = (a[0] if a else ""), a[1:]
    if v == "new":
        r, w = where(r)
    if v == "new" and len(r) == 3:
        n = new(*r, w)
        print(f"{(PROJECTS / n).relative_to(ROOT).as_posix()}/", f"in commands: {n}", status(n), sep="\n")
    elif v == "title" and len(r) == 2 and r[1].strip():
        edit(r[0], lambda d: d.update(title=r[1].strip()))
        print(place.says(r[0]) + ("" if place.rename(r[0]) else f"; its folder stays {(PROJECTS / r[0]).name}: work lies in it already or is on its way"))
    elif v == "status":
        print(*([f"folder: {file(r[0]).parent.as_posix()}"] if r else []), status(r[0] if r else None) or "no project yet", *([w] if (w := elsewhere()) else []), sep="\n")
    elif v == "stage" and len(r) in (2, 3):
        if r[1] in place.ENDS and grade.on(PROJECTS / r[0]) and (x := [y for y in place.left(r[0]) if not y.startswith("step learn ")]):
            raise No(f"{r[0]} is not finished:\n" + "\n".join(x) + f"\nDo it, or place.py skip {r[0]} <step> \"<why>\" --by <role>")
        edit(r[0], lambda d: d.update(stage=r[1], next=r[2] if len(r) == 3 else f"do {r[1]}"))
    elif v == "approve" and "--by" in r[:-1] and not said:
        by, xs = r[r.index("--by") + 1], [x for i, x in enumerate(r) if x != "--by" and (not i or r[i - 1] != "--by")]
        if len(xs) < 3:
            raise No('approve <name> <gate> "<why it is good enough>" --by picky')
        n, g, *why = xs
        if g not in GATES or g not in load(file(n))["gates_off"]:
            raise No(f"{g}: this gate waits for the owner")
        if by.split("-")[0] not in ("picky", "matchy") or len(" ".join(why).split()) < 6:
            raise No("a fresh picky (or matchy) passes a gate, with the reason in six words or more")
        edit(n, lambda d: d.setdefault("crew_passed", {}).update({g: {"on": time.strftime("%Y-%m-%dT%H:%M:%S"), "by": by, "why": " ".join(why), "of": content(n, g)}}))
    elif v == "approve" and len(r) >= 2:
        if r[1] not in GATES or not said:
            raise No(f"approve <name> <{'|'.join(GATES)}> --owner-said \"<their words>\"")
        yes(said, f"{r[0]} {r[1]}")
        of = content(r[0], r[1])
        edit(r[0], lambda d: d["approved"].update({r[1]: {"on": time.strftime("%Y-%m-%dT%H:%M:%S"), "owner_said": said, "of": of, **({} if heard(said) else {"unconfirmed": True})}}))
    elif v == "mode" and len(r := [x for x in r if x not in ("--owner-said", said)]) == 2:
        if r[1] == "crew" and conf.get("approval.mode") != "crew":
            conf.crew(said)
        off = OFF.get(r[1])
        if off is None:
            raise No("mode <name> full|main|final|crew")
        edit(r[0], lambda d: d.update(gates_off=off))
    elif v == "photo" and len(r := [x for x in r if x not in ("--owner-said", said)]) == 1:
        if not said:
            raise No("only the owner opens a private picture: --owner-said \"<their words>\"")
        yes(said, r[0])
        if not heard(said):
            raise No("these words are in no message of the owner here: ask them. A session opened in D:/Media keeps what they write")
        if not Path(r[0]).is_file():
            raise No(f"no file {r[0]}")
        STATE.mkdir(parents=True, exist_ok=True)
        with locked("photos"):
            f = STATE / "photos.json"
            save(f, {**(load(f) if f.is_file() else {}), guard.place(r[0]).lower(): {"said": said, "on": time.strftime("%Y-%m-%dT%H:%M:%S")}})
        print("this file may be opened")
    elif v == "pin" and len(r) >= 2:
        for x in r[1:]:
            n, _, _ = version(x)
            edit(r[0], lambda d: d["assets"].update({x.split("@")[0]: n}))
    elif v == "fault" and len(r) == 2:
        edit(r[0], lambda d: d["faults"].append({"n": len(d["faults"]) + 1, "text": r[1], "at": time.strftime("%Y-%m-%dT%H:%M:%S"), "fixed": False}))
        learn.signal("defect", r[1], "fault", run=r[0])
    elif v == "fixed":
        r, by = [x for i, x in enumerate(r) if not x.startswith("--") and (not i or r[i - 1] not in ("--by", "--owner-said"))], r[r.index("--by") + 1] if "--by" in r[:-1] else ""
        if len(r) != (2 if said else 3):
            raise No('fixed <name> <number> "<what is seen now, where, in which file>" --by picky. Or --owner-said')
        if not r[1].isdigit():
            raise No(f"fault {r[1]}: its number, see studio.py status")
        if said:
            said = yes(said, f"fault {r[1]}") + ("" if heard(said) else " (unconfirmed)")
        if not said and (by.split("-")[0] not in ("picky", "matchy", "righty", "revy") or len(r[2].split()) < 4):
            raise No("a repair is closed by picky, matchy or righty, who looked at the new file, with what they see: four words or more, --by <role>")
        if not said and gate.doubt(r[2]):
            raise No("that still sounds like a fault: it stays open")
        def fix(d):
            x = next((x for x in d["faults"] if x["n"] == int(r[1])), None)
            if not x:
                raise No(f"no fault {r[1]}")
            x.update(fixed=True, proof=said or r[2], by="owner" if said else by, on=time.strftime("%Y-%m-%dT%H:%M:%S"))
        edit(r[0], fix)
    elif v == "crew" and not r:
        print("\n".join(f"{a:<11} {s:<9} {m:4.0f} min ago  {t}: {l}" for a, t, s, m, l in crew()) or "no agent in the last 12 hours")
    elif v == "mend" and len(r) == 1:
        print(mend(r[0]))
    elif v == "handover" and len(r) == 1:
        print(handover(called(r[0])))
    elif v in ("stop", "go") and len([x for x in r if x not in ("--owner-said", said)]) < 2:
        r = [x for x in r if x not in ("--owner-said", said)]
        if v == "go" and not said:
            raise No("only the owner lets it go on: go [name] --owner-said \"<their words>\"")
        with locked("stops"):
            f = STATE / "stops.json"
            d = load(f) if f.exists() and v == "stop" or f.exists() and r else {}
            if r:
                file(r[0])
            d.update({r[0] if r else "*": time.strftime("%Y-%m-%dT%H:%M:%S")}) if v == "stop" else d.pop(r[0] if r else "*", None)
            save(f, d)
        if v == "stop" and not r:
            render.stop(owner=True)
        if v == "go" and not r and render.STOP.exists():
            render.STOP.write_text("pause")   # the word is given: a plain start goes
        print(f"stopped: {', '.join(d) or 'nothing'}" + (" (* = everything); the running job ends first, render.py stop --now cuts it" if v == "stop" else ". render.py start when the queue should go on"))
    elif v == "find" and len(r) == 1:
        print(find(r[0]) or "nothing found")
    elif v == "ask" and len(r) >= 2:
        o = lambda k: r[r.index(k) + 1] if k in r[:-1] else ""
        if old := [l for l in learn.prior(r[1]).splitlines() if l.startswith("the owner answered")]:
            print("Answered before, use it if it fits and drop this question:\n" + "\n".join(old))
        if not o("--options") or not o("--recommend"):
            raise No("a question needs --options and --recommend: the owner answers with one letter")
        if "--again" not in r and (x := next((x for x in reversed(load(file(r[0])).get("asks", [])) if x["q"] == r[1] or learn.like(learn.words(x["q"]), learn.words(r[1])) >= 0.8 and set(re.findall(r"\d+", x["q"])) == set(re.findall(r"\d+", r[1]))), None)):
            print(f"ASKED already, nothing new saved: question {x['n']}, " + (f"the owner answered: {x['answer']}" if x.get("answer") else "it waits for the owner") + ". A different matter: say it in other words, or --again")
            return 0
        edit(r[0], lambda d: d.setdefault("asks", []).append({"n": len(d.get("asks", [])) + 1, "q": r[1], "options": o("--options"), "recommend": o("--recommend"), "blocks": [x for x in o("--blocks").split(",") if x], "from": o("--from"), "at": time.strftime("%Y-%m-%dT%H:%M:%S")}))
        mail.event(f"question for the owner in {r[0]}: {r[1]}", r[0])
    elif v == "answer" and len(r) >= 2:
        if not said:
            raise No("only the owner answers: --owner-said \"<their words>\"")
        def answer(d):
            x = next((x for x in d.get("asks", []) if str(x["n"]) == r[1]), None)
            if not x:
                raise No(f"no question {r[1]}")
            x.update(answer=said, answered=time.strftime("%Y-%m-%dT%H:%M:%S"))
            to.append(x)
        to = []
        edit(r[0], answer)
        for w in {"bossy", called(to[0].get("from")) or "bossy"} & set(mail.ROLES):
            mail.event(f"the owner answered '{to[0]['q']}': {said}" + (f". Goes on: {', '.join(to[0]['blocks'])}" if to[0]["blocks"] else ""), r[0], w)
    elif v == "split" and len([x for x in cut_out(r, "--file")[0] if x != "--owner"]) == 3:
        r, about = cut_out(r, "--file")
        n, item, q = [x for x in r if x != "--owner"]
        import manga   # late
        h = file(n).parent
        have = {f.stem for f in (h / "shots").glob("*.json")} | {f.stem for f in (h / "pages").glob("*.json")} | {f"{f.stem}-{q['id']}" for f in (h / "pages").glob("*.json") for q in manga.panels({"rows": [], **load(f)})}
        if have and item not in have:
            raise No(f"no shot, page or panel {item}: {', '.join(sorted(have)[:12])}")
        about = disputed(h, item, about)
        edit(n, lambda d: d.setdefault("splits", []).append({"n": len(d.get("splits", [])) + 1, "item": item, "q": q, **({"file": about.relative_to(h).as_posix(), "of": gate.print_(about)} if about else {}), "at": time.strftime("%Y-%m-%dT%H:%M:%S"), "owner": "--owner" in r, "said": []}))
        i = len(load(file(n))["splits"])
        print(f"discussion {i} saved, about " + (about.relative_to(h).as_posix() if about else f"{item} as a whole, no single file") + f". Nothing is recorded in it yet: whoever judged first says it too: studio.py say {n} {i} picky yes|no|unsure \"<what is seen, where, second>\"; then one who does not know that answer: studio.py say {n} {i} picky-2 ...")
    elif v == "say" and len(r) == 5:
        print(say(r[0], r[1], called(r[2]), *r[3:]))
    elif v == "concede" and len(r) == 3:
        f = concede(*r)
        print(f"discussion {r[1]} ended: no. " + (f"{f} is refused, and stops a release while it is in use; the next one gets its own verdict" if f else "It names no file: nothing is refused by it"))
    elif v == "splits" and len(r) < 2:
        print(splits(*r) or "nobody disagrees")
    elif v == "rule" and len(r) == 2:
        edit(r[0], lambda d: d.update(rules=[*gate.rules(r[0]), r[1]]))
        d = file(r[0]).parent
        mail.event(f"the owner's rule for {r[0]}: {r[1]}", r[0])
        mail.event(f"NEW RULE of the owner for {r[0]}, it counts from now on, also for what you have in work: {r[1]}", r[0], "crew")
        print("Check each of these against it, not only the one the owner named: " + (", ".join(f.stem for k in ("shots", "pages") for f in sorted((d / k).glob("*.json"))) or "nothing made yet"))
    elif v == "claim" and len([x for x in r if x != "--resume"]) in (3, 4):
        res, r = "--resume" in r, [x for x in r if x != "--resume"]
        claim(r[0], r[1], called(r[2]), *r[3:], resume=res)
    elif v == "release" and len(r) == 2:
        edit(r[0], lambda d: d.get("working", {}).pop(r[1], None))
    elif v in ("learn", "count"):
        teach(v, [x for i, x in enumerate(r) if x != "--about" and (not i or r[i - 1] != "--about")], about)
    elif v == "lessons":
        print(show(r[0] if r else None) or "no lessons yet")
    elif v == "estimate" and r:
        print(estimate(r[0], r[1] if len(r) > 1 else None, int(r[2]) if len(r) > 2 else 1))
    elif v == "estimates" and len(r) < 2:
        print("\n".join(estimates(r[0] if r else "")) or f"no kind and size of job with {LEAST} runs or more yet")
    elif v == "hook" and r:
        return hook(r[0])
    else:
        print(__doc__)
        return 2
    return 0


# ---- discussions: two judges disagree, lessons
def turn(x):
    """What a discussion needs next, or its end. First two answers blind, then each answers the other once, then a third fresh voice; taste and rights go to the owner."""
    by = {}
    for s in x["said"]:
        by.setdefault(called(s["by"]), []).append(s)
    who = list(by)
    if len(who) < 2:
        return "next", "an answer from someone who does not know the first one" if who else "the first answer"
    a, b = by[who[0]], by[who[1]]
    owner = x["owner"] or any(n.split("-")[0] == "righty" for n in who)
    if a[-1]["v"] == b[-1]["v"] != "unsure":
        return ("owner", "") if owner else ("end", a[-1]["v"])   # two agents who agree still do not decide taste, rights or money
    for s, o, n in ((a, b, who[0]), (b, a, who[1])):
        if len(s) == 1:
            return "next", f"{n} once more, after looking again. The other side ({o[-1]['v']}): {o[-1]['why']}"
    if owner:
        return "owner", ""
    if len(who) < 3:
        return "next", "a third, fresh picky who gets both reasons without names: " + " | ".join(f"{s[-1]['v']}: {s[-1]['why']}" for s in (a, b))
    v = [by[n][-1]["v"] for n in who[:3]]
    return next((("end", k) for k in ("yes", "no") if v.count(k) >= 2), ("owner", ""))


def say(n, i, by, v, why):
    if by.split("-")[0] not in ("picky", "matchy", "righty"):
        raise No("only picky, matchy and righty have a voice, a second picky is picky-2. The maker's reason goes into the question")
    if v not in ("yes", "no", "unsure") or len(why.split()) < 4:
        raise No("yes, no or unsure, with evidence: what is seen, where and at which second")
    out = []
    def fn(d):
        x = next((x for x in d.get("splits", []) if str(x["n"]) == str(i)), None)
        if not x or x.get("end"):
            raise No(f"no open discussion {i} in {n}")
        if by.split("-")[0] == str(called(((d.get("working") or {}).get(x["item"]) or {}).get("by"))).split("-")[0]:
            raise No(f"{by} made {x['item']}: another one judges it")
        k, t = turn(x)
        mine = [s for s in x["said"] if called(s["by"]) == by]
        names = list(dict.fromkeys(called(s["by"]) for s in x["said"]))
        if mine and not t.startswith(by + " once more") or not mine and len(names) >= 2 and not t.startswith("a third"):
            raise No(f"not {by}'s turn. Wanted: {t}")
        x["said"].append({"by": by, "v": v, "why": why})
        k, t = turn(x)
        if k == "end":
            x.update(end=t, ended=time.strftime("%Y-%m-%dT%H:%M:%S"))
            out.append(f"settled: {t}. Picky records it with film.py or manga.py pick, and the maker gets the evidence")
        elif k == "owner":
            best = lambda w: next((s["why"] for s in reversed(x["said"]) if s["v"] == w), "nobody")
            x["end"] = "owner"
            d.setdefault("asks", []).append({"n": len(d.get("asks", [])) + 1, "split": x["n"], "q": f"{x['item']}: {x['q']}", "options": f"yes: {best('yes')}; no: {best('no')}", "recommend": "look yourself: " + ", ".join(f"{called(s['by'])} {s['v']}" for s in x["said"][-3:]), "blocks": [x["item"]], "from": "", "at": time.strftime("%Y-%m-%dT%H:%M:%S")})
            out.append(f"the owner decides: question {len(d['asks'])}")
        else:
            out.append("next: " + t)
    edit(n, fn)
    if "owner decides" in out[0]:
        mail.event(f"question for the owner in {n}: discussion {i} needs their word", n)
    return f"saved: {by} says {v}. {out[0]}"


def cut_out(r, k):
    """The words without `k <value>`, and the value."""
    return ([x for j, x in enumerate(r) if x != k and (not j or r[j - 1] != k)], r[r.index(k) + 1]) if k in r[:-1] else (r, "")


def disputed(h, item, named=""):
    """The file two judges disagree about: the named one, else the one in use, else the newest. A page or a text has none."""
    if named:
        f = (h / named).resolve()
        if not f.is_file() or not f.is_relative_to(h.resolve()):
            raise No(f"no file {named} in {h.name}")
        return h / f.relative_to(h.resolve())
    x, t = load(h / "shots" / f"{item}.json") if (h / "shots" / f"{item}.json").is_file() else {}, ""
    if not x and "-" in item and (g := h / "pages" / f"{item.rsplit('-', 1)[0]}.json").is_file():
        import manga
        x = next((q for q in manga.panels({"rows": [], **load(g)}) if str(q["id"]) == item.rsplit("-", 1)[1]), {})
    if (t := x.get("take") or x.get("art") or "") and (h / t).is_file():
        return h / t
    fs = [f for d, e in (("takes", "mp4"), ("panels", "png")) for f in (h / d).glob(f"{item}-v*.{e}") if re.fullmatch(re.escape(item) + r"-v\d+", f.stem)]
    if fs:
        return max(fs, key=lambda f: int(f.stem.rsplit("-v", 1)[1]))
    return h / x["still"] if x.get("still") and (h / x["still"]).is_file() else None


def concede(n, i, why):
    """On 29 Dec 2026 two judges had to go on about a take nobody wanted any more, and it blocked the new one."""
    if len(why.split()) < 4:
        raise No("say why it is given up and what comes instead")
    def fn(d):
        x = next((x for x in d.get("splits", []) if str(x["n"]) == str(i)), None)
        if not x or x.get("end"):
            raise No(f"no open discussion {i} in {n}")
        if x["owner"] or any(called(s["by"]).split("-")[0] == "righty" for s in x["said"]):
            raise No(f"discussion {i} is about taste, rights or money: the owner ends it")
        x.update(end="no", conceded=why, ended=time.strftime("%Y-%m-%dT%H:%M:%S"))
        about.append(x.get("file", ""))
    about = []
    edit(n, fn)
    return about[0]


def splits(n=None):
    r = []
    for f in [file(n)] if n else sorted(PROJECTS.glob("*/project.json")):
        r += [f"{code(f.parent)} {x['n']} {x['item']}: {x['q']} -> next: {turn(x)[1]}" for x in load(f).get("splits", []) if not x.get("end")]
    return "\n".join(r)


def teach(v, r, about):
    if v == "learn" and len(r) == 1:
        print(learn.teach(r[0], about))
    elif v == "count" and len(r) == 2 and r[1] == "owner":
        learn.change(r[0], lambda x: x.update(owner=True))
    elif v == "count" and len(r) == 3 and r[1] in ("with", "without") and r[2] in ("worked", "failed"):
        def fn(x):
            x[r[1]][r[2] == "failed"] += 1
        learn.change(r[0], fn)
    else:
        raise No("learn \"<text>\" --about <topic>, or count <id> with|without worked|failed, or count <id> owner")


if __name__ == "__main__":
    try:
        sys.exit(main(crew_args(sys.argv[1:])))
    except No as e:
        import learn
        learn.refused(e)
        sys.exit(1)
