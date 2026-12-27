"""Cuts with cards, stills, moves, changes, titles, ducking, looks and beats, with planted mistakes. No GPU. Run: python -X utf8 test_cutting.py"""
import json, os, subprocess, sys, tempfile, unittest
os.environ["MEDIA_PORT"] = "1"
from pathlib import Path
from unittest import mock

KIT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KIT))
import numpy as np   # noqa: E402
import beats, cutting, media, words   # noqa: E402
from lib import No   # noqa: E402


def ff(*a):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *map(str, a)], check=True)


def pictures(f, w=32, h=18):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-vf", f"scale={w}:{h}:flags=area", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    return np.frombuffer(r, np.uint8).reshape(-1, h, w, 3).astype(float)


class T(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.t = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        cls.h = h = Path(cls.t.name)
        for n, c in (("red", "red"), ("green", "green"), ("orange", "0xE0A020")):
            ff("-f", "lavfi", "-i", f"color={c}:s=320x180:r=24:d=3", "-f", "lavfi", "-i", "sine=f=400:r=48000:d=3", "-c:v", "libx264", "-crf", "10", "-pix_fmt", "yuv420p", h / f"{n}.mp4")
        ff("-f", "lavfi", "-i", "testsrc2=s=640x360", "-frames:v", 1, h / "p.png")
        ff("-f", "lavfi", "-i", "sine=f=900:r=48000:d=1", h / "talk.flac")
        ff("-f", "lavfi", "-i", "sine=f=120:r=48000:d=8", h / "music.flac")

    @classmethod
    def tearDownClass(cls):
        cls.t.cleanup()

    def edit(self, *clips, **k):
        return {"size": "320x180", "clips": [dict(c) for c in clips], **k}

    def make(self, e, said=(), texts=None):
        self.assertEqual(cutting.faults(self.h, e), [])
        inp, g, self.notes = cutting.build(self.h, e, said, texts)
        o = self.h / "o.mkv"
        media.ff(*inp, "-filter_complex", g, "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-crf", "10", "-c:a", "pcm_f32le", o)
        return o

    RED, GREEN = {"file": "red.mp4", "from": 0.5, "to": 2.5, "shot": "r"}, {"file": "green.mp4", "from": 0.5, "to": 2.5, "shot": "g"}

    def test_a_change_costs_no_time(self):
        for into in cutting.INTO:
            v = pictures(self.make(self.edit({**self.RED, "into": into, "into_s": 0.5}, self.GREEN)))
            self.assertEqual(len(v), 96, into)
            self.assertTrue(v[36].mean((0, 1))[0] > 180 and v[60].mean((0, 1))[0] < 60, into)
            m = v[43:54].mean((1, 2)); self.assertTrue(any(np.abs(x - v[30].mean((0, 1))).max() > 20 and np.abs(x - v[66].mean((0, 1))).max() > 20 for x in m), (into, m))

    def test_hard_cuts_cards_stills_and_speed(self):
        e = self.edit(self.RED, {"card": "#0000ff", "seconds": 1}, {"file": "p.png", "seconds": 1, "move": "push"}, {"file": "p.png", "seconds": 1, "move": "still"}, {**self.GREEN, "speed": 2}, {"file": "p.png", "seconds": 1, "fit": "blur"})
        v = pictures(self.make(e)); self.assertEqual(len(v), 24 * 7)
        self.assertGreater(v[60].mean((0, 1))[2], 200); self.assertGreater(np.abs(v[73] - v[94]).mean(), 3); self.assertLess(np.abs(v[98] - v[118]).mean(), 1)
        self.assertEqual(cutting.quiet_cuts(e)[0], [2.0, 3.0, 4.0, 5.0, 6.0])

    def test_slow_push_does_not_shake(self):
        v = pictures(self.make(self.edit({"file": "p.png", "seconds": 2, "move": {"from": [0.3, 0.5, 1], "to": [0.7, 0.4, 1.4]}})), 160, 90)
        d = np.abs(np.diff(v, axis=0)).mean((1, 2, 3)); self.assertLess(d[2:-2].std() / d[2:-2].mean(), 0.35)

    def test_mistakes_are_found_first(self):
        F = lambda *c, **k: "; ".join(cutting.faults(self.h, self.edit(*c, **k)))
        self.assertIn("beyond 2.9", F({**self.RED, "to": 2.9, "into": "dissolve"}, self.GREEN)); self.assertIn("before 0.1", F({**self.RED, "into": "dip"}, {**self.GREEN, "from": 0.1}))
        self.assertIn("nothing comes after", F({**self.RED, "into": "dip"})); self.assertIn("unknown word fade", F({**self.RED, "fade": 1})); self.assertIn("no file", F({**self.RED, "file": "x.mp4"}))
        self.assertIn("\"seconds\" is missing", F({"file": "p.png"})); self.assertIn("no look", F(self.RED, look="sepia")); self.assertIn("contrast 9", F(self.RED, look={"contrast": 9})); self.assertIn("move spin", F({**self.RED, "move": "spin"}))
        self.assertIn("too short", F(self.RED, {"card": "#000000", "seconds": 0.3, "into": "dip"}, self.GREEN) + F({**self.RED, "into": "dip"}, {"card": "#000000", "seconds": 0.3, "into": "dip"}, self.GREEN))
        self.assertIn("starts at 5", F(self.RED, sounds=[{"file": "talk.flac", "at": 5}])); self.assertIn("match_to", F(self.RED, match_to="q")); self.assertIn("center", F(self.RED, size="180x320")); self.assertNotIn("center", F({**self.RED, "fit": "blur"}, size="180x320"))
        self.assertIn("take ends", F({**self.RED, "to": 2.9, "into": "dissolve"}, self.GREEN)); self.assertIn("the cut wants 4", F({**self.RED, "to": 4})); self.assertIn("size", F(self.RED, size="321x180"))

    def test_looks_keep_the_hue(self):
        import colorsys
        c = {"file": "orange.mp4", "from": 0, "to": 1}; hue = lambda **k: colorsys.rgb_to_hsv(*(pictures(self.make(self.edit(c, **k)))[10].mean((0, 1)) / 255))
        a = hue(); self.assertTrue(all(abs(hue(look=l)[0] - a[0]) < 0.03 for l in ("warm", "faded", "soft", {"glow": 1}, {"warmth": 0.3})), a)   # once an orange shirt went grey, once all went purple
        v = pictures(self.make(self.edit(c, look={"warmth": 0.1})))[10]; self.assertLess(v.std((0, 1)).max(), 6); self.assertLess(hue(look="noir")[1], 0.1)

    def test_colours_move_to_the_master(self):
        e = self.edit({"file": "orange.mp4", "from": 0, "to": 1, "shot": "a"}, {"file": "red.mp4", "from": 0, "to": 1, "shot": "b"}, {"file": "red.mp4", "from": 1, "to": 2, "shot": "c", "match": False}, match_to="a")
        v = pictures(self.make(e)).mean((1, 2)); self.assertGreater(np.abs(v[36] - v[60]).max(), 8); self.assertEqual(len(self.notes), 1)

    def rms(self, f, a, b, hz=None):
        x = beats.wave(f, 48000)[int(a * 48000):int(b * 48000)]
        s = np.abs(np.fft.rfft(x * np.hanning(len(x)))); q = np.fft.rfftfreq(len(x), 1 / 48000)
        return 20 * np.log10(s[(q > hz - 20) & (q < hz + 20)].max() + 1e-9)

    def test_music_goes_down_under_speech(self):
        e = self.edit({"card": "#000000", "seconds": 7}, sounds=[{"file": "talk.flac", "at": 3, "text": "hello"}, {"file": "music.flac", "at": 0, "duck": -12}])
        o = self.make(e, [(3, 4, "hello")]); loud, low, after = (self.rms(o, a, a + 0.6, 120) for a in (1, 3.2, 5.5))
        self.assertAlmostEqual(loud - low, 12, delta=1); self.assertAlmostEqual(loud, after, delta=0.5)

    def test_sound_before_its_picture(self):
        c = lambda **k: self.edit({"card": "#000000", "seconds": 2}, {"file": "red.mp4", "from": 1, "to": 2, **k}, {"card": "#000000", "seconds": 2})
        o = self.make(c()); self.assertLess(self.rms(o, 1.3, 1.9, 400), -20); o = self.make(c(early=0.8, late=0.8)); self.assertGreater(self.rms(o, 1.3, 1.9, 400), 20); self.assertGreater(self.rms(o, 3.1, 3.7, 400), 20)

    def test_words(self):
        w = words.align("एक चाय दो ना", [[0.1, 0.4, "एक"], [0.5, 0.9, "चाय"], [1.4, 1.8, "ना"]], 0, 2); self.assertEqual([x[2] for x in w], ["एक", "चाय", "दो", "ना"]); self.assertEqual(w[2][:2], [0.9, 1.4])
        self.assertTrue(all(a[1] <= b[0] + 1e-9 and a[0] < a[1] for a, b in zip(w, w[1:])))
        g = words.groups(words.spread("one two three four five", 0, 2), 4, 40); self.assertEqual([len(x) for x in g], [3, 2])
        self.assertEqual(words.clock(59.999), "0:01:00.00"); self.assertRaises(No, words.color, "red"); self.assertIn("ab", words.clean("{a}b\\"))
        for s in words.STYLES:
            t = words.sheet(768, 1344, [(0, 2, "एक चाय दो", None)], captions=s); self.assertIn("Nirmala UI", t); self.assertIn("Dialogue", t)
        self.assertRaises(No, words.sheet, 320, 180, [], [{"kind": "credits", "lines": [["a", "b"]] * 20, "at": 0, "to": 2}]); self.assertIn(r"\move", words.sheet(320, 180, [], [{"kind": "credits", "how": "roll", "lines": [["a", "b"]] * 20, "at": 0, "to": 9}]))
        self.assertRaises(No, words.sheet, 320, 180, [], [{"text": "x", "at": 2, "to": 1}])

    def test_words_are_seen_and_stay_in_the_safe_part(self):
        ff("-f", "lavfi", "-i", "color=black:s=360x640:r=24:d=2", self.h / "tall.mp4")
        (self.h / "c.srt").write_text("1\n00:00:00,000 --> 00:00:02,000\nA rather long sentence that needs\ntwo lines\n", "utf-8"); media.captions(self.h / "tall.mp4", self.h / "c.srt", self.h / "cap.mkv")
        r = subprocess.run(["ffmpeg", "-v", "error", "-ss", "1", "-i", str(self.h / "cap.mkv"), "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True).stdout
        y, x = np.nonzero(np.frombuffer(r, np.uint8).reshape(640, 360) > 128); l, rr, t, b = words.safe(360, 640)
        self.assertGreater(len(x), 200); self.assertTrue(x.min() >= l * 360 - 4 and x.max() <= 360 * (1 - rr) + 4 and y.min() >= t * 640 and y.max() <= 640 * (1 - b) + 4, (x.min(), x.max(), y.min(), y.max()))

    def clicks(self, name, bpm, sec):
        s = 60 / bpm; f = self.h / name
        ff("-f", "lavfi", "-i", f"aevalsrc='0.8*sin(2*PI*180*t)*exp(-30*mod(t,{s}))*(1+lt(mod(t,{4 * s}),0.1))/2':s=48000:d={sec}", f); return f

    def test_beats(self):
        for bpm in (72, 100, 128):
            q = beats.find(self.clicks(f"c{bpm}.flac", bpm, 20)); self.assertAlmostEqual(q["tempo"], bpm, delta=1.5); s = 60 / bpm
            self.assertLess(max(abs((t + s / 2) % s - s / 2) for t in q["beats"]), 0.05); self.assertLess(max(abs((t + s) % (4 * s) - s) for t in q["bars"][1:]), 0.06)
        self.assertRaises(No, beats.find, self.h / "talk.flac")
        for want in (12.0, 31.0):
            f, note = beats.fit(self.h / "c100.flac", want, self.h / "fit.flac"); self.assertAlmostEqual(media.probe(f)["seconds"], want, delta=0.02); self.assertGreater(beats.find(f)["steady"], 0.9)
        self.assertRaises(No, beats.fit, self.h / "c100.flac", 12, self.h / "c100.flac")

    def test_cuts_go_to_the_beat_and_take_their_sounds_along(self):
        self.clicks("m.flac", 100, 12); p = self.h / "proj"; p.mkdir(exist_ok=True)
        for f in ("red.mp4", "green.mp4", "talk.flac", "m.flac"):
            (p / f).write_bytes((self.h / f).read_bytes())
        e = self.edit({**self.RED, "to": 2.4}, self.GREEN, {"card": "#000000", "seconds": 2}, sounds=[{"file": "m.flac", "at": 0}, {"file": "talk.flac", "at": 2.5, "text": "hi"}]); (p / "edit.json").write_text(json.dumps(e))
        with mock.patch.object(beats, "PROJECTS", self.h):
            t = beats.snap("proj", "edit")
        n = json.loads((p / "edit.json").read_text()); self.assertAlmostEqual(cutting.starts(n)[0][1], 1.8, delta=0.05); self.assertAlmostEqual(n["sounds"][1]["at"], 2.4, delta=0.05); self.assertEqual(n["sounds"][0]["at"], 0); self.assertIn("->", t)
        self.assertEqual(json.loads((p / "edit.before-beat.json").read_text()), e)

    def test_a_stuck_listener(self):
        import look
        self.assertEqual(look.compare("एक चाय", "एक चाय " + "कर दो " * 40)[0], 0); self.assertIn("40 times", look.compare("एक चाय", "एक चाय " + "कर दो " * 40)[1][0]); self.assertGreater(look.compare("एक चाय", "एक चाय कर दो")[0], 0.5)

    def test_the_check_knows_what_was_planned(self):
        o = self.make(self.edit({**self.RED, "into": "white"}, self.GREEN, {"card": "#000000", "seconds": 1})); look = lambda *a: subprocess.run([sys.executable, "-X", "utf8", str(KIT / "look.py"), "check", str(o), "--holds", *a], capture_output=True, text=True, encoding="utf-8").stdout
        t = look(); self.assertIn("black picture", t); self.assertIn("flash", t); t = look("--dark", "1.75-2.25,4-5", "--cuts", "4"); self.assertNotIn("black picture", t); self.assertNotIn("flash", t); self.assertNotIn("not planned", t)

    def test_layers_twos_and_a_frame_that_goes_along(self):
        ff("-f", "lavfi", "-i", "color=black@0:s=640x360,format=rgba,drawbox=x=300:y=100:w=40:h=160:c=white:t=fill:replace=1", "-frames:v", 1, self.h / "fig.png")
        e = self.edit({"seconds": 1, "layers": [{"file": "p.png", "move": "left"}, {"file": "fig.png"}]}); v = pictures(self.make(e), 320, 180)
        self.assertGreater(v[2][100, 160].min(), 235); self.assertGreater(v[22][100, 160].min(), 235); self.assertGreater(np.abs(v[1] - v[22])[:, :120].mean(), 5)   # the figure stands, the back moves
        self.assertIn("no file", "".join(cutting.faults(self.h, self.edit({"seconds": 1, "layers": [{"file": "none.png"}]}))))
        ff("-f", "lavfi", "-i", "testsrc2=s=320x180:r=24:d=2", "-c:v", "libx264", "-crf", "5", "-pix_fmt", "yuv420p", self.h / "mv.mp4"); C = {"file": "mv.mp4", "from": 0, "to": 2}
        d = lambda **k: (np.abs(np.diff(pictures(self.make(self.edit({**C, **k})), 64, 36), axis=0)).mean((1, 2, 3)) > 0.5).sum(); self.assertGreater(d(), 40); self.assertTrue(20 <= d(every=2) <= 25); self.assertTrue(13 <= d(every=3) <= 17)
        ff("-f", "lavfi", "-i", "color=black:s=640x360:r=24:d=2,geq=lum='255*lt(abs(X-(60+260*T)),20)':cb=128:cr=128", "-pix_fmt", "yuv420p", "-c:v", "libx264", self.h / "walk.mp4")
        e = self.edit({"file": "walk.mp4", "from": 0, "to": 2, "center": [[0, 0.0], [2, 1.0]]}, size="180x320"); v = pictures(self.make(e), 45, 80); self.assertGreater(v[24][40].max(), 150); self.assertGreater(v[40][40].max(), 150)
        self.assertIn("in order", "".join(cutting.faults(self.h, self.edit({"file": "walk.mp4", "from": 0, "to": 2, "center": [[2, 0], [1, 1]]}, size="180x320"))))

    def test_what_the_reader_found(self):
        import look
        self.assertEqual(look.compare("row your boat " * 4 + "home", "row your boat " * 4 + "home"), (0.0, [])); self.assertEqual(look.compare("row your boat " * 4 + "home", "row your boat " * 9 + "home")[0], 0)
        B = {"card": "#000000", "seconds": 1}; self.assertEqual(cutting.quiet_cuts(self.edit({**self.RED, "into": "dip"}, B, B))[1], [(1.75, 4.0)])
        many = self.edit({"card": "#000000", "seconds": 118}, sounds=[{"file": "music.flac", "at": 0, "loop_to": 118, "duck": -9}])
        inp, g, _ = cutting.build(self.h, many, [(k * 1.8, k * 1.8 + 0.5, "x") for k in range(64)]); f = self.h / "g.txt"; f.write_text(g, "utf-8"); media.ff(*inp, "-/filter_complex", f, "-map", "[a]", "-map", "[v]", "-t", 3, "-f", "null", "-")
        self.assertNotIn("max(", g)
        (self.h / "shots").mkdir(exist_ok=True); (self.h / "shots" / "r.json").write_text(json.dumps({"line": {"text": "hi you", "file": "talk.flac", "at": 0.2}}))
        two = self.edit(self.RED, self.RED); self.assertEqual([x[0] for x in cutting.spoken(self.h, two)], [0.0, 2.0]); self.assertEqual(len(cutting.spoken(self.h, {**two, "sounds": [{"file": "talk.flac", "at": 0, "text": "hi you"}]})), 2)
        with mock.patch.object(words, "times", return_value=[[0, 0.2, "hi"], [0.4, 0.9, "you"]]):
            t = cutting.timed(cutting.spoken(self.h, two)); self.assertEqual([[w for *_, w in x[3]] for x in t], [["you"], ["you"]]); self.assertTrue(all(a <= s and e <= b for a, b, _, ws in t for s, e, _ in ws))
            s = cutting.timed(cutting.spoken(self.h, self.edit(self.GREEN, sounds=[{"file": "talk.flac", "at": 1, "seconds": 0.3, "text": "hi you"}]))); self.assertEqual((s[0][1], [w[2] for w in s[0][3]]), (1.3, ["hi"]))
        (self.h / "shots" / "r.json").write_text(json.dumps({"line": {"text": "one two three four", "file": "talk.flac", "at": 1}}))
        t = [x[2] for x in cutting.spoken(self.h, self.edit({**self.RED, "to": 1.5}, {"card": "#000000", "seconds": 1}, {**self.RED, "from": 1.5}))]; self.assertEqual((len(t), " ".join(t)), (2, "one two three four"))
        F = lambda *c, **k: "; ".join(cutting.faults(self.h, self.edit(*c, **k)))
        for t, w in (({"text": "x", "to": 1}, "missing"), ({"kind": "big", "text": "x", "at": 0, "to": 1}, "title 1: kind"), ({"text": "x", "at": 0, "to": 1, "size": 9}, "unknown word size")):
            self.assertIn(w, F(self.RED, titles=[t]))
        self.assertIn("match_to", F({"card": "#000000", "seconds": 1, "shot": "k"}, match_to="k")); self.assertIn("longer than the film", F(self.RED, close=3)); self.assertIn("nothing to hear", F(self.RED, sounds=[{"file": "talk.flac", "at": 0, "from": 2}]))
        (self.h / "i.srt").write_text("1\n00:00:00,000 --> 00:00:01,000\n{\\an8}<i>soft</i>\n", "utf-8")
        with mock.patch.object(words, "sheet", side_effect=lambda w, h, said, **k: self.assertEqual(said[0][2], "soft") or "x"), mock.patch.object(media, "ff"):
            media.captions(self.h / "red.mp4", self.h / "i.srt", self.h / "i.mkv")

    def test_layers_and_covers_refuse_what_they_cannot(self):
        import tempfile
        with tempfile.TemporaryDirectory() as t:
            t = Path(t); (t / "a.png").touch(); (t / "a.mp4").touch(); go = lambda **l: cutting.layer(t, {"file": "a.png", **l})
            self.assertIsNone(go()); self.assertIsNone(go(move={"from": [.5, .5, 1], "to": [.5, .5, 1.2]})); self.assertIn("zoom", go(move={"from": 1, "to": 2})); self.assertIn("zoom", go(move="fly")); self.assertIn("no picture", go(file="a.mp4")); self.assertIn("no file", go(file="b.png"))
        with self.assertRaises(words.No): words.cover("x", "  ", "y", (720, 1280))
        with self.assertRaises(words.No): words.cover("x", "a", "y", (720, 1280), face="No, x")

    def test_repairs(self):
        self.assertEqual(media.shape(1856, 1056, 2.0), (1856, 1056)); self.assertEqual(media.shape(1344, 768, 2.0), (1856, 1056)); self.assertEqual(media.shape(16, 9, 4.0), (2656, 1504))
        import render
        self.assertIn("inpaint", render.MAKES)
        r = subprocess.run([sys.executable, "-X", "utf8", str(KIT / "hear.py")], capture_output=True, text=True, encoding="utf-8"); self.assertEqual(r.returncode, 2); self.assertIn("Usage", r.stdout)


if __name__ == "__main__":
    unittest.main()
