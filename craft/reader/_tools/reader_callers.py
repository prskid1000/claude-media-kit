"""Trial: who names the functions a diff touches. Usage: reader_callers.py <kit> <diff>"""
import re, sys, pathlib
K, d = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]).read_text("utf-8")
own, names = "", set()
for l in d.splitlines():
    if l.startswith("+++ b/"): own = l[6:]
    m = re.match(r"@@.*@@\s*def (\w+)", l) or re.match(r"[+-]\s*def (\w+)", l)
    if m and own.endswith(".py"): names.add((own, m[1]))
files = [p for g in ("kitlib/*.py", "setup/*.py", "kitlib/tests/*.py", "agents/*.md", "skills/*/SKILL.md", "*.md") for p in K.glob(g)]
for f, n in sorted(names):
    hit = [f"{p.name}:{i}" for p in files for i, l in enumerate(p.read_text("utf-8").splitlines(), 1) if re.search(rf"\b{n}\b", l) and f"def {n}" not in l]
    print(f"{f} {n}: {len(hit)} {' '.join(hit[:12])}")
