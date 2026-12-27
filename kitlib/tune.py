"""tune: settings and time limits learned from this PC's own jobs. A setting wins on results first, speed second.
Usage: python -X utf8 tune.py verdict <job id>|last pass|fail    the judge's answer for one job
       python -X utf8 tune.py checkers                          how often look.py agreed with the critic on real takes
       python -X utf8 tune.py control <good clip>               a copy with a neutral name; most copies hide one planted fault. The critic judges it like any take
       python -X utf8 tune.py answer <id> pass|"no @<second> <what>; ..."    the critic's words for it: only now you learn what was planted
       python -X utf8 tune.py real <id> | unreal <id>           nothing was planted, yet the critic named a fault: somebody zoomed in, and it is there or not
       python -X utf8 tune.py best <tag>                         what each setting gave, the winner first
In code: best(tag) -> settings or {}; limit(tag, size) -> seconds after which a job hangs.
A setting needs 5 judged jobs before it can win. Exit codes: 0 ok, 1 refused, 2 usage."""
import json, os, random, re, secrets, statistics, subprocess, sys, time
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


PLANTS = {"double": "a part of the picture is there twice", "smear": "a part of the picture is smeared", "mirror": "left and right are swapped", "colour": "the colours change"}


def note(r):
    STATE.mkdir(parents=True, exist_ok=True)
    with locked("controls"), (STATE / "controls.jsonl").open("a", encoding="utf-8") as h:
        h.write(json.dumps(r) + "\n")


def busiest(f, at):
    """The part with the most detail, as shares: there a fault can be seen."""
    b = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{at:.2f}", "-i", str(f), "-frames:v", "1", "-vf", "scale=16:9:flags=area,format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout
    if len(b) != 144:
        return 0.1, 0.4
    cell = lambda x, y: [b[(y + j) * 16 + x + i] for j in range(3) for i in range(3)]
    x, y = max(((x, y) for x in range(1, 13) for y in range(1, 6)), key=lambda c: statistics.pstdev(cell(*c)))
    return x / 16, y / 9


class Faint(No):
    pass


def unlike(f, o, a, b, part="null", colour=False):
    """How far the copy is from the original in the changed part, during the fault, PSNR in dB: over 35 nobody sees it."""
    t = ("-ss", f"{a + 0.1:.2f}", "-t", f"{max(0.2, b - a - 0.2):.2f}", "-i")
    r = subprocess.run(["ffmpeg", "-hide_banner", *t, str(f), *t, str(o), "-lavfi", f"[0:v]{part},format=yuv420p[a];[1:v]{part},format=yuv420p[b];[a][b]psnr", "-f", "null", "-"], capture_output=True, text=True).stderr
    m = re.findall(r" [uv]:([\d.]+|inf)" if colour else r"average:([\d.]+|inf)", r)   # grain changes the brightness, only a colour fault changes the colours
    return min((99.0 if x == "inf" else float(x) for x in m), default=99.0)


def control(clip, kind=None):
    """kind only for tests: otherwise nobody who asks for the clip learns what is in it."""
    f = Path(clip)
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(f)], capture_output=True, text=True)
    try:
        d = float(r.stdout)
    except ValueError:
        raise No(f"no clip: {clip}")
    if d < 2:
        raise No("a control clip needs 2 seconds or more")
    if not kind:
        kinds = random.sample([*PLANTS], len(PLANTS)) if random.random() < 0.7 else ["clean"]
        for k in kinds:
            try:
                return control(clip, k)
            except Faint:
                pass
        raise No("no fault would be seen in this clip: take another one")
    a = round(d * random.uniform(0.3, 0.5), 2)
    b = round(min(d, a + max(0.8, d * 0.3)), 2)
    on, (x, y) = f"enable='between(t,{a},{b})'", busiest(f, a)
    soft = "format=yuva420p,geq=lum='lum(X,Y)':cb='cb(X,Y)':cr='cr(X,Y)':a='255*min(1,min(min(X,W-X)/W,min(Y,H-Y)/H)*6)'"   # no hard edge that gives it away
    to = (x + 0.5) % 1 if (x + 0.5) % 1 < 0.8 else 0.02
    part = f"crop=iw*3/16:ih/3:iw*{x:.3f}:ih*{y:.3f}"
    g = {"clean": "[0:v]null", "colour": f"[0:v]hue=h=40:{on}", "mirror": f"[0:v]split[a][b];[b]hflip[c];[a][c]overlay={on}",
         "double": f"[0:v]split[a][b];[b]{part},{soft}[c];[a][c]overlay=x=W*{to:.3f}:y=H*{y:.3f}:{on}",
         "smear": f"[0:v]split[a][b];[b]{part},gblur=sigma=7,{soft}[c];[a][c]overlay=x=W*{x:.3f}:y=H*{y:.3f}:{on}"}[kind]
    i = secrets.token_hex(2)
    o = ROOT / "work" / "review" / f"take-{i}.mp4"
    o.parent.mkdir(parents=True, exist_ok=True)
    r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(f), "-filter_complex", g + ",format=yuv420p[v]", "-map", "[v]", "-map", "0:a?", "-c:v", "libx264", "-crf", "14", "-c:a", "copy", "-map_metadata", "-1", str(o)], capture_output=True, text=True)
    if r.returncode:
        raise No(f"control clip not made: {r.stderr.strip()[-200:]}")
    if kind != "clean" and unlike(f, o, a, b, {"smear": part, "double": part.replace(f"iw*{x:.3f}", f"iw*{to:.3f}")}.get(kind, "null"), kind == "colour") > (24 if kind == "mirror" else 36):   # a colour fault in a black and white clip is none
        o.unlink()
        raise Faint(f"{kind} cannot be seen in this clip")
    note({"id": i, "kind": kind, "a": a, "b": b, "clip": str(f), "at": time.strftime("%Y-%m-%dT%H:%M:%S")})
    return o


def answer(i, words):
    cs = rows("controls.jsonl")
    c = next((r for r in cs if r["id"] == i and "kind" in r), None)
    if not c:
        raise No(f"no control clip {i}")
    if any(r["id"] == i and "result" in r for r in cs):
        raise No(f"{i} was answered already: make a new control clip")
    said = [t.strip() for t in words.split(";") if t.strip()]
    ok = [t.lower().rstrip(".") for t in said] == ["pass"]
    if not ok and not (said and all(re.match(r"no @ ?\d", t, re.I) for t in said)):   # anything looser was read wrongly in both directions
        raise No('nothing recorded. Put the critic\'s words into this form: pass, or for each fault "no @<second> <what>", split by ";"')
    ts = [float(re.match(r"no @ ?(\d+(?:\.\d+)?)", t, re.I)[1]) for t in said] if not ok else []
    hit = any(c["a"] - 0.4 <= t <= c["b"] + 0.4 for t in ts)
    res = ("right" if ok else "unplanted") if c["kind"] == "clean" else "found" if hit else "missed"
    note({"id": i, "result": res, "words": words[:300]})
    what = "nothing was planted" if c["kind"] == "clean" else f"planted: {PLANTS[c['kind']]}, {c['a']} to {c['b']} s"
    return f"{res.upper()}. {what}." + (" The critic's passes of this round are in doubt: a second, fresh critic looks at those takes before the cut." if res == "missed" else " The clip itself may have these faults: look.py zoom at each one. Really there: whoever passed the clip was too lenient, look at it again: tune.py real " + i + ". Not there: tune.py unreal " + i + ", and look at the critic's other refusals of this round before anything is made again." if res == "unplanted" else "")


def settle(i, real):
    """A fault nobody planted was looked at again: is it in the clip? The first "false alarm" was a real one that an earlier critic had passed."""
    r = {r["id"]: r["result"] for r in rows("controls.jsonl") if "result" in r}.get(i)
    if r not in ("unplanted", "false alarm"):
        raise No(f"{i} has no unplanted fault to settle")
    note({"id": i, "result": "real fault" if real else "invented"})
    return f"{i}: " + ("the critic was right" if real else "the critic saw what is not there")


def controls():
    n = list({r["id"]: r["result"] for r in rows("controls.jsonl") if "result" in r}.values())   # the last word counts
    k = n.count
    return f"control clips: {k('found')} of {k('found') + k('missed')} planted faults found; without a plant: {k('right')} passed, {k('real fault')} real faults found, {k('invented')} refused by mistake" + (f", {k('unplanted') + k('false alarm')} not looked at again yet: tune.py real|unreal <id>" if k("unplanted") + k("false alarm") else "") if n else ""


def main(a):
    if len(a) == 3 and a[0] == "verdict" and a[2] in ("pass", "fail"):
        print(verdict(a[1], a[2] == "pass"))
    elif a == ["checkers"]:
        print("\n".join(x for x in (checkers() or "no judged take was checked by look.py yet", controls()) if x))
    elif len(a) == 2 and a[0] == "control":
        print(control(a[1]))
    elif len(a) == 3 and a[0] == "answer":
        print(answer(a[1], a[2]))
    elif len(a) == 2 and a[0] in ("real", "unreal"):
        print(settle(a[1], a[0] == "real"))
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
