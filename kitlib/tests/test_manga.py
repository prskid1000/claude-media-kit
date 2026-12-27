"""Pages with planted lettering faults. No GPU, needs Chrome or Edge. Run: python -X utf8 test_manga.py"""
import json, os, shutil, subprocess, sys, tempfile, unittest, zipfile
os.environ["MEDIA_PORT"] = "1"   # never the real ComfyUI
from pathlib import Path
from PIL import Image

KIT = Path(__file__).resolve().parents[1]


class T(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        r = Path(self.t.name)
        shutil.copytree(KIT, r / ".claude" / "kitlib", ignore=shutil.ignore_patterns("__pycache__", "tests"))
        self.k, self.p = r / ".claude" / "kitlib", r / "projects" / "m"
        self.env = dict(os.environ, MEDIA_ROOT=str(r), MEDIA_STATE=str(r / "state"), PYTHONIOENCODING="utf-8")
        for d in ("pages", "panels"):
            (self.p / d).mkdir(parents=True)
        self.js("project.json", {"name": "m", "assets": {}})
        self.js("book.json", {"title": "चाय & <b>", "direction": "rtl"})
        Image.new("RGB", (1200, 800), (200, 40, 40)).save(self.p / "panels" / "001-a-v1.png")
        self.heads = {"character/x": [.6, .3, .8, .7], "character/y": [.1, .3, .3, .7]}

    def tearDown(self):
        self.t.cleanup()

    def js(self, f, d):
        (self.p / f).write_text(json.dumps(d, ensure_ascii=False), "utf-8")

    def page(self, words, **k):
        self.js("pages/001.json", {"rows": [{"h": 1, "panels": [{"id": "a", "picture": "two people talk", "heads": self.heads, "words": words, **k}]}, {"h": 1, "panels": [{"id": "b", "picture": "rain"}, {"id": "c", "picture": "a cup"}]}]})

    def run_(self, *a, code=0):
        r = subprocess.run([sys.executable, "-X", "utf8", str(self.k / "manga.py"), *a], capture_output=True, text=True, encoding="utf-8", env=self.env)
        self.assertEqual(r.returncode, code, r.stdout + r.stderr)
        return r.stdout

    def test_free_place_is_found(self):
        self.page([{"who": "character/x", "text": "मुट्ठी में क्या छुपा रही है?"}, {"who": "character/y", "text": "नई दुकान की चाबी।"}, {"kind": "sfx", "text": "टप", "at": [.5, .8]}, {"kind": "narration", "text": "रात", "at": [.95, .06]}, {"who": "character/x", "text": "हाँ!", "kind": "shout"}])
        t = self.run_("page", "m", "001", code=1)   # b and c have no art
        self.assertEqual(t.count("FAULT"), 2, t)
        im = Image.open(self.p / "out" / "001.png").convert("RGB")
        self.assertEqual(im.size, (1600, 2263))
        self.assertLess(max(abs(a - b) for a, b in zip(im.getpixel((800, 700)), im.getpixel((800, 700))[1:])), 3)   # grey art

    def test_planted_faults(self):
        self.page([{"who": "character/x", "text": "मेरे चेहरे पर", "at": [.7, .5]}, {"who": "character/y", "text": "दूर", "at": [.9, .1]}])
        t = self.run_("page", "m", "001", code=1)
        for w in ("covers the head of character/x", "nearer to another person", "above the words"):
            self.assertIn(w, t)

    def test_markup_stays_text(self):
        self.page([{"kind": "narration", "text": "</script><img src=x>"}])
        self.assertNotIn("did not finish", self.run_("page", "m", "001", code=1))

    def test_lint(self):
        self.page([{"text": "hi", "size": 12}], picture="a man without a hat")
        t = self.run_("lint", "m", code=1)
        for w in ("'without'", "unreadable", "who says"):
            self.assertIn(w, t)

    def test_draw_with_assets_and_bubbles(self):
        v = self.p.parents[1] / "library" / "characters" / "x" / "v001"
        v.mkdir(parents=True)
        (v.parent / "asset.json").write_text(json.dumps({"id": "character/x", "kind": "character", "current": 1, "tags": [], "versions": {}}))
        (v / "face.png").write_bytes(b"x")
        (v / "data.json").write_text(json.dumps({"id": "character/x", "text": "a tall man", "files": {"face": "face.png"}}))
        self.js("project.json", {"name": "m", "assets": {"character/x": 1}})
        self.page([{"who": "character/x", "text": "चाय"}], assets=["character/x"], picture="{x} drinks", clothes={"x": "a red shawl"})
        t = self.run_("lint", "m", code=1); self.assertTrue("only its library pictures" in t and "'red'" in t, t)
        (self.p / "x.png").write_bytes(b"x"); b = json.loads((self.p / "book.json").read_text("utf-8")); self.js("book.json", {**b, "drawn": {"character/x": ["x.png"]}})
        self.page([{"who": "character/x", "text": "चाय"}], assets=["character/x"], picture="{x} drinks", clothes={"x": "a woollen shawl"})
        self.run_("lint", "m")
        self.run_("draw", "m", "001", "a")
        t = (self.p / "panels" / "001-a-v2.txt").read_text("utf-8")
        for w in ("the character from <Picture 1> drinks", "a tall man. Wears a woollen shawl"):
            self.assertIn(w, t)
        self.assertNotIn("चाय", t)

    def test_right_to_left_and_book(self):
        self.page([])
        self.run_("page", "m", code=1); self.assertIn("nobody picked: 001 a, 001 b, 001 c", self.run_("book", "m", code=1))
        for i in "abc":
            (self.p / "panels" / f"001-{i}-v1.png").write_bytes((self.p / "panels" / "001-a-v1.png").read_bytes())
            k = lambda t, *o, **c: self.run_("pick", "m", "001", i, "1", t, *o, **c)
            k("yes; yes", "--by", "critic", code=1); self.assertIn("no hat missing", k("yes; no hat missing; yes; yes", "--by", "critic", code=1)); k("yes; yes; yes; yes", "--by", "critic")
        self.run_("page", "m"); self.run_("book", "m")
        z = zipfile.ZipFile(self.p / "out" / "m.cbz")
        self.assertIn("YesAndRightToLeft", z.read("ComicInfo.xml").decode())
        self.assertEqual(z.namelist()[0], "001.png")
        os.utime(self.p / "pages" / "001.json", (9e9, 9e9))
        self.assertIn("older than", self.run_("book", "m", code=1))


if __name__ == "__main__":
    unittest.main(verbosity=0)
