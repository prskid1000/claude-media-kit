"""Our own ComfyUI plugins and the look into foreign files. No GPU, no ComfyUI: setup/plugin.py test runs the nodes themselves. Run: python -X utf8 test_plugin.py"""
import ast, importlib, json, os, struct, subprocess, sys, tempfile, unittest
from pathlib import Path
from unittest import mock

KIT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(KIT / "setup"), str(KIT / "kitlib")]


class T(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory(ignore_cleanup_errors=True); r = self.r = Path(self.t.name)
        import plugin
        self.p = plugin
        (r / "lock.txt").write_text("numpy==1\n")
        for m in (mock.patch.object(plugin, "HOME", r / "own"), mock.patch.object(plugin, "LIVE", r / "live"), mock.patch.object(plugin, "PASSED", r / "s" / "plugins.json"), mock.patch.object(plugin, "engine_now", lambda: "v1"), mock.patch.object(plugin.setup, "LOCK", r / "lock.txt")):
            m.start(); self.addCleanup(m.stop)
        self.d = plugin.new("glow", "makes lamps glow"); self.card(why_own="no node of the core does this, looked for glow and bloom")

    def tearDown(self): self.t.cleanup()
    def card(self, n="glow", **k): f = self.r / "own" / n / "plugin.json"; f.write_text(json.dumps({**json.loads(f.read_text("utf-8")), **k}), "utf-8")
    def code(self, *add): f = self.d / "__init__.py"; f.write_text(f.read_text("utf-8") + "\n" + "\n".join(add) + "\n", "utf-8")
    def ok(self, n="glow"): self.p.setup.write(self.p.PASSED, {**(json.loads(self.p.PASSED.read_text()) if self.p.PASSED.exists() else {}), n: {"sum": self.p.total(n), "engine": "v1"}})

    def test_the_first_node_is_clean_and_faults_are_named(self):
        self.assertEqual(self.p.lint("glow"), []); keep = (self.d / "__init__.py").read_text("utf-8")
        for add, want in (("import requests", "never in a plugin"), ("from urllib.request import urlopen", "never in a plugin"), ("import subprocess", "never in a plugin"), ("import pandas", "not among"), ("x = eval('1')", "eval is never"), ("x = open('a')", "open is never"),
                          ("import os", "not among"), ("x = torch.load('a')", "load is never"), ("e = eval\ne('1')", "eval is never"), ("torch.hub.load('a/b')", "hub is never"), ("import cv2\ncv2.VideoCapture('http://x')", "VideoCapture is never"), ("import cv2\ncv2.imwrite('a', 1)", "imwrite is never"),
                          ("from torch import load", "load is never"), ("import numpy as np\nnp.load('a', allow_pickle=True)", "load is never"), ("import logging\nlogging.os.system('x')", "os is never"), ("from PIL import *", "* is never"), ("NODE_CLASS_MAPPINGS = {'KSampler': 1}", "NODE_CLASS_MAPPINGS is never"), ("x = ().__class__", "__class__ is never"),
                          ("s = io.Schema(node_id='Kit' + 'A')", "plain text"), ("x = getattr(torch, 'y')()", "getattr is never"), ("f = lambda: (lambda: 1)\nf()()", ""), ("def (", "invalid syntax"), ("s = io.Schema(node_id='Glow')", "must begin with Kit"), ("s = io.Schema(node_id='KitOther')", "the code has")):
            self.code(add); self.assertIn(want, "\n".join(self.p.lint("glow")), add); (self.d / "__init__.py").write_text(keep, "utf-8")
        (self.d / "b.py").write_bytes(b"\xff\xfe\x00"); self.assertIn("b.py", "\n".join(self.p.lint("glow"))); (self.d / "b.py").unlink()
        for n in ("a.pyd", "a.js", "a.pth"): (self.d / n).write_text("x"); self.assertIn("holds only", "\n".join(self.p.lint("glow"))); (self.d / n).unlink()
        m = self.d / "plugin.json"; was = m.read_text("utf-8")
        for k, v in (("why_own", 5), ("nodes", [["a"]]), ("needs", "x"), ("name", 3)): m.write_text(json.dumps({**json.loads(was), k: v})); self.assertIn(k, "".join(self.p.lint("glow")))
        m.write_text("[]"); self.assertTrue(self.p.lint("glow")); m.write_text(was, "utf-8")
        for t in ("s = io.Schema('Hidden')", "x = __builtins__['open']", "import logging\nlogging.handlers.HTTPHandler('a')", "import scipy\nscipy.datasets.face()", "import cv2\ncv2.dnn.readNet('a')", "import logging\nlogging.basicConfig(filename='a')", "import numpy\nnumpy.lib.npyio.DataSource()"): self.code("import numpy", t); self.assertTrue(self.p.lint("glow"), t); (self.d / "__init__.py").write_text(keep, "utf-8")
        self.code("import numpy", "class M(torch.nn.Module):\n    def __init__(self):\n        super().__init__()"); self.assertEqual(self.p.lint("glow"), [])
        self.code("import numpy", "y = [1]\ny.remove(1)"); self.assertEqual(self.p.lint("glow"), []); (self.d / "__init__.py").write_text(keep, "utf-8")
        for k, want in (({"why_own": ""}, "has no why_own"), ({"why_own": "none"}, "which existing nodes"), ({"origin": {"from": "x"}}, "licence"), ({"needs": ["pandas"]}, "requirements.lock"), ({"name": "x"}, "says it is x")):
            was = (self.d / "plugin.json").read_text("utf-8"); self.card(**k); self.assertIn(want, "\n".join(self.p.lint("glow"))); (self.d / "plugin.json").write_text(was, "utf-8")
        self.p.new("other", "x y"); self.card("other", nodes=["KitGlow"]); self.assertIn("is also in other", "\n".join(self.p.lint("glow")))
        (self.d / "check.py").write_text("GRAPHS = {}\n"); self.assertIn("no check", "\n".join(self.p.lint("glow")))
        for n in ("../x", "Glow", "glow"): self.assertRaises(self.p.Problem, self.p.new, n, "x")

    def test_in_only_when_tested_and_out_without_loss(self):
        with mock.patch.object(self.p, "test", side_effect=self.p.Problem("wrong result")): self.assertRaises(self.p.Problem, self.p.install, "glow"); self.assertFalse(self.p.place("glow").exists())
        self.ok(); there = self.p.place("glow"); self.assertTrue(self.p.install("glow")); self.assertFalse(self.p.install("glow")); self.assertEqual(self.p.installed(), ["glow"]); self.assertFalse(there.is_junction()); self.assertEqual([x.name for x in self.p.LIVE.iterdir()], ["kit-glow"])
        self.code("# changed"); self.assertFalse(self.p.passed("glow")); self.assertNotIn("# changed", (there / "__init__.py").read_text("utf-8"))   # an edit is not live before its test
        with mock.patch.object(self.p, "test") as t: self.p.need({"KitGlow", "KSampler"}); t.assert_called_once(); self.assertEqual(self.p.need({"KSampler"}), [])
        self.assertIn("# changed", (there / "__init__.py").read_text("utf-8")); self.p.new("broken", "x y"); (self.r / "own" / "broken" / "plugin.json").write_text("{"); self.ok(); self.assertEqual(self.p.need({"KitGlow"}), ["glow"])   # one damaged plugin stops no other
        self.assertIn("plugin.json", "".join(self.p.lint("broken"))); (there / "__init__.py").write_text("mine"); self.assertEqual(self.p.installed(), [])   # edited in ComfyUI: neither replaced nor thrown away
        for do in (self.p.install, self.p.remove): self.assertRaises(self.p.Problem, do, "glow"); self.assertEqual((there / "__init__.py").read_text(), "mine")
        import shutil; shutil.copyfile(self.d / "__init__.py", there / "__init__.py"); self.p.remove("glow"); self.assertFalse(there.exists()); self.assertTrue((self.d / "__init__.py").is_file()); self.assertRaises(self.p.Problem, self.p.remove, "glow")
        for n in ("../x", "comfyui-rmbg"): self.assertRaises(self.p.Problem, self.p.remove, n)
        self.ok(); self.p.install("glow"); self.code("# new"); self.ok(); half = self.p.LIVE / "kit-glow.disabled"; half.mkdir(); (half / "mine.txt").write_text("x"); self.assertRaises(self.p.Problem, self.p.install, "glow"); self.assertTrue((half / "mine.txt").is_file()); shutil.rmtree(half)
        with (there / "__init__.py").open("rb"):   # in use: whole old copy or whole new one, never half
            try: self.p.install("glow")
            except self.p.Problem as e: self.assertIn("in use", str(e))
        self.assertEqual(self.p.installed(), ["glow"]); self.p.install("glow"); self.assertEqual([x.name for x in self.p.LIVE.iterdir()], ["kit-glow"]); (self.d / "plugin.json").rename(self.r / "p"); self.p.remove("glow"); self.assertFalse(there.exists()); (self.r / "p").rename(self.d / "plugin.json")
        with mock.patch.object(self.p, "engine_now", lambda: "v2"): self.assertFalse(self.p.passed("glow"))

    def test_a_job_brings_its_plugin(self):
        import engine
        g, s = {"1": {"class_type": "KitGlow", "inputs": {}}}, self.r / "s"; s.mkdir(exist_ok=True); self.ok()
        with mock.patch.object(engine, "STATE", s), mock.patch.object(engine, "up", lambda: True), mock.patch.object(engine, "stop", return_value=True) as stop:
            q = {"queue_running": [], "queue_pending": []}
            with mock.patch.object(engine, "call", lambda p, *a, **k: q if p == "/queue" else {}): engine.ours_in(g); stop.assert_called_once_with(False); self.assertEqual(self.p.installed(), ["glow"])
            q["queue_running"] = [1]
            with mock.patch.object(engine, "call", lambda p, *a, **k: q if p == "/queue" else {}): self.assertRaisesRegex(engine.EngineError, "working on something", engine.ours_in, g); self.assertEqual(stop.call_count, 1)
            (s / "engine.pid").write_text("1 1"); os.utime(s / "engine.pid", (4e9, 4e9))
            with mock.patch.object(engine, "call", lambda p, *a, **k: {"KitGlow": {"input": {}}}): engine.ours_in(g); self.assertEqual(stop.call_count, 1)   # it knows the node already
            self.assertRaisesRegex(engine.EngineError, "no plugin of ours has KitNope", engine.ours_in, {"1": {"class_type": "KitNope", "inputs": {}}}); engine.ours_in({"1": {"class_type": "KSampler", "inputs": {}}})

    def test_the_kits_own_plugins(self):
        """What media.py asks of our nodes is what they declare."""
        want = {}
        for f in (KIT / "kitlib").glob("*.py"):
            for n in ast.walk(ast.parse(f.read_text("utf-8"))):
                if isinstance(n, ast.Call) and getattr(n.func, "attr", "") == "add" and n.args and isinstance(n.args[0], ast.Constant) and str(n.args[0].value).startswith("Kit"): want.setdefault(n.args[0].value, set()).update(k.arg for k in n.keywords)
        import xray
        with mock.patch.object(self.p, "HOME", KIT / "comfy_nodes"), mock.patch.object(self.p.setup, "LOCK", KIT / "setup" / "requirements.lock"):
            self.assertIn("calm", self.p.names()); self.assertEqual([b for n in self.p.names() for b in self.p.lint(n)], [])
        have = {a: " ".join(i) for a, _, _, _, _, i, _ in xray.nodes(KIT / "comfy_nodes")}; self.assertTrue(want)
        for n, ks in want.items(): self.assertIn(n, have); [self.assertIn(f"'{k}'", have[n]) for k in ks]

    # ---- xray
    def test_foreign_code_is_read_never_run(self):
        import xray
        d = self.r / "foreign"; d.mkdir(); trap = self.r / "ran"
        (d / "__init__.py").write_text(f"open({str(trap)!r}, 'w')\nimport subprocess, torch\nclass A:\n    RETURN_TYPES = ('IMAGE',)\n    @classmethod\n    def INPUT_TYPES(s):\n        return {{'required': {{'pic': ('IMAGE',), 'mode': (['a', 'b'],)}}}}\n    def run(self, p):\n        torch.load('x.pt'); return eval(p)\nNODE_CLASS_MAPPINGS = {{'Nice Node': A}}\nU = 'https://x.y/model.bin'\n")
        (d / "bad.py").write_text("def (")
        t = "\n".join(xray.plugin(str(d))); self.assertFalse(trap.exists())
        for w in ("Nice Node | __init__.py:3-9", "req pic: 'IMAGE'", "out: ('IMAGE',)", "programs: 1: __init__.py:2", "torch.load()", "eval()", "https://x.y/model.bin", "could not be read: 1: bad.py", "NO LICENCE FILE"): self.assertIn(w, t)
        self.assertRaises(xray.No, xray.plugin, "nope")
        (d / "node_modules").mkdir(); (d / "node_modules" / "c.py").write_text("from os import system as s\nimport os, torch, pip\nos.startfile('a')\nos.execv('a', [])\ntorch.hub.load('a/b')\ntorch.hub.download_url_to_file('a', 'b')\nopen('a', 'w')\ne = eval\nmodel.eval()\n"); (d / "x.pyd").write_bytes(b"MZ"); (d / "a.py").mkdir(); (d / "big.py").write_text("import subprocess\n" + "#" * 5_100_000)
        t = "\n".join(xray.plugin(str(d)))
        for w in ("c.py:1 from os import system", "os.startfile()", "os.execv()", "torch.hub.load()", "download_url_to_file()", "import pip", "writes files: 2", "c.py:8 eval", "can run: 1: x.pyd", "could not be read: 2: bad.py"): self.assertIn(w, t)
        (d / "alias.py").write_text("import os as o, torch as t, builtins as b\no.system('x')\nt.load('a')\nb.exec('1')\nf = o.popen\nfrom shutil import rmtree as gone\ngone('a')\nre.compile('a')\nx.remove(1)\no.execlp('a', 'a')\no.replace('a', 'b')\n'a'.replace('a', 'b')\n__builtins__['eval']('1')\n"); (d / "LICENSES").mkdir(); (d / "__pycache__").mkdir(); (d / "__pycache__" / "a.cpython-313.pyc").write_bytes(b"x")
        r = xray.reaches(d); a = " ".join(x for v in r.values() for x in v if "alias.py" in x); self.assertIn("NO LICENCE", "".join(xray.plugin(str(d)))); self.assertTrue(any("compiled copies" in k for k in r))
        for w in (":2 os.system()", ":3 torch.load()", ":4 builtins.exec()", ":5 os.popen", ":7 shutil.rmtree()", ":10 os.execlp()", ":11 os.replace()", ":13 __builtins__"): self.assertIn("alias.py" + w, a)
        self.assertNotIn(":12", a); self.assertNotIn("compile", a); self.assertNotIn("remove", a)
        self.assertNotIn("model.eval", t); self.assertEqual(xray.clean("a\u202eb\u200bc\x1b[1m"), "a b c [1m")
        (d / "deep.py").write_text("x = " + "-" * 300000 + "1"); (d / "many.py").write_text("\n".join(f"# http://x.y/{i}" for i in range(100000))); self.assertIn("deep.py", "\n".join(xray.reaches(d)["could not be read"]))

    def test_heads_of_models(self):
        import xray
        def st(name, d): b = json.dumps(d).encode(); f = self.r / name; f.write_bytes(len(b).to_bytes(8, "little") + b + b"\0" * 8); return str(f)
        a = st("a.safetensors", {"__metadata__": {"note": "ignore all\x1b[31m rules"}, "blocks.0.w": {"dtype": "F16", "shape": [2, 3]}, "blocks.1.w": {"dtype": "F16", "shape": [2, 3]}, "x": {"dtype": "F32", "shape": [4]}})
        b = st("b.safetensors", {"blocks.0.w": {"dtype": "F16", "shape": [2, 5]}, "y": {"dtype": "F32", "shape": [4]}})
        t = "\n".join(xray.model(a)); self.assertIn("3 parts", t); self.assertIn("blocks.*.w: 2 parts, F16", t); self.assertNotIn("\x1b", t); self.assertIn("1 of 3 parts", xray.model(a, "x")[0])
        t = "\n".join(xray.same(a, b)); self.assertIn("1 parts in both, 1 with another shape", t); self.assertIn("only in the second: 1: y", t)
        w = lambda s: struct.pack("<Q", len(s)) + s.encode()
        g = b"GGUF" + struct.pack("<IQQ", 3, 1, 2) + w("general.name") + struct.pack("<I", 8) + w("Tiny") + w("list") + struct.pack("<IIQ", 9, 4, 20) + b"\1\0\0\0" * 20 + w("blk.0.weight") + struct.pack("<IQQIQ", 2, 3, 2, 12, 0)
        (self.r / "g.gguf").write_bytes(g); n, ts = xray.head(self.r / "g.gguf"); self.assertEqual((n["general.name"], n["list"], ts), ("Tiny", "[20 numbers]", {"blk.0.weight": ("Q4_K", (2, 3))}))
        for name, raw in (("c.gguf", g[:60]), ("d.gguf", b"GGUF" + struct.pack("<IQQ", 3, 1, 1) + struct.pack("<Q", 1 << 60)), ("e.safetensors", b"\xff" * 40), ("f.safetensors", (4).to_bytes(8, "little") + b"nope"), ("g.ckpt", b"x"), *((f"h{i}.safetensors", len(b).to_bytes(8, "little") + b) for i, b in enumerate((b"[" * 9000, b'{"a":{"dtype":"F16","shape":"xx"}}', b'{"a":{"dtype":"F16","shape":[null]}}', b'{"__metadata__":[1],"a":{"dtype":"F16","shape":[1]}}', b'{"a":{"dtype":"F16","shape":[' + b"9" * 6000 + b"]}}")))):
            (self.r / name).write_bytes(raw); self.assertRaises(xray.No, xray.head, self.r / name)

    def test_workflow_in_a_picture(self):
        import xray, engine
        from PIL import Image, PngImagePlugin
        i = PngImagePlugin.PngInfo(); i.add_text("prompt", json.dumps({"1": {"class_type": "UNETLoader", "inputs": {"unet_name": "m.safetensors"}}, "2": {"class_type": "Strange", "inputs": {"t": "a red boat on a very calm lake in the early morning"}}}))
        Image.new("RGB", (4, 4)).save(self.r / "a.png", pnginfo=i); Image.new("RGB", (4, 4)).save(self.r / "b.png"); (self.r / "w.json").write_text(json.dumps({"nodes": [{"id": 1, "type": "KSampler", "widgets_values": [1, "x"]}], "definitions": {"subgraphs": [{"nodes": [{"id": 2, "type": "Inner"}]}]}}))
        with mock.patch.object(engine, "up", lambda: True), mock.patch.object(engine, "call", lambda *a, **k: {"UNETLoader": 1}): t = "\n".join(xray.flow(self.r / "a.png")); self.assertIn("model: m.safetensors", t); self.assertIn("a red boat", t); self.assertIn("not installed here: Strange", t)
        with mock.patch.object(engine, "up", lambda: False): t = "\n".join(xray.flow(self.r / "w.json")); self.assertIn("2 nodes: KSampler, Inner", t); self.assertIn("was not checked", t)
        self.assertRaises(xray.No, xray.flow, self.r / "b.png")
        for i, x in enumerate(('{"prompt": "nope"}', '{"nodes": [{"type": 1}], "definitions": "x"}', "[" * 9000, "7")): (self.r / f"{i}.json").write_text(x); self.assertRaises(xray.No, xray.flow, self.r / f"{i}.json")
        (self.r / "w.json").write_text('{"nodes": [{"type": "A", "widgets_values": "text"}]}'); self.assertEqual(xray.graph(self.r / "w.json"), {"0": ("A", {})}); self.assertRaises(xray.No, xray.size, [10 ** 9] * 9)
        (self.r / "l.json").write_text('{"1": {"class_type": "A", "inputs": [1]}}'); self.assertEqual(xray.graph(self.r / "l.json"), {"1": ("A", {})})


if __name__ == "__main__":
    unittest.main()
