"""Signals, issues, lessons with cues, owner habits, learned limits and the checks before GPU time. No GPU. Run: python -X utf8 test_learn.py"""
import json, os, subprocess, sys, tempfile, time, unittest
from pathlib import Path

K = Path(__file__).resolve().parents[1]
TMP = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
os.environ.update(MEDIA_ROOT=TMP.name, MEDIA_STATE=str(Path(TMP.name) / "state"), MEDIA_KIT=str(Path(TMP.name) / "kit"), CLAUDE_CODE_SESSION_ID="", MEDIA_PORT="1", MEDIA_PROJECT="")
sys.path.insert(0, str(K))
import learn, media   # noqa: E402
from lib import No   # noqa: E402

S = learn.STATE
T0 = time.time()


def stamp(t):
    return time.strftime("%Y-%m-%dT%H:%M:%S", time.localtime(t))


class T(unittest.TestCase):
    def setUp(self):
        S.mkdir(parents=True, exist_ok=True)
        for f in [*S.glob("*.json*"), *(S / "context").glob("*"), *(S / "queue").glob("*")]:
            f.unlink()
        self.now = T0
        learn.NOW = lambda: self.now

    def go(self, script, *a, code=0, stdin="", **env):
        r = subprocess.run([sys.executable, "-X", "utf8", str(K / script), *map(str, a)], env={**os.environ, **env}, capture_output=True, text=True, encoding="utf-8", input=stdin)
        self.assertEqual(r.returncode, code, r.stdout + r.stderr)
        return r.stdout + r.stderr

    def sig(self, text, kind="failure", about="media.py video make", **k):
        self.now += 1
        return learn.signal(kind, text, about, **k)

    def test_groups_and_weight(self):
        self.sig("the hand did not close at the end of the shot", who="a", run="p")
        self.sig("hand did not close at the end", who="b", run="q")
        self.sig("rain sound much too loud", about="media.py sfx make", who="a", run="p")
        g = learn.issues()
        self.assertEqual([(len(x[1]["rows"]), x[1]["weight"]) for x in g], [(2, 8), (1, 1)])
        self.assertIn("heavy", learn.due())

    def test_fix_that_does_not_hold_opens_again(self):
        self.sig("glass turns into a cup"); g = learn.issues()[0][1]["id"]
        learn.decide(g, "judged", "fix", "say steel glass"); self.assertEqual(learn.issues()[0][0], "open")
        self.now += 1; learn.decide(g, "fixed", "fix", "film.lint"); self.assertEqual(learn.issues(), [])
        self.sig("the glass turns into a cup"); self.assertEqual(learn.issues()[0][0], "again")
        self.assertIn("did not hold: film.lint", learn.digest())

    def test_rejected_comes_back_only_when_doubled(self):
        self.sig("queue is slow today"); self.sig("queue is slow today")
        learn.decide(learn.issues()[0][1]["id"], "judged", "reject", "normal on this card")
        self.sig("queue is slow today"); self.assertEqual(learn.issues(), [])
        self.sig("queue is slow today"); self.assertEqual(learn.issues()[0][0], "again")

    def test_scripts_note_their_refusals(self):
        self.go("lib.py", "show", "character/nobody", code=1); self.go("media.py", "image", "crop", "none.png", code=1)
        self.assertEqual({(r["kind"], r["about"]) for r in learn.rows(learn.SIGNALS)}, {("refused", "lib.py show"), ("failure", "media.py image crop")})

    def test_lessons_merge_conflict_expire(self):
        learn.teach("place picture copies its framing into the clip -> give each shot its own first frame", "video")
        self.assertIn("2x", learn.teach("a place picture copies its framing into the clip -> give each shot its own first frame", "video"))
        learn.teach("use burned captions on reels", "film", owner=True)
        with self.assertRaises(No):
            learn.teach("never use burned captions on reels", "film")
        learn.teach("never use burned captions on reels", "film", owner=True)
        self.assertEqual([x["id"] for x in learn.alive()], [1, 3])
        self.now += 61 * 86400
        self.assertIn("1 ended", " ".join(learn.tidy())); self.assertEqual([x["id"] for x in learn.alive()], [3])
        with self.assertRaises(No):
            learn.retire(3, "x")
        for mp in (1, 2): learn.teach(f"small faces need --mp {mp} at least", "clips")   # a new number replaces the old one
        self.assertEqual([x["text"] for x in learn.alive() if "small faces" in x["text"]], ["small faces need --mp 2 at least"])

    def test_cue_once_per_agent_and_stop(self):
        learn.teach("mask small things with grow -3", "inpaint"); learn.cue(1, "image inpaint")
        c = json.dumps({"tool_name": "Bash", "tool_input": {"command": "python D:/Media/.claude/kitlib/media.py image inpaint a.png"}, "session_id": "s1"})
        self.assertIn("grow -3", json.loads(self.go("studio.py", "hook", "guard", stdin=c))["hookSpecificOutput"]["additionalContext"])
        self.assertEqual(self.go("studio.py", "hook", "guard", stdin=c), "")
        learn.cue(1, "!image inpaint")
        self.assertIn("STOPPED once", self.go("studio.py", "hook", "guard", stdin=c.replace("s1", "s2"), code=2)); self.go("studio.py", "hook", "guard", stdin=c.replace("s1", "s2"))
        for bad in ("(", "!", ".*"):
            with self.assertRaises(No):
                learn.cue(1, bad)

    def owner(self, *xs):
        with (S / "owner.jsonl").open("w", encoding="utf-8") as h:
            for days, text, by in xs:
                h.write(json.dumps({"at": stamp(T0 - days * 86400), "session": "x", "by": by, "text": text}) + "\n")

    def test_habits(self):
        self.owner((3, "itold you no text on the poster", "owner"), (1, "i told you no text on the posters", "owner"), (1, "nice", "owner"), (2, "never use red hats please", "brief"), (1, "never use red hats please", "brief"))
        h = learn.habits(); self.assertEqual([(x[1], x[2]) for x in h], [(2, 2)])
        with self.assertRaises(No):
            learn.habit(h[0][0], True, None)
        learn.habit(h[0][0], True, "yes"); self.assertTrue(learn.alive()[0]["owner"]); self.assertEqual(learn.habits(), [])

    def test_crew_briefs_are_not_the_owner(self):
        for e, by in (("sdk-cli", "brief"), ("cli", "owner")):
            self.go("studio.py", "hook", "owner", stdin=json.dumps({"prompt": "never again", "session_id": "z"}), CLAUDE_CODE_ENTRYPOINT=e)
            self.assertEqual(learn.rows(S / "owner.jsonl")[-1]["by"], by)

    def jobs(self, *xs):
        with (S / "jobs.jsonl").open("w") as h:
            for t, sec, ok in xs:
                h.write(json.dumps({"id": "x", "tag": "v", "size": "s", "at": stamp(t), "seconds": sec, "ok": ok, **({} if ok else {"error": "stopped after 9 s"})}) + "\n")

    def test_limit(self):
        self.assertEqual(learn.limit("v", "s"), 7200)
        old = [(T0 - 9000 + i, 300 + i, True) for i in range(6)]
        self.jobs(*old, (T0 - 8000, 5000, True))
        v = learn.limit("v", "s"); self.assertTrue(1500 < v < 1600, v)   # the lone spike does not count
        late = [(T0 + 10 + i, v, False) for i in range(1)]
        self.now = T0 + 60; self.jobs(*old, *late); self.assertEqual(learn.limit("v", "s"), v * 1.5)   # stopped at the limit: one step up at once
        self.jobs(*old, *late, (T0 + 90, 310, True)); self.assertEqual(learn.limit("v", "s"), v * 1.5)   # one move a day

    def test_limit_goes_back(self):
        old = [(T0 - 200000 + i, 600, True) for i in range(20)]
        self.jobs(*old); v = learn.limit("v", "s"); self.assertEqual(v, 3000)
        self.now = T0 + 90000
        fast = [(T0 + 100 + i, 300, True) for i in range(20)]
        self.jobs(*old, *fast); w = learn.limit("v", "s"); self.assertEqual(w, 2700)   # down in small steps
        self.jobs(*old, *fast, *[(self.now + 10 + i, w, False) for i in range(3)], *[(self.now + 20 + i, 600, True) for i in range(3)])
        self.now += 60; self.assertEqual(learn.limit("v", "s"), 3000); self.assertTrue(learn.load(learn.LIMITS)["v|s"]["frozen"])

    def test_drift(self):
        self.assertEqual(learn.since_drift([100, 101, 99, 100, 102] * 3), [100, 101, 99, 100, 102] * 3)
        self.assertEqual(set(learn.since_drift([100, 101, 99, 100, 102] * 3 + [200] * 8)), {200})
        self.assertEqual(len(learn.since_drift([100, 101, 99, 100, 102, 100, 900, 100, 101, 99])), 10)

    def test_ready(self):
        p = Path(TMP.name) / "a.png"; p.write_bytes(b"x"); q = str(p)
        for want, a in (("never filled in", ["image", "make", "--text", "a girl in {place} at night"]), ("no text file", ["image", "make", "--text", "@none.txt"]), ("but 1 pictures", ["image", "make", q, "--text", "put <Picture 2> on the table"]),
                        ("never says what <Picture 2>", ["image", "make", q, q, "--text", "the girl from <Picture 1> runs"]), ("never defined", ["video", "make", "--text", "<Subject 1> walks over the bridge"]), ("is empty", ["image", "make", "--text", " "])):
            self.assertIn(want, "; ".join(media.ready(a)))
        self.assertEqual(media.ready(["image", "make", q, "--text", "the girl from <Picture 1> runs"]), []); self.assertEqual(media.ready(["image", "crop", q]), [])
        a = ["video", "make", "a.png", "--text", "x", "--first"]
        self.assertEqual(media.loose([*a, "a.png"]), []); self.assertIn("--first must also", media.loose([*a, "b.png"])[0]); self.assertEqual(media.loose(["image", "crop"]), [])

    def test_failed_commands_and_prior(self):
        h = lambda c, e: self.go("studio.py", "hook", "failed", stdin=json.dumps({"tool_name": "Bash", "tool_input": {"command": c}, "error": e, "session_id": "agent-01-x"}))
        k = "python -X utf8 D:/Media/.claude/kitlib/film.py cut x"
        h(k, "Traceback\nKeyError: 'to'"); h(k, "NO: no edit.json"); h("ls nothing", "no such file")
        self.assertEqual([(r["kind"], r["about"], r["who"]) for r in learn.rows(learn.SIGNALS)], [("friction", "film.py cut x", "agent-01")])
        learn.teach("rain on cloth needs a dry close recording", "sfx")
        (S / "jobs.jsonl").write_text(json.dumps({"id": "a", "tag": "sfx.make", "prompt": "soft rain falling on cloth", "made": ["r.flac"]}) + "\n"); (S / "verdicts.jsonl").write_text('{"job": "a", "pass": false}\n')
        t = learn.prior("rain on cloth"); self.assertIn("lesson 1", t); self.assertIn("FAILED sfx.make", t); self.assertEqual(learn.prior("purple dragon"), "")
        h("python D:/Media/.claude/kitlib/film.py cut x", "film.py: error: no such shot s99\nUsage: film.py ...\n  more\nExit codes: 2 usage"); n = learn.rows(learn.SIGNALS); self.assertIn("no such shot s99", n[-1]["text"])   # the first line, not the help below it
        for c in ("look.py", "look.py --help 2>&1 | head -40", "film.py pick", "media.py audio -h"): h(f"python D:/Media/.claude/kitlib/{c}", "look: x\nUsage: look.py ...\nExit codes: 2 usage")   # reading the help is no fault
        self.assertEqual(learn.rows(learn.SIGNALS), n)

    def test_stop_word(self):
        a = ["render.py", "add", "--project", "sea", "--shot", "s1", "--", "media.py", "image", "make", "--text", "a red kite"]
        self.go("studio.py", "new", "film", "sea", "x"); self.go(*a); self.go("studio.py", "stop", "sea"); self.assertIn("the owner stopped sea", self.go(*a, code=1))
        self.assertIn("nothing to do", self.go("render.py", "start")); self.go("studio.py", "go", "sea", "--owner-said", "go on"); self.go("studio.py", "stop")
        self.assertIn("OWNER SAID STOP", self.go("studio.py", "hook", "tool", stdin="{}")); self.go("studio.py", "go", "--owner-said", "go on"); self.assertEqual(self.go("studio.py", "hook", "tool", stdin="{}"), "")
        (S / "stops.json").write_text("{half"); self.go(*a, code=1); (S / "stops.json").unlink()

    def test_damaged_files(self):
        import mail, render
        mail.send("bossy", "one", "x"); mail.BOX.open("a").write('{"n": 2, "to\n'); mail.send("bossy", "two", "x"); self.assertEqual([r["text"] for r in mail.unread("bossy")], ["one", "two"])
        for f in render.Q.glob("*") if render.Q.exists() else []:
            f.unlink()
        render.Q.mkdir(exist_ok=True); (render.Q / "00001.json").write_text("{"); self.assertEqual(render.jobs(), []); self.assertTrue((render.Q / "00001.broken").exists())

    def test_snapshots(self):
        import care
        p = care.PROJECTS / "wave" / "shots"; p.mkdir(parents=True, exist_ok=True); f = p / "s01.json"; f.write_text('{"a": 1}')
        (care.WIP / "last").unlink(missing_ok=True); self.assertGreater(care.snapshot(), 0); f.write_text('{"a": 2}'); self.assertEqual(care.snapshot(), 0)
        self.assertEqual(care.old(f)[0].read_text(), '{"a": 1}')

    def test_a_copied_folder_keeps_its_own_states(self):
        import care, shutil
        P, now = care.PROJECTS, lambda: ((care.WIP / "last").unlink(missing_ok=True), care.snapshot())
        a = P / "Reed"; a.mkdir(parents=True); (a / "project.json").write_text('{"name": "reed"}'); f = a / "script.md"; f.write_text("first"); now()
        b = Path(P) / "A copy"; shutil.copytree(a, b); g = b / "script.md"; g.write_text("of the copy"); f.write_text("second"); now()
        try:
            self.assertEqual([x.read_text() for x in care.old(f)], ["second", "first"]); self.assertEqual([x.read_text() for x in care.old(g)], ["of the copy", "first"])
            self.assertTrue([t for t in care.tree() if "projects/A copy and projects/Reed" in t])
        finally:
            shutil.rmtree(b)
        P.homes(); self.assertEqual([x.read_text() for x in care.old(f)], ["second", "first"])

    def test_slow_and_checkers(self):
        import tune
        self.jobs(*[(T0 - 100 + i, 100, True) for i in range(6)]); self.assertAlmostEqual(learn.slow("v", "s"), 180); self.assertIsNone(learn.slow("v", "other"))
        m = Path(TMP.name) / "t.mp4"; Path(str(m) + ".look.json").write_text('{"found": []}')
        (S / "jobs.jsonl").write_text(json.dumps({"id": "a", "tag": "video.make", "made": [str(m)]})); (S / "verdicts.jsonl").write_text('{"job": "a", "pass": false}'); self.assertIn("picky rejected, look.py nothing seen: 1 (t.mp4)", tune.checkers())

    def test_find(self):
        import re as r, studio
        d = Path(TMP.name) / "home" / r.sub(r"[^A-Za-z0-9]", "-", str(studio.ROOT)); d.mkdir(parents=True)
        (d / "s.jsonl").write_text(json.dumps({"type": "user", "timestamp": "2026-12-27T10:00", "message": {"content": "make the roof blue, not red"}}) + "\n{bad")
        self.assertIn("roof blue", studio.find("roof blue", Path(TMP.name) / "home")); self.assertEqual(studio.find("green roof", Path(TMP.name) / "home"), "")

    def test_second_try_needs_a_reason(self):
        a = ["render.py", "add", "--project", "p", "--shot", "s1"]; m = ["--", "media.py", "image", "make", "--text", "a red kite over the sea", "--out", "o1"]
        self.go(*a, *m); self.assertIn("makes this already", self.go(*a, *m, code=1)); m = [*m[:-1], "o2"]; self.assertIn("--why", self.go(*a, *m, code=1))
        w = ("--why", "the kite was cut off -> wider view asked for"); self.assertIn("nothing is different", self.go(*a, *w, *m, code=1)); self.go(*a, *w, *[x.replace("a red kite", "a small red kite far off") for x in m])
        m = ["--", "media.py", "image", "make", "--text", "a dog", "--out"]; a[-1] = "s2"; w = ("--why", "one odd hair, nothing else -> new seed"); self.go(*a, *m, "d1"); self.go(*a, *w, *m, "d2"); self.assertIn("same order twice", self.go(*a, *w, *m, "d3", code=1))
        import render; f = Path(TMP.name) / "ref.png"; o = lambda *x: render.order(["media.py", "image", "make", str(f), *x], TMP.name)   # a reference repaired in its place is another order
        f.write_bytes(b"1"); x = o("--seed", "1", "--out", "a"); self.assertEqual(x, o("--seed", "2", "--out", "b")); f.write_bytes(b"2"); self.assertNotEqual(x, o("--seed", "1", "--out", "a")); y = o("--also", f"3.0={f}"); f.write_bytes(b"3"); self.assertNotEqual(y, o("--also", f"3.0={f}")); self.assertTrue(o("--text", "long " * 9000))
        t = self.go("render.py", "tries"); self.assertIn("0 of 2 right at the first try", t); self.assertIn("kite was cut off", t)
        self.assertIn("retry", {r["kind"] for r in learn.rows(learn.SIGNALS)})
        self.go("render.py", "add", "--project", "q", "--shot", "s1", "--", "media.py", "image", "make", "--text", "a red kite over the sea", "--out", "o9")
        self.assertIn("nothing judged, 1 jobs; 1 not judged and not counted", self.go("render.py", "tries", "q"))
        import render
        o = Path(next(j for j in render.jobs() if j["project"] == "q")["cwd"], "o9.png").resolve()
        with (S / "jobs.jsonl").open("a") as h: h.write("\n" + json.dumps({"id": "zz", "tag": "image.make", "ok": True, "seconds": 1, "made": [str(o)]}) + "\n")
        with (S / "verdicts.jsonl").open("a") as h: h.write("\n" + json.dumps({"job": "zz", "pass": False}) + "\n")
        self.assertIn("0 of 1 right", self.go("render.py", "tries", "q"))


unittest.main()
