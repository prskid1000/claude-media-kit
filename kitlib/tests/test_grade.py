"""Each step is graded beside a real work before the next one opens; and a wait ends by an event. No GPU. Run: python -X utf8 test_grade.py"""
import json, os, subprocess, sys, tempfile, threading, time, unittest
from pathlib import Path
from unittest import mock

K = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(K))
import film, grade, lib, manga, real   # noqa: E402


class T(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        r = Path(self.t.name)
        self.h, self.real = r / "projects" / "sea", r / "real.mp4"
        self.real.write_bytes(b"a real film")
        for p in [mock.patch.object(m, "PROJECTS", r / "projects") for m in (grade, film)] + [mock.patch.object(m, "LIB", r / "library") for m in (grade, lib)] + [mock.patch.dict(os.environ, MEDIA_GRADES="1", MEDIA_STATE=str(r / "state")), mock.patch("learn.signal")]:
            p.start()
            self.addCleanup(p.stop)
        self.put("project.json", {"name": "sea", "assets": {"character/mira": 1}})

    def tearDown(self):
        self.t.cleanup()

    def put(self, f, d):
        f = self.h / f
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(d if isinstance(d, str) else json.dumps(d), "utf-8")

    def shot(self, i, n=1, **k):
        self.put(f"shots/{i}.json", {"id": i, "scene": n, "guessed": [], "assets": ["character/mira"], **k})

    def give(self, item, g="B", by="picky", beside=None, two=True, **k):
        q = grade.ASK.get(grade.kind(item), grade.OTHER)
        first = {"C": "no @p1 seen it -> mend it", "D": "bad @p1 seen it -> anew"}.get(g, "yes @p1 seen it")
        go = lambda who: grade.give("sea", item, "; ".join([first, *["yes @p2 as the real one"] * (len(q) - 1)]), str(beside or self.real), who, **k)[0]
        if two and g == "B" and by == "picky":   # two judges: enough for every kind of item
            go("picky-8")
            return go("picky-9")
        return go(by)

    def shuts(self, why, fn=None):
        self.assertRaisesRegex(lib.No, why, fn or (lambda: grade.before_shot(self.h, film.shot("sea", "s01"))))

    def test_a_film_opens_step_by_step(self):
        self.put("script.md", "she waits")
        self.shot("s01", line={"id": "L1"}); self.shot("s02", take="takes/s02-v1.mp4"); self.shot("s03", 2)
        d = lib.LIB / "characters" / "mira" / "draft"
        d.mkdir(parents=True)
        (d / "data.json").write_text('{"id": "character/mira", "files": {}}')
        self.shuts("script has no grade")
        self.assertEqual(self.give("script", "C"), "C"); self.shuts("grade C: no @p1 seen it -> mend it")
        self.give("script", "B"); self.shuts("character/mira has no grade")
        self.give("character/mira"); self.shuts("radio:1 has no grade")
        self.put("sound/r1.flac", "voices"); self.give("radio:1", file="sound/r1.flac"); self.shuts("order of s01"); self.give("order:1"); self.give("order:2"); self.shuts("s02 is the first shot")
        self.put("takes/s02-v1.mp4", "x"); self.give("pilot", file="takes/s02-v1.mp4"); grade.before_shot(self.h, film.shot("sea", "s01"))
        self.shot("s01", line={"id": "L1"}, take="takes/s01-v1.mp4"); self.shuts("scene:1 has no grade", lambda: grade.before_shot(self.h, film.shot("sea", "s03")))
        self.give("scene:1"); grade.before_shot(self.h, film.shot("sea", "s03")); self.assertEqual(grade.open_("sea"), [])
        self.shot("s03", 2, take="takes/s03-v1.mp4"); self.give("scene:2", "C"); self.give("scene:1", "C", by="matchy")
        for i in ("s01", "s02"): grade.before_shot(self.h, film.shot("sea", i))   # both scenes refused: the first one can be mended
        self.give("pilot", "C", by="matchy", file="takes/s02-v1.mp4"); grade.before_shot(self.h, film.shot("sea", "s02")); self.shuts("pilot has grade C"); self.shot("s03", 2); self.give("scene:1"); self.give("pilot", file="takes/s02-v1.mp4")
        self.put("edit.json", {"clips": [{"file": f"takes/s0{n}-v1.mp4", "from": 0, "to": 2} for n in (1, 2)]}); self.assertIn("scene:1 has changed", grade.open_("sea")[0]); self.give("scene:1")
        self.put("script.md", "she runs"); self.shuts("script has changed since its grade B"); self.assertTrue(next(r for r in grade.table("sea") if r[1] == "script")[7])

    def test_a_manga_opens_page_by_page(self):
        self.put("script.md", "she waits")
        for n in ("001", "002"): self.put(f"pages/{n}.json", {"rows": [{"panels": [{"id": "p1", "picture": n, "guessed": []}]}]})
        go = lambda n: grade.before_panel(self.h, n)
        self.give("script"); self.shuts("name:001 has no grade", lambda: go("001"))
        self.give("name:001", beside="Black Jack volume 1, page 7"); self.give("name:002"); self.give("order:002"); self.shuts("order of p1", lambda: grade.before_panel(self.h, "001", (), ["p1"])); self.give("order:001"); grade.before_panel(self.h, "001", (), ["p1"])
        self.put("pages/001.json", {"rows": [{"panels": [{"id": "p1", "picture": "001", "art": "panels/001-p1-v1.png", "seen_by": "picky"}]}]})
        go("001"); self.shuts("page:001 has no grade", lambda: go("002"))   # its sketch still counts, the page is a new step
        self.give("page:001"); go("002")

    def test_an_order_is_read_before_it_is_drawn(self):
        two = lambda a, b, g=(), **k: self.put("pages/001.json", {"rows": [{"panels": [{"id": "p1", "picture": a, "guessed": [], **k}, {"id": "p2", "picture": b, "guessed": list(g)}]}]})
        two("she waits", "a door"); self.give("order:001", beside="Black Jack volume 1, page 7", two=False); go = lambda *i: grade.ordered("sea", "001", i); go("p1", "p2")
        two("she waits", "a red door"); go("p1"); self.shuts("order of p2", lambda: go("p2"))   # a mended panel alone is read again
        self.give("order:001", "C", by="matchy"); self.shuts("grade C", lambda: go("p2")); two("she waits", "a red door", art="panels/x.png", words=[{"text": "Hm.", "at": [0.2, 0.1]}]); self.shuts("p1", lambda: go("p1"))   # other words need other room
        self.give("order:001"); two("she waits", "a red door", art="panels/y.png", words=[{"text": "Hm.", "at": [0.3, 0.1]}]); go("p1", "p2")   # where a bubble lies is no order
        two("she waits", "a red door", art="panels/y.png", seen="yes", seen_by="picky", words=[{"text": "Hm.", "at": [0.3, 0.1]}]); go("p1")   # the judge's answer is none either
        was = lambda: grade.pieces("sea", "1")["s01"]; self.shot("s01", first="a door", still="stills/s01.png"); a = was(); self.shot("s01", first="a door", still="stills/other.png", take="t.mp4", note="x"); self.assertEqual(was(), a)
        self.shot("s01", first="", still="stills/s01.png"); a = was(); self.shot("s01", first="", still="stills/other.png"); self.assertNotEqual(was(), a)   # a picture given by hand is part of the order
        two("the tie", "the tie", ["Striped tie"], guessed=["striped tie"]); self.shuts("striped tie is in 001 p1 and 001 p2 without a sheet", lambda: self.give("order:001")); two("the tie", "a door", None or []); self.give("order:001")
        self.put("pages/002.json", {"rows": [{"panels": [{"id": "p1", "picture": "x"}]}]}); self.shuts('"guessed" lists who', lambda: self.give("order:002"))

    def test_a_sheet_says_its_facts(self):
        self.assertEqual(set(lib.FACTS), set(lib.KINDS)); self.assertIn("materials", " ".join(lib.bare_facts("prop", {"size": "as a hand", "parts": "grip, blade", "held": "never held"}))); self.assertEqual(lib.bare_facts("prop", dict.fromkeys(lib.FACTS["prop"], "steel")), [])
        d = lib.LIB / "props" / "tie" / "draft"; d.mkdir(parents=True); (d.parent / "asset.json").write_text('{"id": "prop/tie", "kind": "prop", "current": 0, "tags": [], "versions": {}}'); (d / "data.json").write_text('{"id": "prop/tie", "text": "a tie", "files": {"main": "main.png"}}')
        self.assertRaisesRegex(lib.No, "does not say size", lib.approve, "prop/tie", "yes, take it")

    def test_who_may_grade_and_beside_what(self):
        self.put("script.md", "she waits"); no = lambda why, *a, **k: self.assertRaisesRegex(lib.No, why, self.give, "script", *a, **k)
        no("nobody grades their own", by="scripty"); no("not one of ours", beside=self.h / "script.md"); no("not one of ours", beside="a film")
        say = lambda first, by="picky", **k: grade.give("sea", "script", "; ".join([first] + ["yes @s2 she turns away"] * 4), str(self.real), by, **k)[0]; bad = lambda why, t, *a: self.assertRaisesRegex(lib.No, why, say, t, *a)
        bad("each yes, no", "yes it is good"); bad("each yes, no", "A @s1 it is good"); bad("how it is mended", "no @s1 it is dull"); bad("nothing recorded", "unsure @s1 is it dull"); bad("nothing recorded", "yes @s1 good, but it is dull")
        self.assertRaises(lib.No, say, "yes @s1 she waits", "owner", said="no, bad")
        self.assertEqual(say("no @s1 it is dull -> cut it"), "C"); bad("a fresh judge passes", "yes @s1 she waits"); lacks = lambda: grade.lacks("sea", "script")
        self.assertEqual(say("yes @s1 she waits", "picky-2"), "B"); self.assertIn("needs a second judge", lacks()); self.assertEqual(say("yes @s1 she waits", "matchy", blind="won, tie"), "A"); self.assertEqual(lacks(), "")

    def test_the_script_of_a_study_has_its_own_questions(self):
        self.assertEqual(grade.asks("sea", "script"), grade.ASK["script"]); self.put("project.json", {"name": "sea", "assets": {}, "study_of": "a manga, its author, pages 9 to 20"})
        self.assertEqual(grade.asks("sea", "script"), grade.STUDY); self.assertEqual(grade.asks("sea", "pilot"), grade.ASK["pilot"]); self.put("script.md", "# Study"); self.assertEqual(self.give("script"), "B")

    def test_ours_beside_a_real_one(self):
        r = Path(self.t.name); clip = lambda f, *v: subprocess.run(["ffmpeg", "-v", "error", "-y", *v, "-t", "3", "-pix_fmt", "yuv420p", str(r / f)], check=True)
        clip("still.mp4", "-f", "lavfi", "-i", "color=red:s=320x180:r=24", "-f", "lavfi", "-i", "aevalsrc='0.3*sin(2*PI*300*t)*lt(mod(t,1.5),0.4)'")
        clip("lives.mp4", "-f", "lavfi", "-i", "testsrc2=s=320x180:r=24,hue=s=0.3", "-f", "lavfi", "-i", "sine=300")
        f, rows = real.beside(r / "still.mp4", r / "lives.mp4", n=3); bad = {k for k, *_, b in rows if b}
        self.assertTrue(f.stat().st_size > 5000 and {"still", "colour", "waits"} <= bad, rows)
        f, rows = real.beside(r / "lives.mp4", r / "lives.mp4", n=3, blind=1, out=r / "b.png"); self.assertFalse([x for x in rows if x[-1]]); self.assertIn("ours is", Path(f"{f}.key.txt").read_text())
        self.assertRaisesRegex(lib.No, "a clip beside a clip", real.beside, f, r / "lives.mp4")

    def test_choosing_among_takes(self):
        r = Path(self.t.name); fs = [r / f"{n}.mp4" for n in "abc"]
        for f, c in zip(fs, ("red", "red", "blue")): subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color={c}:s=320x180:r=24:d=2", "-pix_fmt", "yuv420p", str(f)], check=True)
        b, twins = real.among(fs, 0.5, 1.5); key = dict(x.split(" ", 1) for x in Path(f"{b}.key.txt").read_text("utf-8").splitlines())
        self.assertEqual(sorted(key), ["A", "B", "C"]); self.assertEqual([{Path(key[t]).stem for t in x.split(" and ")} for x in twins], [{"a", "b"}])
        self.assertRaisesRegex(lib.No, "2 to 8", real.among, fs[:1])

    def test_a_wait_ends_when_a_file_comes(self):
        with lib.Watch(self.h) as w:
            threading.Timer(0.3, lambda: self.put("new.json", {})).start(); t = time.time()
            self.assertTrue(w.wait(20)); self.assertLess(time.time() - t, 5)
            while w.wait(0.3): pass
            self.assertFalse(w.wait(0.2))

    def test_a_wait_ends_when_the_followed_process_ends(self):
        with lib.Watch(self.h) as w:
            p = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(1)"]); w.follow(p.pid); t = time.time()
            while p.poll() is None and time.time() - t < 20: w.wait(20)
            self.assertLess(time.time() - t, 10); w.follow(p.pid); self.assertFalse(w.wait(0.2)); p.wait()


if __name__ == "__main__":
    unittest.main()
