"""One search through all records, and does a repair hold. No GPU, no network. Run: python -X utf8 test_records.py"""
import json, time, unittest
import kit
import learn   # noqa: E402
from lib import save   # noqa: E402

DAY, NOW = 86400, time.time()


class T(unittest.TestCase):
    def setUp(self):
        kit.empty()

    def rows(self, name, *xs):
        (kit.S / name).write_text("".join(json.dumps(x) + "\n" for x in xs), "utf-8")

    def test_find_looks_everywhere(self):
        learn.teach("rain on glass drew stripes -> say single drops"); p = kit.R / "projects" / "Sea"; (p / "notes").mkdir(parents=True); (p / "notes/plan.md").write_text("Light from the left.\n\nThe glass stays dry, no rain on it.\n")
        save(p / "project.json", {"name": "sea", "rules": ["never rain on glass"], "decisions": [{"n": 1, "on": "2026-12-20T10:00:00", "what": "rain only behind the glass", "why": "it hid the face", "by": "camy"}], "asks": [{"n": 1, "at": "2026-12-21T10:00:00", "q": "Rain on the glass?", "options": "A; B", "answer": "B"}], "faults": [{"n": 1, "at": "2026-12-21T10:00:00", "text": "glass without rain", "fixed": False}]})
        self.rows("owner.jsonl", {"at": "2026-12-22T10:00:00", "text": "I like the rain on the glass"}, {"at": "2026-12-22T10:00:00", "by": "brief", "text": "rain glass, an order"}); self.rows("mail.jsonl", {"n": 1, "at": NOW, "from": "camy", "to": "arty", "text": "rain glass please"})
        self.rows("jobs.jsonl", {"id": "a", "tag": "x", "made": ["D:/x/s01-v1.mp4"], "at": "2026-12-22T10:00:00"}); self.rows("verdicts.jsonl", {"job": "a", "pass": False, "why": "rain runs up the glass"})
        t = learn.find("rain on glass", 20)
        for x in ("lesson 1", "sea: decided by camy", "because it hid the face", "sea: the owner's rule", "sea: question 1", "sea: fault 1 OPEN", "notes/plan.md", "the owner wrote", "mail 1 camy to arty", "s01-v1.mp4 refused"): self.assertIn(x, t)
        self.assertNotIn("an order", t); self.assertNotIn("Light from", t); self.assertTrue(t.startswith(time.strftime("%d %b %Y", time.localtime(NOW))))
        self.assertEqual(len(kit.go(self, "learn.py", "find", "rain on glass", 3).splitlines()), 3); self.assertIn("nobody wrote", kit.go(self, "learn.py", "find", "purple elephant")); kit.go(self, "learn.py", "find", "the", code=1)

    def test_a_damaged_record_hides_nothing_else(self):
        (kit.S / "lessons.json").write_text("[{"); (kit.R / "projects/Sea").mkdir(); (kit.R / "projects/Sea/project.json").write_text('{"name": "sea"'); self.rows("owner.jsonl", {"at": "2026-12-22T10:00:00", "text": "soft rain please"})
        self.assertIn("soft rain", learn.find("rain"))

    def line(self, before, after, idle=False):
        """One issue seen on these days before and after its repair 20 days ago."""
        kit.empty(); t0 = NOW - 20 * DAY; sig = lambda t: {"id": f"{int(t)}"[-8:], "t": t, "kind": "defect", "about": "takes", "text": "the hand has six fingers", "who": "a", "run": "p"}
        self.rows("signals.jsonl", *[sig(t0 - d * DAY) for d in before], *[sig(t0 + d * DAY) for d in after])
        self.rows("jobs.jsonl", *[{"id": str(d), "tag": "x", "at": time.strftime("%Y-%m-%dT12:00:00", time.localtime(NOW - d * DAY))} for d in range(0, 30) if not idle or d >= 20])
        learn.decide(learn.groups()[0]["id"], "fixed", "fix", "say five fingers"); d = learn.read(learn.ISSUES, {}); next(iter(d.values()))["t"] = t0 + 1; save(learn.ISSUES, d)
        return learn.effect()[0]

    def test_effect(self):
        self.assertTrue(self.line([5, 4, 3, 2, 1], []).startswith("HOLDS")); self.assertTrue(self.line([5, 4, 3, 2, 1], [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15]).startswith("DOES NOT HOLD"))
        self.assertTrue(self.line([5, 4, 3, 2, 1], [4]).startswith("LESS OFTEN")); self.assertTrue(self.line([5, 4, 3, 2, 1], [], idle=True).startswith("TOO EARLY"))   # nobody worked since: proves nothing
        self.assertIn("say five fingers", kit.go(self, "learn.py", "effect"))

    def test_a_repair_opens_again_when_the_old_signals_are_gone(self):
        self.line([5, 4, 3], []); self.assertEqual(learn.issues(), []); (kit.S / "signals.jsonl").unlink(); self.assertIn("1 more repairs and lessons cannot be measured", learn.effect()[0])
        self.rows("signals.jsonl", {"id": "newnew11", "t": NOW, "kind": "defect", "about": "takes", "text": "a hand with six fingers", "who": "b", "run": "q"}, {"id": "newnew22", "t": NOW, "kind": "defect", "about": "sfx", "text": "rain much too loud", "who": "b", "run": "q"})
        self.assertEqual([(s, g["id"]) for s, g, _ in learn.issues()], [("again", "g-newnew"), ("open", "g-newnew")]); self.assertIn("came 1 times since", learn.effect()[0]); self.assertIn("did not hold: say five fingers", learn.digest())


if __name__ == "__main__":
    unittest.main()
