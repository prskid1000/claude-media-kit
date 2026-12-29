"""Reports against the disk and the records. No GPU, no network. Run: python -X utf8 test_claims.py"""
import json, os, time, unittest
import kit
import claims, render   # noqa: E402
from lib import No, save   # noqa: E402

P = kit.R / "projects" / "Sea"


class T(unittest.TestCase):
    def setUp(self):
        kit.empty(); (P / "takes").mkdir(parents=True)
        save(P / "project.json", {"name": "sea", "faults": [{"n": 1, "text": "x", "fixed": True}, {"n": 2, "text": "y", "fixed": False}]}); save(P / "shots/s03.json", {"id": "s03", "passed": {"takes/s03-v1.mp4": "picky"}})
        for n in ("s01-v1", "s02-v1", "s03-v1"): (P / f"takes/{n}.mp4").write_bytes(b"1234")
        (kit.S / "jobs.jsonl").write_text("".join(json.dumps({"id": i, "made": [str(P / f"takes/{n}.mp4")]}) + "\n" for i, n in (("a", "s01-v1"), ("b", "s02-v1"))))
        (kit.S / "verdicts.jsonl").write_text('{"job": "a", "pass": false}\n'); (kit.S / "owner.jsonl").write_text('{"text": "the rain must stay soft"}\n')
        for i, s in ((4, "done"), (5, "failed")): render.put({"id": i, "state": s})

    def ask(self, t, **k):
        return "\n".join(f"{a} {b}" for a, b in claims.check("sea", t, **k)[0])

    def test_files(self):
        t = self.ask("I made takes/s01-v1.mp4 and s02-v1. Also `takes/s09-v1.mp4`. takes/s08-v1.mp4 is not made yet.")
        self.assertIn("TRUE takes/s01-v1.mp4: there", t); self.assertIn("TRUE s02-v1: there", t); self.assertIn("FALSE takes/s09-v1.mp4: there is no such file", t); self.assertNotIn("s08", t)
        (P / "takes/s02-v1.mp4").write_bytes(b""); self.assertIn("FALSE s02-v1: the file is empty", self.ask("s02-v1 is done")); (P / "shots/s04.json").write_text("{"); self.assertIn("damaged", self.ask("Wrote shots/s04.json"))
        os.utime(P / "takes/s01-v1.mp4", (time.time() - 9 * 3600,) * 2); self.assertIn("OPEN s01-v1: written", self.ask("Made s01-v1", since=2))
        (kit.R / "projects/Sea/my notes.md").write_text("x"); self.assertIn("TRUE", self.ask(f'Notes are in "{P.as_posix()}/my notes.md"'))

    def test_who_passed_it(self):
        t = self.ask("s01-v1 passed. s02-v1 passed. s03-v1 passed.")
        self.assertIn("FALSE s01-v1 passed: the last judge refused it", t); self.assertIn("OPEN s02-v1 passed: nobody", t); self.assertIn("TRUE s03-v1 passed", t); self.assertNotIn("passed:", self.ask("s01-v1 is not passed"))

    def test_jobs_faults_and_the_owner(self):
        t = self.ask('Jobs 4 and 5 are done. Job 77 finished. Fault 1 is fixed. Fault 2 is fixed. The owner said "rain must stay soft". The owner said "use the blue one".')
        for x in ("TRUE job 4 is done", "FALSE job 5 is failed", "FALSE job 77 is nowhere", "TRUE fault 1", "FALSE fault 2 is still open", 'TRUE the owner said "rain', 'OPEN the owner said "use'): self.assertIn(x, t)

    def test_words_without_proof_and_the_command(self):
        self.assertEqual(claims.check("sea", "Everything was tested. The cut works at 0:12.")[1], ["Everything was tested."]); self.assertRaises(No, claims.check, "land", "x")
        self.assertIn("FALSE", kit.go(self, "claims.py", "sea", "Job 5 is done", code=1)); self.assertIn("nothing in it", kit.go(self, "claims.py", "sea", "hello")); kit.go(self, "claims.py", code=2)


if __name__ == "__main__":
    unittest.main()
