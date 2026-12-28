import json, subprocess, sys, tempfile, unittest
from pathlib import Path
from unittest import mock

K = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(K))
import media, render, tune  # noqa: E402


class T(unittest.TestCase):
    def test_refusals(self):
        no = lambda why, fn, *a: self.assertRaisesRegex(tune.No, why, fn, *a)
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t, mock.patch.object(tune, "WORK", Path(t)), mock.patch.object(tune, "STATE", Path(t)):
            no("no job x", tune.verdict, "x", True); no("no clip", tune.control, "x.mp4"); no("no control clip", tune.answer, "x", "pass"); no("no unplanted", tune.settle, "x", True)
            c = Path(t, "a.mp4"); subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "color=gray:s=320x180:r=24:d=1", str(c)], check=True); no("needs 2 seconds", tune.control, str(c)); subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=gray:s=320x180:r=24:d=4", str(c)], check=True)
            self.assertRaises(tune.Faint, tune.control, str(c), "mirror"); no("not kept", tune.miss, __file__, "1", "two words")
            with mock.patch.object(tune.random, "random", return_value=0.1): no("no fault would be seen", tune.control, str(c))
            tune.note({"id": "k", "kind": "clean", "a": 1, "b": 2, "clip": "c", "at": ""}); no("nothing recorded", tune.answer, "k", "looks fine"); tune.answer("k", "pass"); no("answered already", tune.answer, "k", "pass")

    def test_bench_and_misses(self):
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t, mock.patch.object(tune, "WORK", Path(t)), mock.patch.object(tune, "STATE", Path(t)):
            for j in tune.fixed(): self.assertEqual(media.ready(["media.py", *j["do"]][1:]), [])
            self.assertIn("no bench", tune.benches()); rows = []
            for n, (d, sec) in enumerate((("20260101-000000", 100), ("20260102-000000", 80))):
                d = Path(t, "kit", "bench", d); d.mkdir(parents=True); f = d / "picture.png"
                subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", f"testsrc2=s=64x64{',hflip' if n else ''}", "-frames:v", "1", str(f)], check=True); rows.append({"id": str(n), "seconds": sec, "peak_mb": 9000, "made": [str(f)]})
            Path(t, "jobs.jsonl").write_text("\n".join(map(json.dumps, rows))); s = tune.benches(); self.assertIn("picture: 100 s, 9.0 GB -> 80 s, 9.0 GB, -20% time", s); self.assertIn("LOOK at both", s); self.assertIn("clip: not finished", s)
            c = Path(t, "a.mp4"); subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "color=black:s=320x180:r=24:d=5", "-f", "lavfi", "-i", "anullsrc", "-shortest", str(c)], check=True)
            self.assertEqual(tune.miss(str(c), "3", "the picture is black"), 1); self.assertRaises(tune.No, tune.miss, str(c), "x", "it is black"); self.assertIn("look.py says", tune.misses()[0])


if __name__ == "__main__":
    unittest.main()
