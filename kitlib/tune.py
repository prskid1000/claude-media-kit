"""tune: settings and time limits learned from this PC's own jobs. A setting wins on results first, speed second.
Usage: python -X utf8 tune.py verdict <job id>|last pass|fail    the judge's answer for one job
       python -X utf8 tune.py checkers                          how often look.py agreed with the critic on real takes
       python -X utf8 tune.py best <tag>                         what each setting gave, the winner first
In code: best(tag) -> settings or {}; limit(tag, size) -> seconds after which a job hangs.
A setting needs 5 judged jobs before it can win. Exit codes: 0 ok, 1 refused, 2 usage."""
import json, os, statistics, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import conf   # noqa: E402
from lib import No, ROOT, lines, load, locked   # noqa: E402

STATE = Path(os.environ.get("MEDIA_STATE", ROOT / ".claude" / ".state"))
ENOUGH = 5


def rows(name):
    return lines(STATE / name)


def verdicts():
    return {r["job"]: r["pass"] for r in rows("verdicts.jsonl")}   # the last answer counts


def verdict(job, ok):
    js = [r for r in rows("jobs.jsonl") if r.get("id")]
    j = js[-1] if job == "last" and js else next((r for r in js if r["id"] == job), None)
    if not j:
        raise No(f"no job {job}")
    with locked("verdicts"), (STATE / "verdicts.jsonl").open("a", encoding="utf-8") as h:
        h.write(json.dumps({"job": j["id"], "pass": ok}) + "\n")
    return j["id"]


def table(tag):
    """[(settings, passed, judged, median seconds)], best first."""
    v, g = verdicts(), {}
    for r in rows("jobs.jsonl"):
        if r["tag"] == tag and r["ok"] and r.get("id") in v and r.get("settings"):
            g.setdefault(json.dumps(r["settings"], sort_keys=True), []).append((v[r["id"]], r["seconds"]))
    out = [(json.loads(k), sum(p for p, _ in x), len(x), statistics.median(s for _, s in x)) for k, x in g.items()]
    # a small sample is judged with one pass and one fail added; under 5 points of difference the faster one wins
    return sorted(out, key=lambda r: (r[2] < ENOUGH, -round((r[1] + 1) / (r[2] + 2) * 20), r[3]))


def best(tag):
    if not conf.get("learn.tune"):
        return {}
    t = table(tag)
    return t[0][0] if t and t[0][2] >= ENOUGH else {}


def judged(made, ok):
    """The answer for the job that made this file, if one did."""
    j = next((r for r in reversed(rows("jobs.jsonl")) if any(Path(m) == Path(made).resolve() for m in r.get("made") or [])), None)
    return verdict(j["id"], ok) if j else None


def limit(tag, size=""):
    import learn
    return learn.limit(tag, size)


def checkers():
    """The machine check against the critic's answers: what it misses is what people must look for."""
    v, n = verdicts(), {}
    for r in rows("jobs.jsonl"):
        for m in r.get("made") or [] if r.get("id") in v else []:
            f = Path(m + ".look.json")
            if f.is_file():
                k = "fault seen" if load(f)["found"] else "nothing seen"
                n.setdefault((v[r["id"]], k), []).append(Path(m).name)
    return "\n".join(f"critic {'passed' if ok else 'rejected'}, look.py {k}: {len(x)} ({', '.join(x[-4:])})" for (ok, k), x in sorted(n.items()))


def main(a):
    if len(a) == 3 and a[0] == "verdict" and a[2] in ("pass", "fail"):
        print(verdict(a[1], a[2] == "pass"))
    elif a == ["checkers"]:
        print(checkers() or "no judged take was checked by look.py yet")
    elif len(a) == 2 and a[0] == "best":
        for s, p, n, sec in table(a[1]) or []:
            print(f"{p}/{n} passed, {sec:.0f} s: {json.dumps(s)}" + ("" if n >= ENOUGH else " (too few to win)"))
        print("in use:", json.dumps(best(a[1])) if best(a[1]) else "the defaults")
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except No as e:
        import learn
        learn.refused(e)
        sys.exit(1)
