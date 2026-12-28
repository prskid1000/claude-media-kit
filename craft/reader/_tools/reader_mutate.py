"""Trial for a kit change: spoil one statement at a time in a COPY of a script, run its test, list what no test noticed.
Usage: python -X utf8 reader_mutate.py <copy of kitlib> <script.py> <test.py> <from line> <to line> [T.test_name ...]"""
import ast, copy, os, subprocess, sys, time
from pathlib import Path
K, script, test, a, b = Path(sys.argv[1]).resolve(), sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5])
assert ".claude" not in K.parts, "only on a copy"
f = K / script; src = f.read_text("utf-8"); tree = ast.parse(src)
FLIP = {ast.Lt: ast.GtE, ast.GtE: ast.Lt, ast.Gt: ast.LtE, ast.LtE: ast.Gt, ast.Eq: ast.NotEq, ast.NotEq: ast.Eq, ast.In: ast.NotIn, ast.NotIn: ast.In}
def spots(t):
    for n in ast.walk(t):
        if a <= getattr(n, "lineno", 0) <= b:
            if isinstance(n, ast.Compare) and type(n.ops[0]) in FLIP: yield n, "flip"
            if isinstance(n, (ast.If, ast.IfExp)): yield n, "never"
            if isinstance(n, (ast.AugAssign, ast.Raise)) or isinstance(n, ast.Expr) and isinstance(n.value, ast.Call): yield n, "skip"
def run():
    env = {**os.environ, "MEDIA_ROOT": str(K.parents[1]), "MEDIA_PORT": "1"}
    try: return subprocess.run([sys.executable, "-X", "utf8", str(K / "tests" / test), *sys.argv[6:]], capture_output=True, env=env, timeout=120).returncode
    except subprocess.TimeoutExpired: return 9
t0 = time.time()
if run(): sys.exit("the tests are red before anything was spoiled")
n = len(list(spots(tree))); left = []
for i in range(n):
    t = copy.deepcopy(tree); x, how = list(spots(t))[i]; line, old = x.lineno, ast.unparse(x).split("\n")[0][:90]
    if how == "flip": x.ops[0] = FLIP[type(x.ops[0])]()
    elif how == "never": x.test = ast.Constant(False)
    else:
        class S(ast.NodeTransformer):
            def visit(self, m): return ast.copy_location(ast.Pass(), m) if m is x else self.generic_visit(m)
        t = S().visit(t)
    f.write_text(ast.unparse(ast.fix_missing_locations(t)), "utf-8")
    if not run(): left.append(f"{script} {line} {how}: {old}")
f.write_text(src, "utf-8")
print(f"{n} spoiled, {n - len(left)} noticed, {len(left)} not, {time.time() - t0:.0f} s"); print("\n".join(left))
