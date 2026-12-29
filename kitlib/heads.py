"""heads: every script begins with the same head, and the map in it is always true: open only the lines you need.
Usage: python -X utf8 heads.py            what is wrong with the heads (care.py lint asks it too)
       python -X utf8 heads.py fix        draws each `Sections:` map anew from the marks `# ---- <name>: <what>`
       python -X utf8 heads.py map [<script>]     purpose of every script; or the sections of one, with their functions
       python -X utf8 heads.py show <file> "<name>" ...     only that part: function, class, value or section of a script; heading of a text (a card, research, a skill)
       python -X utf8 heads.py json <file> [--get <a.b.0>]     what a JSON file is made of, or one part of it
The head: `<name>: <purpose>`, Usage, Files (what it reads and writes, when it writes anything), Exit codes, Sections (from 250 lines on).
Files: reads and, with fix, rewrites kitlib/*.py and setup/setup.py. Exit codes: 0 ok, 1 something is wrong, 2 usage."""
import ast, json, os, re, sys, textwrap
from pathlib import Path

KIT = Path(os.environ.get("MEDIA_KIT") or Path(__file__).resolve().parents[1])
LONG, BIG = 250, 450   # lines that need a map; lines of one section that is too big to be a help
MARK = re.compile(r"# ---- ([^:]+): (.+)")
MAP = re.compile(r"\n+Sections: .*?(?=\n\n|\n[A-Z]\w+ ?\w*:|\Z)", re.S)

scripts = lambda: [*sorted((KIT / "kitlib").glob("*.py")), *(KIT / "setup").glob("setup.py")]


def parts(s):
    """[(first line, last line, name, what)] by the marks."""
    ls = s.split("\n")
    at = [(i + 1, *MARK.fullmatch(l).groups()) for i, l in enumerate(ls) if MARK.fullmatch(l)]
    end = len(s.rstrip("\n").split("\n"))
    return [(a, (at[k + 1][0] - 1 if k + 1 < len(at) else end), n, w) for k, (a, n, w) in enumerate(at)]


def drawn(s):
    """The script with a fresh map as the last part of its head."""
    if not (m := re.match(r'(#![^\n]*\n)?"""(.*?)"""', s, re.S)):
        return s
    for _ in range(4):   # the map itself moves the lines it names
        m = re.match(r'(#![^\n]*\n)?"""(.*?)"""', s, re.S)
        head = MAP.sub("", m[2]).rstrip()
        ps = parts(s)
        text = "\n" + "\n".join(textwrap.wrap("Sections: " + " · ".join(f"L{a}-{b} {n}" for a, b, n, _ in ps), 160, break_on_hyphens=False)) if ps else ""
        new = (m[1] or "") + '"""' + head + text + '"""' + s[m.end():]
        if new == s:
            break
        s = new
    return s


def lint():
    out = []
    for p in scripts():
        s = p.read_text("utf-8").replace("\r\n", "\n")
        try:
            d = ast.get_docstring(ast.parse(s), clean=False) or ""
        except SyntaxError:
            continue   # care.lint names it
        n, long = p.name, s.count("\n")
        if not d.startswith(f"{p.stem}: "):
            out.append(f"{n}: its first line must be \"{p.stem}: <what it is for>\"")
        out += [f"{n}: the head has no {k}" for k in ("Usage:", "Exit codes:") if k not in d]
        if re.search(r"write_text|write_bytes|\bsave\(|\.open\([\"'][wa]", s) and "Files:" not in d:
            out.append(f"{n}: it writes files, the head has no Files:")
        ps = parts(s)
        if long >= LONG and not ps:
            out.append(f"{n}: {long} lines and no section marks (# ---- <name>: <what>)")
        if ps and drawn(s) != s:
            out.append(f"{n}: its Sections map is old: heads.py fix")
        out += [f"{n}: section {x} has {b - a} lines, limit {BIG}: divide it" for a, b, x, _ in ps if b - a > BIG]
    return out


def fix():
    done = []
    for p in scripts():
        b = p.read_bytes()
        s = b.decode("utf-8").replace("\r\n", "\n")
        if (new := drawn(s)) != s:
            p.write_bytes((new.replace("\n", "\r\n") if b"\r\n" in b else new).encode("utf-8"))
            done.append(p.name)
    return done


def show(name=None):
    out = []
    for p in scripts():
        s = p.read_text("utf-8").replace("\r\n", "\n")
        if name is None:
            out.append(f"{p.name:<13} {s.count(chr(10)):>5}  " + (ast.get_docstring(ast.parse(s)) or "?").split("\n")[0].partition(": ")[2])
        elif p.stem == name.removesuffix(".py"):
            fs = [(x.lineno, x.name) for x in ast.parse(s).body if isinstance(x, (ast.FunctionDef, ast.ClassDef))]
            out += [f"L{a}-{b} {n}: {w}\n     " + " ".join(f"{f}:{l}" for l, f in fs if a <= l <= b) for a, b, n, w in parts(s)] or [" ".join(f"{f}:{l}" for l, f in fs)]
    return "\n".join(out)


def found(name):
    """A file by path, or by its name alone inside the kit."""
    p = Path(name)
    if p.is_file():
        return p
    hits = [f for f in KIT.rglob(p.name if p.suffix else p.name + ".*") if not {".git", ".runtime", ".state", "__pycache__"} & set(f.relative_to(KIT).parts) and f.as_posix().endswith(name if p.suffix else f"{name}{f.suffix}")]
    return hits[0] if hits else None


def part(p, name):
    """The lines of one named part, with their numbers, or None."""
    s = p.read_text("utf-8").replace("\r\n", "\n")
    ls, w = s.split("\n"), name.lower()
    at = []
    if p.suffix == ".py":
        for n in ast.walk(ast.parse(s)):
            names = [n.name] if isinstance(n, (ast.FunctionDef, ast.ClassDef, ast.AsyncFunctionDef)) else [x.id for t in n.targets for x in ast.walk(t) if isinstance(x, ast.Name)] if isinstance(n, ast.Assign) else []
            if name in names:
                at.append((min([n.lineno, *(d.lineno for d in getattr(n, "decorator_list", []))]), n.end_lineno))
        at = at[:3] or [(a, b) for a, b, n, _ in parts(s) if n.lower() == w]
    else:
        hs = [(i, len(m[1]), m[2]) for i, l in enumerate(ls, 1) if (m := re.match(r"(#+) (.+)", l))]
        for k, (i, deep, t) in enumerate(hs):
            if w in t.lower():
                at.append((i, next((j - 1 for j, d, _ in hs[k + 1:] if d <= deep), len(ls))))
                break
    return "\n".join(f"{p.name}:{i}: {ls[i - 1]}" if i == a else ls[i - 1] for a, b in at for i in range(a, b + 1)) if at else None


def names_of(p):
    s = p.read_text("utf-8").replace("\r\n", "\n")
    return ", ".join(n.name for n in ast.parse(s).body if isinstance(n, (ast.FunctionDef, ast.ClassDef))) if p.suffix == ".py" else " · ".join(re.findall(r"(?m)^#+ (.+)", s))


def made_of(x, deep=2):
    """The shape of JSON data: names, kinds, counts, short values."""
    if isinstance(x, dict):
        return "{" + ", ".join(f"{k}: {made_of(v, deep - 1)}" for k, v in [*x.items()][:40]) + (f", and {len(x) - 40} more" if len(x) > 40 else "") + "}" if deep else f"{{{len(x)} names}}"
    if isinstance(x, list):
        return f"[{len(x)}" + (f" x {made_of(x[0], deep - 1)}" if x and deep else "") + "]"
    return json.dumps(x if not isinstance(x, str) or len(x) < 60 else x[:57] + "...", ensure_ascii=False)


def main(a):
    if a[:1] == ["show"] and len(a) > 2:
        if not (p := found(a[1])):
            print(f"no file {a[1]}")
            return 1
        out = [(n, part(p, n)) for n in a[2:]]
        print("\n\n".join(t for _, t in out if t))
        if gone := [n for n, t in out if not t]:
            print(f"not in {p.name}: {', '.join(gone)}. It has: {names_of(p)[:3000]}")
        return 1 if gone else 0
    if a[:1] == ["json"] and (len(a) == 2 or len(a) == 4 and a[2] == "--get"):
        x = json.loads(Path(a[1]).read_text("utf-8"))
        for k in a[3].split(".") if len(a) == 4 else []:
            try:
                x = x[int(k)] if isinstance(x, list) else x[k]
            except (KeyError, IndexError, ValueError, TypeError):
                print(f"no {k} there: {made_of(x, 1)}")
                return 1
        t = json.dumps(x, ensure_ascii=False, indent=1) if len(a) == 4 else ""
        print(t if t and len(t) < 6000 else made_of(x))
        return 0
    if not a:
        print("\n".join(b := lint()) or "all heads are right")
        return 1 if b else 0
    if a == ["fix"]:
        print("new map: " + ", ".join(d) if (d := fix()) else "all maps were right")
        return 0
    if a[0] == "map" and len(a) < 3:
        t = show(*a[1:])
        print(t or f"no script {a[1]}")
        return 0 if t else 1
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
