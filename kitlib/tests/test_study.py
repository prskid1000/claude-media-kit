"""Learning from new courses, and the place of every file. No GPU, no network. Run: python -X utf8 test_study.py"""
import json, os, re, shutil, subprocess, sys, tempfile, time, unittest
from pathlib import Path

K = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(K))
TEXT = "Title: Eyes in a frame\nhttps://school.example/eyes  licence CC BY 4.0\n\nThe actor who listens looks at the near eye of the partner and holds the look until the line has landed on them.\n"


class T(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory(ignore_cleanup_errors=True); self.r = Path(self.t.name); self.c = self.r / "craft"; self.s = self.r / "state"; self.s.mkdir()
        shutil.copytree(K.parent / "craft", self.c, ignore=shutil.ignore_patterns("_tools"))
        self.env = dict(os.environ, MEDIA_ROOT=str(self.r), MEDIA_STATE=str(self.s), MEDIA_CRAFT=str(self.c), PYTHONIOENCODING="utf-8")

    def tearDown(self):
        self.t.cleanup()

    def go(self, *a, code=0):
        r = subprocess.run([sys.executable, "-X", "utf8", str(K / a[0]), *a[1:]], capture_output=True, input="{}", text=True, encoding="utf-8", env=self.env)
        self.assertEqual(r.returncode, code, r.stdout + r.stderr)
        return r.stdout + r.stderr

    def signals(self, *ts):
        (self.s / "signals.jsonl").write_text("".join(json.dumps({"id": f"s{k}xxxxx", "t": t, "kind": "defect", "about": "takes", "text": "two people in one shot look past each other", "who": f"w{k}", "run": f"p{k}"}) + "\n" for k, t in enumerate(ts)))

    def test_the_whole_way(self):
        now = time.time(); self.signals(now - 5000, now - 4000)
        t = self.go("study.py", "due"); self.assertIn("REPEATED g-s0xxxx x2", t); self.assertIn("near: ", t)
        self.go("learn.py", "judge", "g-s0xxxx", "study", "why do two people look past each other"); self.assertIn("STUDY g-s0xxxx", self.go("study.py", "due"))
        self.go("study.py", "start", "camy", "eyelines", code=1); self.go("study.py", "start", "gaffer", "why do two people look past each other", code=1)
        t = self.go("study.py", "start", "camy", "why do two people look past each other", "--issue", "g-s0xxxx", "--from", "the course of the Example School"); d = Path(t.splitlines()[0]); o = (d / "ORDER.md").read_text("utf-8")
        self.assertIn("Example School", o); self.assertIn("look past each other", o); self.assertNotRegex(o, r"\{[a-z]+\}")
        self.assertIn("open study", self.go("study.py", "start", "camy", "another question of five words here", code=1))
        t = self.go("study.py", "check", str(d), code=1); self.assertTrue(all(x in t for x in ("no card is changed", "new sources are missing", "at least two texts")), t)
        (d / "sources/a.txt").write_text(TEXT); (d / "sources/b.txt").write_text(TEXT.replace("/eyes", "/two").replace("near", "far")); (d / "sources/c.pdf").write_bytes(b"x")
        card = next(f for f in sorted((d / "cards").glob("*.md")) if not f.name.startswith("_") and 1500 < f.stat().st_size < 4500); was = card.read_text("utf-8")
        card.write_text(was.replace("## Do\n", "## Do\n- The listener looks at the near eye of the partner and holds the look until the line has landed.\n", 1) + "\nsee D:/Media/work/x/a.txt\n", "utf-8")
        t = self.go("study.py", "check", str(d), code=1); self.assertTrue(all(x in t for x in ("copied from a.txt", "not .txt", "will be deleted")), t)
        (d / "sources/c.pdf").unlink(); card.write_text(was.replace("## Do\n", "## Do\n- Who listens: eyes on the eye that is closer, still, up to the end of the sentence.\n", 1), "utf-8")
        s = d / "cards/_sources.md"; s.write_text(s.read_text("utf-8") + "\n**Eyes** | School | https://school.example/eyes | CC BY\n", "utf-8"); self.assertIn("does not name b.txt", self.go("study.py", "check", str(d), code=1))
        s.write_text(s.read_text("utf-8") + "**Two** | School | https://school.example/two | CC BY\n", "utf-8"); self.assertIn("ready", self.go("study.py", "check", str(d)))
        live = self.c / "camy" / card.name; keep = live.read_text("utf-8"); live.write_text(keep + "\nchanged meanwhile\n", "utf-8"); self.assertIn("changed in the kit", self.go("study.py", "merge", str(d), code=1)); live.write_bytes(keep.encode("utf-8"))
        if (self.c / "camy" / card.name).read_bytes() != (K.parent / "craft/camy" / card.name).read_bytes(): shutil.copy2(K.parent / "craft/camy" / card.name, live)
        self.assertIn(card.name, self.go("study.py", "merge", str(d))); self.assertIn("eye that is closer", live.read_text("utf-8")); self.go("study.py", "merge", str(d), code=1)
        j = json.loads((d / "study.json").read_text("utf-8")); j["merged"] -= 4 * 86400; (d / "study.json").write_text(json.dumps(j), "utf-8"); self.go("studio.py", "hook", "start"); self.assertFalse(d.exists())   # its texts go by themselves
        self.assertIn("not seen since", self.go("study.py", "log")); self.signals(now - 5000, now - 4000, time.time() + 1); self.assertIn("CAME BACK", self.go("study.py", "log"))
        self.assertIn("Take other sources", (Path(self.go("study.py", "start", "camy", "why do two people look past each other", "--issue", "g-s0xxxx").splitlines()[0]) / "ORDER.md").read_text("utf-8"))

    def test_every_file_has_a_place(self):
        (self.r / "projects/sea").mkdir(parents=True); (self.r / "library").mkdir(); shutil.move(self.c, self.r / ".claude"); shutil.move(self.s, self.r / ".claude/.state"); self.env.update(MEDIA_STATE=str(self.r / ".claude/.state"), MEDIA_CRAFT=str(self.r / ".claude"))
        self.assertIn("in its place", self.go("care.py", "tree"))
        d = Path(self.go("care.py", "desk", "sea", "arty", "Masks for the hand, s06").strip()); self.assertEqual(d.relative_to(self.r).as_posix(), "projects/sea/work/arty-masks-for-the-hand-s06"); self.go("care.py", "desk", "nope", "arty", "x", code=1); self.go("care.py", "desk", "kit", "kitty", "!!", code=1)
        self.assertIn("Masks for the hand", self.go("care.py", "tree", "--index")); self.assertTrue((self.r / ".claude/.runtime/work/INDEX.md").is_file()); self.assertIn("in its place", self.go("care.py", "tree"))
        for f in ("a.png", "scratch/x.txt", "projects/sea/loose.png", "projects/sea/stuff/x.txt", ".claude/.runtime/work/a.py", ".claude/.runtime/work/kit/old/x.txt"): (self.r / f).parent.mkdir(parents=True, exist_ok=True); (self.r / f).write_text("x")
        t = self.go("care.py", "tree", code=1); self.assertEqual(len(t.splitlines()), 6, t)


if __name__ == "__main__":
    unittest.main()
