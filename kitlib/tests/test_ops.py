"""Every operation that needs no model, run on made samples and measured; the door of media.py for verbs of other files. No GPU, no ComfyUI. Run: python -X utf8 test_ops.py"""
import contextlib, io, json, os, sys, tempfile, unittest
from pathlib import Path
from unittest import mock

os.environ["MEDIA_PORT"] = "1"   # never the real ComfyUI
ROOT = tempfile.TemporaryDirectory(prefix="ops-root-", ignore_cleanup_errors=True); os.environ["MEDIA_ROOT"] = ROOT.name   # nor the real productions
K = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(K))
import clips, engine, media, ops   # noqa: E402


class T(unittest.TestCase):
    def part(self, n, of=6):
        rs = [r for r in ops.rows() if r["status"] == "have" and r["needs"] == "none"]; self.assertGreater(len(rs), 4)
        bad = [f"{r['id']}: {why}" for r, ok, why, _ in ops.run(rs[n::of], 2) if not ok]; self.assertEqual(bad, [], "\n".join(bad))

    def test_operations_a(self): self.part(0)
    def test_operations_b(self): self.part(1)
    def test_operations_c(self): self.part(2)
    def test_operations_d(self): self.part(3)
    def test_operations_e(self): self.part(4)
    def test_operations_f(self): self.part(5)

    def test_the_list_itself(self):
        self.assertEqual(ops.lint(), [])
        import importlib
        for m in set(media.MORE.values()):   # no verb twice, none without a row in the list
            for (kind, v), (_, use, what, _o) in importlib.import_module(m).VERBS.items():
                self.assertNotRegex((K / "media.py").read_text("utf-8"), rf'v == "{v}" and o.kind == "{kind}"')
                self.assertTrue(any(f"media.py {kind} {v} " in r.get("command", "") + " " for r in ops.rows()), f"{kind} {v} has no row in operations/")

    def test_a_wrong_result_is_seen(self):
        """A command that does nothing, one that breaks, one that spoils its source."""
        row = lambda **k: {"id": "x/y", "needs": "none", "status": "have", "command": "media.py audio gain {sound} --db -6 --out {out}", "measure": "near(rms(out) - rms(s['sound']), -6, 0.1)", **k}
        self.assertTrue(ops.run([row()])[0][1])
        r = ops.run([row(command="media.py audio gain {sound} --db 0 --out {out}")])[0]; self.assertFalse(r[1]); self.assertIn("rms(out)", r[2])
        self.assertFalse(ops.run([row(command="media.py audio gain nope.wav --out {out}")])[0][1]); self.assertFalse(ops.run([row(exit=1)])[0][1])
        import measure
        def spoil(o): Path(o.files[0]).write_bytes(b"x"); return {"files": [o.files[0]]}
        with mock.patch.object(media, "elsewhere", lambda a: (spoil, "", "", {})): self.assertRaisesRegex(ops.No, "wrote over its source", ops.run, [row(command="media.py audio nope {sound} --out {out}", measure="True")])

    def test_the_door(self):
        with tempfile.TemporaryDirectory() as t:
            a, seen = Path(t) / "a.wav", {}; a.write_bytes(b"x"); (Path(t) / "w.txt").write_text("words", "utf-8")
            def do(o): seen.update(vars(o)); return {"files": [Path(o.out + ".wav")], "say": ["done"]}
            v = (do, "F [--under S]", "x", {"--under": {}, "--text": {}, "--db": {"type": float, "default": -10.0}})
            with mock.patch.object(media, "elsewhere", lambda a: v), contextlib.redirect_stdout(io.StringIO()) as out, contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(media.main(["audio", "duck", str(a), "--text", f"@{t}/w.txt", "--out", f"{t}/b"]), 0); self.assertEqual((seen["db"], seen["text"]), (-10.0, "words")); self.assertIn("done", out.getvalue())
                for bad in ([str(a), "--out", f"{t}/a"], [f"{t}/none.wav"], [str(a), "--under", f"{t}/b.wav", "--out", f"{t}/b"] if (Path(t) / "b.wav").write_bytes(b"x") else [], [str(a), "--text", "@nope.txt"]): self.assertRaises(engine.EngineError, media.main, ["audio", "duck", *bad])
                self.assertRaises(SystemExit, media.main, ["audio", "duck", str(a), "--unknown", "1"]); self.assertEqual(media.ready(["audio", "duck", f"{t}/none.wav"]), [f"no such file: {t}/none.wav"]); self.assertEqual(media.ready(["audio", "duck", f"{t}/none.wav"], [str(Path(t, "none").resolve()).lower()]), [])
                self.assertEqual(media.ready(["audio", "duck", str(a), "--unknown", "1"])[0][:15], "wrong arguments")

    def test_a_phone_photo_is_worked_on_upright(self):
        from PIL import Image
        with tempfile.TemporaryDirectory() as t:
            im = Image.new("RGB", (80, 60), "red"); im.paste("blue", (0, 0, 20, 60)); x = Image.Exif(); x[0x112] = 6; f = f"{t}/a.jpg"; im.save(f, exif=x, quality=95); im.save(f"{t}/b.png"); before, seen = Path(f).read_bytes(), []
            def image(o):
                for p in (*o.files, o.mask):
                    with Image.open(p) as y: seen.append((y.size, y.getexif().get(0x112, 1), y.convert("RGB").getpixel((y.width // 2, 5)), Path(p).name))
                return {"files": [], "job": ""}
            with mock.patch.object(media, "image", image), contextlib.redirect_stdout(io.StringIO()): media.main(["image", "inpaint", f, f"{t}/b.png", "--mask", f, "--text", "a cup", "--out", f"{t}/o"])
            self.assertEqual([s[:2] for s in seen], [((60, 80), 1), ((80, 60), 1), ((60, 80), 1)]); self.assertGreater(seen[0][2][2], 200); self.assertEqual(seen[1][3], "b.png"); self.assertEqual(Path(f).read_bytes(), before)

    def test_a_source_is_never_hit_by_a_side_file(self):
        from PIL import Image
        with tempfile.TemporaryDirectory() as t:
            t = Path(t); f, g = t / "a-in.png", t / "b-1.png"
            for x in (f, g): Image.new("RGB", (8, 8), "red").save(x)
            was = f.read_bytes(), g.read_bytes()
            def gone(o): f.unlink(); return {"files": []}
            def over(o): g.write_bytes(b"new"); return {"files": []}
            def crash(o): f.write_bytes(b"x"); raise ValueError("odd")
            opts = {"--layer": {"action": "append"}}
            for do, a, want in ((gone, [str(f), "--out", str(t / "a")], "put back"), (over, [str(f), "--layer", f"file={g} at=0,0", "--out", str(t / "b")], "put back"), (crash, [str(f), "--out", str(t / "a")], "ValueError: odd")):
                with mock.patch.object(media, "elsewhere", lambda _: (do, "", "", opts)): self.assertRaisesRegex(engine.EngineError, want, media.main, ["image", "nope", *a])
                self.assertEqual((f.read_bytes(), g.read_bytes()), was)
            for form in ({"layers": [{"file": "b.png"}]}, [{"file": "b.png"}]):   # named only inside the list
                b = t / "b.png"; Image.new("RGB", (8, 8), "blue").save(b); was = b.read_bytes(); (t / "L.json").write_text(json.dumps(form), "utf-8")
                with contextlib.redirect_stdout(io.StringIO()): self.assertRaises(engine.EngineError, media.main, ["image", "layers", str(t / "L.json"), "--out", str(t / "b")]); self.assertEqual(b.read_bytes(), was); media.main(["image", "layers", str(t / "L.json"), "--out", str(t / "c")])
                self.assertTrue((t / "c.png").is_file())
            m = t / "मास्क.png"; Image.new("L", (8, 8), 255).save(m); was = m.read_bytes(); (t / "L.json").write_text(json.dumps([{"file": m.name}]), "utf-8")   # Python writes the name as \\u092e
            for a in ([str(t / "L.json")], ["--layer", f"file={f} mask={m} at=0,0"], ["--layer", f"mask={m} file={f}"]): self.assertRaisesRegex(engine.EngineError, "overwrite", media.main, ["image", "layers", *a, "--out", str(m.with_suffix(""))]); self.assertEqual(m.read_bytes(), was)
            self.assertRaisesRegex(engine.EngineError, "overwrite", media.main, ["image", "inpaint", str(f), "--mask", str(m), "--text", "a cup", "--out", str(m.with_suffix(""))])
            for do in (f'hide --mask "{m}"', f"hide --mask '{m}'"):
                with contextlib.redirect_stdout(io.StringIO()): self.assertEqual(media.ready(["image", "batch", str(f), "--do", do, "--out", str(t / "many")]), [])
            self.assertEqual(media.ready(["image", "batch", str(f), "--do", 'write --text "see x.png"', "--out", str(t / "many")]), []); self.assertEqual(media.ready(["image", "layers", "--layer", f"file={f} name=x.png", "--out", str(t / "p")]), [])
            s = t / "v-mask.mp4"; s.write_bytes(b"clip")   # the old verbs too: a side file named like the source
            def side(o): s.write_bytes(b"new"); return {"files": []}
            with mock.patch.object(media, "video", side): self.assertRaisesRegex(engine.EngineError, "put back", media.main, ["video", "trim", str(s), "--out", str(t / "v")])
            self.assertEqual(s.read_bytes(), b"clip")
            (t / "many").mkdir(); n = t / "many" / f.name; m.replace(n)
            self.assertRaisesRegex(engine.EngineError, "which --do uses", media.main, ["image", "batch", str(f), "--do", f'hide --mask "{n}"', "--out", str(t / "many")]); self.assertEqual(n.read_bytes(), was)
            for a in (["image", "inpaint", str(f), "--mask", "no.png", "--text", "a cup"], ["voice", "clone", "--ref", "no.wav", "--text", "hello"], ["image", "layers", str(f), "--layer", "file=no.png at=0,0"]): self.assertIn("no such file: no.", "".join(media.ready(a)), a)

    def test_a_test_never_passes_a_real_film(self):
        import film, gate, lib
        self.assertTrue(lib.trial())
        with tempfile.TemporaryDirectory() as t:
            t = Path(t); cut = t / "a.mp4"; cut.write_bytes(b"x"); known = {"edit": "e", "bytes": 1}
            (t / "a.mp4.verdict.json").write_text(json.dumps({**known, "pass": True, "by": "ops.py trial", "test": "nobody"}), "utf-8")
            for root in (t, t / "ops-root-x", Path(ROOT.name) / ".." / t.name):
                with mock.patch.multiple(lib, PROJECTS=root / "projects"), mock.patch.multiple(film, newest=lambda *a: (t, "", cut, known)), mock.patch.multiple(gate, points=lambda *a: [], unasked=lambda *a: []):
                    self.assertFalse(lib.trial()); self.assertRaisesRegex(film.No, "comes from a test", film.deliver, "t-real")
                    self.assertRaisesRegex(engine.EngineError, "only for a trial", clips.main, ["plant", "test-verdict", str(cut), str(t / "o"), "t-real"])

    def test_half_an_answer_is_asked_again(self):
        """Seen on a full PC: ffprobe ends with 0, but a piece in the middle of its answer is missing."""
        import measure, subprocess
        whole, hole, n = '{"streams": [{"a": 1}], "format": {}}', '{"streams": [{"a": 1} "format": {}}', []
        def run(cmd, **k): n.append(1); t = whole if len(n) % 3 == 0 else hole; return subprocess.CompletedProcess(cmd, 0, t if k.get("text") else t.encode(), "")
        with mock.patch.object(subprocess, "run", run):
            self.assertEqual(media.ask("x.mp4"), json.loads(whole)); self.assertEqual(len(n), 3); self.assertEqual(measure.heard("ffprobe"), whole.encode()); self.assertEqual(len(n), 6)
        with mock.patch.object(subprocess, "run", lambda cmd, **k: subprocess.CompletedProcess(cmd, 0, hole, "")): self.assertRaisesRegex(engine.EngineError, "half an answer", media.ask, "x.mp4")

    def test_no_tag_hides_a_graph(self):
        import gate
        for t in ({"comment": '{"workflow": {"1": 2}}'}, {"prompt": "x"}, {"comment": json.dumps(json.dumps({"prompt": 1}))}): self.assertTrue(gate.LEAK.search(json.dumps(t)), t)
        self.assertFalse(gate.LEAK.search(json.dumps({"comment": "Made with AI: a prompt answer, her workflow"}))); self.assertEqual(media.twice([("a", 1), ("a", 2), ("b", 3), ("a", 4)]), {"a": 1, "a (2)": 2, "b": 3, "a (3)": 4})

    def test_find(self):
        self.assertIn("media.py audio through", "".join(ops.find("voice on a phone"))); self.assertEqual(ops.find("zzqqxx"), [])
        with tempfile.TemporaryDirectory() as t, mock.patch.object(engine, "STATE", Path(t)):
            r = ops.rows("audio")[0]; ops.mark([({**r, "command": "a", "measure": "b"}, True, "", 1.0)]); self.assertIn("never tried", ops.table()[-1])


if __name__ == "__main__":
    unittest.main()
