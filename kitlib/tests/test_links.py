"""What hangs together in the kit: who uses a thing, and what hangs on nothing. No GPU. Run: python -X utf8 test_links.py"""
import os, subprocess, sys, tempfile, unittest
from pathlib import Path

K = Path(__file__).resolve().parents[1]


class T(unittest.TestCase):
    def go(self, kit, *a):
        r = subprocess.run([sys.executable, "-X", "utf8", str(K / "links.py"), *a], capture_output=True, text=True, encoding="utf-8", env=dict(os.environ, MEDIA_KIT=str(kit)))
        return r.returncode, r.stdout + r.stderr

    def test_reach(self):
        c, t = self.go(K.parent, "reach", "film.told"); self.assertEqual(c, 0, t); self.assertIn("film.pictures", t); self.assertIn("tests: sh kitlib/tests/all.sh", t)
        c, t = self.go(K.parent, "reach", "beats.py"); self.assertIn("imported by:", t); self.assertIn("fit", t)
        self.assertIn("craft/picky/order.md", self.go(K.parent, "reach", "picky/looking")[1]); self.assertEqual(self.go(K.parent, "reach", "qwz" + "vvk")[0], 1)

    def test_what_hangs_loose_is_named(self):
        with tempfile.TemporaryDirectory() as d:
            r = Path(d); (r / "kitlib").mkdir(); (r / "agents").mkdir(); (r / "research").mkdir()
            (r / "kitlib" / "one.py").write_text('"""one: x.\nUsage: python -X utf8 one.py lonely"""\nimport json, sys\n\n\ndef used():\n    return sys.argv\n\n\ndef dead():\n    return used()\n\n\ndef hollow():\n    pass\n\n\nused()\nd = {}\nd["nobody_reads"] = 1\n', "utf-8")
            (r / "agents" / "ghosty.md").write_text("---\nname: ghosty\n---\n## Do\n## Then\nwork\n", "utf-8"); (r / "research" / "old.md").write_text("words", "utf-8"); (r / "research" / "none.md").write_text("", "utf-8")
            c, t = self.go(r, "lint"); self.assertEqual(c, 1)
            for x in ("dead is used by nobody", "json is imported", "hollow is empty", "nobody_reads is written", "command lonely", "nobody calls this agent", "nothing under '## Do'", "old.md: nobody names it", "none.md: empty"): self.assertIn(x, t)
            self.assertNotIn(": used is", t)


if __name__ == "__main__":
    unittest.main()
