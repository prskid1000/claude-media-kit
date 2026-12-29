"""Is the setup well, and what grew on the disk. No GPU, no network. Run: python -X utf8 test_care.py"""
import json, os, time, unittest
import kit
import care, fetch, render, studio   # noqa: E402
from lib import save   # noqa: E402

P = kit.R / "projects" / "Sea"
HOME = kit.R / "home"


class T(unittest.TestCase):
    def setUp(self):
        kit.empty(); self.k = kit.R / ".claude" / "kit.json"; self.was = self.k.read_text("utf-8") if self.k.exists() else "{}"; self.k.write_text("{}"); self.set = kit.R / ".claude" / "settings.json"; self.hooks = self.set.read_text("utf-8")
        fetch.MODELS = kit.R / "comfy" / "models"; care.free = lambda: 500
        for i in fetch.ITEMS: fetch.dest(i).parent.mkdir(parents=True, exist_ok=True); fetch.dest(i).write_text("x")
        save(P / "project.json", {"name": "sea", "kind": "film"}); save(P / "shots/s01.json", {"id": "s01"})

    def tearDown(self):
        self.k.write_text(self.was, "utf-8"); self.set.write_text(self.hooks, "utf-8")

    def bad(self):
        return "\n".join(care.health(HOME)[0])

    def test_all_well(self):
        bad, seen = care.health(HOME); self.assertEqual(bad, []); self.assertIn("1 productions", seen); self.assertIn("all well", seen)

    def test_each_fault_is_named_with_its_cure(self):
        (kit.S / "lessons.json").write_text('[{"id": 1'); (kit.S / "mail.jsonl").write_text('{"n": 1}\n{"n": 2\n'); (P / "shots/s01.json").write_text("{"); (P / "project.json").write_text('{"name": "sea", "ki'); self.k.write_text('{"limits.video": 99, "limits.vido": 3}')
        fetch.dest(fetch.ITEMS[0]).unlink(); d = json.loads(self.hooks); del d["hooks"]["PreToolUse"]; self.set.write_text(json.dumps(d))
        render.put({"id": 1, "state": "failed", "project": "", "shot": "", "cmd": ["media.py"], "cwd": ".", "tries": 1})
        t = self.bad()
        for x in ("lessons.json: cannot be read", "mail.jsonl: 1 rows", "sea: shots/s01.json cannot be read", "care.py old", "studio.py mend sea", "limits.video = 99 is not allowed, 3 counts", "no setting is called limits.vido", "1 of ", "for PreToolUse: no guard", "1 failed jobs"): self.assertIn(x, t)
        self.assertIn("PROBLEM", kit.go(self, "care.py", "health", code=1))

    def test_a_session_that_the_hooks_do_not_reach(self):
        f = HOME / "".join(c if c.isalnum() else "-" for c in str(kit.R)) / "abcd1234-x.jsonl"; f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(json.dumps({"type": "user", "message": {"content": "<task-notification>done"}}) + "\n"); self.assertNotIn("abcd1234", self.bad())
        f.write_text(json.dumps({"type": "user", "message": {"content": "make the rain softer"}}) + "\n"); self.assertIn("no hook of the kit arrives in session abcd1234", self.bad())
        (kit.S / "owner.jsonl").write_text(json.dumps({"session": "abcd1234-x", "text": "make the rain softer"}) + "\n"); self.assertNotIn("abcd1234", self.bad()); f.unlink()

    def test_what_grew(self):
        for n, mb, old in (("takes/s01-v1.mp4", 3, 0), ("takes/s01-v2.mp4", 2, 0), ("takes/s00-v1.mp4", 5, 30), ("work/x.png", 1, 0)):
            f = P / n; f.parent.mkdir(exist_ok=True); f.write_bytes(b"0" * mb * 1000000); os.utime(f, (time.time() - old * 86400,) * 2)
        (kit.S / "jobs.jsonl").write_text(json.dumps({"id": "a", "tag": "video.make", "made": [str(P / "takes/s01-v1.mp4")]}) + "\n"); (kit.S / "verdicts.jsonl").write_text('{"job": "a", "pass": false}\n')
        t = kit.go(self, "care.py", "grew"); self.assertIn("sea: 6.0 MB new, 11.0 MB in all, refused takes 3.0 MB, trials (work/) 1.0 MB", t); self.assertIn("11.0 MB new", kit.go(self, "care.py", "grew", 40)); kit.go(self, "care.py", "grew", 0, code=2)


if __name__ == "__main__":
    unittest.main()
