"""dash: one page with productions, queue (start, stop), jobs, downloads, disk, lessons and settings. This PC only.
Usage: python -X utf8 dash.py [--port 8210]     then open http://127.0.0.1:8210
       python -X utf8 dash.py print             the page as HTML
Exit codes: 0 ok, 2 usage."""
import hmac, html, http.server, json, os, secrets, socket, sys, time, urllib.parse
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import care, conf, learn, mail, render, studio, tune   # noqa: E402
from lib import No, PROJECTS, ROOT, assets, entry, load, save   # noqa: E402

CSS = """:root{color-scheme:light dark}body{font:15px/1.5 system-ui;max-width:1080px;margin:24px auto;padding:0 16px}h1{font-size:22px}h2{font-size:16px;margin:28px 0 6px}
table{border-collapse:collapse;width:100%}td,th{text-align:left;padding:5px 10px 5px 0;border-bottom:1px solid #8884;vertical-align:top}th{font-weight:600;color:#777}
.bad{color:#c62828;font-weight:600}form{display:inline-block;margin:6px 8px 0 0}td form{margin:0}input,select,button{font:inherit;padding:3px 8px;margin-right:6px}input[type=number]{width:100px}.on{color:#1976d2;font-weight:600}p{margin:4px 0}"""
BORN = time.time()
newer = lambda: any(f.stat().st_mtime > BORN for f in Path(__file__).parent.glob("*.py"))
KEY = secrets.token_urlsafe(24)   # only a page this server made can change something
e = lambda x: html.escape(str(x))


def rows(head, data):
    if not data:
        return "<p>nothing yet</p>"
    return "<table><tr>" + "".join(f"<th>{e(h)}</th>" for h in head) + "</tr>" + "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in data) + "</table>"


def form(do, inner, label):
    return f"<form method=post action=/{do}><input type=hidden name=key value='{KEY}'>{inner}<button>{label}</button></form>"


def settings():
    out = []
    for k, (area, d, a, what) in conf.ALL.items():
        v = conf.get(k)
        box = (f"<input name=value type=number step=any min={a[0]} max={a[1]} value='{v}' aria-label='{e(k)}'>" if isinstance(a, tuple) else
               f"<select name=value aria-label='{e(k)}'>" + "".join(f"<option value='{x}'{' selected' if x == v else ''}>{ {True: 'on', False: 'off'}.get(x, x)}</option>" for x in a) + "</select>")
        shown = {True: "on", False: "off"}.get(d, d) if isinstance(d, bool) else d
        out.append((e(area), e(what), form("set", f"<input type=hidden name=name value='{k}'>{box}", "Save"), e(shown) if v == d else f"<b>{e(shown)}</b>"))
    return rows(("area", "setting", "value", "default"), out)


def page(note=""):
    ps = [load(p) for p in sorted(PROJECTS.glob("*/project.json"), key=lambda p: -p.stat().st_mtime)]
    gate = lambda d: ", ".join(g for g in studio.GATES if g not in d["approved"] and g not in d["gates_off"]) or "none"
    js, mark = render.jobs(), {"failed": "bad", "running": "on"}
    q = [(j["id"], f"<span class='{mark.get(j['state'], '')}'>{j['state']}</span>", e(j["project"]), e(j["shot"]), e(" ".join(j["cmd"])[:110]), j.get("seconds", "")) for j in reversed(js)][:15]
    v = tune.verdicts()
    done = [(e(r["at"][11:16]), e(r["tag"]), e(r["size"]), f"{r['seconds']:.0f} s", f"{r['peak_mb'] / 1024:.1f} GB", "" if r["ok"] else f"<span class=bad>{e(r.get('error', 'failed')[:80])}</span>",
             {True: "good", False: "rejected"}.get(v.get(r.get("id")), "")) for r in reversed(tune.rows("jobs.jsonl")[-15:])]
    down = []
    m = ROOT / ".claude" / "kitlib" / "models.json"
    for i in json.loads(m.read_text("utf-8")) if m.exists() else []:
        f = ROOT / ".comfyui" / "models" / (i["folder"] + "/" + i["files"][-1] if "files" in i else i.get("to", i["file"]))   # the big file comes last
        p = f.with_name(f.name + ".part")
        if not f.exists():
            down.append((e(i["job"]), e(i["repo"].split("/")[1] if "files" in i else f.name), f"{p.stat().st_size / 1e9:.1f} GB so far" if p.exists() else "waiting"))
    a = [entry(i) for i in assets()]
    return (f"<!doctype html><meta charset=utf-8><title>Media kit</title><style>{CSS}</style><h1>Media kit</h1>" + (f"<p class=on>{e(note)}</p>" if note else "") + ("<p class=bad>The kit was updated after this page started: restart dash.py, or buttons may fail.</p>" if newer() else "") + "<div id=live>"
            f"<p>{time.strftime('%d %b %H:%M:%S')} | {care.free():.0f} GB free | {e(render.show().splitlines()[0])} | {sum(1 for x in a if x['current'])} approved assets, {sum(1 for x in a if not x['current'])} drafts</p>"
            + (f"<p class=bad>{e(w)}</p>" if (w := care.warning()) else "")
            + "<h2>Productions</h2>" + rows(("name", "stage", "next", "waits for your yes", "open faults"), [(e(d["name"]), e(d["stage"]), e(d["next"]), gate(d), sum(not f["fixed"] for f in d["faults"]) or "") for d in ps[:20]])
            + "<h2>Render queue</h2>" + rows(("job", "state", "project", "shot", "command", "seconds"), q) + form("start", "", "Start queue") + form("stop", "", "Stop after this job")
            + "<h2>Crew</h2>" + rows(("agent", "state", "task", "last step", "minutes ago"), [(e(a), f"<span class=on>{s}</span>" if s == "working" else e(s), e(t), e(l), f"{m:.0f}") for a, t, s, m, l in studio.crew()[:12]])
            + "<h2>Messages</h2>" + rows(("at", "from", "to", "kind", "text"), [(time.strftime("%H:%M", time.localtime(r["at"])), e(r["from"]), e(r["to"]), e(r["kind"]), e(r["text"][:200])) for r in reversed(mail.rows()[-10:])])
            + "<h2>Last GPU jobs</h2>" + rows(("at", "what", "size", "time", "memory", "error", "verdict"), done)
            + ("<h2>Models still to download</h2>" + rows(("for", "file", "state"), down) if down else "")
            + "<h2>Right at the first try</h2>" + rows(("",), [(e(l),) for l in render.tries().splitlines() if not l.startswith(" ")])
            + "<h2>What went wrong, heaviest first</h2>" + rows(("",), [(e(l),) for l in learn.digest(8).splitlines()])
            + "<h2>Lessons</h2>" + rows(("",), [(e(l),) for l in studio.show().splitlines()[:12]])
            + "</div><h2>Settings</h2>" + settings() +
            # only the live part is renewed: a setting being typed stays
            "<script>setInterval(async()=>{try{const t=await(await fetch('/')).text();const n=new DOMParser().parseFromString(t,'text/html').getElementById('live');if(n)document.getElementById('live').replaceWith(n)}catch{}},10000)</script>")


class H(http.server.BaseHTTPRequestHandler):
    def do_POST(self):
        """Settings and queue buttons: right host, the page's own key, a known action."""
        n = int(self.headers.get("Content-Length") or 0)
        f = {k: v[0] for k, v in urllib.parse.parse_qs(self.rfile.read(n).decode("utf-8", "replace")).items()} if 0 < n < 5000 else {}
        host = (self.headers.get("Host") or "").split(":")[0]
        if host not in ("127.0.0.1", "localhost") or not hmac.compare_digest(f.get("key", "").encode(), KEY.encode()):
            return self.send(403, b"no")
        try:
            if self.path == "/set":
                conf.put(f.get("name", ""), f.get("value", ""))
                note = "Saved"
                mail.event(f"the owner set {f.get('name')} to {conf.get(f.get('name'))} on the dashboard")
            elif self.path == "/start":
                note = "Queue: " + render.start("button on the dashboard")
            elif self.path == "/stop":
                render.stop(owner=True)
                note = "Queue stops after this job"
                mail.event("the owner stopped the render queue on the dashboard: start it only on their word")
            else:
                return self.send(404, b"no")
        except No as x:
            note = f"Not saved. {x}"
        self.send(303, b"", "/?note=" + urllib.parse.quote(note))

    def do_GET(self):
        host = (self.headers.get("Host") or "").split(":")[0]
        ok = host in ("127.0.0.1", "localhost") and self.path.split("?")[0] == "/"   # another web page cannot read it through a made-up name
        note = urllib.parse.parse_qs(self.path.partition("?")[2]).get("note", [""])[0][:200]
        self.send(200 if ok else 404, page(note).encode() if ok else b"no")

    def send(self, code, b, to=None):
        self.send_response(code)
        if to:
            self.send_header("Location", to)
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def log_message(self, *a):
        pass


class One(http.server.ThreadingHTTPServer):
    """One dashboard for each port: on Windows two could share it, and the old one went on answering."""
    allow_reuse_address = False

    def server_bind(self):
        if hasattr(socket, "SO_EXCLUSIVEADDRUSE"):
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        super().server_bind()


def main(a):
    if a == ["print"]:
        print(page())
    elif not a or a[0] == "--port":
        port = int(a[1]) if a else 8210
        print(f"http://127.0.0.1:{port}", flush=True)
        try:
            one = One(("127.0.0.1", port), H)
            if port == 8210:   # serve.py finds and stops it by this
                save(render.STATE / "dash.json", {"pid": os.getpid(), "born": render.born(os.getpid()), "at": BORN})
            one.serve_forever()
        except OSError:
            print(f"NO: port {port} is taken, most likely by an older dashboard: stop that one first")
            return 1
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
