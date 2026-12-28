"""dash: the page "Claude Media Crew": what needs you, the running job, productions, the newest work, the machine, speed and quality, library, crew, models, settings. This PC only.
Usage: python -X utf8 dash.py [--port 8210]     then open http://127.0.0.1:8210
       python -X utf8 dash.py print             the page as HTML, every section inside
Figures: dash_data.py. HTML: dash_view.py, what opens over a cell: dash_pop.py. Looks and handling: dash.css, dash.js. New kit code: the page starts itself again.
Files: reads .state, projects, library; writes only .state: thumbs/ (small pictures), machine.jsonl (one line a minute, 8 days), flags.jsonl, tokens.json, dash.json.
Exit codes: 0 ok, 1 port taken, 2 usage.
Sections: L39-166 thumbs · L167-308 watch · L309-529 server"""
import contextlib, gzip, hashlib, hmac, http.server, itertools, json, os, queue, re, secrets, socket, subprocess, sys, threading, time, traceback, urllib.parse
from pathlib import Path
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import conf, engine, mail, render, studio   # noqa: E402
import dash_data as D, dash_pop as P, dash_tape, dash_view as V   # noqa: E402
from lib import LIB, No, PROJECTS, ROOT, save, who as called   # noqa: E402

HERE, STATE, BORN = Path(__file__).resolve().parent, render.STATE, time.time()
KEY = secrets.token_urlsafe(24)   # only a page this server made can change something
TYPES = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".webp": "image/webp", ".mp4": "video/mp4", ".webm": "video/webm", ".flac": "audio/flac", ".wav": "audio/wav", ".mp3": "audio/mpeg", ".ogg": "audio/ogg",
         ".pdf": "application/pdf", ".md": "text/plain; charset=utf-8", ".txt": "text/plain; charset=utf-8", ".srt": "text/plain; charset=utf-8", ".cbz": "application/octet-stream", ".epub": "application/octet-stream"}
CSP = "default-src 'none'; script-src 'self'; style-src 'self'; style-src-attr 'unsafe-inline'; img-src 'self' data:; media-src 'self'; connect-src 'self'; form-action 'self'; base-uri 'none'; frame-ancestors 'none'"
MARK = HERE.parent / "assets" / "claude-media-crew-mark"
LOCK = threading.Lock()   # one section is worked out at a time: the records are read once
ANSWERS = {}   # address -> when its working out began, the answer


def place(q):
    """The file behind an address, only a known kind inside projects/ or library/; else None."""
    if ":" in q or "\0" in q or q.startswith(("/", "\\")):
        return None
    try:
        p = (ROOT / q).resolve()
        ok = p.is_file() and p.suffix.lower() in TYPES and any(p.is_relative_to(b.resolve()) for b in (PROJECTS, LIB)) and not any(x.startswith(".") for x in p.relative_to(ROOT.resolve()).parts)
    except (OSError, ValueError):
        return None
    return p if ok else None


# ---- thumbs: small pictures, made before a page asks
class Thumbs:
    """Two workers; what a page waits for goes first, newest wish first, then what will be asked for soon. Over the limit the oldest go."""
    DIR, MOST = STATE / "thumbs", 300e6
    wait, turn, asked, bad, lock, done = queue.PriorityQueue(), itertools.count(), {}, {}, threading.Lock(), threading.Condition()

    @classmethod
    def path(cls, f, wide):
        s = f.stat()
        return cls.DIR / f"{hashlib.sha256(f'{f}|{s.st_size}|{s.st_mtime_ns}|{wide}'.encode()).hexdigest()[:24]}.jpg"

    @classmethod
    def there(cls, f):
        return all(cls.path(f, w).exists() for w in (400, 960))

    @classmethod
    def want(cls, f, now=False):
        """Its place in the small size; not there yet: in the line. now: a page waits for it."""
        t = cls.path(f, 400)
        with cls.lock:
            if not cls.there(f) and time.time() - cls.bad.get(t, 0) > 60 and cls.asked.get(t, 2) > (not now):
                cls.asked[t], n = int(not now), next(cls.turn)
                cls.wait.put((not now, -n if now else n, f, t))
        return t

    @classmethod
    def get(cls, f, wide):
        """The place of the small picture, False: not made yet, None: cannot be made."""
        t = cls.want(f, True)
        with cls.done:
            cls.done.wait_for(lambda: t in cls.bad or cls.there(f), 1)
        return cls.path(f, wide) if cls.there(f) else None if t in cls.bad else False

    @classmethod
    def ready(cls, f, make=True):
        """Is there an answer for a tile? Else it is made now, and the page keeps what it shows."""
        try:
            t = cls.want(place(f), True) if make else cls.path(place(f), 400)
        except (OSError, AttributeError):   # the file is gone
            return True
        return t in cls.bad or cls.there(place(f))

    @classmethod
    def make(cls, f):
        """Both sizes from one reading, the small one last: when it is there, both are."""
        x = f.suffix.lower()
        cls.DIR.mkdir(parents=True, exist_ok=True)
        two = {w: cls.path(f, w) for w in (960, 400)}
        part = {w: p.with_suffix(".part.jpg") for w, p in two.items()}
        if x in D.PICS:   # five times as fast as starting FFmpeg
            try:
                with Image.open(f) as i:
                    if i.mode in ("RGB", "RGBA", "L"):
                        for w in two:
                            i.thumbnail((w, 9999), Image.Resampling.BICUBIC, reducing_gap=2.0)
                            i.convert("RGB").save(part[w], quality=84)
                            part[w].replace(two[w])
                        return
            except (ValueError, SyntaxError, Image.DecompressionBombError):   # FFmpeg may still read it
                pass
        if x in D.AUDIO:
            draw, pre = "color=c=0x212a21:s=960x540[c];[0:a]aformat=channel_layouts=mono,showwavespic=s=960x540:colors=0x79a86a[w];[c][w]overlay=format=auto,split", []
        else:
            draw, pre = "[0:v]split", ["-ss", "0.6"] if x in D.CLIPS else []
        for p in (pre, []) if pre else ([],):   # a clip shorter than 0.6 s: its first picture
            subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-y", "-threads", "4", *p, "-i", str(f), "-filter_complex", draw + "[a][b];[a]scale='min(960,iw)':-2[x];[b]scale='min(400,iw)':-2[y]",
                            *(y for k, w in (("[x]", 960), ("[y]", 400)) for y in ("-map", k, "-frames:v", "1", "-q:v", "4", str(part[w])))], capture_output=True, timeout=60, creationflags=render.HIDE)
            if all(q.exists() and q.stat().st_size for q in part.values()):
                for w in two:
                    part[w].replace(two[w])
                return
        raise OSError("no picture")

    @classmethod
    def run(cls):
        while True:
            late, _, f, t = cls.wait.get()
            with cls.lock:
                mine = cls.asked.get(t) == late   # asked again with more haste: that entry does it
                if mine:
                    cls.asked[t] = -1   # in work
            if not mine:
                continue
            try:
                cls.there(f) or cls.make(f)
                cls.bad.pop(t, None)
            except (OSError, subprocess.SubprocessError):
                cls.bad[t] = time.time()
            with cls.lock:
                cls.asked.pop(t, None)
            with cls.done:
                cls.done.notify_all()
            if next(cls.turn) % 99 == 0:
                cls.trim()

    @classmethod
    def trim(cls):
        fs = sorted(((s.st_mtime, s.st_size, p) for p in cls.DIR.glob("*.jpg") for s in [p.stat()]), reverse=True)
        total = 0
        for _, b, p in fs:
            total += b
            if total > cls.MOST:
                p.unlink(missing_ok=True)

    @classmethod
    def ahead(cls):
        """Looks every second, also with no page open: what the page would show next is made now."""
        was = None
        while True:
            try:
                now = [(x.name, x.stat().st_mtime_ns) for x in os.scandir(STATE / "queue")], D.stamp(STATE / "jobs.jsonl")
                if now != was:
                    with LOCK:
                        fs = D.soon()
                    for f in fs:
                        if p := place(f):
                            with contextlib.suppress(OSError):
                                cls.want(p)
                    was = now
            except (OSError, ValueError, KeyError, TypeError, AttributeError):   # a record half written: the next look
                pass
            time.sleep(1)


V.READY = Thumbs.ready
GIF = bytes.fromhex("47494638396101000100800000000000ffffff21f90401000000002c00000000010001000002024401003b")   # one empty point: "not ready, ask again"


# ---- watch: what goes on beside the answers
SEEN = [0.0]   # when a page last asked


def ask(path, timeout=4):
    try:
        return engine.call(path, timeout=timeout)
    except (OSError, ValueError, engine.EngineError):
        return None


def comfy(old, full):
    """What ComfyUI tells: alive, version, jobs, steps. Only questions, never an order."""
    now, c = time.time(), dict(old or {})
    if full or not c.get("up"):
        s = ask("/system_stats")
        up = isinstance(s, dict) and "system" in s
        c |= {"up": up, "since": c.get("since", now) if c.get("up", not up) == up else now}
        if up:
            y = s["system"]
            c |= {"version": y.get("comfyui_version"), "python": str(y.get("python_version", "")).split(" ")[0], "torch": y.get("pytorch_version"), "vram": next(((D.num(g.get("torch_vram_total")) / 2**30, D.num(g.get("torch_vram_free")) / 2**30) for g in s.get("devices") or []), None)}
    if c.get("up"):
        q = ask("/queue")
        if q is None:
            return c | {"up": False, "since": now}
        c["busy"] = len(q.get("queue_running") or [])
        s = D.steps((ask("/internal/logs/raw") or {}).get("entries") or []) if c["busy"] else None
        c["steps"], c["steps_at"] = (s[:2], now - s[2]) if s else (None, 0)
    return c


def quick():
    """The machine: every 3 s while somebody looks, else once a minute; one line a minute is kept."""
    last = full = kept = 0
    while True:
        now, watched = time.time(), time.time() - SEEN[0] < 20
        if now - last >= (3 if watched else 60):
            last = now
            D.LIVE["gpu"], D.LIVE["ram"] = D.gpu(), D.ram()
            D.LIVE["comfy"] = comfy(D.LIVE.get("comfy"), now - full >= 30)
            full = now if now - full >= 30 else full
            if now - kept >= 60:
                kept = now
                g, r = D.LIVE["gpu"], D.LIVE["ram"]
                keep("machine.jsonl", [{"t": round(now), "gpu": g.get("busy"), "vram": g.get("used"), "temp": g.get("temp"), "watt": g.get("watt"), "ram": r and round(r[0], 1), "disk": round(D.care.free(), 1), **(dict(zip(("bat", "plug"), p)) if (p := D.render.power()) else {})}])
        time.sleep(0.5)


def keep(name, rows, days=8):
    """Adds rows to one of the page's own records; once in a while the old ones go."""
    p = STATE / name
    try:
        STATE.mkdir(parents=True, exist_ok=True)
        if p.exists() and p.stat().st_size > 1.5e6 and D.num((D.rows(name) or [{}])[0].get("t")) < time.time() - (days + 1) * D.DAY:
            t = p.with_suffix(".part")
            t.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in D.rows(name) if D.num(r.get("t")) > time.time() - days * D.DAY), "utf-8")
            t.replace(p)
        with p.open("a", encoding="utf-8") as h:
            h.writelines(json.dumps(r, ensure_ascii=False) + "\n" for r in rows)
    except OSError:
        pass   # in use for a moment: a missing line harms nobody


TAPE = dash_tape.Tape()


def record():
    """Keeps the picture that forms, for the stage: looks five times a second while somebody watches, else once. Ends never: a fault costs one picture."""
    n = 0
    while True:
        TAPE.look(STATE)
        if n % 50 == 0:
            r = D.LIVE.get("ram")
            TAPE.trim(r[1] - r[0] if r else 99)
        n += 1
        time.sleep(0.2 if time.time() - SEEN[0] < 10 else 1)


def slow():
    """Agents, tokens and the history of flags: long reading, apart from the answers."""
    was, told, sized, warm = {}, 0, 0, True
    for r in D.rows("flags.jsonl"):
        was.pop(r.get("id"), None)
        if r.get("do") == "opened":
            was[r.get("id")] = r
    D.BOOK.update(b if isinstance(b := D.kept(str(STATE / "tokens.json")), dict) else {})
    time.sleep(4)   # the first page goes first: this reading takes a whole core
    while True:
        try:
            D.LIVE["agents"] = studio.crew()
        except (OSError, ValueError, KeyError, TypeError):
            pass
        try:
            with LOCK:
                fs = D.flags()
            if rs := D.note_flags(fs, was):
                keep("flags.jsonl", rs)
        except Exception as x:   # noqa: BLE001 a damaged record must not end the look-out; the page itself shows the fault
            print("flags:", type(x).__name__, x, file=sys.stderr, flush=True)
        if time.time() - told > 60:
            told = time.time()
            try:
                logs = [(f, str(called((D.kept(str(f.with_name(f.stem + ".meta.json"))) or {}).get("agentType")) or "agent")) for f in studio.agents(None, 24) if time.time() - f.stat().st_mtime < D.DAY] + [(f, "bossy") for f in studio.sessions(None, 24) if time.time() - f.stat().st_mtime < D.DAY]
                new = D.count_tokens(logs, json.loads(json.dumps(D.BOOK)))
                D.BOOK.update({k: b for k, b in new.items() if b["hours"] or Path(k).exists()})
                save(STATE / "tokens.json", D.BOOK)
            except (OSError, ValueError, KeyError, TypeError):
                pass
        if warm:   # the next steps are slow to work out the first time
            for n in D.projects():
                D.waits(n)
            warm = False
        if time.time() - sized > 900:
            D.LIVE["disk"], sized = D.folders(), time.time()
        time.sleep(15 if time.time() - SEEN[0] < 60 else 60)


def code():
    return {f.name: f.stat().st_mtime for f in HERE.glob("*.py")}


def watch(one, was):
    """Ends the server when new kit code is whole and three seconds old."""
    while True:
        time.sleep(1)
        if one.server_address[1] != 8210 and not STATE.is_dir():   # a test's page that started itself again after its test was over
            os._exit(0)
        try:
            new = code()
            if new == was or time.time() - max(new.values()) < 3:
                continue
            for n in new:
                if new[n] != was.get(n):
                    compile((HERE / n).read_text("utf-8"), n, "exec")
        except SyntaxError as x:
            D.LIVE["code"] = f"{x.filename} line {x.lineno}"
            continue
        except (OSError, ValueError):
            continue
        return one.shutdown()   # main() goes on


# ---- server: pages, files, actions
def version():
    return hashlib.sha256(repr([(n, (HERE / n).stat().st_mtime_ns) for n in ("dash.css", "dash.js", "dash_view.py", "dash_live.js", "dash_pack.js", "dash_pop.py", "dash_tape.py", "dash_data.py", "dash.py")]).encode()).hexdigest()[:10]


class H(http.server.BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    timeout = 120

    def here(self):
        """Another web page cannot reach this one through a made-up name."""
        return (self.headers.get("Host") or "").split(":")[0] in ("127.0.0.1", "localhost")

    def do_POST(self):
        """Settings, queue buttons and notes: right host, the page's own key, a known action. No approval, ever."""
        try:
            n = int(self.headers.get("Content-Length") or 0)
        except ValueError:
            n = 0
        if not 0 < n < 9000:
            self.close_connection = True   # what was sent stays unread
        f = {k: v[0] for k, v in urllib.parse.parse_qs(self.rfile.read(n).decode("utf-8", "replace")).items()} if 0 < n < 9000 else {}
        if not self.here() or not hmac.compare_digest(f.get("key", "").encode(), KEY.encode()):
            return self.send(403, b"no")
        ok = True
        try:
            if self.path == "/set":
                old = conf.get(f["name"]) if f.get("name") in conf.ALL else None
                conf.put(f.get("name", ""), f.get("value", ""))
                note = f"Saved: {f['name']} = {conf.get(f['name'])}"
                if conf.get(f["name"]) != old:
                    mail.event(f"the owner set {f['name']} to {conf.get(f['name'])} on the dashboard")
            elif self.path == "/start":
                note = "Queue: " + render.start("button on the dashboard")
            elif self.path == "/stop":
                render.stop(owner=True)
                note = "The queue stops after this job"
                mail.event("the owner stopped the render queue on the dashboard: start it only on their word")
            elif self.path == "/say":
                p, sec, text = place(f.get("file", "")), f.get("sec", ""), f.get("text", "").strip()
                if not p or not text:
                    raise No("a note needs a file of the kit and some words")
                if sec and not re.fullmatch(r"\d{1,5}(\.\d{1,3})?", sec):
                    raise No("the second is a number")
                r = p.relative_to(ROOT.resolve()).as_posix()
                mail.send("bossy", f"Note on {r}{f' at {sec} s' if sec else ''}: {text[:1200]} (a note from the dashboard, never an approval)", "owner on the dashboard", r.split("/")[1] if r.startswith("projects/") else "")
                note = "Sent to bossy"
            else:
                return self.send(404, b"no")
        except No as x:
            ok, note = False, f"Not {'sent' if self.path == '/say' else 'started' if self.path == '/start' else 'saved'}. {x}"
        if "application/json" in (self.headers.get("Accept") or ""):
            return self.send(200, json.dumps({"ok": ok, "note": note}).encode(), "application/json")
        self.send(303, b"", more={"Location": "/?note=" + urllib.parse.quote(note)})

    def do_GET(self):
        path, _, q = self.path.partition("?")
        if not self.here():
            return self.send(404, b"no")
        q = {k: v[0] for k, v in urllib.parse.parse_qs(q).items()}
        try:
            if path == "/":
                theme = re.search(r"theme=(dark|light)", self.headers.get("Cookie") or "")
                return self.send(200, V.frame(KEY, version(), theme[1] if theme else "", q.get("note", "")[:200]).encode())
            if path.startswith("/part/"):
                SEEN[0] = time.time()
                if path == "/part/item":
                    f = place(q.get("f", ""))
                    q["f"] = f.relative_to(ROOT.resolve()).as_posix() if f else ""
                    if not f:
                        return self.send(404, b"nothing here")
                try:
                    if path == "/part/pop":
                        h = P.part(q, LOCK)
                    else:
                        h = once(self.path, lambda: V.part(path[6:], q))
                except Exception as x:   # noqa: BLE001 one odd record must not take the whole page away
                    at = traceback.extract_tb(x.__traceback__)[-1]
                    print(path, type(x).__name__, x, f"{Path(at.filename).name}:{at.lineno}", file=sys.stderr, flush=True)
                    h = f"<p class=empty>This section could not be read: {V.e(type(x).__name__)} in {V.e(Path(at.filename).name)} line {at.lineno}. The rest of the page works on. Tell bossy</p>"
                return self.send(404, b"nothing here") if h is None else self.same(h.encode())
            if path in ("/dash.css", "/dash.js", "/dash_live.js", "/dash_pack.js"):
                return self.same((HERE / path[1:]).read_bytes(), "text/css; charset=utf-8" if path.endswith("css") else "text/javascript; charset=utf-8")
            if path == "/live":
                SEEN[0] = time.time()
                x = once(path, lambda: D.live(TAPE.list()))
                return self.same(json.dumps(x, ensure_ascii=False, separators=(",", ":")).encode(), "application/json")
            if path.startswith("/frame/"):
                b = TAPE.get(int(path[7:])) if path[7:].isdigit() and len(path) < 20 else None
                return self.send(200, b, "image/jpeg", {"Cache-Control": "no-store"}) if b else self.send(404, b"no")
            if path in ("/icon.svg", "/favicon.ico"):
                png = MARK.with_suffix(".png")
                f = png if path == "/favicon.ico" and png.is_file() else MARK.with_suffix(".svg")
                return self.same(f.read_bytes(), "image/png" if f == png else "image/svg+xml") if f.is_file() else self.send(404, b"no")
            if path.startswith(("/file/", "/thumb/")):
                f = place(urllib.parse.unquote(path.split("/", 2)[2]))
                if f and path.startswith("/file/"):
                    return self.file(f)
                if f and f.suffix.lower() in D.PICS + D.CLIPS + D.AUDIO:
                    t = Thumbs.get(f, 960 if q.get("w") == "960" else 400)
                    try:
                        b = t and t.read_bytes()
                    except OSError:   # cleared away this moment: ask again
                        t = False
                    return self.same(b, "image/jpeg") if t else self.send(200, GIF if t is False else GIF[:6] + b"\2" + GIF[7:], "image/gif")
            self.send(404, b"no")
        except (ConnectionError, TimeoutError):
            self.close_connection = True

    def same(self, b, kind="text/html; charset=utf-8"):
        """The answer with its mark; the browser has it already: only that is said."""
        tag = f'"{hashlib.sha256(b).hexdigest()[:20]}"'
        if self.headers.get("If-None-Match") == tag:
            return self.send(304, b"", kind, {"ETag": tag})
        self.send(200, b, kind, {"ETag": tag})

    def file(self, f):
        """A whole file, or the part a player asks for."""
        s = f.stat()
        n, a, b, code = s.st_size, 0, s.st_size - 1, 200
        r = self.headers.get("Range")
        if r and n:
            m = re.fullmatch(r"bytes=(\d*)-(\d*)", r.strip())
            if m and (m[1] or m[2]):
                a, b = (int(m[1]), min(int(m[2] or n - 1), n - 1)) if m[1] else (max(0, n - int(m[2])), n - 1)
                if a > b:
                    return self.send(416, b"", more={"Content-Range": f"bytes */{n}"})
                code = 206
        tag = f'"{n:x}-{s.st_mtime_ns:x}"'
        if code == 200 and self.headers.get("If-None-Match") == tag:
            return self.send(304, b"", TYPES[f.suffix.lower()], {"ETag": tag})
        self.head(code, b - a + 1, TYPES[f.suffix.lower()], {"ETag": tag, "Accept-Ranges": "bytes", **({"Content-Range": f"bytes {a}-{b}/{n}"} if code == 206 else {})})
        with f.open("rb") as h:
            h.seek(a)
            left = b - a + 1
            while left > 0 and (x := h.read(min(left, 1 << 18))):
                self.wfile.write(x)
                left -= len(x)

    def head(self, code, n, kind, more=None):
        self.send_response(code)
        for k, v in {"Content-Type": kind, "Content-Length": str(n), "Cache-Control": "no-cache", "X-Frame-Options": "DENY", "X-Content-Type-Options": "nosniff", "Referrer-Policy": "no-referrer", "Cross-Origin-Resource-Policy": "same-origin", "Content-Security-Policy": CSP, "X-Version": version(), **(more or {})}.items():
            self.send_header(k, v)
        self.end_headers()

    def send(self, code, b, kind="text/html; charset=utf-8", more=None):
        if len(b) > 1400 and kind.startswith(("text/", "application/json")) and "gzip" in (self.headers.get("Accept-Encoding") or ""):
            b, more = gzip.compress(b, 1), {**(more or {}), "Content-Encoding": "gzip", "Vary": "Accept-Encoding"}
        self.head(code, len(b), kind, more)
        if code != 304:
            self.wfile.write(b)

    def version_string(self):
        return "dash"

    def log_message(self, *a):
        pass


def once(key, make):
    """Several pages open ask the same at the same moment: worked out once for all who were waiting, never older than the question."""
    asked = time.perf_counter()
    with LOCK:
        at, x = ANSWERS.get(key, (-1, None))
        if at < asked:
            for k in [k for k, v in ANSWERS.items() if asked - v[0] > 30]:
                del ANSWERS[k]
            at = time.perf_counter()
            x = make()
            ANSWERS[key] = at, x
    return x


class One(http.server.ThreadingHTTPServer):
    """One dashboard for each port: on Windows two could share it, and the old one went on answering."""
    request_queue_size = 128   # five, the default, turned a page's own files away when several pages opened at once
    allow_reuse_address = False
    daemon_threads = True

    def server_bind(self):
        if hasattr(socket, "SO_EXCLUSIVEADDRUSE"):
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        super().server_bind()

    def handle_error(self, request, client_address):
        if not isinstance(sys.exc_info()[1], (ConnectionError, TimeoutError)):   # a closed tab is no fault
            super().handle_error(request, client_address)


def main(a):
    if a == ["print"]:
        print(V.frame(KEY, version(), full=True))
    elif not a or len(a) in (2, 3) and a[0] == "--port" and a[1].isdigit() and a[2:] in ([], ["--tape"]):
        if a[2:]:
            with contextlib.suppress(ValueError, TypeError, KeyError):
                TAPE.load(sys.stdin.buffer)
        port, was = int(a[1]) if a else 8210, code()
        print(f"http://127.0.0.1:{port}", flush=True)
        try:
            one = One(("127.0.0.1", port), H)
        except OSError:
            print(f"NO: port {port} is taken, most likely by an older dashboard: stop that one first")
            return 1
        if port == 8210:   # serve.py finds and stops it by this
            save(STATE / "dash.json", {"pid": os.getpid(), "born": render.born(os.getpid()), "at": BORN})
        for fn, x in ((quick, ()), (slow, ()), (record, ()), (Thumbs.run, ()), (Thumbs.run, ()), (Thumbs.ahead, ()), (watch, (one, was))):
            threading.Thread(target=fn, args=x, daemon=True).start()
        one.serve_forever()
        one.server_close()   # the port is free before the new one asks for it
        with contextlib.suppress(OSError):   # the last hour goes from hand to hand, never over the disk
            p = engine.detach([sys.executable, "-X", "utf8", str(HERE / "dash.py"), "--port", str(port), "--tape"], cwd=ROOT, stdin=subprocess.PIPE)
            with p.stdin as h:
                TAPE.dump(h)
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
