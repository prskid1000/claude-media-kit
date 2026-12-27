"""care: disk, leftovers and the kit's own files.
Usage: python -X utf8 care.py disk            free space and what takes it
       python -X utf8 care.py clean [--yes]   leftovers only (lists them; --yes deletes). Never projects, library, models, archive
       python -X utf8 care.py old <file in projects>    earlier states of a shot, page, script or cut, kept by themselves
       python -X utf8 care.py lint            the kit's files: scripts compile, JSON reads, named files and commands exist, sizes, secrets
Exit codes: 0 ok, 1 problems, 2 usage."""
import ast, builtins, json, os, re, shutil, sys, time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import conf   # noqa: E402
from lib import PROJECTS, ROOT, load   # noqa: E402

KIT = Path(os.environ.get("MEDIA_KIT", ROOT / ".claude"))
STATE = Path(os.environ.get("MEDIA_STATE", ROOT / ".claude" / ".state"))
STOP = 25   # GB free: start nothing big; the first warning: conf disk.warn
DAY = 86400
LEFT = [(ROOT / ".comfyui" / "temp", 1), (ROOT / ".comfyui" / "output", 7), (ROOT / ".comfyui" / "input" / "kit", 14)]   # folder, days kept
CAPS = {"CLAUDE.md": 3000, "ROUTER.md": 3200, "MAP.md": 4500, "agents": 2600, "skills": 3000}   # characters: what every session or agent carries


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
        for p in [d for d in PROJECTS.glob("*") if d.is_dir()]:
            fs = [f for g in ("*", "shots/*", "pages/*", "sound/*") for f in p.glob(g) if f.suffix in (".json", ".jsonl", ".md", ".txt", ".abc", ".srt") and f.stat().st_mtime >= last - 5 and f.stat().st_size < 2e6]
            to = WIP / p.name / time.strftime("%Y%m%d-%H%M%S", time.localtime(now))
            for f in fs:
                (to / f.relative_to(p)).parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(f, to / f.relative_to(p))
                n += 1
            for d in sorted((WIP / p.name).glob("*-*"))[:-keep]:
                if now - d.stat().st_mtime > 30 * DAY:
                    shutil.rmtree(d, ignore_errors=True)
        return n
    except OSError:
        return 0   # a copy that fails never stops the work


def old(f):
    f = Path(f).resolve()
    try:
        r = f.relative_to(PROJECTS.resolve())
    except ValueError:
        return []
    return [x for d in sorted((WIP / r.parts[0]).glob("*-*"), reverse=True) if (x := d.joinpath(*r.parts[1:])).is_file()]


def undefined(src):
    """Names a script uses and never makes: a NameError that compiling does not show."""
    t = ast.parse(src)
    have = set(dir(builtins)) | {"__file__", "__doc__", "__name__"}
    for n in ast.walk(t):
        if isinstance(n, ast.Name) and isinstance(n.ctx, (ast.Store, ast.Del)):
            have.add(n.id)
        elif isinstance(n, (ast.FunctionDef, ast.ClassDef)):
            have.add(n.name)
        elif isinstance(n, ast.arg):
            have.add(n.arg)
        elif isinstance(n, ast.alias):
            have.add((n.asname or n.name).split(".")[0])
        elif isinstance(n, ast.ExceptHandler) and n.name:
            have.add(n.name)
    return sorted({n.id for n in ast.walk(t) if isinstance(n, ast.Name) and n.id not in have})


def unmapped():
    """Every model, plugin and media operation has its place in MAP.md, so nobody searches or adds a second model for the same job."""
    if not (KIT / "MAP.md").exists():
        return []
    m, media = (KIT / "MAP.md").read_text("utf-8"), (KIT / "kitlib/media.py").read_text("utf-8")
    want = {x["repo"].split("/")[1] if "files" in x else Path(x["file"]).stem for x in json.loads((KIT / "kitlib/models.json").read_text("utf-8"))} | set(re.findall(r'"([\w.-]+)\.safetensors"', media))
    want |= set(json.loads((KIT / "setup/stack.json").read_text("utf-8"))["repos"]) - {"ComfyUI"}
    return [f"MAP.md: {x} is missing" for x in sorted(want) if x not in m]


def lint():
    bad, docs = [], [p for p in (KIT / "CLAUDE.md", KIT / "ROUTER.md", KIT / "MAP.md", *KIT.glob("agents/*.md"), *KIT.glob("skills/*/SKILL.md")) if p.exists()]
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
        if not {".state", ".git"} & set(p.parts):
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
    if (KIT / "ROUTER.md").exists():
        bad += [f"ROUTER.md: no agent {x}" for x in re.findall(r"`([a-z]+)` agent", (KIT / "ROUTER.md").read_text("utf-8")) if x not in agents]
    bad += unmapped()
    key = re.compile(r"(hf_[A-Za-z0-9]{30,}|sk-[A-Za-z0-9-]{30,}|AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]*PRIVATE KEY)")
    for p in KIT.rglob("*"):
        if p.suffix in (".py", ".md", ".json") and not {".state", ".git"} & set(p.parts) and key.search(p.read_text("utf-8", "replace")):
            bad.append(f"{p.relative_to(KIT)}: holds a key or password")
    return bad


def main(a):
    if a == ["disk"]:
        print(f"{free():.0f} GB free on {ROOT.drive or ROOT}")
        for n in (".comfyui/models", ".comfyui/.venv", ".comfyui/output", ".comfyui/temp", "projects", "library", "work", "archive"):
            if (ROOT / n).exists() and (s := size(ROOT / n)) > 1e8:
                print(f"{s / 1e9:7.1f} GB  {n}")
    elif a and a[0] == "clean":
        clean("--yes" in a)
    elif len(a) == 2 and a[0] == "old":
        print("\n".join(map(str, old(a[1]))) or "no earlier state kept")
    elif a == ["lint"]:
        bad = lint()
        print("\n".join(f"PROBLEM {b}" for b in bad) or "kit files OK")
        return 1 if bad else 0
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
