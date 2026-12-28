"""Queue, claims, learned settings, care, dashboard and after-tool hooks on a throwaway root. No GPU. Run: python -X utf8 test_flow.py"""
import json, os, shutil, subprocess, sys, tempfile, time, unittest
os.environ["MEDIA_PORT"] = "1"   # never the real ComfyUI
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
K = Path(__file__).resolve().parents[1]
JOB = '''"""job"""
import sys, time, pathlib
d = pathlib.Path(sys.argv[1]); n = sys.argv[2]
(d / (n + ".start")).open("a").write("x")
if n == "slow" and (d / "slow.start").stat().st_size == 1: time.sleep(60)
if n == "mid": time.sleep(5); __import__("PIL.Image").Image.new("L", (4, 4)).save(d / "mid.png")
if n == "bad": print("it broke"); sys.exit(1)
if n == "busy" and (d / "busy.start").stat().st_size == 1: sys.exit(3)
(d / (n + ".done")).write_text("ok")
'''


class T(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.r = Path(self.t.name)
        self.k = self.r / ".claude" / "kitlib"
        shutil.copytree(K, self.k, ignore=shutil.ignore_patterns("tests", "__pycache__"))
        (self.k / "job.py").write_text(JOB)
        self.s = self.r / ".claude" / ".state"
        self.env = {**os.environ, "MEDIA_BATTERY": "100 1", "MEDIA_ROOT": str(self.r), "MEDIA_STATE": str(self.s), "MEDIA_KIT": str(self.r / ".claude")}

    def tearDown(self):
        self.go("render.py", "stop", "--now")
        self.t.cleanup()

    def go(self, script, *a, code=0, stdin=""):
        r = subprocess.run([sys.executable, "-X", "utf8", str(self.k / script), *map(str, a)], env=self.env, capture_output=True, text=True, encoding="utf-8", input=stdin)
        self.assertEqual(r.returncode, code, r.stdout + r.stderr)
        return r.stdout + r.stderr

    def add(self, *names, first=False):
        for n in names:
            self.go("render.py", "add", "--project", "sea", *(["--first"] if first else []), "--", "job.py", self.r, n)

    def until(self, f, sec=25):
        t = time.time()
        while time.time() - t < sec:
            if f():
                return
            time.sleep(0.1)
        self.fail("waited too long: " + self.go("render.py", "list", "--all"))

    def py(self, code):
        return subprocess.run([sys.executable, "-X", "utf8", "-c", code], env=self.env, cwd=self.k, capture_output=True, text=True, encoding="utf-8").stdout

    def states(self):
        sys.path.insert(0, str(K)); import lib; return [lib.load(p)["state"] for p in sorted((self.s / "queue").glob("0*.json"))]

    def test_queue_goes_on_after_a_failure_and_when_busy(self):
        self.add("bad", "busy", "a"); self.go("render.py", "start")
        self.until(lambda: self.states() == ["failed", "done", "done"])
        self.assertIn("it broke", self.go("render.py", "log", 1))
        self.go("render.py", "add", "--", "../evil.py", code=1); self.go("render.py", "add", "--", "render.py", "work", code=1)

    def test_killed_worker_job_runs_again(self):
        self.add("slow", "a"); self.go("render.py", "start")
        self.until(lambda: (self.r / "slow.start").exists() and "child" in json.loads((self.s / "queue/00001.json").read_text()))
        w = json.loads((self.s / "queue/worker.json").read_text())
        for pid in (w["pid"], json.loads((self.s / "queue/00001.json").read_text())["child"]["pid"]): subprocess.run(["taskkill", "/PID", str(pid), "/T", "/F"] if pid != w["pid"] else ["taskkill", "/PID", str(pid), "/F"], capture_output=True)   # the worker first, or it still notes its job as failed
        self.assertIn("ask the owner", self.go("studio.py", "hook", "start", stdin="{}"))
        self.assertIn("cut the queue", self.go("render.py", "start", code=1)); self.go("render.py", "start", "--owner-said", "go on")
        self.until(lambda: self.states() == ["done", "done"])

    def test_worker_dies_job_lives(self):
        self.go("render.py", "add", "--", "job.py", self.r, "mid", "--out", self.r / "mid"); self.go("render.py", "start")
        self.until(lambda: (self.r / "mid.start").exists() and "child" in json.loads((self.s / "queue/00001.json").read_text()))
        w = json.loads((self.s / "queue/worker.json").read_text()); subprocess.run(["taskkill", "/PID", str(w["pid"]), "/F"], capture_output=True)
        self.assertIn("worker is gone", self.py("import render; print(render.gone())"))
        self.go("render.py", "start"); self.until(lambda: self.states() == ["done"]); self.assertEqual((self.r / "mid.start").read_text(), "x")

    def test_owner_stop_holds(self):
        self.add("a"); self.py("import render; render.stop(owner=True)"); self.go("render.py", "stop")
        self.assertIn("only their word", self.go("render.py", "start", code=1)); self.go("render.py", "start", "--owner-said", "start"); self.until(lambda: self.states() == ["done"])

    def test_settings_need_the_owner(self):
        self.go("conf.py", "set", "limits.video", "9", code=1); self.go("conf.py", "set", "limits.video", "9", "--owner-said", "nine"); self.assertIn('"old": 3, "new": 9, "said": "nine"', self.go("conf.py", "log"))

    def test_stop_hook_wants_a_waker(self):
        self.env["CLAUDE_CODE_SESSION_ID"] = "s1"; self.add("slow"); self.go("render.py", "start"); self.until(lambda: (self.r / "slow.start").exists())
        h = lambda **j: self.go("studio.py", "hook", "stop", stdin=json.dumps(j))
        self.assertIn("nothing will wake you", h(session_id="s1")); self.assertEqual(h(session_id="s2"), ""); self.assertEqual(h(session_id="s1", stop_hook_active=True), "")
        p = subprocess.Popen([sys.executable, "-X", "utf8", str(self.k / "mail.py"), "wait", "--minutes", "1"], env=self.env, stdout=subprocess.PIPE); self.until(lambda: (self.s / "wait.json").exists()); time.sleep(0.3)
        self.assertEqual(h(session_id="s1"), ""); p.kill(); p.communicate(); self.go("render.py", "stop", "--now")

    def test_stop_ends_only_its_own_drawing(self):
        t = self.py("import render, engine, json, os; from unittest import mock; S = render.STATE; S.mkdir(parents=True, exist_ok=True); (S / 'engine.pid').write_text('1')\nfor who in ('', '7', '1'):\n    (S / 'gpu-holder.json').write_text(json.dumps({'pid': 1, 'job': who, 'prompt': 'p1'}))\n    with mock.patch.object(engine, 'call') as c, mock.patch.object(render, 'put'): render.halt({'id': 1}, state='failed'); print(c.call_args and c.call_args[0][0])")
        self.assertEqual(t.split(), ["None", "None", "/api/jobs/p1/cancel"])

    def test_stop_one_job_only(self):
        self.add("slow", "a"); self.go("render.py", "stop", "2", code=1); self.go("render.py", "start"); self.until(lambda: (self.r / "slow.start").exists())
        self.go("render.py", "stop", "1"); self.until(lambda: self.states() == ["failed", "done"]); self.assertIn("(stopped by hand)", self.go("render.py", "list", "--all")); self.assertFalse((self.r / "slow.done").exists())
        time.sleep(0.5); self.assertFalse([f for f in self.s.rglob("*") if f.is_file() and b"job 1 failed" in f.read_bytes()]); self.go("render.py", "retry", "1"); self.go("render.py", "start"); self.until(lambda: self.states() == ["done", "done"])

    def test_stop_and_start_and_first(self):
        self.add("slow", "a"); self.add("b", first=True); self.go("render.py", "start")
        self.until(lambda: (self.r / "slow.start").exists())
        self.assertTrue((self.r / "b.done").exists()); self.assertFalse((self.r / "a.done").exists())
        self.go("render.py", "stop", "--now")
        self.until(lambda: "worker off" in self.go("render.py", "list"))
        self.assertEqual(self.states(), ["waiting", "waiting", "done"]); time.sleep(0.5); self.assertFalse((self.r / "a.start").exists())
        self.go("render.py", "start"); self.until(lambda: self.states() == ["done"] * 3)

    def test_low_battery_waits_and_goes_on(self):
        b = self.r / "battery"; b.write_text("12 1"); self.env["MEDIA_BATTERY"] = str(b); self.add("a"); self.go("render.py", "start")
        self.until(lambda: "battery at 12%" in "".join(p.read_text("utf-8") for p in self.s.glob("mail*.jsonl"))); time.sleep(0.5); self.assertEqual(self.states(), ["waiting"])
        self.go("conf.py", "set", "power.resume", "50", "--owner-said", "50"); self.go("render.py", "stop"); self.until(lambda: "worker off" in self.go("render.py", "list")); b.write_text("35 1"); self.go("render.py", "start"); time.sleep(2.5); self.assertEqual(self.states(), ["waiting"])
        b.write_text("50 1"); self.until(lambda: self.states() == ["done"]); self.assertFalse((self.s / "charging").exists())

    def test_battery_pause_gives_the_memory_back(self):
        t = self.py("import render, engine; from unittest import mock; S = render.STATE; S.mkdir(parents=True, exist_ok=True)\nwith mock.patch.object(engine, 'call') as c:\n    render.rest(); print(c.call_count); (S / 'engine.pid').write_text('1'); render.rest(); print(c.call_args[0][0]); [(setattr(c, 'side_effect', e), render.rest()) for e in (OSError, ValueError('no JSON'), AttributeError('list'), engine.EngineError('no'))]\nwith mock.patch.dict('sys.modules', {'engine': None}):\n    render.rest(); print('goes on')")
        self.assertEqual(t.split("\n")[:3], ["0", "/free", "goes on"]); self.assertIn("no JSON", (self.s / "signals.jsonl").read_text("utf-8"))

    def test_two_starts_one_worker(self):
        self.add("slow", "a")
        with ThreadPoolExecutor(4) as x:
            list(x.map(lambda _: self.go("render.py", "start"), range(4)))
        self.until(lambda: (self.r / "slow.start").exists()); time.sleep(1)
        self.assertEqual((self.r / "slow.start").read_text(), "x"); self.assertFalse((self.r / "a.start").exists())

    def test_agents_side_by_side(self):
        self.go("studio.py", "new", "film", "sea", "x")
        with ThreadPoolExecutor(8) as x:
            list(x.map(lambda i: self.go("studio.py", "fault", "sea", f"f{i}"), range(16)))
        self.assertEqual(len(json.loads((self.r / "projects/sea/project.json").read_text("utf-8"))["faults"]), 16)
        self.go("studio.py", "claim", "sea", "s01", "camy-1")
        self.assertIn("belongs to camy-1", self.go("studio.py", "claim", "sea", "s01", "camy-2", code=1))
        self.go("studio.py", "release", "sea", "s01"); self.go("studio.py", "claim", "sea", "s01", "camy-2")

    def test_modes(self):
        self.go("studio.py", "new", "film", "sea", "x"); self.go("studio.py", "mode", "sea", "final")
        self.assertIn("yes: final |", self.go("studio.py", "status")); self.go("studio.py", "mode", "sea", "x", code=1)
        self.go("studio.py", "mode", "sea", "crew", code=1); self.s.mkdir(parents=True, exist_ok=True); (self.s / "owner.jsonl").write_text('{"text":"the crew decides, go on"}\n')
        self.go("studio.py", "mode", "sea", "crew", "--owner-said", "all fine", code=1); self.go("studio.py", "mode", "sea", "crew", "--owner-said", "the crew decides"); self.assertIn("approved: nothing | waits for the owner's yes: nothing", self.go("studio.py", "status"))

    def jobs(self, rows):
        self.s.mkdir(parents=True, exist_ok=True)
        with (self.s / "jobs.jsonl").open("a") as h, (self.s / "verdicts.jsonl").open("a") as v:
            for i, (steps, ok, sec) in enumerate(rows):
                k = f"{steps}-{i}-{sec}"
                h.write(json.dumps({"id": k, "at": "2026-12-27T10:00:00", "tag": "still", "size": "", "seconds": sec, "peak_mb": 1, "ok": True, "settings": {"steps": steps}}) + "\n")
                v.write(json.dumps({"job": k, "pass": ok}) + "\n")

    def test_tune(self):
        self.jobs([(4, True, 10)] * 1 + [(4, False, 10)] * 5 + [(20, True, 60)] * 6 + [(50, True, 200)] * 3)
        self.assertIn('in use: {"steps": 20}', self.go("tune.py", "best", "still"))
        self.jobs([(8, True, 30)] * 6)
        self.assertIn('in use: {"steps": 8}', self.go("tune.py", "best", "still"))   # as good and faster
        self.assertIn("the defaults", self.go("tune.py", "best", "other")); self.go("tune.py", "verdict", "nope", "pass", code=1)

    def test_context(self):
        def h(**j): return self.go("studio.py", "hook", "tool", stdin=json.dumps(j))
        self.assertEqual(h(tool_name="Bash", tool_response={"stdout": "short"}), "")
        f = self.r / "t.jsonl"
        use = lambda n: f.write_text(json.dumps({"message": {"usage": {"input_tokens": 5, "cache_read_input_tokens": n}}}) + "\n")
        for n, says in ((1000, False), (160000, True), (170000, False), (205000, True), (20000, False), (160000, True)):
            use(n); self.assertEqual("CONTEXT-CHECK" in h(tool_name="Read", transcript_path=str(f)), says, n)

    def test_owner_words_survive(self):
        for p in ("never use red hats", "<task-notification>x", "make Mira older"):
            self.go("studio.py", "hook", "owner", stdin=json.dumps({"prompt": p, "session_id": "s1"}))
        out = self.go("studio.py", "hook", "after", stdin='{"session_id":"s1"}')
        self.assertTrue("never use red hats" in out and "Mira older" in out and "task-notification" not in out)
        self.assertNotIn("red hats", self.go("studio.py", "hook", "after", stdin='{"session_id":"s2"}'))

    def test_care(self):
        old = self.r / ".comfyui/temp/x.png"; new = self.r / ".comfyui/temp/y.png"; keep = self.r / "projects/sea/takes/v1.mp4"
        for f in (old, new, keep):
            f.parent.mkdir(parents=True, exist_ok=True); f.write_bytes(b"1")
        for f in (old, keep):
            os.utime(f, (1, 1))
        self.assertIn("1 leftovers", self.go("care.py", "clean")); self.assertTrue(old.exists())
        self.go("care.py", "clean", "--yes"); self.assertEqual([f.exists() for f in (old, new, keep)], [False, True, True])
        (self.r / ".claude/CLAUDE.md").write_text("`ghost.py run` `media.py flyaway`"); (self.k / "broken.py").write_text('"""x\nUsage: y"""\nprint(nope)\n')
        out = self.go("care.py", "lint", code=1)
        self.assertTrue(all(x in out for x in ("ghost.py", "flyaway", "unknown name nope")), out)
        (self.r / ".claude/MAP.md").write_text("# Map"); (self.r / ".claude/setup").mkdir(exist_ok=True); (self.r / ".claude/setup/stack.json").write_text('{"repos": {"ComfyUI": {}, "new-plugin": {}}}')
        out = self.go("care.py", "lint", code=1); self.assertIn("MAP.md: new-plugin is missing", out); self.assertIn("MAP.md: sam3.1_multiplex_fp16 is missing", out)

    def test_settings_change_what_the_kit_does(self):
        c = lambda *a, **k: self.go("conf.py", *a, "--owner-said", "do it", **k)
        c("set", "limits.video", "99", code=1); c("set", "nope", "1", code=1); c("set", "queue.autostart", "maybe", code=1); c("set", "disk.warn", "nan", code=1)
        c("set", "approval.mode", "final"); self.go("studio.py", "new", "film", "sea", "x"); self.assertIn("yes: final |", self.go("studio.py", "status"))
        c("set", "limits.video", "2")
        add = lambda shot, *o, **k: self.go("render.py", "add", "--project", "sea", "--shot", shot, *o, "--", "media.py", "video", "make", "--text", "a red kite", **k)
        add("s1"); add("s1", code=1); add("s1", "--why", W := "hand open -> end picture given"); self.assertIn("2 video tries already", add("s1", code=1)); add("s2"); add("s1", "--extra", "--owner-said", "more", "--why", W)
        c("set", "learn.owner", "off", code=1); c("set", "learn.owner", "false")
        self.go("studio.py", "hook", "owner", stdin='{"prompt":"hello","session_id":"s"}'); self.assertFalse((self.s / "owner.jsonl").exists())
        c("set", "disk.warn", "500"); c("reset", "limits.video"); self.assertIn("limits.video = 3:", c("list"))
        (self.r / ".claude/kit.json").write_text('{"limits.video": "broken"}'); self.assertIn("limits.video = 3:", c("list"))

    def test_messages_and_events(self):
        def tool(**j): return self.go("studio.py", "hook", "tool", stdin=json.dumps(j))
        send = lambda to, text, **k: self.go("mail.py", "send", to, text, "--from", "picky", **k)
        send("nobody", "x", code=1); send("camy", "s03: cup jumps"); send("bossy", "need the owner", )
        a = tool(agent_id="d1", agent_type="camy"); self.assertTrue("cup jumps" in a and "need the owner" not in a)
        self.assertEqual(tool(agent_id="d1", agent_type="camy"), ""); self.assertIn("cup jumps", tool(agent_id="d2", agent_type="camy"))
        self.assertEqual(tool(agent_id="e1", agent_type="cutty"), ""); self.assertEqual(tool(agent_id="x", agent_type="general-purpose"), "")
        self.assertIn("need the owner", tool()); self.assertEqual(tool(), "")
        self.add("bad"); w = subprocess.Popen([sys.executable, "-X", "utf8", str(self.k / "mail.py"), "wait", "--minutes", "0.5"], env=self.env, stdout=subprocess.PIPE, text=True, encoding="utf-8")
        self.go("render.py", "start"); self.assertIn("job 1 failed", w.communicate(timeout=40)[0]); self.assertEqual(w.returncode, 0)
        self.until(lambda: "queue is empty" in self.go("mail.py", "log"))
        with ThreadPoolExecutor(8) as x: list(x.map(lambda i: send("soundy", f"m{i}"), range(16)))
        ns = [json.loads(l)["n"] for l in (self.s / "mail.jsonl").read_text("utf-8").splitlines()]; self.assertEqual(len(ns), len(set(ns))); self.assertGreaterEqual(len(ns), 20)

    def test_reading_never_breaks_a_save(self):
        code = "import sys,time;sys.path.insert(0,sys.argv[1]);from pathlib import Path;from lib import load,save;p=Path(sys.argv[2]);t=time.time()\nwhile time.time()-t<3:\n  save(p,{'a':[1]*500}) if sys.argv[3]=='w' else load(p)"
        f = self.r / "x.json"; f.write_text("{}")
        ps = [subprocess.Popen([sys.executable, "-c", code, str(self.k), str(f), m], env=self.env, stderr=subprocess.PIPE, text=True) for m in "wrrrw"]
        for p in ps:
            self.assertEqual((p.communicate()[1], p.returncode), ("", 0))

    def test_gpu_is_first_come_first_served_but_a_production_goes_before(self):
        code = "import sys,time,pathlib;sys.path.insert(0,sys.argv[1]);import engine\nwith engine.gpu(wait=40):\n  open(sys.argv[2],'a').write(sys.argv[3]); time.sleep(float(sys.argv[4]))"
        log = self.r / "order.txt"
        run = lambda n, s: subprocess.Popen([sys.executable, "-c", code, str(self.k), str(log), n, s], env={**self.env, **({"MEDIA_JOB": "7"} if n == "e" else {})})
        ps = [run("a", "3")]; self.until(lambda: log.exists())
        for n in "bcde":
            ps.append(run(n, "0.3")); time.sleep(0.4)
        dead = self.s / "gpu-line" / "1-1"; dead.write_text(""); os.utime(dead, (1, 1))
        self.assertEqual([p.wait(40) for p in ps], [0] * 5); self.assertEqual(log.read_text(), "aebcd"); self.assertEqual(list((self.s / "gpu-line").iterdir()), [])

    def test_every_kind_has_a_try_limit(self):
        for k in ("image", "video", "voice", "sfx", "song"):
            self.go("render.py", "add", "--project", "sea", "--shot", "x", "--", "media.py", k, "make", "--text", "t")

    def test_autostart(self):
        self.go("conf.py", "set", "queue.autostart", "true", "--owner-said", "on"); self.add("a"); self.until(lambda: self.states() == ["done"])

    def test_dash_saves_only_with_its_key(self):
        import re, socket, urllib.error, urllib.parse, urllib.request
        with socket.socket() as s:
            s.bind(("127.0.0.1", 0)); port = s.getsockname()[1]
        p = subprocess.Popen([sys.executable, "-X", "utf8", str(self.k / "dash.py"), "--port", str(port)], env=self.env, stdout=subprocess.PIPE, text=True)
        try:
            p.stdout.readline(); u = f"http://127.0.0.1:{port}/"; time.sleep(0.5)
            html = urllib.request.urlopen(u).read().decode(); key = re.search(r"name=key value='([^']+)'", html)[1]
            def post(path, host=None, **f):
                q = urllib.request.Request(u + path, urllib.parse.urlencode(f).encode(), {"Host": host} if host else {})
                try: return urllib.request.urlopen(q).read().decode()
                except urllib.error.HTTPError as e: return e.code
            self.assertEqual(post("set", name="limits.video", value="5"), 403); self.assertEqual(post("set", key="x", name="limits.video", value="5"), 403)
            self.assertEqual(post("set", host="evil.example", key=key, name="limits.video", value="5"), 403)
            self.assertIn("Saved", post("set", key=key, name="limits.video", value="5")); self.assertIn("limits.video = 5", self.go("conf.py", "list"))
            self.assertIn("Not saved", post("set", key=key, name="limits.video", value="500")); self.assertIn("nothing to do", post("start", key=key))
        finally:
            p.kill(); p.stdout.close(); p.wait()

    def test_dash_escapes(self):
        self.go("studio.py", "new", "film", "sea", "x"); self.go("studio.py", "stage", "sea", "design", "<script>alert(1)</script>")
        out = self.go("dash.py", "print"); self.assertIn("&lt;script&gt;", out); self.assertNotIn("<script>alert", out)


unittest.main()
