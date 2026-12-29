"""From shot files to a cut film with planted mistakes. No GPU. Run: python -X utf8 test_film.py"""
import json, os, re, shutil, subprocess, sys, tempfile, unittest
os.environ["MEDIA_PORT"] = "1"   # never the real ComfyUI
from pathlib import Path

KIT = Path(__file__).resolve().parents[1]


def ff(*a):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *map(str, a)], check=True)


class T(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        r = Path(self.t.name)
        shutil.copytree(KIT, r / ".claude" / "kitlib", ignore=shutil.ignore_patterns("__pycache__", "tests"))
        self.k = r / ".claude" / "kitlib"
        self.env = dict(os.environ, MEDIA_ROOT=str(r), MEDIA_STATE=str(r / "state"), PYTHONIOENCODING="utf-8")
        self.p = r / "projects" / "f"
        for d in ("shots", "takes", "sound"):
            (self.p / d).mkdir(parents=True)
        (self.p / "project.json").write_text(json.dumps({"name": "f", "assets": {"character/mira": 1, "place/shop": 1}}))
        for i, k, fs in (("mira", "character", ("face", "front")), ("shop", "place", ("wide",))):
            v = r / "library" / f"{k}s" / i / "v001"
            v.mkdir(parents=True)
            (v.parent / "asset.json").write_text(json.dumps({"id": f"{k}/{i}", "kind": k, "current": 1, "tags": [], "versions": {}}))
            for x in fs:
                (v / f"{x}.png").write_bytes(b"x")
            (v / "data.json").write_text(json.dumps({"id": f"{k}/{i}", "text": f"the look of {i}", "files": {x: f"{x}.png" for x in fs}}))
        ff("-f", "lavfi", "-i", "aevalsrc='0.2*sin(2*PI*300*t)':s=48000:d=1", self.p / "sound" / "L1.flac")
        self.shot("s01", after={"cup": "full"}, line={"id": "L1", "who": "character/mira", "text": "चाय", "language": "Hindi", "how": "softly", "file": "sound/L1.flac", "at": 0.8})
        self.shot("s02", before={"cup": "full"})

    def tearDown(self):
        self.t.cleanup()

    def shot(self, i, **k):
        d = {"id": i, "seconds": 2, "assets": ["character/mira", "place/shop"], "action": "{mira} lifts the cup", "alive": "her thumb rubs the rim", "camera": "A static medium shot of {mira} in {shop}", "from": 0.5, "questions": ["a", "b", "c"], **k}
        (self.p / "shots" / f"{i}.json").write_text(json.dumps(d, ensure_ascii=False), "utf-8")

    def go(self, *a, code=0):
        r = subprocess.run([sys.executable, "-X", "utf8", str(self.k / "film.py"), *a], capture_output=True, text=True, encoding="utf-8", env=self.env)
        self.assertEqual(r.returncode, code, r.stdout + r.stderr)
        return r.stdout

    def test_lint(self):
        self.assertIn("2 shots OK, 4 s", self.go("lint", "f"))
        self.shot("s02", before={"cup": "empty"}, action="{mira} waits without the cup")
        self.shot("s03", assets=["character/nobody"], questions=["a"], line={"id": "L1", "who": "character/mira", "text": "x", "file": "sound/L1.flac", "at": 2.2})
        t = self.go("lint", "f", code=1)
        for x in ("s01 -> s02: cup is 'full', then 'empty'", "'without' in action", "not pinned", "1 questions", "ends at 3.2 s, after the cut", "speaker"):
            self.assertIn(x, t)

    def test_nobody_jumps_over_the_line(self):
        self.shot("s01", sides={"mira": "left", "bob": "right"}); self.shot("s02", sides={"mira": "right"}); self.assertIn("mira jumps from left to right", self.go("lint", "f", code=1))
        self.shot("s02", sides={"mira": "right"}, cross="she walks round the table"); self.go("lint", "f"); self.shot("s02", sides={"mira": "right"}, assets=["character/mira"], camera="A static medium shot of {mira}"); self.go("lint", "f")
        self.shot("s01", sides={"mira": "left"}); self.shot("s02"); self.shot("s03", sides={"mira": "right"}); self.assertIn("s01 -> s03: mira jumps", self.go("lint", "f", code=1))

    def test_parts_of_one_line(self):
        sys.path.insert(0, str(KIT)); import film
        ls, r = {"L1": ({"file": "a", "text": "one two three four"}, "x")}, self.p / "a"; part = lambda a, b, t, o=0: (a, b, t, r, o, 1, "one two three four"); old = film.cutting.spoken
        try:
            film.cutting.spoken = lambda h, e: [part(0, 1, "one two"), part(1.5, 2.5, "three four"), part(9, 10, "one two", 9)]
            self.assertEqual([(x[0], x[1], x[2]) for x, _ in film.sentences(ls, self.p, {})], [(0, 2.5, "one two three four"), (9, 10, "one two")])
            film.cutting.spoken = lambda h, e: [part(0, 1, "go go"), part(1, 2, "go go"), part(2, 3, "go go", 2)]; self.assertEqual([(x[0], x[1]) for x, _ in film.sentences(ls, self.p, {})], [(0, 2), (2, 3)])   # words that repeat; then the first half shown again
        finally: film.cutting.spoken = old

    def test_lines_are_the_scripts(self):
        f = self.p / "script.md"; f.write_text("| L1 | चाय! | tea |", "utf-8"); self.assertNotIn("script.md", self.go("lint", "f"))
        f.write_text("| L1 | चाये | tea |", "utf-8"); self.assertIn("s01: the line 'चाय' is not in script.md", self.go("lint", "f", code=1))

    def test_prompt(self):
        t = self.go("prompt", "f", "s01")
        for x in ("<Subject 1> is the character in <Picture 1> (the face) and <Picture 2> (from the front): the look of mira.", "<Subject 2> is the place in <Picture 3>", "medium shot of <Subject 1> in <Subject 2>", "<d>[Hindi] चाय</d>", "non_diegetic_music:\nN/A"):
            self.assertIn(x, t)
        self.assertLess(t.index("subject_definitions"), t.index("retention_analysis"))
        self.assertIn("lips stay closed", self.go("prompt", "f", "s02"))
        self.shot("s02", still="stills/a.png", end="stills/b.png"); t = self.go("prompt", "f", "s02")
        n = [int(x) for x in re.findall(r"<Picture (\d+)> is the exact (?:first|last) frame", t)]; self.assertEqual(n[1], n[0] + 1)
        self.assertIn(f"starts exactly on <Picture {n[0]}> and ends exactly on <Picture {n[1]}>", t); self.assertNotIn("exactly on", self.go("prompt", "f", "s01"))

    def test_words_pictures_and_inserts(self):
        d = json.loads((self.p / "project.json").read_text()); d["assets"]["character/bob"] = 1; (self.p / "project.json").write_text(json.dumps(d))
        f = next((Path(self.t.name) / "library" / "places" / "shop").glob("v001/data.json")); f.write_text(f.read_text().replace("the look of shop", "a shop, Bob stands left"))
        self.assertIn("name character/bob", self.go("lint", "f", code=1))
        self.shot("s01"); self.shot("s02", faces=False, words={"place/shop": "a plain counter"}, pictures={"character/mira": ["front"]}, before={"cup": "gone", "handover": "the cup went to him in the cut"})
        self.assertNotIn("s02", self.go("lint", "f", code=1)); t = self.go("prompt", "f", "s02")
        self.assertTrue("a plain counter" in t and "Bob" not in t and "lips" not in t and "<Picture 3>" not in t and "face, hair" not in t, t)

    def scene(self, **k):
        ff("-f", "lavfi", "-i", "aevalsrc='0.2*sin(2*PI*500*t)':s=48000:d=1", self.p / "sound" / "L2.flac")
        line = lambda n, at: {"id": n, "who": "character/mira", "text": {"L1": "चाय", "L2": "नहीं"}[n], "language": "Hindi", "file": f"sound/{n}.flac", "at": at}
        cut = {"at": 4.0, "camera": "Static close-up of {mira}", "action": "{mira} puts the cup down", "over": "the hand with the cup", "line": line("L2", 5.0), **k}
        self.shot("s02", seconds=8, line=line("L1", 0.8), cuts=[cut])
        self.shot("s01")

    def test_a_voice_from_elsewhere_and_a_scene_in_pictures(self):
        self.shot("s01", assets=[], line={"id": "L9", "who": "character/caller", "text": "Kaun?", "language": "Hindi", "file": "sound/L1.flac", "at": 1.0, "heard": "phone"}); t = self.go("prompt", "f", "s01")
        self.assertIn("A voice comes through the phone", t); self.assertIn("all lips in the picture stay closed", t)
        (self.p / "stills").mkdir(exist_ok=True); [ff("-f", "lavfi", "-i", f"color={c}:s=864x480", "-frames:v", "1", self.p / "stills" / f"{c}.png") for c in ("red", "blue")]
        self.scene(still="stills/blue.png"); f = self.p / "shots" / "s02.json"; d = json.loads(f.read_text("utf-8")); d["still"] = "stills/red.png"; f.write_text(json.dumps(d), "utf-8")
        self.go("animatic", "f"); e = json.loads((self.p / "animatic.json").read_text("utf-8")); self.assertEqual([(c["shot"], c["seconds"], c.get("file")) for c in e["clips"]][1:], [("s02.1", 4.0, "stills/red.png"), ("s02.2", 4.0, "stills/blue.png")])

    def test_a_scene_in_one_take(self):
        ff("-f", "lavfi", "-i", "aevalsrc='0.2*sin(2*PI*300*t)':s=48000:d=3", self.p / "sound" / "v.flac")
        new = lambda n: {"id": f"N{n}", "who": "character/mira", "text": "चाय", "language": "Hindi", "file": f"sound/N{n}.flac", "voice": "sound/v.flac", "voice_text": "x", "at": 0.5 + 2 * n}
        self.shot("s01", seconds=13, line=new(0), cuts=[{"at": 2.0 * n, "camera": "Static close-up of {mira}", "action": "{mira} nods", "over": "her look", "line": new(n)} for n in range(1, 6)])
        t = self.go("go", "f", "s01"); self.assertEqual(t.count(" s01 line"), 6, t)   # six new lines in one take
        self.scene()
        self.go("lint", "f")
        t = self.go("prompt", "f", "s02")
        for x in ("one continuous scene of 2 shots, 8 seconds", "(appears in [Shot 1], [Shot 2])", "[Shot 2] At 00:04.000, Static close-up of <Subject 1>", "नहीं</d>", "चाय</d>"):
            self.assertIn(x, t)
        self.assertNotIn("lips stay closed", t)
        self.go("shoot", "f", "s02")
        q = "".join(x.read_text("utf-8") for x in (Path(self.t.name) / "state").rglob("*.json*"))
        self.assertRegex(q, r"--also[^-]+5\.0=")
        for f in ("s01", "s02"):
            ff("-f", "lavfi", "-i", "color=red:s=128x72:r=24:d=9", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-shortest", self.p / "takes" / f"{f}-v1.mp4")
            x = json.loads((self.p / "shots" / f"{f}.json").read_text("utf-8"))
            (self.p / "shots" / f"{f}.json").write_text(json.dumps({**x, "take": f"takes/{f}-v1.mp4"}), "utf-8")
        self.go("start", "f")
        e = json.loads((self.p / "edit.json").read_text("utf-8"))
        self.assertEqual([(x["file"], x["at"]) for x in e["sounds"]], [("sound/L1.flac", 2.3), ("sound/L2.flac", 6.5)])
        sys.path.insert(0, str(self.k))
        import cutting
        e["sounds"] = []
        e["clips"][1]["db"] = 0
        self.assertEqual([(x[0], x[2]) for x in cutting.spoken(self.p, e)], [(2.3, "चाय"), (6.5, "नहीं")])
        x = json.loads((self.p / "shots" / "s02.json").read_text("utf-8"))
        x["cuts"][0]["line"]["text"] = "चाय"
        (self.p / "shots" / "s02.json").write_text(json.dumps(x), "utf-8")
        self.assertEqual([x[0] for x in cutting.spoken(self.p, e)], [2.3, 6.5])   # the same word twice

    def test_the_camera_stands_while_they_talk(self):
        self.scene(camera="A close-up of {mira}, slow Push In")
        self.assertIn("picture 2: the camera may move", self.go("lint", "f", code=1))
        self.scene(camera="The shot slowly closes in on {mira}")
        self.assertIn("picture 2: the camera may move", self.go("lint", "f", code=1))
        self.scene(camera="Static close-up of {mira}, a dolly toy on the shelf")
        self.go("lint", "f")
        self.scene(camera="A close-up of {mira}, slow Push In", move_why="she finds the key")
        self.go("lint", "f")
        self.shot("s02", camera="A close-up of {mira}, slow Push In")
        self.go("lint", "f")   # nobody speaks

    def test_a_scene_in_one_take_has_faults(self):
        self.scene(line={"who": "character/mira", "text": "नहीं", "file": "sound/L2.flac", "at": 5.0})
        self.assertIn('has no "id"', self.go("lint", "f", code=1))
        self.scene(over="", at=4.0)
        self.assertIn("cut 2 is missing over", self.go("lint", "f", code=1))
        self.scene(at=0.4)
        self.assertIn("needs a second at least", self.go("lint", "f", code=1))
        self.scene(action="{mira} waits without a cup")
        self.assertIn("'without' in action", self.go("lint", "f", code=1))
        self.scene(line={"id": "L2", "who": "character/mira", "text": "नहीं", "file": "sound/L2.flac", "at": 2.5})
        self.assertIn("written under the picture from 4 s on", self.go("lint", "f", code=1))
        self.scene(camera="Static full-body wide shot of {mira} from head to feet")
        self.assertIn("below the waist", self.go("lint", "f", code=1))
        self.shot("s02", seconds=8, **{"from": 3.5}, cuts=[{"at": 4.0, "camera": "A close-up of {mira}", "action": "{mira} smiles", "over": "her look"}])
        self.assertIn("needs a second at least", self.go("lint", "f", code=1))
        self.scene(sides={"mira": "right"})
        self.shot("s01", sides={"mira": "left"})
        self.assertIn("mira jumps from left to right", self.go("lint", "f", code=1))

    def test_shoot(self):
        self.assertIn("s01 take 1", self.go("shoot", "f", "s01")); self.assertIn("no picked draft", self.go("shoot", "f", "s01", "--final", code=1))
        (self.p / "takes" / "s01-v1.mp4").write_bytes(b"x"); P = lambda t, *o, **k: self.go("pick", "f", "s01", "1", t, *o, **k)
        P("yes @1; yes @2", "--by", "picky", code=1); P("yes; yes; yes", "--by", "picky", code=1); P("yes @1; yes @1; yes @2", code=1)
        self.assertIn("c -> no @2 fist open", P("yes @1; yes @1; no @2 fist open", "--by", "picky", code=1)); self.assertIn("no picked", self.go("start", "f", code=1))
        self.assertIn("nothing recorded", P("yes @1; yes @1; unsure @2 the thumb", "--by", "picky", code=1))
        self.shot("s01", questions=["a", "nice: b", "c"], take="takes/s01-v1.mp4", line={"id": "L1", "who": "character/mira", "text": "चाय", "file": "sound/L1.flac", "at": 0.8}); P("yes @1; yes @1; no @2 fist", "--by", "picky", code=1); g = json.loads((self.p / "shots" / "s01.json").read_text("utf-8")); self.assertNotIn("take", g)
        j = self.p / "project.json"; d = json.loads(j.read_text()); j.write_text(json.dumps({**d, "working": {"s01": {"by": "picky", "at": 0}}, "asks": [{"n": 1, "q": "red or blue?", "blocks": ["s01"]}]}))
        self.assertIn("picky made this", P("yes @1; yes @1; yes @2", "--by", "picky", code=1)); P("yes @1; yes @1; yes @2", "--by", "bossy", code=1); P("yes @1; no @1 a bit dark; yes @2", "--by", "matchy")
        self.assertIn("red or blue", self.go("shoot", "f", "s01", "--final", code=1)); j.write_text(json.dumps(d)); self.assertIn("GPU time left", self.go("plan", "f"))
        self.assertIn("s01 take 2", self.go("shoot", "f", "s01", "--final"))
        c = [json.loads(f.read_text("utf-8")) for f in sorted((Path(self.env["MEDIA_STATE"]) / "queue").glob("*.json"))]
        self.assertIn("864x480", c[0]["cmd"]); self.assertIn("1344x768", c[1]["cmd"]); self.assertEqual(c[1]["cmd"][c[1]["cmd"].index("--seed") + 1], "1"); self.assertIn("--say", c[0]["cmd"]); self.assertEqual(c[0]["shot"], "s01")
        q = self.p / "shots" / "s01.json"; x = json.loads(q.read_text("utf-8")); self.assertIn("take", x); q.write_text(json.dumps({**x, "action": "She waits, lips closed, then speaks."}), "utf-8")   # the shot asks for something new: a draft may be made, a final not
        self.assertIn("as it was before", self.go("shoot", "f", "s01", "--final", "--why", "mouth open too early -> lips closed first", code=1)); self.assertIn("s01 take 3", self.go("shoot", "f", "s01", "--why", "mouth open too early -> lips closed first"))
        (self.p / "stills").mkdir(exist_ok=True); ff("-f", "lavfi", "-i", "color=red:s=864x480", "-frames:v", "1", self.p / "stills" / "n.png"); q.write_text(json.dumps({**x, "action": "She waits, then speaks.", "first": "She sits.", "still": "stills/n.png"}), "utf-8"); self.assertIn("must pass the picture first", self.go("shoot", "f", "s01", "--why", "a new still -> softer light on her", code=1))   # beside the old take too
        sys.path.insert(0, str(KIT)); import film; from unittest import mock
        # a drawing beside a take is no take
        for n in ("s02-v2", "s02-v2-guide", "s02-v10"): (self.p / "takes" / f"{n}.mp4").write_bytes(b"x")
        with mock.patch.object(film, "home", lambda p: self.p): self.assertEqual([f.stem for f in film.takes("f", "s02")], ["s02-v2", "s02-v10"])

    def test_fault_gets_red_boxes(self):
        ff("-f", "lavfi", "-i", "color=blue:s=864x480:d=3", self.p / "takes" / "s01-v1.mp4")
        t = self.go("pick", "f", "s01", "1", "yes @1; yes @1; no @2 two cups [0.1,0.2,0.3,0.3]", "--by", "picky", code=1)
        self.assertIn("Marked:", t); self.assertTrue((self.p / "faults" / "s01-v1-2s.png").is_file())
        self.assertIn("no marked picture", self.go("pick", "f", "s01", "1", "yes @1; yes @1; no @2 two cups [0.9,0.2,0.3,0.3]", "--by", "picky", code=1))
        d = json.loads((self.p / "project.json").read_text()); d["splits"] = [{"n": 1, "item": "s01", "q": "one cup?", "owner": False, "said": []}]; (self.p / "project.json").write_text(json.dumps(d))
        self.assertIn("not settled", self.go("shoot", "f", "s01", code=1)); ok = ("pick", "f", "s01", "1", "yes @1; yes @1; yes @2", "--by", "picky"); self.assertIn("not settled", self.go(*ok, code=1))
        d["splits"][0]["end"] = "owner"; d["asks"] = [{"n": 1, "split": 1, "q": "x", "blocks": ["s01"]}]; (self.p / "project.json").write_text(json.dumps(d)); self.assertIn("waits for the owner", self.go(*ok, code=1))
        d["asks"][0]["answer"] = "yes"; (self.p / "project.json").write_text(json.dumps(d)); self.go(*ok)
        for by in ("owner: great", "Owner", "owner:"): self.assertIn("--by owner --owner-said", self.go(*ok[:-1], by, code=1))   # their name is never typed
        self.assertIn("nothing at 9", self.go("pick", "f", "s01", "1", "yes @1; yes @1; no @9 cup [0.1,0.2,0.3,0.3]", "--by", "picky", code=1))
        self.go("pick", "f", "s01", "1", "yes @1; yes @1; no @1.5 hand -> claw [0.1,0.2,0.3,0.3].", "--by", "picky", code=1); self.assertTrue((self.p / "faults" / "s01-v1-1.5s.png").is_file())

    def test_a_word_nobody_asked_for(self):
        """Sound in the mouth before or after the line is told with its place, or why it was not compared."""
        from unittest import mock; sys.path.insert(0, str(KIT)); import film
        d = self.p / "sound"; d.mkdir(exist_ok=True); ff("-f", "lavfi", "-i", "sine=300:d=1", d / "L1.flac"); q = self.p / "shots" / "s01.json"; x = {**json.loads(q.read_text("utf-8")), "seconds": 3, "from": 0.2, "line": {"id": "L1", "who": "character/mira", "text": "Yes", "file": "sound/L1.flac", "at": 1.5}}
        def take(burst): ff("-f", "lavfi", "-i", "color=blue:s=96x64:d=4", "-f", "lavfi", "-i", f"aevalsrc='0.2*sin(1900*t)*(between(t,1.5,2.5)+between(t,{burst},{burst}+0.3))+0.001*sin(3000*t)':d=4", self.p / "takes" / "s01-v7.mp4")
        def told(**k): q.write_text(json.dumps({**x, **k}), "utf-8"); return film.unasked("f", "s01", self.p / "takes" / "s01-v7.mp4")
        with mock.patch.object(film, "home", lambda p: self.p):
            take(0.5); self.assertIn("0.50 to 0.80 s", told()); self.assertEqual(told(**{"from": 0.9}), ""); self.assertIn("no line to compare", told(line=None)); self.assertIn("no recording", told(line={**x["line"], "file": "sound/none.flac"})); take(5); self.assertEqual(told(), "")
            (self.p / "takes" / "s01-v7.mp4").write_bytes(b"x"); self.assertIn("not checked", told())

    def test_a_discussion_that_ended_with_no_refuses_its_file(self):
        """The no belongs to the file, not to the shot: copied, renamed or passed again it stays refused, another take is free."""
        sys.path.insert(0, str(KIT)); import gate, story, studio; from unittest import mock; h = self.p; f, f2 = (h / "takes" / f"s01-v{i}.mp4" for i in (1, 2)); ff("-f", "lavfi", "-i", "color=blue:s=864x480:d=3", f); ff("-f", "lavfi", "-i", "color=red:s=864x480:d=3", f2)
        ok = lambda n="1": ("pick", "f", "s01", n, "yes @1; yes @1; yes @2", "--by", "picky"); self.go(*ok()); A, B, T = gate.print_(f), gate.print_(f2), lambda y: f"20{y}-01-01T10:00:00"
        put = lambda *s, asks=(): (h / "project.json").write_text(json.dumps({**json.loads((h / "project.json").read_text()), "splits": [{"n": i, "q": "one cup?", "owner": False, "said": [], "item": "s01", "at": T(20 + i), "of": A, **x} for i, x in enumerate(s, 1)], "asks": list(asks)}))
        def open_():
            with mock.patch.object(gate, "PROJECTS", h.parent), mock.patch.object(story, "PROJECTS", h.parent), mock.patch.object(studio, "PROJECTS", h.parent): return [x for x in gate.points(h.name) if "the discussion about" in x]
        put({"end": "no", "ended": T(30)}); self.assertIn("ended with no", self.go(*ok(), code=1)); self.assertIn("takes/s01-v1.mp4 ended with no", open_()[0]); os.utime(f, (4e9, 4e9)); self.go(*ok(), code=1)   # copied back with a new time
        put({"end": "yes", "ended": T(30)}, {"end": "no", "ended": T(31)}); self.go(*ok(), code=1); put({"end": "no", "ended": T(31)}, {"end": "yes", "ended": T(32), "of": B}); self.go(*ok(), code=1)   # a yes about another file
        put({"end": "no", "ended": T(30)}, {"end": "yes", "ended": T(31)}); self.go(*ok()); self.assertEqual(open_(), []); put({"end": "no", "ended": T(30)}); self.go(*ok("2")); self.assertEqual(open_(), [])
        ask = lambda w: [{"n": 1, "split": 1, "q": "x", "blocks": ["s01"], "answer": w, "answered": T(30)}]; put({"end": "owner", "of": B}, asks=ask("no problem, keep it")); self.assertIn("no plain yes", open_()[0]); put({"end": "owner", "of": B}, asks=ask("yes")); self.assertEqual(open_(), []); put({"end": "owner"}, {"end": "no", "ended": T(29)}, asks=ask("ok but a little shorter")); self.go(*ok(), code=1)
        x = {"splits": [{"n": 1, "item": "s01", "end": "no", "at": T(20)}]}; self.assertIsNone(gate.word(x, "s01", f)); x["splits"][0]["end"] = "yes"; self.assertEqual(gate.word(x, "s01", f), ("yes", T(20))); self.assertIsNone(gate.word(x, "s02", f))   # older than the file note
        self.assertEqual(studio.disputed(h, "s01"), f2); (h / "stills").mkdir(exist_ok=True); (h / "stills" / "a.png").write_bytes(b"x"); self.assertEqual(studio.disputed(h, "s01", "stills/a.png").name, "a.png"); self.assertRaises(studio.No, studio.disputed, h, "s01", "../f/none.png"); self.assertIsNone(studio.disputed(h, "s09"))
        q = h / "shots" / "s01.json"; q.write_text(json.dumps({**json.loads(q.read_text("utf-8")), "still": "stills/a.png"}), "utf-8"); put({"end": "no", "ended": T(30), "of": gate.print_(h / "stills" / "a.png")}); self.assertIn("stills/a.png ended with no", open_()[0]); f.unlink(); f2.unlink(); (h / "shots" / "s01.json").write_text(json.dumps({"id": "s01", "still": "stills/a.png"})); self.assertEqual(studio.disputed(h, "s01").name, "a.png")

    def test_the_owners_word_settles_a_discussion(self):
        ff("-f", "lavfi", "-i", "color=blue:s=864x480:d=3", self.p / "takes" / "s01-v1.mp4"); st = Path(self.env["MEDIA_STATE"]); st.mkdir(exist_ok=True); ok = ("pick", "f", "s01", "1", "yes @1; yes @1; yes @2", "--by", "picky")
        with (st / "jobs.jsonl").open("a") as h: h.write(json.dumps({"id": "zz", "at": "2026-12-28T10:00:00", "tag": "video.make", "size": "1", "seconds": 1, "ok": True, "made": [str((self.p / "takes" / "s01-v1.mp4").resolve())]}) + "\n")
        with (st / "verdicts.jsonl").open("a") as h: h.write(json.dumps({"job": "zz", "pass": False, "why": "two cups", "by": "picky", "at": "2026-12-28T10:01:00"}) + "\n")
        self.assertIn("A second look does not undo", self.go(*ok, code=1)); d = json.loads((self.p / "project.json").read_text())
        d["splits"] = [{"n": 4, "item": "s01", "q": "one cup?", "at": "2026-12-28T10:02:00", "end": "owner", "said": []}]; d["asks"] = [{"n": 1, "split": 4, "q": "s01: one cup?", "blocks": ["s01"], "answer": "no, two"}]; (self.p / "project.json").write_text(json.dumps(d)); self.go(*ok, code=1)
        d["asks"][0].update(split=3, answer="yes"); (self.p / "project.json").write_text(json.dumps(d)); self.go(*ok, code=1); d["asks"][0]["split"] = 4; (self.p / "project.json").write_text(json.dumps(d)); self.go(*ok)

    def test_go(self):
        (self.p / "stills").mkdir(); (self.p / "stills" / "x.png").write_bytes(b"x")
        self.shot("s01", action="{mira} closes her hand", still="stills/not-made.png", first="{mira} sits in {shop}", then="Her hand is closed", line={"id": "L9", "who": "character/mira", "text": "चाय", "file": "sound/L9.flac", "voice": "sound/L1.flac", "at": 0.8})
        self.shot("s02", first="The cup is blue", first_from="stills/x.png")
        t = self.go("go", "f"); self.assertEqual([l.split(": ")[1] for l in t.splitlines()[:-1]], ["s01 line", "s01 first", "s01 last", "s02 first", "no clip yet, picky must pass first", "no clip yet, picky must pass first"])
        for n in ("s01.png", "s01-end.png", "s02.png"):
            ff("-f", "lavfi", "-i", "color=red:s=864x480", "-frames:v", "1", self.p / "stills" / n)
        bad = self.p / "bad.png"; bad.write_bytes(b"x"); sys.path.insert(0, str(KIT)); import media; self.assertIn("damaged", media.ready(["video", "make", str(bad), "--text", "<Picture 1> is it", "--first", str(bad)])[0])
        Y = "yes; yes; yes; yes"; self.assertIn("must pass the picture first", self.go("shoot", "f", "s02", code=1)); self.go("pick", "f", "s02", "first", Y, code=1)
        self.assertIn("fails", self.go("pick", "f", "s01", "last", "yes; yes; no a sixth finger; yes", "--by", "picky", code=1)); g = json.loads((self.p / "shots" / "s01.json").read_text("utf-8")); self.assertTrue("end" not in g and "still" in g)
        g["end"] = "stills/s01-end.png"; (self.p / "shots" / "s01.json").write_text(json.dumps(g), "utf-8")
        for w in (("s01", "first"), ("s01", "last"), ("s02", "first")):
            self.go("pick", "f", *w, Y, "--by", "picky")
        t = self.go("go", "f"); self.assertEqual([l.split(": ")[1] for l in t.splitlines()[:-1]], ["s01 draft 1", "s02 draft 1"])
        self.assertIn("s01: its clip is in the queue", self.go("go", "f"))
        for q in (Path(self.env["MEDIA_STATE"]) / "queue").glob("0*.json"):
            q.write_text(json.dumps({**json.loads(q.read_text("utf-8")), "state": "done"}), "utf-8")
        (self.p / "takes" / "s01-v1.mp4").write_bytes(b"x"); (self.p / "takes" / "s02-v1.mp4").write_bytes(b"x"); self.assertIn("s02: its clip is made", self.go("go", "f"))
        a = (self.p / "stills" / "s01.txt").read_text("utf-8"); self.assertTrue("the character from <Picture 1> and <Picture 2> sits in the place" in a and "<Picture 3>" not in a, a)
        c = [json.loads(f.read_text("utf-8"))["cmd"] for f in sorted((Path(self.env["MEDIA_STATE"]) / "queue").glob("*.json"))]
        self.assertEqual(c[3][:3], ["media.py", "image", "edit"]); self.assertIn("--last", c[4]); self.assertIn("--first", c[5]); self.assertIn("--say", c[4])

    def test_missing_input_is_found_before_the_job(self):
        sys.path.insert(0, str(KIT))
        import engine
        engine._INFO["Save"] = {"input": {"required": {"video": ["VIDEO", {}], "format": ["COMFY_DYNAMICCOMBO_V3", {"options": [{"key": "auto"}, {"key": "mp4"}]}], "fps": ["INT", {"default": 24}]}}}
        self.assertEqual(engine.fill({"1": {"class_type": "Save", "inputs": {"video": ["2", 0]}}})["1"]["inputs"], {"video": ["2", 0], "format": "auto", "fps": 24})
        with self.assertRaisesRegex(engine.EngineError, "'video' is missing"):
            engine.fill({"1": {"class_type": "Save", "inputs": {}}})

    def test_drafts_know_their_job_and_lose_files(self):
        pic = self.p / "a.png"; pic.write_bytes(b"x")
        st = Path(self.env["MEDIA_STATE"]); st.mkdir(exist_ok=True)
        (st / "jobs.jsonl").write_text(json.dumps({"id": "j1", "tag": "image.make", "seed": 4, "settings": {"model": "h3i"}, "made": [str(pic.resolve())]}) + "\n")
        lib = lambda *a, code=0: (r := subprocess.run([sys.executable, "-X", "utf8", str(self.k / "lib.py"), *map(str, a)], capture_output=True, text=True, encoding="utf-8", env=self.env), self.assertEqual(r.returncode, code, r.stdout + r.stderr))[0].stdout
        lib("new", "prop/key", "an old key"); self.assertIn("main side", lib("put", "prop/key", f"main={pic}", f"side={pic}"))
        self.assertIn("image.make h3i seed 4 job j1", lib("show", "prop/key")); self.assertNotIn("side", lib("drop", "prop/key", "side")); lib("drop", "prop/key", "side", code=1)

    def test_a_storyboard_to_print(self):
        ff("-f", "lavfi", "-i", "color=red:s=864x480:r=24:d=3", self.p / "takes" / "s01-v1.mp4"); x = json.loads((self.p / "shots/s01.json").read_text("utf-8")); (self.p / "shots/s01.json").write_text(json.dumps({**x, "take": "takes/s01-v1.mp4", "action": "{mira} lifts <b>it</b>"}), "utf-8")
        t = self.go("board", "f"); self.assertTrue((self.p / "out/f-board.pdf").read_bytes().startswith(b"%PDF")); h = (self.p / "out/f-board.html").read_text("utf-8")
        for w in ("mira lifts &lt;b&gt;it", "\u091a\u093e\u092f", "no picture yet", "2 shots, 4.0 s, page 1 of 1", "background:#f"): self.assertIn(w, h)

    def test_another_shape_follows_who_speaks(self):
        sys.path.insert(0, str(KIT)); import film; from unittest import mock
        for i in ("s01", "s02", "s03"): ff("-f", "lavfi", "-i", "color=red:s=864x480:r=24:d=3", self.p / "takes" / f"{i}-v1.mp4")
        ff("-f", "lavfi", "-i", "color=red:s=480x864:r=24:d=1", "-frames:v", 1, self.p / "tall.png"); two = {"id": "s02", "assets": ["character/mira", "character/tom"], "line": {"who": "character/tom"}}; (self.p / "shots/s02.json").write_text(json.dumps(two)); (self.p / "shots/s03.json").write_text(json.dumps({"id": "s03", "assets": ["place/shop"]}))
        e = {"size": "1344x768", "caption_up": 0.1, "clips": [{"shot": s, "file": f"takes/{s}-v1.mp4", "from": 0, "to": 2, "center": 0.1, "move": {"from": [0, 0, 1], "to": [1, 1, 1.2]}} for s in ("s01", "s02", "s03")] + [{"file": "tall.png", "seconds": 1}, {"card": "#000000", "seconds": 1}]}; (self.p / "edit.json").write_text(json.dumps(e)); asked = []
        def follow(f, what, shape): asked.append((f.name, what, shape)); return [[0, 0.3], [1, 0.7]]
        with mock.patch.object(film, "home", lambda p: self.p), mock.patch.object(film.cutting, "follow", follow), mock.patch.object(film, "pictures", lambda p, s: [("character/mira", "a tall woman", []), ("character/tom", "a small boy in red", [])]):
            f, notes = film.shape("f", "9:16", what={"s03": "red cup"}); n = json.loads(f.read_text()); self.assertEqual([x[1] for x in asked], ["head", "boy", "red cup"]); self.assertEqual((n["size"], n["clips"][0]["center"], "caption_up" in n, "move" in n["clips"][0]), ("768x1344", [[0, 0.3], [1, 0.7]], False, False)); self.assertNotIn("center", n["clips"][3]); self.assertEqual(film.cutting.faults(self.p, n), []); self.assertTrue(any("more than one person" in x for x in notes))
            self.assertRaises(film.No, film.shape, "f", "9:16"); self.assertRaises(film.No, film.shape, "f", "2:1"); self.assertRaises(film.No, film.shape, "f", "1:1", what={"s09": "x"}); self.assertRaises(film.No, film.shape, "f", "16:9"); f, notes = film.shape("f", "1:1"); self.assertTrue(any("nobody in it" in x for x in notes)); self.assertFalse(any("fits more than one" in x for x in notes)); (self.p / "edit-1x1.json").unlink()
        with mock.patch.object(film, "home", lambda p: self.p), mock.patch.object(film.cutting, "follow", follow), mock.patch.object(film, "pictures", lambda p, s: [("character/mira", "an old man", []), ("character/tom", "a young man", [])]): self.assertTrue(any("'man' fits more than one" in x for x in film.shape("f", "1:1")[1]))

    def test_the_script_is_covered(self):
        f = self.p / "script.md"; w = lambda more="", l="| L1 | 1 | Mira | \u091a\u093e\u092f\u0964 |": f.write_text(f"## Mira (id: mira)\n## Shop (id: tea-shop)\n\n| Line | Shot | Speaker | Hindi |\n|---|---|---|---|\n{l}\n\n| Shot | Seconds | Time | Action |\n|---|---|---|---|\n| 1 | 2 | 0-2 | she lifts it |\n| 2 | 2 | 2-4 | she waits |\n{more}", "utf-8")
        w(); self.assertIn("compared: 1 lines, 2 shots, 2 names: nothing is missing", self.go("covered", "f"))
        w("| 2b | 3 | 4-7 | a drop falls down |\n\nA key (id: brass-key)\n", "| L1 | 1 | Ravi | \u091a\u093e\u092f |\n| L2 | 2 | Mira | one two three |"); t = self.go("covered", "f", code=1)
        for x in ("line L2 (Mira) is in no shot: one two three", "Ravi in the script", "shot 2b of the plan does not exist", "brass-key: named"): self.assertIn(x, t)
        w(l="| L1 | 1 | Mira | \u092a\u093e\u0928\u0940 |"); self.assertIn("other words", self.go("covered", "f", code=1)); w()
        ff("-f", "lavfi", "-i", "color=red:s=320x192:r=24:d=3", self.p / "takes" / "s01-v1.mp4"); (self.p / "edit.json").write_text(json.dumps({"size": "320x192", "clips": [{"shot": "s01", "file": "takes/s01-v1.mp4", "from": 0, "to": 2, "db": -99}], "sounds": []}))
        t = self.go("covered", "f", code=1); self.assertIn("s02: not in edit.json", t); self.assertIn("line L1: nobody says it", t); self.assertNotIn("no such file", t)
        x = json.loads((self.p / "edit.json").read_text()); x["clips"].append({"shot": "s02", "file": "takes/s02-v9.mp4", "from": 0, "to": 2}); (self.p / "edit.json").write_text(json.dumps(x)); self.assertIn("takes/s02-v9.mp4: in edit.json, but there is no such file", self.go("covered", "f", code=1))

    def test_covered_never_says_all_there_without_looking(self):
        f = self.p / "script.md"; go = lambda t, *a, code=0: (f.write_text(t, "utf-8"), self.go("covered", "f", *a, code=code))[1]; say = "| Line | Speaker | Words |\n|---|---|---|\n"; plan = "| Shot | Action |\n|---|---|\n"; tea = "\u091a\u093e\u092f"
        self.assertIn("NOTHING COMPARED", go("A story without a table.", code=1)); self.assertIn("shot 9 of the plan", go(plan + "| 1 | x |\n| 9 | x |\n", code=1)); go(plan + "| 1 | x |\n", "rel", code=1)
        self.assertIn("NOT compared", go(plan + "| **1-2** | both |\n")); self.assertIn("shot 3 of", go(plan + "| 1-3 | all |\n", code=1)); self.assertIn("shot B1 of", go(plan + "| s01 | x |\n| B1 | y |\n", code=1))
        t = go(say + f"| **L1** | \u092e\u0940\u0930\u093e | {tea} |\n"); self.assertIn("the same person?", t); self.assertNotIn("same person", go(f"### \u092e\u0940\u0930\u093e (id: mira)\n\n" + say + f"| L1 | \u092e\u0940\u0930\u093e | {tea} |\n"))
        self.assertIn("mi: named", go(f"Mi (id: mi)\n\n" + plan + "| 1 | x |\n", code=1)); self.assertIn("is it place/shop?", go(f"Shop (id: tea-shop)\n\n" + plan + "| 1 | x |\n"))
        import film; self.assertNotEqual(film.letters("\u0995\u09bf \u0996\u09be\u09ac\u09c7"), film.letters("\u0995\u09c0 \u0996\u09be\u09ac\u09cb")); k = film.shot_key; self.assertEqual(k("sc1-s01"), ("sc", 1, 1)); self.assertEqual(len({k(x) for x in ("s01", "1", "Shot 1", "sh_001")}), 1); self.assertEqual(len({k(x) for x in ("1", "1b", "A1", "B1", "street-1", "kitchen-1", "s01-wide", "s01-close", "\u0938\u0940\u0928 1")}), 9)
        self.assertIn("shot B1 of", go(plan + "| B1-B2 | x |\n", code=1)); self.assertIn("compared: 2 shots", go(plan + "| s01\u2013s02 | x |\n")); go(plan + "| 1 (2 takes) | x |\n"); self.assertIn("shot 1b of", go(plan + "| 1a-1c | x |\n", code=1)); self.assertIn("ghost-key: named", go("Mira (id: mira) gives Tom the key (id: ghost-key)\n\n" + plan + "| 1 | x |\n", code=1))
        long_ = "one two three four"; x = json.loads((self.p / "shots/s01.json").read_text("utf-8")); x["line"].update(text=long_, who="narrator"); (self.p / "shots/s01.json").write_text(json.dumps(x), "utf-8"); ff("-f", "lavfi", "-i", "sine=r=48000:d=2", self.p / "sound/L1.flac"); ff("-f", "lavfi", "-i", "color=red:s=320x192:r=24:d=4", self.p / "takes/s01-v1.mp4")
        def cut(name, a, b, **more): (self.p / f"{name}.json").write_text(json.dumps({"size": "320x192", "clips": [{"shot": "s01", "file": "takes/s01-v1.mp4", "from": a, "to": b, "db": 0}, {"shot": "s02", "card": "#000000", "seconds": 1}], **more})); return go(say + f"| L1 | narrator | {long_} |\n", name, code=int(name.startswith("x")))
        self.assertIn("cut off in xa.json", cut("xa", 0, x["line"]["at"] + 1)); self.assertNotIn("MISSING", cut("ok", 0, 4)); s = {"file": "sound/L1.flac", "at": 0, "text": long_}
        self.assertIn("before its last word", cut("xb", 3.5, 4, sounds=[{**s, "seconds": 1}])); self.assertIn("before its last word", cut("xc", 3.5, 4, sounds=[s])); self.assertNotIn("MISSING", cut("fine", 3, 4, sounds=[s]))
        self.assertIn("nobody says it", cut("xe", 3.5, 4, sounds=[{**s, "db": -99}])); two = lambda b: [{**s, "seconds": 0.5}, {**s, "at": 0.5, "from": b}]; self.assertIn("is not heard", cut("xf", 1, 4, sounds=two(1.2))); self.assertNotIn("MISSING", cut("fine2", 1, 4, sounds=two(0.5)))
        self.assertNotIn("MISSING", cut("fine3", 0, 4, clips=[{"shot": "s01", "file": "takes/s01-v1.mp4", "from": 0, "to": y - 0.4, "db": 0, "into": "dissolve", "into_s": 1}, {"shot": "s02", "card": "#000000", "seconds": 3}]) if (y := x["line"]["at"] + 2) else "")
        self.assertIn("compared: 1 shots", go(plan + "| \u0936\u0949\u091f 1 | x |\n| - | y |\n")); self.assertIn("after its first word", cut("xd", 0.1, 0.2, sounds=[{**s, "from": 0.6}])); y = x["line"]["at"]; self.assertNotIn("MISSING", cut("ok-cut", 0, y + 1, clips=[{"shot": "s01", "file": "takes/s01-v1.mp4", "from": 0, "to": y + 1, "db": 0, "late": 1.1}, {"shot": "s02", "card": "#000000", "seconds": 2}]))
        (self.p / "lines").mkdir(exist_ok=True); (self.p / "lines/en.json").write_text('{"L1": "uno dos"}'); [self.assertNotIn("MISSING", cut(n, 3, 4, sounds=[{**s, "text": "uno dos"}])) for n in ("ok-en", "ok-en-9x16", "ok-9x16-en")]; self.assertIn("narrator: one two", (self.go("board", "f"), (self.p / "out/f-board.html").read_text("utf-8"))[1])

    def test_a_sigh_is_said_and_not_written(self):
        l = {"id": "L1", "who": "character/mira", "text": "\u091a\u093e\u092f", "language": "Hindi", "file": "sound/L1.flac", "at": 0.8}
        for say, want in (("[sigh] \u091a\u093e\u092f", None), ("[crying] \u091a\u093e\u092f", "aloud"), ("[sigh] tea", "other words")):
            self.shot("s01", after={"cup": "full"}, line={**l, "say": say}); t = self.go("lint", "f", code=1 if want else 0); self.assertIn(want or "OK", t)
        self.shot("s01", after={"cup": "full"}, line={**l, "text": "[sigh] \u091a\u093e\u092f"}); self.assertIn("put it into", self.go("lint", "f", code=1))

    def test_deliver(self):
        for i, c in (("s01", "red"), ("s02", "blue")): ff("-f", "lavfi", "-i", f"testsrc2=s=320x192:r=24:d=3", "-f", "lavfi", "-i", "sine=f=400:r=48000:d=3", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-metadata", 'prompt={"1":{"class_type":"X"}}', "-movflags", "use_metadata_tags", self.p / "takes" / f"{i}-v1.mp4")
        e = {"size": "320x192", "clips": [{"shot": s, "file": f"takes/{s}-v1.mp4", "from": 0.5, "to": 2.5, "db": -99 if s == "s01" else -6} for s in ("s01", "s02")], "sounds": [{"file": "sound/L1.flac", "at": 0.3, "text": "\u091a\u093e\u092f"}], "titles": [{"kind": "title", "text": "F", "at": 2.2, "to": 3.5}]}
        f = self.p / "edit.json"; f.write_text(json.dumps(e), "utf-8"); self.go("deliver", "f", code=1); subprocess.run([sys.executable, "-X", "utf8", str(self.k / "film.py"), "cut", "f"], capture_output=True, env=self.env)
        c = self.p / "out" / "f-v1.mp4.cut.json"; k = json.loads(c.read_text("utf-8")); k["found"] = [["HARD", "a planted fault"]]; c.write_text(json.dumps(k)); self.go("deliver", "f", code=1); k["found"] = []; c.write_text(json.dumps(k))
        t = self.go("deliver", "f", code=1); self.assertIn("not said yes to: script", t); self.assertIn("nobody has passed a take", t)
        pj = self.p / "project.json"; d = json.loads(pj.read_text("utf-8")); d["gates_off"] = ["script", "design", "storyboard", "rough", "final"]; d["faults"] = [{"n": 1, "text": "cup jumps", "fixed": False}]; pj.write_text(json.dumps(d), "utf-8")
        for s in ("s01", "s02"): g = self.p / "shots" / f"{s}.json"; g.write_text(json.dumps({**json.loads(g.read_text("utf-8")), "take": f"takes/{s}-v1.mp4"}), "utf-8")
        self.assertIn("fault 1 is open", self.go("deliver", "f", code=1)); d["faults"] = []; d["rules"] = ["no red"]; pj.write_text(json.dumps(d), "utf-8")
        self.assertIn("nobody has judged", self.go("deliver", "f", code=1))
        five, three = "concept +1 @0:01 a; emotion {} b; craft {} @3 c; new 0 d; stays 0 e", ("--strong", "@0:01 a; @2 b; @0:03 c", "--unseen", "accent", "--by", "picky")
        say = lambda m, *x, code=1: self.go("verdict", "f", m, *x, code=code)
        good = five.format("0", "+1"); say(good, *three[:-2]); say(good.replace("@3", "@9"), *three); say(good.replace("; stays 0 e", ""), *three); say(good, *three[:3], " ", *three[4:]); say(good.replace(" c;", ";"), *three)
        for who in ("cutty", "owner", "", "critics"): say(good, *three[:-1], who)
        self.assertIn("R1: no red", say(good, *three)); three += ("--rules", "R1 no @0:01 the wall"); self.assertIn("breaks the owner's rule", say(good, *three)); shutil.rmtree(self.p / "out" / "x", ignore_errors=True); [x.unlink() for x in (self.p / "out").glob("*.verdict.json")]; three = (*three[:-1], "R1 yes @0:01 the wall is blue")
        for said in ("not yet", "no, the end is bad", " ", ""): self.go("verdict", "f", "--owner-said", said, code=1)
        self.go("verdict", "f", "edit", good, *three, "--owner-said", "yes", code=1)
        self.assertFalse(list((self.p / "out").glob("*.verdict.json")))   # an unfinished answer is not kept
        for m, x, why in ((five.format("0", "0"), three, "sum is +1"), (five.format("-1 weak", "+1"), three, "emotion is weak"), (good, ("--strong", "@1 a; @0:01 b; @3 c", *three[2:]), "three strengths")):
            self.assertIn(why, say(m, *x)); self.go("deliver", "f", code=1)
        self.assertIn("Judged before: refused, refused, refused", say(good, *three, code=0))
        t = self.go("deliver", "f"); d = self.p / "out" / "f-v1"; self.assertEqual(sorted(x.name for x in d.iterdir()), ["captions.srt", "effects.flac", "master.mkv", "phone.mp4", "voice.flac", "web.mp4"], t); self.assertIn("music: nothing", t)
        tags = lambda x: subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format_tags:stream_tags", "-of", "json", str(x)], capture_output=True, text=True).stdout
        self.assertIn("class_type", tags(self.p / "takes" / "s01-v1.mp4"))
        for x in d.iterdir():
            self.assertNotIn("class_type", tags(x), x.name)
            if x.suffix in (".mp4", ".mkv"): self.assertIn("Made with AI", tags(x), x.name)
        kinds = lambda x: subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type", "-of", "csv=p=0", str(d / x)], capture_output=True, text=True).stdout.split(); self.assertEqual(sorted(kinds("web.mp4")), ["audio", "subtitle", "video"]); self.assertEqual(sorted(kinds("master.mkv")), ["audio", "video"])
        head = (d / "web.mp4").read_bytes(); self.assertLess(head.index(b"moov"), head.index(b"mdat")); self.go("deliver", "f", code=1); shutil.rmtree(d); f.write_text(json.dumps({**e, "close": 0.5}), "utf-8"); self.go("deliver", "f", code=1)
        mute = {"size": "320x192", "clips": [{**c, "db": -99} for c in e["clips"]], "silent": True}; (self.p / "mute.json").write_text(json.dumps(mute), "utf-8"); self.assertNotIn("silent", self.go("cut", "f", "mute").replace("--silent", "")); (self.p / "out" / "f-mute.gu.srt").write_text("1\n00:00:00,000 --> 00:00:01,000\nx\n", "utf-8"); self.go("deliver", "f", "mute", code=1); self.assertIn("unconfirmed", self.go("verdict", "f", "mute", "--owner-said", "yes, good")); self.go("deliver", "f", "mute")
        self.assertIn("guj", subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream_tags=language", "-of", "csv=p=0", str(self.p / "out" / "f-mute-v1" / "phone.mp4")], capture_output=True, text=True).stdout)

    def test_cut(self):
        for i, src in (("s01-v1", "color=red"), ("s01-v2", "testsrc2"), ("s02-v1", "mandelbrot")):
            ff("-f", "lavfi", "-i", f"{src}{'=' if '=' not in src else ':'}s=864x480:r=24", "-f", "lavfi", "-i", "anoisesrc=a=0.02:r=32000", "-t", "3", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", self.p / "takes" / f"{i}.mp4")
        for s, t in (("s01", "s01-v2"), ("s02", "s02-v1")):
            f = self.p / "shots" / f"{s}.json"; f.write_text(json.dumps({**json.loads(f.read_text("utf-8")), "take": f"takes/{t}.mp4"}, ensure_ascii=False), "utf-8")
        self.go("start", "f"); self.go("start", "f", code=1)
        e = json.loads((self.p / "edit.json").read_text("utf-8"))
        self.assertEqual((e["clips"][0]["file"], e["sounds"][0]["at"]), ("takes/s01-v2.mp4", 0.3))
        e["sounds"][0].pop("text"); e["sounds"].append({"file": "sound/L1.flac", "at": 2.5, "db": -3, "loop_to": 4}); (self.p / "edit.json").write_text(json.dumps(e))
        self.go("cut", "f"); self.go("cut", "f")
        q = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(self.p / "out" / "f-v2.mp4")], capture_output=True, text=True).stdout)
        self.assertAlmostEqual(float(q["format"]["duration"]), 4.0, delta=0.06)
        self.assertEqual((q["streams"][0]["width"], q["streams"][0]["height"]), (1344, 768))
        self.assertEqual(sorted(f.name for f in (self.p / "out").glob("*.mkv")), [])
        e["clips"][0]["to"] = 9; (self.p / "edit.json").write_text(json.dumps(e)); self.assertIn("the cut wants 9", self.go("cut", "f", code=1))

    def test_the_music_of_a_cut_as_a_table(self):
        (self.p / "edit.json").write_text(json.dumps({"clips": [{"card": "#000000", "seconds": 6}], "sounds": [{"file": "sound/L1.flac", "at": 4, "part": "music", "loop_to": 9, "note": "theme B"}, {"file": "sound/L1.flac", "at": 1, "duck": -3}, {"file": "sound/L1.flac", "at": 0, "text": "a"}]}))
        t = self.go("cues", "f"); self.assertIn("1  1.0 to 2.0 s", t); self.assertIn("2  4.0 to 6.0 s", t)   # by time, never past the end, no voice
        self.assertIn("theme B", (self.p / "out" / "edit-cues.csv").read_text("utf-8-sig"))

    def test_the_manner_of_a_series_reaches_each_new_draft(self):
        d = self.p.parent / "s"; d.mkdir(); w = "The camera stands at a child's height, one lamp, soft browns"
        (d / "series.json").write_text(json.dumps({"manner": w, "episodes": [{"project": "f"}]})); self.assertIn(w, self.go("prompt", "f", "s01"))
        self.shot("s03", take="takes/s03-v1.mp4"); (self.p / "takes" / "s03-v1.txt").write_text("an older draft"); self.assertNotIn(w, self.go("prompt", "f", "s03"))   # a final keeps its words
        (d / "series.json").write_text(json.dumps({"manner": w, "episodes": []})); self.assertNotIn(w, self.go("prompt", "f", "s01"))

    def test_animatic_without_a_clip_or_a_line(self):
        (self.p / "stills").mkdir(); ff("-f", "lavfi", "-i", "testsrc2=s=864x480", "-frames:v", "1", self.p / "stills" / "a.png"); self.shot("s01", still="stills/a.png"); self.shot("s02")
        t = self.go("animatic", "f"); self.assertIn("LOOK", t); self.assertNotIn("HARD", t); e = json.loads((self.p / "animatic.json").read_text("utf-8")); self.assertEqual([("card" in c, c["seconds"]) for c in e["clips"]], [(False, 2), (True, 2)])
        self.assertEqual([x.name for x in (self.p / "out").glob("*") if x.suffix in (".graph", ".ass", ".mkv")], [])
        (self.p / "edit.json").write_text(json.dumps(e)); self.assertIn("HARD the sound is silent", self.go("cut", "f", code=1))   # only a plan may be silent

    def test_another_language(self):
        for i in ("s01", "s02"):
            ff("-f", "lavfi", "-i", "color=red:s=320x180:r=24", "-f", "lavfi", "-i", "sine=r=48000", "-t", "3", "-pix_fmt", "yuv420p", self.p / "takes" / f"{i}-v1.mp4")
        L = lambda i, t: {"id": i, "who": "character/mira", "text": t, "file": "sound/L1.flac" if i == "L1" else "sound/L2.flac", "at": 0.8, "voice": "sound/L1.flac"}; shutil.copy(self.p / "sound" / "L1.flac", self.p / "sound" / "L2.flac")
        self.shot("s01", take="takes/s01-v1.mp4", line=L("L1", "चाय")); self.shot("s02", take="takes/s02-v1.mp4", line=L("L2", "पानी")); self.go("start", "f"); e = json.loads((self.p / "edit.json").read_text("utf-8")); e["sounds"].pop(); e["clips"][1]["db"] = 0; (self.p / "edit.json").write_text(json.dumps(e))
        self.assertIn('{"L1": "चाय", "L2": "पानी"}', self.go("subs", "f", "en", code=1)); (self.p / "lines").mkdir(); W = lambda **k: (self.p / "lines" / "en.json").write_text(json.dumps(k))
        W(L1="Tea"); self.assertIn("no text for L2", self.go("subs", "f", "en", code=1)); W(L1="Tea", L2="Water " * 30); self.assertIn("shorter words", self.go("subs", "f", "en")); W(L1="Tea", L2="Water"); self.go("subs", "f", "en")
        s = (self.p / "out" / "f.en.srt").read_text("utf-8"); self.assertIn("00:00:00,300 --> 00:00:01,300\nTea", s); self.assertIn("00:00:02,300", s)
        self.assertIn("2 recordings in the queue", self.go("dub", "f", "en")); self.assertIn("0 recordings", self.go("dub", "f", "en")); self.assertFalse((self.p / "edit-en.json").exists())
        c = [json.loads(f.read_text("utf-8")) for f in sorted((Path(self.env["MEDIA_STATE"]) / "queue").glob("*.json"))]; self.assertEqual([x["cmd"][x["cmd"].index("--text") + 1] for x in c], ["Tea", "Water"])
        ff("-f", "lavfi", "-i", "sine=r=48000:d=1.8", self.p / "sound" / "L1.en.flac"); ff("-f", "lavfi", "-i", "sine=r=48000:d=3", self.p / "sound" / "L2.en.flac"); self.assertIn("L2: the en line takes 3.0 s and has 1.6", self.go("dub", "f", "en", code=1))
        ff("-f", "lavfi", "-i", "sine=r=48000:d=1.2", self.p / "sound" / "L2.en.flac"); t = self.go("dub", "f", "en"); self.assertIn("s02: its own sound is off", t); n = json.loads((self.p / "edit-en.json").read_text("utf-8")); self.assertEqual([(x["text"], x["at"]) for x in n["sounds"]], [("Tea", 0.3), ("Water", 2.3)]); self.assertEqual(n["clips"][1]["db"], -99)

    def test_short_is_vertical(self):
        code = "import film; print(film.size('f', True), film.size('f', False))"
        go = lambda: subprocess.run([sys.executable, "-X", "utf8", "-c", code], cwd=self.k, env=self.env, capture_output=True, text=True).stdout.split()
        self.assertEqual(go(), ["1344x768", "864x480"])
        d = json.loads((self.p / "project.json").read_text())
        (self.p / "project.json").write_text(json.dumps({**d, "kind": "short"}))
        self.assertEqual(go(), ["768x1344", "480x864"])


if __name__ == "__main__":
    unittest.main()
