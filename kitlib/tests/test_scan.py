import json, os, subprocess, sys, tempfile, unittest
from pathlib import Path
from unittest import mock

K = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(K))
import scan  # noqa: E402


class T(unittest.TestCase):
    def test_a_film_as_a_table(self):
        with tempfile.TemporaryDirectory() as t, mock.patch.object(scan.care, "WORK", Path(t)):
            f = Path(t, "ek film.mp4"); g = "color=red:s=320x180:r=24:d=2[a];testsrc2=s=320x180:r=24:d=1[b];color=blue:s=320x180:r=24:d=3[c];[a][b][c]concat=n=3:v=1:a=0"
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-filter_complex", g, "-f", "lavfi", "-i", "sine=d=6", "-map", "0:a", "-c:v", "libx264", "-pix_fmt", "yuv420p", str(f)], check=True)
            with mock.patch.object(scan.media, "hear", return_value={"words": [[0.2, 0.6, "Namaste"], [0.7, 1.0, "Mira."], [3.4, 3.9, "Chalo"]]}) as h:
                d, x = scan.make(f); scan.make(f); self.assertEqual(h.call_count, 1)
            self.assertEqual([round(s["from"]) for s in x["shots"]], [0, 2, 3]); self.assertEqual([s["words"] for s in x["shots"]], ["Namaste Mira.", "", "Chalo"])
            self.assertIn("3 shots", scan.read(f)[0]); self.assertEqual(len(scan.read(f, "0:02.5-0:05")), 2); self.assertEqual(scan.find(f, "namaste, mira"), ["0:00.0  Namaste Mira."]); self.assertEqual(scan.find(f, "nahin"), [])
            o, gone = scan.sheet(f, "0-6"); self.assertTrue(o.is_file()); self.assertEqual(gone, [])
            for p in ("5-2", "x", "1:00-2:00"): self.assertRaises(scan.No, scan.sheet, f, p)
            no = lambda why, fn, *a: self.assertRaisesRegex(scan.No, why, fn, *a)
            no("no film", scan.make, Path(t, "x.mp4")); no("the end lies before", scan.span, "5-2"); s = Path(t, "s.wav"); subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "sine=d=1", str(s)], check=True); no("no picture in it", scan.make, s); no("not scanned", scan.read, s)
            with mock.patch.object(scan.subprocess, "run", return_value=mock.Mock(returncode=1, stderr="gone", stdout="")): no("not fetched: gone", scan.get, "https://x.y/z", "learn the light here", "study only")
            self.assertRaises(scan.No, scan.get, "https://x.y/z", "learn", "study only"); self.assertRaises(scan.No, scan.get, "--exec", "learn the light here", "study only")
        self.assertEqual(scan.span("1:02:03-1:02:04"), (3723.0, 3724.0))


if __name__ == "__main__":
    unittest.main()
