"""Where everything belongs: kinds, names, folders, steps, the place of each result. Run: python -X utf8 test_place.py"""
import contextlib, io, json, os, sys, tempfile, unittest
from pathlib import Path
from unittest import mock

ROOT = tempfile.TemporaryDirectory(prefix="place-", ignore_cleanup_errors=True); os.environ["MEDIA_ROOT"] = ROOT.name; os.environ["MEDIA_STATE"] = ROOT.name + "/state"
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import media, ops, place, render, studio   # noqa: E402
P = place.PROJECTS


class T(unittest.TestCase):
    def make(self, kind, word, **w):
        with contextlib.redirect_stdout(io.StringIO()): return studio.new(kind, word, "x", w)

    def test_every_kind_is_complete(self):
        for k, x in place.KINDS.items():
            self.assertTrue(x["say"] and x["steps"], k); self.assertEqual([s for s in x["steps"] if s not in place.STEPS], [], k); self.assertEqual([y for y in x["pack"] if y.split("-")[0] not in place.THINGS], [], k)
            self.assertLessEqual({*place.folders(k)}, place.PLACES, k); self.assertEqual([y for y in (*x.get("needs", ()), *x.get("may", ())) if y not in (*studio.TEXT, *place.UNITS)], [], k)
        for k, (t, _) in place.THINGS.items(): self.assertIn(t.split("/")[0], place.PLACES, k)

    def test_names_sort_by_where_a_work_belongs(self):
        n = lambda k, w, e="", **x: place.name(k, w, x, e)
        self.assertEqual(n("episode", "arrival", series="tide", season=1, episode=3), "tide-s01-e03"); self.assertEqual(n("manga", "crow", volume=2, chapter=11), "crow-v02-c011"); self.assertEqual(n("short", "arrival", campaign="launch", week=3), "launch-w03-arrival")
        self.assertEqual(n("song", "rain", album="monsoon", track=4), "monsoon-t04-rain"); self.assertEqual(n("trailer", "trailer", cut_from="tide-s01-e03"), "tide-s01-e03-trailer"); self.assertEqual(n("episode", "-", "e{:04d}", series="ghar", episode=142), "ghar-e0142"); self.assertEqual(n("film", "lamp"), "lamp")
        self.assertRaises(place.No, n, "short", "launch", campaign="launch")

    def test_the_next_free_place(self):
        n = self.make("film", "sea"); h = P / n; forget = lambda: (render.Q / "names.json").unlink(missing_ok=True); render.Q.mkdir(parents=True, exist_ok=True)
        def g(*a, taken=()):
            forget()
            with mock.patch.object(render, "coming", lambda: set(taken)): return Path(place.goes(["image", "crop", *map(str, a)])[-1])
        self.assertEqual(g("a.png", "--goes", "sea/still/s01"), h / "stills/s01-v1"); (h / "stills/s01-v1.png").write_bytes(b"x"); (h / "stills/s01-v2.txt").write_text("x"); (h / "stills/s01-end-v7.png").write_bytes(b"x")
        self.assertEqual(g("a.png", "--goes", "sea/still/s01").name, "s01-v3"); self.assertEqual(g(h / "stills/s01-v1.png", "--goes", "again").name, "s01-v3"); self.assertEqual(g("a.png", "--goes", "sea/still/s01", taken={str((h / "stills/s01-v3").resolve()).lower()}).name, "s01-v4")
        self.assertEqual(g("--goes", "sea/effect/door"), h / "sound/fx-door-v1"); self.assertEqual(g("--goes", "sea/cut/9x16"), h / "out/sea-9x16-v1"); self.assertEqual(g("--goes", "sea/sub/hi"), h / "out/sea.hi")
        for bad in (["--goes", "sea/nothing/x"], ["--goes", "none/still/x"], ["--goes", "sea/still/x", "--out", "y"], ["a.png", "--goes", "again"]): self.assertRaises(place.No, g, *bad)
        (h / "footage").mkdir(); (h / "footage/a-v1.mp4").write_bytes(b"x"); self.assertRaises(place.No, g, h / "footage/a-v1.mp4", "--goes", "again")
        self.assertEqual(Path(place.trial("image", "crop", [str(h / "stills/s01-v1.png")])), h / "work/image/s01-v1-crop-v1")

    def test_a_name_is_kept_for_the_command_that_got_it(self):
        n = self.make("film", "reef"); go = lambda: Path(place.goes(["image", "make", "--goes", f"{n}/still/s01"])[-1]); a, b = go(), go()
        self.assertEqual([a.name, b.name], ["s01-v1", "s01-v2"]); place.hold(b, False); self.assertEqual(go().name, "s01-v2"); self.assertNotEqual(place.trial("image", "make", []), place.trial("image", "make", []))

    def test_folders_and_finished_files_read_like_titles(self):
        at = lambda n: (P / n).relative_to(P).as_posix()
        self.make("anime-series", "storm"); e = self.make("episode", "arrival", series="storm", episode=3); self.assertEqual((e, at(e)), ("storm-s01-e03", "Storm/Season 1/Episode 3 - Arrival"))
        self.make("manga-series", "crow"); self.assertEqual(at(self.make("manga", "-", series="crow", volume=2, chapter=11)), "Crow/Volume 2/Chapter 11"); self.make("campaign", "launch"); self.assertEqual(at(self.make("short", "arrival", campaign="launch", week=3)), "Launch/Week 3/Arrival")
        self.make("album", "monsoon", title="Monsoon: Nights"); s = self.make("song", "rain", album="monsoon", track=4); self.assertEqual(at(s), "Monsoon - Nights/Track 4 - Rain"); t = self.make("trailer", "trailer", cut_from=e); self.assertEqual(at(t), "Storm/Season 1/Episode 3 - Arrival/Trailer")
        self.assertEqual(at(self.make("film", "night-shift", part=2)), "Night Shift - Part 2"); w = self.make("film", "work", title='What? "Us" / Them...'); self.assertEqual(at(w), "What Us - Them"); self.assertEqual(at(self.make("short", "out", campaign="launch")), "Launch/Out (title)")
        self.assertEqual(place.given(e, f"{e}-trailer-v2.mp4"), "Storm - Season 1 Episode 3 - Arrival - Trailer.mp4"); self.assertEqual(place.given(e, f"{e}-v4.mp4", ["Storm - Season 1 Episode 3 - Arrival.mp4"]), "Storm - Season 1 Episode 3 - Arrival (version 4).mp4")
        self.assertEqual(place.given(e, f"{e}.hi.srt"), "Storm - Season 1 Episode 3 - Arrival.hi.srt"); self.assertEqual(place.given(s, "003.png"), "Monsoon - Nights - Track 4 - Rain - Page 3.png"); self.assertEqual(place.given(s, "cover-1x1-v1.png"), "Monsoon - Nights - Track 4 - Rain - Cover 1x1.png")
        self.assertRaisesRegex(place.No, "is this one already", self.make, "episode", "again", series="storm", week=2, season=1, episode=3)

    def test_a_production_is_found_wherever_its_folder_lies(self):
        self.make("web-series", "isle"); e = self.make("episode", "-", series="isle", episode=1); f = P / e / "takes/s01-v1.mp4"; f.write_bytes(b"x"); (P / "isle/notes/a.md").write_text("x")
        self.assertEqual(place.owned(f), (P / e, "takes/s01-v1.mp4")); self.assertEqual(place.files("isle"), ["project.json", "notes/a.md"] if place.files("isle")[0] == "project.json" else ["notes/a.md", "project.json"]); self.assertFalse(place.rename("isle"))
        (P / "isle/Season 1").rename(P / "isle/First season"); self.assertEqual((P / e).parent.name, "First season"); self.assertIn(P / e / "project.json", list(P.glob("*/project.json")))
        n = self.make("film", "draft"); studio.edit(n, lambda d: d.update(title="The Long Way")); self.assertTrue(place.rename(n)); self.assertEqual((P / n).name, "The Long Way"); (P / n / "stills/a.png").write_bytes(b"x"); studio.edit(n, lambda d: d.update(title="Other")); self.assertFalse(place.rename(n))

    def test_two_of_one_name_and_a_damaged_file(self):
        import shutil
        n = self.make("film", "lamp"); (P / n / "project.json").write_bytes(b"\0" * 300); self.assertEqual((P / n).name, "Lamp"); self.assertRaisesRegex(place.No, "exists", self.make, "film", "lamp"); self.assertNotIn(".name", place.files(n))
        shutil.copytree(P / n, Path(P) / "A copy"); s = type(P)(str(P)); self.assertRaisesRegex(place.No, "two folders", lambda: s / n); self.assertEqual([x.name for x in s.glob("*") if x.name in ("Lamp", "A copy")], ["A copy"])
        o = self.make("film", "boat")
        with mock.patch.object(studio, "PROJECTS", s): t = studio.status(few=99); self.assertIn("boat (film)", t); self.assertIn("lamp:", t)
        shutil.rmtree(Path(P) / "A copy")
        f = self.make("film", "wait"); studio.edit(f, lambda d: d.update(title="Later")); x = place.hold(P / f / "stills/s01-v1"); self.assertFalse(place.rename(f)); place.hold(x, False); self.assertTrue(place.rename(f))

    def test_every_step_says_which_file_it_wants(self):
        import re
        for k, (_, _, t) in place.STEPS.items():
            if "/" not in t and "." not in t or t.startswith(("grade", "every", "one", "edit")): continue
            x = place.wants("sea", t); f = x.split()[-1]
            if "--goes" in x: a, b, i = f.split("/"); f = place.THINGS[b][0].replace("{p}", a).replace("{i}", i).replace("{n}", "1") + (".wav" if a else "")
            f = f.replace("<name>", "x"); self.assertTrue(any(re.fullmatch(t, f + e) for e in ("", ".flac", ".png", ".mp4")) or re.fullmatch(t, f.rsplit(".", 1)[0] + ".mp4"), (k, t, x))

    def test_a_command_and_a_waiting_job_find_their_place(self):
        n = self.make("film", "hill"); a = P / n / "sound/line-v1.wav"; a.write_bytes(b"x")
        def do(o): Path(o.out + ".wav").write_bytes(b"y"); return {"files": [Path(o.out + ".wav")]}
        with mock.patch.object(media, "elsewhere", lambda a: (do, "F", "x", {})), contextlib.redirect_stdout(io.StringIO()): media.main(["audio", "gate", str(a), "--goes", "again"])
        self.assertTrue((P / n / "sound/line-v2.wav").is_file())
        with mock.patch.object(render, "stopped", lambda p: ""), mock.patch.object(render.care, "snapshot"): js = [render.get(render.add(["media.py", "sfx", "longer", str(a), "--goes", f"{n}/effect/door"])) for _ in range(2)]
        self.assertEqual([Path(j["cmd"][-1]).name for j in js], ["fx-door-v1", "fx-door-v2"])

    def test_steps_from_the_files(self):
        n = self.make("anime-series", "kite"); self.assertEqual([s for s, st, *_ in place.flow(n) if st == "done"], []); (P / n / "notes/works.md").write_text("x"); self.assertEqual([s for s, st, *_ in place.flow(n) if st == "done"], []); (P / n / "notes/works.md").write_text("five works and what they do well"); self.assertEqual([s for s, st, *_ in place.flow(n) if st == "done"], ["works"])
        self.assertRaises(place.No, place.skip, n, "theme", "no", "bossy"); place.skip(n, "theme", "the songs come from the owner", "bossy"); self.assertIn(("theme", "left out"), [x[:2] for x in place.flow(n)]); self.assertFalse(any("theme" in x for x in place.left(n)))
        f = self.make("film", "rain"); self.assertTrue(any(x.startswith("step pack") for x in place.left(f))); self.assertFalse(any(x.startswith("step pack") for x in place.left(f, late=False))); self.assertRaises(place.No, place.skip, f, "whole", "we do not need this one", "bossy")
        (P / f / "out/rain-poster-2x3-v1.png").write_bytes(b"x"); d = studio.load(studio.file(f)); self.assertNotIn("poster 2x3", place.missing(f, d, place.files(f))); self.assertIn("cover 16x9", place.missing(f, d, place.files(f)))
        with mock.patch.dict(os.environ, {"MEDIA_GRADES": "1"}): self.assertRaisesRegex(place.No, "not finished", studio.main, ["stage", f, "finished"])

    def test_what_lies_wrong(self):
        n = self.make("film", "dune"); self.assertEqual(place.check(n), []); (P / n / "a.png").write_bytes(b"x"); (P / n / "misc").mkdir(); (P / n / "misc/b.txt").write_text("x"); (P / n / "takes/s01.mp4").write_bytes(b"x"); (P / n / "work/x.png").write_bytes(b"x"); self.assertEqual(len(place.check(n)), 3)

    def test_every_operation_has_its_place(self):
        self.assertTrue(all(r.get("goes") for r in ops.rows())); self.assertIn("goes to:", "".join(ops.find("crop a picture to a shape")))


if __name__ == "__main__":
    unittest.main()
