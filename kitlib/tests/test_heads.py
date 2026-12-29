"""The head of every script and its map; names in instructions that lead nowhere. No GPU. Run: python -X utf8 test_heads.py"""
import os, subprocess, sys, tempfile, unittest
from pathlib import Path

K = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(K))
import heads   # noqa: E402

GOOD = '"""tool: does one thing.\nUsage: python -X utf8 tool.py\nExit codes: 0 ok, 2 usage."""\nimport sys\n\n\n# ---- first: what it needs\ndef a():\n    return 1\n\n\n# ---- second: what it does\ndef b():\n    return 2\n'


class T(unittest.TestCase):
    def test_our_own_scripts(self):
        self.assertEqual(heads.lint(), [])
        for p in heads.scripts():
            s = p.read_text("utf-8").replace("\r\n", "\n"); ls = s.split("\n")
            for a, b, n, _ in heads.parts(s):
                self.assertTrue(ls[a - 1].startswith(f"# ---- {n}:"), (p.name, n)); self.assertIn(f"L{a}-{b}", " ".join(s.split('"""')[1].split()))

    def test_map_is_true_and_stays(self):
        s = heads.drawn(GOOD); self.assertEqual(heads.drawn(s), s); compile(s, "x", "exec"); ls = s.split("\n")
        self.assertIn("Sections: L8-12 first · L13-15 second", s); self.assertTrue(ls[7].startswith("# ---- first")); self.assertTrue(ls[12].startswith("# ---- second"))
        t = heads.drawn(s.replace("import sys\n", "import sys\nx = 1\ny = 2\n")); self.assertIn("L10-14 first", t); self.assertEqual(t.count("Sections:"), 1); self.assertEqual(heads.drawn("x = 1\n"), "x = 1\n")

    def test_lint_and_fix_on_a_copy(self):
        with tempfile.TemporaryDirectory() as t:
            d = Path(t) / "kitlib"; d.mkdir(); f = d / "tool.py"
            go = lambda *a: subprocess.run([sys.executable, "-X", "utf8", str(K / "heads.py"), *a], capture_output=True, text=True, encoding="utf-8", env=dict(os.environ, MEDIA_KIT=t, PYTHONIOENCODING="utf-8"))
            f.write_bytes(GOOD.replace("\n", "\r\n").encode()); r = go(); self.assertEqual(r.returncode, 1); self.assertIn("map is old", r.stdout); self.assertIn("tool.py", go("fix").stdout); self.assertEqual(go().returncode, 0); self.assertNotIn(b"\n", f.read_bytes().replace(b"\r\n", b""))
            self.assertIn("first: what it needs", go("map", "tool").stdout); self.assertIn("does one thing", go("map").stdout); self.assertEqual(go("map", "nix").returncode, 1); self.assertEqual(go("nix").returncode, 2)
            for a, b, w in (("tool: does", "does", "first line"), ("Usage:", "Use:", "no Usage"), ("Exit codes:", "Codes:", "no Exit codes"), ("return 1", "open(1).write_text('x')", "no Files")):
                f.write_text(heads.drawn(GOOD.replace(a, b)), "utf-8"); self.assertIn(w, go().stdout)
            f.write_text('"""tool: x\nUsage: y\nExit codes: 0"""\n' + "x = 1\n" * 260, "utf-8"); self.assertIn("no section marks", go().stdout)
            f.write_text(heads.drawn('"""tool: x\nUsage: y\nExit codes: 0"""\n# ---- all: x\n' + "x = 1\n" * 460), "utf-8"); self.assertIn("divide it", go().stdout)

    def test_dead_pointers_in_instructions(self):
        import care
        agents = K.parent / "agents" / "picky.md"
        with tempfile.TemporaryDirectory() as t:
            import shutil
            k = Path(t) / "kit"; shutil.copytree(K.parent, k, ignore=shutil.ignore_patterns(".state", ".git", ".runtime", "__pycache__", "tests", "licences")); f = k / "agents/picky.md"; f.write_text(agents.read_text("utf-8") + "\n`picky/made-up` `film.py verdict --nonsense`\n", "utf-8")
            r = subprocess.run([sys.executable, "-X", "utf8", str(k / "kitlib/care.py"), "lint"], capture_output=True, text=True, encoding="utf-8", env=dict(os.environ, MEDIA_KIT=str(k), PYTHONIOENCODING="utf-8"))
            self.assertIn("no card picky/made-up", r.stdout); self.assertIn("no option --nonsense", r.stdout)

    def test_one_part_of_a_file(self):
        with tempfile.TemporaryDirectory() as t:
            f, m, j = Path(t) / "tool.py", Path(t) / "a.md", Path(t) / "a.json"; f.write_text(GOOD, "utf-8"); m.write_text("# A\nx\n## B one\nthe words\n## C\ny\n", "utf-8"); j.write_text('{"a": [{"b": 5}, {"b": 6}]}', "utf-8")
            go = lambda *a: subprocess.run([sys.executable, "-X", "utf8", str(K / "heads.py"), *map(str, a)], capture_output=True, text=True, encoding="utf-8")
            r = go("show", f, "a"); self.assertIn("return 1", r.stdout); self.assertEqual(r.returncode, 0); r = go("show", m, "b one"); self.assertIn("the words", r.stdout); self.assertNotIn("## C", r.stdout)
            self.assertEqual(go("show", m, "nix").returncode, 1); self.assertIn("a: [2 x", go("json", j).stdout); self.assertEqual(go("json", j, "--get", "a.1.b").stdout.strip(), "6")


if __name__ == "__main__":
    unittest.main()
