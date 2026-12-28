"""setup: build, check, update and patch the local ComfyUI in one fixed way. The repos stay clean; our changes are files in patches/<name>/*.patch.
Usage: python -X utf8 setup.py questions                what this PC has and lacks, and the few things to ask its owner before the install
       python -X utf8 setup.py check                    what is installed, missing, changed; which patches are on
       python -X utf8 setup.py install                  make what is missing: folders, Python, repos at the pinned commits, patches, packages, plugin links, the Windows task of serve.py
       python -X utf8 setup.py patch                    put the patches on (safe to repeat)
       python -X utf8 setup.py save-patch <name> <title>   turn your edits in a repo into the next patch file
       python -X utf8 setup.py update [<name>] [--to <tag|commit>] [--dry]   newest version, patches on again, tested; anything fails: put back
       python -X utf8 setup.py test                     start ComfyUI once and run one small real job
Our own plugins: plugin.py. Models: kitlib/fetch.py. Pins: stack.json (written only after a passed test). Packages: requirements.lock.
Files: writes .comfyui/, setup/patches, setup/stack.json, one Windows task (serve.py).
Exit codes: 0 ok, 1 problem, 2 usage, 3 GPU busy.
Sections: L72-157 patches · L158-206 install · L207-256 new PC · L257-492 upkeep"""
import contextlib, hashlib, json, os, re, shutil, subprocess, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
KIT = HERE.parent
sys.path.insert(0, str(KIT / "kitlib"))
import engine   # noqa: E402

BASE = Path(os.environ.get("MEDIA_COMFY", engine.BASE))
STACK = Path(os.environ.get("MEDIA_STACK", HERE / "stack.json"))
PATCHES = Path(os.environ.get("MEDIA_PATCHES", HERE / "patches"))
STATE = Path(os.environ.get("MEDIA_STATE", KIT / ".state")) / "setup.json"
LOCK = HERE / "requirements.lock"
READY = BASE / ".ready"   # written by a check without faults: a broken off install has none
PY = BASE / ".venv" / "Scripts" / "python.exe"
ENV = {**os.environ, "UV_CACHE_DIR": str(BASE / ".cache" / "uv"), "UV_HTTP_TIMEOUT": "600", "GIT_TERMINAL_PROMPT": "0"}
INDEX = ["--extra-index-url", "https://download.pytorch.org/whl/cu132", "--index-strategy", "unsafe-best-match"]
FOLDERS = ("models", "custom_nodes", "input", "output", "temp", "user")
KEEP = re.compile(r"(?i)^(torch|torchvision|torchaudio|triton|sageattention|onnxruntime)\b")   # built for this GPU: a plugin's list never changes them


class Problem(Exception):
    pass


def sh(*a, cwd=None, ok=True, timeout=1800):
    r = subprocess.run([str(x) for x in a], cwd=cwd, env=ENV, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout)
    if ok and r.returncode:
        raise Problem(f"{' '.join(map(str, a[:4]))} ...: {(r.stderr or r.stdout).strip()[-700:]}")
    return r


def git(d, *a, **k):
    return sh("git", "-c", "core.autocrlf=false", "-C", d, *a, **k)


def stack():
    return json.loads(STACK.read_text("utf-8"))


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    t = path.with_suffix(".tmp")
    t.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n", "utf-8")
    t.replace(path)


def state():
    return json.loads(STATE.read_text("utf-8")) if STATE.exists() else {}


def folder(name):
    return BASE / "ComfyUI" if name == "ComfyUI" else BASE / "custom_nodes" / name


def patches(name):
    return sorted((PATCHES / name).glob("*.patch"))


# ---- patches: the repo is always the pinned commit plus the patch files, nothing else
def diff_id(name):
    """What is changed in the repo right now ('' = clean). New files count, ignored ones do not."""
    d = folder(name)
    git(d, "add", "-A", "-N")
    t = git(d, "diff", "HEAD", "--binary").stdout
    return hashlib.sha256(t.encode()).hexdigest()[:16] if t.strip() else ""


def own_edits(name):
    """True when the repo holds edits that are not our recorded patches."""
    return diff_id(name) not in ("", state().get("patched", {}).get(name, {}).get("diff"))


def want(name):
    return [f"{p.name}:{hashlib.sha256(p.read_bytes()).hexdigest()[:12]}" for p in patches(name)]


def clean(name):
    if own_edits(name):
        raise Problem(f"{name} has edits that are in no patch. Keep them: setup.py save-patch {name} <title>")
    d = folder(name)
    git(d, "reset", "-q", "--hard", "HEAD")
    git(d, "clean", "-fdq")   # new files the patches made; ignored files stay


def put_on(name):
    """Clean repo + every patch in order. A patch that no longer fits: clean repo again and a Problem that names it."""
    clean(name)
    d = folder(name)
    for p in patches(name):
        r = git(d, "apply", "--3way", "--whitespace=nowarn", p, ok=False)
        if r.returncode:
            git(d, "reset", "-q", "--hard", "HEAD")
            git(d, "clean", "-fdq")
            note(name)
            raise Problem(f"patch does not fit {name} {git(d, 'rev-parse', '--short', 'HEAD').stdout.strip()}: {p.name}\n{r.stderr.strip()[-500:]}")
    git(d, "reset", "-q")   # 3way stages its result
    note(name)
    return len(patches(name))


def note(name):
    s = state()
    s.setdefault("patched", {})[name] = {"diff": diff_id(name), "patches": want(name)}
    write(STATE, s)


def is_on(name):
    s = state().get("patched", {}).get(name, {})
    return diff_id(name) == s.get("diff", "") and s.get("patches", []) == want(name)


def save_patch(name, title):
    """Edits on top of the patches become the next patch file."""
    if name not in stack()["repos"]:
        raise Problem(f"unknown repo {name}: {', '.join(stack()['repos'])}")
    if not own_edits(name):
        raise Problem(f"{name} has no new edits")
    d = folder(name)
    # the tree with only the known patches, built in a separate index, is what the new patch is compared with
    idx = {**ENV, "GIT_INDEX_FILE": str(d / ".git" / "kit-index")}
    run = lambda *a: subprocess.run(["git", "-c", "core.autocrlf=false", "-C", str(d), *map(str, a)], env=idx, capture_output=True, timeout=300)
    try:
        run("read-tree", "HEAD")
        for p in patches(name):
            r = run("apply", "--cached", "--whitespace=nowarn", p)
            if r.returncode:
                raise Problem(f"{p.name} does not fit any more: {r.stderr.decode('utf-8', 'replace')[-300:]}")
        old = run("write-tree").stdout.decode().strip()
        run("read-tree", "HEAD")
        run("add", "-A")
        new = run("write-tree").stdout.decode().strip()
        body = run("diff", "--binary", old, new).stdout
    finally:
        (d / ".git" / "kit-index").unlink(missing_ok=True)
    if not body.strip():
        raise Problem("nothing to save")
    n = int(patches(name)[-1].name[:3]) + 1 if patches(name) else 1
    f = PATCHES / name / f"{n:03d}-{re.sub(r'[^a-z0-9]+', '-', title.lower()).strip('-')}.patch"
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_bytes(body)
    note(name)
    return f


# ---- install: repos, packages, patches
def clone(name, r):
    d = folder(name)
    if not (d / ".git").exists():
        if d.exists() and any(d.iterdir()):
            raise Problem(f"{d} exists but is no git clone: move it away first")
        d.parent.mkdir(parents=True, exist_ok=True)
        sh("git", "clone", "-q", "-c", "core.autocrlf=false", "--filter=blob:none", r["url"], d)
    if git(d, "rev-parse", "HEAD").stdout.strip() != r["commit"]:
        clean(name)
        if git(d, "cat-file", "-e", r["commit"] + "^{commit}", ok=False).returncode:
            git(d, "fetch", "-q", "--tags", "origin")
        git(d, "checkout", "-q", "--detach", r["commit"])


def packages(lock=LOCK):
    sh("uv", "pip", "install", "--python", PY, "--no-deps", "-r", lock, *INDEX, timeout=7200)


def freeze():
    return sh("uv", "pip", "freeze", "--python", PY).stdout


def install():
    s = stack()
    for f in FOLDERS:
        (BASE / f).mkdir(parents=True, exist_ok=True)
    home = BASE / "python" / s["python"]
    if not (home / "python.exe").exists():
        r = sh("uv", "python", "find", "--no-python-downloads", s["python"], ok=False)
        if r.returncode:
            raise Problem(f"Python {s['python']} is not on this PC: install it (pyenv install {s['python']}), then run install again")
        print("copying Python", s["python"])
        shutil.copytree(Path(r.stdout.strip()).parent, home, ignore=shutil.ignore_patterns("__pycache__", "site-packages"))
    if not PY.exists():
        sh("uv", "venv", "--python", home / "python.exe", BASE / ".venv")
    for n, r in s["repos"].items():
        clone(n, r)
        print(f"{n}: {r['commit'][:9]}, {put_on(n) if not is_on(n) else len(patches(n))} patches")
    if missing():
        print("installing packages (large on a new PC)")
        packages()


def missing():
    norm = lambda t: {re.sub(r"[-_.]+", "-", x.split("==")[0]).lower() + "==" + x.split("==")[1] for x in t.split() if "==" in x}
    return sorted(norm(LOCK.read_text("utf-8")) - norm(freeze())) if PY.exists() else ["all packages"]


# ---- new PC: facts and questions
def facts():
    """[(ok, text)]: what the kit needs. Reads only."""
    import care, ctypes
    out = []
    r = shutil.which("nvidia-smi") and sh("nvidia-smi", "--query-gpu=name,memory.total", "--format=csv,noheader,nounits", ok=False)
    card = r.stdout.strip().splitlines()[0].rsplit(",", 1) if r and r.returncode == 0 and r.stdout.strip() else None
    out.append((bool(card) and float(card[1]) > 11500, f"graphics card: {card[0].strip()}, {float(card[1]) / 1024:.0f} GB" if card else "graphics card: no NVIDIA card found") )
    try:
        m = (ctypes.c_ulonglong * 8)()
        ctypes.cast(m, ctypes.POINTER(ctypes.c_ulong))[0] = 64
        ctypes.windll.kernel32.GlobalMemoryStatusEx(m)
        gb = m[1] / 2**30
        out.append((gb > 60, f"memory: {gb:.0f} GB (runs on 64; less was never tried)"))
    except AttributeError:
        out.append((False, "memory: not read, this is not Windows"))
    have = sum(f.stat().st_size for f in (BASE / "models").rglob("*") if f.is_file()) / 1e9 if (BASE / "models").exists() else 0
    need = max(0, 64 - have) + (0 if PY.exists() else 15) + 25
    out.append((care.free() > need, f"free disk: {care.free():.0f} GB, wanted {need:.0f}"))
    out.append((KIT.as_posix().lower() == "d:/media/.claude", f"folder: {KIT.as_posix()} (agents and hooks use D:/Media/.claude)"))
    for t in ("git", "ffmpeg", "ffprobe", "curl", "uv"):
        out.append((bool(shutil.which(t)), f"{t}: {'there' if shutil.which(t) else 'missing'}"))
    v = stack()["python"]
    there = (BASE / "python" / v / "python.exe").exists() or bool(shutil.which("uv")) and sh("uv", "python", "find", "--no-python-downloads", v, ok=False).returncode == 0
    out.append((there, f"Python {v}: {'there' if there else 'missing (pyenv install ' + v + ')'}"))
    import conf, serve
    if READY.exists() and conf.get("server.auto"):
        t = serve.installed()
        out.append((t, "Windows task that starts ComfyUI and the page with a media session: " + ("there" if t else "missing: setup.py install, or serve.py install")))
    out.append((READY.exists(), "ComfyUI: " + ("installed" if READY.exists() else "begun, not finished: setup.py install goes on" if PY.exists() else "not installed yet: setup.py install")))
    return out


def questions():
    import conf, render
    for ok, t in facts():
        print("ok     " if ok else "MISSING", t)
    laptop = render.power() is not None
    print("\nAsk the owner, all in one message; store each answer that differs with conf.py set <key> <value> --owner-said \"<their words>\":")
    ask = [("approval.mode", "Which steps should wait for your yes: every step (full), the main ones (main), only the finished work (final), or none, because the crew decides the craft and asks only about money, rights, privacy, deleting and publishing (crew)?"),
           ("queue.autostart", "May slow jobs start as soon as they are added (true), or only when told (false)?"),
           ("server.auto", "May a small Windows task start the dashboard and ComfyUI when you open a media session, and stop them after (true or false)?"),
           ("disk.warn", "Below how many GB of free disk shall I warn you?"),
           ("learn.owner", "May I keep your messages on this PC, so that corrections are not forgotten (true or false)?")]
    if laptop:
        ask[2:2] = [("power.pause", "Laptop: below which battery percent shall slow work wait?"), ("power.resume", "Laptop: at which battery percent shall it go on by itself?")]
    for k, q in ask:
        print(f"- {k} (now {str(conf.get(k)).lower()}): {q}")


# ---- upkeep: check, test, update
def check():
    bad = []
    s = stack()
    for n, r in s["repos"].items():
        d = folder(n)
        if not (d / ".git").exists():
            bad.append(f"{n}: not installed")
            continue
        h = git(d, "rev-parse", "HEAD").stdout.strip()
        if h != r["commit"]:
            bad.append(f"{n}: at {h[:9]}, pinned {r['commit'][:9]}")
        if own_edits(n):
            bad.append(f"{n}: edits in no patch (save-patch)")
        elif not is_on(n):
            bad.append(f"{n}: patches not on (patch)")
        print(f"{n:<28} {h[:9]} {len(patches(n))} patches")
    m = missing()
    if m:
        bad.append(f"packages: {len(m)} differ from the lock: {', '.join(m[:5])}")
    import plugin   # late: it needs this file
    there = plugin.installed()
    bad += [f"custom_nodes/{d.name} is not a clean copy of a plugin of ours" for d in (BASE / "custom_nodes").glob("kit-*") if not d.name.endswith(".disabled") and d.name[4:] not in there]
    print(f"own plugins: {', '.join(n + ('' if n in there else ' (not in ComfyUI yet)') for n in plugin.names()) or 'none'}")
    print(f"packages {len(LOCK.read_text('utf-8').split())} pinned, {len(m)} differ")
    print(*(f"PROBLEM {b}" for b in bad), sep="\n") if bad else print("ALL GOOD")
    if not bad:   # a later fault is a repair, not a new PC
        READY.write_text(time.strftime("%Y-%m-%dT%H:%M:%S"))
    return not bad


def ours():
    """{node: names of the inputs our scripts give it}, read from the scripts themselves."""
    import ast
    out = {}
    for f in sorted((KIT / "kitlib").glob("*.py")):
        for n in ast.walk(ast.parse(f.read_text("utf-8"))):
            if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "add" and n.args and isinstance(n.args[0], ast.Constant) and isinstance(n.args[0].value, str) and n.args[0].value[:1].isupper() and not n.args[0].value.startswith("Kit"):   # ours: setup/plugin.py checks them
                out.setdefault(n.args[0].value, set()).update(k.arg for k in n.keywords if k.arg)
    return out


def record():
    """What the running ComfyUI says about the nodes we use, for kitlib/tests: made up answers go on passing when a node changes."""
    import urllib.request
    with urllib.request.urlopen("http://127.0.0.1:8199/object_info", timeout=60) as r:
        o = json.load(r)
    if gone := [n for n in ours() if n not in o]:
        raise Problem(f"ComfyUI no longer has: {', '.join(gone)}")
    f = KIT / "kitlib" / "tests" / "recorded.json"
    f.write_text(json.dumps({n: {k: sorted(o[n]["input"].get(k) or {}) for k in ("required", "optional")} for n in sorted(ours())}, indent=0) + "\n", "utf-8", newline="\n")
    return len(ours())


def test():
    """A start with every plugin loaded, then one real job on the GPU."""
    t = time.time()
    r = sh(PY, "-X", "utf8", BASE / "ComfyUI" / "main.py", "--base-directory", BASE, "--listen", "127.0.0.1", "--port", "8198", "--disable-auto-launch",
           "--quick-test-for-ci", cwd=BASE, ok=False, timeout=240)
    log = r.stdout + r.stderr
    failed = re.findall(r"IMPORT FAILED\)?:?\s*(\S.*)", log)
    if r.returncode or failed:
        raise Problem("start test: " + ("; ".join(failed) or log[-700:]))
    import plugin
    for n in plugin.installed():   # an update of ComfyUI must not break our own nodes
        plugin.test(n)
    with quiet(200):
        pass
    out = engine.run(wait=200, graph={"1": {"class_type": "EmptyImage", "inputs": {"width": 512, "height": 512, "batch_size": 1, "color": 0x3366AA}},
                      "2": {"class_type": "RMBG", "inputs": {"image": ["1", 0], "model": "RMBG-2.0"}},
                      "3": {"class_type": "PreviewImage", "inputs": {"images": ["2", 0]}}}, tag="setup.test")
    record()
    print(f"test passed: start and one GPU job, {time.time() - t:.0f} s (job {out['seconds']} s)")


@contextlib.contextmanager
def quiet(wait=0, must=False):
    """ComfyUI down, and no job can start it while its files change. A job at work is not cut: Busy after wait; must: then go on all the same, a rollback cannot stay half done."""
    if "MEDIA_COMFY" in os.environ:   # a test on throwaway folders
        engine.stop()
        yield
        return
    with contextlib.ExitStack() as x:
        try:
            x.enter_context(engine.gpu(wait))
        except engine.Busy:
            if not must:
                raise
        engine.stop(hold=False)
        yield


def newest(name):
    d = folder(name)
    git(d, "fetch", "-q", "--tags", "origin")
    if name == "ComfyUI":   # releases, not every commit
        tags = [t for t in git(d, "tag", "--sort=-v:refname").stdout.split() if re.fullmatch(r"v\d+\.\d+\.\d+", t)]
        if tags and git(d, "merge-base", "--is-ancestor", tags[0], "HEAD", ok=False).returncode:
            return tags[0]
        return "HEAD"
    return "origin/HEAD"


def needs(names):
    """The repos' package lists without what is pinned to this GPU."""
    out = []
    for n in names:
        f = folder(n) / "requirements.txt"
        if f.exists():
            out += [x.split("#")[0].strip() for x in f.read_text("utf-8", "replace").splitlines()]
    return [x for x in out if x and not x.startswith("-") and not KEEP.match(x)]


def update(only=None, to=None, dry=False):
    s = stack()
    names = [only] if only else list(s["repos"])
    if only and only not in s["repos"]:
        raise Problem(f"unknown repo {only}: {', '.join(s['repos'])}")
    plan = {}
    for n in names:
        if own_edits(n):
            raise Problem(f"{n} has edits in no patch: save-patch first")
        ref = to or newest(n)
        if to:
            git(folder(n), "fetch", "-q", "--tags", "origin")
        h = git(folder(n), "rev-parse", ref + "^{commit}").stdout.strip()
        if h != s["repos"][n]["commit"]:
            plan[n] = h
            k = git(folder(n), "rev-list", "--count", f"{s['repos'][n]['commit']}..{h}").stdout.strip()
            print(f"{n}: {s['repos'][n]['commit'][:9]} -> {h[:9]} ({ref}, {k} commits), {len(patches(n))} patches to put on again")
    if not plan:
        print("everything is up to date")
        return
    if dry:
        return
    before, bad = freeze(), None
    with quiet():   # Busy ends it here, before anything is touched
        try:
            for n, h in plan.items():
                clean(n)
                git(folder(n), "checkout", "-q", "--detach", h)
                put_on(n)
            reqs = needs(plan)
            if reqs:
                f = BASE / "temp" / "needs.txt"
                hold = BASE / "temp" / "hold.txt"
                f.write_text("\n".join(reqs), "utf-8")
                hold.write_text("\n".join(x for x in before.splitlines() if KEEP.match(x)), "utf-8")
                sh("uv", "pip", "install", "--python", PY, "-r", f, "-c", hold, *INDEX, timeout=3600)
        except BaseException as e:   # whatever it was, Ctrl+C too: the old version comes back
            bad = e
    try:
        if not bad:
            test()
    except BaseException as e:
        bad = e
    if bad is not None:
        print("FAILED, putting everything back:", (str(bad) or type(bad).__name__)[:900])
        with quiet(900, must=True):
            for n in plan:
                git(folder(n), "reset", "-q", "--hard")
                git(folder(n), "clean", "-fdq")
                git(folder(n), "checkout", "-q", "--detach", s["repos"][n]["commit"])
                note(n)
                put_on(n)
            if freeze() != before:
                f = BASE / "temp" / "before.txt"
                f.write_text(before, "utf-8")
                packages(f)
        raise Problem("the update was undone, the old version is back") from None
    for n, h in plan.items():
        s["repos"][n]["commit"] = h
    write(STACK, s)
    LOCK.write_text(freeze(), "utf-8")
    print("updated and pinned:", ", ".join(plan))


def main(a):
    v = a[0] if a else ""
    if v == "check":
        return 0 if check() else 1
    if v == "questions":
        questions()
        return 0
    if v == "install":
        with quiet():
            install()
        if not check():
            return 1
        if "MEDIA_COMFY" not in os.environ:   # not from a test
            import conf, serve
            if conf.get("server.auto"):
                serve.install()
                print("Windows task: dashboard and ComfyUI come and go with a media session (serve.py uninstall takes it away)")
        return 0
    if v == "patch":
        for n in stack()["repos"]:
            print(f"{n}: {len(patches(n)) if is_on(n) else put_on(n)} patches on")
    elif v == "save-patch" and len(a) >= 3:
        print("saved", save_patch(a[1], " ".join(a[2:])))
    elif v == "update":
        to = a[a.index("--to") + 1] if "--to" in a else None
        names = [x for x in a[1:] if not x.startswith("--") and x != to]
        if to and not names:
            raise Problem("--to needs the repo's name")
        update(names[0] if names else None, to, "--dry" in a)
    elif v == "test":
        test()
    else:
        print(__doc__)
        return 2
    return 0


def alone(a):
    """serve.py starts nothing while ComfyUI is being changed or tested."""
    if a[:1] and a[0] in ("install", "update", "patch", "test"):
        from lib import No, locked
        try:
            with locked("setup", 240):
                os.environ["MEDIA_SETUP"] = "1"   # engine.start waits for this lock, but not for its own holder
                return main(a)
        except No as e:
            raise Problem(str(e)) from None
    return main(a)


if __name__ == "__main__":
    try:
        sys.exit(alone(sys.argv[1:]))
    except engine.Busy as e:
        print("BUSY:", e)
        sys.exit(3)
    except (Problem, engine.EngineError, subprocess.TimeoutExpired) as e:
        print("PROBLEM:", e)
        sys.exit(1)
