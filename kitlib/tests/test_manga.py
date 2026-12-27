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

    def test_shapes_that_cannot_be(self):
        row = lambda **k: self.js("pages/001.json", {"rows": [{"panels": [{"id": "a", "w": 1, "picture": "rain"}, {"id": "b", "w": k.pop("b", 1), "picture": "rain"}], **k}, {"panels": [{"id": "c", "picture": "a cup"}]}]})
        row(slant=0.6, b=6); self.assertIn("leaning borders", self.run_("lint", "m", code=1)); row(h=0); self.assertIn("above 0", self.run_("lint", "m", code=1)); self.run_("page", "m", "001", code=1)
        row(); self.js("book.json", {"scale": "2"}); r = subprocess.run([sys.executable, "-X", "utf8", str(self.k / "manga.py"), "lint", "m"], capture_output=True, text=True, encoding="utf-8", env=self.env); self.assertNotIn("Traceback", r.stderr); self.assertEqual(r.returncode, 1)

    def test_the_figure_in_front_gets_dots_too_and_a_new_book_file_makes_pages_old(self):
        im = Image.new("RGBA", (1200, 800), (0, 0, 0, 0)); im.paste((230, 120, 20, 255), (400, 200, 800, 800)); im.save(self.p / "panels" / "f.png"); self.js("book.json", {"title": "x", "tone": {"dot": 7}})
        self.page([], art="panels/001-a-v1.png", front="panels/f.png"); self.run_("page", "m", "001", code=1); a = Image.open(self.p / "out" / "001.png").convert("RGB"); w = max(max(q) - min(q) for q in a.crop((200, 200, 1400, 1000)).getdata()); self.assertLess(w, 6)
        os.utime(self.p / "book.json", (4e9, 4e9)); self.assertIn("book.json", self.run_("book", "m", code=1))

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

    def art(self, name, color=(200, 40, 40), size=(1200, 800)):
        Image.new("RGB" if len(color) == 3 else "RGBA", size, color).save(self.p / "panels" / name)

    def shot(self, n="001"):
        return Image.open(self.p / "out" / f"{n}.png").convert("RGB")

    def test_leaning_free_and_inset_panels(self):
        P = lambda i, **k: {"id": i, "picture": "x", **k}
        for i in "abcd":
            self.art(f"001-{i}-v1.png", (120, 120, 120))
        self.js("book.json", {"title": "t", "direction": "ltr"})
        d = {"rows": [{"h": 1, "bleed": True, "tilt": 0.05, "panels": [P("a")]}, {"h": 1, "slant": 0.3, "panels": [P("b"), P("c")]}], "insets": [P("d", box=[.1, .1, .2, .1])]}; self.js("pages/001.json", d)
        self.run_("page", "m", "001"); im = self.shot(); grey = lambda x, y: 60 < im.getpixel((x, y))[0] < 200; white = lambda x, y: im.getpixel((x, y))[0] > 240
        self.assertTrue(grey(20, 20)); self.assertTrue(white(30, 1500)); y0, y1 = 1300, 2100; edge = lambda y: next(x for x in range(400, 1200) if white(x, y)); self.assertGreater(edge(y0) - edge(y1), 150)
        d["rows"][1]["slant"] = 3; d["insets"][0]["box"] = [.9, 0, .2, .1]; self.js("pages/001.json", d); t = self.run_("lint", "m", code=1); self.assertIn("slant 3", t); self.assertIn("box is", t)
        self.page([], border=False, art=None); self.assertNotIn("FAULT", self.run_("page", "m", "001"))

    def test_joined_readings_and_figures_over_the_frame(self):
        self.js("book.json", {"title": "t", "direction": "ltr"})
        self.page([{"who": "character/x", "text": "one two three"}, {"who": "character/x", "text": "four five", "join": True}, {"kind": "sfx", "text": "BAM", "behind": True, "at": [.5, .8]}, {"who": "character/y", "text": "{漢字/かんじ}", "off": True}])
        self.assertIn("'behind' needs", self.run_("lint", "m", code=1)); f = Image.new("RGBA", (1200, 800)); f.paste((0, 200, 0, 255), (560, 0, 640, 800)); f.save(self.p / "panels" / "cut.png")
        d = json.loads((self.p / "pages/001.json").read_text("utf-8")); d["rows"][0]["panels"][0]["front"] = "panels/cut.png"; self.js("pages/001.json", d); self.run_("lint", "m")
        t = self.run_("page", "m", "001", code=1); self.assertEqual(t.count("FAULT"), 2, t)   # b and c only
        place = json.loads((self.p / "out/001.place.json").read_text()); self.assertEqual(len(place["words"]), 4)
        d["rows"][0]["panels"][0]["words"][1]["who"] = "character/y"; d["rows"][0]["panels"][0]["words"][0]["colour"] = 1; self.js("pages/001.json", d); t = self.run_("lint", "m", code=1); self.assertIn("same speaker", t); self.assertIn("unknown word colour", t)

    def test_dots_are_as_dark_as_the_grey_was(self):
        import numpy as np
        sys.path.insert(0, str(KIT)); import manga
        g = np.repeat(np.linspace(0, 255, 600).astype("uint8")[None], 400, 0); Image.fromarray(g).save(self.p / "g.png")
        a = np.asarray(Image.open(manga.screened(self.p / "g.png", self.p / "s.png", 600, 400, [.5, .5], {"dot": 8, "steps": 12}, 1)), float); self.assertEqual(a.shape, (400, 600))
        for x in range(100, 520, 60):
            self.assertAlmostEqual(a[:, x - 24:x + 24].mean() / 255, x / 600, delta=0.08)
        self.assertEqual(a[:, :40].max(), 0); self.assertEqual(a[:, 575:].min(), 255)

    def test_scroll_slices_and_reel(self):
        self.js("book.json", {"title": "t", "direction": "ltr", "format": "scroll"})
        rows = [{"tall": 1.4, "gap": .3, "panels": [{"id": f"p{i}", "picture": "x", "heads": {"character/x": [.4, .6, .6, .9]}, "words": [{"who": "character/x", "text": f"word {i}"}]}]} for i in range(4)]; self.js("pages/001.json", {"rows": rows})
        for i in range(4):
            self.art(f"001-p{i}-v1.png", (120, 120, 120))
        self.run_("lint", "m"); self.run_("page", "m"); self.assertEqual(self.shot().size, (1600, 10880 + 120)); self.assertIn("nobody picked", self.run_("slices", "m", code=1))
        for i in range(4):
            self.run_("pick", "m", "001", f"p{i}", "1", "yes; yes; yes; yes", "--by", "critic")
        self.run_("page", "m"); self.run_("slices", "m"); s = sorted((self.p / "out/scroll").glob("*.jpg")); ims = [Image.open(x) for x in s]; self.assertEqual(sum(i.height for i in ims), 5500); self.assertTrue(all(i.width == 800 and i.height <= 1280 for i in ims))
        place = json.loads((self.p / "out/001.place.json").read_text()); y = 0
        for i in ims[:-1]:
            y += i.height; self.assertFalse(any(w[1] / 2 < y < w[3] / 2 for w in place["words"]), y)
        self.run_("reel", "m"); r = json.loads((self.p / "reel.json").read_text()); self.assertEqual(len(r["clips"]), 4); self.assertTrue(all((self.p / c["file"]).is_file() for c in r["clips"])); self.assertIn("exists", self.run_("reel", "m", code=1))
        self.js("pages/001.json", {"rows": rows * 3}); self.assertIn("split it", self.run_("lint", "m", code=1))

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
