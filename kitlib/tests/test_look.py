"""Planted faults must be found and a clean clip must stay quiet. No GPU. Run: python -X utf8 test_look.py"""
import contextlib, io, subprocess, sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import look, media

TONE = "aevalsrc='0.2*sin(2*PI*300*t)*(0.6+0.4*sin(2*PI*2*t))':s=48000:d=4"
MOVE = "testsrc2=s=640x360:r=24:d=4"


class T(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.t = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        cls.d = Path(cls.t.name)

    def make(self, vf="null", af="anull", src=MOVE):
        f = self.d / f"{self._testMethodName}.mp4"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", src, "-f", "lavfi", "-i", TONE, "-vf", vf, "-af", af, "-c:v", "libx264", "-crf", "14",
                        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k", "-t", "4", str(f)], check=True)
        return f

    def run_look(self, f, *a):
        h = io.StringIO()
        with contextlib.redirect_stdout(h):
            code = look.main(["check", str(f), *a])
        return code, h.getvalue()

    def found(self, text, f, *a, code=None):
        c, out = self.run_look(f, *a)
        self.assertIn(text, out)
        if code is not None:
            self.assertEqual(c, code, out)

    def test_clean_is_quiet(self):
        c, out = self.run_look(self.make(), "--size", "640x360", "--seconds", "4")
        self.assertEqual(c, 0, out); self.assertIn(": OK", out); self.assertIn("not checked", out)

    def test_black(self): self.found("black picture 1.", self.make("drawbox=c=black:t=fill:enable='between(t,1,1.5)'"), code=1)
    def test_freeze(self): self.found("HARD frozen picture from ", self.make("loop=loop=14:size=1:start=48,setpts=N/24/TB"), code=1)
    def test_freeze_planned(self): self.found("FLAG frozen", self.make("loop=loop=14:size=1:start=48,setpts=N/24/TB"), "--holds", code=0)
    def test_flash(self): self.found("flash or flicker at 2.0", self.make("eq=brightness=0.4:enable='eq(n,48)'"))
    def test_object_flashes_in(self): self.found("there only from 2.0", self.make("drawbox=x=100:y=280:w=90:h=60:c=red:t=fill:enable='between(n,48,50)'", src="color=c=0x203040:s=640x360:r=24:d=4,noise=alls=6:allf=t"), code=0)
    def test_cut(self): self.found("cut at 2.00s that was not planned", self.make("negate=enable='gte(t,2)'"))
    def test_cut_planned(self): self.assertNotIn("FLAG", self.run_look(self.make("negate=enable='gte(t,2)'"), "--cuts", "2.0")[1])
    def test_cut_missing(self): self.found("no visible cut at the planned 3.00s", self.make(), "--cuts", "3.0")
    def test_mark(self):
        f = self.make(src="color=c=0x203040:s=640x360:r=24:d=4"); o = self.d / "m.png"
        with contextlib.redirect_stdout(io.StringIO()):
            look.main(["mark", str(f), "--at", "1", "--box", "0.25,0.25,0.5,0.5", "it's 100% wrong: x", "--out", str(o)])
        r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(o), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
        w = 1400; at = lambda x, y: r[(y * w + x) * 3:(y * w + x) * 3 + 3]
        p = at(700, int(1400 * 9 / 16 * 0.25) + 2); self.assertTrue(p[0] > 180 and p[1] < 80, p); self.assertLess(at(700, 400)[0], 80)
        for bad in (["--box", "0.9,0.1,0.5,0.1", "x"], ["--box", "a,b", "x"], []):
            self.assertRaises(look.engine.EngineError, look.main, ["mark", str(f), *bad])

    def test_control_clips(self):
        import tempfile, tune
        from pathlib import Path as P
        from unittest import mock
        f = self.make()
        with tempfile.TemporaryDirectory() as t, mock.patch.object(tune, "STATE", P(t)), mock.patch.object(tune, "ROOT", P(t)):
            got = {}
            for k in (*tune.PLANTS, "clean"):
                o = tune.control(f, k); r = tune.rows("controls.jsonl")[-1]; self.assertEqual(o.stem, "take-" + r["id"]); self.assertNotIn(k, o.name)
                psnr = subprocess.run(["ffmpeg", "-hide_banner", "-ss", str(r["a"] + 0.2), "-t", "0.3", "-i", str(f), "-ss", str(r["a"] + 0.2), "-t", "0.3", "-i", str(o), "-lavfi", "psnr", "-f", "null", "-"], capture_output=True, text=True).stderr
                got[k] = float(psnr.split("average:")[1].split()[0].replace("inf", "99")); last = r
                if k == "double": tune.answer(r["id"], f"no @{r['a'] + 0.1:.1f} a second lamp")
                if k == "mirror": self.assertIn("MISSED", tune.answer(r["id"], "pass"))
                if k == "smear": self.assertIn("MISSED", tune.answer(r["id"], "no @0.1 a face"))
            g = self.d / "grey.mp4"; subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(f), "-vf", "hue=s=0", str(g)], check=True); self.assertRaises(tune.Faint, tune.control, g, "colour")
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(f), "-vf", "hue=s=0,noise=c0s=60:c0f=t", str(g)], check=True); self.assertRaises(tune.Faint, tune.control, g, "colour")
            c = tune.control(f, "clean").stem[5:]
            for w in ("yes @1.4 all fine", "pass, looked closest @2.0", "no faults, looked closest @2.0", "no @0.2 odd hand; @2.0 flips", ""): self.assertRaises(tune.No, tune.answer, c, w)
            self.assertIn("RIGHT", tune.answer(c, "Pass.")); tune.control(f, "mirror"); r = tune.rows("controls.jsonl")[-1]; self.assertIn("FOUND", tune.answer(r["id"], f"no @0.1 odd hand; no @{r['a'] + 0.2:.1f} flips"))
            self.assertTrue(all(got[k] < got["clean"] - 4 for k in tune.PLANTS), got)
            self.assertRaises(tune.No, tune.answer, last["id"], "looks bad"); self.assertIn("UNPLANTED", tune.answer(last["id"], "no @1.0 a hand")); self.assertRaises(tune.No, tune.answer, last["id"], "pass")
            self.assertIn("1 not looked at again", tune.controls()); self.assertRaises(tune.No, tune.settle, c, True); tune.settle(last["id"], True); self.assertRaises(tune.No, tune.settle, last["id"], False)
            self.assertEqual(tune.controls(), "control clips: 2 of 4 planted faults found; without a plant: 1 passed, 1 real faults found, 0 refused by mistake")

    def test_silence(self): self.found("silence 1.", self.make(af="volume=0:enable='between(t,1,2.5)'"))
    def test_clipping(self): self.found("peak", self.make(af="volume=20dB"), code=1)
    def test_loud_stereo_is_not_clipping(self):
        self.assertNotIn("HARD", self.run_look(self.make(af="volume=12dB,aformat=channel_layouts=stereo"))[1])
    def test_first_picture_is_a_reference_too(self):
        a = ["video", "make", "a.png", "--text", "x", "--first"]
        self.assertEqual(media.loose([*a, "a.png"]), []); self.assertIn("--first must also", media.loose([*a, "b.png"])[0]); self.assertEqual(media.loose(["image", "crop"]), [])

    def test_zoom(self):
        f = self.make(); r = look.zoom(["zoom", str(f), "--part", "0.5,0,0.5,0.5", "--at", "1"]); self.assertEqual(r, 0)
        self.assertEqual(look.zoom(["zoom", str(f), "--part", "0.8,0,0.5,0.5"]), 1); self.assertEqual(look.zoom(["zoom", str(f)]), 1)

    def test_an_edit_keeps_the_rest(self):
        from PIL import Image, ImageDraw
        import numpy as np
        d = self.dir if isinstance(getattr(self, "dir", None), Path) else Path(tempfile.mkdtemp()); a, b = d / "ka.png", d / "kb.png"
        im = Image.new("RGB", (640, 480), (90, 30, 80)); im.save(a)
        n = np.clip(np.asarray(im, int) + np.random.default_rng(1).integers(-12, 12, (480, 640, 3)), 0, 255).astype("uint8")
        im = Image.fromarray(n); g = ImageDraw.Draw(im); g.ellipse((100, 100, 200, 200), fill=(250, 120, 180)); g.line((400, 300, 460, 300), fill=(0, 255, 0), width=5); im.save(b)
        s = media.keep(a, b); r = np.asarray(Image.open(b)); self.assertTrue(0.02 < s < 0.2, s); self.assertTrue((r[400:, :300] == (90, 30, 80)).all()); self.assertGreater(r[150, 150, 0], 230); self.assertGreater(r[300, 430, 1], 200); self.assertTrue((d / "kb.raw.png").exists())
        Image.new("RGB", (640, 480), (200, 200, 90)).save(b); self.assertIsNone(media.keep(a, b))

    def test_match_with_the_given_picture(self):
        f = self.make(); g = Path(str(f) + ".png"); subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(f), "-frames:v", "1", "-update", "1", str(g)], check=True)
        self.assertGreater(media.same_frame(f, g), 35); self.assertLess(media.same_frame(f, g, True), media.same_frame(f, g))
        Path(str(f) + ".match.json").write_text('{"first": 16.0}'); self.found("first frame differs", f)

    def test_wrong_size(self): self.found("wanted 1344x768", self.make(), "--size", "1344x768", code=1)
    def test_loudness(self): self.found("target -16", self.make(af="volume=-20dB"), "--kind", "film", code=1)

    def test_colour_match_changes_only_the_part(self):
        import numpy as np
        from PIL import Image
        r = np.random.default_rng(1).integers(-12, 12, (200, 200, 1))
        a = np.full((200, 200, 3), 60) + r; a[50:150, 50:150] = np.array([170, 50, 45]) + r[50:150, 50:150]
        m = np.zeros((200, 200), "uint8"); m[50:150, 50:150] = 255
        for n, x in (("a", a), ("b", np.array([95, 25, 40]) + r)):
            Image.fromarray(np.clip(x, 0, 255).astype("uint8")).save(self.d / f"{n}.png")
        Image.fromarray(m).save(self.d / "m.png"); Image.new("L", (200, 200), 255).save(self.d / "n.png")
        with contextlib.redirect_stdout(io.StringIO()):
            media.main(["image", "match", str(self.d / "a.png"), "--to", str(self.d / "b.png"), "--mask", str(self.d / "m.png"), "--ref-mask", str(self.d / "n.png"), "--out", str(self.d / "o")])
        o = np.asarray(Image.open(self.d / "o.png")).astype(int)
        self.assertLess(abs(o[70:130, 70:130].mean((0, 1)) - [95, 25, 40]).max(), 5)
        self.assertEqual(abs(o - np.asarray(Image.open(self.d / "a.png")).astype(int))[:30].max(), 0)

    def test_mask_words(self):
        self.assertEqual([media.sam3_words(*a) for a in (("person", 1), ("person", 20), ("cup, ,plate", 1))], ["person", "person:20", "cup:1, plate:1"])

    def test_a_mask_by_place(self):
        from PIL import Image
        Image.new("RGB", (200, 100)).save(self.d / "p.png"); go = lambda *a: media.main(["image", "mask", str(self.d / "p.png"), *a, "--out", str(self.d / "q")])
        with contextlib.redirect_stdout(io.StringIO()): go("--size", "40x20", "--at", "100,50", "--grow", "5")
        self.assertEqual(Image.open(self.d / "q.png").convert("L").getbbox(), (95, 45, 145, 75))
        for bad in (("--size", "40x20"), ("--at", "1,1"), ("--size", "40x20", "--at", "1,1", "--what", "cup")):
            with self.assertRaises(SystemExit): go(*bad)

    def test_hindi(self):
        self.assertEqual(look.words("कल से ये दुकान बंद।"), ["कल", "से", "ये", "दुकान", "बंद"])
        self.assertEqual(look.compare("चाय तेज़ हूँ", "चाय तेज हूं")[0], 0.0)
        self.assertEqual(look.compare("नई दुकान की चाबी", "नई दुकान की चाय")[0], 0.25)
        self.assertEqual(look.compare("मुट्ठी में क्या छुपा रही है", "मुठी में क्या छुपआ रही है")[0], 0.0)
        self.assertEqual(look.words("ह\u0941" + "\u0902" * 90 + " छत"), ["हुं", "छत"])
        self.assertEqual(look.compare("एक दुआ", "एक दुआ" + " लाइज" * 50)[0], 0.5)
        self.assertEqual([media.language(t) for t in ("छत पक्की है", "お茶", "hello", None)], ["hi", "ja", None, None])

    def test_words(self):
        self.assertEqual(look.compare("It's twenty years, old.", "its twenty years old")[1] and 1 or 0, 1)
        self.assertEqual(look.compare("The light house, was dark.", "the lighthouse was dark")[0], 0)
        self.assertAlmostEqual(look.compare("do not open the door", "do open the door")[0], 0.2)
        self.assertEqual(look.compare("१२ किताबें", "१२ किताबें")[0], 0)

    def test_boxes(self):
        self.assertEqual(media.aspect_box(1280, 720, "9:16"), (404, 720, 438, 0))
        self.assertEqual(media.aspect_box(1280, 720, "9:16", 0.0)[2], 0)
        self.assertEqual(media.aspect_box(768, 1344, "16:9"), (768, 432, 0, 456))

    def test_board(self):
        kit = Path(__file__).resolve().parents[1] / "look.py"
        with tempfile.TemporaryDirectory() as t:
            fs = []
            for i, size in enumerate(("300x500", "500x300", "400x400", "200x200", "640x360")):
                fs.append(str(Path(t) / f"a'{i}.png"))
                subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", f"color=red:s={size}", "-frames:v", "1", fs[-1]], check=True)
            go = lambda *a: subprocess.run([sys.executable, "-X", "utf8", str(kit), "board", *a], capture_output=True, text=True, encoding="utf-8")
            r = go(*fs)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertTrue(Path(r.stdout.strip()).is_file())
            self.assertEqual(go(fs[0], fs[1], "--out", fs[1]).returncode, 1)

    def test_text_file_is_read_for_every_kind(self):
        with tempfile.TemporaryDirectory() as t:
            f, got, old = Path(t) / "p.txt", [], {}
            f.write_text("चाय", "utf-8")
            for k, v in (("image", "make"), ("voice", "design"), ("sfx", "make"), ("song", "make"), ("video", "make")):
                old[k] = getattr(media, k)
                setattr(media, k, lambda o: (got.append(o.text), {"files": []})[1])
                try:
                    with contextlib.redirect_stdout(io.StringIO()):
                        media.main([k, v, "--text", f"@{f}", "--out", str(Path(t) / "o")])
                finally:
                    setattr(media, k, old[k])
            self.assertEqual(got, ["चाय"] * 5)


unittest.main()
