"""Each operation has one owner, each message a line it may go along. No GPU. Run: python -X utf8 test_owner.py"""
import json, os, sys, tempfile, unittest
from pathlib import Path
from unittest import mock

K = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(K))
import grade, lib, mail, owner, place, ready, studio   # noqa: E402


class T(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        r = Path(self.t.name).resolve()
        self.h = r / "projects" / "sea"
        for d in ("panels", "takes", "shots", "out", "sound"): (self.h / d).mkdir(parents=True)
        (self.h / "project.json").write_text('{"name": "sea", "kind": "short"}')
        for p in [mock.patch.object(m, "PROJECTS", r / "projects") for m in (lib, owner, grade, place, ready, studio, mail)] + [mock.patch.object(m, "LIB", r / "library") for m in (lib, owner, grade, ready)] + [mock.patch.object(mail, k, r / v) for k, v in (("STATE", "state"), ("BOX", "state/mail.jsonl"), ("SEEN", "state/seen.json"))] + [mock.patch.dict(os.environ, MEDIA_OWNERS="1", CLAUDECODE="1")]:
            p.start(); self.addCleanup(p.stop)
        os.environ.pop("MEDIA_JOB", None)

    def tearDown(self): self.t.cleanup()
    def no(self, why, f, *a, **k): self.assertRaisesRegex(Exception, why, f, *a, **k)
    def run_(self, line): a = line.replace("H/", f"{self.h.as_posix()}/").split(); return owner.enter(a[0], a[1:])

    def test_every_operation_has_an_owner_and_every_step_reaches_the_next(self):
        self.assertEqual(owner.gaps(), [])
        self.assertEqual([k for k in owner.FIXED if k in owner.FREE or k in owner.SHARED] + [k for k in owner.FREE if k in owner.SHARED], [])
        n = sum(len(s.split()) for x in owner.CRAFT.values() for s in x.values()); self.assertEqual(n, len(owner.FIXED))   # nothing twice

    def test_only_the_owner_makes(self):
        self.assertEqual(self.run_("media.py --as fxy video denoise H/takes/a.mp4")[:2], ["video", "denoise"])
        self.no("work of fxy, not of camy", self.run_, "media.py --as camy video denoise H/takes/a.mp4"); self.no("say who runs it", self.run_, "media.py video denoise H/takes/a.mp4")
        self.no("Start fxy", self.run_, "media.py --as bossy video denoise H/takes/a.mp4"); self.no("--as is one of", self.run_, "media.py --as nobody image crop x.png")
        self.run_("media.py image quality H/panels/a.png"); self.run_(f"media.py video denoise {self.t.name}/loose.mp4")   # looking, and a loose file, are free
        self.run_("media.py --as tuney audio fade H/sound/a.flac --goes sea/music/theme"); self.no("work of tuney", self.run_, "media.py --as soundy audio fade H/sound/a.flac --goes sea/music/theme")   # the thing decides
        self.no("its page file", self.run_, "media.py --as panely image make --text x --out H/panels/001-p1-v9.png"); self.run_("media.py --as fxy image inpaint H/panels/a.png --out H/panels/a2.png")
        self.no("its page file", self.run_, "media.py --as panely image make --text x --out=H/panels/001-p1-v9.png"); self.no("its shot file", self.run_, "media.py --as camy video long H/takes/a.mp4 --out H/takes/b.mp4"); self.no("its page file", self.run_, "media.py --as panely image edit H/panels/001-p1-v1.png --goes again"); self.no("work of picky", self.run_, "grade.py --as bossy give sea order:1 x --by picky --owner-said x"); self.no("work of scripty", self.run_, "series.py --as camy new tide"); self.run_("media.py --as fxy image crop H/panels/a.png")   # a try without a place
        self.no("work of cutty", self.run_, "film.py --as camy cut --name x sea"); self.run_("lib.py --as bossy approve character/x --owner-said yes"); self.no("work of bossy", self.run_, "lib.py --as arty approve character/x --owner-said yes")
        self.no("its shot file", self.run_, "media.py --as camy video make --text x --out H/takes/s01-v9.mp4")
        with mock.patch.dict(os.environ, MEDIA_JOB="3"): self.run_("media.py video denoise H/takes/a.mp4")   # asked when it was queued

    def test_nothing_runs_before_what_it_needs(self):
        (self.h / "project.json").write_text('{"name": "sea", "kind": "film", "form": "short-film", "assets": {}, "skipped": {}}')
        mix = "media.py --as soundy audio mix H/sound/a.flac H/sound/b.flac --goes sea/mix/all"
        self.no(r"must be there first.*cutty, bossy.*notes/lock", self.run_, mix); self.no("no script.md", self.run_, "media.py --as soundy sfx make --text x --goes sea/effect/door")
        self.run_("media.py --as soundy audio mix H/sound/a.flac H/sound/b.flac"); self.run_("media.py image quality H/panels/a.png")   # a try, and looking, need nothing
        (self.h / "project.json").write_text(json.dumps({"name": "sea", "kind": "film", "form": "short-film", "assets": {}, "skipped": {s: {"why": "w", "by": "bossy"} for s in ("lock", "dialogue", "music")}})); self.run_(mix)   # left out with a reason
        with mock.patch.object(place, "done", lambda *a: (True, "")):   # all steps done, but no sheet of the whole work's look
            shot = ["media.py", "image", "make", "--goes", "sea/still/s01"]; self.assertIn("lib.py new style", ready.lacks(shot, self.h, "still")[0]); (self.h / "project.json").write_text('{"name": "sea", "kind": "film", "form": "short-film", "assets": {"style/night": 1, "character/mira": 1}}')
            self.assertIn("style/night is the look", ready.lacks(shot, self.h, "still")[0]); fs = [lib.LIB / k / "v001" / "main.png" for k in ("styles/night", "characters/mira")]   # pinned, but not in the order: the model would invent them
            for f in fs: f.parent.mkdir(parents=True); f.write_bytes(f.as_posix().encode())
            told = [*shot, "--text", "Mira at the door"]; self.assertEqual(len(ready.lacks(told, self.h, "still")), 2); self.assertEqual(ready.lacks([*shot, *map(str, fs), "--text", "Mira at the door"], self.h, "still"), [])
        (self.h / "design").mkdir(); (self.h / "design/tie-v1.png").write_bytes(b"tie"); one = ["media.py", "image", "tiles", str(self.h / "design/tie-v1.png")]
        self.assertIn("nobody approved", ready.lacks(one, self.h, "plate")[-1]); v = lib.LIB / "props/tie/v001"; v.mkdir(parents=True); (v / "main.png").write_bytes(b"tie")
        (self.h / "project.json").write_text('{"name": "sea", "assets": {"prop/tie": 1}}'); self.assertEqual(ready.lacks(one, self.h, "plate"), [])

    def test_the_hook_knows_who_calls(self):
        line = lambda r: f"python -X utf8 D:/k/media.py --as {r} video denoise {self.h.as_posix()}/takes/a.mp4"
        self.assertEqual(owner.held(line("fxy"), "fxy"), ""); self.assertIn("not fxy", owner.held(line("fxy"), "camy")); self.assertIn("work of fxy", owner.held(line("camy"), "camy"))
        self.assertIn("work of fxy", owner.held("python D:/k/render.py add --as camy -- media.py video denoise " + f"{self.h.as_posix()}/takes/a.mp4", "camy"))
        self.assertIn("--from names yourself", owner.held('python D:/k/mail.py send bossy "all fine" --from picky', "camy")); self.assertEqual(owner.held('python D:/k/mail.py send bossy "s01 done" --from camy-2', "camy"), "")

    def test_who_writes_to_whom(self):
        ok = lambda to, me, kind="handoff": mail.send(to, "x", me, "sea", kind); no = lambda why, to, me, kind="handoff": self.no(why, mail.send, to, "x", me, "sea", kind)
        ok("fxy", "camy", "order"); ok("cutty", "fxy"); ok("tuney", "camy", "order"); no("gives orders: through camy", "fxy", "cutty", "order")   # one directs; files go from hand to hand
        no("ONE list, through camy", "fxy", "picky", "note"); ok("camy", "picky", "note"); no("reaches picky through camy", "picky", "fxy", "done"); ok("picky", "camy"); no("before both have judged", "matchy", "picky", "question")
        no("nothing to hand", "echoy", "inky"); ok("rechy", "inky", "question"); no("goes to bossy", "fxy", "inky", "blocked"); no("only bossy", "crew", "camy"); ok("crew", "bossy"); ok("bossy", "inky", "blocked")
        for kind, d in (("anime", "toony"), ("manga", "panely"), ("song", "tuney"), ("radio-play", "echoy"), ("edit", "cutty"), ("campaign", "bossy")): self.assertEqual(owner.directs({"kind": kind}), d)
        (self.h / "project.json").write_text('{"name": "sea", "kind": "manga"}'); ok("inky", "panely", "order"); no("through panely", "inky", "camy", "order"); self.assertIn("You direct", owner.talks("panely", self.h)); self.assertIn("Orders come from panely", owner.talks("inky", self.h))

    def test_a_question_waits_for_its_answer(self):
        n = mail.send("arty", "which tie?", "fxy-2", "sea", "question"); self.assertEqual([r["n"] for r in mail.waiting()], [n]); self.assertIn(f"question {n} from", mail.text(mail.unread("arty")))
        self.no("only arty or bossy", mail.answer, n, "blue", "camy"); mail.answer(n, "the striped one", "arty"); self.assertEqual(mail.waiting(), []); self.assertIn(f"answer to your {n}", mail.text(mail.unread("fxy")))


if __name__ == "__main__":
    unittest.main()
