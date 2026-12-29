import json, os, shutil, subprocess, sys, tempfile, time, unittest
from pathlib import Path

KIT = Path(__file__).resolve().parents[1]


class T(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory(ignore_cleanup_errors=True); r = Path(self.t.name)
        shutil.copytree(KIT, r / ".claude" / "kitlib", ignore=shutil.ignore_patterns("__pycache__", "tests"))
        self.k, self.h, self.s = r / ".claude" / "kitlib", r / "projects" / "sea", r / "state"
        self.env = dict(os.environ, MEDIA_ROOT=str(r), MEDIA_STATE=str(self.s), PYTHONIOENCODING="utf-8")
        for d in ("shots", "takes", "out"): (self.h / d).mkdir(parents=True)
        (self.s / "queue").mkdir(parents=True)
        self.js("project.json", {"name": "sea", "kind": "film", "stage": "brief", "next": "", "assets": {"character/mira": 2}, "approved": {}, "faults": [], "gates_off": []})
        for i in ("s01", "s02", "s03"): self.js(f"shots/{i}.json", {"id": i, "assets": ["character/mira"] if i != "s03" else [], "action": "she waits", "questions": ["ear: is the accent of Lucknow right?"] if i == "s01" else []})
        (self.h / "script.md").write_text("# Sea\n- S1: she never takes off the ring\n- S2: the lamp dies at midnight\n", "utf-8")

    def tearDown(self): self.t.cleanup()
    def js(self, f, d): (self.h / f).write_text(json.dumps(d), "utf-8")
    def get(self, f): return json.loads((self.h / f).read_text("utf-8"))

    def go(self, *a, code=0, by="story.py"):
        r = subprocess.run([sys.executable, "-X", "utf8", str(self.k / by), *a], capture_output=True, text=True, encoding="utf-8", env=self.env)
        self.assertEqual(r.returncode, code, r.stdout + r.stderr); return r.stdout + r.stderr

    def test_next_line_and_time(self):
        t = self.go("next", "sea"); self.assertIn("s01: nothing made yet", t); (self.h / "takes" / "s01-v1.mp4").write_bytes(b"1"); (self.h / "takes" / "s01-v10.mp4").write_bytes(b"1")
        self.assertIn("s01-v10.mp4 waits for picky", self.go("next", "sea"))
        f = str((self.h / "takes" / "s01-v10.mp4").resolve())
        (self.s / "jobs.jsonl").write_text(json.dumps({"id": "a", "at": "2026-12-28T10:10:00", "tag": "video.make", "size": "1", "seconds": 300, "ok": True, "made": [f]}) + "\n" + json.dumps({"id": "b", "at": "2026-12-28T10:10:00", "tag": "x", "size": "1", "seconds": 300, "ok": True, "made": [f.replace("sea", "seagull")]}) + "\n")
        (self.s / "verdicts.jsonl").write_text(json.dumps({"job": "a", "pass": False, "why": "six fingers", "by": "picky", "at": "2026-12-28T10:20:00"}) + "\n")
        self.assertIn("was refused (six fingers)", self.go("next", "sea")); t = self.go("line", "sea"); self.assertLess(t.index("video.make"), t.index("refused s01-v10.mp4: six fingers")); self.assertIn("in 1 jobs", self.go("time", "sea"))
        self.js("project.json", {**self.get("project.json"), "asks": [{"n": 1, "q": "Which ring?", "options": "A gold; B silver", "recommend": "A", "blocks": ["s01"]}]}); self.assertIn("s01: waits for the owner: question 1", self.go("next", "sea"))
        t = self.go("brief", "sea"); self.assertIn("We would take: A", t); self.assertIn("is the accent of Lucknow right?", t)
        self.assertIn("no production nobody", self.go("next", "nobody", code=1)); self.go("wrong", "sea", code=2)

    def test_touches(self):
        self.js("edit.json", {"clips": [{"shot": "s01"}, {"shot": "s02"}, {"shot": "s03"}]}); self.js("shots/s04.json", {"id": "s04", "first_from": "s02"})
        t = self.go("touches", "sea", "character/mira@2"); self.assertIn("shot s01\n", t); self.assertIn("shot s02\n", t); self.assertNotIn("s03", t); self.assertIn("shot s04: joins", t); self.assertIn("edit.json: cut again (2 clips)", t)
        self.js("shots/s10.json", {"id": "s10"}); self.assertNotIn("s10", self.go("touches", "sea", "s1")); self.assertIn("nothing in sea", self.go("touches", "sea", "s1"))

    def test_decisions_and_promises(self):
        self.go("decide", "sea", "short", "--why", "it is so", "--by", "cutty", code=1); self.go("decide", "sea", "the jump cut at the door stays", "--why", "it shows her panic", "--by", "cutty", "--assumed")
        self.assertIn("jump cut", self.go("brief", "sea")); self.assertIn("she never takes off the ring -> NO SHOT", self.go("covered", "sea", code=1))
        self.js("shots/s01.json", {**self.get("shots/s01.json"), "proves": ["S1", "S2"]}); self.assertIn("-> s01", self.go("covered", "sea"))

    def test_mark_and_back(self):
        self.go("mark", "sea", "first"); [self.assertIn("not used before", self.go("mark", "sea", n, code=1)) for n in ("first", "../x")]
        self.js("shots/s01.json", {"id": "s01", "action": "she runs"}); self.js("shots/s09.json", {"id": "s09"}); (self.h / "takes" / "s01-v1.mp4").write_bytes(b"1")
        self.js("project.json", {**self.get("project.json"), "rules": ["no red"], "assets": {}})
        self.assertIn("no mark nope: first", self.go("back", "sea", "nope", code=1)); q = self.s / "queue" / "00001.json"; q.write_text(json.dumps({"id": 1, "state": "waiting", "project": "sea", "shot": "s01", "cmd": ["media.py"]})); self.assertIn("jobs [1]", self.go("back", "sea", "first", code=1)); q.unlink(); self.go("back", "sea", "first"); d = self.get("project.json")
        self.assertEqual((self.get("shots/s01.json")["action"], (self.h / "shots/s09.json").exists(), d["rules"], d["assets"], (self.h / "takes/s01-v1.mp4").exists()), ("she waits", False, ["no red"], {"character/mira": 2}, True))
        now = [x for x in self.go("marks", "sea").split() if x.startswith("before-")][0]; self.go("back", "sea", now); self.assertTrue((self.h / "shots/s09.json").exists()); self.assertEqual(self.get("shots/s01.json")["action"], "she runs")

    def test_going_back_keeps_todays_verdicts(self):
        s = lambda i, **k: self.js(f"shots/{i}.json", {"id": i, "action": "she waits", "questions": ["ok?"], **k}); s("s01", take="takes/s01-v1.mp4", seen="yes @1", seen_by="picky"); s("s02"); s("s03", take="takes/s03-v1.mp4")
        (self.h / "pages").mkdir(); self.js("pages/001.json", {"rows": [{"panels": [{"id": "p1", "picture": "old", "art": "panels/a.png", "seen": "yes"}]}]}); self.go("mark", "sea", "first")
        s("s01", action="she runs"); s("s02", action="she runs", take="takes/s02-v1.mp4", seen_by="picky", of="1"); self.js("pages/001.json", {"rows": [{"panels": [{"id": "p1", "picture": "new", "art": None}]}]}); (self.h / "shots/s03.json").unlink()
        self.go("back", "sea", "first"); a, b, c = (self.get(f"shots/s0{i}.json") for i in (1, 2, 3)); q = self.get("pages/001.json")["rows"][0]["panels"][0]
        self.assertEqual((a["action"], a.get("take"), a.get("seen"), b["action"], b["take"], b["seen_by"], c["take"], q["picture"], q["art"], "seen" in q), ("she waits", None, None, "she waits", "takes/s02-v1.mp4", "picky", "takes/s03-v1.mp4", "old", None, False))
        (self.h / "shots/s02.json").write_text("{broken"); self.go("back", "sea", "first"); self.assertEqual(self.get("shots/s02.json")["action"], "she waits")
        self.assertIn("no mark", self.go("back", "sea", "first/../mark-first", code=1))

    def test_table(self):
        self.js("edit.json", {"size": "10x10", "clips": [{"shot": "s01"}]}); self.assertIn("not cut", self.go("table", "sea"))
        (self.h / "out" / "sea-v1.mp4").write_bytes(b"1"); self.js("out/sea-v1.mp4.cut.json", {"plan": {"size": "10x10", "clips": [{"shot": "s02"}]}}); self.assertIn("v1 OUT OF DATE, not judged", self.go("table", "sea"))

    def test_facts_of_one_work(self):
        self.assertIn("F1 noted", self.go("fact", "sea", "clothes", "mira", "s02", "her sleeve is torn")); self.assertIn("F2", self.go("fact", "sea", "knows", "mira", "s01", "the lamp is broken"))
        t = self.go("facts", "sea"); self.assertLess(t.index("lamp"), t.index("sleeve")); self.assertNotIn("lamp", self.go("facts", "sea", "nobody")); self.go("fact", "sea", "clothes", "mira", "s99", "her sleeve is torn", code=1)
        with (self.h / "facts.jsonl").open("a", encoding="utf-8") as f: f.write('{"id": "F3", "type": "mood"}\n')
        self.assertIn("WRONG F3", self.go("facts", "sea", code=1))

    def test_fields_by_command(self):
        self.assertIn("s01: action=she waits", self.go("fields", "sea", "--fields", "action")); self.assertNotIn("s02", self.go("fields", "sea", "s01"))
        self.go("set", "sea", "s01", "action=she stands up", 'line.text=Go.', "seconds=6", "--by", "camy", code=1); x = self.get("shots/s01.json"); self.assertEqual((x["action"], x["line"]["text"], x["seconds"]), ("she stands up", "Go.", 6))
        for a in (("take=1", "--by", "camy"), ("action=x", "--by", "picky")): self.assertIn("NO", self.go("set", "sea", "s01", *a, code=1))


if __name__ == "__main__":
    unittest.main()
