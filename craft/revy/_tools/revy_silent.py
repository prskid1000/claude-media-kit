"""List swallowed errors and other silent patterns in the kit's scripts (reads only)."""
import ast, sys, pathlib
for p in sorted(pathlib.Path(sys.argv[1]).glob("*.py")):
    t = ast.parse(p.read_text("utf-8"))
    for n in ast.walk(t):
        if isinstance(n, ast.ExceptHandler):
            wide = n.type is None or getattr(n.type, "id", "") in ("Exception", "BaseException")
            empty = all(isinstance(b, (ast.Pass, ast.Continue)) for b in n.body)
            if wide or empty: print(p.name, n.lineno, "wide" if wide else "", "empty" if empty else "", ast.unparse(n)[:110].replace("\n", " "))
        if isinstance(n, ast.Assert): print(p.name, n.lineno, "assert", ast.unparse(n)[:90])
        if isinstance(n, ast.Call):
            s = ast.unparse(n.func)
            if s in ("open", "eval", "exec", "pickle.load", "torch.load", "os.system") or s.endswith(".open"):
                if s in ("eval", "exec") or "load" in s or not any(k.arg in ("encoding",) for k in n.keywords) and "b" not in ast.unparse(n)[-25:]: print(p.name, n.lineno, "open/exec", ast.unparse(n)[:90])
            if s.endswith(("read_text", "write_text")) and not any(k.arg == "encoding" for k in n.keywords) and len(n.args) < (1 if s.endswith("read_text") else 2): print(p.name, n.lineno, "no encoding", ast.unparse(n)[:80])
