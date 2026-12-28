"""craft.py: finding, showing and checking the craft cards."""
import os, subprocess, sys, tempfile, unittest
from pathlib import Path

RUN = Path(__file__).resolve().parents[1] / "craft.py"


def text(i, gist, words, see="-", body="## Do\n- Cut while the hand moves.\n\n## Checks\n- Does the movement go on over the cut?\n\n## Sources\n- [ours]\n", roles="editor", more=""):
    return f"---\nid: {i}\nroles: {roles}\nformats: film\nsteps: edit\nwhen: Two shots of one movement meet.\ngist: {gist}\nwords: {words}\nsee: {see}\n{more}---\n{body}" + "\n" + "x" * 700


class Craft(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory()
        self.d = Path(self.t.name)
        (self.d / "editor").mkdir()
        self.put("editor/match-on-action", "Cut in the middle of a movement.", "jump, choppy, does not match")
        self.put("editor/flow", "A look asks and the next picture answers.", "eyeline, look", roles="editor, director")
        self.put("editor/order", "Sound first, then pictures of the scene.", "order")
        self.put("editor/faults", "Name what the viewer feels before you name its cause.", "wrong")

    def tearDown(self):
        self.t.cleanup()

    def put(self, i, gist, words, **k):
        (self.d / f"{i}.md").write_text(text(i, gist, words, **k), "utf-8")

    def run_(self, *a):
        r = subprocess.run([sys.executable, "-X", "utf8", str(RUN), *a], capture_output=True, text=True, encoding="utf-8", env={**os.environ, "MEDIA_CRAFT": str(self.d)})
        return r.returncode, r.stdout

    def test_clean(self):
        self.assertEqual(self.run_("lint"), (0, "4 cards ok\n"))

    def test_find_by_fault(self):
        c, out = self.run_("find", "the cut looks choppy and jumps")
        self.assertEqual(c, 0)
        self.assertTrue(out.startswith("editor/match-on-action"))
        self.assertEqual(self.run_("find", "zebra")[0], 1)

    def test_role_format(self):
        self.assertEqual(self.run_("list", "director"), (0, "editor/flow: Two shots of one movement meet.\n"))
        self.assertEqual(self.run_("list", "editor", "--format", "manga")[0], 1)

    def test_section_only(self):
        c, out = self.run_("show", "editor/flow", "checks")
        self.assertEqual(c, 0)
        self.assertIn("go on over the cut", out)
        self.assertNotIn("Cut while", out)
        self.assertEqual(self.run_("show", "editor/flow", "Example")[0], 1)
        self.assertIn("editor/flow", self.run_("show", "editor/flows")[1])

    def test_checks(self):
        self.assertEqual(self.run_("checks", "editor")[1].count("go on over the cut"), 4)

    def test_lint_faults(self):
        self.put("editor/bad", "Cut in the middle of a movement.", "x", see="editor/none", roles="editor, plumber", more="mood: x\n", body="## Story\ntext\n")
        c, out = self.run_("lint")
        self.assertEqual(c, 1)
        for w in ("no card editor/none", "plumber is unknown", "mood is not a field", "'Story' is not", "no Sources"):
            self.assertIn(w, out)
        self.put("editor/bad", "A look asks and the next picture answers it.", "x")
        self.assertIn("the same rule twice", self.run_("lint")[1])
        (self.d / "editor/bad.md").write_text("no head", "utf-8")
        self.assertIn("no head", self.run_("lint")[1])
        (self.d / "editor/order.md").unlink()
        self.assertIn("no card editor/order", self.run_("lint")[1])


if __name__ == "__main__":
    unittest.main()
