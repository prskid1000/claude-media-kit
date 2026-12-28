"""plugin: our own plugins for ComfyUI. They live in this kit, comfy_nodes/<name>/, and go into ComfyUI when a job first needs them.
Usage: python -X utf8 plugin.py list                   ours: nodes, tested or not, in ComfyUI or not
       python -X utf8 plugin.py new <name> "<what for>"   a folder with a working small node, its manifest and its check: change these
       python -X utf8 plugin.py lint [<name>]          read the code without running it: names, imports, manifest, licence
       python -X utf8 plugin.py test <name>            lint, then a ComfyUI of its own in a throwaway folder, on the processor: loads only this plugin, runs its check.py
       python -X utf8 plugin.py install <name>         tested first, then a copy goes into ComfyUI; jobs do this by themselves
       python -X utf8 plugin.py remove <name>          the copy goes, the plugin stays in the kit
Plugin, patch or script? Something exists already (engine.py nodes <word>): use that. A fault in someone's code: a patch (setup.py save-patch).
  Pictures or numbers inside a job, nothing fits: a plugin. Finished files: a script or FFmpeg.
A plugin = plugin.json (what for, nodes, why own, origin), __init__.py (the code), check.py (GRAPHS and check(results)). Node names begin with Kit.
Files: writes comfy_nodes/<name>, one copy per plugin in .comfyui/custom_nodes/kit-<name>, .state/plugins.json (which content passed its test).
Exit codes: 0 ok, 1 problem, 2 usage."""
import ast, hashlib, importlib.util, json, os, re, shutil, socket, subprocess, sys, tempfile, time, urllib.error, urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import setup   # noqa: E402
from setup import BASE, KIT, PY, Problem, sh   # noqa: E402

HOME = Path(os.environ.get("MEDIA_PLUGINS", KIT / "comfy_nodes"))
LIVE = BASE / "custom_nodes"
PASSED = setup.STATE.with_name("plugins.json")
# A help against slips and carelessness: code that wants to hide can. Our own agents write these, a reader reads them.
MAY = {"torch", "numpy", "math", "typing", "typing_extensions", "comfy", "comfy_api", "comfy_extras", "comfy_execution", "node_helpers", "folder_paths", "nodes",
       "cv2", "PIL", "scipy", "kornia", "json", "re", "functools", "itertools", "contextlib", "dataclasses", "collections", "logging", "__future__"}
NEVER = {"socket", "ssl", "urllib", "http", "requests", "httpx", "aiohttp", "websockets", "subprocess", "multiprocessing", "ctypes", "pickle", "marshal", "importlib", "runpy", "huggingface_hub", "pip"}
NAMES = {"eval", "exec", "compile", "__import__", "open", "getattr", "setattr", "globals", "locals", "vars", "input", "breakpoint", "NODE_CLASS_MAPPINGS", "NODE_DISPLAY_NAME_MAPPINGS", "WEB_DIRECTORY"}   # not even named: e = eval; e("1")
WAYS = {"os", "sys", "shutil", "subprocess", "socket", "builtins", "pathlib", "hub", "system", "popen", "startfile", "unlink", "rmtree", "load", "loads", "save", "savez", "savez_compressed", "savetxt", "loadtxt", "genfromtxt", "fromfile", "tofile",
        "memmap", "open", "imread", "imwrite", "imreadmulti", "VideoCapture", "VideoWriter", "FileStorage", "loadmat", "savemat", "load_file", "save_file", "load_torch_file", "save_torch_file", "download_url_to_file", "load_state_dict_from_url", "load_library", "fspath", "write", "write_text", "write_bytes", "read_text", "read_bytes",
        "NODE_CLASS_MAPPINGS", "FileHandler", "DataSource", "basicConfig", "package", "distributed", "dnn", "mmread", "mmwrite", "handlers", "HTTPHandler", "SMTPHandler", "SocketHandler", "load_image", "wavfile", "datasets", "register_forward_hook_global"}   # x.load, x.os: files, network, other programs through an allowed package
FILES = {".py", ".json", ".md", ".txt"}
MARK = ".kit.json"   # in the copy: this folder is ours, with the number of its content
KEYS = ("name", "purpose", "why_own", "nodes", "needs", "origin")

INIT = '''"""NAME: WHAT"""
import torch
from comfy_api.latest import ComfyExtension, io


class NODE(io.ComfyNode):
    @classmethod
    def define_schema(cls):
        return io.Schema(node_id="NODE", display_name="NAME", category="kit",
                         inputs=[io.Image.Input("images"), io.Float.Input("amount", default=0.5, min=0.0, max=1.0, step=0.01)],
                         outputs=[io.Image.Output()])

    @classmethod
    def execute(cls, images, amount):   # images: batch, height, width, colour; 0 to 1
        return io.NodeOutput(torch.lerp(images, 1 - images, amount))


class Plugin(ComfyExtension):
    async def get_node_list(self):
        return [NODE]


async def comfy_entrypoint():
    return Plugin()
'''
CHECK = '''"""Runs in plugin.py test. GRAPHS: name -> job in ComfyUI's API form. check: raise if a result is wrong; results: name -> list of pictures (numpy, height x width x colour, 0 to 255)."""
GRAPHS = {"grey": {"1": {"class_type": "EmptyImage", "inputs": {"width": 64, "height": 48, "batch_size": 2, "color": 0x204060}},
                   "2": {"class_type": "NODE", "inputs": {"images": ["1", 0], "amount": 1.0}},
                   "3": {"class_type": "SaveImage", "inputs": {"images": ["2", 0], "filename_prefix": "t"}}}}


def check(results):
    assert len(results["grey"]) == 2, "one picture per picture"
    assert abs(int(results["grey"][0][0, 0, 0]) - (255 - 0x20)) <= 1, "turned round"
'''


# ---- read: what is there, what is wrong with it
def names():
    return sorted(p.parent.name for p in HOME.glob("*/plugin.json"))


def card(name):
    f = HOME / name / "plugin.json"
    if not re.fullmatch(r"[a-z][a-z0-9-]{1,30}", name) or not f.is_file():
        raise Problem(f"no plugin {name} of ours: {', '.join(names()) or 'none yet'}")
    return json.loads(f.read_text("utf-8"))


def told(name):
    """Its node names; none if its manifest is damaged: one broken plugin must not stop the others."""
    try:
        return [str(x) for x in card(name).get("nodes", [])]
    except (ValueError, AttributeError, TypeError):
        return []


def total(name, d=None):
    """One number for the content: a test counts for exactly this."""
    h, d = hashlib.sha256(), d or HOME / name
    for p in sorted(d.rglob("*"), key=lambda p: p.relative_to(d).as_posix()):
        if p.is_file() and "__pycache__" not in p.parts and p.name != MARK:
            b = p.read_bytes()
            h.update(f"{p.relative_to(d).as_posix()}:{len(b)}:".encode() + b)
    return h.hexdigest()


def engine_now():
    """The ComfyUI the test ran with: commit and patches."""
    d = BASE / "ComfyUI"
    head = setup.git(d, "rev-parse", "HEAD", ok=False).stdout.strip() if (d / ".git").exists() else ""
    return head + "+" + hashlib.sha256(b"".join(p.read_bytes() for p in setup.patches("ComfyUI"))).hexdigest()[:8]


def passed(name):
    r = json.loads(PASSED.read_text("utf-8")).get(name, {}) if PASSED.exists() else {}
    return r.get("sum") == total(name) and r.get("engine") == engine_now()


def lint(name):
    d, bad = HOME / name, []
    try:
        c = card(name)
    except ValueError as e:
        return [f"{name}: plugin.json: {e}"]
    if not isinstance(c, dict):
        return [f"{name}: plugin.json is no list of names and values"]
    bad += [f"{name}: plugin.json has no {k}" for k in KEYS if k not in c or c[k] in ("", None)]
    bad += [f"{name}: plugin.json: {k} is a text" for k in ("name", "purpose", "why_own") if not isinstance(c.get(k, ""), str)]
    bad += [f"{name}: plugin.json: {k} is a list of texts" for k in ("nodes", "needs") if not isinstance(c.get(k, []), list) or not all(isinstance(x, str) for x in c.get(k, []))]
    if bad:
        return bad
    if c["name"] != name:
        bad.append(f"{name}: plugin.json says it is {c['name']}")
    o = c["origin"]
    if o != "own" and not (isinstance(o, dict) and o.get("from") and o.get("licence")):
        bad.append(f"{name}: origin is \"own\", or from and licence of what it was made after")
    if len(c["why_own"]) < 20:
        bad.append(f"{name}: why_own: which existing nodes were looked at, and what they lack")
    lock, found = {x.split("==")[0].lower().replace("_", "-") for x in setup.LOCK.read_text("utf-8").split()}, set()
    bad += [f"{name}: package {x} is not in requirements.lock" for x in c["needs"] if x.lower().replace("_", "-") not in lock]
    if not (d / "__init__.py").is_file() or not (d / "check.py").is_file():
        return bad + [f"{name}: needs __init__.py and check.py"]
    bad += [f"{name}: {f.relative_to(d).as_posix()}: a plugin holds only {', '.join(sorted(FILES))}" for f in sorted(d.rglob("*")) if f.is_file() and "__pycache__" not in f.parts and f.suffix.lower() not in FILES]
    for f in sorted(d.rglob("*.py")):
        try:
            tree = ast.parse(f.read_text("utf-8"))
        except (SyntaxError, ValueError, RecursionError, MemoryError) as e:   # ValueError: not UTF-8, or a zero byte
            bad.append(f"{name}/{f.name}:{getattr(e, 'lineno', 0) or 0}: {getattr(e, 'msg', None) or type(e).__name__}")
            continue
        if f.name == "check.py":
            top = {t.id for n in tree.body if isinstance(n, ast.Assign) for t in n.targets if isinstance(t, ast.Name)} | {n.name for n in tree.body if isinstance(n, ast.FunctionDef)}
            bad += [f"{name}/check.py: no {x}" for x in ("GRAPHS", "check") if x not in top]
        elif not ast.get_docstring(tree):
            bad.append(f"{name}/{f.name}: the first line says what it does")
        for n in ast.walk(tree):
            at = f"{name}/{f.name}:{getattr(n, 'lineno', 0)}"
            mods = [a.name for a in n.names] if isinstance(n, ast.Import) else [n.module or ""] if isinstance(n, ast.ImportFrom) and not n.level else []
            for m in {m.split(".")[0] for m in mods}:
                if m in NEVER or m not in MAY | {x.lower().replace("-", "_") for x in c["needs"]}:
                    bad.append(f"{at}: import {m}: " + ("never in a plugin (network, other programs, foreign code)" if m in NEVER else "not among what a plugin may use; a package goes into needs"))
            w = n.id if isinstance(n, ast.Name) and (n.id in NAMES or n.id.startswith("__") and n.id != "__name__") else n.attr if isinstance(n, ast.Attribute) and (n.attr in WAYS or n.attr.startswith("__") and n.attr != "__init__") else ""
            for x in [w] if w else [a.name for a in n.names if a.name in WAYS | NAMES or a.name == "*"] if isinstance(n, ast.ImportFrom) else []:
                bad.append(f"{at}: {x} is never in a plugin: files come and go through ComfyUI's own nodes, nothing reaches the network or other programs")
            if isinstance(n, ast.Call) and f.name != "check.py":
                if getattr(n.func, "attr", getattr(n.func, "id", "")) == "Schema" and not any(k.arg == "node_id" for k in n.keywords):
                    bad.append(f"{at}: Schema needs node_id=\"Kit...\" by name")
                for k in n.keywords:
                    if k.arg == "node_id":
                        found |= {k.value.value} if isinstance(k.value, ast.Constant) and isinstance(k.value.value, str) else set()
                        bad += [] if isinstance(k.value, ast.Constant) else [f"{at}: node_id is a plain text, not computed"]
    bad += [f"{name}: node {x} must begin with Kit" for x in sorted(found) if not re.match(r"Kit[A-Z]", x)]
    if found != set(c["nodes"]):
        bad.append(f"{name}: plugin.json names {sorted(c['nodes'])}, the code has {sorted(found)}")
    for other in names():
        if other != name and (twin := found & set(told(other))):
            bad.append(f"{name}: node {', '.join(sorted(twin))} is also in {other}")
    return bad


# ---- test: a ComfyUI of its own, on the processor
def test(name):
    """Never touches the installed ComfyUI, its queue or the graphics card."""
    if bad := lint(name):
        raise Problem("\n  ".join(["not tested:", *bad]))
    c, t0, before = card(name), time.time(), total(name)
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    url = f"http://127.0.0.1:{port}"

    def call(path, data=None):
        q = urllib.request.Request(url + path, headers={"Content-Type": "application/json"}, data=None if data is None else json.dumps(data).encode())
        try:
            with urllib.request.urlopen(q, timeout=30) as r:
                return json.loads(r.read() or b"{}")
        except urllib.error.HTTPError as e:
            raise Problem(f"{name}: " + setup.engine.explain(e.read().decode("utf-8", "replace"))) from None

    with tempfile.TemporaryDirectory(prefix="kit-plugin-", ignore_cleanup_errors=True) as t:
        t = Path(t)
        for f in setup.FOLDERS:
            (t / f).mkdir()
        shutil.copytree(HOME / name, t / "custom_nodes" / f"kit-{name}", ignore=shutil.ignore_patterns("__pycache__"))
        with (t / "log.txt").open("wb") as h:
            p = subprocess.Popen([str(PY), "-X", "utf8", str(BASE / "ComfyUI" / "main.py"), "--base-directory", str(t), "--listen", "127.0.0.1", "--port", str(port), "--cpu",
                                  "--disable-auto-launch"], stdout=h, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, cwd=t, env={**os.environ, "CUDA_VISIBLE_DEVICES": "-1"},
                                 creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0)
        log = lambda: (t / "log.txt").read_text("utf-8", "replace")
        try:
            while True:
                try:
                    call("/system_stats")
                    break
                except (OSError, ValueError):
                    if p.poll() is not None or time.time() - t0 > 240:
                        raise Problem(f"{name}: the test ComfyUI did not start:\n{log()[-900:]}") from None
                    time.sleep(0.5)
            if lost := [n for n in c["nodes"] if n not in call(f"/object_info/{n}")]:
                raise Problem(f"{name}: ComfyUI does not know {', '.join(lost)}:\n{log()[-900:]}")
            spec = importlib.util.spec_from_file_location("kit_plugin_check", HOME / name / "check.py")
            m = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(m)
            used = {n["class_type"] for g in m.GRAPHS.values() for n in g.values()}
            if left := set(c["nodes"]) - used:
                raise Problem(f"{name}: check.py never runs {', '.join(sorted(left))}")
            results = {}
            for g, graph in m.GRAPHS.items():
                pid, t1 = call("/prompt", {"prompt": graph})["prompt_id"], time.time()
                while not (r := call(f"/history/{pid}").get(pid)):
                    if p.poll() is not None or time.time() - t1 > 180:
                        raise Problem(f"{name}: {g} never ended:\n{log()[-900:]}")
                    time.sleep(0.2)
                if (r.get("status") or {}).get("status_str") != "success":
                    raise Problem(f"{name}: {g} failed:\n{log()[-1200:]}")
                import numpy as np
                from PIL import Image
                files = [t / i.get("type", "output") / i.get("subfolder", "") / i["filename"] for o in r["outputs"].values() for i in o.get("images", [])]
                results[g] = [np.asarray(Image.open(f).convert("RGB")) for f in files]
                if not files:
                    raise Problem(f"{name}: {g} made no picture to check")
            try:
                m.check(results)
            except AssertionError as e:
                raise Problem(f"{name}: wrong result: {e}") from None
        finally:
            subprocess.run(["taskkill", "/PID", str(p.pid), "/T", "/F"], capture_output=True) if os.name == "nt" else p.kill()
            p.wait(30)
    if total(name) != before:
        raise Problem(f"{name} was changed while its test ran: test it again")
    from lib import locked
    with locked("plugins", 30):
        d = json.loads(PASSED.read_text("utf-8")) if PASSED.exists() else {}
        setup.write(PASSED, {**d, name: {"sum": before, "engine": engine_now(), "at": time.strftime("%Y-%m-%dT%H:%M:%S")}})
    return round(time.time() - t0)


# ---- in and out of ComfyUI
def place(name):
    return LIVE / f"kit-{name}"


def ours(name):
    """The copy in ComfyUI is ours and nobody has edited it there."""
    d = place(name)
    try:
        return not d.is_junction() and json.loads((d / MARK).read_text("utf-8"))["sum"] == total(name, d)
    except (OSError, ValueError, KeyError, TypeError):
        return False


def installed():
    return [n for n in names() if ours(n)]


def install(name):
    """True if something changed: a ComfyUI that already runs sees it only after a new start."""
    card(name)
    if not passed(name):
        print(f"{name}: new content or another ComfyUI, testing it first", flush=True)
        test(name)
    d, now = place(name), total(name)
    if ours(name) and total(name, d) == now:
        return False
    if d.exists() and not ours(name):
        raise Problem(f"{d} is not our copy, or somebody edited it there: look what it is first")
    LIVE.mkdir(parents=True, exist_ok=True)
    new_ = LIVE / f"kit-{name}.disabled"   # ComfyUI passes over such a name: a start in this moment sees all or nothing
    old = LIVE / f"kit-{name}.old.disabled"
    for x in (new_, old):
        if x.exists() and not (x / MARK).is_file():
            raise Problem(f"{x} is not from this kit: look what it is first")
        if x.exists():
            shutil.rmtree(x)
    new_.mkdir()
    (new_ / MARK).write_text("{}", "utf-8")   # first: a copy that was cut off is known as ours
    shutil.copytree(HOME / name, new_, ignore=shutil.ignore_patterns("__pycache__"), dirs_exist_ok=True)
    if total(name, new_) != now:
        raise Problem(f"{name} was changed while it was copied: install it again")
    (new_ / MARK).write_text(json.dumps({"sum": now, "at": time.strftime("%Y-%m-%dT%H:%M:%S")}), "utf-8")
    try:
        if d.exists():
            d.rename(old)   # whole or not at all: with a file in use the old copy stays as it was
        new_.rename(d)
    except OSError as e:
        if old.exists() and not d.exists():
            old.rename(d)
        raise Problem(f"{name}: a file of the old copy is in use ({e}): stop ComfyUI (engine.py stop), then install again") from None
    shutil.rmtree(old, ignore_errors=True)
    return True


def remove(name):   # by its mark alone: it may have left the kit, or its plugin.json may be damaged
    if not re.fullmatch(r"[a-z][a-z0-9-]{1,30}", name) or not ours(name):
        raise Problem(f"{name} is not in ComfyUI" + (f": {place(name)} is not our copy, or was edited there" if place(name).exists() else ""))
    shutil.rmtree(place(name))


def need(classes):
    """Called before a job: our plugins for these node names, tested and in place. Returns their names."""
    want = [n for n in names() if set(told(n)) & set(classes)]
    for n in want:
        install(n)
    return want


def new(name, what):
    d = HOME / name
    if not re.fullmatch(r"[a-z][a-z0-9-]{1,30}", name) or not what.strip():
        raise Problem("a short name in small letters, then what it is for in one sentence")
    if d.exists():
        raise Problem(f"{d} exists")
    node = "Kit" + "".join(w.capitalize() for w in name.split("-"))
    d.mkdir(parents=True)
    for f, s in (("__init__.py", INIT), ("check.py", CHECK)):
        (d / f).write_text(s.replace("NODE", node).replace("NAME", name).replace("WHAT", what.strip().replace('"', "'")), "utf-8", newline="\n")
    setup.write(d / "plugin.json", {"name": name, "purpose": what.strip(), "why_own": "", "nodes": [node], "needs": [], "origin": "own"})
    return d


# ---- command line
def main(a):
    v, n = (a + ["", ""])[:2]
    if v == "list":
        there = installed()
        print("\n".join(f"{x:<12} {', '.join(told(x)) or 'DAMAGED plugin.json':<24} {'tested' if passed(x) else 'NOT TESTED':<10} {'in ComfyUI' if x in there else 'not in ComfyUI':<15} {card(x)['purpose'] if told(x) else ''}" for x in names()) or "none yet: plugin.py new")
    elif v == "new" and len(a) == 3:
        print(new(n, a[2]), "made: change the node and its check.py, fill in why_own, then plugin.py test", n)
    elif v == "lint":
        if bad := [b for x in ([n] if n else names()) for b in lint(x)]:
            raise Problem("\n  ".join(["", *bad]))
        print("clean")
    elif v == "test" and n:
        print(f"{n} passed in {test(n)} s, on the processor, in its own ComfyUI")
    elif v == "install" and n:
        print(f"{n} is " + ("in place: ComfyUI knows it after its next start, a job that needs it does that itself" if install(n) else "in ComfyUI already"))
    elif v == "remove" and n:
        remove(n)
        print(f"{n} is out of ComfyUI from its next start on; the plugin stays in the kit")
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except (Problem, setup.engine.EngineError, subprocess.TimeoutExpired) as e:
        print("PROBLEM:", e)
        sys.exit(1)
