import io, json, os, sys, tempfile, unittest, zipfile
from pathlib import Path
from unittest import mock

K = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(K))
from PIL import Image, PngImagePlugin  # noqa: E402
import gate, place, studio, film, story, tune, conf, render  # noqa: E402


class T(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory(ignore_cleanup_errors=True); r = Path(self.t.name); self.h, self.s = r / "sea", r / "state"
        for d in (self.h / "out", self.h / "pages", self.s / "queue"): d.mkdir(parents=True)
        self.js("project.json", {"name": "sea", "kind": "manga", "assets": {}, "approved": {}, "faults": [], "gates_off": list(studio.GATES)})
        ps = [mock.patch.object(m, "PROJECTS", r) for m in (gate, studio, story, place)] + [mock.patch("engine.STATE", self.s), mock.patch.object(tune, "STATE", self.s), mock.patch.object(render, "Q", self.s / "queue"), mock.patch.object(film, "heard", lambda t: True)]
        for p in ps: p.start(); self.addCleanup(p.stop)
        for n in ("001", "002", "003"): self.js(f"pages/{n}.json", {"rows": [{"panels": [{"id": "p1", "picture": "a door"}]}]})

    def tearDown(self): self.t.cleanup()
    def js(self, f, d): (self.h / f).write_text(json.dumps(d), "utf-8")
    GOOD = ("concept +1 @p1 clear; emotion +1 @p2 her eyes; craft 0 clean; new 0 known; stays 0 maybe", "@p1 a; @p2 b; @p3 c", "the Hindi", "picky")

    def test_a_book_leaves_only_when_judged(self):
        im = [Image.new("RGB", (60, 80), c) for c in ("red", "white", "blue")]; im[0].save(self.h / "out" / "sea.pdf", save_all=True, append_images=im[1:], title="Sea (1)")
        b = io.BytesIO(); im[0].save(b, "png")
        with zipfile.ZipFile(self.h / "out" / "sea.cbz", "w") as z: z.writestr("001.png", b.getvalue()); z.writestr("ComicInfo.xml", "<ComicInfo></ComicInfo>")
        info = PngImagePlugin.PngInfo(); info.add_text("prompt", '{"1": {"class_type": "KSampler"}}'); im[1].save(self.h / "out" / "poster.png", pnginfo=info); im[2].save(self.h / "out" / "ad.jpg")
        self.assertRaisesRegex(gate.No, "nobody has judged", gate.release, "sea", ["sea.pdf"])
        self.assertRaisesRegex(gate.No, "place that proves it", gate.verdict, "sea", "sea.pdf", self.GOOD[0].replace("@p2", "@p9"), *self.GOOD[1:])
        self.assertFalse(gate.verdict("sea", "sea.pdf", self.GOOD[0].replace("emotion +1", "emotion 0"), *self.GOOD[1:])[0]); self.assertRaisesRegex(gate.No, "was refused by picky", gate.release, "sea", ["sea.pdf"])
        for f in ("sea.pdf", "sea.cbz"): self.assertTrue(gate.verdict("sea", f, *self.GOOD)[0])
        for f in ("poster.png", "ad.jpg"): self.assertTrue(gate.verdict("sea", f, "concept +1 @title a; emotion +1 @face b; craft 0 c; new 0 d; stays 0 e", "@title a; @face b; @hand c", "print", "picky")[0])
        fs = gate.release("sea", ["sea.pdf", "sea.cbz", "poster.png", "ad.jpg"]); self.assertEqual(len(fs), 4)
        for f in fs: self.assertIn(b"Made with AI", f.read_bytes(), f.name); self.assertNotIn(b"class_type", f.read_bytes())
        
        with Image.open(fs[3]) as a, Image.open(fs[2]) as b: a.load(); self.assertEqual(b.info, {"Comment": gate.NOTE})
        self.assertEqual([f.name for f in fs], ["Sea.pdf", "Sea.cbz", "Sea - Poster.png", "Sea - Ad.jpg"]); self.assertIn("release/Sea.pdf", json.loads((self.h / "release" / "list.json").read_text()))
        import subprocess   # another program must still read the book after our addition
        self.assertEqual(fs[0].read_bytes()[:(self.h / "out" / "sea.pdf").stat().st_size], (self.h / "out" / "sea.pdf").read_bytes()); from PIL import PdfParser; p = PdfParser.PdfParser(str(fs[0])); self.assertEqual((len(p.pages), p.info.Title), (3, "Sea (1)")); p.close()

    def test_every_refusal(self):
        """Each one switched off once by care.py spoil: somebody must notice."""
        no = lambda why, f, *a, **k: self.assertRaisesRegex(gate.No, why, f, *a, **k)
        im = Image.new("RGB", (9, 9)); f = self.h / "out" / "sea.pdf"; im.save(f); g, best, un, by = self.GOOD; v = lambda m=g, b=best, u=un, w=by, **k: gate.verdict("sea", "sea.pdf", m, b, u, w, **k)
        for why, a in (("nobody passes their own", {"w": "inky"}), ("write each of", {"m": g + "; concept +1 @p1 x"}), ("write each of", {"m": "beauty +1 @p1 x"}), ("say why", {"m": g.replace("0 clean", "0")}), ("nothing said about stays", {"m": g.replace("; stays 0 maybe", "")}), ("unseen", {"u": " "}), ("stands alone", {"owner": "yes"})): no(why, v, **a)
        d = json.loads((self.h / "project.json").read_text()); self.js("project.json", {**d, "rules": ["no red"]})
        no("need an answer each", v); no("write \"R1 yes", v, answers="R2 yes @p1 x"); self.assertIn("breaks the owner's rule", v(answers="R1 no @p1 the wall is red")[1]); self.assertTrue(v(answers="R1 yes @p1 the wall is blue")[0])
        self.js("project.json", {**d, "rules": ["no red", "no blood"]}); no("gave 2 rules", gate.release, "sea", ["sea.pdf"]); self.js("project.json", {**d, "faults": [{"n": 1, "text": "cup"}]}); no("1 points are open", gate.release, "sea", ["sea.pdf"]); self.js("project.json", d)
        no("no such file", gate.release, "sea", ["x.pdf"]); no("no such file", gate.release, "sea", [str(Path(__file__))]); no("same name", gate.release, "sea", ["sea.pdf", "sea.pdf"]); gate.release("sea", ["sea.pdf"]); no("there already", gate.release, "sea", ["sea.pdf"])
        self.js("out/film.mp4.cut.json", {}); (self.h / "out" / "film.mp4").write_bytes(b"1"); no("is a film", gate.release, "sea", ["film.mp4"])
        leak = b'{"class_type": 1}'; (self.h / "out" / "a.txt").write_bytes(leak); (self.h / "out" / "b.pdf").write_bytes(b"%PDF no index")
        with zipfile.ZipFile(self.h / "out" / "c.cbz", "w", zipfile.ZIP_DEFLATED) as z: z.writestr("001.png", leak * 99)
        for n in ("a.txt", "b.pdf", "c.cbz"): self.assertTrue(gate.verdict("sea", n, "concept +1 @p1 a; emotion +1 @p2 b; craft 0 c; new 0 d; stays 0 e", *self.GOOD[1:])[0])
        no("still holds our prompt", gate.release, "sea", ["a.txt"]); no("another build", gate.release, "sea", ["b.pdf"]); no("001.png in it still", gate.release, "sea", ["c.cbz"]); self.assertEqual(sorted(x.name for x in (self.h / "release").iterdir()), ["Sea.pdf", "list.json"])
        no("no step 9", gate.step, "unstep", "9", "yes take it away"); no("did <project>", gate.did, "sea", "9", "done and seen by me", "soundy"); no("no file", gate.phone, "x.mp4")
        with mock.patch("subprocess.run", side_effect=OSError): no("adb does not", gate.phone, f)
        out = lambda t, c=0: mock.Mock(stdout=t, returncode=c, stderr="full")
        with mock.patch("subprocess.run", return_value=out("List\n")): no("0 phones", gate.phone, f)
        with mock.patch("subprocess.run", side_effect=[out("List\nabc\tdevice\n"), out("", 1)]): no("not on the phone: full", gate.phone, f)
        with mock.patch("subprocess.run", side_effect=[out("List\nabc\tdevice\n"), out(""), out("")]) as r: self.assertEqual(gate.phone(f), "/sdcard/Movies/sea.pdf"); self.assertIn("application/pdf", r.call_args[0][0])
        for t in ({"comment": '{"workflow": {"1": 2}}'}, {"prompt": "x"}, {"comment": json.dumps(json.dumps({"prompt": 1}))}): self.assertTrue(gate.LEAK.search(json.dumps(t)), t)
        self.assertFalse(gate.LEAK.search(json.dumps({"comment": "Made with AI: a prompt answer, her workflow"})))   # our prompt under another name

    def test_rules_steps_and_doubts(self):
        d = json.loads((self.h / "project.json").read_text()); self.js("project.json", {**d, "rules": '["no red", "no blood"]'}); self.assertEqual(gate.rules("sea"), ["no red", "no blood"])
        gate.step("step", "listen once on the phone", "yes do that always"); self.assertIn("step 1", "".join(gate.points("sea"))); gate.did("sea", "1", "heard on the phone, all clear", "soundy"); self.assertEqual(gate.points("sea"), [])
        (self.h / "out" / "a.txt").write_text("x"); gate.listed("sea", [self.h / "out" / "a.txt"]); self.assertIn("step 1", "".join(gate.points("sea"))); gate.did("sea", "1", "heard on the phone, all clear", "soundy")   # one release, one time
        gate.step("unstep", "1", "yes away with it"); gate.step("step", "show it to my sister", "yes do that always"); self.assertIn("show it to my sister", "".join(gate.points("sea")))   # an old tick does not count for a new step
        self.assertRaises(gate.No, gate.step, "step", "x", "")
        for t in ("yes @4 almost at the end she turns", "yes @4 she turns, but does not speak, as asked", "yes @4 the coat is slightly open, as in the script", "yes @2"): self.assertFalse(gate.doubt(t), t)
        for t in ("yes, but the hand has six fingers", "yes @3 slightly blurred", "yes, could not hear it", "yes @1, as asked, but her hand has six fingers", "yes @1 as in the script, although the ring is gone", "yes @1, but her hand has six fingers, not as asked", "yes, although the sixth finger is not as written", "yes, but it isn't quite as planned"): self.assertTrue(gate.doubt(t), t)

    def test_a_passed_panel_gets_old(self):
        x = {"id": "p1", "picture": "a door"}; self.js("pages/001.json", {"rows": [{"panels": [{**x, "art": "panels/a.png", "seen": "yes", "of": gate.shown("sea", x, gate.PANEL)}]}]}); self.assertEqual(gate.stale("sea"), [])
        y = json.loads((self.h / "pages/001.json").read_text()); y["rows"][0]["panels"][0]["words"] = [{"text": "Oh"}]; self.js("pages/001.json", y); self.assertEqual(gate.stale("sea"), [])
        y["rows"][0]["panels"][0]["picture"] = "a window"; self.js("pages/001.json", y); self.assertIn("page 001 p1", gate.stale("sea")[0])

    def test_changes_between_two_cuts(self):
        a = {"clips": [{"shot": "s01", "to": 2}, {"shot": "s02", "to": 3}], "sounds": [], "close": 0}; b = {"clips": [{"shot": "s01", "to": 2.5}, {"shot": "s03", "to": 3}], "sounds": [{"file": "a.flac"}], "close": 1}
        for n, p in ((1, a), (2, b)): self.js(f"out/sea-v{n}.mp4.cut.json", {"plan": p, "sources": {"x": str(n)}})
        t = "\n".join(gate.changes("sea", 1, 2)); [self.assertIn(x, t) for x in ("- clip s02 is gone", "+ clip s03 is new", "~ clip s01: to 2 -> 2.5", "+ sound a.flac", "~ close: 0 -> 1", "x has the same name and other content")]
        self.assertEqual(gate.changes("sea", 1, 1), []); self.assertRaises(gate.No, gate.changes, "sea", 1, 9)

    def test_sets_of_settings(self):
        with mock.patch.object(conf, "FILE", self.s / "kit.json"), mock.patch.object(conf, "LOG", self.s / "settings.jsonl"), mock.patch.object(conf, "SETS", self.s / "sets.json"):
            conf.put("limits.video", "5"); conf.put("approval.mode", "crew")
            self.assertRaises(conf.No, conf.main, ["keep", "night"]); conf.main(["keep", "night", "--owner-said", "keep it"]); conf.put("limits.video", None); conf.put("limits.hours", "9")
            self.assertEqual(sorted(conf.use("night", "night please")), ["limits.hours: 9 -> 0", "limits.video: 3 -> 5"]); self.assertEqual(conf.get("approval.mode"), "crew"); self.assertRaises(conf.No, conf.use, "day", "x")

    def test_jobs_after_others(self):
        put = lambda i, st="waiting", **k: (self.s / "queue" / f"{i:05d}.json").write_text(json.dumps({"id": i, "state": st, "first": False, "project": "", "shot": "", "cmd": ["media.py", "image", "make"], "cwd": ".", "tries": 0, **k}))
        put(1); put(2, after=1); self.assertEqual(render.next_job()["id"], 1); put(1, "done"); self.assertEqual(render.next_job()["id"], 2); put(1, "failed"); self.assertIsNone(render.next_job())
        with mock.patch.object(render.mail, "event") as e: render.orphans(); self.assertEqual(render.get(2)["state"], "failed"); e.assert_called_once()

    def test_a_cut_never_jumps_before_its_take(self):
        import time
        put = lambda i, st, cmd, **k: (self.s / "queue" / f"{i:05d}.json").write_text(json.dumps({"id": i, "state": st, "first": False, "project": "", "shot": "", "cmd": cmd, "cwd": ".", "tries": 0, **k}))
        cut, take, pic = ["film.py", "cut", "sea"], ["media.py", "video", "make", "--out", "s05"], ["media.py", "image", "make", "--out", "a"]
        put(1, "done", cut, ended=time.time()); put(2, "waiting", take); put(3, "waiting", cut); self.assertEqual(render.next_job()["id"], 2)
        put(1, "done", take, ended=time.time()); put(2, "waiting", pic); put(3, "waiting", [*take[:-1], "s06"]); self.assertEqual(render.next_job()["id"], 3); put(3, "waiting", ["media.py", "video", "make", "a.png", "--out", "s06"]); self.assertEqual(render.next_job()["id"], 2)

    def test_a_job_that_others_wait_for(self):
        put = lambda i, s, **k: render.put({"id": i, "state": s, "first": False, "project": "sea", "shot": "", "cmd": ["media.py"], "cwd": ".", **k}); state = lambda: [render.get(i)["state"] for i in (1, 2, 3)]
        put(1, "waiting"); put(2, "waiting", after=1); put(3, "waiting", after=2); self.assertRaisesRegex(render.No, "wait for what it makes", render.main, ["drop", "1"])
        put(1, "failed", why="broke"); render.orphans(); render.orphans(); self.assertEqual(state(), ["failed"] * 3); render.main(["retry", "1"]); self.assertEqual(state(), ["waiting"] * 3)

    def test_a_job_number_is_never_used_twice(self):
        add = lambda n: render.add(["film.py", "cut", n]); a, b = add("sea"), add("sky"); self.assertEqual(b, a + 1); render.main(["drop", str(b)]); self.assertRaises(render.No, render.get, b)
        self.assertEqual(add("sun"), b + 1); (render.Q / f"{b + 1:05d}.json").write_text("{"); self.assertEqual(render.jobs()[-1]["id"], a); self.assertEqual(add("moon"), b + 2)   # dropped, then damaged
        render.put(render.get(a) | {"id": 100000}); self.assertEqual(add("star"), 100001)

    def test_the_newest_good_copy(self):
        for i, n in enumerate(("mark-old", "20261228-1000", "mark-new", "20261228-0900")): d = self.s / "wip" / "sea" / n; d.mkdir(parents=True); (d / "project.json").write_text((self.h / "project.json").read_text()); os.utime(d, (1e9 + [1, 2, 4, 3][i],) * 2)
        for f in (self.s / "wip" / "sea").iterdir(): self.js("project.json", {**json.loads((self.h / "project.json").read_text()), "stage": "x", "next": "y"}); (f / "project.json").write_text((self.h / "project.json").read_text())
        with mock.patch.object(studio, "STATE", self.s): self.assertEqual(studio.good("sea").parent.name, "mark-new")

    def test_private_pictures_and_the_third_refusal(self):
        import guard
        with mock.patch.dict(os.environ, MEDIA_STATE=str(self.s)), mock.patch.object(studio, "STATE", self.s):
            r = lambda f: guard.why({"tool_name": "Read", "tool_input": {"file_path": f}})
            self.assertIn("real person", r("C:\\Users\\x\\Pictures\\me.JPG")); self.assertIsNone(r("D:/Media/projects/sea/stills/a.png")); self.assertIsNone(r("C:/Users/x/notes.md")); self.assertIn("real person", r("D:/Media/private/a.png"))
            (self.s / "photos.json").write_text(json.dumps({"c:/users/x/pictures/me.jpg": {}})); self.assertIsNone(r("C:/Users/x/Pictures/me.JPG"))
            for f in ("C:/Users/x/OneDrive/Temp/me.jpg", "//nas/photos/me.jpg", "C:/Users/x/Pictures/me.avif"): self.assertIn("real person", r(f) or "", f)
            for f in ("C:/Users/x/AppData/Local/Temp/a.png", "C:/Users/x/ShareX/Screenshots/2026-12/a.png"): self.assertIsNone(r(f), f)
            pic = self.h / "me.jpg"; pic.write_bytes(b"x"); a = ["photo", str(pic), "--owner-said", "yes open that one"]
            with mock.patch.object(studio, "heard", lambda s: False): self.assertRaisesRegex(studio.No, "no message of the owner", studio.main, a)
            with mock.patch.object(studio, "heard", lambda s: True): studio.main(a); self.assertIn(guard.place(str(pic)).lower(), json.loads((self.s / "photos.json").read_text()))
            self.assertEqual([studio.again({"agent_id": "a"}, "wall") for _ in range(3)] + [studio.again({"agent_id": "b"}, "wall")], [1, 2, 3, 1])

    def test_an_agent_ends_with_a_claim(self):
        d = json.loads((self.h / "project.json").read_text()); self.js("project.json", {**d, "working": {"001": {"by": "inky", "agent": "a1"}}})
        self.assertIn("sea 001", studio.left({"agent_id": "a1"})); self.assertEqual("", studio.left({"agent_id": "a2"}) + studio.left({"agent_id": "a1", "stop_hook_active": True}) + studio.left({"agent_id": "a1", "last_assistant_message": "WAITING: job 3"}))


if __name__ == "__main__":
    unittest.main()
