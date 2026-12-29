"""care: disk, leftovers and the kit's own files.
Usage: python -X utf8 care.py disk            free space and what takes it
       python -X utf8 care.py clean [--yes]   leftovers only (lists them; --yes deletes). Never projects, library, models
       python -X utf8 care.py desk <production|kit> <role> "<what for>"     the one place for trials, crops, masks, notes and scripts of a piece of work; prints the folder
       python -X utf8 care.py tree [--index]     what lies where it does not belong; --index: every desk with purpose, size and age (also written to .runtime/work/INDEX.md)
       python -X utf8 care.py old <file in projects>    earlier states of a shot, page, script or cut, kept by themselves
       python -X utf8 care.py health          is the whole setup well: state files, plans, settings, hooks (do they arrive?), programs, models, queue, disk; each problem with its cure
       python -X utf8 care.py grew [days]     what the last days put on the disk, by production, and when it is full at this pace
       python -X utf8 care.py lint            the kit's files: scripts compile, JSON reads, named files and commands exist, sizes, secrets
       python -X utf8 care.py spoil <script> <test> [<n>]      on copies: switches off each refusal of a script, one at a time, n at most (24), and runs that test file; what nobody notices has no test
       python -X utf8 care.py change          what is new in the kit since the last saved state: files, and the whole change as one file for revy
       python -X utf8 care.py reviewed clean|"<fault; fault>" --by revy --state <what change printed>     the answer of a second reader who did not write the change
       python -X utf8 care.py save "<title>" ["<more>"]     keeps the change in the kit's git: only when revy found this exact state clean, lint passes and so do the tests of the areas it touches (kitlib/tests/pick.py). Uploads nothing
Files: reads the whole kit; writes .state/wip (snapshots), .state/reviews.jsonl, .runtime/work (desks, INDEX.md, kit/kit-change.diff), the kit's git.
Exit codes: 0 ok, 1 problems, 2 usage.
Sections: L34-71 disk · L72-108 snapshots · L109-248 lint · L249-275 spoil · L276-346 save · L347-425 health · L426-462 grew · L463-508 desks · L509-559 command
line"""
import ast, builtins, json, os, re, shutil, subprocess, symtable, sys, time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import conf   # noqa: E402
import craft   # noqa: E402
from lib import No, PROJECTS, ROOMS, ROOT, WORK, broken, code, lines, owned, load, locked, who as called, crew_args   # noqa: E402

KIT = Path(os.environ.get("MEDIA_KIT", ROOT / ".claude" if "MEDIA_ROOT" in os.environ else Path(__file__).resolve().parents[1]))   # the kit this file belongs to, also in a working copy
STATE = Path(os.environ.get("MEDIA_STATE", ROOT / ".claude" / ".state"))
STOP = 25   # GB free: start nothing big; the first warning: conf disk.warn
DAY = 86400
LEFT = [(ROOT / ".comfyui" / "temp", 1), (ROOT / ".comfyui" / "output", 7), (ROOT / ".comfyui" / "input" / "kit", 14)]   # folder, days kept
CAPS = {"CLAUDE.md": 3300, "ROUTER.md": 3400, "MAP.md": 5000, "agents": 3000, "skills": 3900}   # characters: what every session or agent carries


# ---- disk: free space, leftovers
def size(p):
    return sum(f.stat().st_size for f in p.rglob("*") if f.is_file() and not f.is_symlink()) if p.is_dir() else p.stat().st_size


def free():
    return shutil.disk_usage(ROOT).free / 1e9


def warning():
    f = free()
    return "" if f > conf.get("disk.warn") else f"Disk: {f:.0f} GB free" + (", start nothing big" if f < STOP else "") + ": care.py disk, then ask the owner what may go."


def leftovers():
    out, now = [], time.time()
    for d, days in LEFT:
        for f in d.rglob("*") if d.exists() else []:
            if f.is_file() and now - f.stat().st_mtime > days * DAY and not f.name.startswith("_") and ".git" not in f.parts:
                out.append(f)
    for f in (STATE / "queue").glob("*.json") if (STATE / "queue").exists() else []:
        if f.stem.isdigit() and now - f.stat().st_mtime > 30 * DAY and (j := load(f))["state"] == "done":   # seeds and try limits need the record while the production exists
            out += [x for x in ([f.with_suffix(".log")] if j["project"] and (PROJECTS / j["project"]).exists() else [f, f.with_suffix(".log")]) if x.exists()]
    return out


def clean(yes):
    fs = leftovers()
    print(f"{len(fs)} leftovers, {sum(f.stat().st_size for f in fs) / 1e9:.2f} GB" + (" deleted" if yes and fs else ""))
    for d in sorted({str(f.parent) for f in fs})[:12]:
        print(" ", d)
    for f in fs if yes else []:
        f.unlink(missing_ok=True)


WIP = STATE / "wip"


# ---- snapshots: earlier states of hand-written files
def snapshot(every=600, keep=30):
    """At most every 10 minutes: the hand-written files of each production that changed since the last time."""
    mark, now = WIP / "last", time.time()
    try:
        last = mark.stat().st_mtime if mark.exists() else 0
        if now - last < every:
            return 0
        WIP.mkdir(parents=True, exist_ok=True)
        mark.touch()
        n = 0
        for p in [*(d for d in PROJECTS.glob("*") if d.is_dir()), *(d for _, d in PROJECTS.twins)]:
            fs = [f for g in ("*", "shots/*", "pages/*", "sound/*", "notes/*", "work/*/*") for f in p.glob(g) if f.suffix in (".json", ".jsonl", ".md", ".txt", ".abc", ".srt", ".py") and f.stat().st_mtime >= last - 5 and f.stat().st_size < 2e6]
            to = slot(p) / time.strftime("%Y%m%d-%H%M%S", time.localtime(now))
            for f in fs:
                (to / f.relative_to(p)).parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(f, to / f.relative_to(p))
                n += 1
            for d in sorted(slot(p).glob("*-*"))[:-keep]:
                if now - d.stat().st_mtime > 30 * DAY:
                    shutil.rmtree(d, ignore_errors=True)
        return n
    except OSError:
        return 0   # a copy that fails never stops the work


def slot(p, alone=None):
    """Where the earlier states of a production lie: under its short name; while two folders have that name, each under its own folder too, so a copy never passes for the first."""
    n = code(p)
    return WIP / (n if not (n in (t for t, _ in PROJECTS.twins) if alone is None else alone) else f"{n}@{'~'.join(Path(p).relative_to(PROJECTS).parts)}")


def old(f):
    x = owned(f)
    return [y for d in sorted((d for a in (False, True) for d in slot(x[0], a).glob("*-*")), key=lambda d: (d.name, "@" in d.parent.name), reverse=True) if (y := d / x[1]).is_file()] if x and x[1] else []


# ---- lint: the kit's own files
def undefined(src):
    """Names a script uses and nobody makes where it looks for them: a NameError that compiling does not show. Python's own table of scopes decides."""
    top, all_ = symtable.symtable(src, "x", "exec"), []
    def walk(t):
        all_.append(t)
        for c in t.get_children():
            walk(c)
    walk(top)
    made = lambda s: s.is_assigned() or s.is_imported() or s.is_namespace()
    own = lambda t, s: t.get_name() == "top" and (s.is_parameter() or made(s) and not s.is_declared_global())   # Python takes a function called "top" for the file itself
    have = set(dir(builtins)) | {"__file__", "__doc__", "__name__"} | {s.get_name() for s in top.get_symbols() if made(s)} | {s.get_name() for t in all_ for s in t.get_symbols() if s.is_declared_global() and made(s)}
    return sorted({s.get_name() for t in all_ for s in t.get_symbols() if s.is_referenced() and (t is top or s.is_global() and not own(t, s)) and s.get_name() not in have})


def unmapped():
    """Every model, plugin and media operation has its place in MAP.md, so nobody searches or adds a second model for the same job."""
    if not (KIT / "MAP.md").exists():
        return []
    m, media = (KIT / "MAP.md").read_text("utf-8"), (KIT / "kitlib/media.py").read_text("utf-8")
    want = {x["repo"].split("/")[1] if "files" in x else Path(x["file"]).stem for x in json.loads((KIT / "kitlib/models.json").read_text("utf-8"))} | set(re.findall(r'"([\w.-]+)\.safetensors"', media))
    want |= set(json.loads((KIT / "setup/stack.json").read_text("utf-8"))["repos"]) - {"ComfyUI"}
    want |= {n for f in KIT.glob("comfy_nodes/*/plugin.json") for n in json.loads(f.read_text("utf-8")).get("nodes", [])}
    return [f"MAP.md: {x} is missing" for x in sorted(want) if x not in m]


PARTS = {"agents", "assets", "comfy_nodes", "craft", "kitlib", "operations", "research", "setup", "skills", "CLAUDE.md", "FEATURES.md", "MAP.md", "README.md", "ROUTER.md", "LICENSE", "settings.json"}   # what the kit is made of
OURS = {".md", ".py", ".json", ".jsonl", ".txt", ".js", ".svg", ".sh", ".lock", ".html", ".css"}   # the kinds of file a kit consists of
PICTURES = {"claude-media-crew-mark.png", "claude-media-crew-mark.svg", "claude-media-crew.svg", "dashboard-dark.png"}
KEY = re.compile(r"\b(hf_|sk-|ghp_|gho_|github_pat_|glpat-|xox[a-z]-|AIza)(?=[\w-]*\d)[A-Za-z0-9_-]{20,}|AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]*PRIVATE KEY")


def stray():
    """Files somebody's work left in the kit's own folder: it is published, and they would go out with it."""
    top = [p for p in KIT.iterdir() if p.name not in PARTS | {"kit.json", "settings.local.json", "projects", "__pycache__"} and p.name not in (".git", ".gitattributes", ".gitignore", ".github", ".state", ".runtime", ".claude") and not (p.is_dir() and not any(p.iterdir()))]
    all_ = [p for d in PARTS if (KIT / d).is_dir() for p in (KIT / d).rglob("*") if p.is_file() and "__pycache__" not in p.parts]
    in_ = [p for p in all_ if (p.name not in PICTURES if p.parent == KIT / "assets" else p.suffix.lower() not in OURS)]
    if key := [p for p in [*all_, *KIT.glob("*.md")] if p.suffix.lower() in OURS and KEY.search(p.read_text("utf-8", "replace"))]:
        return [f"{p.relative_to(KIT).as_posix()}: a key or login stands in it, and the kit is published" for p in key]
    return [f"{p.relative_to(KIT).as_posix()}: no part of the kit. It belongs into the production's work/ folder: its maker moves it" for p in (*top, *in_)]


def lint():
    import owner   # late
    bad, docs = owner.gaps() + stray(), [p for p in (KIT / "CLAUDE.md", KIT / "ROUTER.md", KIT / "MAP.md", *KIT.glob("agents/*.md"), *KIT.glob("skills/*/SKILL.md")) if p.exists()]
    scripts = {p.name: p for d in ("kitlib", "setup") for p in (KIT / d).glob("*.py")}
    verbs = {}
    for n, p in scripts.items():
        s = p.read_text("utf-8")
        try:
            u = undefined(s)
            bad += [f"{n}: unknown name {x}" for x in u]
            verbs[n] = set(re.findall(r"[a-z]+(?:-[a-z]+)*", ast.get_docstring(ast.parse(s)) or ""))
        except SyntaxError as e:
            bad.append(f"{n}: line {e.lineno}: {e.msg}")
        if not (ast_doc := s.lstrip().startswith('"""')) or "Usage:" not in s[:3500] and n != "fetch.py":
            bad.append(f"{n}: no help text at the top" if not ast_doc else f"{n}: the help has no Usage")
    for p in KIT.rglob("*.json"):
        if not {".state", ".git", ".runtime"} & set(p.parts):
            try:
                json.loads(p.read_text("utf-8"))
            except ValueError as e:
                bad.append(f"{p.relative_to(KIT)}: {e}")
    agents = {p.stem for p in KIT.glob("agents/*.md")}
    for p in docs:
        s, n = p.read_text("utf-8"), str(p.relative_to(KIT)).replace("\\", "/")
        cap = CAPS.get(n) or CAPS[n.split("/")[0]]
        if len(s) > cap:
            bad.append(f"{n}: {len(s)} characters, limit {cap}")
        for x, v in re.findall(r"`([a-z]+\.py) ([a-z]+(?:-[a-z]+)*)", s):
            if x not in scripts:
                bad.append(f"{n}: names {x}, which does not exist")
            elif v not in verbs.get(x, ()):
                bad.append(f"{n}: {x} has no command {v}")
        for x in re.findall(r"`(research/[\w-]+\.md|kitlib/[\w/.-]+|setup/[\w/.-]+)`", s):
            if not (KIT / x).exists():
                bad.append(f"{n}: {x} does not exist")
        if n.startswith(("agents/", "skills/")) and not re.match(r"---\nname: [a-z]+\ndescription: \"", s):
            bad.append(f"{n}: the head needs name and description")
    known = {c["key"] for c in craft.cards()}
    text = {n: p.read_text("utf-8") for n, p in scripts.items()}
    for p in docs:
        s, n = p.read_text("utf-8"), str(p.relative_to(KIT)).replace("\\", "/")
        bad += [f"{n}: no card {x}" for x in sorted(set(re.findall(r"`((?:" + "|".join(sorted(agents | {"bossy", "reels"})) + r")/[a-z0-9-]+)`", s))) if known and x not in known]
        for x, rest in re.findall(r"`([a-z]+\.py)([^`]*)`", s):
            bad += [f"{n}: {x} has no option {o}" for o in re.findall(r"(?<!\S)(--[a-z][a-z-]+)", rest) if x in text and o not in text[x]]
    if (KIT / "ROUTER.md").exists():
        bad += [f"ROUTER.md: no agent {x}" for x in re.findall(r"`([a-z]+)` agent", (KIT / "ROUTER.md").read_text("utf-8")) if x not in agents]
    bad += unmapped() + papers(scripts, verbs)
    if (KIT / "comfy_nodes").is_dir():
        sys.path.insert(0, str(KIT / "setup"))
        import plugin   # late: only here
        bad += [f"comfy_nodes: {x}" for n in plugin.names() for x in plugin.lint(n)]
    import heads, ops   # late: they need nothing of care
    bad += [f"operations: {x}" for x in ops.lint()]
    import links   # late
    bad += heads.lint() + (links.loose() if (KIT / "agents").is_dir() else [])
    bad += [f"craft: {x}" for x in craft.lint()]
    key = re.compile(r"(hf_[A-Za-z0-9]{30,}|(?:(?<![A-Za-z0-9])|(?<=\\[nrt]))sk-[A-Za-z0-9-]{30,}|AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]*PRIVATE KEY|eyJ[\w-]{20,}\.eyJ[\w-]{20,}|(?i:password|passwd|api_?key|secret)['\"]?\s*[:=]\s*['\"](?=[^'\"\s]*\d)[^'\"\s{}<>$]{8,}['\"])")
    for p in KIT.rglob("*"):
        if p.suffix in (".py", ".md", ".json") and not {".state", ".git", ".runtime"} & set(p.parts) and key.search(p.read_text("utf-8", "replace")):
            bad.append(f"{p.relative_to(KIT)}: holds a key or password")
    return bad


READS = 26000   # characters a role has read before it begins: CLAUDE, ROUTER, its own file, the crew skill, its order card


def papers(scripts, verbs):
    """All other texts: dead names, twins, what nobody points to, what a role must read before it starts."""
    bad = []
    rel = lambda p: p.relative_to(KIT).as_posix()
    mds = [p for p in KIT.rglob("*.md") if not {".state", ".git", ".runtime", "node_modules"} & set(p.relative_to(KIT).parts)]
    for p in (p for p in mds if p.name in ("README.md", "FEATURES.md") or p.parts[-3:-2] == ("craft",) and not p.name.startswith("_")):
        t = "\n".join(l for l in p.read_text("utf-8").splitlines() if "MISSING" not in l)   # a wish names what is not there yet
        for x, v in re.findall(r"`([a-z]+\.py) ([a-z]+(?:-[a-z]+)*)", t):
            if x in scripts and v not in verbs.get(x, ()):
                bad.append(f"{rel(p)}: {x} has no command {v}")
        for link in re.findall(r"\]\((?!https?:|#|mailto:)([^)\s]+)\)", t):
            if not (p.parent / link.split("#")[0]).exists():
                bad.append(f"{rel(p)}: {link} does not exist")
    whole = "\n".join(p.read_text("utf-8", "replace") for p in [*mds, *scripts.values()])
    bad += [f"{rel(p)}: nobody points to it" for p in mds if p.parent.name == "research" and f"{p.parent.name}/{p.name}" not in whole and p.name not in whole]
    for n, p in scripts.items():
        if n not in verbs:   # does not even compile, said above
            continue
        seen = {}
        for f in ast.parse(p.read_text("utf-8")).body:
            if isinstance(f, (ast.FunctionDef, ast.ClassDef)):
                if f.name in seen:
                    bad.append(f"{n}: {f.name} is defined in line {seen[f.name]} and again in line {f.lineno}")
                seen[f.name] = f.lineno
    size_ = lambda *ps: sum(len(p.read_text("utf-8")) for p in ps if p.is_file())
    for a in KIT.glob("agents/*.md"):
        if (n := size_(KIT / "CLAUDE.md", KIT / "ROUTER.md", a, KIT / "skills" / "crew" / "SKILL.md", KIT / "craft" / a.stem / "order.md")) > READS:
            bad.append(f"{rel(a)}: reads {n} characters before it begins, limit {READS}")
    bad += [f"{rel(p)}: names of files are small letters, numbers and -" for d in ("kitlib", "agents", "research", "assets") for p in (KIT / d).glob("*.*") if not re.fullmatch(r"[a-z0-9_.-]+", p.name)]
    return bad


# ---- spoil: does a test notice when a refusal is gone?
def spoil(script, test, most=24):
    import concurrent.futures, tempfile
    s, t = KIT / "kitlib" / script, KIT / "kitlib" / "tests" / f"test_{test}.py"
    if not s.is_file() or not t.is_file():
        raise RuntimeError(f"no {script} or no test_{test}.py")
    text = s.read_text("utf-8")
    ls = text.splitlines(keepends=True)
    at = [n for n in ast.walk(ast.parse(text)) if isinstance(n, ast.Raise)]
    at = sorted(at, key=lambda n: n.lineno)
    at = [at[k * len(at) // most] for k in range(most)] if len(at) > most else at
    def one(n):
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
            shutil.copytree(KIT, Path(d) / "kit", ignore=shutil.ignore_patterns(".git", ".state", ".runtime", "__pycache__"))
            head = ls[n.lineno - 1][:n.col_offset]   # the statement alone: "if x: raise" keeps its if
            (Path(d) / "kit" / "kitlib" / script).write_text("".join([*ls[:n.lineno - 1], head + "pass\n", *ls[n.end_lineno:]]), "utf-8")
            env = {k: v for k, v in os.environ.items() if not k.startswith("MEDIA_")}
            try:
                r = subprocess.run([sys.executable, "-X", "utf8", str(Path(d) / "kit" / "kitlib" / "tests" / t.name)], capture_output=True, timeout=240, env=env)
            except subprocess.TimeoutExpired:
                return None
            return None if r.returncode else f"{script}:{n.lineno} {ls[n.lineno - 1].strip()[:110]}"
    with concurrent.futures.ThreadPoolExecutor(4) as x:
        missed = [m for m in x.map(one, at) if m]
    return len(at), missed


# ---- save: state, change, revy, commit
def git(*a, ok=True):
    r = subprocess.run(["git", "-C", str(KIT), *a], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if ok and r.returncode:
        raise RuntimeError((r.stderr or r.stdout).strip()[-400:])
    return r.stdout.strip()


def state():
    """The exact content of the kit now: one changed letter gives another value."""
    git("add", "-A")
    return git("write-tree")


def change():
    now = state()
    if not (s := git("diff", "--cached", "--stat")):
        return "nothing changed since the last saved state"
    f = WORK / "kit" / "kit-change.diff"
    f.parent.mkdir(parents=True, exist_ok=True)
    import links   # late
    try:
        out = links.radius(git("diff", "--cached", "-U0", "--", "*.py"))
    except SyntaxError as x:   # lint names the script; the reader still gets the change
        out = [f"not known: a script cannot be read ({x})"]
    f.write_text("WHAT IT REACHES (changed function <- who uses it):\n" + ("\n".join(out) or "no function of the kit") + "\n\n" + git("diff", "--cached") + "\n", "utf-8")
    return f"{s}\nthe whole change: {f}\nstate {now[:12]}: " + verdict(now)


def verdict(now):
    r = next((r for r in reversed(lines(STATE / "reviews.jsonl")) if r["state"] == now), None)
    return "not read by a second reader yet" if not r else "clean" if r["words"] == "clean" else "faults: " + r["words"]


def reviewed(words, seen):
    now = state()
    if len(seen) < 12 or not now.startswith(seen):
        raise RuntimeError(f"the kit is no longer what you read ({seen}): care.py change again, read what is new")
    STATE.mkdir(parents=True, exist_ok=True)
    with locked("reviews"), (STATE / "reviews.jsonl").open("a", encoding="utf-8") as h:
        h.write(broken(STATE / "reviews.jsonl") + json.dumps({"state": now, "words": words, "at": time.strftime("%Y-%m-%dT%H:%M:%S")}, ensure_ascii=False) + "\n")
    return f"state {now[:12]}: {verdict(now)}"


def keep(*text):
    if not (KIT / ".git").exists() and (t := git("rev-parse", "--show-toplevel")) and Path(t).resolve() != KIT.resolve():
        raise RuntimeError(f"this is a working copy: save there, in {t}, after the sync")
    now = state()
    if not git("diff", "--cached", "--name-only"):
        return "nothing changed since the last saved state"
    if (v := verdict(now)) != "clean":
        raise RuntimeError(f"{v}. A `revy` agent who did not write it reads care.py change first; every edit after that needs a new look")
    if bad := lint():
        raise RuntimeError("lint: " + "; ".join(bad))
    import learn   # late
    told = []
    if (t := KIT / "kitlib" / "tests" / "all.sh").is_file():   # without names: the areas of this change
        r = subprocess.run(["sh", t.as_posix()], capture_output=True, text=True, encoding="utf-8", errors="replace")
        if r.returncode:
            raise RuntimeError("tests: " + ("\n".join(x for x in r.stdout.splitlines() if not x.startswith("ok "))[:3000] + r.stderr[-600:]))
        told = [x for x in r.stdout.splitlines() if x.startswith(("areas:", "NO TEST ", "UI ")) or "SECOND TRY" in x]
    if state() != now:
        raise RuntimeError("the kit changed while the tests ran")
    git("commit", "-q", *(x for t in text for x in ("-m", t)))
    return "\n".join(["saved " + git("log", "-1", "--format=%h %s"), *told, *filter(None, [learn.left()])])


TOP = {".claude": "the kit; .state = its records, .runtime = everything temporary", ".comfyui": "engine, plugins, models", "library": "characters, places, props, voices for all productions", "projects": "one folder for each production", "reference": "real works to hold ours against: for study only"}
SHELF = {".md", ".json", ".jsonl", ".txt", ".srt", ".abc"}   # loose files of a production: words and plans, never pictures or programs


# ---- health: is the whole setup well
def unread(fs):
    """Files that cannot be read as what they are: a .json as a whole, of a .jsonl each row."""
    out = []
    for f in fs:
        try:
            t = f.read_text("utf-8")
            if f.suffix == ".json":
                json.loads(t)
            elif n := sum(1 for l in t.splitlines() if l.strip() and not reads(l)):
                out.append((f, f"{n} rows cannot be read, the kit leaves them out"))
        except FileNotFoundError:   # gone in the meantime
            pass
        except (OSError, ValueError) as e:
            out.append((f, f"cannot be read ({type(e).__name__})"))
    return out


def reads(line):
    try:
        json.loads(line)
        return True
    except ValueError:
        return False


def deaf(home=None):
    """Sessions of the last day that work with the kit while none of its hooks arrives there: the owner typed, and the hook that keeps their words kept none. In December 2026 a whole night ran so: Claude Code was open in D:/ and not in D:/Media."""
    import studio   # late: it imports care
    if not conf.get("learn.owner"):
        return []
    kept_, out = {r.get("session") for r in lines(STATE / "owner.jsonl")}, []
    for f in studio.sessions(home, 24):
        if time.time() - f.stat().st_mtime > DAY or f.stem in kept_:
            continue
        said = [r["message"]["content"] for r in lines(f) if r.get("type") == "user" and not r.get("isMeta") and isinstance((r.get("message") or {}).get("content"), str)]
        if any(t.strip() and not t.lstrip().startswith(("<", "[SYSTEM")) for t in said):
            out.append(f.stem[:8])
    return out


def health(home=None):
    """(problems, each with its cure, one line that says what was looked at)"""
    import fetch, render   # late: render imports care
    bad = []
    state = [f for g in ("*.json", "*.jsonl", "queue/*.json", "context/*.json") for f in STATE.glob(g)]
    bad += [f"{f.name}: {why}" + ("" if "rows" in why else ". Put it aside (rename it), the kit begins a new one; what it knew is lost") for f, why in unread(state)]
    homes, plans = [d for d in PROJECTS.homes().values()], []
    for d in homes:
        plans += [f for g in ("*.json", "shots/*.json", "pages/*.json") for f in d.glob(g)]
    bad += [f"{code(owned(f)[0])}: {owned(f)[1]} {why}: " + (f"studio.py mend {code(owned(f)[0])}" if f.name == "project.json" else f'care.py old "{f.as_posix()}" names earlier states') for f, why in unread(plans)]
    bad += [f"two folders have the short name {n}: care.py tree" for n, _ in PROJECTS.twins]
    for k, v in conf.stored().items():   # conf.get takes the default then and says nothing
        if k not in conf.ALL:
            bad.append(f"kit.json: no setting is called {k}, it does nothing")
        elif not conf.valid(k, v):
            bad.append(f"kit.json: {k} = {v} is not allowed, {conf.get(k)} counts instead: conf.py set {k}")
    try:
        hooks = {k: [h.get("command", "") for g in v for h in g["hooks"]] for k, v in load(KIT / "settings.json")["hooks"].items()}
    except (OSError, ValueError, KeyError, TypeError):
        hooks = {}
    want = {"SessionStart": "start", "PreToolUse": "guard", "UserPromptSubmit": "owner", "PostToolUse": "tool", "PreCompact": "before", "Stop": "stop", "SubagentStop": "agent-end"}
    if lost := [k for k, w in want.items() if not any(c.endswith((f"hook {w}", "door.py") if w == "guard" else f"hook {w}") for c in hooks.get(k, []))]:
        bad.append(f"settings.json has no hook of the kit for {', '.join(lost)}: " + ("no guard, " if "PreToolUse" in lost else "") + "put the file back from the kit's git")
    if s := deaf(home):
        bad.append(f"no hook of the kit arrives in session {', '.join(s)}: no guard, no lessons, no roles there. Open Claude Code in {ROOT.as_posix()}, not in a folder above it")
    bad += [f"{t} is missing: setup.py questions" for t in ("ffmpeg", "ffprobe") if not shutil.which(t)]
    if gone := [fetch.dest(i).name for i in fetch.ITEMS if not fetch.dest(i).is_file() or not fetch.dest(i).stat().st_size]:
        bad.append(f"{len(gone)} of {len(fetch.ITEMS)} model files are missing: {', '.join(gone[:3])}{' ...' if len(gone) > 3 else ''}: fetch.py")
    if not any("queue" in str(f) for f, _ in unread(state)):
        if g := render.gone():
            bad.append(f"{g}: render.py start")
        if n := sum(j["state"] == "failed" for j in render.jobs()):
            bad.append(f"{n} failed jobs lie in the queue: render.py list, then retry or drop each")
    if w := warning():
        bad.append(w)
    return bad, f"looked at {len(state)} state files, {len(plans)} plan files of {len(homes)} productions, {len(conf.ALL)} settings, {len(hooks)} kinds of hooks, {len(fetch.ITEMS)} model files" + ("" if bad else ": all well")


# ---- grew: what the last days put on the disk
def grew(days=7):
    """Only what still lies there counts. It deletes nothing: every take is kept until the owner says otherwise."""
    import tune   # late
    since, v = time.time() - days * DAY, tune.verdicts()
    last = {}
    for r in tune.rows("jobs.jsonl"):
        for m in r.get("made") or []:
            last[str(Path(m).resolve()).lower()] = v.get(r.get("id"))   # the job that made it last counts
    rows, all_ = [], 0
    from lib import own
    for n, d in PROJECTS.homes().items():
        x = {"all": 0, "new": 0, "refused": 0, "work": 0}
        for f in own(d):
            try:
                s = f.stat()
            except OSError:
                continue
            x["all"] += s.st_size
            x["new"] += s.st_size * (s.st_mtime > since)
            x["refused"] += s.st_size * (last.get(str(f.resolve()).lower()) is False)
            x["work"] += s.st_size * (f.relative_to(d).parts[0] == "work")
        rows.append((n, x))
        all_ += x["new"]
    for n, d in (("library", ROOT / "library"), ("models", ROOT / ".comfyui" / "models"), ("ComfyUI's own output", ROOT / ".comfyui" / "output"), ("trials of the kit", WORK)):
        fs = [f.stat() for f in d.rglob("*") if f.is_file()] if d.is_dir() else []
        new = sum(s.st_size for s in fs if s.st_mtime > since)
        all_ += new
        if new:
            rows.append((n, {"all": sum(s.st_size for s in fs), "new": new, "refused": 0, "work": 0}))
    gb = lambda b: f"{b / 1e9:.1f} GB" if b >= 1e8 else f"{b / 1e6:.1f} MB"
    out = [f"{n}: {gb(x['new'])} new, {gb(x['all'])} in all" + (f", refused takes {gb(x['refused'])}" if x["refused"] else "") + (f", trials (work/) {gb(x['work'])}" if x["work"] else "") for n, x in sorted(rows, key=lambda r: -r[1]["new"]) if x["new"] or x["refused"]]
    room, pace = free() - STOP, all_ / 1e9 / days
    end = f"{gb(all_)} new in {days} days" + (f"; at this pace the queue stops for lack of room in {room / pace:.0f} days" if pace > 0.05 and 0 < room / pace < 366 else "")
    return "\n".join([*out, end, "Refused takes and trials go only when the owner says so."])


# ---- desks: a place for every file
def desk(whose, role, what):
    """One folder for each piece of work, with its purpose, so nobody has to guess later what may go."""
    slug = "-".join(re.findall(r"[a-z0-9]+", what.lower())[:5])
    if whose != "kit" and not (re.fullmatch(r"[\w-]+", whose) and (PROJECTS / whose).is_dir()):
        raise No(f"desk <production or kit>: no production {whose}")
    if not re.fullmatch(r"[a-z][a-z0-9-]*", role) or not slug:
        raise No("desk <production|kit> <role> \"<what for, in English>\"")
    d = (WORK / "kit" if whose == "kit" else PROJECTS / whose / "work") / f"{role}-{slug}"
    d.mkdir(parents=True, exist_ok=True)
    if not (d / "ABOUT.json").exists():
        (d / "ABOUT.json").write_text(json.dumps({"for": what, "role": role, "of": whose, "on": time.strftime("%Y-%m-%d %H:%M")}, ensure_ascii=False) + "\n", "utf-8")
    return d


def desks():
    """[(folder, purpose, GB, days since its last change)]"""
    out = []
    for d in sorted(x for g in [*(WORK.iterdir() if WORK.is_dir() else []), *PROJECTS.glob("*/work")] if g.is_dir() for x in g.iterdir() if x.is_dir()):
        fs = [f.stat() for f in d.rglob("*") if f.is_file()]
        a = d / "ABOUT.json"
        out.append((d, load(a).get("for", "") if a.is_file() else "NOBODY SAID WHAT FOR", sum(s.st_size for s in fs) / 1e9, (time.time() - max([s.st_mtime for s in fs] or [d.stat().st_mtime])) / DAY))
    return out


def index():
    t = "# Desks: temporary work, newest first\n\n| Folder | For | GB | Days old |\n|---|---|---|---|\n" + "".join(f"| {d.relative_to(ROOT).as_posix()} | {w} | {g:.2f} | {n:.0f} |\n" for d, w, g, n in sorted(desks(), key=lambda x: x[3]))
    if t.count("\n") > 4 or WORK.is_dir():
        WORK.mkdir(parents=True, exist_ok=True)
        (WORK / "INDEX.md").write_text(t, "utf-8")
    return t


def tree():
    """What lies where it does not belong."""
    out = [f"{x.name}: not one of the folders of {ROOT.as_posix()} ({', '.join(TOP)})" for x in sorted(ROOT.iterdir()) if x.name not in TOP]
    ps = sorted(d for d in PROJECTS.glob("*") if d.is_dir())
    for p in ps:
        out += [f"{x.relative_to(ROOT).as_posix()}: " + ("no folder of a production: " + ", ".join(sorted(ROOMS)) if x.is_dir() else "loose file: pictures, sounds and scripts go into their folder") for x in sorted(p.iterdir()) if x.name != ".name" and (x.name not in ROOMS and not any(x == q or x in q.parents for q in ps) if x.is_dir() else x.suffix not in SHELF)]
    out += [f"two folders have the short name {n}: {' and '.join(sorted(x.relative_to(ROOT).as_posix() for x in (PROJECTS.seen[n], d)))}. No command works on either: give the project.json of the copy another \"name\", or take the copy out of projects/" for n, d in PROJECTS.twins]
    if WORK.is_dir():
        out += [f".runtime/work/{x.name}: loose, care.py desk gives it a place" for x in sorted(WORK.iterdir()) if x.is_file() and x.name != "INDEX.md"]
        out += [f"{d.relative_to(ROOT).as_posix()}: nobody said what for (ABOUT.json)" for d, w, _, _ in desks() if w.startswith("NOBODY") and d.parent.name != "study" and d.name not in ("boards", "image", "video", "audio", "voice", "sfx", "song")]
    return out


# ---- command line: verbs
def main(a):
    if len(a) == 4 and a[0] == "desk":
        print(desk(a[1], called(a[2]), a[3]).as_posix())
    elif a in (["tree"], ["tree", "--index"]):
        t = tree()
        print(index() if len(a) == 2 else "\n".join(t) or "everything is in its place")
        return 1 if t and len(a) == 1 else 0
    elif a == ["disk"]:
        print(f"{free():.0f} GB free on {ROOT.drive or ROOT}")
        for n in (".comfyui/models", ".comfyui/.venv", ".comfyui/output", ".comfyui/temp", "projects", "library", ".claude/.runtime/work"):
            if (ROOT / n).exists() and (s := size(ROOT / n)) > 1e8:
                print(f"{s / 1e9:7.1f} GB  {n}")
    elif a and a[0] == "clean":
        clean("--yes" in a)
    elif len(a) == 2 and a[0] == "old":
        print("\n".join(map(str, old(a[1]))) or "no earlier state kept")
    elif a == ["change"] or a[:1] == ["reviewed"] and len(a) == 6 and a[2] == "--by" and a[4] == "--state" or a[:1] == ["save"] and len(a) > 1:
        try:
            if a[0] == "reviewed" and a[3] != "revy":
                raise RuntimeError("--by revy: the one who wrote a change does not pass it")
            print(change() if a[0] == "change" else reviewed(a[1], a[5]) if a[0] == "reviewed" else keep(*a[1:]))
        except RuntimeError as e:
            print("NO:", e)
            return 1
    elif a[:1] == ["spoil"] and len(a) in (3, 4):
        try:
            n, missed = spoil(a[1], a[2], int(a[3]) if len(a) == 4 else 24)
        except RuntimeError as e:
            print("NO:", e)
            return 1
        print(f"{n} refusals switched off, {n - len(missed)} noticed", *(f"NOBODY NOTICED {m}" for m in missed), sep="\n")
        return 1 if missed else 0
    elif a == ["health"]:
        bad, seen = health()
        print(*(f"PROBLEM {b}" for b in bad), seen, sep="\n")
        return 1 if bad else 0
    elif a[:1] == ["grew"] and (len(a) == 1 or len(a) == 2 and a[1].isdigit() and int(a[1])):
        print(grew(int(a[1]) if len(a) == 2 else 7))
    elif a == ["lint"]:
        bad = lint()
        print("\n".join(f"PROBLEM {b}" for b in bad) or "kit files OK")
        return 1 if bad else 0
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(crew_args(sys.argv[1:])))
