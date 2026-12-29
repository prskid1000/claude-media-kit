"""links: what hangs together in the kit, what a change reaches, and what hangs on nothing.
Usage: python -X utf8 links.py reach <thing> [--deep]     before a change: who uses it and what it uses; <thing>: a script (film.py), a function (film.told or told), a card, agent, step, setting, operation, document or any name. --deep: the users of the users too
       python -X utf8 links.py lint                       what is empty or connected to nothing; care.py lint runs it, so it stops a save
Refused by lint: a function, class or value nobody uses; an import nobody needs; a setting no script reads; a field that is saved and read nowhere; a step no kind of work has; a kind of file no
step, script or text names; an agent nobody calls; a document nobody points to; an empty file, heading or function; a picture, patch or test sample nobody names.
Files: reads the kit, writes nothing.
Exit codes: 0 ok, 1 something hangs loose or nothing of that name, 2 usage.
Sections: L38-164 scripts · L165-180 lint · L181-281 loose"""
import ast, os, re, sys
from collections import Counter
from functools import lru_cache
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib import No, ROOT   # noqa: E402

KIT = Path(os.environ.get("MEDIA_KIT", ROOT / ".claude" if "MEDIA_ROOT" in os.environ else Path(__file__).resolve().parents[1]))
AWAY = {".state", ".git", ".runtime", "node_modules", "__pycache__", "licences"}
rel = lambda p: p.relative_to(KIT).as_posix()


@lru_cache(None)
def everything():
    """{path from the kit: text} of every file of the kit that can be read."""
    return {rel(p): p.read_text("utf-8", "replace") for p in sorted(KIT.rglob("*")) if p.is_file() and not AWAY & set(p.relative_to(KIT).parts) and p.suffix in (".py", ".md", ".json", ".js", ".css", ".sh", ".html", ".txt")}


@lru_cache(None)
def tree(f):
    return ast.parse(everything()[f])


@lru_cache(None)
def nodes(f):
    return list(ast.walk(tree(f)))


# ---- scripts: who defines and who uses
def uses(node):
    """Names a piece of code uses: plain, after a dot, and words inside texts that stand alone (looked up by name)."""
    out = Counter()
    for n in ast.walk(node):
        if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load):
            out[n.id] += 1
        elif isinstance(n, ast.Attribute):
            out[n.attr] += 1
        elif isinstance(n, ast.ImportFrom):
            out.update(a.name for a in n.names)
        elif isinstance(n, ast.Constant) and isinstance(n.value, str) and re.fullmatch(r"\w{2,40}", n.value):
            out["'" + n.value] += 1
    return out


@lru_cache(None)
def code(tests=True):
    """{"film.told": (file, line, last line, names it uses, decorated)}; what stands outside of functions is "film."."""
    out = {}
    for f, t in everything().items():
        if not f.endswith(".py") or not tests and "/tests/" in f:
            continue
        m, rest = Path(f).stem, Counter()
        for n in tree(f).body:
            if isinstance(n, (ast.FunctionDef, ast.ClassDef)):
                out[f"{m}.{n.name}"] = (f, n.lineno, n.end_lineno, uses(n), bool(n.decorator_list))
            else:
                rest += uses(n)
                for x in (n.targets if isinstance(n, ast.Assign) else [n.target] if isinstance(n, ast.AnnAssign) else []):
                    for y in ast.walk(x):
                        if isinstance(y, ast.Name) and isinstance(y.ctx, ast.Store):
                            out[f"{m}.{y.id}"] = (f, n.lineno, n.end_lineno, uses(n.value) if n.value else Counter(), False)
        out[f"{m}."] = (f, 0, 0, rest, False)
    return out


@lru_cache(None)
def who_names(tests):
    """{a name: the functions that use it}."""
    out = {}
    for k, (_, _, _, u, _) in code(tests).items():
        for n in u:
            out.setdefault(n, []).append(k)
    return out


def callers(key, tests=True):
    """Who uses a function or value: its own file by the plain name, another one by module.name or an import of it."""
    m, n = key.split(".", 1)
    out = []
    for k in who_names(tests).get(n, ()):
        f = code(tests)[k][0]
        if k != key and (k.startswith(m + ".") or any((x, n) in dotted(f) for x in (m, *alias(f, m))) or (m, n) in taken(f)):
            out.append(k if not k.endswith(".") else k + "(top)")
    return out


@lru_cache(None)
def dotted(f):
    return set(re.findall(r"\b(\w+)\.(\w+)", everything()[f]))


@lru_cache(None)
def taken(f):
    """{(module, name)} of its "from module import name" lines."""
    return {(n.module, a.name) for n in nodes(f) if isinstance(n, ast.ImportFrom) for a in n.names}


@lru_cache(None)
def alias(f, m):
    return tuple(re.findall(rf"\b{m} as (\w+)", everything()[f]))


# ---- reach
def reach(q, deep=False):
    q = q.strip().strip("`")
    c, out = code(), []
    base = q[:-3] if q.endswith(".py") else q
    fs = [f for f in everything() if f == q or Path(f).name == q]
    keys = [k for k in c if k == q or not k.endswith(".") and k.split(".", 1)[1] == q]
    if q.endswith(".py") and fs:
        users = sorted({k.split(".")[0] + ".py" for k, (f, _, _, u, _) in c.items() if f != fs[0] and (re.search(rf"(?m)^\s*(?:import|from) [^\n#]*\b{base}\b", everything()[f]))})
        out.append(f"imported by: {', '.join(users) or 'nobody'}")
        mine = {k.split(".", 1)[1]: callers(k) for k in c if c[k][0] == fs[0] and not k.endswith(".")}
        far = {n: sorted({x.split(".")[0] for x in xs} - {base}) for n, xs in mine.items()}
        out += [f"  {n}: {', '.join(x)}" for n, x in sorted(far.items(), key=lambda y: -len(y[1])) if x]
        keys = []
    for k in keys:
        f, a, b, u, _ = c[k]
        up = callers(k)
        out.append(f"{k} ({f}:{a}) used by {len(up)}: {', '.join(up[:30]) or 'NOBODY'}")
        if deep:
            out += [f"  {x} <- {', '.join(callers(x)[:12])}" for x in up[:12] if not x.endswith("(top)")]
        m = k.split(".")[0]
        out.append(f"  uses: {', '.join([n for n in u if f'{m}.{n}' in c and f'{m}.{n}' != k][:30]) or 'nothing of its own file'}")
    word = re.compile(rf"(?<![\w/-]){re.escape(q)}(?![\w-])")
    hits = {f: [i for i, l in enumerate(t.splitlines(), 1) if word.search(l)] for f, t in everything().items() if f not in fs}
    hits = {f: ls for f, ls in hits.items() if ls and not (keys and f.endswith(".py"))}
    if hits:
        out.append("named in: " + ", ".join(f"{f}:{','.join(map(str, ls[:4]))}{'...' if len(ls) > 4 else ''}" for f, ls in sorted(hits.items(), key=lambda x: (x[0].startswith("craft/"), x[0]))[:40]) + (f" and {len(hits) - 40} more files" if len(hits) > 40 else ""))
    touched = sorted({c[k][0] for k in keys} or set(fs) or ({f for f in hits if f.endswith(".py")} if len(hits) < 9 else set()))
    if out and touched:
        sys.path.insert(0, str(KIT / "kitlib" / "tests"))
        import pick   # late
        try:
            areas, _ = pick.pick(touched)
            out.append(f"tests: sh kitlib/tests/all.sh {' '.join(sorted(areas))}")
        except (No, SystemExit, OSError, ValueError, KeyError):
            pass
    return out


def radius(diff):
    """[(changed function <- its users in other scripts)] of a diff without context lines: what a reader of the change must look at too."""
    f, hit = "", {}
    for l in diff.splitlines():
        if l.startswith("+++ "):
            f = l[6:].strip()
        elif (m := re.match(r"@@ -\S+ \+(\d+)(?:,(\d+))? @@", l)) and f in everything() and "/tests/" not in f:
            a, n = int(m[1]), int(m[2] or 1)
            for k, (g, x, y, _, _) in code(False).items():
                if g == f and not k.endswith(".") and x <= a + max(n, 1) - 1 and y >= a:
                    hit[k] = 1
    return [f"{k} <- {', '.join(far[:14])}" for k in hit if (far := [x for x in callers(k, False) if x.split(".")[0] != k.split(".")[0]])]


# ---- lint: what hangs on nothing
INSIDE = {"clips.py plant": "tests and operations make their faults with it", "dash_pop.py hour": "the page asks", "serve.py tick": "a Windows task calls it", "study.py merge": "studdy's own machine", "study.py rebase": "studdy's own machine",
          "craft.py checks": "for revy, counted by lint", "ready.py lint": "care.py lint calls it", "owner.py lint": "care.py lint calls it", "craft.py lint": "care.py lint calls it", "links.py lint": "care.py lint calls it",
          "ready.py list": "the table behind the refusals", "owner.py list": "the table behind the refusals", "mail.py inbox": "the hooks bring new messages", "place.py path": "--goes does it for media.py"}   # commands no text needs to name, each with its reason


def verbs(doc, n):
    """The commands a help text shows after the script's own name."""
    out = set()
    for l in doc.splitlines():
        if m := re.search(rf"(?<![\w/]){re.escape(n)} (.*)", l):
            line = re.split(r"\s{3,}", m[1])[0]
            out |= {y[1] for x in line.split(" | ") if (y := re.match(r"([a-z][a-z-]+)(?![\w.])", x.strip()))} | set(re.findall(r"· ([a-z][a-z-]+)\b", line))
    return sorted(out)


# ---- loose: every rule of it
def loose():
    T, c, bad = everything(), code(False), []
    py = {f: t for f, t in T.items() if f.endswith(".py")}
    own = {f: t for f, t in py.items() if "/tests/" not in f}
    names, texts = Counter(), Counter()
    for k, (f, _, _, u, _) in c.items():
        if f in own:
            names += Counter({x: n for x, n in u.items() if x[0] != "'"})
            texts += Counter({x[1:]: n for x, n in u.items() if x[0] == "'"})
    for f, t in T.items():
        if f.startswith("operations/"):   # how a result is measured, as code in a text
            names += Counter(re.findall(r"\b([a-z_]+)\(", t))
    for k, (f, a, b, u, dec) in c.items():
        m, _, n = k.partition(".")
        if not n or f not in own or dec or n.startswith("__") or "comfy_nodes" in f:
            continue
        inside = u[n] if n in u else 0   # a function that only calls itself
        if not names[n] - inside and not texts[n]:
            bad.append(f"{f}:{a}: {n} is used by nobody")
    for f, t in own.items():
        used = {n.id for n in nodes(f) if isinstance(n, ast.Name)}
        for n in nodes(f):
            if isinstance(n, (ast.Import, ast.ImportFrom)):
                for x in n.names:
                    y = (x.asname or x.name).split(".")[0]
                    if y not in used and "noqa: F401" not in t.splitlines()[n.lineno - 1] and not re.search(rf"\b{Path(f).stem}\.{y}\b", "".join(py.values())):
                        bad.append(f"{f}:{n.lineno}: {y} is imported and not needed")
            if isinstance(n, ast.FunctionDef) and n in tree(f).body and all(isinstance(x, ast.Pass) or isinstance(x, ast.Expr) and isinstance(x.value, ast.Constant) for x in n.body):
                bad.append(f"{f}:{n.lineno}: {n.name} is empty")
    # fields saved and read nowhere: written under a name that no other place of the kit holds
    whole = Counter(re.findall(r"[A-Za-z_][\w-]*", "\n".join(t for f, t in T.items() if "/tests/" not in f and not f.startswith("operations/"))))
    for f, t in own.items():
        for n in nodes(f):
            ks = [n.targets[0].slice] if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Subscript) else []
            bad += [f"{f}:{x.lineno}: field {x.value} is written and read nowhere" for x in ks if isinstance(x, ast.Constant) and isinstance(x.value, str) and whole[x.value] == 1]
    import conf, place   # late
    code_ = "\n".join(own.values())
    bad += [f"conf.py: nobody reads the setting {k}" for k in conf.ALL if len(re.findall(re.escape(k), code_)) < 2 and k.split(".")[0] + "." + "{" not in code_ and f'"{k.split(".")[0]}." +' not in code_]
    used = {s for k in place.KINDS.values() for s in k["steps"]} | {s for v in place.EPISODES.values() for s in v} | {"so_far"}
    bad += [f"place.py: no kind of work has the step {s}" for s in place.STEPS if s not in used]
    bad += [f"place.py: step {s} is in a kind of work and has no proof" for s in used if s not in place.STEPS]
    # commands only their own help names, and texts of events without a next step
    said = {f: t for f, t in T.items() if f.endswith(".md") and f not in ("README.md", "FEATURES.md") and not Path(f).name.startswith("_")}
    for f, t in own.items():
        n = Path(f).name
        doc = ast.get_docstring(tree(f)) or ""
        others = "\n".join(x for g, x in own.items() if g != f)
        for v in verbs(doc, n):
            if f"{n} {v}" in INSIDE or re.search(rf"{re.escape(n)}[^\n]{{0,80}}\b{v}\b", others) or any(re.search(rf"{re.escape(n)}[^\n`]*\b{v}\b", x) or n in x and re.search(rf"`{v}[` <\"]", x) for x in said.values()):
                continue
            if re.search(rf"{re.escape(n)} {v}\b", t.replace(doc, "").split('"""', 2)[-1]):   # the script itself says it when it is time
                continue
            bad.append(f"{f}: no agent, skill, card or script leads to the command {v}: name it in the order card of its owner")
    # texts
    md = {f: t for f, t in T.items() if f.endswith(".md")}
    for a in (f for f in md if f.startswith("agents/")):
        if not any(re.search(rf"\b{Path(a).stem}\b", t) for f, t in T.items() if f != a and f.startswith(("ROUTER", "skills/", "kitlib/place.py"))):
            bad.append(f"{a}: nobody calls this agent")
    for f, t in md.items():
        ls = [l for l in t.splitlines() if l.strip()]
        for i, l in enumerate(ls):
            if (h := re.match(r"(#+) ", l)) and (i + 1 == len(ls) or (g := re.match(r"(#+) ", ls[i + 1])) and len(g[1]) <= len(h[1])) and "```" not in t:
                bad.append(f"{f}: nothing under '{l[:60]}'")
    top = ("CLAUDE.md", "README.md", "FEATURES.md", "ROUTER.md", "MAP.md")
    for p in sorted(KIT.rglob("*")):
        if AWAY & set(p.relative_to(KIT).parts):
            continue
        f = rel(p)
        if p.is_dir():
            if not any(p.iterdir()) and not any(p.name in t for t in own.values()):
                bad.append(f"{f}/: an empty folder nobody uses")
        elif not p.stat().st_size:
            bad.append(f"{f}: empty")
        elif f not in top and not f.startswith(("craft/", "agents/", "skills/", ".git")) and p.name not in ("settings.json", "kit.json", "all.sh") and not f.startswith("kitlib/tests/test_"):
            if not any(p.name in t or p.suffix == ".py" and re.search(rf"\b{p.stem}\b", t) for g, t in T.items() if g != f) and not ("/" in f and any(f"*{p.suffix}" in t and Path(f).parent.name in t for t in own.values())):
                bad.append(f"{f}: nobody names it")
    return bad


def main(a):
    deep = "--deep" in a
    r = [x for x in a if x != "--deep"]
    if r[:1] == ["reach"] and len(r) == 2:
        out = reach(r[1], deep)
        print("\n".join(out) or f"nothing in the kit is called {r[1]}")
        return 0 if out else 1
    if r == ["lint"]:
        bad = loose()
        print("\n".join(bad) or "everything hangs together")
        return 1 if bad else 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except No as e:
        print("NO:", e)
        sys.exit(1)
