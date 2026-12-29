"""The queue after a failed job: once more by itself, or held at a wall. A real worker runs small stand-in jobs; no GPU, no network. Run: python -X utf8 test_queue.py"""
import os, unittest
import kit
os.environ["MEDIA_BATTERY"] = "90 1"
import care, mail, render   # noqa: E402

render.HERE, render.PAUSE = kit.R / "fake", 0
care.free = lambda: 500
render.HERE.mkdir()
(render.HERE / "media.py").write_text("""import pathlib, sys
kind, words, mark = sys.argv[1], sys.argv[3], pathlib.Path(sys.argv[4])
if words == "good" or mark.exists():
    print("fine"); sys.exit(0)
if words.startswith("once "):
    mark.touch()
print(words.removeprefix("once ")); sys.exit(1)
""")


class T(unittest.TestCase):
    def setUp(self):
        kit.empty()

    def run_(self, *js):
        for i, (kind, words) in enumerate(js, 1):
            render.put({"id": i, "state": "waiting", "project": "", "shot": f"s{i:02d}", "cmd": ["media.py", kind, "make", words, str(kit.R / f"mark{i}-{os.urandom(3).hex()}")], "cwd": str(kit.R), "tries": 0, "first": False, "added": "2026-12-29T10:00:00"})
        render.work()
        return [j["state"] for j in render.jobs()], " | ".join(m["text"] for m in mail.rows())

    def test_a_hiccup_runs_again_by_itself(self):
        s, m = self.run_(("image", "once FAILED: timed out"), ("image", "good"))
        self.assertEqual(s, ["done", "done"]); self.assertIn("job 1 runs again by itself", m); self.assertNotIn("job 1 failed", m); self.assertEqual(render.get(1)["tries"], 1)

    def test_only_once_and_only_for_what_passes(self):
        s, m = self.run_(("image", "FAILED: timed out"), ("video", "FAILED: stopped after 7200 s"), ("sfx", "good"))
        self.assertEqual(s, ["failed", "failed", "done"]); self.assertEqual(m.count("again by itself"), 1); self.assertIn("job 1 failed", m); self.assertNotIn("alike", m)

    def test_three_alike_hold_their_kind_and_the_rest_goes_on(self):
        bad = "FAILED: UNETLoader: file D:/models/x{}.safetensors is damaged"
        s, m = self.run_(*[("video", bad.format(i)) for i in range(5)], ("sfx", "good"))
        self.assertEqual(s, ["failed"] * 5 + ["done"]); self.assertIn("The 2 others of this kind are held", m); self.assertIn("held: jobs 1, 2, 3", render.get(5)["why"]); self.assertEqual(render.get(5)["tries"], 0)
        render.main(["retry", "failed"]); self.assertEqual([j["state"] for j in render.jobs()], ["waiting"] * 5 + ["done"])

    def test_three_kinds_alike_stop_the_queue(self):
        e = "FAILED: no space on the card's driver"
        s, m = self.run_(("image", e), ("video", e), ("sfx", e), ("song", "good"))
        self.assertEqual(s[3], "waiting"); self.assertIn("The queue stopped with 1 waiting", m); self.assertFalse(render.WORKER.exists())
        render.work(); self.assertEqual(render.get(4)["state"], "done")   # started again: the old three do not stop it a second time

    def test_refused_orders_and_a_good_job_between_are_no_wall(self):
        s, _ = self.run_(*[("video", "NO: no such asset")] * 3, ("video", "good")); self.assertEqual(s[3], "done")
        kit.empty(); s, m = self.run_(("video", "FAILED: x y"), ("video", "FAILED: x y"), ("video", "good"), ("video", "FAILED: x y"), ("video", "good")); self.assertEqual(s[4], "done"); self.assertNotIn("alike", m)


if __name__ == "__main__":
    unittest.main()
