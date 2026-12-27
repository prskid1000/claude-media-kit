"""Mouths, eyes and loops from drawn pictures. No GPU. Run: python -X utf8 test_anime.py"""
import os, subprocess, sys, tempfile, unittest
os.environ["MEDIA_PORT"] = "1"
from pathlib import Path

KIT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KIT))
import numpy as np   # noqa: E402
from PIL import Image, ImageDraw   # noqa: E402
import anime   # noqa: E402
from lib import No   # noqa: E402


class T(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory(ignore_cleanup_errors=True); self.d = Path(self.t.name)
        for n, box, c in (("face", None, None), ("open", (140, 120, 180, 150), 0), ("half", (140, 130, 180, 140), 60), ("shut", (100, 50, 220, 60), 0), ("other", (0, 0, 320, 100), 0)):
            i = Image.new("RGB", (320, 180), (200, 180, 160))
            if box: ImageDraw.Draw(i).rectangle(box, fill=(c, c, c))
            i.save(self.d / f"{n}.png")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "aevalsrc='0.4*sin(2*PI*200*t)*(lt(t,1)+gt(t,2))':s=48000:d=4", str(self.d / "v.flac")], check=True)

    def tearDown(self): self.t.cleanup()

    def frames(self, f):
        r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True).stdout; return np.frombuffer(r, np.uint8).reshape(-1, 180, 320).astype(int)

    def test_mouth_follows_the_voice_and_the_rest_stands_still(self):
        P = lambda n: str(self.d / f"{n}.png"); v = self.frames(anime.talk(P("face"), P("open"), P("half"), P("shut"), str(self.d / "v.flac"), 0.5, 0, str(self.d / "t")))
        self.assertEqual(len(v), round(4.9 * 24)); mouth = v[:, 135, 160] < 100
        self.assertFalse(mouth[:11].any()); self.assertGreater(mouth[14:34].mean(), 0.9); self.assertFalse(mouth[38:59].any()); self.assertGreater(mouth[64:105].mean(), 0.9); self.assertFalse(mouth[-6:].any())
        eyes = v[:, 55, 120] < 100; self.assertTrue(0 <= eyes.sum() <= 9); self.assertLess(np.abs(v[:, 170:, :] - v[0, 170:, :]).max(), 6)

    def test_a_patch_with_another_skin_tone_does_not_flicker(self):
        a = np.asarray(Image.open(self.d / "face.png")).copy(); a[100:170, 100:220] += 14; a[122:150, 142:180] = 0; Image.fromarray(a).save(self.d / "toned.png")
        o = np.asarray(Image.open(anime.settle(self.d / "face.png", [str(self.d / "toned.png")], self.d)[0])).astype(int)
        self.assertLess(np.abs(o[100:118, 100:220] - (200, 180, 160)).max(), 2); self.assertLess(np.abs(o[118:121, 150:170] - (200, 180, 160)).max(), 4); self.assertLess(o[130:140, 150:170].max(), 3)
        self.assertEqual(anime.settle(self.d / "face.png", [None], self.d), [None])

    def test_mixed_kinds_of_pictures(self):
        P = lambda n: str(self.d / n); Image.open(P("face.png")).save(P("face.jpg"), quality=95); v = self.frames(anime.talk(P("face.jpg"), P("open.png"), None, None, str(self.d / "v.flac"), 0.5, 0, str(self.d / "j")))
        self.assertGreater((v[14:34, 135, 160] < 100).mean(), 0.9); Image.open(P("open.png")).convert("RGBA").save(P("o4.png")); Image.open(P("half.png")).convert("L").save(P("h1.png"))
        m = self.frames(anime.film([P("face.jpg")] * 4 + [P("o4.png")] * 4 + [P("h1.png")] * 4, str(self.d / "k")))[:, 135, 160]; self.assertEqual(len(m), 12); self.assertTrue(m[1] > 150 and m[5] < 30 and 40 < m[9] < 90, m)
        for n, under in (("face", 255), ("open", 0)):   # clear backgrounds with something else hidden below
            a = np.asarray(Image.open(P(f"{n}.png")).convert("RGBA")).copy(); a[:40] = (under, under, under, 0); Image.fromarray(a).save(P(f"{n}c.png"))
        v = self.frames(anime.talk(P("facec.png"), P("openc.png"), None, None, str(self.d / "v.flac"), 0.5, 0, str(self.d / "c4"))); self.assertGreater(v[:, 10, 160].min(), 240); self.assertRaisesRegex(No, "no picture", anime.flat, str(self.d / "v.flac"))
        self.assertRaisesRegex(No, "whole picture", anime.film, [], str(self.d / "n"))

    def test_refusals(self):
        P = lambda n: str(self.d / f"{n}.png"); T = lambda *a, **k: anime.talk(*a, str(self.d / "v.flac"), 0.5, k.get("sec", 0), str(self.d / "t"))
        self.assertRaisesRegex(No, "differs", T, P("face"), P("other"), None, None); self.assertRaisesRegex(No, "same as", T, P("face"), P("face"), None, None); self.assertRaisesRegex(No, "after the clip", T, P("face"), P("open"), None, None, sec=2)
        Image.new("RGB", (300, 180)).save(self.d / "s.png"); self.assertRaisesRegex(No, "sizes", T, P("face"), P("s"), None, None)

    def test_loops_and_blinks(self):
        r = subprocess.run([sys.executable, "-X", "utf8", str(KIT / "anime.py"), "cycle", *(str(self.d / f"{n}.png") for n in ("face", "half", "open")), "--back", "--hold", "4", "--seconds", "2", "--out", str(self.d / "c")], capture_output=True, text=True, encoding="utf-8"); self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        m = self.frames(self.d / "c.mp4")[:, 135, 160]; self.assertEqual(len(m), 48); self.assertTrue(m[1] > 150 and 40 < m[5] < 90 and m[9] < 30 and 40 < m[13] < 90 and m[17] > 150, m[:20])
        b = anime.blinks(24 * 30, 5); self.assertTrue(18 <= len(b) <= 45); self.assertGreater(min(b), 12)


if __name__ == "__main__":
    unittest.main()
