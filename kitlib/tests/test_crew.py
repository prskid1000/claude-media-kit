"""Two agents, one shot; cut agents; rules, stops and messages that reach them; damaged files; what is asked or queued twice. No GPU. Run: python -X utf8 test_crew.py"""
import json, os, subprocess, sys, tempfile, time, unittest
from pathlib import Path
from unittest import mock

K = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(K))


class T(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory(ignore_cleanup_errors=True); self.r = Path(self.t.name); self.s = self.r / "state"
        self.env = dict(os.environ, MEDIA_ROOT=str(self.r), MEDIA_STATE=str(self.s), PYTHONIOENCODING="utf-8", USERPROFILE=str(self.r), HOME=str(self.r))
        self.sub = self.r / "s" / "subagents"; self.sub.mkdir(parents=True)
        for a in ("a1", "a2"):
            (self.sub / f"agent-{a}.jsonl").write_text(json.dumps({"type": "user", "message": {"role": "user", "content": f"order of {a}: animate the rain"}}) + "\n")
        self.go("studio.py", "new", "film", "sea", "x"); self.go("studio.py", "new", "film", "hill", "x")

    def tearDown(self):
        self.t.cleanup()

    def go(self, *a, code=0, stdin=None):
        r = subprocess.run([sys.executable, "-X", "utf8", str(K / a[0]), *a[1:]], input=stdin, capture_output=True, text=True, encoding="utf-8", env=self.env, cwd=self.r)
        self.assertEqual(r.returncode, code, r.stdout + r.stderr)
        return r.stdout + r.stderr

    def hook(self, kind, agent=None, code=0, **j):
        return self.go("studio.py", "hook", kind, code=code, stdin=json.dumps({"transcript_path": str(self.r / "s.jsonl"), "session_id": "s", **({"agent_id": agent, "agent_type": "toony"} if agent else {}), **j}))

    def test_new_flags_reach_the_producer_once(self):
        q = self.s / "queue"; q.mkdir(parents=True, exist_ok=True)
        def bad(i):
            (q / f"{i:05d}.json").write_text(json.dumps({"id": i, "state": "failed", "project": "sea", "shot": "s01", "cmd": ["media.py", "image", "make"], "added": "2026-12-28T20:00:00", "cwd": ""})); (q / f"{i:05d}.log").write_text("FAILED: no such file")
        bad(1); self.env["CLAUDE_CODE_ENTRYPOINT"] = "sdk-py"; self.assertEqual(self.hook("stop"), ""); self.env["CLAUDE_CODE_ENTRYPOINT"] = "cli"   # a script's session does not use it up
        self.assertEqual(self.hook("stop", "a1"), ""); self.assertEqual(self.hook("stop", stop_hook_active=True), "")
        t = self.hook("stop"); self.assertIn("block", t); self.assertIn("no such file", t); self.assertEqual(self.hook("stop"), "")
        bad(2); (self.s / "stops.json").write_text('{"*": "x"}'); self.assertEqual(self.hook("stop"), "")   # the owner said stop
        (self.s / "stops.json").unlink(); (self.s / "flags-told.json").write_text("5"); self.assertIn("block", self.hook("stop"))
        d = self.r / "projects/odd"; d.mkdir(parents=True); (d / "project.json").write_text('{"name": "odd", "faults": 5}'); bad(3); self.hook("stop")   # never a crash

    def claim(self, agent, shot="s01", code=0, n="sea"):
        c = f'python -X utf8 D:/Media/.claude/kitlib/studio.py claim {n} {shot} toony "try 2, takes/s01-v2.mp4, next: rain"'
        t = self.hook("guard", agent, code, tool_name="Bash", tool_input={"command": c})
        if not code:
            self.go("studio.py", "claim", n, shot, "toony", "try 2"); t += self.hook("tool", agent, tool_name="Bash", tool_input={"command": c})
        return t

    def test_one_shot_one_agent(self):
        self.claim("a1"); self.claim("a1"); self.assertIn("another toony who is at work", self.claim("a2", code=2)); self.claim("a2", "s02")
        add = {"tool_name": "Bash", "tool_input": {"command": "python D:/x/render.py add --project sea --shot s01 -- media.py image make"}}
        self.assertIn("belongs to another", self.hook("guard", "a2", 2, **add)); self.assertNotIn("belongs", self.hook("guard", "a1", **add)); self.assertNotIn("belongs", self.hook("guard", **add))
        os.utime(self.sub / "agent-a1.jsonl", (1, 1)); self.claim("a2")

    def test_rule_and_stop_reach_those_at_work(self):
        self.claim("a1"); self.claim("a2", n="hill")
        self.go("studio.py", "rule", "sea", "no red hats")
        self.assertIn("no red hats", self.hook("tool", "a1")); self.assertEqual(self.hook("tool", "a1"), ""); self.assertNotIn("red hats", self.hook("tool", "a2"))
        self.go("studio.py", "stop", "sea"); self.assertIn("OWNER SAID STOP to sea", self.hook("tool", "a1")); self.assertNotIn("STOP", self.hook("tool", "a2"))

    def test_damaged_production(self):
        f = self.r / "projects/sea/project.json"; self.assertIn("is fine", self.go("studio.py", "mend", "sea", code=1))
        w = self.s / "wip/sea/20260101-000000/project.json"; w.parent.mkdir(parents=True); w.write_bytes(f.read_bytes()); b = self.s / "wip/sea/20260102-000000/project.json"; b.parent.mkdir(); b.write_bytes(b"\0" * 50)
        f.write_bytes(b"\0" * 400); t = self.go("studio.py", "status"); self.assertIn("DAMAGED", t); self.assertIn("20260101", t); self.assertIn("hill (film)", t); self.hook("after"); self.hook("start")
        self.go("studio.py", "mend", "sea"); self.assertIn("sea (film)", self.go("studio.py", "status")); self.assertEqual(len(list(f.parent.glob("project.damaged-*"))), 1)

    def test_old_claims_stay_in_sight(self):
        self.claim("a1"); f = self.r / "projects/sea/project.json"; d = json.loads(f.read_text("utf-8")); d["working"]["s01"]["at"] = time.time() - 9 * 3600; f.write_text(json.dumps(d))
        self.assertIn("LEFT OFF s01: toony, 9 h ago (try 2)", self.go("studio.py", "status", "sea"))

    def test_same_question_once(self):
        ask = lambda q, *x: self.go("studio.py", "ask", "sea", q, "--options", "A yes; B no", "--recommend", "A", *x)
        ask("May the hero wear a real brand on scene 4?"); self.assertIn("ASKED already", ask("May the hero wear a real brand in scene 4?")); ask("May the hero wear a real brand on scene 7?"); ask("May the hero wear a real brand on scene 4?", "--again")
        self.assertEqual(len(json.loads((self.r / "projects/sea/project.json").read_text("utf-8"))["asks"]), 3)

    def test_message_to_nobody(self):
        self.assertIn("no scripty works now", self.go("mail.py", "send", "scripty", "is the end fixed?", "--from", "cutty")); self.assertIn("waits for a scripty", self.go("mail.py", "inbox", "bossy"))

    def test_queue_twice_wait_and_finished_before_the_cut(self):
        a = ["render.py", "add", "--", "media.py", "image", "make", "--text", "a red kite", "--out", "k"]
        self.go(*a); self.assertIn("job 1 (waiting) makes this already", self.go(*a, code=1)); self.go("render.py", "add", "--", "media.py", "image", "make", "--text", "a red kite", "--out", "k2")
        self.assertIn("not running", self.go("render.py", "wait", "1", code=1))
        with mock.patch.dict(os.environ, self.env):
            for m in ("lib", "conf", "care", "learn", "mail", "render"): sys.modules.pop(m, None)
            import render
            for i in (1, 2): j = render.get(i); j.update(state="running", tries=1, started=time.time() - 60, cwd=str(self.r)); render.put(j)
            from PIL import Image; (self.r / "k.png").write_bytes(b"1"); self.assertFalse(render.finished(render.get(1))); Image.new("L", (4, 4)).save(self.r / "k.png"); Image.new("L", (4, 4)).save(self.r / "k2.new.png"); render.recover()
            self.assertEqual([render.get(i)["state"] for i in (1, 2)], ["done", "waiting"])
            (self.s / "queue" / "00001.log").write_text("k.flac\nLOOK: 10 words in 1.5 s\n", "utf-8"); t = self.go("render.py", "wait", "1"); self.assertIn("1 done", t); self.assertIn("1 LOOK: 10 words", t)
            for m in ("lib", "conf", "care", "learn", "mail", "render"): sys.modules.pop(m, None)

    def test_cut_agents_are_seen(self):
        with mock.patch.dict(os.environ, self.env):
            import studio
            f = self.sub / "agent-z.jsonl"; f.write_text(json.dumps({"type": "assistant", "isApiErrorMessage": True, "message": {"content": [{"type": "text", "text": "You've hit your limit, resets 5pm"}]}}) + "\n"); f.with_name("agent-z.meta.json").write_text('{"agentType": "arty", "description": "d"}'); os.utime(f, (time.time() - 60,) * 2)
            with mock.patch.object(studio, "agents", lambda *a: [f]):
                self.assertEqual(studio.crew()[0][2::2], ("cut", "You've hit your limit, resets 5pm"))

    def test_lessons_by_file_by_order_and_after_a_compaction(self):
        self.go("studio.py", "learn", "pages need a gutter of 24", "--about", "manga"); self.go("learn.py", "cue", "1", r"file:pages/.*\.json"); self.go("studio.py", "learn", "rain runs down at one speed", "--about", "effects"); self.go("learn.py", "cue", "2", "task:rain")
        e = {"tool_name": "Edit", "tool_input": {"file_path": "D:\\Media\\projects\\sea\\pages\\001.json"}}
        t = self.hook("guard", "a1", **e); self.assertIn("gutter", t); self.assertIn("rain runs", t); self.assertEqual(self.hook("guard", "a1", **e), ""); self.hook("after", "a1"); self.assertIn("gutter", self.hook("guard", "a1", **e))
        self.go("learn.py", "cue", "1", "file:", code=1)

    def test_a_new_number_replaces_the_old_one(self):
        t = lambda x, **k: self.go("studio.py", "learn", x, "--about", "clips", **k)
        t("small faces need --mp 1 at least"); t("small faces need --mp 2 at least"); s = self.go("studio.py", "lessons"); self.assertIn("--mp 2", s); self.assertNotIn("--mp 1", s)

    def test_retro_needs_verdicts(self):
        self.s.mkdir(exist_ok=True)
        for k in range(12): (self.s / "signals.jsonl").open("a").write(json.dumps({"id": f"i{k}", "t": time.time() - 4000 * k, "kind": "failure", "about": "media.py video", "text": "the clip broke in the middle", "who": f"w{k % 3}", "run": ""}) + "\n")
        self.assertIn("no verdict", self.go("learn.py", "retro", "done", "--rest", "later", code=1)); self.go("learn.py", "judge", "g-i11", "reject", "a test"); self.go("learn.py", "retro", "done")

    def test_the_first_error_line_is_kept(self):
        self.hook("failed", tool_input={"command": "python D:/Media/.claude/kitlib/film.py cut x"}, error="film.py: error: no such shot s99\nUsage: film.py ...\n  more\nExit codes: 2 usage"); self.assertIn("no such shot s99", (self.s / "signals.jsonl").read_text("utf-8")); n = (self.s / "signals.jsonl").read_text("utf-8")
        for c in ("look.py", "look.py --help 2>&1 | head -40", "film.py pick", "media.py audio -h"):   # reading the help is no fault
            self.hook("failed", tool_input={"command": f"python D:/Media/.claude/kitlib/{c}"}, error="look: x\nUsage: look.py ...\nExit codes: 2 usage")
        self.assertEqual((self.s / "signals.jsonl").read_text("utf-8"), n)


if __name__ == "__main__":
    unittest.main()
