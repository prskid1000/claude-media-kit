"""Library, productions, lessons and the guard on a throwaway root. Run: python -X utf8 test_studio.py"""
import hashlib, json, os, re, shutil, stat, subprocess, sys, tempfile, time, unittest
os.environ["MEDIA_PORT"] = "1"   # never the real ComfyUI
from pathlib import Path
K = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(K))
import lib   # noqa: E402


class T(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.r = Path(self.t.name)
        self.env = {**os.environ, "MEDIA_ROOT": str(self.r), "MEDIA_STATE": str(self.r / "state")}
        (self.r / "p.png").write_bytes(b"one"); (self.r / "q.png").write_bytes(b"two")

    def tearDown(self):
        for f in self.r.rglob("*"):
            f.chmod(stat.S_IWRITE)
        self.t.cleanup()

    def go(self, script, *a, code=0, stdin=""):
        r = subprocess.run([sys.executable, "-X", "utf8", str(K / script), *a], env=self.env, capture_output=True, text=True, encoding="utf-8", input=stdin)
        self.assertEqual(r.returncode, code, r.stdout + r.stderr)
        return r.stdout + r.stderr

    def mira(self):
        self.go("lib.py", "new", "character/mira", "short black hair")
        p = self.r / "p.png"
        self.go("lib.py", "put", "character/mira", f"face={p}", f"front={p}", f"side={p}", f"back={p}")

    def ok(self):
        self.go("lib.py", "rights", "character/mira", "clear", "--closest", "none", "--why", "looked")
        return self.go("lib.py", "approve", "character/mira", "--owner-said", "yes")

    def test_approval_rules(self):
        self.go("lib.py", "new", "character/mira", "x")
        self.assertIn("still needs", self.go("lib.py", "approve", "character/mira", "--owner-said", "yes", code=1))
        self.go("lib.py", "new", "character/mira", "x", code=1)
        self.go("lib.py", "new", "character/Mira Two", "x", code=1)
        p = self.r / "p.png"
        self.go("lib.py", "put", "character/mira", f"face={p}", f"front={p}", f"side={p}", f"back={p}")
        self.assertIn("rights", self.go("lib.py", "approve", "character/mira", "--owner-said", "yes", code=1))
        self.go("lib.py", "rights", "character/mira", "change", "--closest", "X", "--why", "same hat")
        self.assertIn("same hat", self.go("lib.py", "approve", "character/mira", "--owner-said", "yes", code=1))
        self.go("lib.py", "rights", "character/mira", "clear", "--closest", "none", "--why", "ok")
        self.go("lib.py", "approve", "character/mira", code=1)
        self.go("lib.py", "put", "character/mira", f"face={self.r / 'q.png'}")      # changed after the answer
        self.assertIn("exact draft", self.go("lib.py", "approve", "character/mira", "--owner-said", "yes", code=1))
        self.assertIn("@1 approved", self.ok())

    def test_the_crew_approves_only_in_its_mode(self):
        by = lambda i="character/mira", *o, **k: self.go("lib.py", "approve", i, "--by", "picky", *o, **k)
        mode = lambda m: self.go("conf.py", "set", "approval.mode", m, "--owner-said", "the crew decides all of it")
        st = self.r / "state"; st.mkdir(exist_ok=True)
        def log(f, tag):
            with (st / "jobs.jsonl").open("a") as h:
                h.write(json.dumps({"id": tag, "tag": tag, "made": [str((self.r / f).resolve())]}) + "\n")
            with (st / "made.jsonl").open("a") as h:
                h.write(json.dumps({"job": tag, "sha": [hashlib.sha256((self.r / f).read_bytes()).hexdigest()]}) + "\n")
        self.go("conf.py", "set", "approval.mode", "crew", "--owner-said", "the crew decides", code=1)   # nobody wrote that
        (st / "owner.jsonl").write_text('{"text":"no, not yet"}\n{"text":"ok, the crew decides all of it"}\n{"text":"do not let the crew decide that"}\n')
        for t in ("ok . .", "all of it", "let the crew decide that"):
            self.go("conf.py", "set", "approval.mode", "crew", "--owner-said", t, code=1)
        self.go("conf.py", "set", "approval.mode", "crew", "--owner-said", "no, not yet", code=1)
        self.mira(); r = lambda l: self.go("lib.py", "rights", "character/mira", l, "--closest", "none", "--why", "looked")
        r("clear"); self.assertIn("only the owner approves", by(code=1))
        mode("crew"); self.assertIn("own work", self.go("lib.py", "approve", "character/mira", "--by", "arty", code=1)); by("character/mira", "--owner-said", "yes", code=1); by("character/mira", "--test", code=1)
        r("look"); self.assertIn("for the owner", by(code=1)); r("clear"); self.assertIn("unknown", by(code=1)); log("p.png", "image.make"); self.go("lib.py", "drop", "character/mira", "face", "front", "side", "back"); p = self.r / "p.png"; self.go("lib.py", "put", "character/mira", f"face={p}", f"front={p}", f"side={p}", f"back={p}"); r("clear"); self.assertIn("@1 approved", by())
        v = json.loads((self.r / "library/characters/mira/asset.json").read_text("utf-8"))["versions"]["1"]
        self.assertEqual(v["passed_by"], "picky"); self.assertNotIn("owner_said", v)
        self.go("lib.py", "new", "voice/a", "warm"); self.go("lib.py", "put", "voice/a", f"sample={self.r / 'q.png'}"); self.go("lib.py", "set", "voice/a", "consent=my uncle, he said yes")
        self.go("lib.py", "rights", "voice/a", "clear", "--closest", "none", "--why", "ok"); self.assertIn("real person", by("voice/a", code=1))
        self.go("lib.py", "set", "voice/a", "consent=designed"); self.go("lib.py", "rights", "voice/a", "clear", "--closest", "none", "--why", "ok"); self.assertIn("real person", by("voice/a", code=1))   # a label alone changes nothing
        self.go("lib.py", "set", "voice/a", 'made_by={"sample":"voice.design"}', code=1)
        log("q.png", "voice.design"); self.go("lib.py", "put", "voice/a", f"sample={self.r / 'q.png'}"); self.go("lib.py", "rights", "voice/a", "clear", "--closest", "none", "--why", "ok"); by("voice/a")
        mode("full"); self.go("conf.py", "set", "approval.mode", "crew", "--owner-said", "crew", code=1); self.go("conf.py", "set", "learn.owner", "false", "--owner-said", "x"); self.go("conf.py", "set", "approval.mode", "crew", "--owner-said", "all of it yours", code=1)

    def test_a_retouched_photo_stays_a_photo(self):
        from PIL import Image
        st = self.r / "state"; st.mkdir(exist_ok=True); self.env["MEDIA_NO_SERVE"] = "1"
        photo, ours, lay = self.r / "photo.png", self.r / "ours.png", self.r / "lay.json"
        Image.effect_noise((64, 64), 60).convert("RGB").save(photo); Image.effect_noise((64, 64), 60).convert("RGB").save(ours)
        (st / "jobs.jsonl").write_text('{"tag":"voice.clone"}\n{"id":"j1","tag":"image.make"}\n')   # a line of the first day without an id once stopped every approval
        (st / "made.jsonl").write_text(json.dumps({"job": "j1", "sha": [hashlib.sha256(ours.read_bytes()).hexdigest()]}) + "\n")
        do = lambda verb, f, *o: Path(self.go("media.py", "image", verb, str(f), *o).splitlines()[0])
        kind = lambda f: subprocess.run([sys.executable, "-X", "utf8", "-c", "import lib,sys; print(lib.proven(sys.argv[1]))", str(f)], cwd=K, env=self.env, capture_output=True, text=True).stdout.strip()
        good = do("invert", ours, "--out", str(self.r / "g1")); bad = do("invert", photo, "--out", str(self.r / "b1"))
        self.assertEqual((kind(ours), kind(photo), kind(good), kind(bad)), ("image.make", "unknown", "image.invert", "unknown"))
        self.assertEqual(kind(do("mask-edit", bad, "--grow", "1", "--out", str(self.r / "b2"))), "unknown")   # not at the second step either
        self.assertEqual(kind(do("recolour", good, "--mask", str(photo), "--color", "#2060c0", "--out", str(self.r / "b3"))), "unknown")   # nor through an option
        for f, want in ((ours, "image.layers"), (photo, "unknown")):
            lay.write_text(json.dumps([{"file": str(good)}, {"file": f.name, "at": "4,4", "width": 20}]))
            self.assertEqual(kind(do("layers", lay, "--size", "64x64", "--out", str(self.r / f"l-{f.stem}"))), want)   # nor from inside a list
        sys.path.insert(0, str(K)); import media, engine; from types import SimpleNamespace as N
        sub = self.r / "pics dir"; sub.mkdir(); here = lambda n, f=photo: Path(shutil.copy(f, self.r / n)); it = engine.sha(photo)
        here("music.flac"); jp, dat, txt, odd = here("x.jfif"), here("x.dat"), here("x.txt"), shutil.copy(photo, sub / "a b.png"); lst = self.r / "l.txt"; lst.write_text(json.dumps([{"file": "x.jfif"}])); (self.r / "in").mkdir(); shutil.copy(photo, self.r / "in/deep.png")
        ppm = self.r / "p.txt"; ppm.write_text("P3 1 1 255 1 2 3"); note = self.r / "n.txt"; note.write_text("a quiet lake, x=3")
        took = lambda src=(), **k: media.sources(N(**{"kind": "image", "verb": "x", "out": str(photo), **k}), [Path(f) for f in src])
        for k in ({"src": [jp]}, {"src": [dat]}, {"src": [txt]}, {"mask": str(jp)}, {"layer": [f"file={odd} at=0,0 mask={ours}"]}, {"do": f"recolour --mask={photo} --color red"}, {"do": f'layers --layer "file={jp} at=1,1"'}, {"do": f'match --to="{odd}"'},
                  {"text": "@" + str(lst)}, {"files": [str(lst)]}, {"start": str(sub)}, {"folder": str(sub)}, {"start": str(self.r / "in"), "verb": "batch"}, {"start": str(self.r), "verb": "twins"}, {"put": f"don't={jp}"},
                  {"src": [ours], "verb": "no-voices"}, {"text": json.dumps({str(jp): 1})}):
            self.assertIn(it, took(**k), k)
        self.assertEqual(took(text="a red lake at=dawn", src=[note], verb="in", what="warm", size="64x64"), []); self.assertNotIn(it, took(start=str(self.r / "none"), verb="batch"))
        self.assertEqual(took(src=[ppm]), [engine.sha(ppm)]); self.assertEqual(took(src=[self.r / "gone.png"]), ["?"])   # letters can be a picture; what is gone is unknown
        t = time.time(); took(text="a woman walks, slow and tired, k=v " * 600); took(text=" " * 2_000_000 + "x y"); took(text=json.dumps([{"word": f"w{i}", "at": i} for i in range(12000)])); self.assertLess(time.time() - t, 8)

    def test_agents_of_a_session_opened_above_the_folder(self):
        slug = lambda p: re.sub(r"[^A-Za-z0-9]", "-", str(p)); base = self.r / "home/.claude/projects" / slug(self.r.parent)
        for n, text in (("a", str(self.r / ".claude")), ("b", "another project")):
            d = base / n / "subagents"; d.mkdir(parents=True); (base / f"{n}.jsonl").write_text(json.dumps({"type": "user", "message": {"content": text}}))
            (d / "agent-1.meta.json").write_text(json.dumps({"agentType": "general-purpose", "description": f"Repair film {n}"}))
            (d / "agent-1.jsonl").write_text(json.dumps({"type": "user", "message": {"content": f"order {n}"}}) + "\n" + json.dumps({"type": "assistant", "message": {"content": [{"type": "text", "text": "done"}]}}) + "\n")
        self.env.update(USERPROFILE=str(self.r / "home"), HOME=str(self.r / "home"))
        out = self.go("studio.py", "crew"); self.assertIn("Repair film a", out); self.assertNotIn("film b", out)
        self.assertIn("order a", self.go("studio.py", "handover", "film a")); self.go("studio.py", "handover", "film b", code=1)
        (base / "a/subagents/agent-2.meta.json").write_text(json.dumps({"agentType": "scripty", "description": "x"})); (base / "a/subagents/agent-2.jsonl").write_text(json.dumps({"type": "user", "message": {"content": "order of scripty"}}) + "\n")
        (base / "a/subagents/agent-1.meta.json").write_text(json.dumps({"agentType": "picky", "description": "Judge scripty script"})); os.utime(base / "a/subagents/agent-2.jsonl", (time.time() - 60,) * 2)
        self.assertIn("order of scripty", self.go("studio.py", "handover", "scripty"))   # the role itself first

    def test_voice_needs_consent(self):
        self.go("lib.py", "new", "voice/a", "warm"); self.go("lib.py", "put", "voice/a", f"sample={self.r / 'p.png'}")
        self.go("lib.py", "rights", "voice/a", "clear", "--closest", "none", "--why", "ok")
        self.assertIn("consent", self.go("lib.py", "approve", "voice/a", "--owner-said", "yes", code=1))

    def test_new_version_keeps_the_old_and_lists_impact(self):
        self.mira(); self.ok()
        self.go("studio.py", "new", "film", "sea", "a film"); self.go("studio.py", "pin", "sea", "character/mira@1")
        s = self.r / "projects/sea/shots"; s.mkdir(exist_ok=True)
        (s / "s01.json").write_text('{"assets":["character/mira"]}'); (s / "s02.json").write_text('{"assets":[]}')
        self.assertEqual(self.go("lib.py", "impact", "character/mira"), "")
        self.go("lib.py", "put", "character/mira", f"front={self.r / 'q.png'}")
        self.assertIn("still uses @1 in 1 shots", self.ok())
        out = self.go("lib.py", "impact", "character/mira")
        self.assertIn("s01", out); self.assertNotIn("s02", out)
        self.assertEqual((self.r / "library/characters/mira/v001/front.png").read_bytes(), b"one")
        self.assertEqual((self.r / "library/characters/mira/v002/front.png").read_bytes(), b"two")
        self.assertIn("library OK", self.go("lib.py", "check"))
        f = self.r / "library/characters/mira/v001/front.png"; f.chmod(stat.S_IWRITE); f.write_bytes(b"bad")
        self.assertIn("mira@1: front.png changed", self.go("lib.py", "check", code=1))

    def test_production_and_hooks(self):
        self.go("studio.py", "new", "film", "sea", "a film")
        g = lambda *a, **k: self.go("studio.py", *a, **k); S = lib.Shelf(self.r / "projects"); at = lambda n: json.loads((S / n / "project.json").read_text("utf-8"))   # each work has its place and its folders
        g("new", "episode", "arrival", "x", code=1); g("new", "episode", "arrival", "x", "--series", "tide", "--episode", "1", code=1); g("new", "web-series", "tide", "x"); self.assertIn("projects/Tide/Season 1/Episode 1 - Arrival/", g("new", "episode", "arrival", "x", "--series", "tide", "--episode", "1"))
        self.assertEqual([at("tide-s01-e01")[k] for k in ("series", "season", "title", "kind")], ["tide", 1, "Arrival", "episode"]); g("title", "tide-s01-e01", "The boat"); self.assertEqual(at("tide-s01-e01")["title"], "The boat"); g("new", "episode", "x", "x", "--series", "tide", "--episode", "two", code=1); g("new", "film", "y", "x", "--track", "2", code=1)
        g("new", "daily-serial", "ghar", "x"); g("new", "episode", "-", "x", "--series", "ghar", "--episode", "142"); self.assertNotIn("season", at("ghar-e0142")); g("new", "micro-drama", "ring", "x"); g("new", "episode", "-", "x", "--series", "ring", "--episode", "7"); self.assertTrue(at("ring-e007")["vertical"])
        g("new", "yonkoma", "ink", "x", "--volume", "1", "--issue", "4"); self.assertEqual(at("ink-v01-i004")["kind"], "manga"); self.assertTrue((S / "ink-v01-i004/panels").is_dir() and (self.r / "projects/sea/takes").is_dir())
        self.go("studio.py", "approve", "sea", "script", code=1)
        self.go("studio.py", "approve", "sea", "script", "--owner-said", "yes go")
        self.go("studio.py", "stage", "sea", "design", "draw Mira"); self.go("studio.py", "fault", "sea", "s03: cup jumps")
        for h in ("start", "before", "after"):
            out = self.go("studio.py", "hook", h, stdin="{}")
            self.assertTrue("draw Mira" in out and "cup jumps" in out and "approved: script" in out, out)
        self.go("studio.py", "fixed", "sea", "1", code=1); self.go("studio.py", "fixed", "sea", "1", "yes", "--by", "picky", code=1); self.go("studio.py", "fixed", "sea", "1", "the cup stands still in s03-v2", "--by", "toony", code=1); self.go("studio.py", "fixed", "sea", "1", "the cup stands almost still in s03-v2", "--by", "picky", code=1); self.go("studio.py", "fixed", "sea", "1", "the cup stands still in s03-v2", "--by", "picky"); self.assertNotIn("cup", self.go("studio.py", "status"))

    def test_only_a_plain_yes(self):
        g = lambda *a, **k: self.go("studio.py", *a, **k); g("new", "film", "sea", "x"); s = self.r / "projects/sea/script.md"; s.write_text("scene 1")
        for t in ("not yet, the face is wrong", "yes but change the hat", "is it ready?", "don't"):
            self.assertIn("no plain yes", g("approve", "sea", "script", "--owner-said", t, code=1))
        g("hook", "owner", stdin=json.dumps({"prompt": "yes, go on. my token is hf_abcdefghijklmnopqrstu", "session_id": "s"})); self.assertNotIn("hf_abc", (self.r / "state/owner.jsonl").read_text("utf-8"))
        g("approve", "sea", "script", "--owner-said", "yes, go on"); self.assertNotIn("not found", g("status")); s.write_text("scene 2"); self.assertIn("script (CHANGED", g("status"))
        g("approve", "sea", "script", "--owner-said", "perfect"); self.assertIn("script (words not found", g("status"))

    def test_answers_are_kept_and_found(self):
        g = lambda *a, **k: self.go("studio.py", *a, **k)
        for n in ("sea", "sun", "sky"):
            g("new", "film", n, "x"); t = g("ask", n, "burn captions into the picture?", "--options", "A yes; B no", "--recommend", "A", "--from", "cutty"); g("answer", n, "1", "--owner-said", "B")
        self.assertIn("Answered before", t); self.assertIn("ANSWERED 1: burn captions", g("status", "sea")); self.assertIn("the owner answered", self.go("mail.py", "inbox", "cutty"))
        h = self.go("learn.py", "habits"); self.assertIn("-> B", h); i = re.search(r"a-[0-9a-f]{6}", h)[0]; self.go("learn.py", "habit", i, "no", "--owner-said", "no"); self.assertNotIn(i, self.go("learn.py", "habits"))

    def test_two_of_one_role(self):
        g = lambda *a, **k: self.go("studio.py", *a, **k); g("new", "film", "sea", "x"); g("claim", "sea", "s01", "picky")
        self.assertIn("second one", g("claim", "sea", "s01", "picky", code=1)); g("claim", "sea", "s01", "picky", "--resume"); g("claim", "sea", "s01", "picky", "2 of 5 seen")

    def test_lessons_need_evidence(self):
        self.go("studio.py", "learn", "close shots keep faces", "--about", "h3"); self.assertIn("2x", self.go("studio.py", "learn", "close shots keep faces"))
        for _ in range(5):
            self.go("studio.py", "count", "1", "with", "worked")
        self.assertIn("maybe", self.go("studio.py", "lessons"))
        for _ in range(5):
            self.go("studio.py", "count", "1", "without", "failed")
        self.assertIn("RULE", self.go("studio.py", "lessons", "h3")); self.assertIn("RULE", self.go("studio.py", "hook", "start"))

    def test_questions_rules_claims(self):
        g = lambda *a, **k: self.go("studio.py", *a, **k)
        g("new", "film", "sea", "x"); g("ask", "sea", "day or night?", code=1); g("ask", "sea", "day or night?", "--options", "A day; B night", "--recommend", "A", "--blocks", "s03")
        self.assertIn("ASK 1: day or night? [A day; B night] recommended: A, waits: s03", g("status")); g("answer", "sea", "1", code=1); g("answer", "sea", "1", "--owner-said", "A"); self.assertNotIn("ASK 1", g("status"))
        self.assertIn("nothing made yet", g("rule", "sea", "no red hats")); self.assertIn("OWNER'S RULE: no red hats", g("status"))
        g("claim", "sea", "s01", "camy", "draft 1 seen, next final"); self.assertIn("camy works on it (draft 1 seen, next final)", g("status")); g("claim", "sea", "s01", "cutty", code=1)

    def test_estimate(self):
        self.assertIn("never measured", self.go("studio.py", "estimate", "video"))
        (self.r / "state").mkdir(); (self.r / "state/jobs.jsonl").write_text("".join(json.dumps({"tag": "video", "size": "a", "seconds": s, "ok": o, "peak_mb": 5}) + "\n" for s, o in ((60, True), (120, True), (180, True), (9, False))))
        self.assertIn("120 s each (middle of 3), 10 = 20 min", self.go("studio.py", "estimate", "video", "a", "10"))
        (self.r / "state/jobs.jsonl").write_text("".join(json.dumps({"tag": "video", "size": z, "seconds": s, "ok": True, "peak_mb": 5}) + "\n" for z, s in (("10x10x10", 60), ("10x10x20", 2000), ("", 5), ("", 6))))
        t = self.go("studio.py", "estimate", "video"); self.assertIn("name one", t); self.assertIn("60 s each", t); self.assertIn("2000 s each", t)
        t = self.go("studio.py", "estimate", "video", "10x10x40"); self.assertIn("Nearest: video 10x10x20", t); self.assertIn("2.0 times as much", t); self.assertIn("no estimate", self.go("studio.py", "estimate", "video", "wide")); self.assertIn("1.5 times", self.go("studio.py", "estimate", "video", "10x10x20x1.5"))

    def test_discussion(self):
        s = lambda *a, **k: self.go("studio.py", *a, **k); s("new", "film", "sea", "x"); E = "one cup at 2.1 s left"
        self.assertIn("say sea 1 picky-2", s("split", "sea", "s01", "Is there one cup?")); self.assertIn("does not know the first", s("say", "sea", "1", "picky", "no", "two cups at 2.1 s left"))
        self.assertIn("does not know the first", s("splits")); self.assertNotIn("two cups", s("splits"))
        s("say", "sea", "1", "picky", "no", E, code=1); s("say", "sea", "1", "bossy", "yes", E, code=1); s("say", "sea", "1", "matchy", "yes", "looks fine", code=1)
        self.assertIn("picky once more", s("say", "sea", "1", "matchy", "yes", E)); s("say", "sea", "1", "picky-2", "yes", E, code=1)
        self.assertIn("matchy once more", s("say", "sea", "1", "picky", "no", E)); self.assertIn("a third", s("say", "sea", "1", "matchy", "yes", E))
        s("say", "sea", "1", "picky", "yes", E, code=1); self.assertIn("settled: yes", s("say", "sea", "1", "picky-2", "yes", E)); self.assertIn("nobody disagrees", s("splits", "sea")); s("say", "sea", "1", "picky-3", "yes", E, code=1)
        s("split", "sea", "s02", "Is it too like a known film?")
        s("say", "sea", "2", "righty", "no", E); self.assertIn("the owner decides", s("say", "sea", "2", "picky", "no", E)); d = json.loads((self.r / "projects/sea/project.json").read_text("utf-8")); self.assertEqual(d["asks"][0]["blocks"], ["s02"])
        s("split", "sea", "s03", "Is the hat nice?", "--owner"); s("say", "sea", "3", "picky", "yes", E); self.assertIn("the owner decides", s("say", "sea", "3", "picky-2", "yes", E))
        s("split", "sea", "s05", "Long enough?"); s("say", "sea", "4", "picky", "yes", E); W = "too short, a longer take comes"; s("concede", "sea", "4", "short", code=1); s("concede", "sea", "9", W, code=1); self.assertIn("nothing is refused", s("concede", "sea", "4", W)); s("concede", "sea", "4", W, code=1); s("say", "sea", "4", "picky-2", "yes", E, code=1); self.assertNotIn("s05", s("splits", "sea"))
        s("split", "sea", "s05", "Nice?", "--owner"); s("concede", "sea", "5", W, code=1); s("split", "sea", "s05", "Too like it?"); s("say", "sea", "6", "righty", "no", E); s("concede", "sea", "6", W, code=1)
        s("split", "sea", "s04", "One cup?"); s("claim", "sea", "s04", "matchy-2"); s("say", "sea", "7", "matchy", "yes", E, code=1); s("say", "sea", "7", "toony", "yes", E, code=1)
        (self.r / "projects/sea/shots").mkdir(parents=True, exist_ok=True); (self.r / "projects/sea/shots/s01.json").write_text("{}"); self.assertIn("no shot, page or panel s1", s("split", "sea", "s1", "One cup?", code=1))

    def test_the_save_refuses_what_is_broken(self):
        """A change read clean is still refused: a fault in the files, a red test, an edit while the tests run."""
        k = self.r / "kit"
        (k / "kitlib" / "tests").mkdir(parents=True)
        for n in K.glob("*.py"):
            (k / "kitlib" / n.name).write_bytes(n.read_bytes())
        g = lambda *a: subprocess.run(["git", "-C", str(k), *a], check=True, capture_output=True, text=True).stdout.strip()
        suite = k / "kitlib" / "tests" / "all.sh"
        suite.write_text("exit 0\n")
        g("init", "-q"), g("config", "user.name", "t"), g("config", "user.email", "t@t"), g("add", "-A"), g("commit", "-qm", "one")
        self.env["MEDIA_KIT"] = str(k)

        def save(code):
            state = re.search(r"state (\w+)", self.go("care.py", "change"))[1]
            self.go("care.py", "reviewed", "clean", "--by", "revy", "--state", state)
            return self.go("care.py", "save", "two", code=code)
        bad = k / "kitlib" / "broken.py"
        bad.write_text("def (:\n")
        self.assertIn("lint: broken.py", save(1))
        bad.unlink()
        suite.write_text("echo FAIL the planted one\nexit 1\n")
        self.assertIn("tests: FAIL the planted one", save(1))
        suite.write_text('echo late > "$(dirname "$0")/../late.txt"\necho areas: studio\nexit 0\n')
        self.assertIn("changed while the tests ran", save(1))
        self.assertEqual(g("log", "-1", "--format=%s"), "one")
        self.assertRegex(save(0), "(?s)saved.*areas: studio")   # late.txt is part of it now

    def test_kit_change_needs_a_second_reader(self):
        k = self.r / "kit"; (k / "kitlib").mkdir(parents=True); g = lambda *a: subprocess.run(["git", "-C", str(k), "-c", "user.name=t", "-c", "user.email=t@t", *a], check=True, capture_output=True, text=True).stdout
        for n in K.glob("*.py"): (k / "kitlib" / n.name).write_bytes(n.read_bytes())
        g("init", "-q"); g("config", "user.name", "t"); g("config", "user.email", "t@t"); g("add", "-A"); g("commit", "-qm", "one"); self.env["MEDIA_KIT"] = str(k)
        c = lambda *a, **x: self.go("care.py", *a, *(["--state", re.search(r"state (\w+)", self.go("care.py", "change"))[1]] if a[0] == "reviewed" else []), **x); self.assertIn("nothing changed", c("change")); f = k / "README.md"; f.write_text("a")
        self.assertIn("not read", c("change")); self.assertIn("not read", c("save", "two", code=1)); c("reviewed", "clean", "--by", "kitty", code=1)
        c("reviewed", "README.md:1 wrong word", "--by", "revy"); self.assertIn("faults", c("save", "two", code=1)); f.write_text("b"); c("reviewed", "clean", "--by", "revy"); f.write_text("c")
        self.assertIn("not read", c("save", "two", code=1)); c("reviewed", "clean", "--by", "revy"); self.assertIn("saved", c("save", "two")); f.write_text("d"); old = re.search(r"state (\w+)", c("change"))[1]; f.write_text("e"); self.assertIn("no longer", self.go("care.py", "reviewed", "clean", "--by", "revy", "--state", old, code=1)); self.assertEqual(g("log", "-1", "--format=%s").strip(), "two")


unittest.main()
