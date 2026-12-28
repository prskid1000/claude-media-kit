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

    def test_joins_inside_a_take_are_known(self):
        import json
        with tempfile.TemporaryDirectory() as t:
            h = Path(t); (h / "shots").mkdir(); (h / "shots" / "s01.json").write_text(json.dumps({"id": "s01", "cuts": [{"at": 1}, {"at": 4}, {"at": 7}]}))
            e = {"clips": [{"card": "#000000", "seconds": 1}, {"shot": "s01", "file": "takes/a.mp4", "from": 2, "to": 6, "speed": 2}, {"shot": "s01", "file": "takes/a.mp4", "from": 6, "to": 8}]}
            self.assertEqual(cutting.joins(h, e), [1, 2, 3, 4])
            s = {"shot": "s01", "file": "takes/a.mp4"}
            self.assertEqual(cutting.joins(h, {"clips": [{**s, "from": 3.98, "to": 6}, {**s, "from": 5, "to": 7.02}, {**s, "from": 3.98, "to": 6}, {**s, "from": 5, "to": 7.02}]}), [2.0, 4.0, 6.0])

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
        v = pictures(self.make(self.edit(c, look={"warmth": 0.1})))[10]; self.assertLess(v.std((0, 1)).max(), 6); self.assertLess(hue(look="noir")[1], 0.1); self.assertEqual(cutting.grade({"color": 0, "vignette": 0.5})[-1], "hue=s=0"); self.assertEqual(len(cutting.grade({"color": 0})), 1)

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

    def test_a_line_over_a_soft_change_is_said_once(self):
        p = self.h / "once"; (p / "shots").mkdir(parents=True, exist_ok=True); ff("-f", "lavfi", "-i", "color=red:s=320x192:r=24:d=4", p / "t.mp4"); ff("-f", "lavfi", "-i", "sine=d=1", p / "l.flac"); (p / "shots/s01.json").write_text(json.dumps({"id": "s01", "line": {"id": "L1", "who": "character/x", "text": "one two three four five six", "file": "l.flac", "at": 0.8}}))
        c = lambda a, b, **m: {"shot": "s01", "file": "t.mp4", "from": a, "to": b, **m}
        for one, two in (({"into": "dissolve"}, {}), ({"late": 0.1}, {"early": 0.3}), ({}, {}), ({"late": 0.4}, {}), ({"late": 0.55}, {}), ({"into": "dissolve", "into_s": 0.3}, {})):
            q = cutting.spoken(p, {"size": "320x192", "clips": [c(0.5, 1.3, **one), c(1.3, 2.5, center=0.2, **two)]}); self.assertEqual(" ".join(x[2] for x in q), "one two three four five six", (one, two)); self.assertAlmostEqual(q[0][0], 0.3, delta=0.03); self.assertAlmostEqual(q[-1][1], 1.3, delta=0.16); self.assertTrue(all(a[1] <= b[0] + 0.01 for a, b in zip(q, q[1:])), q)
        self.assertEqual(len(cutting.spoken(p, {"size": "320x192", "clips": [c(0.5, 2), c(0.5, 2)]})), 2)   # shown twice is said twice
        for back in (1.55, 1.64, 1.68, 1.7, 1.74, 1.9):
            q = cutting.spoken(p, {"size": "320x192", "clips": [c(0.5, 1.2, late=0.5), {"card": "#000000", "seconds": 0.5}, c(back, 2.5)]}); self.assertEqual(" ".join(x[2] for x in q), "one two three four five six", back)
        self.assertEqual(len(cutting.spoken(p, {"size": "320x192", "clips": [c(0.5, 2), {"card": "#000000", "seconds": 0.5}, c(0.5, 2)]})), 2)
        q = cutting.spoken(p, {"size": "320x192", "clips": [c(0.5, 1.2, into="dissolve"), c(1.5, 2.5)]}); self.assertEqual(" ".join(x[2] for x in q), "one two three four five six")

    def test_overlays_go_with_the_beat(self):
        self.clicks("m2.flac", 100, 12); p = self.h / "proj2"; p.mkdir(exist_ok=True); from PIL import Image; Image.new("RGB", (80, 40), "blue").save(p / "l.png")
        for f in ("red.mp4", "green.mp4"): (p / f).write_bytes((self.h / f).read_bytes())
        (p / "m2.flac").write_bytes((self.h / "m2.flac").read_bytes()); e = self.edit({**self.RED, "to": 2.4}, self.GREEN, {"card": "#000000", "seconds": 2}, sounds=[{"file": "m2.flac", "at": 0}]); at, end = cutting.starts(e); e["overlays"] = [{"file": "l.png", "at": 0, "to": end, "box": [0, 0, 0.2]}, {"file": "l.png", "at": round(at[1], 3), "to": round(at[1] + 0.5, 3), "box": [0, 0, 0.2]}]; (p / "edit.json").write_text(json.dumps(e))
        with mock.patch.object(beats, "PROJECTS", self.h): beats.snap("proj2", "edit")
        n = json.loads((p / "edit.json").read_text()); at2, end2 = cutting.starts(n); self.assertNotAlmostEqual(end, end2, places=2); a, b = n["overlays"]; self.assertAlmostEqual(a["to"], end2, places=2); self.assertAlmostEqual(b["at"], at2[1], places=2); self.assertAlmostEqual(b["to"] - b["at"], 0.5, places=2)
        long_ = end + 0.02; ff("-f", "lavfi", "-i", f"color=white:s=80x40:r=24:d={long_}", p / "c.mp4"); e["overlays"] = [{"file": "c.mp4", "at": 0, "to": end, "box": [0, 0, 0.2]}]; (p / "edit.json").write_text(json.dumps(e))
        with mock.patch.object(beats, "PROJECTS", self.h): t = beats.snap("proj2", "edit")
        n = json.loads((p / "edit.json").read_text()); self.assertEqual("LOOK c.mp4" in t, n["overlays"][0]["to"] < cutting.starts(n)[1] - 0.02)
        ff("-f", "lavfi", "-i", "color=white:s=720x576:r=24:d=1", "-vf", "setsar=64/45", p / "tv.mp4"); e = {"size": "640x360", "clips": [{"card": "#000000", "seconds": 1}], "silent": True, "overlays": [{"file": "tv.mp4", "at": 0, "to": 1, "box": [0, 0, 0.5], "how": "none"}, {"file": 5, "at": 0, "to": 1, "box": [0, 0, 0.5]}]}
        self.assertTrue(any("no such file" in x for x in cutting.faults(p, e))); e["overlays"].pop(); self.assertEqual(cutting.faults(p, e), []); (self.h / "tv.mp4").write_bytes((p / "tv.mp4").read_bytes()); out = self.make(e); v = subprocess.run(["ffmpeg", "-v", "error", "-ss", "0.5", "-i", str(out), "-frames:v", "1", "-vf", "format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout; self.assertAlmostEqual(sum(v[y * 640 + 100] > 128 for y in range(360)), 180, delta=3)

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

    def test_unheard_words_stay_near_the_heard_ones(self):
        w = words.align("a b c d e", [[24, 25, "c"], [26, 27, "d"]], 0, 60); self.assertGreater(w[0][0], 22); self.assertLess(w[4][1], 29); self.assertLess(words.known("one two three four", [[0, 1, "zzz"]]), 0.3); self.assertGreater(words.known("one two three", [[0, 1, "one"], [1, 2, "tvo"], [2, 3, "three"]]), 0.7)

    def test_a_lyric_video(self):
        import lib
        with tempfile.TemporaryDirectory() as t:
            old, lib.PROJECTS = lib.PROJECTS, Path(t); h = Path(t) / "p"; h.mkdir(); (h / "project.json").write_text("{}"); f = h / "s.flac"; media.ff("-f", "lavfi", "-i", "sine=d=20", f)
            try:
                for n in "abc": media.ff("-f", "lavfi", "-i", "color=red:s=320x180", "-frames:v", 1, "-update", 1, h / f"{n}.png")
                said = "one two three four five six"; Path(str(f) + ".words.json").write_text(json.dumps({"size": f.stat().st_size, "text": "one two\u200b three four\u200b five six\u200b", "words": [[3 + 2.5 * i, 4 + 2.5 * i, w + "\u200b" * (i % 2)] for i, w in enumerate(said.split())]}))
                go = lambda *a, **k: words.lyrics("p", str(f), "[Verse]\none two\n[Chorus]\nthree four\nfive six", *a, **k); x, sec, _ = go([str(h / f"{n}.png") for n in "abc"], title="Song"); e = json.loads(x.read_text("utf-8"))
                self.assertEqual(cutting.faults(h, e), []); at, end = cutting.starts(e); self.assertEqual(end, 20); self.assertEqual([round(a, 1) for a in at], [0, 7.8, 12.8]); self.assertEqual(words.clean(e["sounds"][0]["text"]), said); self.assertEqual([" ".join(words.clean(w[2]) for w in g) for g in words.groups(words.times(f, e["sounds"][0]["text"]), 8, 60)], ["one two", "three four", "five six"]); self.assertEqual(e["titles"][0]["to"], 2.7)
                self.assertRaisesRegex(No, "exists", go); x.unlink(); go(); self.assertEqual(cutting.faults(h, json.loads(x.read_text("utf-8"))), []); x.unlink(); self.assertRaisesRegex(No, "no words", words.lyrics, "p", str(f), "[Verse]")
            finally: lib.PROJECTS = old

    def test_captions_break_where_the_sense_does(self):
        say = "When my father died, he left me this shop and one promise. I never opened the letter, because I already knew what it would say, and I was afraid."
        ps = words.phrases(words.spread(say, 2, 12)); self.assertEqual(" ".join(t.replace("\n", " ") for _, _, t in ps), say); self.assertEqual((ps[0][0], ps[-1][1]), (2, 12))
        for a, b, t in ps: self.assertLessEqual(len(t.split("\n")), 2); self.assertTrue(all(len(x) <= 42 for x in t.split("\n")), t); self.assertLess(a, b)
        self.assertTrue(ps[0][2].replace("\n", " ").endswith("promise."), ps)
        ja = words.phrases([[0, 6, "\u3042" * 50]]); self.assertEqual("".join(t.replace("\n", "").replace(" ", "") for _, _, t in ja), "\u3042" * 50); self.assertTrue(all(len(x) <= 16 for _, _, t in ja for x in t.split("\n")), ja)
        song = words.phrases([[1, 2, "one"], [2, 3, "two\u200b"], [9, 10, "three\u200b"]]); self.assertEqual(song, [(1, 3, "one two"), (9, 10, "three")]); self.assertEqual(words.phrases([[0, 1, "x" * 60]])[0][2], "x" * 42 + "\n" + "x" * 18)
        import film
        r = film.rows([(0, 1, "ok", None), (1.1, 1.3, "no", None), (1.5, 9, say, None)], 9.5); self.assertTrue(all(x[1] <= y[0] and x[1] > x[0] for x, y in zip(r, r[1:])), r); self.assertLessEqual(r[-1][1], 9.5)

    def test_a_picture_on_top_of_the_film(self):
        from PIL import Image
        Image.new("RGBA", (100, 50), (0, 0, 255, 255)).save(self.h / "logo.png"); o = {"file": "logo.png", "at": 1, "to": 2, "box": [0.7, 0.1, 0.2], "how": "none"}
        v = pictures(self.make(self.edit({**self.RED, "to": 2.5}, overlays=[o]))); self.assertEqual(len(v), 48); p = lambda f, x, y: v[f][round(y * 18), round(x * 32)]
        self.assertGreater(p(36, .8, .17)[2], 200); self.assertLess(p(36, .5, .5)[2], 60); self.assertLess(p(12, .8, .17)[2], 60);
        v = pictures(self.make(self.edit(self.RED, overlays=[{"file": "green.mp4", "at": 0, "to": 2, "from": 0.5, "box": [0.5, 0, 0.5], "h": 1, "how": "none"}, {**o, "at": 0, "clear": 0.5, "box": [0.1, 0.6, 0.2]}]))); self.assertTrue(p(20, .75, .9)[1] > 90 > p(20, .75, .9)[0] and p(20, .3, .2)[0] > 200); self.assertTrue(90 < p(20, .2, .7)[2] < 170)
        v = pictures(self.make(self.edit(self.RED, overlays=[{**o, "at": 0, "box": [0.25, 0, 0.5], "h": 1, "round": 0.5}])), 320, 180); self.assertGreater(v[24][90, 160][2], 200); self.assertLess(v[24][3, 84][2], 60)
        bad = lambda **k: " ".join(cutting.faults(self.h, self.edit(self.RED, overlays=[{**o, **k}]))); self.assertEqual(bad(), ""); self.assertIn("edge", bad(box=[0.9, 0, 0.2])); self.assertIn("inside the film", bad(to=9)); self.assertIn("no such file", bad(file="x.png")); self.assertIn("too short", bad(file="green.mp4", **{"from": 2.5})); self.assertIn("unknown word", bad(size=3)); self.assertIn("box is", bad(box=3)); self.assertIn("no picture", bad(file="talk.flac"))

    def test_two_at_once_and_signs(self):
        import film
        go = lambda *p, end=20: film.rows([(*x, None) for x in p], end)
        self.assertEqual(go((1, 3, "Go away!"), (1, 3.5, "Never.")), [(1, 3.5, "- Go away!\n- Never.")]); r = go((1, 2, "one"), (1.1, 2.2, "two"), (1.15, 3, "three")); self.assertTrue(len(r) == 3 and all(b - a > 0.4 for a, b, _ in r) and all(x[1] <= y[0] + 1e-6 for x, y in zip(r, r[1:])), r)
        r = go((1, 2, "Yes."), (1.4, 2.4, "No.")); self.assertEqual(len(r), 1); r = go((1, 9, "a long speech that goes on"), (6, 7, "What?")); self.assertEqual([x[2] for x in r], ["a long speech that goes on", "What?"]); self.assertLessEqual(r[0][1], 6)
        t = words.sheet(1280, 720, [(1, 1.5, "Yes.", None), (1.4, 2.4, "No.", None)]); self.assertIn("0:00:01.00,0:00:01.50", t)
        self.assertIn("0:00:01.00,0:00:05.00", words.sheet(1280, 720, [(1, 5, "one", None), (1.2, 3, "two", None)])); self.assertIn("one\\N- two", words.sheet(1280, 720, [(1, 5, "- one\n- two", None)]))
        r = go((1, 5, "a long line that takes a while to be read by anybody at all"), (1.2, 5, "Stop!"), (1.3, 5, "and one more long line that wants its time on the screen too")); self.assertGreater(min(b - a for a, b, _ in r), 0.4)
        ls = lambda s: [y for x in words.phrases(words.spread(s, 0, 9)) for y in x[2].split("\n")]; wide = lambda y: sum(1 if ord(c) > 0x2e7f else 0.5 for c in y); one = "\u3042" * 16 + "\u3002"
        self.assertTrue(all(y[0] not in "\u3001\u3002\u300d" for s in (one, one * 3) for y in ls(s)), ls(one)); mix = "Sarah \u6628\u65e5\u306e\u591c\u3001" + "\u3042" * 40 + " internationalization \u3067\u3059\u3002"
        self.assertTrue(all(wide(y) <= 16 for y in ls(mix)) and any("internationalization" in y for y in ls(mix)), ls(mix)); self.assertEqual("".join(ls(mix)).replace(" ", ""), mix.replace(" ", ""))
        self.assertTrue(any("Sarah Smith" in y for y in ls("Sarah Smith \u6628\u65e5\u306e\u591c\u3001\u4f1a\u3044\u307e\u3057\u305f"))); self.assertEqual(cutting.faults(self.h, self.edit({"card": "#000000", "seconds": 185})), []); self.assertTrue(cutting.faults(self.h, self.edit({"card": "#000000"})))

    def test_the_last_sung_line_leaves(self):
        s = words.sheet(1280, 720, [(0, 30, "la la", [[17, 17.5, "la"], [17.5, 18, "la"]])], captions="sing"); self.assertIn("0:00:17.00,0:00:19.00", s)

    def test_three_tracks_give_the_film(self):
        e = self.edit(self.RED, {**self.GREEN, "db": -12}, open=0.3, close=0.5, sounds=[{"file": "talk.flac", "at": 1, "text": "hello"}, {"file": "music.flac", "at": 0, "duck": -10, "db": -8}, {"file": "music.flac", "at": 2, "seconds": 1, "part": "effects"}])
        self.assertEqual(cutting.faults(self.h, e), []); said = cutting.spoken(self.h, e); film = self.make(e, said); inp, g, what = cutting.tracks(self.h, e, said); self.assertEqual({k: len(v) for k, v in what.items()}, {"voice": 1, "music": 1, "effects": 3})
        media.ff(*inp, "-filter_complex", g, *(y for k in cutting.PARTS for y in ("-map", f"[{k}]", "-c:a", "pcm_f32le", self.h / f"{k}.wav")))
        pcm = lambda f: np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-f", "f32le", "-"], capture_output=True).stdout, np.float32); a, parts = pcm(film), [pcm(self.h / f"{k}.wav") for k in cutting.PARTS]
        self.assertTrue(all(len(x) == len(a) for x in parts)); self.assertLess(np.abs(sum(parts) - a).max(), 1e-3); self.assertTrue(all(np.abs(x).max() > 0.01 for x in parts))
        e["sounds"][0]["part"] = "speech"; self.assertIn("part", " ".join(cutting.faults(self.h, e)))

    def test_repairs(self):
        self.assertEqual(media.shape(1856, 1056, 2.0), (1856, 1056)); self.assertEqual(media.shape(1344, 768, 2.0), (1856, 1056)); self.assertEqual(media.shape(16, 9, 4.0), (2656, 1504))
        import render
        self.assertIn("inpaint", render.MAKES)
        r = subprocess.run([sys.executable, "-X", "utf8", str(KIT / "hear.py")], capture_output=True, text=True, encoding="utf-8"); self.assertEqual(r.returncode, 2); self.assertIn("Usage", r.stdout)


if __name__ == "__main__":
    unittest.main()
