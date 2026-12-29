"""The dashboard's figures, its server and what it refuses, on a throwaway root. No GPU, no real ComfyUI. Run: python -X utf8 test_dash.py"""
import contextlib, gzip, http.client, json, os, re, socket, subprocess, sys, tempfile, time, unittest, urllib.parse
from pathlib import Path
from unittest import mock
K = Path(__file__).resolve().parents[1]
TMP = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
R = Path(TMP.name).resolve()
S = R / ".claude" / ".state"
os.environ |= {"MEDIA_ROOT": str(R), "MEDIA_STATE": str(S), "MEDIA_KIT": str(R / ".claude"), "MEDIA_PORT": "1", "MEDIA_BATTERY": "100 1", "CLAUDE_CONFIG_DIR": str(R / "claude")}
sys.path.insert(0, str(K))
import dash_data as D, dash_pop as P, dash_tape, dash_view as V, mail, render, tune   # noqa: E402
T0 = time.mktime((*time.localtime()[:4], 0, 0, 0, 0, -1)) - 2 * 3600   # two hours before this clock hour
iso = lambda t: time.strftime("%Y-%m-%dT%H:%M:%S", time.localtime(t))


def put(p, d):
    p = R / p
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(d if isinstance(d, bytes) else (d if isinstance(d, str) else json.dumps(d)).encode())
    return p


def add(name, *rs):
    p = S / name
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("a", encoding="utf-8") as h:
        h.writelines(json.dumps(r) + "\n" for r in rs)


def job(i, end, sec, tag="image.make", made=(), ok=True, size="100x100", **m):
    return {"id": i, "at": iso(end), "tag": tag, "size": size, "seconds": sec, "peak_mb": 2048, "ok": ok, "made": [str(R / x) for x in made], **m}


def queued(n, state, added, end, sec=None, shot="s01", out="takes/s01-v1", cmd=("video", "make"), p="sea", **m):
    f = put(S / "queue" / f"{n:05d}.json", {"id": n, "state": state, "first": False, "project": p, "shot": shot, "cmd": ["media.py", *cmd, "--size", "64x64", "--seconds", "2", "--out", str(R / "projects" / p / out)], "cwd": str(R), "tries": 1, "step": "", "cause": "", "added": iso(added), **({"seconds": sec} if sec else {}), **m})
    os.utime(f, (end, end))


def clear():
    import shutil
    for d in (S, R / "projects", R / "library"):
        shutil.rmtree(d, ignore_errors=True)
    for c in (D._kept, D._rows, D._trees, D._made, D.LIVE, D.BOOK):
        c.clear()


def sea():
    """One film with two shots: s01 taken at the second try, s02 without a take."""
    put("projects/sea/project.json", {"name": "sea", "kind": "film", "idea": "a boat", "stage": "brief", "next": "write", "gates_off": ["script", "design", "storyboard", "rough"], "approved": {}, "assets": {}, "faults": [{"n": 1, "text": "s01: hand", "fixed": False}, {"n": 2, "text": "x", "fixed": True}], "asks": [{"n": 1, "q": "Blue?", "options": "A; B", "recommend": "A", "blocks": [], "at": iso(T0)}]})
    put("projects/sea/shots/s01.json", {"id": "s01", "take": "takes/s01-v2.mp4", "questions": ["Is it wet?"]})
    put("projects/sea/shots/s02.json", {"id": "s02"})
    for n in (1, 2):
        put(f"projects/sea/takes/s01-v{n}.mp4", bytes(range(200)))
    add("jobs.jsonl", job("a", T0 + 1800, 1200, "video.make", ["projects/sea/takes/s01-v1.mp4"], size="64x64x48"), job("b", T0 + 4200, 1200, "video.make", ["projects/sea/takes/s01-v2.mp4"], size="64x64x48"), job("c", T0 + 4300, 10, ok=False, error="broke"))
    add("verdicts.jsonl", {"job": "a", "pass": False}, {"job": "b", "pass": True})
    add("signals.jsonl", {"id": "1", "t": T0 + 2000, "kind": "refused", "about": "film.py pick", "text": "s01-v1.mp4 fails: Is it wet? -> no @1.0 two hands are dry. Bad luck (one odd frame, texture): new seed.", "who": "x", "run": ""})
    queued(1, "done", T0, T0 + 1810, 1210)
    queued(2, "done", T0 + 1810, T0 + 4210, 1210, out="takes/s01-v2")


class Data(unittest.TestCase):
    def setUp(self):
        clear()

    def test_an_empty_kit(self):
        for f in (D.flags, D.now, D.productions, D.work, D.machine, D.grid, D.speed, D.library, D.crew, D.engine, D.settings):
            f()
        for k in V.PARTS: self.assertIsNone(V.part(k)) if k in ("production", "item", "log") else self.assertIn("<", V.part(k), k)
        for k in P.WHAT: self.assertTrue(P.part({"w": k}) is None or k == "hour", k)
        self.assertEqual((D.flags(), D.now()["run"], D.now()["end"], D.productions()["rows"], D.work()["items"]), ([], None, None, [], []))

    def test_rows_reads_only_the_new_end_and_skips_damage(self):
        add("jobs.jsonl", job("a", T0, 1)); self.assertEqual(len(D.log()), 1)
        with (S / "jobs.jsonl").open("a") as h: h.write('{"half": \n[1]\n"x"\n{"tag": "image.make"}\n{"at": "never", "tag": "image.make"}\n')
        add("jobs.jsonl", job("b", T0, 1, made=[]) | {"seconds": None, "peak_mb": "?"})
        self.assertEqual([j["id"] for j in D.log()], ["a", "b"]); self.assertEqual(D.log()[1]["s"], 0)
        with (S / "jobs.jsonl").open("a") as h: h.write('{"id": "c", "at"')
        self.assertEqual(len(D.log()), 2)
        with (S / "jobs.jsonl").open("a") as h: h.write(f': "{iso(T0)}", "tag": "sfx.make"' + "}\n")
        self.assertEqual([j["id"] for j in D.log()], ["a", "b", "c"]); (S / "jobs.jsonl").write_text(json.dumps(job("z", T0, 1)) + "\n"); self.assertEqual([j["id"] for j in D.log()], ["z"])

    def test_damaged_files_stop_nothing(self):
        sea(); put("projects/bad/project.json", "{"); put("projects/odd/project.json", {"name": "odd"}); put("projects/sea/shots/s03.json", "[1"); put(S / "queue" / "00009.json", "{}"); put(S / "limits.json", "x"); put(S / "lessons.json", "{}"); put("library/props/x/asset.json", "nope")
        for f in (D.flags, D.now, D.productions, D.work, D.speed, D.library, D.crew): f()
        self.assertEqual({r["name"] for r in D.productions()["rows"]}, {"sea", "odd"}); self.assertTrue((S / "queue" / "00009.json").exists())

    def test_hours_and_idle(self):
        sea(); m = D.grid()["minutes"]
        self.assertTrue(all(max(m[k][i] for k in D.KINDS) <= y + 1e-6 <= 60.001 for i, y in enumerate(m["all"])))
        self.assertEqual([round(x, 1) for x in m["clip"][-3:]], [30.0, 10.0, 0.0]); self.assertEqual(sum(D.grid()["failed"]["picture"]), 1)   # b runs from 0:50 to 1:10
        self.assertAlmostEqual(sum(m["idle"]) * 60, 600 + 1190, delta=2)   # 0:00 to 0:10, then 0:30:10 to 0:50
        self.assertEqual(D.minus(D.union([(0, 10), (5, 20)]), D.union([(3, 4), (8, 12)])), [[0, 3], [4, 8], [12, 20]])

    def test_a_production_in_figures(self):
        sea(); r = D.productions()["rows"][0]
        self.assertEqual(r["progress"], (1, 2, "shots", 2, 1)); self.assertEqual((len(r["asks"]), r["first"], sum(r["made"]), r["kinds"]), (1, (0, 1, 0), 2, {"clip": 2400}))
        self.assertAlmostEqual(r["hours"], 2400 / 3600); self.assertEqual((r["path"][r["seen"]][0], r["rest"]), ("Takes", "")); self.assertTrue(any("s01: hand" in x for x in r["open"]))
        x = D.production("sea"); m = {q["id"]: q for _, rs in x["groups"] for q in rs}   # the map: state, number of tries
        self.assertEqual([m["s01"]["cells"][k][:2] for k in ("still", "take", "take_ok", "cut")], [("none", 0), ("made", 2), ("good", 0), ("none", 0)]); self.assertEqual((m["s01"]["jobs"], m["s01"]["seconds"]), (2, 2400)); self.assertEqual(m["s02"]["cells"]["take"][0], "none"); self.assertIsNone(D.production("../sea"))
        put("projects/sea/edit.json", {"clips": [{"shot": "s01", "file": "takes/s01-v1.mp4"}]}); D._trees.clear(); self.assertEqual({q["id"]: q for _, rs in D.production("sea")["groups"] for q in rs}["s01"]["cells"]["cut"][0], "old")   # another take lies in the cut

    def test_the_panel_over_a_cell(self):
        sea(); h = P.part({"w": "hour", "p": "sea", "a": f"{T0:.0f}", "b": f"{T0 + 7200:.0f}"}); self.assertIn("1 / 1", h); self.assertIn("20 min went into 1 refused take", h); self.assertIn("broke", P.part({"w": "hour", "a": f"{T0:.0f}", "b": f"{T0 + 7200:.0f}"}))
        h = P.part({"w": "shot", "p": "sea", "i": "s01"}); self.assertIn("two hands are dry", h); self.assertIn("40 min", h); self.assertIn("two hands are dry", P.part({"w": "why", "r": "Hands, faces or bodies not as asked", "p": "sea"}))
        for q in ({"w": "shot", "p": "../sea", "i": "s01"}, {"w": "file", "f": "../../x"}, {"w": "job", "i": "x"}, {"w": "use", "i": "x", "p": "sea"}, {"w": "nothing"}, {}): self.assertIsNone(P.part(q), q)
        for q in {q for k in ("now", "productions", "work", "machine", "quality", "kit", "library") for q in re.findall("data-pop='([^']+)'", V.part(k))}: self.assertTrue(P.part(dict(urllib.parse.parse_qsl(q.replace("&amp;", "&")))), q)   # every cell has its panel

    def test_the_tree_holds_every_file(self):
        sea(); put("projects/sea/stills/s01-v1.png", b"x"); put("projects/sea/tmp/loose.png", b"x"); D._trees.clear(); D._made.clear()
        ts = D.shelf("sea"); s = next(t for t in ts if t["id"] == "s01"); self.assertEqual((s["main"], s["state"], s["tries"]), ("projects/sea/takes/s01-v2.mp4", "good", 2)); self.assertIn("projects/sea/stills/s01-v1.png", s["files"])   # one card for the still and both takes
        self.assertEqual(sorted(f for t in ts for f in t["files"]), [f"projects/sea/{f}" for f in ("stills/s01-v1.png", "takes/s01-v1.mp4", "takes/s01-v2.mp4", "tmp/loose.png")]); self.assertEqual([t["part"] for t in ts if "projects/sea/tmp/loose.png" in t["files"]], ["other"])

    def test_what_a_living_agent_thinks(self):
        sea(); f = put("agent-1.jsonl", ""); put("agent-1.meta.json", {"agentType": "lens", "description": "A take"}); say = lambda **b: json.dumps({"type": "assistant", "timestamp": iso(T0), "message": {"content": [b]}}) + "\n"
        with mock.patch.object(D.studio, "agents", lambda *a, **k: [f]):
            D.LIVE["agents"] = [("lens", "A take", "working", 0, "Pick")]; self.assertNotIn("thinks", V.part("kit"))
            f.write_text(say(type="thinking", thinking="<b>dry</b> hands") + say(type="thinking", thinking="") + say(type="tool_use", input={"command": "film.py pick sea s01"}) + json.dumps({"type": "user", "message": {"content": [{"type": "tool_result", "content": "SECRET"}]}}) + "\n", "utf-8")
            h = V.part("kit") + P.part({"w": "agent", "r": "lens", "t": "A take"}); self.assertEqual(h.count("&lt;b&gt;dry&lt;/b&gt; hands"), 2); self.assertIn("#work/sea/scenes/s01", h); self.assertNotIn("SECRET", h)
            with f.open("a", encoding="utf-8") as a: a.write(say(type="thinking", thinking="now the boat"))
            self.assertEqual([x for _, x in D.minds()["lens", "A take"]["thoughts"]], ["<b>dry</b> hands", "now the boat"])

    def test_grades_on_cards_and_in_the_map(self):
        sea(); put("projects/sea/script.md", "a boat"); row = lambda i, g, of: json.dumps({"t": T0, "kind": i.split(":")[0], "item": i, "grade": g, "by": "picky", "beside": "a real film", "why": "it <b>turns</b>", "of": of, "file": "takes/s01-v2.mp4"}) + "\n"
        self.assertNotIn("class='fig heat'", V.work({"p": "sea"})); put("projects/sea/grades.jsonl", row("script", "C", "old") + row("script", "B", "old") + row("pilot", "A", D.grade.now("sea", "pilot", "takes/s01-v2.mp4"))); D._made.clear(); D._trees.clear()
        self.assertEqual({r[1]: (r[2], r[7]) for r in D.grade_table("sea")}, {"script": ("B", True), "pilot": ("A", False)})   # the newest counts; void: the script changed since
        h = V.work({"p": "sea"}); self.assertIn("class='g-B stale'", h); self.assertIn("aria-label='grade A'", h); self.assertIn("it &lt;b&gt;turns", h)

    def test_spans_of_days_agree_with_the_hours(self):
        sea(); r = {x["name"]: x for x in D.ranges()}["All"]
        self.assertEqual((r["made"], r["good"], r["refused"], r["failed"], r["lost"], r["film"]), (2, 1, 1, 1, 1200, 4.0)); self.assertAlmostEqual(r["busy"], 2410, delta=1); self.assertEqual(sum(sum(v) for v in D.grid()["made"].values()), 2)
        D.LIVE |= {"gpu": {"used": 8192, "total": 12288}, "ram": (10, 64), "comfy": {"up": True, "vram": (2, .5)}}; g, total = D.memory()["gpu"]; self.assertEqual(([x[1] for x in g], total), ([6, 1.5, .5, 4], 12))   # the parts make the whole

    def test_first_try_is_the_same_count_as_render_tries(self):
        sea(); queued(3, "done", T0, T0 + 9, 5, "s05", "stills/x", ("image", "make")); queued(4, "waiting", T0, T0 + 9, None, "s06", "stills/y", ("image", "make"))
        for l in render.tries().splitlines():
            if m := re.match(r"(\S+) (\w+): (\d+) of (\d+) right .*?, (\d+) jobs(?:, (\d+))?", l):
                q = D.tried()[m[1], m[2]]; self.assertEqual((*D.share(list(q.values())), sum(x[2] for x in q.values())), (int(m[3]), int(m[4]), int(m[6] or 0), int(m[5])))
        self.assertEqual(len(D.tried()), 2)

    def test_the_page_says_the_same_first_try_and_every_piece_has_a_cell(self):
        sea(); r = D.quality()["first"][0]; ok, n, op = r["share"]; h = V.quality({})
        self.assertIn(f"{ok} of {n - op} judged were right at the first try" if n > op else "judged were right", h); self.assertNotIn(">-", h)
        ps = dict(D.pieces("sea", D.shelves())); self.assertTrue(ps["Shots"]); self.assertIn("data-k='pieces'", h)
        w = V.work({"p": "sea"}); self.assertIn("data-k='steps'", w); self.assertEqual(w.count("data-k='others'"), w.count("data-fit"))

    def test_what_is_not_begun_stands_in_one_card(self):
        sea(); one = D.shelf_view("sea")["things"][0]; none = [{**one, "id": f"x{i}", "name": f"x{i}", "main": "", "files": [], "busy": None, "text": ""} for i in range(4)]
        with unittest.mock.patch.object(D, "shelf_view", return_value={"things": [{**one, "main": one["main"] or "projects/sea/a.png"}, *none], "kinds": {}, "states": {}, "names": [("sea", "sea")], "one": None, "node": "sea", "other": 0}):
            h = V.work({"p": "sea"}); self.assertIn("Not begun", h); self.assertEqual(h.count("nothing made yet</span>"), 0)

    def test_reasons_only_when_sure(self):
        sea(); f = "projects/sea/takes/s01-v1.mp4"
        self.assertEqual(D.judged(f), ("refused", "no @1.0 two hands are dry")); self.assertEqual(D.quality()["why"][0][0], "Hands, faces or bodies not as asked"); self.assertEqual(D.quality()["lost"], {"clip": 1200})
        put("projects/lake/project.json", {"name": "lake"}); put("projects/lake/takes/s01-v1.mp4", b"x"); add("jobs.jsonl", job("d", T0 + 100, 5, "video.make", ["projects/lake/takes/s01-v1.mp4"])); add("verdicts.jsonl", {"job": "d", "pass": False})
        self.assertEqual(D.judged(f)[1], "no @1.0 two hands are dry"); self.assertEqual(D.judged("projects/lake/takes/s01-v1.mp4"), ("refused", ""))   # its question stands in no shot of lake

    def test_locked_models_count_for_comfyui(self):
        put(S / "engine.pid", "7 70")
        for mine, want in (((3.6, 3, 48), 40), ((3.6, 3, 5), 5), ((6, 3, 5), 6)):   # held back by what is in use; its own bytes; its working set
            with mock.patch.object(D.render, "born", return_value=70), mock.patch.object(D, "processes", return_value={7: mine, 8: (15, 6, 9), 9: (4, 4, 4)}), mock.patch.object(D, "kernel_gb", return_value=2): self.assertAlmostEqual(D.comfy_gb(52), want)
        with mock.patch.object(D.render, "born", return_value=71): self.assertEqual(D.comfy_gb(52), 0)   # the number belongs to another program now
        if os.name == "nt": self.assertGreater(D.processes()[os.getpid()][0], 0.005); self.assertTrue(0 < D.kernel_gb() < 100)

    def test_what_comes_next(self):
        sea(); t = time.time(); me = {"pid": os.getpid(), "born": render.born(os.getpid())}; put(S / "queue" / "worker.json", me)
        queued(5, "running", t - 300, t - 100, None, "s02", "takes/s02-v1", started=t - 100, child=me); queued(6, "waiting", t, t, None, "s02", "takes/s02-v2"); queued(7, "waiting", t, t, None, "s03", "x/y", ("song", "make")); queued(8, "waiting", t, t, None, "s04", "x/z", first=True)
        n = D.now(); self.assertEqual((n["on"], n["run"]["id"], n["run"]["usual"], n["run"]["n"]), (True, 5, 1210, 2)); self.assertAlmostEqual(n["run"]["left"], 1110, delta=3)
        self.assertEqual([(x["id"], x["usual"], x["sure"]) for x in n["next"]], [(8, 1210, True), (6, 1210, True), (7, None, True)]); self.assertEqual(n["unknown"], 1); self.assertAlmostEqual(n["end"], t + 1110 + 2420, delta=3)
        (S / "queue" / "worker.json").unlink(); render.Q.joinpath("00005.json").unlink(); self.assertIn("worker", [f["id"] for f in D.flags()])

    def test_flags_open_and_close(self):
        sea(); queued(9, "failed", T0, T0 + 50, 5, "s02", "takes/s02-v1", code=1); put(S / "queue" / "00009.log", "x\nFAILED: no such file\n"); fs = {f["id"]: f for f in D.flags()}
        self.assertEqual({i: f["level"] for i, f in fs.items()}, {"ask-sea-1": "ACT", "job-9": "CREW"})   # a fault stands in its production, open points
        self.assertIn("s01: hand", " ".join(D.points("sea")))
        self.assertIn("no such file", fs["job-9"]["what"])
        was = {}; self.assertEqual({r["do"] for r in D.note_flags(D.flags(), was)}, {"opened"}); self.assertEqual(D.note_flags(D.flags(), was), [])
        queued(10, "done", T0, T0 + 90, 5, "s02", "takes/s02-v1"); self.assertEqual([(r["do"], r["id"]) for r in D.note_flags(D.flags(), was)], [("closed", "job-9")])   # made again since
        for i in (11, 12):   # a check that says no is an answer: one flag for all of them, with the fault and not the last line
            queued(i, "failed", T0, T0 + 50, 5, f"L{i}", "", code=1); j = json.loads((S / "queue" / f"{i:05d}.json").read_text("utf-8")); j["cmd"] = ["look.py", "check", f"sound/L{i}.flac"]; put(S / "queue" / f"{i:05d}.json", j)
            put(S / "queue" / f"{i:05d}.log", f"L{i}.flac: FIX\n HARD loudness -18\n HARD words 33% off: 'a' -> 'b'\n not checked: how it sounds")
        f = {x["id"]: x for x in D.flags()}["checks-sea"]; self.assertEqual((f["level"], len(f["list"])), ("CREW", 2)); self.assertIn("2 checks said no: L12.flac: words 33% off", f["what"]); self.assertNotIn("not checked", f["what"])
        self.assertIn("checks said no", D.flag_news()); self.assertEqual(D.flag_news(), "")   # bossy is told once
        (S / "queue/00011.json").unlink(); self.assertEqual(D.flag_news(), "")   # fewer is no news
        j["id"] = 13; put(S / "queue/00013.json", j); put(S / "queue/00013.log", " HARD words 9% off"); self.assertIn("L12", D.flag_news()); self.assertEqual(D.flag_news(), "")   # as many as before, but another one
        for x in ("5", "null", "[[1]]", "{"): put(S / "flags-told.json", x); self.assertIn("checks said no", D.flag_news())
        h = V.flags({}); self.assertIn("<details class=fbox", h); self.assertIn("1 needs you", h); self.assertIn("1 for the crew", h)

    def test_a_weak_charger(self):
        t = time.time(); r = lambda m, b, p=1: {"t": t - m * 60, "bat": b, "plug": p}
        self.assertEqual(D.weak_charger([r(39, 38), r(20, 34), r(0, 31)])[:2], (38, 31))
        for rs in ([], [r(39, 38), r(0, 38)], [r(5, 38), r(0, 34)], [r(39, 60, 0), r(12, 40), r(0, 41)], [r(39, 60, 0), r(0, 40, 0)]):
            self.assertIsNone(D.weak_charger(rs))

    def test_disk_steps_tokens(self):
        t = time.time(); r = lambda h, g: {"t": t - h * 3600, "disk": g}
        with mock.patch.object(D.care, "free", lambda: 100.0):
            self.assertAlmostEqual(D.disk([r(10, 200), r(0, 100)])[1], 10, places=1); self.assertIsNone(D.disk([r(1, 200), r(0, 100)])[1]); self.assertIsNone(D.disk([r(10, 100), r(0, 100)])[1])
        e = [{"t": iso(t), "m": "\r 10%| | 2/8 [00:01"}]; self.assertEqual(D.steps(e)[:2], (2, 8)); self.assertIsNone(D.steps(e + [{"t": iso(t), "m": "Prompt executed in 3 s"}])); self.assertIsNone(D.steps([]))
        u = lambda i, o: json.dumps({"message": {"id": f"msg_{i}", "usage": {"input_tokens": 2, "cache_creation_input_tokens": 10, "cache_read_input_tokens": 100, "output_tokens": o}}, "type": "assistant", "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S.000Z", time.gmtime())}, separators=(",", ":")) + "\n"
        f = put(R / "claude" / "a.jsonl", u("a", 5) + u("a", 5) + u("b", 7) + '{"half'); b = D.count_tokens([(f, "picky")], {}); self.assertEqual(D.tokens(b)[0][2], [24, 200, 12])
        f.write_text(u("a", 5) + u("a", 5) + u("b", 7) + u("c", 1)); self.assertEqual(D.tokens(D.count_tokens([(f, "picky")], b))[0][2], [36, 300, 13])


class Preview(unittest.TestCase):
    """The look at the running job, with a made-up ComfyUI: it keeps the newest picture and never stops a job."""
    def talk(self, frames, head=b"HTTP/1.1 101 Switching Protocols\r\n\r\n"):
        import engine, struct, threading
        def f(op, b): return bytes([op]) + (bytes([len(b)]) if len(b) < 126 else b"\x7e" + struct.pack(">H", len(b)) if len(b) < 65536 else b"\x7f" + struct.pack(">Q", len(b))) + b
        srv = socket.create_server(("127.0.0.1", 0)); got = []
        def serve():
            with contextlib.suppress(OSError):
                c, _ = srv.accept(); got.append(c.recv(4096))
                b = head + b"".join(x if isinstance(x, bytes) else f(*x) for x in frames)
                for i in range(0, len(b), 7000): c.sendall(b[i:i + 7000]); time.sleep(0.01)   # in pieces that cut frames in the middle
                c.close()
        threading.Thread(target=serve, daemon=True).start(); out = R / "look"; out.mkdir(exist_ok=True)
        for x in out.iterdir(): x.unlink()
        with mock.patch.multiple(engine, PORT=srv.getsockname()[1], STATE=out):
            l = engine.Look("abc", "image.make", "64x64")
            if l.s: l.start(); l.join(8)
        srv.close(); self.assertFalse(l.is_alive()); return l, got, out

    def test_the_newest_picture_with_its_step(self):
        step = lambda n: (0x81, json.dumps({"type": "progress", "data": {"value": n, "max": 6}}).encode()); jpg = lambda c, n: (0x82, b"\0\0\0\1\0\0\0\1\xff\xd8" + c * n)
        l, got, out = self.talk([(0x81, b'{"type": "status"}'), step(1), jpg(b"a", 50), step(2), jpg(b"b", 70000), (0x82, b"\0\0\0\3text"), (0x88, b"")])
        self.assertIn(b"GET /ws?clientId=abc", got[0]); self.assertEqual((out / "preview.jpg").read_bytes(), b"\xff\xd8" + b"b" * 70000)
        d = json.loads((out / "preview.json").read_text()); self.assertEqual((d["step"], d["of"], d["pid"], d["tag"]), (2, 6, os.getpid(), "image.make")); self.assertEqual(sorted(x.name for x in out.iterdir()), ["preview.jpg", "preview.json"])

    def test_the_tape_keeps_an_hour_in_memory(self):
        import io, zlib
        d = R / "tape"; d.mkdir(exist_ok=True); t = dash_tape.Tape(); now = time.time(); jpg = lambda c, n=100: b"\xff\xd8" + c * n
        def show(b, at=now, **m): (d / "preview.jpg").write_bytes(b); (d / "preview.json").write_text(json.dumps({"at": at, "step": 1, "of": 6, "tag": "image.make", "pid": 5, "sum": zlib.crc32(b), **m})); os.utime(d / "preview.json", ns=(time.time_ns(), show.n)); show.n += 10**9
        show.n = 10**18; self.assertFalse(t.look(d)); show(jpg(b"a")); self.assertTrue(t.look(d)); self.assertFalse(t.look(d))   # once
        show(jpg(b"a"), step=2); self.assertFalse(t.look(d)); show(jpg(b"b"), sum=1); self.assertFalse(t.look(d))   # the same picture; another picture than its words
        show(b"no picture"); self.assertFalse(t.look(d)); (d / "preview.json").write_text("{"); self.assertFalse(t.look(d)); show(jpg(b"c"), step=3); self.assertTrue(t.look(d)); self.assertEqual([(x["n"], x["step"]) for x in t.list()], [(1, 1), (2, 3)])
        h = io.BytesIO(); t.dump(h); u = dash_tape.Tape(); u.load(io.BytesIO(h.getvalue())); self.assertEqual((u.list(), u.get(1), u.size, u.n), (t.list(), jpg(b"a"), t.size, 2)); u.add({"at": now}, b"x"); self.assertEqual(list(u.pics), [1, 2, 3])
        v = dash_tape.Tape(); v.load(io.BytesIO(h.getvalue()[:-50])); self.assertEqual(len(v.pics), 1)   # cut off on the way: what is whole
        t.trim(now=now + 3599); self.assertEqual(len(t.pics), 2); t.trim(now=now + 3601); self.assertEqual((t.pics, t.size), ({}, 0))
        for i in range(10): t.add({"at": now}, b"x" * 100)
        with mock.patch.object(dash_tape, "CAP", 800): t.trim(99); self.assertEqual(len(t.pics), 8); t.trim(4); self.assertEqual(list(t.pics), list(range(t.n - 3, t.n + 1))); t.trim(0); self.assertEqual(t.size, 0)

    def test_a_picture_belongs_to_its_job(self):
        clear(); sea(); (S / "queue" / "00002.json").unlink(); t = time.time()   # its end lies within the last hour at the start of a clock hour
        queued(5, "running", t - 90, t, None, "s02", "takes/s02-v1", started=t - 60, child={"pid": 77, "born": 1}); queued(6, "done", t - 200, t - 100, 50, "s03", "stills/s03-v1", ("image", "make")); queued(7, "failed", t - 9000, t - 8000, 50, "s04")
        x = D.live([{"n": n, "at": at, "step": 1, "of": 8, "tag": tag, "pid": pid} for n, at, tag, pid in ((1, t - 120, "image.make", 3), (2, t - 30, "video.make", 77), (3, t - 20, "song.make", 9))])
        for steps, want in (([0, 1], None), ([1, 1], None), ([0, 8], None), ([3, 8], [3, 8])):
            D.LIVE["comfy"] = {"steps": steps, "steps_at": t}; self.assertEqual(D.live([])["run"]["step"], want)   # 0 of 1 is the loader
        self.assertEqual([f[2] for f in x["frames"]], [6, 5, "x9"]); self.assertEqual((x["run"]["id"], [j["id"] for j in x["jobs"]]), (5, [6, 5, "x9"])); self.assertIsNone(x["jobs"][1]["end"])   # what ended over an hour ago is gone

    def test_a_fault_ends_the_look_and_nothing_else(self):
        for frames in ([(0x81, b"no json")], [b"\x82\x7f\xff"], [], [(0x81, b'{"type": "progress"}')]): self.talk(frames)
        self.assertIsNone(self.talk([], b"HTTP/1.1 403 no\r\n\r\n")[0].s); import engine
        with mock.patch.object(engine, "PORT", 1): self.assertIsNone(engine.Look("a", "b", "c").s)

    def test_the_job_asks_for_it_only_with_h3(self):
        import engine; asked = []
        def call(path, data=None, timeout=30):
            if path == "/prompt": asked.append(data); return {"prompt_id": "p"}
            return {"p": {"status": {"status_str": "success"}, "outputs": {}}}
        for unet, sock, want in (("minimax_h3_image_x.safetensors", True, "latent2rgb"), ("minimax_h3_image_x.safetensors", None, None), ("other.safetensors", True, None)):
            look = mock.Mock(s=sock)
            with mock.patch.multiple(engine, call=call, start=lambda *a: None, fill=lambda g: g, STATE=R / "look2", LINE=R, Watch=mock.Mock(return_value=mock.Mock(peak=0)), Look=mock.Mock(return_value=look)):
                engine.run({"1": {"class_type": "U", "inputs": {"unet_name": unet}}}, limit=9)
            self.assertEqual((asked[-1].get("extra_data") or {}).get("preview_method"), want)


class Small(unittest.TestCase):
    """The small pictures: made ahead, what a page waits for first."""
    def test_a_visible_one_first_and_once(self):   # before the tests that start workers: those would take from this line too
        import dash, queue; T = dash.Thumbs; T.asked.clear(); T.bad.clear()
        fs = [put(f"projects/sea/stills/q{i}.png", b"x%d" % i) for i in range(4)]
        with mock.patch.multiple(T, DIR=R / "thumbs1", wait=queue.PriorityQueue()):
            for f in fs[:3]: T.want(f)
            T.want(fs[0]); T.want(fs[3], True); T.want(fs[2], True); T.want(fs[2], True)
            order = [T.wait.get()[2].stem for _ in range(T.wait.qsize())]; self.assertEqual(order, ["q2", "q3", "q0", "q1", "q2"])   # the last one is the old wish: run() skips it
        T.asked.clear()

    def test_made_ahead_and_what_cannot_be_shown(self):
        import dash, threading; from PIL import Image; T = dash.Thumbs; clear(); sea(); os.makedirs(R / "projects/sea/stills", exist_ok=True)
        def look(p):
            with Image.open(p) as i: return i.size
        Image.new("RGB", (1600, 900), "red").save(R / "projects/sea/stills/s02-v1.png"); Image.new("RGBA", (300, 200)).save(R / "projects/sea/stills/s02-v2.png"); put("projects/sea/stills/bad.png", b"no picture")
        queued(5, "running", time.time() - 9, time.time(), None, "s02", "takes/s02-v1", ("video", "make", str(R / "projects/sea/stills/s02-v1.png")), started=time.time() - 5)
        self.assertEqual(D.soon()[0], "projects/sea/stills/s02-v1.png")
        with mock.patch.object(T, "DIR", S / "thumbs"):
            for fn in (T.run, T.run, T.ahead): threading.Thread(target=fn, daemon=True).start()
            a = R / "projects/sea/stills/s02-v1.png"; end = time.time() + 15
            while time.time() < end and not (T.path(a, 400).exists() and T.path(a, 960).exists()): time.sleep(0.05)
            self.assertEqual([look(T.path(a, w)) for w in (400, 960)], [(400, 225), (960, 540)])   # nobody asked
            b = R / "projects/sea/stills/s02-v2.png"; end = time.time() + 15
            while time.time() < end and not T.get(b, 400): pass
            self.assertEqual(look(T.get(b, 400)), (300, 200)); end = time.time() + 15
            while time.time() < end and T.get(R / "projects/sea/stills/bad.png", 400) is False: pass
            T.path(b, 960).unlink(); end = time.time() + 15   # only the small one is there, as from an older kit
            while time.time() < end and not T.get(b, 960): pass
            self.assertEqual(look(T.get(b, 960)), (300, 200))
            self.assertIsNone(T.get(R / "projects/sea/stills/bad.png", 400)); self.assertTrue(T.ready("projects/sea/stills/bad.png")); self.assertTrue(T.ready("projects/sea/stills/gone.png"))

    def test_the_wall_waits_for_the_picture(self):
        clear(); sea(); [put(f"projects/sea/stills/w{i}.png", b"x") for i in range(8)]; add("jobs.jsonl", *(job(f"w{i}", T0 + 4300 + i, 5, made=[f"projects/sea/stills/w{i}.png"]) for i in range(8)))
        shown = lambda: re.findall(r"data-f='projects/sea/stills/(w\d)", V.now({}).split("class=last")[1])
        with mock.patch.object(V, "READY", lambda f, make: "w7" not in f): self.assertEqual(shown(), ["w6", "w5", "w4", "w3", "w2", "w1"])
        self.assertEqual(shown()[0], "w7")

    def test_before_the_first_work_the_page_shows_what_can_be_made(self):
        clear(); h = V.work({}); self.assertIn("Who does what", h); self.assertIn("Picture book", h); self.assertIn("• panels:", h); self.assertIn("Yonkoma", V.now({})); self.assertIn("what each piece will have to pass", V.quality({}))
        sea(); self.assertIn("wtree", V.work({})); self.assertNotIn("Yonkoma", V.now({})); self.assertNotIn("will have to pass", V.quality({}))

    def test_empty_rows_and_columns_fold(self):
        h = V.grid_of([("A", ""), ("B", ""), ("C", "")], [("x", "x", ["<i>1</i>", "<i></i>", "<i>2</i>"], ""), ("y", "y", ["<i></i>"] * 3, "")]); self.assertIn("+2 quiet", h); self.assertIn("B, y", h); self.assertNotIn("data-k='y'", h); self.assertIn("repeat(2,", h)


class Server(unittest.TestCase):
    """A real server on a free port, in this throwaway root."""
    @classmethod
    def setUpClass(cls):
        clear(); sea(); put("projects/sea/secret.json", "{}"); put("projects/sea/script.md", "<script>x</script>"); put("projects/sea/.hidden/a.png", b"x"); put("private.png", b"x"); put(".claude/kit.json", {})
        put("projects/bad/project.json", {"name": "bad", "kind": "film", "stage": "<img src=x onerror=alert(1)>", "idea": "'><script>alert(2)</script>", "next": "\"&", "faults": [{"n": 1, "text": "<b>x</b>'", "fixed": False}]})
        with socket.socket() as s:
            s.bind(("127.0.0.1", 0)); cls.port = s.getsockname()[1]
        cls.p = subprocess.Popen([sys.executable, "-X", "utf8", str(K / "dash.py"), "--port", str(cls.port)], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True); cls.p.stdout.readline(); time.sleep(0.5)
        cls.key = re.search(r"name=key value='([^']+)'", cls.ask("/")[1].decode())[1]

    @classmethod
    def tearDownClass(cls):
        cls.p.kill(); cls.p.stdout.close(); cls.p.wait()

    @classmethod
    def ask(cls, path, how="GET", body=None, **head):
        c = http.client.HTTPConnection("127.0.0.1", cls.port, timeout=20)
        try:
            c.request(how, path, body, {k.replace("_", "-"): v for k, v in head.items()}); r = c.getresponse(); return r.status, r.read(), r
        finally:
            c.close()

    def do(self, what, **f):
        s, b, _ = self.ask("/" + what, "POST", urllib.parse.urlencode({"key": self.key, **f}), Accept="application/json"); return s, json.loads(b) if s == 200 else b

    def test_only_media_of_the_kit_goes_out(self):
        self.assertEqual(self.ask("/file/projects/sea/takes/s01-v1.mp4")[1], bytes(range(200)))
        for p in ("private.png", "projects/../private.png", "projects/sea/..%2f..%2f..%2fprivate.png", "projects/sea/secret.json", "projects/sea/project.json", "projects/sea/.hidden/a.png", ".claude/kit.json", "C:/Windows/win.ini", "/C:/Windows/win.ini", "%5C%5Clocalhost%5Cc$%5Cx.png", "projects\\..\\private.png", "projects/sea/takes/s01-v1.mp4:x.png", "projects/sea/takes", "projects/sea/a%00.png", ""):
            for way in ("/file/", "/thumb/"):
                self.assertEqual(self.ask(way + p.replace("\\", "%5C"))[0], 404, way + p)
        self.assertEqual(self.ask("/part/item?f=../private.png")[0], 404); self.assertEqual(self.ask("/part/item?f=x")[0], 404); self.assertEqual(self.ask("/part/item?f=projects/../private.png")[0], 404); self.assertEqual(self.ask("/part/production?name=..")[0], 404); self.assertEqual(self.ask("/part/nothing")[0], 404); self.assertEqual(self.ask("/part/pop?w=file&f=../private.png")[0], 404); self.assertEqual([self.ask(x)[0] for x in ("/preview.jpg", "/frame/1", "/frame/x", "/frame/../1", "/frame/")], [404] * 5)
        s, b, h = self.ask("/live"); self.assertEqual((s, set(json.loads(b))), (200, {"run", "jobs", "frames"})); self.assertEqual(self.ask("/live", If_None_Match=h.headers["ETag"])[0], 304); self.assertEqual(self.ask("/live", Host="evil.example")[0], 404)
        self.assertEqual(self.ask("/file/projects/sea/script.md")[2].headers["Content-Type"], "text/plain; charset=utf-8")

    def test_range(self):
        f = "/file/projects/sea/takes/s01-v1.mp4"
        for r, want, words in (("bytes=0-9", bytes(range(10)), "bytes 0-9/200"), ("bytes=190-", bytes(range(190, 200)), "bytes 190-199/200"), ("bytes=-5", bytes(range(195, 200)), "bytes 195-199/200"), ("bytes=195-999", bytes(range(195, 200)), "bytes 195-199/200")):
            s, b, h = self.ask(f, Range=r); self.assertEqual((s, b, h.headers["Content-Range"]), (206, want, words))
        self.assertEqual(self.ask(f, Range="bytes=200-")[0], 416); self.assertEqual(self.ask(f, Range="bytes=x")[0], 200)

    def test_an_unchanged_part_costs_nothing_and_heads_are_strict(self):
        s, b, h = self.ask("/part/settings"); self.assertEqual(s, 200); s, b, _ = self.ask("/part/settings", If_None_Match=h.headers["ETag"]); self.assertEqual((s, b), (304, b""))
        c = h.headers["Content-Security-Policy"]; self.assertIn("default-src 'none'", c); self.assertIn("script-src 'self';", c); self.assertIn("img-src 'self'", c); self.assertEqual((h.headers["X-Frame-Options"], h.headers["X-Content-Type-Options"]), ("DENY", "nosniff"))
        page = self.ask("/")[1].decode(); self.assertNotIn("<script>", page); self.assertIn("<title>Claude Media Crew</title>", page); self.assertEqual(self.ask("/", Host="evil.example")[0], 404); self.assertEqual(self.ask("/part/now", Host="evil.example")[0], 404)
        s, b, h = self.ask("/dash.js", Accept_Encoding="gzip"); self.assertEqual((h.headers["Content-Encoding"], gzip.decompress(b)), ("gzip", (K / "dash.js").read_bytes()))
        if (K.parent / "assets" / "claude-media-crew-mark.svg").is_file():
            self.assertEqual(self.ask("/icon.svg")[2].headers["Content-Type"], "image/svg+xml"); self.assertEqual(self.ask("/favicon.ico")[0], 200)

    def test_every_text_is_escaped(self):
        for p in ("productions", "production?name=bad", "flags", "work", "now", "quality", "kit", "library", "machine", "settings", "log?what=mail", "log?what=lessons", "pop?w=hour&p=sea", "pop?w=shot&p=sea&i=s01"):
            s, b, _ = self.ask("/part/" + p); self.assertEqual(s, 200, p)
            for x in (b"<script", b"<img src=x", b"<b>x</b>"): self.assertNotIn(x, b, p)
        self.assertIn(b"&lt;script&gt;", self.ask("/part/production?name=bad")[1]); self.assertNotIn(b"<script>x", self.ask("/?note=%3Cscript%3Ex")[1])
        out = subprocess.run([sys.executable, "-X", "utf8", str(K / "dash.py"), "print"], capture_output=True, text=True, encoding="utf-8").stdout; self.assertIn("&lt;script&gt;", out); self.assertNotIn("<script>alert", out)

    def test_actions_need_the_key_and_are_no_approval(self):
        for f in ({}, {"key": "x"}, {"key": "é"}): self.assertEqual(self.ask("/set", "POST", urllib.parse.urlencode({"name": "limits.video", "value": "5", **f}))[0], 403)
        self.assertEqual(self.ask("/set", "POST", urllib.parse.urlencode({"key": self.key, "name": "limits.video", "value": "5"}), Host="evil.example")[0], 403); self.assertEqual(self.do("approve", name="sea")[0], 404)
        self.assertEqual(self.do("set", name="limits.video", value="5")[1], {"ok": True, "note": "Saved: limits.video = 5"}); self.assertEqual(json.loads((R / ".claude/kit.json").read_text("utf-8"))["limits.video"], 5); self.assertIn("nothing to do", self.do("start")[1]["note"]); self.assertFalse(self.do("set", name="limits.video", value="500")[1]["ok"]); self.assertFalse(self.do("set", name="nothing", value="1")[1]["ok"])
        f = "projects/sea/takes/s01-v1.mp4"; self.assertTrue(self.do("say", file=f, sec="2.5", text="yes, approved")[1]["ok"]); m = mail.rows()[-1]
        self.assertEqual((m["to"], m["kind"], m["project"]), ("bossy", "note", "sea")); self.assertIn(f"Note on {f} at 2.5 s: yes, approved", m["text"]); self.assertIn("never an approval", m["text"]); self.assertFalse((S / "owner.jsonl").exists())
        for bad in ({"file": "private.png", "text": "x"}, {"file": f, "text": " "}, {"file": f, "text": "x", "sec": "1;2"}): self.assertFalse(self.do("say", **bad)[1]["ok"])

    def test_the_page_finds_its_way_back(self):
        """The server goes away and comes back: the page says so meanwhile and goes on by itself."""
        try:
            from playwright.sync_api import Error, sync_playwright
        except ImportError:
            self.skipTest("no playwright")
        with socket.socket() as s:
            s.bind(("127.0.0.1", 0)); port = s.getsockname()[1]
        def serve():
            p = subprocess.Popen([sys.executable, "-X", "utf8", str(K / "dash.py"), "--port", str(port)], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True); p.stdout.readline(); return p
        def off(): p.kill(); p.stdout.close(); p.wait()
        p = serve()
        try:
            with sync_playwright() as w:
                try:
                    b = w.chromium.launch(channel="chrome", headless=True)
                except Error:
                    self.skipTest("no browser")
                g = b.new_page(); asked = []; g.on("request", lambda r: asked.append(r.url)); g.goto(f"http://127.0.0.1:{port}/#now"); g.wait_for_selector("#live.ok"); g.wait_for_timeout(3000); self.assertGreater(len([u for u in asked if u.endswith("/live")]), 1)
                off(); g.wait_for_selector("#live.bad", timeout=6000); self.assertIn("asking again", g.inner_text("#live")); g.wait_for_timeout(2500)
                p = serve(); g.wait_for_selector("#live.ok", timeout=8000); n = len(asked); g.wait_for_timeout(2500); self.assertGreater(len(asked), n); b.close()
        finally:
            off()

    def test_new_code_starts_the_page_again(self):
        import shutil
        k = R / "copy" / "kitlib"; shutil.copytree(K, k, ignore=shutil.ignore_patterns("tests", "__pycache__"))
        with socket.socket() as s:
            s.bind(("127.0.0.1", 0)); port = s.getsockname()[1]
        p = subprocess.Popen([sys.executable, "-X", "utf8", str(k / "dash.py"), "--port", str(port)], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True); p.stdout.readline(); new = 0
        def key():
            with contextlib.suppress(OSError, http.client.HTTPException, TypeError):
                c = http.client.HTTPConnection("127.0.0.1", port, timeout=5); c.request("GET", "/"); b = c.getresponse().read().decode(); c.close(); return re.search(r"name=key value='([^']+)'", b)[1]
        try:
            old = key(); (k / "beats.py").write_text("def broken(:"); time.sleep(6); self.assertEqual(key(), old); self.assertIsNone(p.poll())   # half a file: the old page stays
            (k / "beats.py").write_text("x = 1\n"); end = time.time() + 25
            while time.time() < end and key() in (None, old): time.sleep(0.3)
            self.assertNotIn(key(), (None, old)); p.wait(5)
        finally:
            p.kill(); p.stdout.close(); p.wait()
            for l in subprocess.run(["netstat", "-ano"], capture_output=True, text=True).stdout.splitlines():
                if f"127.0.0.1:{port} " in l and "LISTENING" in l: subprocess.run(["taskkill", "/PID", l.split()[-1], "/F"], capture_output=True)


if __name__ == "__main__":
    unittest.main()
