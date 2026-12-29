"""engine: the one door to ComfyUI. Starts it on 127.0.0.1 only, runs one GPU job at a time, returns the files, records time and memory.
Usage: python -X utf8 engine.py start | stop | status | free | nodes <word> | node <Class> | run <graph.json> [--out <folder>]
In code: from engine import run; r = run(graph, out="folder/name", tag="image.make", size="1024x1024")
Graph = ComfyUI API format {id: {class_type, inputs}}. Local files: use put(path) for the name a Load node wants.
Files: writes .state/jobs.jsonl, made.jsonl (sums of what the kit made), engine.pid, preview.jpg and .json (the picture as it forms, for the page); the results go to the caller's folder.
Exit codes: 0 ok, 1 failed, 2 usage, 3 GPU busy.
Sections: L25-56 door · L57-160 server · L161-424 run · L425-451 record · L452-503 command line"""
import base64, contextlib, hashlib, json, os, re, shutil, socket, subprocess, sys, threading, time, urllib.error, urllib.parse, urllib.request, uuid, zlib
from pathlib import Path

KIT = Path(__file__).resolve().parents[1]
BASE = Path(os.environ.get("MEDIA_COMFY", KIT.parent / ".comfyui"))
STATE = Path(os.environ.get("MEDIA_STATE") or KIT / ".state")
LINE = s if os.environ.get("MEDIA_COMFY") and not os.environ.get("MEDIA_PORT") and (s := BASE.parent / ".claude" / ".state").is_dir() else STATE   # a working copy of the kit stands in the same line for the graphics card
OFF = STATE / "engine.off"   # stopped by hand: serve.py leaves it off until the next session or job
PORT = int(os.environ.get("MEDIA_PORT", 8199))
URL = f"http://127.0.0.1:{PORT}"
PY = BASE / ".venv" / "Scripts" / "python.exe"
FLAGS = ["--listen", "127.0.0.1", "--port", str(PORT), "--disable-auto-launch", "--reserve-vram", "0.5"]


_INFO = {}   # node class -> its description


# ---- door: calls and errors
class EngineError(Exception):
    pass


class Busy(EngineError):
    pass


def call(path, data=None, timeout=30):
    req = urllib.request.Request(URL + path, headers={"Content-Type": "application/json"},
                                 data=None if data is None else json.dumps(data).encode())
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            b = r.read()
            return json.loads(b) if b else {}
    except urllib.error.HTTPError as e:
        raise EngineError(explain(e.read().decode("utf-8", "replace"))) from None


def explain(text):
    """ComfyUI's refusal in a few lines: which node, which input, why."""
    try:
        d = json.loads(text)
    except ValueError:
        return text[:600]
    out = [str((d.get("error") or {}).get("message", d.get("error")))]
    for n, e in (d.get("node_errors") or {}).items():
        out += [f"  node {n} {e.get('class_type')}: {x.get('message')} {x.get('details', '')}"[:300] for x in e.get("errors", [])]
    return "\n".join(out[:10])


# ---- server: start, stop, free
def up():
    try:
        call("/system_stats", timeout=3)
        return True
    except (OSError, ValueError, EngineError):
        return False


def detach(cmd, **more):
    """A program that outlives whoever starts it: a hook, a closed session, a Windows task."""
    more = {"stdin": subprocess.DEVNULL, "stdout": subprocess.DEVNULL, "stderr": subprocess.DEVNULL, **more}
    flags = subprocess.CREATE_NEW_PROCESS_GROUP | subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0
    try:
        return subprocess.Popen(cmd, creationflags=flags | getattr(subprocess, "CREATE_BREAKAWAY_FROM_JOB", 0), **more)
    except PermissionError:   # the caller's job lets nobody out
        return subprocess.Popen(cmd, creationflags=flags, **more)


def session():
    """This Claude session uses the media kit, wherever it was opened: serve.py keeps things up for it."""
    pid = os.environ.get("CLAUDE_PID", "")
    if pid.isdigit():
        import render, serve   # late: both need the engine
        born = str(render.born(pid))
        if born != "0" and str(serve.read(serve.SESSIONS / f"{pid}.json").get("procStart")) == born:   # a dashboard keeps this number longer than the session lives
            d = render.STATE / "sessions"
            d.mkdir(parents=True, exist_ok=True)
            (d / pid).write_text(born)


def start(wait=180, holder=False, patience=220):
    """holder: the caller has the lock "setup" itself. patience: seconds to wait for that lock."""
    OFF.unlink(missing_ok=True)
    session()
    if up():
        return False
    from lib import No, locked
    if not holder and "MEDIA_SETUP" not in os.environ:
        try:
            with locked("setup", patience):
                pass
        except No:
            raise Busy("the setup is changing ComfyUI, or serve.py is still starting it: try again in a few minutes") from None
    try:
        with locked("comfy", wait + 20):   # two that start it at once: the second finds it up
            return False if up() else launch(wait)
    except No as e:
        raise EngineError(str(e)) from None


def launch(wait):
    STATE.joinpath("logs").mkdir(parents=True, exist_ok=True)
    held = subprocess.run(["nvidia-smi", "--query-gpu=memory.used", "--format=csv,noheader,nounits"], capture_output=True, text=True, timeout=30).stdout.strip()
    if held.isdigit() and int(held) > 3000:
        import mail
        mail.event(f"other programs hold {int(held) / 1000:.1f} GB of the graphics card (game, browser, editor): jobs will be slow or fail. Ask the owner to close them")
    log = STATE / "logs" / "comfyui.log"
    if log.exists():
        log.replace(log.with_suffix(".old.log"))
    with log.open("wb") as h:
        p = detach([str(PY), "-X", "utf8", str(BASE / "ComfyUI" / "main.py"), "--base-directory", str(BASE), *FLAGS],
                   stdout=h, stderr=subprocess.STDOUT, cwd=BASE, env={**os.environ, "TORCH_HOME": str(BASE / "models" / "torch")})   # the splitter's model lies with the others
    import render   # late: render needs lib, not the engine
    (STATE / "engine.pid").write_text(f"{p.pid} {render.born(p.pid)}")
    t = time.time()
    while time.time() - t < wait:
        if up():
            return True
        if p.poll() is not None:
            break
        time.sleep(1)
    raise EngineError(f"ComfyUI did not start, see {log}\n" + "\n".join(log.read_text("utf-8", "replace").splitlines()[-8:]))


def ours():
    """The process number of the ComfyUI this kit started, while it runs; "" for none or somebody else's."""
    f = STATE / "engine.pid"
    pid, born = (f.read_text().split() + ["0", "0"])[:2] if f.exists() else ("0", "0")
    import render
    return pid if pid != "0" and (now := render.born(pid)) and born in ("0", str(now)) else ""


def stop(hold=True):
    """hold: it stays off until the next session or job. serve.py's own stop does not."""
    pid = ours()
    if hold:
        import serve   # late: serve needs the engine
        OFF.parent.mkdir(parents=True, exist_ok=True)
        OFF.write_text(json.dumps({"sessions": serve.sessions()}))
    (STATE / "engine.pid").unlink(missing_ok=True)
    if not pid:
        return False
    name = subprocess.run(["tasklist", "/FI", f"PID eq {pid}", "/FO", "CSV", "/NH"], capture_output=True, text=True).stdout
    if "python" not in name.lower():
        return False   # the number now belongs to something else
    return subprocess.run(["taskkill", "/PID", pid, "/T", "/F"], capture_output=True).returncode == 0


def free():
    """Give the GPU back without stopping ComfyUI."""
    call("/free", {"unload_models": True, "free_memory": True})


# ---- run: one GPU job at a time
def ahead(line, name):
    """Is someone alive waiting longer than this ticket? Stale tickets go."""
    found = False
    for x in line.iterdir():
        with contextlib.suppress(OSError):
            if time.time() - x.stat().st_mtime > 15:
                x.unlink()
            elif x.name < name:
                found = True
    return found


@contextlib.contextmanager
def gpu(wait=0):
    """One GPU job at a time over all processes. The lock goes when its owner dies."""
    import msvcrt
    STATE.mkdir(parents=True, exist_ok=True)
    h = open(LINE / "gpu.lock", "a+")
    t = time.time()
    line = LINE / "gpu-line"   # first come, first served: each waiting process keeps its ticket fresh, a dead one's goes stale
    line.mkdir(exist_ok=True)
    mine = line / f"{'0-' if os.environ.get('MEDIA_JOB') else ''}{time.time_ns()}-{os.getpid()}"   # a production's job from the queue goes before a test or a loose command; between two of them one of the others gets its turn
    while True:
        try:
            mine.touch()
            if ahead(line, mine.name):
                raise BlockingIOError
            h.seek(0)
            msvcrt.locking(h.fileno(), msvcrt.LK_NBLCK, 1)
            mine.unlink(missing_ok=True)
            break
        except OSError:
            if time.time() - t >= wait:
                mine.unlink(missing_ok=True)
                h.close()
                raise Busy("another job is using the GPU") from None
            time.sleep(1)
    who = LINE / "gpu-holder.json"
    try:
        with contextlib.suppress(OSError):   # so that render.py stop ends only the drawing of its own job
            who.write_text(json.dumps({"pid": os.getpid(), "job": os.environ.get("MEDIA_JOB", "")}), "utf-8")
        yield
    finally:
        with contextlib.suppress(OSError):
            who.unlink(missing_ok=True)
        h.seek(0)
        msvcrt.locking(h.fileno(), msvcrt.LK_UNLCK, 1)
        h.close()


def cancel(pid):
    """End this one drawing, running or waiting. Never /interrupt: that stops whatever runs, also somebody else's take."""
    call(f"/api/jobs/{pid}/cancel", {})


def put(path):
    """Copy a local file into ComfyUI's input folder; the name to give a Load node. Same content = same name."""
    p = Path(path).resolve()
    if not p.is_file():
        raise EngineError(f"no such file: {p}")
    h = hashlib.sha256()
    with p.open("rb") as f:
        while b := f.read(1 << 22):
            h.update(b)
    d = BASE / "input" / "kit" / f"{h.hexdigest()[:16]}{p.suffix.lower()}"
    if not d.exists():
        d.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(p, d)
    return f"kit/{d.name}"


class Watch(threading.Thread):
    """Peak GPU memory while a job runs."""
    def __init__(self):
        super().__init__(daemon=True)
        self.peak, self.end = 0, threading.Event()

    def run(self):
        while not self.end.wait(2):
            with contextlib.suppress(OSError, ValueError, IndexError, subprocess.SubprocessError):
                s = subprocess.run(["nvidia-smi", "--query-gpu=memory.used", "--format=csv,noheader,nounits"], capture_output=True, text=True, timeout=10,
                                   creationflags=subprocess.CREATE_NO_WINDOW)
                self.peak = max(self.peak, int(s.stdout.split()[0]))


class Look(threading.Thread):
    """The picture as it forms: ComfyUI's own rough previews over its websocket, the newest in .state/preview.jpg, its step in preview.json.
    Only for the H3 models: ComfyUI has colour factors for their latents (latent_formats.MiniMaxH3Video); it shows a clip's first frame.
    Only looks on: whatever goes wrong in here ends the look, never the job."""
    def __init__(self, cid, tag, size):
        super().__init__(daemon=True)
        self.about, self.end, self.s, self.b = {"tag": tag, "size": size, "pid": os.getpid()}, threading.Event(), None, b""
        with contextlib.suppress(Exception):
            s = socket.create_connection(("127.0.0.1", PORT), timeout=1)
            s.sendall(f"GET /ws?clientId={cid} HTTP/1.1\r\nHost: 127.0.0.1:{PORT}\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Key: {base64.b64encode(os.urandom(16)).decode()}\r\nSec-WebSocket-Version: 13\r\n\r\n".encode())
            while b"\r\n\r\n" not in self.b and len(self.b) < 9999 and (x := s.recv(4096)):
                self.b += x
            head, _, self.b = self.b.partition(b"\r\n\r\n")
            self.s = s if b" 101 " in head.split(b"\r\n")[0] else s.close()

    def read(self, n):
        while len(self.b) < n:
            if self.end.is_set():
                raise EOFError
            with contextlib.suppress(TimeoutError):
                x = self.s.recv(1 << 16)
                if not x:
                    raise EOFError
                self.b += x
        x, self.b = self.b[:n], self.b[n:]
        return x

    def run(self):
        with contextlib.suppress(Exception), self.s:
            step = [0, 0]
            while True:
                a, n = self.read(2)
                x = self.read(int.from_bytes(self.read(2 if n == 126 else 8)) if n > 125 else n)
                if a == 0x81 and (m := json.loads(x)).get("type") == "progress":
                    step = [m["data"]["value"], m["data"]["max"]]
                elif a == 0x82 and x[:4] == b"\0\0\0\1" and x[8:10] == b"\xff\xd8":   # a preview, and it is a JPEG
                    with contextlib.suppress(OSError):   # the page reads it this moment: the next step comes
                        for name, b in (("preview.jpg", x[8:]), ("preview.json", json.dumps({**self.about, "step": step[0], "of": step[1], "at": time.time(), "sum": zlib.crc32(x[8:])}).encode())):
                            (STATE / f"{name}.part").write_bytes(b)
                            os.replace(STATE / f"{name}.part", STATE / name)
                elif a == 0x88:
                    return


def fill(graph):
    """Give every node the defaults a person would get in the ComfyUI page: many plugins fail without their optional settings."""
    for n in graph.values():
        c = n["class_type"]
        if c not in _INFO:
            _INFO[c] = call("/object_info/" + urllib.parse.quote(c)).get(c) or {}
        if not _INFO[c]:
            raise EngineError(f"no such node: {c} (engine.py nodes <word>)")
        for part in ("required", "optional"):
            for k, spec in (_INFO[c]["input"].get(part) or {}).items():
                o = spec[1] if len(spec) > 1 and isinstance(spec[1], dict) else {}
                if k in n["inputs"]:
                    continue
                if "default" in o:
                    n["inputs"][k] = o["default"]
                elif isinstance(spec[0], list) and spec[0] and part == "optional":
                    n["inputs"][k] = spec[0][0]
                elif part == "required" and isinstance(o.get("options"), list) and o["options"]:   # a choice without a default: its first entry, as the page shows it
                    first = o["options"][0]
                    n["inputs"][k] = first["key"] if isinstance(first, dict) else first
                elif part == "required" and not any(x.startswith(k + ".") for x in n["inputs"]) and "AUTOGROW" not in str(spec[0]):
                    raise EngineError(f"{c}: input '{k}' is missing")   # now, not after minutes of GPU work
    return graph


WAIT = 0   # seconds to wait for a busy GPU when the caller names none


def ours_in(graph):
    """Nodes of our own plugins (comfy_nodes, names begin with Kit): tested and copied into ComfyUI when a job first needs them. Called with the GPU lock held, so no job of ours is cut."""
    kinds = {n["class_type"] for n in graph.values() if n["class_type"].startswith("Kit")}
    if not kinds:
        return
    sys.path.insert(0, str(KIT / "setup"))
    import plugin   # late: setup needs the engine
    names = plugin.need(kinds)
    if lost := kinds - {c for n in names for c in plugin.card(n)["nodes"]}:
        raise EngineError(f"no plugin of ours has {', '.join(sorted(lost))}: setup/plugin.py list")
    if not up():
        return
    pid = STATE / "engine.pid"
    fresh = pid.exists() and pid.stat().st_mtime > max((plugin.place(n) / plugin.MARK).stat().st_mtime for n in names)
    if fresh and all(call("/object_info/" + c).get(c) for c in kinds):
        return
    q = call("/queue")
    if q["queue_running"] or q["queue_pending"]:
        raise EngineError("ComfyUI must start again to know our plugin, but its page is working on something: try again when that has ended")
    if not stop(False):
        raise EngineError("ComfyUI must start again to know our plugin, but the kit did not start this one: close it, then try again")
    _INFO.clear()


def run(graph, out=None, tag="job", size="", wait=0, limit=None, final=None, **facts):
    """Run a graph. out = target path without suffix (files copied there as out.ext, out-2.ext, a drawing saved as kit/w as out-guide.ext) or None (left in ComfyUI's output).
    final: the file (or list of files) the caller makes from the result; the log names it too, so a verdict on it finds this job.
    Returns {files, texts, seconds, peak_mb}; raises EngineError with the failing node."""
    if limit is None:
        import tune   # late: tune needs lib, not the engine
        limit = tune.limit(tag, size)
    import learn
    late = learn.slow(tag, size)
    with gpu(wait or WAIT):
        try:
            ours_in(graph)
        except EngineError:
            raise
        except Exception as e:   # setup's Problem, a damaged manifest
            raise EngineError(f"our own plugin: {e}") from None
        start(180, False, 15)   # short: this job holds the graphics card, and setup's own test waits for that
        w, cid, look = Watch(), uuid.uuid4().hex, None
        w.start()
        t = time.time()
        try:
            fill(graph)
            for n in graph.values():   # a name of its own each run: an unchanged part is not made again, and its old file, long moved away, would be named
                if isinstance(n["inputs"].get("filename_prefix"), str):
                    n["inputs"]["filename_prefix"] += "_" + uuid.uuid4().hex[:8]
            if os.environ.get("MEDIA_LOOK") != "0" and any(re.search(r"_h3_|fasth3", str(n["inputs"].get("unet_name"))) for n in graph.values()):
                look = Look(cid, tag, size)
                look = look if look.s else None
                look and look.start()
            pid = call("/prompt", {"prompt": graph, "client_id": cid, **({"extra_data": {"preview_method": "latent2rgb"}} if look else {})})["prompt_id"]
            with contextlib.suppress(OSError):
                (LINE / "gpu-holder.json").write_text(json.dumps({"pid": os.getpid(), "job": os.environ.get("MEDIA_JOB", ""), "prompt": pid}), "utf-8")
            while True:
                h = call(f"/history/{pid}").get(pid)
                if h:
                    break
                if late and time.time() - t > late:
                    import mail
                    mail.event(f"{tag} {size} runs {(time.time() - t) / 60:.0f} min, nine of ten needed {late / 1.8 / 60:.0f}: another program on the graphics card, or a hang: engine.py status; no movement: render.py stop <id>, then again")
                    late = None
                if time.time() - t > limit:
                    cancel(pid)
                    raise EngineError(f"stopped after {limit} s")
                time.sleep(0.5)
        except BaseException as e:
            if isinstance(e, (KeyboardInterrupt, OSError)):
                with contextlib.suppress(Exception):   # no pid yet: nothing was handed over
                    cancel(pid)
            record(tag, size, time.time() - t, w.peak, False, error=str(e)[:300], **facts)
            raise
        finally:
            w.end.set()
            look and look.end.set()
    sec = round(time.time() - t, 1)
    st = h.get("status") or {}
    if st.get("status_str") != "success":
        why = next((f"{m[1].get('node_type')}: {m[1].get('exception_message')}" for m in st.get("messages", []) if m[0] == "execution_error"), "interrupted")
        record(tag, size, sec, w.peak, False, error=why[:300], **facts)
        raise EngineError(why[:800])
    files, texts = [], []
    for o in h["outputs"].values():
        for k, v in o.items():
            for i in v if isinstance(v, list) else []:
                if isinstance(i, dict) and "filename" in i:
                    if i.get("type") == "output":
                        files.append(BASE / "output" / i.get("subfolder", "") / i["filename"])
                elif isinstance(i, str) and k in ("text", "string"):
                    texts.append(i)
    side = lambda f: Path(f).name.startswith("w_")   # prefix kit/w: a drawing beside the result, never the result itself
    files = sorted(dict.fromkeys(files), key=side)
    if out:
        done, base = [], Path(out)
        base.parent.mkdir(parents=True, exist_ok=True)
        for n, f in enumerate(files, 1):
            d = base.with_name(base.name + ("-guide" if side(f) else "" if n == 1 else f"-{n}") + f.suffix)
            shutil.move(f, d)
            done.append(d)
        files = done
    job = record(tag, size, sec, w.peak, True, made=[str(Path(f).resolve()) for f in [*(final if isinstance(final, list) else [final] if final else []), *files]], **facts)
    return {"job": job, "files": files, "texts": texts, "seconds": sec, "peak_mb": w.peak}


# ---- record: time, memory, sealed files
def record(tag, size, sec, peak, ok, **more):
    """One line per job: what later estimates and lessons are learned from."""
    STATE.mkdir(parents=True, exist_ok=True)
    row = {"id": uuid.uuid4().hex[:8], "at": time.strftime("%Y-%m-%dT%H:%M:%S"), "tag": tag, "size": size, "seconds": round(sec, 1), "peak_mb": peak, "ok": ok, **more}
    from lib import broken, locked   # late
    with locked("jobs"), (STATE / "jobs.jsonl").open("a", encoding="utf-8") as h:
        h.write(broken(STATE / "jobs.jsonl") + json.dumps(row, ensure_ascii=False) + "\n")
    return row["id"]


def sha(f):
    with open(f, "rb") as h:
        return hashlib.file_digest(h, "sha256").hexdigest()


def seal(job, files, tag, given):
    """The finished files by their content, and the sums of what they were made from (media.sources): a name can be given to any file, this shows that the whole way was made on this PC (lib.py approve --by picky). No job: a retouch without ComfyUI."""
    if not (made := [sha(f) for f in files if Path(f).is_file()]):
        return
    state = Path(os.environ.get("MEDIA_STATE", STATE))   # where lib.proven reads
    state.mkdir(parents=True, exist_ok=True)
    from lib import broken, locked   # late
    with locked("made"), (state / "made.jsonl").open("a", encoding="utf-8") as h:
        h.write(broken(state / "made.jsonl") + json.dumps({"job": job, "tag": tag, "sha": made, "from": given}) + "\n")


# ---- command line: verbs
def main(a):
    if not a or a[0] not in ("start", "stop", "status", "free", "nodes", "node", "run"):
        print(__doc__)
        return 2
    v = a[0]
    if v == "start":
        print("started" if start() else "already running", URL)
    elif v == "stop":
        print("stopped" if stop() else "not running")
    elif v == "free":
        free()
        print("GPU memory freed")
    elif v == "status":
        if not up():
            print("not running")
            return 0
        q, d = call("/queue"), call("/system_stats")["devices"][0]
        print(f"running {URL} | GPU free {d['vram_free']/1e9:.1f} of {d['vram_total']/1e9:.1f} GB | jobs {len(q['queue_running'])} running, {len(q['queue_pending'])} waiting")
    elif v == "nodes":
        start()
        w = " ".join(a[1:]).lower()
        for n, i in call("/object_info", timeout=120).items():
            if w in f"{n} {i.get('display_name')}".lower():
                print(n, "|", i.get("display_name"))
    elif v == "node":
        start()
        i = call("/object_info/" + urllib.parse.quote(a[1])).get(a[1])
        if not i:
            raise EngineError(f"no such node: {a[1]}")
        for part, d in i["input"].items():
            for k, s in d.items() if isinstance(d, dict) else []:
                t, o = s[0], s[1] if len(s) > 1 else {}
                o = {x: o[x] for x in ("default", "min", "max", "options") if x in o}
                print(f"{part[:3]} {k}: {json.dumps(t)[:160]} {json.dumps(o)[:200] if o else ''}")
        print("->", list(zip(i["output"], i["output_name"])))
    elif v == "run":
        r = run(json.loads(Path(a[1]).read_text("utf-8")), out=a[a.index("--out") + 1] + "/out" if "--out" in a else None)
        print(*r["files"], *r["texts"], f"{r['seconds']} s, peak {r['peak_mb']} MB", sep="\n")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except Busy as e:
        print("BUSY:", e)
        sys.exit(3)
    except EngineError as e:
        import learn
        learn.refused(e, "FAILED")
        sys.exit(1)
