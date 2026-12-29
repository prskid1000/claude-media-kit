"""Planted faults must be found and a clean clip must stay quiet. No GPU. Run: python -X utf8 test_look.py"""
import contextlib, io, subprocess, sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import engine, look, media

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
    def test_seams(self):
        import json
        f = self.make("negate=enable='gte(t,2)'", "volume=0.02:enable='gte(t,2)'"); h = io.StringIO()
        with contextlib.redirect_stdout(h):
            self.assertEqual(look.main(["seams", str(f), "--cuts", "2.0,1.0"]), 0)
        t = h.getvalue(); self.assertIn("LISTEN at 2.00", t); self.assertNotIn("LISTEN at 1.00", t); self.assertIn("2 cuts", t)
        with contextlib.redirect_stdout(q := io.StringIO()): look.main(["seams", str(self.make("negate=enable='gte(t,2)'", "volume=0.01,volume=0.02:enable='gte(t,2)'")), "--cuts", "2.0"])
        self.assertNotIn("LISTEN", q.getvalue())
        with contextlib.redirect_stdout(q): look.main(["seams", str(f), "--cuts", "2.0,1.0"])
        o = f.with_name(f.stem + ".seams-1.png"); v = media.probe(o)["video"]
        self.assertEqual([x.name for x in f.parent.glob(f"{f.stem}.*png")], [o.name])
        from PIL import Image
        im = Image.open(o).convert("L"); row = im.height // 2; w = im.width // 4
        px = [im.crop((k * w + 8, row + 40, (k + 1) * w - 8, im.height - 8)).resize((32, 18)) for k in range(4)]
        d = [sum(abs(a - b) for a, b in zip(px[k].tobytes(), px[k + 1].tobytes())) / 576 for k in range(3)]
        self.assertGreater(d[1], 4 * max(d[0], d[2]), d)   # the picture changes between the second and the third of the row, nowhere else
        from unittest import mock
        real = media.ff
        def fails(*a):
            if "seam1.part" in str(a[-1]): raise look.engine.EngineError("planted")
            return real(*a)
        with mock.patch.object(media, "ff", fails), self.assertRaises(look.engine.EngineError): look.main(["seams", str(f), "--cuts", "1.0,2.0,3.0"])
        self.assertFalse(list(f.parent.glob("*.part.png")))
        for bad in (["--cuts", "9"], ["--cuts", "x"], []):
            with self.assertRaises(look.engine.EngineError): look.main(["seams", str(f), *bad])
        f.with_name(f.name + ".cut.json").write_text(json.dumps({"joins": [2.0]}))
        with contextlib.redirect_stdout(h): self.assertEqual(look.main(["seams", str(f)]), 0)
        self.assertIn("1 cuts", h.getvalue())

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
    def test_clipping(self):
        self.found("peak", self.make(af="volume=20dB"), code=1); self.assertNotIn("HARD", self.run_look(self.make(af="volume=12dB,aformat=channel_layouts=stereo"))[1])   # loud stereo is fine

    def test_zoom(self):
        f = self.make(); r = look.zoom(["zoom", str(f), "--part", "0.5,0,0.5,0.5", "--at", "1"]); self.assertEqual(r, 0)
        self.assertEqual(look.zoom(["zoom", str(f), "--part", "0.8,0,0.5,0.5"]), 1); self.assertEqual(look.zoom(["zoom", str(f)]), 1)

    def test_eyes_and_mouth_of_a_speaking_face(self):
        import cv2, numpy as np; from unittest import mock; f = self.make(); w = media.probe(f)["video"]["width"]
        class Net:
            n = 0
            def detect(self, im):
                Net.n += 1; far = 60 if Net.k > 1 else 8; x = im.shape[1] / 2; y = im.shape[0] / 2
                one = lambda x, far, tall: [x - 5, y - 5, 10, tall, x - far / 2, y, x + far / 2, y, x, y + 5, x - 5, y + 20, x + 5, y + 20, 1]
                return 1, None if Net.n == 2 else np.array([one(x, far, 9), *([one(9, 8, 5)] if Net.k > 2 else [])], np.float32)
        def go(*a, code=0):
            Net.n = 0
            with mock.patch.object(cv2.FaceDetectorYN, "create", lambda *a: Net()), contextlib.redirect_stdout(io.StringIO()) as t: self.assertEqual(look.main(["face", str(f), *a]), code)
            return t.getvalue()
        base = mock.patch.object(engine, "BASE", self.d / "base"); base.start(); self.addCleanup(base.stop); net = engine.BASE / "models" / "faces" / "face_detection_yunet_2023mar.onnx"; net.parent.mkdir(parents=True); net.write_bytes(b"x")   # never in the real engine
        Net.k = 2; t = go("--from", "0.5", "--to", "1"); p = Path(t.splitlines()[0]); im = cv2.imdecode(np.fromfile(p, np.uint8), 1); self.assertEqual(im.shape[1], 1900); self.assertIn("not seen: no face at 0.5", t); self.assertNotIn("too small", t); p.unlink()
        Net.k = 1; self.assertIn("too small to judge here", go())
        Net.k = 3; t = go(); self.assertIn("up to 2 faces", t); self.assertNotIn("too small", t); t = go("--near", "0,0.5"); self.assertIn("too small", t); self.assertNotIn("up to", t); self.assertIn("near-0-0.5", t)
        Net.k = 2; ff = media.ff; g = f.with_name("say.mp4"); ff("-f", "lavfi", "-i", "color=red:s=320x180:r=24:d=2", "-f", "lavfi", "-i", "aevalsrc='sin(3000*t)*(0.02+0.48*gte(t,1))':d=2", g); full = f; f = g
        t = go("--from", "0.8", "--to", "1.3", "--voice"); self.assertIn("move the picture against the voice", t); p = Path(t.splitlines()[0]); im = cv2.imdecode(np.fromfile(p, np.uint8), 1); self.assertEqual(im.shape[:2], (230 * 3, 1900)); p.unlink()
        self.assertLess(im[210, 200, 1], 60); self.assertGreater(im[230 * 2 + 210, 200, 1], 150)   # quiet at 0.8 s, loud at 1.2 s
        Net.n = 0; b = [go("--from", s, "--to", "1.3", "--voice").splitlines()[0] for s in ("0.8", "0.79", "0.81")]; b = [cv2.imdecode(np.fromfile(q, np.uint8), 1) for q in b]; self.assertTrue(all((b[0][230 * 2 + 200:230 * 2 + 220] == y[230 * 2 + 200:230 * 2 + 220]).all() for y in b))   # 0.79 and 0.81 begin on the same frame
        q = go("--from", "0.5", "--to", "0.9", "--voice").splitlines()[0]; self.assertGreater(cv2.imdecode(np.fromfile(q, np.uint8), 1)[210, 100, 1], 150)   # louder sound after the part does not shorten the bars
        self.assertRaises(engine.EngineError, go, "--voice"); f = full
        for bad in (["--from", "1", "--to", "0.5"], ["--from", "x"], ["--near", "0.5"], ["--near", "2,0"]): self.assertRaises(engine.EngineError, go, *bad)
        self.assertRaises(engine.EngineError, look.main, ["face", "gone.mp4"])

    def test_an_edit_keeps_the_rest(self):
        from PIL import Image, ImageDraw
        import numpy as np
        d = self.dir if isinstance(getattr(self, "dir", None), Path) else Path(tempfile.mkdtemp()); a, b = d / "ka.png", d / "kb.png"
        im = Image.new("RGB", (640, 480), (90, 30, 80)); im.save(a)
        n = np.clip(np.asarray(im, int) + np.random.default_rng(1).integers(-12, 12, (480, 640, 3)), 0, 255).astype("uint8")
        im = Image.fromarray(n); g = ImageDraw.Draw(im); g.ellipse((100, 100, 200, 200), fill=(250, 120, 180)); g.line((400, 300, 460, 300), fill=(0, 255, 0), width=5); im.save(b)
        s = media.keep(a, b); r = np.asarray(Image.open(b)); self.assertTrue(0.02 < s < 0.2, s); self.assertTrue((r[400:, :300] == (90, 30, 80)).all()); self.assertGreater(r[150, 150, 0], 230); self.assertGreater(r[300, 430, 1], 200); self.assertTrue((d / "kb.raw.png").exists())
        big = Image.fromarray(np.random.default_rng(2).integers(0, 255, (60, 80, 3)).astype("uint8")).resize((1280, 960), Image.BICUBIC); big.save(a)   # a larger source keeps its size and place, though the edit is small and moved
        im = big.resize((640, 480), Image.LANCZOS).transform((640, 480), Image.AFFINE, (1, 0, -4, 0, 1, 3), Image.BICUBIC, fillcolor=None); ImageDraw.Draw(im).ellipse((300, 200, 360, 260), fill=(255, 255, 255)); im.save(b); self.assertTrue(0 < media.keep(a, b) < 0.2)
        r = Image.open(b); self.assertEqual(r.size, (1280, 960)); self.assertTrue((np.asarray(r)[100:300, 100:400] == np.asarray(big)[100:300, 100:400]).all()); self.assertGreater(np.asarray(r)[460, 660].min(), 240)
        Image.new("RGB", (640, 480), (200, 200, 90)).save(b); self.assertIsNone(media.keep(a, b))
        import threading   # somebody reads the fresh picture: the edit waits and is not lost
        a, b = d / "la.png", d / "lb.png"; im = Image.new("RGB", (400, 300), "grey"); im.save(a); im.paste("red", (100, 100, 180, 180)); im.save(b); h = b.open("rb"); threading.Timer(0.5, h.close).start(); self.assertGreater(media.keep(a, b), 0); self.assertTrue((d / "lb.raw.png").exists() and b.exists())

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

    def test_pauses_pitch_and_hands(self):
        import numpy as np
        f, d = self.d / "talk.mp4", self.d; subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc2=s=320x180:r=24:d=6", "-f", "lavfi", "-i", "aevalsrc='0.3*sin(2*PI*220*t)*(lt(t,1)+between(t,3,4))':s=48000:d=6", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", str(f)], check=True)
        k = media.talking(f, 0.4); self.assertEqual(len(k), 2); self.assertAlmostEqual(sum(b - a for a, b in k), 1 + .4 + 1 + .2, delta=0.1)
        go = lambda *a: media.main([*a, "--out", str(d / "o")])
        with contextlib.redirect_stdout(io.StringIO()):
            go("video", "tight", str(f), "--pause", "0.4"); p = media.probe(d / "o.mp4"); self.assertAlmostEqual(p["seconds"], sum(b - a for a, b in k), delta=0.1); self.assertAlmostEqual(float(p["video"]["duration"]), float(p["audio"]["duration"]), delta=0.06)
            for v in ("steady", "shake"): go("video", v, str(f)); p = media.probe(d / "o.mp4"); self.assertEqual((p["video"]["width"], p["video"]["height"], round(p["seconds"])), (320, 180, 6))
            from PIL import Image, ImageDraw
            i = Image.new("RGB", (320, 180)); ImageDraw.Draw(i).rectangle((150, 80, 170, 100), fill="white"); i.save(d / "dot.png"); media.ff("-loop", 1, "-t", 4, "-r", 24, "-i", d / "dot.png", "-pix_fmt", "yuv420p", d / "dot.mp4"); go("video", "shake", str(d / "dot.mp4"))
            v = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(d / "o.mp4"), "-vf", "format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout, np.uint8).reshape(-1, 180, 320) > 128
            x = np.array([np.nonzero(q)[1].mean() for q in v]); self.assertTrue(2 < np.ptp(x) < 9 and np.abs(np.diff(x)).max() < 1.2, (np.ptp(x), np.abs(np.diff(x)).max()))
            media.ff("-f", "lavfi", "-i", "sine=f=220:r=48000:d=2", d / "s.flac"); media.main(["audio", "pitch", str(d / "s.flac"), "--by", "12", "--out", str(d / "h")])
        x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(d / "h.flac"), "-ac", "1", "-f", "f32le", "-"], capture_output=True).stdout, np.float32); self.assertAlmostEqual(len(x) / 48000, 2, delta=0.05); self.assertAlmostEqual(np.abs(np.fft.rfft(x)).argmax() * 48000 / len(x), 440, delta=4)

    def test_a_person_stays_and_the_place_changes(self):
        d = self.d; ff_ = media.ff; ff_("-f", "lavfi", "-i", "color=red:s=320x180:r=24:d=2", "-f", "lavfi", "-i", "sine=d=2", "-shortest", d / "ap.mp4"); ff_("-f", "lavfi", "-i", "color=black:s=320x180:r=24:d=2,drawbox=x=100:y=40:w=120:h=120:c=white:t=fill", d / "ap-m.mp4"); ff_("-f", "lavfi", "-i", "color=blue:s=200x200", "-frames:v", 1, d / "new.png")
        px = lambda x, y: tuple(subprocess.run(["ffmpeg", "-v", "error", "-ss", "1", "-i", str(d / "o1.mp4"), "-frames:v", "1", "-vf", f"crop=4:4:{x}:{y},scale=1:1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout)
        with contextlib.redirect_stdout(io.StringIO()):
            media.main(["video", "apart", str(d / "ap.mp4"), "--back", str(d / "new.png"), "--mask", str(d / "ap-m.mp4"), "--out", str(d / "o1")]); self.assertTrue(px(160, 100)[0] > 200 and px(20, 20)[2] > 200 and px(20, 20)[0] < 60); p = media.probe(d / "o1.mp4"); self.assertTrue(p["audio"] and abs(p["seconds"] - 2) < 0.06)
            media.main(["video", "apart", str(d / "ap.mp4"), "--back", "grey", "--mask", str(d / "ap-m.mp4"), "--out", str(d / "o1")]); a, b = px(160, 100), px(20, 20); self.assertTrue(a[0] - a[2] > 150 and abs(b[0] - b[2]) < 12, (a, b))
            media.ff("-f", "lavfi", "-i", "color=c=0x3060ff:s=1280x720:r=24:d=2", "-pix_fmt", "yuv420p", d / "bl.mp4"); media.main(["video", "apart", str(d / "bl.mp4"), "--back", str(d / "new.png"), "--mask", str(d / "ap-m.mp4"), "--out", str(d / "o1")]); a = px(160, 100); self.assertGreater(a[2] - a[0], 120)   # blue inside stays blue
            row = subprocess.run(["ffmpeg", "-v", "error", "-i", str(d / "o1.mp4"), "-frames:v", "1", "-vf", "crop=iw:2:0:360", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout; blue = lambda x: row[x * 3 + 2] - row[x * 3]; self.assertLess(min(blue(x) for x in range(400, 408)), 60); self.assertGreater(blue(430), 120)
            for w in ("blur", "dark", str(d / "ap.mp4")): media.main(["video", "apart", str(d / "ap.mp4"), "--back", w, "--mask", str(d / "ap-m.mp4"), "--out", str(d / "o1")])
            ff_("-f", "lavfi", "-i", "color=red:s=720x576:r=24:d=1", "-vf", "setsar=64/45", d / "tv.mp4"); media.main(["video", "apart", str(d / "tv.mp4"), "--back", "grey", "--mask", str(d / "ap-m.mp4"), "--out", str(d / "o1")]); v = media.probe(d / "o1.mp4")["video"]; self.assertEqual((v["width"], v["height"], v["sample_aspect_ratio"]), (1024, 576, "1:1"))
            ff_("-f", "lavfi", "-i", "sine=d=1", d / "only.wav"); ff_("-f", "lavfi", "-i", "color=white:s=320x180:r=24:d=1", d / "short.mp4")
            for f, m in (("only.wav", "ap-m.mp4"), ("ap.mp4", "short.mp4"), ("ap.mp4", "only.wav")):
                with self.assertRaises(media.EngineError): media.main(["video", "apart", str(d / f), "--back", "grey", "--mask", str(d / m), "--out", str(d / "o2")])
        with self.assertRaises(SystemExit): media.main(["video", "apart", str(d / "ap.mp4"), "--back", "pink", "--mask", str(d / "ap-m.mp4"), "--out", str(d / "o1")])
        with self.assertRaises(SystemExit): media.main(["video", "mask", str(d / "ap.mp4"), "--out", str(d / "o1")])

    def test_a_stuck_listener_hears_again_in_pieces(self):
        from unittest import mock; f = self.d / "long.wav"; media.ff("-f", "lavfi", "-i", "sine=f=300:r=48000:d=27,volume=0.3", f); asked = []
        said = "one two three four five six seven eight nine ten"
        def hear(f, language=None, pieces=False): asked.append(pieces); return {"text": said if pieces else said + " go on" * 40, "words": []}
        with mock.patch.object(media, "hear", hear): num, found = {}, []; o = mock.Mock(script=said, silent=False); look.sound_checks(f, media.probe(f), o, lambda *a: found.append(a), num, [])
        self.assertEqual(asked, [False, True]); self.assertEqual(num["heard"], said); self.assertFalse([x for x in found if "words" in x[1]])

    def test_a_long_opening_gets_short(self):
        v = lambda n, i="c4|": "V: Vocal\n" + "z32|" * n + "\nV: Ins\n" + i * n + "\n"
        t = "X:1\nK:C\n% intro\n" + v(4) + v(4) + v(1) + "% verse\n" + v(4); s, was, now = media.short_intro(t)
        self.assertEqual((was, now), (9, 3)); self.assertEqual(s, "X:1\nK:C\n% intro\n" + v(2) + v(1) + "% verse\n" + v(4))
        self.assertEqual(media.short_intro(t, 99), (t, 9, 9)); self.assertEqual(media.short_intro("X:1\n% verse\n" + v(4))[1:], (0, 0)); self.assertNotIn("intro", media.short_intro(t, 0)[0])
        s = media.short_intro("X:1\nK:C\n% intro\nV: Vocal\nZ8|\nK:G\nV: Ins\nZ2|a|b|c|d|e|f|\n% verse\n" + v(2))[0]; self.assertIn("V: Vocal\nZ|Z|Z|\nV: Ins\nd|e|f|\n% verse", s); self.assertIn("K:G", s)
        odd = "X:1\n% intro\nV: Vocal\nZ8|\nV: Ins\na|b|\n% verse\n"; self.assertEqual(media.short_intro(odd)[0], odd)

    def test_a_song_makes_its_score_first(self):
        from unittest import mock; d = self.d; ran = []; score = "X:1\n% intro\nV: Vocal\nZ9|\n% verse\nV: Vocal\nc|\n"
        def run(g, **k): ran.append((k["tag"], [x["inputs"].get("abc") for x in g.values() if x["class_type"] == "YuE2GenerateMusic"])); return {"job": "j", "files": [], "texts": [score], "seconds": 1, "peak_mb": 1}
        (d / "s.abc").write_text(score)
        with mock.patch.object(media.engine, "run", run), mock.patch.object(media.engine, "seal"), contextlib.redirect_stdout(io.StringIO()):
            go = lambda text, *a: (ran.clear(), media.main(["song", "make", "--style", "folk", "--text", text, "--out", str(d / "o"), *a]), list(ran))[2]
            x = go("[Verse] la la"); self.assertEqual([t for t, _ in x], ["song.score", "song.make"]); self.assertIn("Z|Z|Z|", x[1][1][0]); self.assertIn("Z|Z|Z|", (d / "o.abc").read_text())
            self.assertEqual([t for t, _ in go("[Instrumental]")], ["song.make"])   # its opening is the music
            self.assertEqual(go("la", "--abc", str(d / "s.abc"))[0][1], [score]); self.assertIn("Z|Z|", go("la", "--abc", str(d / "s.abc"), "--intro", "2")[0][1][0])

    def test_a_song_is_taken_apart(self):
        d = self.d; from unittest import mock; import numpy as np; ff_ = media.ff; ff_("-f", "lavfi", "-i", "sine=f=300:r=44100:d=3", d / "v.flac"); ff_("-f", "lavfi", "-i", "sine=f=1500:r=44100:d=3", d / "m.flac"); ff_("-i", d / "v.flac", "-i", d / "m.flac", "-filter_complex", "amix=normalize=0,aresample=48000", d / "song.wav"); asked = []
        def run(g, **k):
            asked.append([x["class_type"] for x in g.values()]); out = []
            for x in g.values():
                if x["class_type"] == "SaveAudio": n = x["inputs"]["filename_prefix"].split("/")[1]; f = d / f"{n}_1_.flac"; f.write_bytes((d / "v.flac").read_bytes()); out.append(f)
            return {"job": "j", "files": out[::-1], "texts": [], "seconds": 1, "peak_mb": 1}
        level = lambda f, hz: (lambda x: abs(np.dot(x, np.exp(-2j * np.pi * hz * np.arange(len(x)) / 48000))) / len(x))(np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-ac", "1", "-ar", "48000", "-f", "f32le", "-"], capture_output=True).stdout, np.float32))
        with mock.patch.object(media.engine, "run", run), mock.patch.object(media.engine, "put", lambda f: Path(f).name), mock.patch.object(media.engine, "seal"), contextlib.redirect_stdout(io.StringIO()):
            media.main(["audio", "stems", str(d / "song.wav"), "--out", str(d / "k")]); k = d / "k-karaoke.flac"; self.assertGreater(level(k, 1500), 20 * level(k, 300)); self.assertAlmostEqual(media.probe(k)["seconds"], 3, delta=0.02)
            media.main(["audio", "stems", str(d / "song.wav"), "--what", "all", "--out", str(d / "a")]); self.assertEqual(sorted(x.name for x in d.glob("a-*.flac")), [f"a-{n}.flac" for n in ("bass", "drums", "karaoke", "other", "voice")]); self.assertEqual([len([y for y in x if y == "SaveAudio"]) for x in asked], [1, 4])
            with self.assertRaises(SystemExit): media.main(["audio", "stems", str(d / "song.wav"), "--what", "guitar", "--out", str(d / "a")])
            ff_("-f", "lavfi", "-i", "color=red:s=64x64", "-frames:v", 1, d / "c.jpg"); ff_("-i", d / "song.wav", "-i", d / "c.jpg", "-map", "0:a", "-map", "1:v", "-c:v", "copy", "-disposition:v", "attached_pic", d / "cover.mp3"); media.main(["audio", "stems", str(d / "cover.mp3"), "--out", str(d / "c")]); self.assertAlmostEqual(media.probe(d / "c-karaoke.flac")["seconds"], 3, delta=0.1)
            ff_("-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo:d=1", d / "none.wav"); n = len(asked)
            ff_("-i", d / "song.wav", "-filter_complex", "[0:a]aformat=channel_layouts=mono,pan=5.1|FC=c0[a]", "-map", "[a]", d / "six.wav"); media.main(["audio", "stems", str(d / "six.wav"), "--out", str(d / "s6")]); self.assertGreater(level(d / "s6-karaoke.flac", 1500), 0.05); self.assertFalse(list(d.glob("*.mix.wav"))); n = len(asked)
            for f, out in (("none.wav", "z"), ("a-voice.flac", "a")):   # silence, and a source its own stem would replace
                with self.assertRaises(media.EngineError): media.main(["audio", "stems", str(d / f), "--what", "all", "--out", str(d / out)])
            self.assertEqual(len(asked), n)

    def test_a_voice_too_short_for_its_words_says_so(self):
        d = self.d; from unittest import mock; import contextlib, io, media; words = "one two three four five six seven eight nine ten"
        ff_ = lambda *a: subprocess.run(["ffmpeg", "-v", "error", "-y", *map(str, a)], check=True)
        ff_("-f", "lavfi", "-i", "sine=300:d=3", d / "ok.flac"); ff_("-f", "lavfi", "-i", "sine=300:d=1.5", "-af", "apad=pad_dur=2", d / "bad.flac"); ff_("-f", "lavfi", "-i", "anullsrc=d=3", d / "none.flac")
        self.assertEqual(media.hurried(d / "ok.flac", words), ""); self.assertEqual(media.hurried(d / "bad.flac", "one two three four five six seven"), "")
        self.assertIn("10 words in 1.5 s", media.hurried(d / "bad.flac", "[sigh] " + words)); self.assertIn("LOOK", media.hurried(d / "none.flac", words))
        with mock.patch.object(media.engine, "run", lambda g, **k: {"job": "j", "files": [d / "bad.flac"], "seconds": 1, "peak_mb": 1}), contextlib.redirect_stdout(io.StringIO()) as t:
            media.main(["voice", "design", "--voice", "female", "--text", words, "--out", str(d / "v")])
        self.assertIn("--seconds 3", t.getvalue()); self.assertEqual(media.hurried(d / "bad.flac", words, 2.0), ""); self.assertEqual(media.hurried(d / "bad.flac", "well \u2014 " * 5), "")
        for what in ("probe", "subprocess"):   # a broken check must not cost the finished voice
            with mock.patch.object(media, what, side_effect=OSError("paging file"), **({"run": mock.Mock(side_effect=OSError("paging file"))} if what == "subprocess" else {})), mock.patch("learn.signal") as sig:
                self.assertEqual(media.hurried(d / "bad.flac", words), ""); self.assertEqual(sig.call_count, 1)

    def test_is_it_the_same_person(self):
        d = self.d; from unittest import mock; import numpy as np; from PIL import Image; e = lambda *v: np.array([v], np.float32)
        for n in ("mira", "tom"): (d / n / "v001").mkdir(parents=True, exist_ok=True); Image.new("RGB", (100, 100), "white").save(d / n / "v001" / "face.png")
        media.ff("-f", "lavfi", "-i", "color=red:s=320x180:r=24:d=2", d / "f.mp4"); seen = iter([[(.5, [0, 0, 1, 1], e(1, 0))], [(.5, [0, 0, 1, 1], e(0, 1))], [(.3, [.1, .1, .1, .3], e(1, .1))], [(.3, [.1, .1, .1, .3], e(.1, 1)), (.05, [0, 0, .1, .05], e(1, 1))], [], [(.3, [.2, .1, .1, .3], e(-1, .1))]])
        def go(*a, code=0):
            with contextlib.redirect_stdout(io.StringIO()) as t: self.assertEqual(look.main(["same", *map(str, a)]), code)
            return t.getvalue()
        with mock.patch.object(look, "faces", lambda im: next(seen)): t = go(d / "f.mp4", "--to", d / "mira/v001/face.png", "--to", d / "tom/v001/face.png")
        self.assertIn("mira: 1 faces", t); self.assertIn("tom: 2 faces", t); self.assertIn("FLAG 1 of 3 faces", t); self.assertIn("look at 1.5 s", t); self.assertIn("not compared: 1", t); go(d / "f.mp4", code=2); go(code=2)
        with mock.patch.object(look, "faces", lambda im: []), self.assertRaises(media.EngineError): go(d / "f.mp4", "--to", d / "mira/v001/face.png")
        (d / "video pics").mkdir(); Image.new("RGB", (99, 99), "white").save(d / "video pics/dev.png"); (d / "bad.png").write_bytes(b"x" * 99); mira, dev = d / "mira/v001/face.png", d / "video pics/dev.png"; go(d / "f.mp4", "--to", mira, "--every", "x", code=2); go(d / "f.mp4", "--to", mira, "--every", code=2)
        with mock.patch.object(look, "faces", lambda im: [(.5, [0, 0, 1, 1], e(1, 0) if im.shape[0] == 100 else e(0, 1))]):
            t = go(mira, "--to", mira, "--to", dev); self.assertIn("mira: 1 faces", t); self.assertIn("dev: no face is closest", t)
            with self.assertRaisesRegex(media.EngineError, "cannot be read"): go(d / "bad.png", "--to", mira)
            media.ff("-f", "lavfi", "-i", "testsrc2=s=320x180:r=24:d=4", "-movflags", "+faststart", d / "whole.mp4"); go(d / "whole.mp4", "--to", mira); b = (d / "whole.mp4").read_bytes(); (d / "half.mp4").write_bytes(b[:len(b) * 6 // 10])
            with self.assertRaisesRegex(media.EngineError, "half copied"): go(d / "half.mp4", "--to", mira)
            media.ff("-f", "lavfi", "-i", "sine=d=6", "-itsoffset", 2, "-i", d / "whole.mp4", "-map", "0:a", "-map", "1:v", "-c:v", "copy", "-movflags", "+faststart", d / "late.mp4"); b = (d / "late.mp4").read_bytes(); (d / "half2.mp4").write_bytes(b[:len(b) * 3 // 4])
            media.ff("-i", d / "whole.mp4", "-c", "copy", d / "clock.ts"); media.ff("-itsoffset", 2, "-i", d / "whole.mp4", "-c", "copy", d / "alone.mkv")
            for f in ("clock.ts", "alone.mkv"): self.assertIn("at 0.0 s", go(d / f, "--to", mira))
            for step in ("0.5", "3", "10"):
                self.assertIn("at 2.0 s", go(d / "late.mp4", "--to", mira, "--every", step))
                for f in ("half.mp4", "half2.mp4"):
                    with self.assertRaisesRegex(media.EngineError, "half copied"): go(d / f, "--to", mira, "--every", step)

    def test_a_clip_that_moves_like_another(self):
        d = self.d; from unittest import mock; media.ff("-f", "lavfi", "-i", "color=red:s=720x576:r=30:d=1", "-vf", "setsar=64/45", d / "g.mp4"); asked = []
        def run(g, **k): asked.append(g); f = d / "o.mp4"; f.write_bytes(b"x"); return {"job": "j", "files": [f], "texts": [], "seconds": 1, "peak_mb": 1}
        with mock.patch.object(media.engine, "run", run), mock.patch.object(media.engine, "put", lambda f: Path(f).name), mock.patch.object(media.engine, "seal"), contextlib.redirect_stdout(io.StringIO()) as t:
            for k in ("pose", "line", "ready"): media.main(["video", "make", "--text", "a man walks", "--guide", str(d / "g.mp4"), "--guide-as", k, "--out", str(d / "o")])
            with self.assertRaisesRegex(media.EngineError, "video edit does not use --guide"): media.main(["video", "edit", str(d / "g.mp4"), "--text", "red", "--guide", str(d / "g.mp4"), "--out", str(d / "o")])
            for name, out in (("g", "g"), ("t-guide", "t")):   # the guide is never written over
                (d / f"{name}.mp4").write_bytes(was := (d / "g.mp4").read_bytes()); n = len(asked)
                with self.assertRaisesRegex(media.EngineError, "overwrite"): media.main(["video", "make", "--text", "a man walks", "--guide", str(d / f"{name}.mp4"), "--out", str(d / out)])
                self.assertEqual(((d / f"{name}.mp4").read_bytes(), len(asked)), (was, n))
            for bad in ("--strength", "0"), ("--guide-as", "dance"):
                with self.assertRaises(SystemExit), contextlib.redirect_stderr(io.StringIO()): media.main(["video", "make", "--text", "a man walks", "--guide", str(d / "g.mp4"), *bad, "--out", str(d / "o")])
        kinds = [{x["class_type"] for x in g.values()} for g in asked]; self.assertTrue(all("MiniMaxH3FunControlNetApply" in k for k in kinds)); self.assertEqual(["SDPoseDrawKeypoints" in k for k in kinds], [True, False, False]); self.assertEqual(["Canny" in k for k in kinds], [False, True, False]); self.assertIn("its last picture stands", t.getvalue()); self.assertFalse((d / "o.guide.mp4").exists())

    def test_a_drawing_beside_the_clip_never_takes_its_name(self):
        d = self.d; from unittest import mock; en = media.engine; (d / "output" / "kit").mkdir(parents=True); log = []
        for f in ("w_1.mp4", "v_1.mp4"): (d / "output/kit" / f).write_text(f)
        out = {str(n): {"images": [{"filename": f, "subfolder": "kit", "type": "output"}]} for n, f in enumerate(("w_1.mp4", "v_1.mp4"))}
        call = lambda path, data=None, timeout=30: {"prompt_id": "p"} if path == "/prompt" else {"p": {"status": {"status_str": "success"}, "outputs": out}}
        with mock.patch.multiple(en, BASE=d, LINE=d, call=call, start=lambda *a: None, gpu=lambda *a: contextlib.nullcontext(), fill=lambda g: g, Watch=lambda: mock.Mock(peak=1), record=lambda *a, **k: log.append(k["made"]) or "j"):
            g = {"1": {"class_type": "S", "inputs": {"filename_prefix": "kit/w"}}, "2": {"class_type": "S", "inputs": {"filename_prefix": ["1", 0]}}}; r = en.run(g, out=d / "p", limit=9); self.assertRegex(g["1"]["inputs"]["filename_prefix"], r"^kit/w_\w{8}$"); self.assertEqual(g["2"]["inputs"]["filename_prefix"], ["1", 0]); (d / "output/kit/v_1.mp4").write_text("v"); out.pop("0"); en.run({}, final=[str(d / "k1"), str(d / "k2")], limit=9); self.assertEqual([Path(x).name for x in log[1]], ["k1", "k2", "v_1.mp4"])
        self.assertEqual([(f.name, f.read_text()) for f in r["files"]], [("p.mp4", "v_1.mp4"), ("p-guide.mp4", "w_1.mp4")]); self.assertTrue(log[0][0].endswith("p.mp4"))

    def test_a_face_sheet_from_one_master(self):
        d = self.d; from PIL import Image; from unittest import mock; m = d / "master.png"; Image.new("RGB", (300, 400), "white").save(m); asked = []
        def one(o): asked.append((o.files, o.text)); f = Path(o.out + ".png"); Image.new("RGB", (300, 396), "red").save(f); return {"files": [f]}
        with mock.patch.object(media, "h3", one), contextlib.redirect_stdout(io.StringIO()) as t:
            media.main(["image", "set", str(m), "--what", "joy,back", "--out", str(d / "s")]); self.assertEqual([x[0] for x in asked], [[str(m)]] * 2); self.assertTrue("smile" in asked[0][1] and "behind" in asked[1][1]); self.assertIn("face_joy=", t.getvalue()); self.assertIn(" back=", t.getvalue())
            media.main(["image", "set", str(m), "--what", "faces", "--out", str(d / "s")]); self.assertEqual(len(asked), 2 + len(media.FACES) - 1); self.assertEqual(Image.open(d / "s-board.png").width, 4 * 380)
            for bad in ("glee", "faces,glee"):
                with self.assertRaises(SystemExit): media.main(["image", "set", str(m), "--what", bad, "--out", str(d / "s2")])
            n = len(asked); m2 = d / "m2.png"; Image.new("RGB", (300, 400), "blue").save(m2)
            for f, *more in ((m2,), (m, "--seed", "9"), (m, "--text", "stronger")):   # an old face never passes as the new one
                with self.assertRaises(media.EngineError): media.main(["image", "set", str(f), "--what", "calm,joy", "--out", str(d / "s"), *more])
            (d / "s-set.json").unlink()
            for f, out in ((m, "s"), (d / "s-board.png", "s"), (d / "s-joy.png", "s")):
                with self.assertRaises(media.EngineError): media.main(["image", "set", str(f), "--what", "joy", "--out", str(d / out)])
            self.assertEqual(len(asked), n); self.assertEqual(Image.open(d / "s-board.png").width, 4 * 380)
        import render; self.assertLessEqual({"set", "inpaint"}, set(render.MAKES))

    def test_heard_through_a_phone_or_in_a_hall(self):
        import numpy as np
        d = self.d; s = d / "say.flac"; media.ff("-f", "lavfi", "-i", "aevalsrc='0.3*sin(2*PI*150*t)+0.3*sin(2*PI*1000*t)+0.2*sin(2*PI*6000*t)':s=48000:d=1", s)
        pcm = lambda f: np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-af", "pan=mono|c0=c0", "-ar", "48000", "-f", "f32le", "-"], capture_output=True).stdout, np.float32); part = lambda x, hz: np.abs(np.fft.rfft(x[4800:43200]))[round(hz * 0.8)]
        for w in media.HEARD:
            media.main(["audio", "through", str(s), "--what", w, "--out", str(d / "th")]); x = pcm(d / "th.flac"); p = media.probe(d / "th.flac"); self.assertEqual(p["said"], 1); self.assertAlmostEqual(media.dense(d / "th.flac", 1), media.dense(s, 1), delta=1.5, msg=w); self.assertLess(np.abs(x).max(), 0.99, w)
            if w == "phone": self.assertTrue(part(x, 1000) > 8 * part(x, 150) and part(x, 1000) > 8 * part(x, 6000))
            if w == "wall": self.assertGreater(part(x, 150), 8 * part(x, 1000))
            if w == "hall": self.assertGreater(len(x), 48000 * 3); a, b, c = (np.abs(x[int(48000 * t):int(48000 * (t + 0.2))]).mean() for t in (1.05, 1.6, 2.6)); self.assertTrue(a > 2 * b > 4 * c, (a, b, c))
        media.main(["audio", "through", str(s), "--what", "hall", "--out", str(d / "th")]); media.main(["audio", "join", str(d / "th.flac"), str(s), "--out", str(d / "jo")]); self.assertGreater(media.probe(d / "jo.flac")["said"], 4)
        media.main(["audio", "trim", str(s), "--from", "0", "--to", "0.3", "--out", str(d / "sh")])
        for w in media.HEARD: media.main(["audio", "through", str(d / "sh.flac"), "--what", w, "--out", str(d / "th")]); self.assertAlmostEqual(media.dense(d / "th.flac", 0.3), media.dense(d / "sh.flac", 0.3), delta=2, msg=w)
        with self.assertRaises(SystemExit): media.main(["audio", "through", str(s), "--what", "moon", "--out", str(d / "th")])
        self.assertEqual(media.unsaid("[sigh] So [laughter] go."), "So go."); self.assertEqual(media.unsaid("Wait [sigh], no."), "Wait, no."); self.assertEqual([media.unsaid(x) for x in ("\u3042[sigh]\u3044", "\u3042[sigh]\u3001\u3044", "(so [sigh]) go", "a [sigh][laughter] b", "so[sigh]go", "\u3048\uff01[sigh]\u305d\u3046", "\u3042[sigh][laughter]\u3044", "\u305d\u3046\u2026[sigh]\u306d")], ["\u3042\u3044", "\u3042\u3001\u3044", "(so) go", "a b", "so go", "\u3048\uff01\u305d\u3046", "\u3042\u3044", "\u305d\u3046\u2026\u306d"]); self.assertEqual(media.strange("[sigh] a [B EY1 S] b [crying] [OK] [SIGH]"), ["crying", "OK", "SIGH"])

    def test_a_clip_goes_on_or_changes(self):
        import argparse
        d = self.d; clip = lambda n, c, s, t, snd=True: subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color={c}:s={s}:r=24:d={t}", *(["-f", "lavfi", "-i", f"sine=f=300:r=48000:d={t}"] if snd else []), "-c:v", "libx264", "-pix_fmt", "yuv420p", str(d / n)], check=True)
        clip("old.mp4", "red", "640x360", 4); clip("new.mp4", "blue", "320x192", 3); clip("mute.mp4", "red", "640x360", 4, False)
        px = lambda t: tuple(subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", str(d / "x.mp4"), "-frames:v", "1", "-vf", "scale=1:1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout)
        with contextlib.redirect_stdout(io.StringIO()):
            for f in ("old.mp4", "mute.mp4"):
                media.finish_source(d / f, d / "new.mp4", d / "x.mp4", True); p = media.probe(d / "x.mp4"); self.assertAlmostEqual(float(p["video"]["duration"]), 4 + 3 - media.LAP / 24, delta=0.05); self.assertAlmostEqual(float(p["audio"]["duration"]), 4 + 3 - media.LAP / 24, delta=0.1); self.assertGreater(px(3.2)[0], 200); self.assertGreater(px(3.8)[2], 200)
                media.finish_source(d / f, d / "new.mp4", d / "x.mp4", False); p = media.probe(d / "x.mp4"); self.assertEqual((p["video"]["width"], round(p["seconds"], 1)), (640, 4.0)); self.assertGreater(px(3.9)[2], 200)
            wide = d / "wide.mp4"; subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=red:s=641x361:r=24:d=4", "-f", "lavfi", "-i", "sine=f=300:r=48000:d=7", "-c:v", "libx264", "-pix_fmt", "yuv444p", str(wide)], check=True)   # odd sides, sound longer than the picture
            media.finish_source(wide, d / "new.mp4", d / "x.mp4", True); p = media.probe(d / "x.mp4"); self.assertEqual((p["video"]["width"], p["video"]["height"]), (640, 360)); self.assertAlmostEqual(float(p["video"]["duration"]), 4 + 3 - media.LAP / 24, delta=0.05); self.assertAlmostEqual(p["seconds"], 4 + 3 - media.LAP / 24, delta=0.1)
            for v in ("tight", "steady", "shake"): media.main(["video", v, str(wide), "--out", str(d / "x")])
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-display_rotation", "90", "-i", str(d / "old.mp4"), "-c", "copy", str(d / "phone.mp4")], check=True); v = media.probe(d / "phone.mp4")["video"]; self.assertEqual((v["width"], v["height"]), (360, 640)); media.main(["video", "shake", str(d / "phone.mp4"), "--out", str(d / "x")]); v = media.probe(d / "x.mp4")["video"]; self.assertEqual((v["width"], v["height"]), (360, 640))
        for w, h in ((720, 1080), (1920, 800), (1344, 768), (1080, 1920), (1000, 1000)): a, b = media.small(w, h); self.assertLess(abs(a / b / (w / h) - 1), 0.035); self.assertFalse(a % 32 or b % 32)
        for n in ("mkv", "webm"):   # they do not say how long the picture is
            x = d / f"long.{n}"; subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=red:s=320x192:r=24:d=2", "-f", "lavfi", "-i", "sine=d=5", *(["-c:v", "libvpx", "-c:a", "libopus"] if n == "webm" else ["-c:v", "libx264"]), str(x)], check=True); self.assertAlmostEqual(media.seen(media.probe(x)), 2, delta=0.06)
        tv = d / "tv.mp4"; subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=red:s=720x576:r=24:d=4", "-vf", "setsar=16/11", "-pix_fmt", "yuv420p", str(tv)], check=True); self.assertEqual(media.square(media.probe(tv)["video"]), (1048, 576))
        for grow in (True, False): media.finish_source(tv, d / "new.mp4", d / "x.mp4", grow); v = media.probe(d / "x.mp4")["video"]; self.assertEqual((v["width"], v["height"], v.get("sample_aspect_ratio", "1:1")), (1048, 576, "1:1"))
        self.assertIn("no such file: gone.flac", media.ready(["video", "edit", str(tv), "--text", "x", "--say", "gone.flac"])); self.assertIn("the text is empty or its file is missing", media.ready(["video", "edit", str(tv), "--text", "@gone away.txt"]))
        with self.assertRaises(media.EngineError): media.h3_source(argparse.Namespace(verb="edit", text="x", files=[str(d / "old.mp4")], out=str(d / "old"), size=None, say=None, seconds=0))
        o = argparse.Namespace(text="He nods.", files=["a.mp4", "hat.png"], verb="edit"); t = media.words_for(o, "a.mp4")
        for x in ("[video editing + reference generation]", "<Picture 1> shows", "non_diegetic_music:\nN/A"): self.assertIn(x, t)
        o.verb, o.files = "extend", ["a.mp4"]; self.assertIn("[video continuation] ", media.words_for(o, "a.mp4")); self.assertTrue(media.ready(["video", "extend", "nope.mp4", "--text", "x"])); self.assertFalse(media.ready(["video", "edit", str(d / "old.mp4"), "--text", "x"]))

    def test_a_mask_by_place(self):
        from PIL import Image
        Image.new("RGB", (200, 100)).save(self.d / "p.png"); go = lambda *a: media.main(["image", "mask", str(self.d / "p.png"), *a, "--out", str(self.d / "q")])
        with contextlib.redirect_stdout(io.StringIO()): go("--size", "40x20", "--at", "100,50", "--grow", "5")
        self.assertEqual(Image.open(self.d / "q.png").convert("L").getbbox(), (95, 45, 145, 75))
        for bad in (("--size", "40x20"), ("--at", "1,1"), ("--size", "40x20", "--at", "1,1", "--what", "cup")):
            with self.assertRaises(SystemExit): go(*bad)
        self.assertEqual([media.sam3_words(*a) for a in (("person", 1), ("person", 20), ("cup, ,plate", 1))], ["person", "person:20", "cup:1, plate:1"])

    def test_hindi(self):
        self.assertEqual(look.words("कल से ये दुकान बंद।"), ["कल", "से", "ये", "दुकान", "बंद"])
        self.assertEqual(look.compare("चाय तेज़ हूँ", "चाय तेज हूं")[0], 0.0)
        self.assertEqual(look.compare("नई दुकान की चाबी", "नई दुकान की चाय")[0], 0.25)
        self.assertEqual(look.compare("मुट्ठी में क्या छुपा रही है", "मुठी में क्या छुपआ रही है")[0], 0.0)
        self.assertEqual(look.words("ह\u0941" + "\u0902" * 90 + " छत"), ["हुं", "छत"])
        self.assertEqual(look.compare("एक दुआ", "एक दुआ" + " लाइज" * 50)[0], 0.5)
        self.assertEqual([media.language(t) for t in ("छत पक्की है", "お茶", "hello", None, "কাল থেকে বন্ধ।", "।")], ["hi", "ja", None, None, "bn", None])

    def test_words(self):
        self.assertEqual(look.compare("It's twenty years, old.", "its twenty years old")[1] and 1 or 0, 1)
        self.assertEqual(look.compare("The light house, was dark.", "the lighthouse was dark")[0], 0)
        self.assertAlmostEqual(look.compare("do not open the door", "do open the door")[0], 0.2)
        self.assertEqual(look.compare("१२ किताबें", "१२ किताबें")[0], 0)
        t = "\u090f\u0915 \u091a\u093e\u092f"; self.assertEqual(look.compare(t, t + " " + "\u0915\u0930 \u0926\u094b " * 40)[0], 0); self.assertIn("40 times", look.compare(t, t + " " + "\u0915\u0930 \u0926\u094b " * 40)[1][0]); self.assertGreater(look.compare(t, t + " \u0915\u0930 \u0926\u094b")[0], 0.5)   # a listener that is stuck says one piece for ever
        row = "row your boat "; self.assertEqual(look.compare(row * 4 + "home", row * 4 + "home"), (0.0, [])); self.assertEqual(look.compare(row * 4 + "home", row * 9 + "home")[0], 0)

    def test_boxes(self):
        self.assertEqual(media.aspect_box(1280, 720, "9:16"), (404, 720, 438, 0))
        self.assertEqual(media.aspect_box(1280, 720, "9:16", 0.0)[2], 0)
        self.assertEqual(media.aspect_box(768, 1344, "16:9"), (768, 432, 0, 456))
        self.assertEqual([media.shape(*x, 2.0) for x in ((1856, 1056), (1344, 768))], [(1856, 1056)] * 2); self.assertEqual(media.shape(16, 9, 4.0), (2656, 1504))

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
