"""When dashboard and ComfyUI start, rest and stop. Nothing real is started, stopped or registered. Run: python -X utf8 test_serve.py"""
import contextlib, io, json, os, sys, tempfile, time, unittest
from pathlib import Path
from unittest import mock
os.environ["MEDIA_PORT"] = "1"   # never the real ComfyUI
T0 = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
os.environ["MEDIA_STATE"] = str(Path(T0.name) / "first")
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import engine, render, serve   # noqa: E402


class T(unittest.TestCase):
    def setUp(self):
        self.real_start = engine.start
        self.t = tempfile.TemporaryDirectory(ignore_cleanup_errors=True); r = self.r = Path(self.t.name); s = self.s = r / "state"; (r / "claude").mkdir(); s.mkdir()
        self.did, self.dash, self.comfy, self.work, self.set = [], False, False, "", {"server.auto": True, "server.free": 15}
        def act(name, **to):
            def go(*a, **k): self.did.append(name); self.__dict__.update(to); return True
            return go
        (r / ".ready").touch()   # set up, and its own line for the card: the real one may be at work
        P = [mock.patch.multiple(serve, STATE=s, SESSIONS=r / "claude", MARKS=s / "sessions", DASH=s / "dash.json", FREED=s / "freed", OFF=s / "engine.off", dash_up=lambda: self.dash, working=lambda: self.work,
                                 dash_start=act("dash on", dash=True), dash_stop=act("dash off", dash=False), schtasks=mock.Mock(side_effect=AssertionError("no real task"))),
             mock.patch.multiple(engine, STATE=s, LINE=s, BASE=r, OFF=s / "engine.off", up=lambda: self.comfy, start=act("comfy on", comfy=True), free=act("free"), ours=lambda: "77" if self.comfy else ""),
             mock.patch.object(render, "STATE", s), mock.patch.object(serve.conf, "get", lambda k: self.set[k]), mock.patch.dict(os.environ, {"CLAUDE_PID": ""})]
        self.real_stop = engine.stop; P.append(mock.patch.object(engine, "stop", act("comfy off", comfy=False)))
        for p in P: p.start(); self.addCleanup(p.stop)
        self.addCleanup(self.t.cleanup)
        self.me = str(render.born(os.getpid()))

    def session(self, cwd, born=None, name="1"):
        (self.r / "claude" / f"{name}.json").write_text(json.dumps({"pid": os.getpid(), "cwd": str(cwd), "procStart": born or self.me}))

    def tick(self, **k):
        self.did.clear(); return serve.tick(**k), list(self.did)

    def test_who_counts_as_a_media_session(self):
        self.assertEqual(serve.sessions(), {})
        for cwd, yes in ((serve.ROOT, 1), (serve.ROOT / "projects" / "x", 1), (str(serve.ROOT) + "x", 0), ("D:/Codebase", 0), ("D:/", 0), ("", 0)):
            self.session(cwd); self.assertEqual(len(serve.sessions()), yes, cwd)
        self.session(serve.ROOT, born="5"); self.assertEqual(serve.sessions(), {})   # the number belongs to another program now
        (self.r / "claude/2.json").write_text(""); (self.r / "claude/3.json").write_text("[1]"); self.assertEqual(serve.sessions(), {})
        with mock.patch.dict(os.environ, {"CLAUDE_PID": str(os.getpid())}):
            engine.session(); self.assertEqual(serve.sessions(), {})   # a number that is no Claude session
            self.session("D:/", name=str(os.getpid())); engine.session()   # opened elsewhere, started a media job
        self.assertEqual(serve.sessions(), {str(os.getpid()): self.me}); m = self.s / "sessions" / "4"; m.write_text("9"); serve.sessions(); self.assertFalse(m.exists())

    def test_on_with_a_session_and_off_without(self):
        self.session(serve.ROOT); self.assertEqual(self.tick(plan=True)[1], []); self.assertEqual(self.tick()[1], ["dash on", "comfy on"]); w, d = self.tick(); self.assertEqual(d, []); self.assertIn("all right", w[0])
        (self.r / "claude/1.json").unlink(); (self.s / "dash.json").write_text(json.dumps({"pid": os.getpid(), "born": int(self.me)}))
        self.work = "the queue is at work"; w, d = self.tick(); self.assertEqual(d, []); self.assertIn("all stays on", w[0]); self.work = ""
        self.assertEqual(self.tick()[1], ["comfy off", "dash off"]); (self.s / "dash.json").unlink(); self.assertEqual(self.tick()[1], [])
        self.comfy = True
        with mock.patch.object(engine, "ours", lambda: ""): self.assertEqual(self.tick()[1], [])   # somebody else's ComfyUI
        self.session(serve.ROOT); self.set["server.auto"] = False; self.assertEqual(self.tick()[1], [])

    def test_memory_goes_back_once_after_a_rest(self):
        self.session(serve.ROOT); self.dash = self.comfy = True; j = self.s / "jobs.jsonl"; j.write_text("x"); self.assertEqual(self.tick()[1], [])
        old = time.time() - 16 * 60; os.utime(j, (old, old)); self.work = "a job is on the graphics card"; self.assertEqual(self.tick()[1], []); self.work = ""
        self.set["server.free"] = 0; self.assertEqual(self.tick()[1], []); self.set["server.free"] = 15
        self.assertEqual(self.tick()[1], ["free"]); self.assertEqual(self.tick()[1], [])
        later = time.time() + 5; os.utime(j, (later, later)); self.assertAlmostEqual(serve.idle(later + 1200), 20, delta=0.1)   # a new job: the clock starts again

    def test_stopped_by_hand_stays_off(self):
        self.session(serve.ROOT); self.dash = True
        with mock.patch.object(engine, "ours", lambda: ""): self.real_stop()
        self.assertEqual(self.tick()[1], [])
        (self.r / "claude/1.json").write_text(json.dumps({"pid": os.getppid(), "cwd": str(serve.ROOT), "procStart": str(render.born(os.getppid()))})); self.assertEqual(self.tick()[1], ["comfy on"])

    def test_a_job_that_came_between_is_never_cut(self):
        self.comfy = True
        with mock.patch.object(engine, "gpu", mock.Mock(side_effect=engine.Busy("x"))): w, d = self.tick()
        self.assertEqual(d, []); self.assertIn("later", w[0])

    def test_a_failed_start_is_told_and_not_tried_for_ever(self):
        self.session(serve.ROOT); self.dash = True; told = []
        with mock.patch.object(engine, "start", mock.Mock(side_effect=engine.EngineError("no luck\nlog"))), mock.patch.object(serve.mail, "event", told.append), mock.patch.object(serve.learn, "signal"), contextlib.redirect_stdout(io.StringIO()) as t:
            self.assertEqual([serve.main(["tick"]) for _ in range(4)], [True] * 3 + [False]); self.assertEqual(engine.start.call_count, 3)
        (self.s / "engine.off").unlink(); (self.s / "serve.json").unlink(); told.clear(); self.dash = False   # the page fails first: ComfyUI still has its own count
        with mock.patch.object(serve, "dash_start", lambda: False), mock.patch.object(engine, "start", mock.Mock(side_effect=engine.EngineError("no luck"))) as st, mock.patch.object(serve.mail, "event", told.append), mock.patch.object(serve.learn, "signal"), contextlib.redirect_stdout(io.StringIO()):
            self.work = "x"; [serve.main(["tick"]) for _ in range(3)]; self.work = ""; [serve.main(["tick"]) for _ in range(6)]; self.assertEqual(st.call_count, 3)
        self.assertEqual(len(told), 3); told.pop(); self.dash = True
        with mock.patch.object(serve, "sessions", mock.Mock(side_effect=PermissionError("in use"))), mock.patch.object(serve.mail, "event"), contextlib.redirect_stdout(io.StringIO()): self.assertTrue(serve.main(["tick"]))
        self.assertIn("in use", (self.s / "serve.json").read_text())
        self.assertIn("no luck", t.getvalue()); self.assertEqual(len(told), 2); self.assertIn("FAILED", (self.s / "logs/serve.log").read_text())
        (self.s / "engine.off").unlink()
        with mock.patch.object(engine, "BASE", self.s): self.assertIn("not set up", self.tick()[0][0]); self.assertEqual(self.did, [])

    def test_nothing_starts_during_setup_or_without_the_task(self):
        from lib import locked
        self.session(serve.ROOT)
        with locked("setup"), contextlib.redirect_stdout(io.StringIO()) as t: serve.main(["tick"])
        self.assertIn("setup is at work", t.getvalue()); self.assertEqual(self.did, [])
        with mock.patch.object(serve, "installed", lambda: False): serve.main(["session"]); self.assertEqual(self.did, [])
        with mock.patch.object(serve, "installed", lambda: True), contextlib.redirect_stdout(io.StringIO()): serve.main(["session"])
        self.assertEqual(self.did, ["dash on", "comfy on"])

    def test_a_direct_start_waits_for_setup(self):
        from lib import locked
        real = self.real_start
        with locked("setup"), mock.patch.object(engine, "session"), mock.patch("lib.locked", lambda n, wait=0: locked(n, 0.2)), mock.patch.object(engine, "launch", lambda w: "up"):
            self.assertRaises(engine.Busy, real); self.assertEqual(real(holder=True), "up")
            with mock.patch.dict(os.environ, {"MEDIA_SETUP": "1"}): self.assertEqual(real(), "up")
        asked = []   # a job lets go long before setup's test gives up waiting for the card (200 s), or a good update is undone
        with mock.patch.object(engine, "start", lambda *a: asked.append(a) or (_ for _ in ()).throw(engine.Busy("x"))), mock.patch.object(engine, "gpu", lambda w: contextlib.nullcontext()):
            self.assertRaises(engine.Busy, engine.run, {}, limit=9)
        self.assertLess(asked[0][2], 60)

    def test_the_task(self):
        import xml.dom.minidom
        x = serve.task_xml(); xml.dom.minidom.parseString(x.split("?>", 1)[1]); self.assertIn("PT5M", x); self.assertIn("--headless", x); self.assertIn("serve.py", x); asked = []
        def fake(*a): asked.append(a); return mock.Mock(returncode=0, stdout="", stderr="")
        with mock.patch.object(serve, "schtasks", fake), contextlib.redirect_stdout(io.StringIO()): self.assertEqual((serve.main(["install"]), serve.main(["uninstall"]), serve.main(["x"])), (0, 0, 2))
        self.assertTrue(all(serve.TASK in a for a in asked)); self.assertFalse((self.s / "task.xml").exists())


if __name__ == "__main__":
    unittest.main()
