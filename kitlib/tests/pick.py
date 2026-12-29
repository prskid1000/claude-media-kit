"""pick: which test files (areas) a change needs. all.sh asks it; alone it only answers.
Usage: python -X utf8 pick.py                  what changed since the last commit (new files too); no git here: every area
       python -X utf8 pick.py kitlib/scan.py   for these files, paths from the kit folder
Prints the areas in one line, then why: per file its areas, NO TEST for a script no area reaches, UI for a file of the page.
The map, read anew each time: a test covers the scripts it imports or names as "x.py". A changed script takes along whoever imports it at the
top of the file, at any distance, and whoever imports it inside a function, one step: such late imports join nearly all scripts in a ring.
Any other file: the tests that name it (nobody: its folder) and those of the scripts that name it. Texts (.md): only the areas that read them like lint.
What a late import breaks at two steps' distance only `all.sh full` finds: run it once on the final state of a large change.
Exit codes: 0 ok, 1 a script cannot be read, git failed or the file is not in the kit."""
import ast, re, subprocess, sys
from pathlib import Path

KIT = Path(__file__).resolve().parents[2]
TEXT = {"heads", "keep", "names"}   # they read the agents, cards and guides themselves
PAGE = re.compile(r"kitlib/dash[a-z_]*\.(py|js|css)")


def read(p):
    """(imports at the top, imports inside functions, all plain texts) of one script."""
    t = ast.parse(p.read_text("utf-8"), str(p))
    names = lambda ns: {a.name.split(".")[0] for n in ns if isinstance(n, ast.Import) for a in n.names} | {n.module.split(".")[0] for n in ns if isinstance(n, ast.ImportFrom) and n.module}
    top = names(t.body)
    return top, names(ast.walk(t)) - top, {n.value for n in ast.walk(t) if isinstance(n, ast.Constant) and isinstance(n.value, str)}


def changed():
    """Paths from the kit folder, or None without git."""
    if not (KIT / ".git").exists():
        return None
    git = lambda *a: subprocess.run(["git", "-C", str(KIT), *a], capture_output=True, text=True, encoding="utf-8", check=True).stdout.split("\0")
    return sorted({f for f in git("diff", "HEAD", "--name-only", "--no-renames", "-z") + git("ls-files", "-o", "--exclude-standard", "-z") if f})


class Map:
    def __init__(self):
        self.scripts = {p.stem: read(p) for d in ("kitlib", "setup") for p in (KIT / d).glob("*.py")}
        self.tests = {p.stem[5:]: read(p) for p in (KIT / "kitlib" / "tests").glob("test_*.py")}
        media = KIT / "kitlib" / "media.py"   # its table MORE: the scripts behind the verbs, which only the operations run
        self.more = set(re.findall(r'"\w+": "(\w+)"', (re.search(r"^MORE = \{.*\}", media.read_text("utf-8"), re.M) or [""])[0])) if media.is_file() else set()

    def own(self, n):
        """Tests that import or run this script themselves."""
        return {t for t, (top, late, words) in self.tests.items() if n in top | late or f"{n}.py" in words or f"kitlib/{n}.py" in words}

    def script(self, n):
        near, at = {n}, {n}
        while at := {m for m, (top, _, _) in self.scripts.items() if top & at} - near:
            near |= at
        near |= {m for m, (_, late, _) in self.scripts.items() if n in late}
        return {t for m in near for t in self.own(m)} | ({"ops"} & set(self.tests) if n in self.more else set())

    def other(self, f):
        p, names = Path(f), lambda w, x: any(s == x or s.endswith("/" + x) for s in w)
        for x in (p.name, p.parts[0]):   # its name; if nobody says it, its folder
            by = {t for t, (_, _, words) in self.tests.items() if names(words, x)}
            by |= {t for n, (_, _, words) in self.scripts.items() if names(words, x) for t in self.own(n)}
            if by:
                return by
        return set()


def pick(files):
    """(areas, lines that say why)"""
    m, areas, why = Map(), set(), []
    every = set(m.tests)
    if files is None:
        return every, ["no git here, nothing to compare with: every area"]
    for f in files:
        p, bare = Path(f), ""
        if re.fullmatch(r"kitlib/tests/test_\w+\.py", f):
            got = {p.stem[5:]} & every
        elif re.fullmatch(r"(kitlib|setup)/\w+\.py", f):
            got = m.script(p.stem)
            bare = "" if got else f"NO TEST {f}: no area reaches it"
            got |= {"heads"} & every   # its head and map
        elif p.suffix == ".md":
            got = TEXT & every
        else:
            got = m.other(f)
            bare = f"NO TEST {f}: no area reaches it" if p.suffix in (".py", ".sh", ".js") and not got else ""
        why += [f"{f} -> {'every area' if got == every else ' '.join(sorted(got)) or 'no area'}"] + [bare] * bool(bare)
        if PAGE.fullmatch(f) and not any(x.startswith("UI ") for x in why):
            why.append("UI the page changed: look at it too, python -X utf8 kitlib/tests/ui.py")
        areas |= got
    return areas, why or ["nothing changed since the last commit"]


if __name__ == "__main__":
    try:
        fs = [Path(a).as_posix() for a in sys.argv[1:]]
        if gone := [f for f in fs if not (KIT / f).is_file()]:
            raise OSError(f"not in {KIT}: {' '.join(gone)}")
        areas, why = pick(fs or changed())
    except (OSError, SyntaxError, subprocess.CalledProcessError) as e:
        sys.exit(f"NO: {e}{getattr(e, 'stderr', '') or ''}")
    print(*sorted(areas))
    print(*why, sep="\n")
