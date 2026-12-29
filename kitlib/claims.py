"""claims: is a report true? Reads what an agent says it did and looks at the disk and the records: files, jobs, passes, repaired faults, the owner's words. No model, no graphics card.
Usage: python -X utf8 claims.py <production> "<report>"|@<file> [--since <hours>]     bossy before a report goes to the owner, picky before a work is passed on. --since: how long that agent worked; an older file was not made by it
Answers: TRUE with what shows it · FALSE: the disk says otherwise · OPEN: nobody can show it (nobody judged the take, the words of the owner are not on record).
"3 sentences without anything to look at" names what is said to be done or checked with no file, job, second or number: ask for it, do not pass it on.
It does not judge the work: a file that is there can still be bad.
Files: reads the production, .state/queue, jobs.jsonl, verdicts.jsonl, owner.jsonl; writes nothing.
Exit codes: 0 nothing false, 1 something is false or refused, 2 usage."""
import re, sys, time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib import No, PROJECTS, ROOT, heard, load, own   # noqa: E402
import render, tune   # noqa: E402

ENDS = "png|jpe?g|webp|mp4|mov|webm|gif|wav|flac|mp3|srt|abc|json|md|txt|pdf|cbz|epub"
FILE = re.compile(rf"[\"'`]([^\"'`\n]+?\.(?:{ENDS}))[\"'`]|(?<![\w\"'`])((?:[A-Za-z]:)?[\w./\\~-]*[\w-]\.(?:{ENDS}))\b", re.I)
TAKE = re.compile(r"(?<![\w./\\-])([a-z0-9]+(?:-[a-z0-9]+)*-v\d+)(?![\w.-]*\.\w{2,4}\b)\b", re.I)
PASSED = re.compile(r"\b(passed|approved|accepted|judged good)\b", re.I)
NOT = re.compile(r"\b(not|no|never|nobody|un\w+ed|waits?|until|refused|failed|should|must|will|if)\b", re.I)
DONE = re.compile(r"\b(done|finished|fixed|repaired|mended|tested|checked|verified|works|complete|completed|ready|passed)\b", re.I)


def find(p, name):
    """The file a report means: a whole path, one inside the production, or a bare name that lies there once or more (the newest)."""
    f, h = Path(name.replace("\\", "/")), PROJECTS / p
    for x in [f] if f.is_absolute() else [h / f, ROOT / f]:
        if x.is_file():
            return x
    same = [x for x in own(h) if x.name.lower() == f.name.lower() or not f.suffix and x.stem.lower() == f.name.lower()] if len(f.parts) == 1 else []
    return max(same, key=lambda x: x.stat().st_mtime, default=None)


def judged(p, f):
    """True, False or None: the last answer about this file, from the judges' record or the shot it was picked for."""
    v = tune.verdicts()
    j = next((r for r in reversed(tune.rows("jobs.jsonl")) if any(Path(m).resolve() == f.resolve() for m in r.get("made") or [])), {})
    if j.get("id") in v:
        return v[j["id"]]
    h = PROJECTS / p
    for x in [*h.glob("shots/*.json"), *h.glob("pages/*.json")]:
        try:
            d = load(x)
        except ValueError:
            continue
        for q in [d, *(d.get("panels") or [])]:
            if isinstance(q, dict) and any((h / k).resolve() == f.resolve() for k in q.get("passed") or {}):
                return True
    return None


def check(p, text, since=None, now=None):
    """[(TRUE, FALSE or OPEN, what)], and the sentences that show nothing."""
    if not (PROJECTS / p / "project.json").is_file():
        raise No(f"no production {p}: studio.py status")
    d, out, bare = load(PROJECTS / p / "project.json"), {}, []
    add = lambda s, what: out.setdefault(what, s)
    for s in re.split(r"(?<=[.!?;])\s+|\n+", text):
        names = [a or b for a, b in FILE.findall(s)] + TAKE.findall(s)
        yes = PASSED.search(s) and not NOT.search(s)
        for n in names:
            f = find(p, n)
            if not f:
                if not NOT.search(s):
                    add("FALSE", f"{n}: there is no such file")
                continue
            z = f.stat()
            if not z.st_size:
                add("FALSE", f"{n}: the file is empty")
            elif since and (now or time.time()) - z.st_mtime > since * 3600 and not yes:
                add("OPEN", f"{n}: written {time.strftime('%d %b %H:%M', time.localtime(z.st_mtime))}, before this work began")
            else:
                add("TRUE", f"{n}: there, {z.st_size / 1e6:.1f} MB" if z.st_size > 1e5 else f"{n}: there, {z.st_size} bytes")
            if f.suffix == ".json":
                try:
                    load(f)
                except ValueError:
                    add("FALSE", f"{n}: cannot be read, it is damaged")
            if yes and f.suffix.lower() in (".png", ".jpg", ".webp", ".mp4", ".wav", ".flac", ".mp3"):
                j = judged(p, f)
                add({True: "TRUE", False: "FALSE", None: "OPEN"}[j], f"{n} passed: " + {True: "on record", False: "the last judge refused it", None: "nobody's answer is on record"}[j])
        jobs = [int(x) for m in re.findall(r"\bjobs? (\d+(?:(?:, ?| and | to )\d+)*)", s, re.I) for x in re.findall(r"\d+", m)]
        for i in jobs if DONE.search(s) and not NOT.search(s) else []:
            st = render.get(i)["state"] if render.there(i) else "nowhere in the queue"
            add("TRUE" if st == "done" else "FALSE", f"job {i} is {st}")
        for i in re.findall(r"\bfault (\d+)\b", s, re.I) if DONE.search(s) and not NOT.search(s) else []:
            x = next((x for x in d.get("faults", []) if x["n"] == int(i)), None)
            add("TRUE" if x and x.get("fixed") else "FALSE", f"fault {i} is " + ("closed" if x and x.get("fixed") else "still open: studio.py fixed, by somebody who did not repair it" if x else "not on the list"))
        said = re.findall(r"[\"“]([^\"”]{3,})[\"”]", s) if re.search(r"\bowner\b", s, re.I) else []
        for q in said:
            if not FILE.fullmatch(f'"{q}"'):
                add("TRUE" if heard(q) else "OPEN", f'the owner said "{q[:80]}": ' + ("on record" if heard(q) else "not in their messages here"))
        if DONE.search(s) and not NOT.search(s) and not names and not jobs and not said and not re.search(r"\d", s) and len(s.split()) > 2:
            bare.append(" ".join(s.split())[:140])
    return sorted(((v, k) for k, v in out.items()), key=lambda x: ("FALSE", "OPEN", "TRUE").index(x[0])), bare


def main(a):
    since = a[a.index("--since") + 1] if "--since" in a[:-1] else None
    a = [x for i, x in enumerate(a) if x != "--since" and (not i or a[i - 1] != "--since")]
    if len(a) != 2 or a[0].startswith("-") or since and not re.fullmatch(r"\d+(\.\d+)?", since):
        print(__doc__)
        return 2
    if a[1].startswith("@") and not Path(a[1][1:]).is_file():
        raise No(f"no file {a[1][1:]}")
    out, bare = check(a[0], Path(a[1][1:]).read_text("utf-8", "replace") if a[1].startswith("@") else a[1], float(since) if since else None)
    print(*(f"{s:<5} {w}" for s, w in out), sep="\n") if out else print("nothing in it can be looked up: no file, take, job, fault or word of the owner")
    if bare:
        print(f"{len(bare)} sentence{'s' * (len(bare) > 1)} without anything to look at:", *(f"  {x}" for x in bare[:5]), sep="\n")
    return 1 if any(s == "FALSE" for s, _ in out) else 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except No as e:
        import learn
        learn.refused(e)
        sys.exit(1)
