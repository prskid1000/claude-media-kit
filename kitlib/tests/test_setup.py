"""Patch, save-patch, install and update-rollback on throwaway repos. No GPU, no network. Run: python -X utf8 test_setup.py"""
import importlib, json, os, subprocess, sys, tempfile, unittest
os.environ["MEDIA_PORT"] = "1"   # never the real ComfyUI
from pathlib import Path
KIT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(KIT / "setup"))


def g(d, *a):
    r = subprocess.run(["git", "-c", "core.autocrlf=false", "-c", "user.name=t", "-c", "user.email=t@t", "-C", str(d), *a], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    return r.stdout.strip()


class T(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        r = Path(self.t.name)
        self.up, self.base = r / "up", r / "base"
        self.up.mkdir()
        g(self.up, "init", "-q", "-b", "main")
        (self.up / "a.py").write_bytes(b"".join(b"line%d\n" % i for i in range(20)))
        g(self.up, "add", "-A"); g(self.up, "commit", "-qm", "one")
        self.one = g(self.up, "rev-parse", "HEAD")
        (r / "stack.json").write_text(json.dumps({"python": "x", "repos": {"plug": {"url": str(self.up), "commit": self.one}}}))
        os.environ.update(MEDIA_COMFY=str(self.base), MEDIA_STACK=str(r / "stack.json"), MEDIA_PATCHES=str(r / "patches"), MEDIA_STATE=str(r / "state"))
        import setup
        self.s = importlib.reload(setup)
        self.s.LOCK = r / "lock.txt"
        self.s.LOCK.write_text("a==1\n")
        self.s.freeze = lambda: "a==1\n"
        self.s.engine.stop = lambda hold=True: False
        self.s.clone("plug", {"url": str(self.up), "commit": self.one})
        self.f = self.s.folder("plug") / "a.py"

    def tearDown(self):
        self.t.cleanup()

    def edit(self, old, new):
        self.f.write_bytes(self.f.read_bytes().replace(old, new))

    def upstream(self, old, new):
        f = self.up / "a.py"
        f.write_bytes(f.read_bytes().replace(old, new))
        g(self.up, "commit", "-qam", "two")
        return g(self.up, "rev-parse", "HEAD")

    def test_our_nodes_and_inputs_exist(self):
        """kitlib/tests/recorded.json: the answer of the real ComfyUI, written by setup.py test."""
        import setup
        real = json.loads((Path(__file__).with_name("recorded.json")).read_text("utf-8")); mine = setup.ours(); self.assertGreater(len(mine), 50)
        for n, ks in mine.items():
            self.assertIn(n, real, "setup.py test records it"); self.assertEqual(ks - {*real[n]["required"], *real[n]["optional"]}, set(), n)

    def test_edits_become_patches_and_go_on_again(self):
        self.edit(b"line3\n", b"THREE\n")
        (self.f.parent / "new.py").write_bytes(b"x\n")
        self.assertRaises(self.s.Problem, self.s.clean, "plug")          # own edits are never thrown away
        self.assertEqual(self.s.save_patch("plug", "My Fix").name, "001-my-fix.patch")
        self.edit(b"line9\n", b"NINE\n")
        p = self.s.save_patch("plug", "second")
        self.assertIn(b"NINE", p.read_bytes()); self.assertNotIn(b"THREE\n", p.read_bytes().replace(b" THREE", b""))
        self.s.clean("plug")
        self.assertNotIn(b"THREE", self.f.read_bytes()); self.assertFalse((self.f.parent / "new.py").exists())
        self.assertFalse(self.s.is_on("plug"))
        self.assertEqual(self.s.put_on("plug"), 2)
        self.assertTrue(b"THREE" in self.f.read_bytes() and b"NINE" in self.f.read_bytes() and (self.f.parent / "new.py").exists())
        self.assertTrue(self.s.is_on("plug")); self.assertEqual(self.s.put_on("plug"), 2)
        self.assertRaises(self.s.Problem, self.s.save_patch, "plug", "nothing")

    def test_update_keeps_the_patch(self):
        self.edit(b"line3\n", b"THREE\n"); self.s.save_patch("plug", "x")
        two = self.upstream(b"line15\n", b"FIFTEEN\n")
        self.s.test = lambda: None
        self.s.update()
        self.assertTrue(b"THREE" in self.f.read_bytes() and b"FIFTEEN" in self.f.read_bytes())
        self.assertEqual(self.s.stack()["repos"]["plug"]["commit"], two)

    def back(self):
        self.assertEqual(g(self.f.parent, "rev-parse", "HEAD"), self.one)
        self.assertIn(b"THREE", self.f.read_bytes()); self.assertTrue(self.s.is_on("plug"))
        self.assertEqual(self.s.stack()["repos"]["plug"]["commit"], self.one)

    def test_patch_conflict_puts_the_old_version_back(self):
        self.edit(b"line3\n", b"THREE\n"); self.s.save_patch("plug", "x")
        self.upstream(b"line3\n", b"other\n")
        self.s.test = lambda: self.fail("must not get to the test")
        self.assertRaises(self.s.Problem, self.s.update)
        self.back()

    def test_failed_start_puts_the_old_version_back(self):
        self.edit(b"line3\n", b"THREE\n"); self.s.save_patch("plug", "x")
        self.upstream(b"line15\n", b"FIFTEEN\n")
        def bad(): raise self.s.Problem("no start")
        self.s.test = bad
        self.assertRaises(self.s.Problem, self.s.update)
        self.back()

    def test_questions_change_nothing(self):
        import contextlib, io
        h = io.StringIO()
        with contextlib.redirect_stdout(h): self.s.questions()
        self.assertIn("MISSING ComfyUI", h.getvalue()); self.assertIn("approval.mode", h.getvalue()); self.assertFalse(self.s.PY.exists()); self.s.PY.parent.mkdir(parents=True); self.s.PY.write_text("x"); h.truncate(0)
        with contextlib.redirect_stdout(h): self.s.questions()
        self.assertIn("begun, not finished", h.getvalue())

    def test_update_refuses_unsaved_edits(self):
        self.edit(b"line3\n", b"THREE\n"); self.upstream(b"line15\n", b"F\n")
        self.assertRaises(self.s.Problem, self.s.update)
        self.assertIn(b"THREE", self.f.read_bytes())

    def test_any_failure_puts_the_old_version_back(self):
        import urllib.error
        for bad in (urllib.error.URLError("gone"), PermissionError("in use"), KeyboardInterrupt()):
            for where in ("test", "put_on"):
                self.tearDown(); self.setUp(); self.edit(b"line3\n", b"THREE\n"); self.s.save_patch("plug", "x"); self.upstream(b"line15\n", b"F\n"); old = getattr(self.s, where); n = []
                def boom(*a, **k):
                    n.append(1)
                    if len(n) == 1: raise bad
                    return old(*a, **k)
                setattr(self.s, where, boom)
                with self.assertRaises(self.s.Problem): self.s.update()
                self.back(); self.assertNotIn(b"F\n", self.f.read_bytes())

    def test_a_job_at_work_is_never_cut(self):
        import contextlib; from unittest import mock; e = self.s.engine; did = []
        def gpu(wait=0): did.append(f"wait {wait}"); raise e.Busy("x")
        with mock.patch.dict(os.environ), mock.patch.object(e, "stop", lambda hold=True: did.append("stop")):
            os.environ.pop("MEDIA_COMFY")
            with mock.patch.object(e, "gpu", gpu):
                with self.assertRaises(e.Busy):
                    with self.s.quiet(): did.append("touched")
                self.assertEqual(did, ["wait 0"])
                with self.s.quiet(9, must=True): did.append("put back")
                self.assertEqual(did, ["wait 0", "wait 9", "stop", "put back"])
            did.clear()
            @contextlib.contextmanager
            def held(wait=0): did.append("held"); yield; did.append("free")
            with mock.patch.object(e, "gpu", held), self.s.quiet(): did.append("touched")
            self.assertEqual(did, ["held", "stop", "touched", "free"])


class Fetch(unittest.TestCase):
    def test_help_never_starts_a_download(self):
        r = subprocess.run([sys.executable, "-X", "utf8", str(Path(__file__).resolve().parents[1] / "fetch.py"), "--help"], capture_output=True, text=True, encoding="utf-8", timeout=20)
        self.assertEqual(r.returncode, 2); self.assertIn("fetch.py status", r.stdout)

    def test_a_model_goes_only_by_name_and_word(self):
        sys.path.insert(0, str(Path(__file__).resolve().parents[1])); import fetch, lib; from unittest import mock
        with tempfile.TemporaryDirectory() as t:
            m, f = Path(t) / "models", Path(t) / "models" / "vae" / "old.safetensors"; f.parent.mkdir(parents=True); f.write_text("x"); log = Path(t) / "owner.jsonl"
            say = lambda s: log.write_text(json.dumps({"by": "owner", "text": s}) + "\n", "utf-8")
            with mock.patch.object(fetch, "MODELS", m), mock.patch.dict(os.environ, {"MEDIA_STATE": t}):
                for told, said in (("never delete old.safetensors", "never delete old.safetensors"), ("never delete old.safetensors", "delete old.safetensors"), ("yes delete the big one", "yes delete the big one"), *((x, x) for x in ("delete new.safetensors and keep old.safetensors", "yes delete old.safetensors.bak")), ("keep old.safetensors, please", "keep old.safetensors, please"), ("yes delete older.safetensors", "yes delete older.safetensors"), ("yes delete very-old.safetensors", "yes delete very-old.safetensors"), ("yes delete old.safetensors", "the"), ("", "yes delete old.safetensors")):
                    say(told); self.assertRaises(lib.No, fetch.remove, "vae/old.safetensors", said); self.assertTrue(f.is_file())
                say("yes delete old.safetensors please"); self.assertRaises(lib.No, fetch.remove, "../owner.jsonl", "yes delete old.safetensors"); fetch.remove("vae/old.safetensors", "yes delete old.safetensors"); self.assertFalse(f.exists())


unittest.main()
