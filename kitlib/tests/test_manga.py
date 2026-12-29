"""Pages with planted lettering faults. No GPU, needs Chrome or Edge. Run: python -X utf8 test_manga.py"""
import io, json, math, os, shutil, subprocess, sys, tempfile, unittest, zipfile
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

    def noise(self, name, size=(1200, 800)):
        im = Image.effect_noise(size, 60).convert("RGB"); im.paste((120, 120, 120), (0, 0, *size)); im.save(self.p / "panels" / name)

    def test_panels_of_other_shapes(self):
        """Outside its shape a panel is paper, inside it is the picture, up to the edge."""
        self.noise("001-a-v1.png"); self.noise("001-b-v1.png"); self.noise("001-c-v1.png")
        q = lambda i, s: {"id": i, "picture": "rain on a roof", "shape": s}
        self.js("book.json", {"title": "t", "width": 1000, "height": 1400}); self.js("pages/001.json", {"rows": [{"panels": [q("a", "ellipse")]}, {"panels": [q("b", "cloud"), q("c", [[0, .3], [1, 0], [1, 1], [.2, 1]])]}]})
        self.run_("page", "m", "001"); g = Image.open(self.p / "out/001.png").convert("L"); box = dict(json.loads((self.p / "out/001.place.json").read_text("utf-8"))["panels"])
        at = lambda i, a, b: g.getpixel((round(box[i][0] + a * box[i][2]), round(box[i][1] + b * box[i][3])))
        for i, outside in (("a", [(.06, .06), (.94, .06), (.94, .94)]), ("b", [(.04, .04), (.96, .96)]), ("c", [(.1, .1), (.03, .9)])):
            self.assertTrue(all(at(i, *z) == 255 for z in outside), i); self.assertTrue(80 < at(i, .5, .5) < 160, i)
        self.assertTrue(80 < at("a", .5, .03) < 160 and 80 < at("a", .97, .5) < 160 and 80 < at("c", .95, .1) < 160)   # the picture fills the shape
        notch = [at("b", .5 + r * .5 * math.cos(o), .5 + r * .5 * math.sin(o)) > 200 for r in [.94] for o in (2 * math.pi * k / 360 for k in range(360))]
        self.assertGreater(sum(a != b for a, b in zip(notch, notch[1:])), 12)   # bumps, not an ellipse
        for bad in ("star", [[0, 0], [1, 1]], [[0, 0], [.1, 0], [.1, .1]], [[0, 0], [2, 0], [1, 1]]):
            self.js("pages/001.json", {"rows": [{"panels": [q("a", bad)]}]}); self.assertIn("001: a: ", self.run_("lint", "m", code=1))

    def test_bubbles_of_other_shapes(self):
        """Each outline is another one, the words keep clear of it, the tail bends to the side that was asked."""
        self.noise("001-a-v1.png"); self.js("book.json", {"title": "t"}); ink = {}; self.heads = {"character/y": self.heads["character/y"]}
        def go(**k):
            self.js("pages/001.json", {"rows": [{"panels": [{"id": "a", "picture": "two people talk", "heads": self.heads, "words": [{"who": "character/y", "text": "Can you hear me now, over there?", "at": [.6, .22], "size": 40, **k}]}]}]}); self.run_("page", "m", "001"); g = Image.open(self.p / "out/001.png").convert("L"); x0, y0, x1, y1 = json.loads((self.p / "out/001.place.json").read_text("utf-8"))["words"][0]
            cx, cy, a, b = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2; out = []
            for d in range(270, 450, 2):   # the right half: no tail there. Seen from outside, the first black point
                c, s = math.cos(math.radians(d)), math.sin(math.radians(d)); out.append(next(r for r in (1.6 - i / 200 for i in range(300)) if g.getpixel((round(cx + a * r * c), round(cy + b * r * s))) < 60))
            low = [x for x in range(int(cx - 2.6 * a), int(cx + a)) if g.getpixel((x, min(int(y1 + 30), g.height - 1))) > 235]; return out, (sum(low) / len(low) if low else 0), g.crop([int(v) for v in (x0, y0, x1, y1)])
        for s in (None, "jagged", "wavy", "double", "square"): ink[s] = go(**({"shape": s} if s else {}))
        turns = lambda r: sum((b - a) * (c - b) < 0 and abs(b - a) + abs(c - b) > .02 for a, b, c in zip(r, r[1:], r[2:]))
        self.assertLess(max(ink[None][0]) - min(ink[None][0]), .06); self.assertGreater(turns(ink["jagged"][0]), 8); self.assertGreater(max(ink["wavy"][0]) - min(ink["wavy"][0]), .05); self.assertLess(turns(ink["wavy"][0]), turns(ink["jagged"][0]))
        self.assertGreater(max(ink["square"][0]), 1.35)   # the corner of a box lies 1.41 away
        line = lambda im: sum(im.getpixel((im.width // 2, y)) < 60 for y in range(im.height // 6)); self.assertGreater(line(ink["double"][2]), line(ink[None][2]) + 1)   # a second line inside the first
        left, right = go(tail={"bend": .5})[1], go(tail={"bend": -.5})[1]; self.assertGreater(abs(left - right), 30)
        for k in ({"shape": "star"}, {"shape": "wavy", "kind": "thought"}, {"tail": {"bend": 3}}, {"tail": 1}): self.page([{"who": "character/y", "text": "x", **k}]); self.assertRegex(self.run_("lint", "m", code=1), "shape of a bubble|tail is")

    def test_a_picture_over_two_pages(self):
        """One drawing at double width, cut in the middle; nothing important in the fold."""
        one = {"rows": [{"panels": [{"id": "a", "picture": "rain", "art": "panels/001-a-v1.png"}]}]}; im = Image.new("RGB", (3000, 2000), (200, 200, 200)); im.paste((60, 60, 60), (0, 0, 1500, 2000)); im.save(self.p / "panels" / "002-a-v1.png")
        big = lambda **k: self.js("pages/002.json", {"spread": True, "rows": [{"panels": [{"id": "a", "picture": "the sea", "art": "panels/002-a-v1.png", **k}]}]}); self.js("pages/001.json", one); big(); self.js("pages/003.json", one); (self.p / "script.md").write_text("Look!", "utf-8")
        for way, first in (("ltr", 60), ("rtl", 200)):
            self.js("book.json", {"title": "t", "direction": way, "numbers": True, "width": 800, "height": 1130}); self.run_("page", "m"); self.run_("book", "m"); w = Image.open(self.p / "out/002.png"); w.load(); self.assertEqual(w.size, (1600, 1130))
            with zipfile.ZipFile(self.p / "out/m.cbz") as z:
                n = [x for x in z.namelist() if x.endswith(".png")]; self.assertEqual(len(n), 4); half = [Image.open(io.BytesIO(z.read(x))).convert("L") for x in n[1:3]]; self.assertEqual([x.size for x in half], [(800, 1130)] * 2)
            self.assertLess(abs(half[0].getpixel((400, 500)) - first), 25); self.assertGreater(abs(half[1].getpixel((400, 500)) - first), 80)
            self.assertEqual([json.loads((self.p / f"out/{x}.place.json").read_text("utf-8"))["number"] for x in ("001", "002", "003")], [1, 2, 4])
        say = {"text": "Look!", "kind": "narration", "at": [.5, .1]}; big(words=[say]); self.assertIn("lies in the fold", self.run_("page", "m", "002", code=1)); big(words=[{**say, "at": [.2, .1]}]); self.run_("page", "m", "002")
        big(words=[{k: v for k, v in say.items() if k != "at"}]); self.run_("page", "m", "002")   # the free place that is searched avoids the fold too
        big(heads={"character/x": [.45, .3, .55, .6]}); self.assertIn("the fold goes through the head", self.run_("page", "m", "002", code=1)); big(); self.assertIn("pages OK", self.run_("lint", "m")); (self.p / "pages/001.json").unlink(); self.assertIn("one leaf", self.run_("lint", "m", code=1))

    def test_every_layout_is_a_good_page(self):
        sys.path.insert(0, str(KIT)); import manga; self.assertIn("talk-5", self.run_("plan")); script = self.p / "script.md"; script.write_text("x", "utf-8")
        for fmt in ("page", "scroll"):
            for f in (self.p / "pages").glob("*.json"): f.unlink()
            self.js("book.json", {"title": "t", "format": fmt}); mine = [k for k in manga.LAYOUTS if k.startswith("scroll") == (fmt == "scroll")]
            for k in mine: self.run_("plan", "m", k, k)
            self.assertIn("no picture text", self.run_("lint", "m", code=1))
            for f in (self.p / "pages").glob("*.json"):
                d = json.loads(f.read_text("utf-8")); [q.update(picture="rain on a roof") for r in d["rows"] for q in r["panels"]]; f.write_text(json.dumps(d), "utf-8")
            self.assertIn(f"{len(mine)} pages OK", self.run_("lint", "m")); self.run_("plan", "m", mine[0], mine[0], code=1); self.run_("plan", "m", "z", "steady-3" if fmt == "scroll" else "scroll-talk", code=1)

    def test_another_language_and_page_numbers(self):
        words = [{"who": "character/x", "text": "\u091a\u093e\u092f?", "at": [.75, .15]}, {"text": "\u091f\u092a", "kind": "sfx", "at": [.3, .8]}]; page = lambda n, ws: self.js(f"pages/{n}.json", {"rows": [{"panels": [{"id": "a", "art": "panels/001-a-v1.png", "picture": "rain", "heads": self.heads, "words": ws}]}]})
        self.js("book.json", {"title": "\u091a\u093e\u092f", "language": "hi", "numbers": 7}); page("001", words); page("002", []); self.run_("page", "m", "001", "--lang", "en", code=1); (self.p / "lines").mkdir(); (self.p / "lines/en.json").write_text('{"L1": "a film line"}'); self.assertIn("title, 001 a 1", self.run_("words", "m", "en")); L = self.p / "lines" / "book-en.json"
        self.run_("page", "m", "001", "--lang", "en", code=1); d = json.loads(L.read_text("utf-8")); d["title"]["to"] = "Tea & rain"; d["001 a 1"]["to"] = "Tea?"; L.write_text(json.dumps(d, ensure_ascii=False), "utf-8"); self.assertIn("complete", self.run_("words", "m", "en"))
        self.run_("page", "m", "--lang", "en"); self.run_("page", "m"); self.assertIn("Tea?", (self.p / "out/001.en.html").read_text("utf-8")); self.assertNotIn("Tea?", (self.p / "out/001.html").read_text("utf-8")); self.assertIn("\u091f\u092a", (self.p / "out/001.en.html").read_text("utf-8")); self.run_("book", "m", "--lang", "en"); self.run_("book", "m")
        with zipfile.ZipFile(self.p / "out/m.en.cbz") as z: t = z.read("ComicInfo.xml").decode(); self.assertTrue("Tea &amp; rain" in t and "<LanguageISO>en" in t)
        im = Image.open(self.p / "out/001.png").convert("L"); corner = lambda x: im.crop((x, 2210, x + 90, 2262)).getextrema()[0]; self.assertLess(corner(1470), 90); self.assertGreater(corner(40), 240)   # 7 stands on the right, 8 on the left
        page("000", []); self.run_("page", "m", "000"); self.run_("book", "m", code=1); (self.p / "pages/000.json").unlink(); page("001", [{**words[0], "text": "\u092a\u093e\u0928\u0940?"}, words[1]]); self.run_("page", "m", "001", "--lang", "en", code=1); self.assertIn("1 texts", self.run_("words", "m", "en")); d = json.loads(L.read_text("utf-8")); self.assertEqual((d["001 a 1"]["to"], d["001 a 1"]["was"]["to"]), ("", "Tea?")); self.assertIn("film line", (self.p / "lines/en.json").read_text("utf-8"))

    def test_no_translation_is_lost_or_mixed_up(self):
        yes = lambda: {"who": "character/x", "text": "\u0939\u093e\u0901"}; w = lambda t: {"who": "character/x", "text": t}; go = lambda ws: (self.page(ws), self.run_("words", "m", "fr"), json.loads(L.read_text("utf-8")))[2]; L = self.p / "lines" / "book-fr.json"
        d = go([yes(), w("a"), yes()]); d["001 a 1"].update(to="Oui", size=28); d["001 a 3"]["to"] = "Si"; d["001 a 2"]["to"] = "A"; L.write_text(json.dumps(d), "utf-8")
        d = go([w("new"), yes(), w("a"), yes()]); self.assertEqual([d[f"001 a {i}"]["to"] for i in (1, 2, 3, 4)], ["", "Oui", "A", "Si"]); self.assertEqual(d["001 a 2"]["size"], 28)
        d = go([yes()]); self.assertEqual(sorted(x["to"] for x in [d["001 a 1"], *d["unused"]]), ["A", "Oui", "Si"]); d = go([yes(), w("a")]); self.assertEqual(d["001 a 2"]["to"], "A"); d["001 a 1"].update(to="Oui", size=9); L.write_text(json.dumps(d), "utf-8"); self.run_("page", "m", "001", "--lang", "fr", code=1)
        d["title"].update(to="Titre"); L.write_text(json.dumps(d), "utf-8")
        for t in ("B", "C"): self.js("book.json", {"title": t, "numbers": None}); d = go([w(t)])   # changed twice before anybody translated it
        self.assertEqual((d["title"]["from"], d["title"]["to"], d["title"]["was"]["to"]), ("C", "", "Titre")); self.assertEqual(d["001 a 1"]["was"]["to"], "Oui")
        d["001 a 1"]["to"] = "Ce"; d["title"]["to"] = "Ct"; L.write_text(json.dumps(d), "utf-8"); self.js("book.json", {"title": "D"}); d = go([w("D")]); self.assertEqual((d["title"]["was"]["to"], d["001 a 1"]["was"]["to"]), ("Ct", "Ce")); self.assertTrue({"Titre", "Oui"} <= {x["to"] for x in d["unused"]})
        self.page([{"who": "character/x"}]); self.assertNotIn("Traceback", self.run_("words", "m", "fr", code=1)); self.page([w("D")])
        d["title"] = "Tea"; L.write_text(json.dumps(d), "utf-8"); self.assertNotIn("Traceback", self.run_("words", "m", "fr", code=1))
        self.js("book.json", {"title": "t", "numbers": "yes"}); self.assertNotIn("Traceback", self.run_("page", "m", "001", code=1))
        self.js("book.json", {"title": "t"}); L = self.p / "lines" / "book-it.json"; go = lambda t: (self.page([{"who": "character/x", "text": x} for x in t]), self.run_("words", "m", "it"), json.loads(L.read_text("utf-8")))[2]; d = go("pqr")
        for i, t in enumerate("PQR", 1): d[f"001 a {i}"]["to"] = t
        L.write_text(json.dumps(d), "utf-8"); d = go("nqrp"); self.assertEqual([d[f"001 a {i}"]["to"] for i in (1, 2, 3, 4)], ["", "Q", "R", "P"])

    def test_a_browser_that_hangs(self):
        sys.path.insert(0, str(KIT)); import manga; from unittest import mock; n = []
        def hang(*a, **k): n.append(1); raise subprocess.TimeoutExpired("x", 1)
        with mock.patch.object(manga.subprocess, "run", hang): self.assertRaises(manga.No, manga.chrome, "--version")
        self.assertEqual(len(n), 3)

    def test_heads_are_found_and_go_old(self):
        sys.path.insert(0, str(KIT)); import film, manga, media; from PIL import ImageDraw; from unittest import mock
        two = {"id": "a", "picture": "two people talk", "assets": ["character/x", "character/y"], "words": []}; page = lambda q: self.js("pages/001.json", {"rows": [{"panels": [q]}]}); q = lambda: json.loads((self.p / "pages/001.json").read_text("utf-8"))["rows"][0]["panels"][0]
        spots = [(120, 200, 240, 400), (800, 100, 1000, 400), (600, 700, 606, 706)]   # the last is a crumb
        def image(o):
            f = self.p / "pages/001.json"; d = json.loads(f.read_text("utf-8")); d["rows"][0]["panels"][0]["note"] = "written meanwhile"; f.write_text(json.dumps(d), "utf-8")
            if not spots: raise media.EngineError("nothing found for 'head'")
            m = Image.new("L", (1200, 800)); [ImageDraw.Draw(m).rectangle(b, fill=255) for b in spots]; f = Path(o.out + ".png"); m.save(f); return {"files": [f]}
        with mock.patch.object(film, "home", lambda p: self.p), mock.patch.object(media, "image", image):
            page(two); out, bad = manga.heads("m", "001"); self.assertTrue(bad == 1 and "--order x,y" in out[0], out); self.assertNotIn("heads", q())
            out, bad = manga.heads("m", "001", "a", ["y", "x"]); self.assertEqual(bad, 0); h = q()["heads"]; self.assertTrue(all(abs(v - w) < 0.01 for a, b in ((h["character/y"], [.1, .25, .2, .5]), (h["character/x"], [.667, .125, .833, .5])) for v, w in zip(a, b)), h); self.assertEqual((q()["heads_art"], q()["note"]), ("panels/001-a-v1.png", "written meanwhile"))
            self.assertIn("has its heads", manga.heads("m", "001")[0][0]); self.assertRaises(manga.No, manga.heads, "m", "001", "a", ["y"]); self.assertRaises(manga.No, manga.heads, "m", "001", None, ["y", "x"]); self.assertRaises(manga.No, manga.heads, "m", "001", "zz")
        self.assertNotIn("another drawing", self.run_("page", "m", "001", code=0)); Image.new("RGB", (1200, 800)).save(self.p / "panels" / "001-a-v2.png"); self.assertIn("another drawing", self.run_("page", "m", "001", code=1))
        with mock.patch.object(film, "home", lambda p: self.p), mock.patch.object(media, "image", image):
            manga.heads("m", "001", "a", ["x", "y"]); self.assertEqual(q()["heads_art"], "panels/001-a-v2.png"); spots.clear(); self.assertEqual(manga.heads("m", "001", "a", ["x", "y"], True)[1], 1); page({**two, "faces": False}); self.assertEqual(manga.heads("m", "001")[1], 0)

    def test_a_tall_panel_beside_a_stack(self):
        sys.path.insert(0, str(KIT)); import manga; P = lambda i, **k: {"id": i, "picture": "rain", **k}
        for way in ("ltr", "rtl"):
            b = {"format": "page", "height": 2263, "width": 1600, "direction": way}; s = manga.shapes(b, {"rows": [{"h": 2, "panels": [P("a"), P("b", h=1), P("c", under=True, h=2), P("d", w=2)]}, {"panels": [P("e")]}]}); x = {q["id"]: v for q, v, _ in s}
            self.assertEqual([q["id"] for q, *_ in s], list("abcde")); self.assertEqual(x["b"][0], x["c"][0]); self.assertEqual(x["b"][2], x["c"][2]); self.assertAlmostEqual(x["c"][3], 2 * x["b"][3], delta=2); self.assertAlmostEqual(x["c"][1] - x["b"][1] - x["b"][3], manga.ROW_GAP, delta=2)
            self.assertAlmostEqual(x["c"][1] + x["c"][3], x["a"][1] + x["a"][3], delta=2); self.assertAlmostEqual(x["b"][1], x["a"][1], delta=1); self.assertEqual(x["a"][0] < x["b"][0], way == "ltr"); self.assertAlmostEqual(x["d"][2], 2 * x["a"][2], delta=2)
        self.assertRaises(manga.No, manga.shapes, b, {"rows": [{"panels": [P("a", under=True)]}]}); self.assertRaises(manga.No, manga.shapes, b, {"rows": [{"panels": [P("a"), P("b", under=True, h=0)]}]})
        self.run_("plan", "m", "009", "tall"); ps = json.loads((self.p / "pages/009.json").read_text("utf-8"))["rows"][0]["panels"]; self.assertEqual([(q.get("w"), q.get("h"), q.get("under")) for q in ps], [(2, None, None), (3, 1, None), (None, 1.2, True)]); self.assertIn("3(1 over 1.2)", self.run_("plan"))

    def test_a_pen_line_has_no_hem_of_dots(self):
        import numpy as np
        sys.path.insert(0, str(KIT)); import manga
        g = np.full((400, 600), 255, "uint8"); g[:, 296:304] = 0; Image.fromarray(g).save(self.p / "g.png")
        a = np.asarray(Image.open(manga.screened(self.p / "g.png", self.p / "s.png", 600, 400, [.5, .5], {"dot": 3, "steps": 8}, 2)))
        for v in (170, 195, 210):   # a pale line stays a line, at a scale between too
            g[:, 296:304] = 255; g[:, 299:301] = v; Image.fromarray(g).save(self.p / "g.png")
            for sc in (1, 1.5):
                b = np.asarray(Image.open(manga.screened(self.p / "g.png", self.p / "t.png", 600, 400, [.5, .5], {"dot": 4}, sc))); self.assertLess(b[:, int(300 * sc)].mean(), 40)
        for ground, line, least, most in ((100, 255, 240, 255), (60, 255, 240, 255), (0, 255, 240, 255), (100, 20, 0, 20)):   # white on grey and on black, dark on grey
            g[:] = ground; g[:, 299:301] = line; Image.fromarray(g).save(self.p / "g.png"); b = np.asarray(Image.open(manga.screened(self.p / "g.png", self.p / "t.png", 600, 400, [.5, .5], {"dot": 4}, 1)))
            self.assertTrue(least <= b[:, 299:301].mean() <= most, (ground, line, b[:, 299:301].mean()))
        g[:] = np.clip(np.random.default_rng(1).normal(178.5, 3, (50, 75)), 165, 192).repeat(8, 0).repeat(8, 1); Image.fromarray(g).save(self.p / "g.png")   # a grey between two steps stays one
        b = np.asarray(Image.open(manga.screened(self.p / "g.png", self.p / "t.png", 600, 400, [.5, .5], {"dot": 4, "steps": 5}, 1)), float).reshape(50, 8, 75, 8).mean((1, 3)); self.assertLess(b.std(), 10)   # patches of two greys: 25
        g[:] = 255; g[190:206, 290:310] = 210; Image.fromarray(g).save(self.p / "g.png")   # a pale patch is no ink
        b = np.asarray(Image.open(manga.screened(self.p / "g.png", self.p / "t.png", 600, 400, [.5, .5], {"dot": 4}, 2))); self.assertGreater(b[380:412, 580:620].mean(), 150)
        self.assertEqual(a[:, 600].max(), 0); self.assertEqual(a[:, :586].min(), 255); self.assertEqual(a[:, 614:].min(), 255)

    def test_hair_is_ordered_only_where_a_head_is_seen(self):
        sys.path.insert(0, str(KIT)); import manga
        for t in ("only his hand with a syringe", "just the feet on the stairs", "a coat on a hook, no person"): self.assertFalse(manga.headed({"picture": t}), t)
        for t in ("he holds only one hand up and laughs", "her face, only the eyes in the light", "he sits, just one hand raised, his face in the light", "she looks up, only her hands move"): self.assertTrue(manga.headed({"picture": t}), t)
        self.assertNotIn("hair", manga.PEN.replace("hair-thin", ""))

    def test_a_turned_head_says_what_is_seen(self):
        sys.path.insert(0, str(KIT)); import manga
        hit = lambda t: bool(manga.TURNED.search(t) and not manga.SEEN_SIDE.search(t))
        for t in ("his head turned to the left", "her face is turned three quarters to the right, smiling", "he turns his head to the left.", "three-quarter view, facing left", "head turned slightly right and bowed", "head turned to the left, an ear-shaped handle in his hand"): self.assertTrue(hit(t), t)
        for t in ("he has turned the page with his right hand", "a key turned to the right", "she turned left into the street", "he has turned off the light, the left wall is dark", "his head turned to the left, his nose points to the left edge", "head turned to the right, only one ear is seen", "face turned to the left wall", "his face turned to the left, in profile"): self.assertFalse(hit(t), t)
        q = lambda **k: self.js("pages/001.json", {"rows": [{"panels": [{"id": "a", "picture": "his head turned to the left", **k}]}]})
        q(); self.assertIn("mirrored", self.run_("lint", "m", code=1)); q(art="panels/001-a-v1.png"); self.assertNotIn("mirrored", self.run_("lint", "m"))

    def test_small_marks_stay_and_a_fading_line_ends_whole(self):
        import numpy as np
        sys.path.insert(0, str(KIT)); import manga
        go = lambda g, sc: np.asarray(Image.open(manga.screened((Image.fromarray(g).save(self.p / "g.png"), self.p / "g.png")[1], self.p / "t.png", g.shape[1], g.shape[0], [.5, .5], {"dot": 4}, sc)), float)
        for sc in (1, 2):
            for ground, ink in ((255, 0), (255, 150), (255, 190), (120, 0)):   # stipple and short strokes, pale ones and on dark cloth
                g = np.full((200, 600), ground, "uint8")
                for x in range(30, 580, 50): g[60:63, x:x + 3] = ink; g[120:122, x:x + 14] = ink
                a = go(g, sc)
                for x in range(30, 580, 50): self.assertLess(a[61 * sc, (x + 1) * sc], 110, (sc, ground, ink)); self.assertLess(a[120 * sc:122 * sc, (x + 2) * sc:(x + 12) * sc].mean(), 110, (sc, ground, ink))
        g = np.full((200, 600), 255, "uint8"); g[100:102, 300:] = 0; g[100:102, 200:300] = 175
        for x in range(170, 200, 5): g[100:102, x:x + 2] = 190
        a = go(g, 1); self.assertGreater(a[95:107, 165:192].mean(), 250); self.assertLess(a[100:102, 205:].mean(), 60)

    def test_a_glow_runs_on_without_steps(self):
        import numpy as np
        sys.path.insert(0, str(KIT)); import manga
        g = np.full((300, 900), 150, "uint8"); g[:, 300:900] = np.linspace(150, 230, 600).astype("uint8"); Image.fromarray(g).save(self.p / "g.png")
        a = np.asarray(Image.open(manga.screened(self.p / "g.png", self.p / "t.png", 900, 300, [.5, .5], {"dot": 4, "steps": 5}, 2)), float)
        m = [a[60:540, x:x + 40].mean() for x in range(560, 1640, 40)]; d = [w - v for v, w in zip(m, m[1:])]; self.assertGreater(min(d), -6, m); self.assertLess(max(d), 16, m)   # with five steps: 0, 0, 0, 51

    def test_narration_without_a_box(self):
        self.page([{"who": "", "text": "THREE YEARS LATER", "kind": "narration", "at": [.5, .3]}]); self.run_("page", "m", "001", code=1); box = Image.open(self.p / "out/001.png").convert("L").copy()
        self.page([{"who": "", "text": "THREE YEARS LATER", "kind": "narration", "at": [.5, .3], "open": True}]); self.run_("page", "m", "001", code=1); free = Image.open(self.p / "out/001.png").convert("L")
        self.assertNotEqual(box.tobytes(), free.tobytes()); self.page([{"who": "character/x", "text": "HELLO", "open": True}]); self.assertIn("open is true, for narration", self.run_("lint", "m", code=1))

    def test_the_look_of_a_hand_and_own_fonts(self):
        src = Path("C:/Windows/Fonts/comic.ttf"); (self.p / "fonts").mkdir(exist_ok=True); shutil.copy(src, self.p / "fonts" / "own.ttf")
        self.js("book.json", {"title": "x", "font": "Comic Sans MS", "look": {"hand": True, "border": 2, "bubble": 2, "weight": 400, "lead": 1, "slant": True}})
        self.page([{"who": "character/x", "text": "HELLO THERE", "at": [.9, .1]}]); t = self.run_("page", "m", "001", code=1); self.assertNotIn("leaves the page", t); self.assertNotIn("cuts into", t)
        h = (self.p / "out" / "001.html").read_text(encoding="utf-8"); self.assertIn("font-family:'Comic Sans MS'", h); self.assertIn("font-style:italic", h)
        self.page([{"who": "character/x", "text": "HELLO THERE", "at": [.99, .1]}]); self.assertIn("cuts into the words", self.run_("page", "m", "001", code=1))
        self.js("book.json", {"title": "x", "look": {"border": 0}}); self.assertIn("look is hand", self.run_("lint", "m", code=1))

    def test_the_colour_version_of_a_book(self):
        v = self.p.parents[1] / "library" / "characters" / "x" / "v001"; v.mkdir(parents=True); (v / "face.png").write_bytes(b"x"); (self.p / "x.png").write_bytes(b"x"); drawn = {"drawn": {"character/x": ["x.png"]}}
        (v.parent / "asset.json").write_text(json.dumps({"id": "character/x", "kind": "character", "current": 1, "tags": [], "versions": {}})); (v / "data.json").write_text(json.dumps({"id": "character/x", "text": "a tall man", "files": {"face": "face.png"}}))
        self.js("project.json", {"name": "m", "assets": {"character/x": 1}}); (self.p / "script.md").write_text("HELLO", "utf-8")
        two = lambda **k: self.page([{"who": "character/x", "text": "HELLO", "at": [.3, .2]}], assets=["character/x"], art="panels/001-a-v1.png", **k)
        self.js("book.json", {"title": "x", "tone": {"dot": 7}, **drawn}); two(colours="a yellow wall"); self.assertIn("says nothing about character/x", self.run_("colour", "m", "001", "a", code=1))
        self.js("book.json", {"title": "x", "tone": {"dot": 7}, **drawn, "colours": {"character/x": "black hair, red shirt", "character/y": "a blue cap"}})
        self.assertIn("a-colour version 1", self.run_("colour", "m", "001", "a"))
        t = (self.p / "panels" / "001-a-colour-v1.txt").read_text("utf-8"); self.assertIn("red shirt", t); self.assertIn("yellow wall", t); self.assertNotIn("blue cap", t)   # only who is in the panel
        self.assertIn("no colour for this ink", self.run_("page", "m", "001", "--colour", code=1))
        Image.new("RGB", (800, 600), (200, 40, 40)).save(self.p / "panels" / "001-a-colour-v1.png"); self.run_("page", "m", "001", "--colour", code=1)
        px = lambda f: Image.open(self.p / "out" / f).convert("RGB").getpixel((800, 700)); r = px("001.colour.png"); self.assertGreater(r[0] - r[1], 100)
        self.assertIn("001-a-colour-v1.png", self.run_("pick", "m", "001", "a-colour", "1", "yes; yes; yes", "--by", "picky")); self.assertEqual(json.loads((self.p / "pages" / "001.json").read_text("utf-8"))["rows"][0]["panels"][0]["coloured"]["of"], "001-a-v1.png")
        for x in ("png", "json"):
            shutil.copy(self.p / "panels" / f"001-a-colour-v1.{x}", self.p / "panels" / f"001-a-colour-v2.{x}")
        self.run_("pick", "m", "001", "a-colour", "2", "no a second man; yes; yes", "--by", "picky", code=1); self.assertIn("colour-v1.png", (self.p / "pages" / "001.json").read_text("utf-8"))   # a refused one leaves the picked one alone
        self.run_("page", "m", "001", code=1); r = px("001.png"); self.assertLess(max(r) - min(r), 6)   # the black and white page stays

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
        self.page([{"kind": "narration", "text": "</script><img src=x>"}])
        self.assertNotIn("did not finish", self.run_("page", "m", "001", code=1))

    def test_lint(self):
        self.page([{"text": "hi", "size": 12}], picture="a man without a hat")
        t = self.run_("lint", "m", code=1)
        for w in ("'without'", "unreadable", "who says"):
            self.assertIn(w, t)
        row = lambda **k: self.js("pages/001.json", {"rows": [{"panels": [{"id": "a", "w": 1, "picture": "rain"}, {"id": "b", "w": k.pop("b", 1), "picture": "rain"}], **k}, {"panels": [{"id": "c", "picture": "a cup"}]}]})
        row(slant=0.6, b=6); self.assertIn("leaning borders", self.run_("lint", "m", code=1)); row(h=0); self.assertIn("above 0", self.run_("lint", "m", code=1)); self.run_("page", "m", "001", code=1)
        row(); self.js("book.json", {"scale": "2"}); r = subprocess.run([sys.executable, "-X", "utf8", str(self.k / "manga.py"), "lint", "m"], capture_output=True, text=True, encoding="utf-8", env=self.env); self.assertNotIn("Traceback", r.stderr); self.assertEqual(r.returncode, 1)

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

    def test_margins_and_an_edge_on_one_side(self):
        sys.path.insert(0, str(KIT)); import manga
        b = {"direction": "rtl", "format": "page", "width": 1414, "height": 2000, "colour": False, "margins": {"side": 160, "top": 100}}
        box = lambda bleed: [x[1] for x in manga.shapes(b, {"rows": [{"bleed": bleed, "panels": [{"id": "p1"}, {"id": "p2"}]}, {"panels": [{"id": "p3"}]}]})]
        a, r, t = box(False), box("right"), box("right top"); self.assertEqual((a[0][0] + a[0][2], a[1][0], a[0][1]), (1254, 160, 100)); self.assertEqual((r[0][0] + r[0][2], r[1][0], r[0][1]), (1414, 160, 100)); self.assertEqual(t[0][1], 0); self.assertEqual(a[2][:1], r[2][:1])
        self.assertRaises(manga.No, box, "right up")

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
        # the figure in front of the frame gets dots too
        im = Image.new("RGBA", (1200, 800), (0, 0, 0, 0)); im.paste((230, 120, 20, 255), (400, 200, 800, 800)); im.save(self.p / "panels" / "f.png"); self.js("book.json", {"title": "x", "tone": {"dot": 7}})
        self.page([], art="panels/001-a-v1.png", front="panels/f.png"); self.run_("page", "m", "001", code=1); a = Image.open(self.p / "out" / "001.png").convert("RGB"); w = max(max(q) - min(q) for q in a.crop((200, 200, 1400, 1000)).getdata()); self.assertLess(w, 6)

    def test_scroll_slices_and_reel(self):
        self.js("book.json", {"title": "t", "direction": "ltr", "format": "scroll"})
        rows = [{"tall": 1.4, "gap": .3, "panels": [{"id": f"p{i}", "picture": "x", "heads": {"character/x": [.4, .6, .6, .9]}, "words": [{"who": "character/x", "text": f"word {i}"}]}]} for i in range(4)]; self.js("pages/001.json", {"rows": rows})
        for i in range(4):
            self.art(f"001-p{i}-v1.png", (120, 120, 120))
        self.run_("lint", "m"); self.run_("page", "m"); self.assertEqual(self.shot().size, (1600, 10880 + 120)); self.assertIn("nobody picked", self.run_("slices", "m", code=1))
        for i in range(4):
            self.run_("pick", "m", "001", f"p{i}", "1", "yes; yes; yes; yes", "--by", "picky")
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
            k("yes; yes", "--by", "picky", code=1); self.assertIn("no hat missing", k("yes; no hat missing; yes; yes", "--by", "picky", code=1)); k("yes; yes; yes; yes", "--by", "picky")
        self.run_("page", "m"); self.run_("book", "m")
        z = zipfile.ZipFile(self.p / "out" / "m.cbz")
        self.assertIn("YesAndRightToLeft", z.read("ComicInfo.xml").decode())
        self.assertEqual(z.namelist()[0], "001.png")
        os.utime(self.p / "pages" / "001.json", (9e9, 9e9))
        self.assertIn("older than", self.run_("book", "m", code=1))
        os.utime(self.p / "pages" / "001.json", (1, 1)); os.utime(self.p / "book.json", (4e9, 4e9)); self.assertIn("book.json", self.run_("book", "m", code=1))


if __name__ == "__main__":
    unittest.main(verbosity=0)
