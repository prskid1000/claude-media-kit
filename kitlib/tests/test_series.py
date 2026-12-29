"""Three small episodes with planted breaks between them. No GPU. Run: python -X utf8 test_series.py"""
import json, os, shutil, subprocess, sys, tempfile, unittest
os.environ["MEDIA_PORT"] = "1"
from pathlib import Path

KIT = Path(__file__).resolve().parents[1]


class T(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory(ignore_cleanup_errors=True); r = Path(self.t.name); self.r = r / "projects"
        shutil.copytree(KIT, r / ".claude" / "kitlib", ignore=shutil.ignore_patterns("__pycache__", "tests"))
        self.k, self.env = r / ".claude" / "kitlib", dict(os.environ, MEDIA_ROOT=str(r), MEDIA_STATE=str(r / "state"), PYTHONIOENCODING="utf-8")
        for i, e in enumerate(("e1", "e2", "e3")):
            (self.r / e / "shots").mkdir(parents=True); (self.r / e / "takes").mkdir()
            self.js(f"{e}/project.json", {"name": e, "kind": "episode", "assets": {"character/mira": 1 + (i == 2)}})
        self.go("new", "s", "The Lamp", "--again", "अब तक")
        for e in ("e1", "e2", "e3"):
            self.go("add", "s", e, "--point", f"point of {e}")

    def tearDown(self): self.t.cleanup()
    def js(self, f, d): (self.r / f).write_text(json.dumps(d, ensure_ascii=False), "utf-8")
    def get(self): return json.loads((self.r / "s/series.json").read_text("utf-8"))

    def go(self, *a, code=0, script="series.py"):
        r = subprocess.run([sys.executable, "-X", "utf8", str(self.k / script), *map(str, a)], capture_output=True, text=True, encoding="utf-8", env=self.env)
        self.assertEqual(r.returncode, code, r.stdout + r.stderr); return r.stdout

    def shot(self, e, i, color=None, **k):
        d = {"id": i, "seconds": 3, "assets": [], "from": 0, "questions": [], **k}
        if color:
            f = self.r / e / "takes" / f"{i}.mp4"; subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"testsrc2=s=320x180:r=24:d=3,hue=h={color}", "-f", "lavfi", "-i", "sine=r=48000:d=3", "-c:v", "libx264", "-pix_fmt", "yuv420p", str(f)], check=True); d["take"] = f"takes/{i}.mp4"
        self.js(f"{e}/shots/{i}.json", d)

    def test_facts_hold_until_the_story_changes_them(self):
        self.go("fact", "s", "e1", "Mira", "scar", "left hand"); self.assertIn("known since e1", self.go("fact", "s", "e2", "character/mira", "Scar", "left hand"))
        self.assertIn("'left hand' since e1", self.go("fact", "s", "e3", "mira", "scar", "right hand", code=1)); self.go("fact", "s", "e3", "mira", "scar", "none", "--why", "it healed")
        self.assertIn("no facts", self.go("facts", "s", "e1")); self.assertIn("left hand", self.go("facts", "s", "e3")); self.assertIn("none", self.go("facts", "s")); self.go("fact", "s", "nope", "mira", "a", "b", code=1)
        self.assertIn("already says", self.go("fact", "s", "e1", "mira", "age", "30") and self.go("fact", "s", "e2", "bob", "age", "9") and self.go("fact", "s", "e1", "bob", "age", "8", code=1))

    def test_check_finds_the_breaks(self):
        self.shot("e1", "s01", after={"cup": "broken", "coat": "red"}); self.shot("e2", "s01", before={"cup": "whole", "coat": "blue", "handover": "the coat was changed at home"}, thread=[7])
        t = self.go("check", "s", code=1); self.assertIn("cup was 'broken', now 'whole'", t); self.assertNotIn("coat", t); self.assertIn("e3: character/mira is version 2", t); self.assertIn("no thread 7", t)
        for i in range(4, 7):
            (self.r / f"e{i}").mkdir(); self.js(f"e{i}/project.json", {"assets": {}}); self.go("add", "s", f"e{i}")
        self.go("thread", "s", "open", "e1", "who broke the lamp?"); self.assertIn("nothing since e1, 5 episodes ago", self.go("check", "s", code=1)); self.go("thread", "s", "touch", "1", "e6"); self.assertIn("silent from e1 to e6", self.go("check", "s", code=1))
        self.go("thread", "s", "close", "1", "e6"); self.go("thread", "s", "touch", "1", "e6", code=1); self.go("arc", "s", "e1", "mira", "alone"); b = self.go("board", "s"); self.assertIn("mira: alone", b); self.assertIn("thread 1 closes", b); self.assertIn("NO POINT YET", b)
        self.shot("e1", "s01", after={"cup": "full"}); self.shot("e2", "s01", after={"cup": "broken"}); self.shot("e2", "s02", before={"cup": "broken"}); self.assertNotIn("cup", self.go("check", "s", code=1))

    def test_a_manner_for_all_episodes(self):
        self.assertIn("no manner yet", self.go("manner", "s")); self.go("manner", "s", "The camera stands, one lamp, soft browns."); self.assertIn("one lamp, soft browns", self.go("manner", "s")); self.go("manner", "s", "short", code=1)

    def test_threads_and_facts_need_sense(self):
        self.go("thread", "s", "open", "e1", " ", code=1); self.go("thread", "s", "open", "e1", "why?"); self.go("thread", "s", "touch", "1", "e3"); self.assertIn("still goes on in e3", self.go("thread", "s", "close", "1", "e2", code=1))
        self.go("fact", "s", "e1", "", "a", "b", code=1); self.go("recap", "s", "e3", "--seconds", "-5", code=1); self.go("teaser", "s", "e3", "--seconds", "abc", code=1)
        (self.r / "e1/sound").mkdir(); subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "sine=d=2.8", str(self.r / "e1/sound/l.flac")], check=True); self.go("thread", "s", "open", "e1", "a?"); self.go("thread", "s", "touch", "1", "e3")
        self.shot("e1", "s01", 20, thread=[1], line={"id": "L1", "file": "sound/l.flac", "at": 0.1, "text": "a"}); self.assertIn("short enough", self.go("recap", "s", "e3", "--seconds", "4", code=1))

    def test_a_faulty_part_or_a_sound_is_no_part_and_any_rate_goes_in(self):
        self.shot("e1", "s01", 20); o = self.r / "e1/out"; o.mkdir(); shutil.copy(self.r / "e1/takes/s01.mp4", o / "e1-v1.mp4"); d = self.get()
        ff = lambda n, *a: subprocess.run(["ffmpeg", "-v", "error", "-y", *a, str(self.r / "s" / n)], check=True); ff("i.mp4", "-f", "lavfi", "-i", "testsrc2=s=320x180:r=30:d=4", "-pix_fmt", "yuv420p"); ff("low.mp4", "-f", "lavfi", "-i", "testsrc2=s=320x180:r=12:d=4", "-pix_fmt", "yuv420p"); ff("a.flac", "-f", "lavfi", "-i", "sine=d=2")
        for n in ("i.mp4", "low.mp4"):
            self.js("s/series.json", {**d, "intro": n}); self.go("join", "s", "e1"); e = json.loads((self.r / "e1/full.json").read_text("utf-8")); self.assertEqual(e["clips"][0]["to"], 4.0)
        self.js("s/series.json", {**d, "intro": "a.flac"}); self.assertIn("has no picture", self.go("join", "s", "e1", code=1))
        self.js("s/series.json", {**d, "intro": "i.mp4"}); (o / "e1-v1.mp4.look.json").write_text('{"found": [["HARD", "a plain check"]]}'); self.go("join", "s", "e1"); (o / "e1-v1.mp4.cut.json").write_text(json.dumps({"found": [["HARD", "black picture"]], "bytes": (o / "e1-v1.mp4").stat().st_size})); self.assertIn("black picture", self.go("join", "s", "e1", code=1))

    def test_recap_teaser_and_join(self):
        self.go("thread", "s", "open", "e1", "a?"); self.go("thread", "s", "open", "e1", "b?");
        self.shot("e1", "s01", 20, thread=[1]); self.shot("e1", "s02", 90); self.shot("e2", "s01", 180, thread=[2]); self.shot("e3", "s01", 40); self.shot("e3", "s02", 200, spoiler=True); self.shot("e3", "s03", 300, thread=[1]); self.shot("e3", "s04", 120)
        self.go("recap", "s", "e1", code=1); self.go("thread", "s", "touch", "2", "e3"); self.go("recap", "s", "e3"); e = json.loads((self.r / "e3/recap.json").read_text("utf-8")); self.assertEqual([c.get("shot") for c in e["clips"]], [None, "e2 s01"]); self.assertEqual(e["titles"][0]["text"], "अब तक")
        self.go("recap", "s", "e3", code=1); (self.r / "e3/recap.json").unlink(); self.go("thread", "s", "close", "1", "e3"); self.go("recap", "s", "e3"); e = json.loads((self.r / "e3/recap.json").read_text("utf-8")); self.assertEqual([c.get("shot") for c in e["clips"]], [None, "e1 s01", "e2 s01"])
        self.go("teaser", "s", "e3"); e = json.loads((self.r / "e3/teaser.json").read_text("utf-8")); self.assertEqual([c.get("shot") for c in e["clips"]], ["s01", "s04", None])   # not the spoiler, not the shot that closes a thread
        self.assertIn("no finished cut", self.go("join", "s", "e3", code=1)); self.go("cut", "e3", "recap", script="film.py"); shutil.copy(self.r / "e3/takes/s01.mp4", (self.r / "e3/out/e3-v1.mp4"))
        t = self.go("join", "s", "e3"); self.assertIn("parts: e3-recap-v1.mp4, e3-v1.mp4", t); f = self.r / "e3/out/e3-full-v1.mp4"; self.assertTrue(f.is_file())
        d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(f)], capture_output=True, text=True).stdout); self.assertAlmostEqual(d, 1.5 + 2.5 + 2.5 + 3, delta=0.15)


if __name__ == "__main__":
    unittest.main()
