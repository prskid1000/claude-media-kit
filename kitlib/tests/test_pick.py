"""Which areas a change needs, in a small kit of its own. Run: python -X utf8 test_pick.py"""
import shutil, subprocess, sys, tempfile, unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
FILES = {"kitlib/base.py": "x = 1", "kitlib/mid.py": "import base", "kitlib/leaf.py": "import mid\nSTYLE = 'leaf.css'", "kitlib/far.py": "def a():\n    import leaf", "kitlib/top.py": "import far", "kitlib/alone.py": "y = 1", "kitlib/leaf.css": "a{}", "agents/a.md": "x",
         "kitlib/tests/test_mid.py": "import mid", "kitlib/tests/test_leaf.py": "RUN = 'leaf.py'", "kitlib/tests/test_far.py": "import far", "kitlib/tests/test_top.py": "import top", "kitlib/tests/test_heads.py": "import heads", "kitlib/heads.py": "z = 1", ".gitignore": "*.tmp"}


class T(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory(ignore_cleanup_errors=True); self.addCleanup(self.t.cleanup); self.k = Path(self.t.name) / "kit"
        for f, s in FILES.items(): (self.k / f).parent.mkdir(parents=True, exist_ok=True); (self.k / f).write_text(s + "\n", "utf-8")
        for f in ("pick.py", "all.sh"): shutil.copy(HERE / f, self.k / "kitlib" / "tests" / f)

    def git(self, *a): subprocess.run(["git", "-C", str(self.k), "-c", "user.name=t", "-c", "user.email=t@t", *a], check=True, capture_output=True)

    def pick(self, *a, code=0):
        r = subprocess.run([sys.executable, "-X", "utf8", str(self.k / "kitlib/tests/pick.py"), *a], capture_output=True, text=True, encoding="utf-8"); self.assertEqual(r.returncode, code, r.stdout + r.stderr)
        ls = r.stdout.splitlines() or [""]; return set(ls[0].split()), "\n".join(ls[1:]) + r.stderr

    def test_a_change_picks_what_it_touches(self):
        for f, want in (("kitlib/base.py", {"heads", "mid", "leaf"}), ("kitlib/leaf.py", {"heads", "leaf", "far"}), ("kitlib/top.py", {"heads", "top"}), ("kitlib/leaf.css", {"leaf"}), ("kitlib/tests/test_top.py", {"top"}), ("agents/a.md", {"heads"})):
            self.assertEqual(self.pick(f)[0], want, f)
        self.assertEqual(self.pick("kitlib/alone.py")[0], {"heads"}); self.assertIn("NO TEST kitlib/alone.py", self.pick("kitlib/alone.py", "kitlib/leaf.py")[1])
        self.pick("kitlib/none.py", code=1); (self.k / "kitlib/mid.py").write_text("def (", "utf-8"); self.assertIn("mid.py", self.pick("kitlib/leaf.py", code=1)[1])

    def test_what_changed_since_the_last_commit(self):
        self.assertEqual(self.pick()[0], {"mid", "leaf", "far", "top", "heads"})   # no git: every area
        self.git("init", "-q"); self.git("add", "-A"); self.git("commit", "-qm", "one"); self.assertEqual(self.pick(), (set(), "nothing changed since the last commit"))
        (self.k / "kitlib/top.py").write_text("import far, sys\n", "utf-8"); (self.k / "kitlib/new.py").write_text("n = 1\n", "utf-8"); (self.k / "a.tmp").write_text("x"); a, why = self.pick(); self.assertEqual(a, {"heads", "top"}); self.assertIn("NO TEST kitlib/new.py", why); self.assertNotIn("a.tmp", why)
        self.git("add", "-A"); self.assertEqual(self.pick()[0], a); self.git("commit", "-qm", "two"); (self.k / "kitlib/leaf.py").unlink(); self.assertEqual(self.pick()[0], {"heads", "leaf", "far"})   # laid ready for a save; a script that is gone

    def test_the_runner_runs_the_pick_and_stops_when_it_cannot(self):
        go = lambda *a: subprocess.run(["sh", (self.k / "kitlib/tests/all.sh").as_posix(), *a], capture_output=True, text=True, encoding="utf-8")
        r = go("kitlib/top.py"); self.assertEqual(r.returncode, 1, r.stdout); self.assertIn("areas: heads top", r.stdout); self.assertRegex(r.stdout, r"(ok  |FAIL) test_top"); self.assertNotIn("test_mid", r.stdout)
        self.assertEqual(go("nix").returncode, 2); (self.k / "kitlib/mid.py").write_text("def (", "utf-8"); self.assertEqual(go("kitlib/top.py").returncode, 2)


if __name__ == "__main__":
    unittest.main()
