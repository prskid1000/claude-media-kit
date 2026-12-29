"""The crew has new names; the old ones go on working where somebody types them and in records already on disk. Run: python -X utf8 test_names.py"""
import json, os, re, subprocess, sys, tempfile, time, unittest
from pathlib import Path

K = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(K))
import lib   # noqa: E402

E = "one cup at 2.1 s left"


class T(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.r = Path(self.t.name)
        self.s = self.r / "state"
        self.env = {**os.environ, "MEDIA_ROOT": str(self.r), "MEDIA_STATE": str(self.s), "MEDIA_PORT": "1", "MEDIA_NOWAIT": "1", "USERPROFILE": str(self.r), "HOME": str(self.r)}
        self.p = self.r / "projects" / "sea" / "project.json"

    def tearDown(self):
        self.t.cleanup()

    def go(self, script, *a, code=0, stdin=""):
        r = subprocess.run([sys.executable, "-X", "utf8", str(K / script), *a], env=self.env, capture_output=True, text=True, encoding="utf-8", input=stdin)
        self.assertEqual(r.returncode, code, r.stdout + r.stderr)
        return r.stdout + r.stderr

    def project(self, **more):
        self.go("studio.py", "new", "film", "sea", "a lamp")
        self.p.write_text(json.dumps({**json.loads(self.p.read_text("utf-8")), **more}), "utf-8")

    def data(self):
        return json.loads(self.p.read_text("utf-8"))

    def test_who(self):
        self.assertEqual([lib.who(x) for x in ("critic", "critic-2", "picky-2", "owner", "owner: yes, the reader", "critics", "", None)], ["picky", "picky-2", "picky-2", "owner", "owner: yes, the reader", "critics", "", None])
        self.assertEqual(lib.crew_args(["x", "critic", "--by", "critic-3", "--from", "0.5"]), ["x", "critic", "--by", "picky-3", "--from", "0.5"])
        self.assertLessEqual(set(lib.OLD.values()), {f.stem for f in (K.parent / "agents").glob("*.md")} | {"bossy"})

    def test_by_and_claim(self):
        self.project()
        g = lambda *a, **k: self.go("studio.py", *a, **k)
        g("fault", "sea", "s01: two cups")
        g("fixed", "sea", "1", "one cup stands on the table", "--by", "animator", code=1)
        g("fixed", "sea", "1", "one cup stands on the table", "--by", "critic")
        self.assertEqual(self.data()["faults"][0]["by"], "picky")
        g("claim", "sea", "s01", "director-1")
        self.assertIn("camy-1", g("claim", "sea", "s01", "director-2", code=1))
        g("claim", "sea", "s01", "camy-1", code=1)   # the same one, under the new name
        g("claim", "sea", "s01", "camy-1", "draft seen")
        self.assertEqual(self.data()["working"]["s01"]["by"], "camy-1")
        self.go("story.py", "decide", "sea", "the jump cut stays", "--why", "it shows her panic", "--by", "editor")
        self.assertIn("cutty: decided", self.go("story.py", "line", "sea"))
        self.assertIn("/Sea/work/arty-masks", self.go("care.py", "desk", "sea", "artist", "masks"))
        self.assertIn("picky/bar", self.go("craft.py", "show", "critic/bar"))
        self.assertEqual(self.go("craft.py", "list", "critic"), self.go("craft.py", "list", "picky"))

    def test_verdict(self):
        import film, gate   # noqa: E401
        with self.assertRaisesRegex(gate.No, "own work"):
            gate.weigh("sea", "", "", "", lib.who("artist"), "", 0)
        with self.assertRaises(film.No) as e:   # goes on to the next question, not to "nobody else passes a take"
            gate.weigh("sea", "", "", "", lib.who("critic"), "", 0)
        self.assertNotIn("own work", str(e.exception))
        self.go("lib.py", "new", "prop/cup", "a cup")
        self.assertIn("nobody passes their own", self.go("lib.py", "approve", "prop/cup", "--by", "artist", code=1))
        self.assertNotIn("nobody passes their own", self.go("lib.py", "approve", "prop/cup", "--by", "critic", code=1))

    def test_old_records(self):
        now = time.time()
        old = {"working": {"s01": {"by": "critic", "at": now, "note": "x"}, "s02": {"by": "director", "at": now, "note": "y"}},
               "splits": [{"n": 1, "item": "s02", "q": "One cup?", "at": "2026-12-28T10:00:00", "owner": False, "said": [{"by": "critic", "v": "no", "why": "two cups at 2.1 s left"}, {"by": "continuity", "v": "yes", "why": E}]}],
               "asks": [{"n": 1, "q": "red or blue?", "options": "A; B", "recommend": "A", "blocks": [], "from": "editor", "at": "2026-12-28T10:00:00"}]}
        self.project(**old)
        g = lambda *a, **k: self.go("studio.py", *a, **k)
        self.assertIn("s01: picky works on it", g("status", "sea"))
        g("claim", "sea", "s01", "picky", code=1)
        g("claim", "sea", "s01", "critic", "--resume")
        self.assertIn("picky once more", g("splits", "sea"))
        self.assertIn("not picky-2's turn", g("say", "sea", "1", "picky-2", "yes", E, code=1))
        self.assertIn("matchy once more", g("say", "sea", "1", "picky", "no", E))
        said = self.data()["splits"][0]["said"]
        self.assertEqual([s["by"] for s in said], ["critic", "continuity", "picky"])   # old answers stay as they were written
        self.assertIn("a third", g("say", "sea", "1", "continuity", "yes", E))
        self.assertIn("settled: yes", g("say", "sea", "1", "critic-2", "yes", E))
        g("answer", "sea", "1", "--owner-said", "B")
        self.assertIn("the owner answered", self.go("mail.py", "inbox", "cutty"))
        d = self.data()
        self.p.write_text(json.dumps({**d, "working": {"s02": {"by": "critic", "at": now}}, "splits": [{**old["splits"][0], "said": []}]}), "utf-8")
        self.assertIn("made s02", g("say", "sea", "1", "picky-2", "yes", E, code=1))

    def test_mail(self):
        self.s.mkdir()
        box = self.s / "mail.jsonl"
        row = {"n": 1, "at": time.time(), "to": "director", "from": "critic", "project": "", "kind": "note", "text": "the cup jumps"}
        box.write_text(json.dumps(row) + "\n" + json.dumps({**row, "n": 2, "to": "producer", "text": "seen before"}) + "\n" + json.dumps({**row, "n": 3, "to": "producer", "text": "new for you"}) + "\n", "utf-8")
        (self.s / "mail-seen.json").write_text(json.dumps({"producer": [2, time.time()]}), "utf-8")
        t = self.go("mail.py", "inbox", "bossy")
        self.assertTrue("new for you" in t and "seen before" not in t, t)
        t = self.go("mail.py", "inbox", "camy")
        self.assertTrue("the cup jumps" in t and "from picky" in t, t)
        self.assertIn("no scripty works now", self.go("mail.py", "send", "writer", "is the end fixed?", "--from", "editor"))
        self.assertIn("from cutty", self.go("mail.py", "inbox", "writer"))
        self.assertEqual(json.loads(box.read_text("utf-8").splitlines()[0]), row)
        self.go("mail.py", "send", "nobody", "x", "--from", "editor", code=1)
        h = lambda **j: self.go("studio.py", "hook", "tool", stdin=json.dumps({"session_id": "s", "transcript_path": str(self.r / "s.jsonl"), "tool_name": "Bash", "tool_input": {"command": "ls"}, **j}))
        self.go("mail.py", "send", "camy", "s03 again", "--from", "picky")
        self.assertIn("s03 again", h(agent_id="d1", agent_type="director"))
        self.assertIn("s03 again", h(agent_id="d2", agent_type="camy"))

    def test_no_old_name_left(self):
        """Agents, cards, skills and rows of the router have only new names."""
        kit, old = K.parent, "|".join(lib.OLD)
        self.assertEqual([p.name for d in ("agents", "craft") for p in (kit / d).iterdir() if p.stem in lib.OLD], [])
        self.assertEqual({p.name for p in (kit / "skills").iterdir()} & {"produce", "screening", "study"}, set())
        bad = []
        for p in (*kit.glob("craft/*/*.md"), *kit.glob("agents/*.md"), *kit.glob("skills/*/SKILL.md"), *kit.glob("*.md")):
            t = p.read_text("utf-8").replace("\r\n", "\n")
            head = re.match(r"---\n(.*?)\n---\n", t, re.S)
            for l in head[1].split("\n") if head else []:
                k, _, v = l.partition(": ")
                if k == "id" and v.split("/")[0] != p.parent.name or k in ("roles", "see", "name") and re.search(rf"(?<![\w/-])({old})(?=[,/]|$)", v):
                    bad.append(f"{p.name}: {l}")
            if p.parent.name in ("agents", "crew") or p.name in ("ROUTER.md", "CLAUDE.md") or p.name == "SKILL.md":
                bad += [f"{p.name}: {x[0]}" for x in re.finditer(rf"`({old})(-\d)?`|--(by|from|role) ({old})\b", t)]
            known = lib.OLD.items()
            bad += [f"{p.name}: {x[0]}" for x in re.finditer(rf"`({old})/([a-z0-9-]+)`", t) if any(o == x[1] and (kit / "craft" / n / f"{x[2]}.md").is_file() for o, n in known)]
        self.assertEqual(bad, [])


if __name__ == "__main__":
    unittest.main()
