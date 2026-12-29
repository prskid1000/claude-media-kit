"""What a finished second or page costs, and how far off the estimates are. ffmpeg makes the small film; no GPU, no network. Run: python -X utf8 test_cost.py"""
import json, subprocess, time, unittest
import kit
from lib import save   # noqa: E402


class T(unittest.TestCase):
    def setUp(self):
        kit.empty(); self.jobs, self.said = [], []

    def job(self, p, name, minutes, ok=None):
        i = f"j{len(self.jobs)}"; self.jobs.append({"id": i, "tag": "video.make", "size": "", "seconds": minutes * 60, "at": time.strftime("%Y-%m-%dT%H:%M:%S"), "ok": True, "made": [str(p / name)]})
        if ok is not None: self.said.append({"job": i, "pass": ok})
        (kit.S / "jobs.jsonl").write_text("".join(json.dumps(x) + "\n" for x in self.jobs)); (kit.S / "verdicts.jsonl").write_text("".join(json.dumps(x) + "\n" for x in self.said))

    def film(self, n, seconds):
        p = kit.R / "projects" / n; (p / "out").mkdir(parents=True); save(p / "project.json", {"name": n.lower(), "kind": "film", "asks": [{"n": 1, "at": "2026-12-20T10:00:00", "answered": "2026-12-20T13:00:00"}]})
        subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", f"color=c=red:s=64x64:d={seconds}", str(p / "out/film-v1.mp4")], check=True); save(p / "out/film-v1.mp4.cut.json", {})
        return p

    def test_a_film_beside_another(self):
        a, b = self.film("Sea", 10), self.film("Land", 5); (a / "out/animatic-v9.mp4").write_bytes(b"x"); save(a / "out/animatic-v9.mp4.cut.json", {})
        self.job(a, "takes/s01-v1.mp4", 10, False); self.job(a, "takes/s01-v2.mp4", 20, True); self.job(a, "takes/s02-v1.mp4", 10); self.job(b, "takes/s01-v1.mp4", 5, True)
        (kit.S / "context").mkdir(); (kit.S / "context/ab12.on").write_text("sea"); save(kit.S / "tokens.json", {"C:\\x\\agent-ab12.jsonl": {"hours": {"1": [5, 5, 42000]}}})
        t = kit.go(self, "story.py", "cost", "sea")
        for x in ("40 min of the graphics card in 3 jobs for 2 different things", "20 min passed (50%), 10 min refused (25%), 10 min judged by nobody (25%)", "finished: 10 s, so 4.0 min for each second", "others of the kind film: land 1.0", "waited for the owner: 3.0 h", "42 thousand tokens"): self.assertIn(x, t)
        t = kit.go(self, "story.py", "cost").splitlines(); self.assertTrue(t[0].startswith("sea (film): 4.0 min") and t[1].startswith("land"), t); kit.go(self, "story.py", "cost", "nobody", code=1)

    def test_pages_and_nothing_finished(self):
        p = kit.R / "projects" / "Crow"; save(p / "project.json", {"name": "crow", "kind": "manga"}); save(p / "pages/001.json", {"panels": [{"art": "a.png"}, {"art": "b.png"}]}); save(p / "pages/002.json", {"panels": [{"art": "a.png"}, {}]})
        self.assertIn("nothing was made", kit.go(self, "story.py", "cost", "crow")); self.job(p, "panels/001-p1-v1.png", 3, True); self.assertIn("finished: 1 pages, so 3.0 min for each page", kit.go(self, "story.py", "cost", "crow"))
        (p / "pages/001.json").write_text("{"); self.assertIn("nothing is finished yet", kit.go(self, "story.py", "cost", "crow")); (p / "project.json").write_text('{"name": "crow"'); self.assertIn("nothing was made yet", kit.go(self, "story.py", "cost"))

    def test_estimates(self):
        steady, wild = [100, 101, 99, 100, 102, 98, 100, 100, 101, 99], [100, 100, 100, 100, 300, 100, 100, 310, 100, 100]
        (kit.S / "jobs.jsonl").write_text("".join(json.dumps({"id": "x", "tag": t, "size": "8x8", "seconds": s, "ok": True, "peak_mb": 5}) + "\n" for t, xs in (("image.make", steady), ("video.make", wild), ("sfx.make", [5] * 7)) for s in xs))
        t = kit.go(self, "studio.py", "estimates").splitlines(); self.assertEqual(len(t), 2, t); self.assertTrue(t[0].startswith("video.make 8x8") and "3.0 times" in t[0] and "Plan with 30" in t[0], t[0]); self.assertIn("1% beside", t[1])
        self.assertIn("one in ten took 3.0 times as long", kit.go(self, "studio.py", "estimate", "video.make", "8x8", 4)); self.assertNotIn("one in ten", kit.go(self, "studio.py", "estimate", "image.make", "8x8")); self.assertIn("8 runs or more", kit.go(self, "studio.py", "estimates", "sfx"))


if __name__ == "__main__":
    unittest.main()
