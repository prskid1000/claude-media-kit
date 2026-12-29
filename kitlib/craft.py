"""craft: how the work is really done, one topic per card, for every role. Find a card, read only the part you need.
Usage: python -X utf8 craft.py list [<role>] [--format manga] [--step edit]     the cards of a role: id, when to open it; without a role: how many each has
       python -X utf8 craft.py find <words> [--role cutty] [--format film] [--n 6]     the best cards for a question or a fault, in plain words
       python -X utf8 craft.py show <role/topic> ["<section>" ...]     the card, or only these sections of it
       python -X utf8 craft.py research [<file> ["<part of a heading>"]]     the long studies in research/: without a heading its parts with their sizes, with one only that part
       python -X utf8 craft.py checks <role> [--format film]     every yes/no question of a role in one list: what picky refuses with
       python -X utf8 craft.py lint     each card: head complete, size, sections, links, sources, no two alike
Cards: D:/Media/.claude/craft/<role>/<topic>.md (another folder: MEDIA_CRAFT). The index is read from the cards each time, so it is never old.
Beside the cards of each role: _sources.md what was studied, with links; _kit.md wishes for the kit; _gaps.md. craft/_library.md: every work. setup/licences: the licence texts of our models as read on 28 Dec 2026.
Exit codes: 0 ok, 1 nothing found or a fault, 2 usage."""
import argparse, math, os, re, sys
from collections import Counter
from pathlib import Path
from lib import who as called, crew_args   # noqa: E402

KIT = Path(__file__).resolve().parents[1]
HEAD = ("id", "roles", "formats", "steps", "when", "gist", "words", "see")
FORMATS = {"film", "series", "anime", "manga", "webtoon", "reel", "song", "all"}
STEPS = {"story", "script", "design", "storyboard", "make", "edit", "sound", "review", "release", "all"}
SECTIONS = ("Why", "Do", "Avoid", "Decide", "Example", "Flow", "By format", "With our tools", "Checks", "Sources")
ALWAYS = ("order", "flow", "faults")   # every role has these
SMALL, BIG = 700, 6000   # characters of a card
WEIGHT = {"id": 4, "words": 4, "when": 3, "gist": 2, "body": 1}
STOP = set("a an and are as at be by for from how i in is it its my no not of on or our that the this to too was we what when with you your".split())


def home():
    return Path(os.environ.get("MEDIA_CRAFT") or KIT / "craft")


def parts(t):
    """[(section name, its text)] of a card's body."""
    x = re.split(r"(?m)^## +(.+?) *$", t)
    return [(x[i], x[i + 1].strip()) for i in range(1, len(x) - 1, 2)]


def split(v):
    return [x.strip() for x in v.split(",") if x.strip() and x.strip() != "-"]


def card(p):
    t = p.read_text("utf-8").replace("\r\n", "\n")
    m = re.match(r"---\n(.*?)\n---\n(.*)", t, re.S)
    h = dict((k.strip(), v.strip()) for k, _, v in (r.partition(":") for r in (m[1] if m else "").split("\n")) if k.strip())
    return {**{k: h.get(k, "") for k in HEAD}, "head": bool(m), "extra": sorted(set(h) - set(HEAD)), "body": m[2] if m else t, "size": len(t), "path": p, "key": f"{p.parent.name}/{p.stem}"}


def cards():
    return [card(p) for p in sorted(home().glob("*/*.md")) if not p.name.startswith("_") and not p.parent.name.startswith("_")]


def fits(c, role=None, fmt=None, step=None):
    ok = lambda want, have: not want or want in have or "all" in have
    return ok(role, split(c["roles"]) + [c["key"].split("/")[0]]) and ok(fmt, split(c["formats"])) and ok(step, split(c["steps"]))


def stem(w):
    for e in ("ing", "ies", "es", "ed", "s"):
        if w.endswith(e) and len(w) - len(e) >= 3:
            w = w[:-len(e)]
            break
    return w[:-1] if len(w) > 3 and (w[-1] == "e" or w[-1] == w[-2]) else w


def tokens(t):
    return [stem(w) for w in re.findall(r"\w+", t.lower()) if w not in STOP]


def find(q, cs, n=6):
    """BM25 over the cards; a word in the head counts more than one in the text."""
    want, docs = set(tokens(q)), []
    for c in cs:
        d = Counter()
        for k, by in WEIGHT.items():
            for w in tokens(c["key"].replace("-", " ") if k == "id" else c[k]):
                d[w] += by
        docs.append(d)
    mean = sum(sum(d.values()) for d in docs) / max(len(docs), 1) or 1
    out = []
    for c, d in zip(cs, docs):
        s, long = 0.0, sum(d.values())
        for w in want & set(d):
            have = sum(w in x for x in docs)
            s += math.log(1 + (len(docs) - have + 0.5) / (have + 0.5)) * d[w] * 2.2 / (d[w] + 1.2 * (0.25 + 0.75 * long / mean))
        if s:
            out.append((s, c))
    return [c for _, c in sorted(out, key=lambda x: (-x[0], x[1]["key"]))[:n]]


def row(c):
    return f"{c['key']}  [{', '.join(s for s, _ in parts(c['body']))}]\n   open when: {c['when']}\n   {c['gist']}"


def known(name):
    return next((s for s in SECTIONS if re.match(re.escape(s) + r"\b", name, re.I)), None)


def unled():
    """Cards no step leads to: named by no agent, skill, page of the kit, script or order card, nor by a card that is. "See" lists and the search do not count."""
    cs = {c["key"]: c for c in cards()}
    full = lambda t: {k for k in re.findall(r"\b[a-z]+/[a-z0-9-]+\b", t) if k in cs}
    texts = [p for p in (KIT / "CLAUDE.md", KIT / "ROUTER.md", KIT / "MAP.md", *KIT.glob("agents/*.md"), *KIT.glob("skills/*/SKILL.md"), *KIT.glob("kitlib/*.py")) if p.is_file()]
    if not (KIT / "agents").is_dir() or "MEDIA_CRAFT" in os.environ:   # cards of a test
        return []
    led, todo = set(), [(p.stem if p.parent.name == "agents" else "", p.read_text("utf-8")) for p in texts] + [(k.split("/")[0], c["body"]) for k, c in cs.items() if k.endswith("/order") and k.split("/")[0] != "reels"]
    led |= {k for k in cs if k.endswith("/order") and k.split("/")[0] not in ("reels", "bossy")}
    while todo:
        role, t = todo.pop()
        t = re.split(r"(?m)^## Sources", t)[0]
        new = full(t) | {k for k in cs if role and k.startswith(role + "/") and re.search(rf"(?<![\w/-]){re.escape(k.split('/')[1])}(?![\w/-])", t)}
        todo += [(k.split("/")[0] if k.endswith("/order") else "", cs[k]["body"]) for k in new - led]
        led |= new
    return sorted(set(cs) - led)


def lint():
    cs, bad = cards(), [f"{k}: no step leads to it: name it in {k.split('/')[0]}/order or in the agent's file" for k in unled()]
    keys, crew = {c["key"] for c in cs}, {p.stem for p in (KIT / "agents").glob("*.md")} | {"bossy"}
    for c in cs:
        say = lambda t: bad.append(f"{c['key']}: {t}")
        if not c["head"]:
            say("no head between two --- lines")
            continue
        for k in HEAD:
            if not c[k]:
                say(f"head: {k} is missing")
        for k in c["extra"]:
            say(f"head: {k} is not a field")
        if c["id"] and c["id"] != c["key"]:
            say(f"its id says {c['id']}")
        for k, may in (("roles", crew), ("formats", FORMATS), ("steps", STEPS)):
            for x in split(c[k]):
                if x not in may:
                    say(f"{k}: {x} is unknown")
        for x in split(c["see"]):
            if x not in keys:
                say(f"see: no card {x}")
        if len(c["gist"]) > 200:
            say(f"gist: {len(c['gist'])} characters, limit 200")
        if not SMALL <= c["size"] <= BIG:
            say(f"{c['size']} characters, wanted {SMALL} to {BIG}")
        ps = parts(c["body"])
        for s, t in ps:
            if not known(s):
                say(f"section '{s}' is not one of: {', '.join(SECTIONS)}")
            elif not t:
                say(f"section '{s}' is empty")
        if "Sources" not in {known(s) for s, _ in ps}:
            say("no Sources")
    for i, a in enumerate(cs):
        for b in cs[i + 1:]:
            x, y = (set(tokens(z["gist"])) for z in (a, b))
            if len(x) > 4 and len(x & y) / len(x | y) > 0.75:
                bad.append(f"{a['key']} and {b['key']}: the same rule twice")
    for r in sorted({k.split("/")[0] for k in keys} & crew):
        bad += [f"{r}: no card {r}/{x}" for x in ALWAYS if f"{r}/{x}" not in keys]
    return bad


def main(a):
    p = argparse.ArgumentParser(add_help=False)
    p.add_argument("verb", choices=("list", "find", "show", "checks", "research", "lint"))
    p.add_argument("rest", nargs="*")
    p.add_argument("--role"), p.add_argument("--format"), p.add_argument("--step"), p.add_argument("--n", type=int, default=6)
    if not a or a[0] in ("-h", "--help"):
        print(__doc__)
        return 0 if a else 2
    o = p.parse_args(a)
    o.role = called(o.role)
    if o.verb in ("list", "show", "checks") and o.rest:   # critic/bar is picky/bar   # old names
        r, s, x = o.rest[0].partition("/")
        o.rest[0] = called(r) + s + x
    if o.verb == "lint":
        bad = lint()
        print("\n".join(bad) or f"{len(cards())} cards ok")
        return 1 if bad else 0
    if o.verb == "research":
        d = Path(__file__).resolve().parents[1] / "research"
        fs = {f.stem: f for f in sorted(d.glob("*.md"))}
        if not o.rest:
            print("\n".join(f"{n}: {f.read_text('utf-8').splitlines()[0].lstrip('# ')}, {f.stat().st_size // 1000} thousand characters" for n, f in fs.items()))
            return 0
        if o.rest[0].removesuffix(".md") not in fs:
            print(f"no study {o.rest[0]}: {', '.join(fs)}")
            return 1
        ps = re.split(r"(?m)^(?=#{2,3} )", fs[o.rest[0].removesuffix(".md")].read_text("utf-8"))[1:]
        w = " ".join(o.rest[1:]).lower()
        got = [x for x in ps if w and w in x.splitlines()[0].lower()]
        print("\n".join(got)[:12000] if got else "\n".join(f"{x.splitlines()[0]}  ({len(x)})" for x in ps))
        return 0 if got or not w else 1
    if o.verb in ("find", "show", "checks") and not o.rest:
        print(f"{o.verb}: what? See the help")
        return 2
    role = o.role or (o.rest[0] if o.rest and o.verb in ("list", "checks") else None)
    cs = [c for c in cards() if fits(c, role, o.format, o.step)]
    if o.verb == "list":
        if role:
            print("\n".join(f"{c['key']}: {c['when']}" for c in cs) or f"no cards for {role}")
        else:
            print("\n".join(f"{r}: {n} cards" for r, n in sorted(Counter(c["key"].split("/")[0] for c in cs).items())) or "no cards")
        return 0 if cs else 1
    if o.verb == "find":
        hit = find(" ".join(o.rest), cs, o.n)
        print("\n".join(map(row, hit)) or "nothing found: other words, or craft.py list <role>")
        return 0 if hit else 1
    if o.verb == "checks":
        out = [f"{c['key']}\n{t}" for c in cs for s, t in parts(c["body"]) if known(s) == "Checks"]
        print("\n\n".join(out) or f"no checks for {role}")
        return 0 if out else 1
    c = next((c for c in cs if c["key"] == o.rest[0]), None)
    if not c:
        near = find(o.rest[0].replace("/", " ").replace("-", " "), cs, 3)
        print(f"no card {o.rest[0]}" + (": " + ", ".join(x["key"] for x in near) if near else ""))
        return 1
    if not o.rest[1:]:
        print(f"{c['key']}: {c['gist']}\n\n{c['body'].strip()}\n\nSee also: {c['see']}")
        return 0
    ps = parts(c["body"])
    got = [(s, t) for s, t in ps if any(s.lower().startswith(w.lower()) for w in o.rest[1:])]
    print("\n\n".join(f"## {s}\n{t}" for s, t in got) or f"{c['key']} has: {', '.join(s for s, _ in ps)}")
    return 0 if got else 1


if __name__ == "__main__":
    sys.exit(main(crew_args(sys.argv[1:])))
