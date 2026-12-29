"""tune: settings and time limits learned from this PC's own jobs. A setting wins on results first, speed second.
Usage: python -X utf8 tune.py verdict <job id>|last pass|fail    the judge's answer for one job
       python -X utf8 tune.py checkers                          how often look.py agreed with picky on real takes
       python -X utf8 tune.py control <good clip>               a copy with a neutral name; most copies hide one planted fault. Picky judges it like any take
       python -X utf8 tune.py answer <id> pass|"no @<second> <what>; ..."    picky's words for it: only now you learn what was planted
       python -X utf8 tune.py real <id> | unreal <id>           nothing was planted, yet picky named a fault: somebody zoomed in, and it is there or not
       python -X utf8 tune.py best <tag>                         what each setting gave, the winner first
       python -X utf8 tune.py bench [show]                       before and after an update, a patch or a new setting: the same few jobs with the same seeds; show = the last two runs side by side: time, memory, likeness of the results
       python -X utf8 tune.py miss <clip> <second> "<what>"      a fault the owner or picky saw and look.py did not: its 3 seconds are kept as a test
       python -X utf8 tune.py misses                             look.py on all of them: what it finds by now, what it still misses
In code: best(tag) -> settings or {}; limit(tag, size) -> seconds after which a job hangs.
A setting needs 5 judged jobs before it can win.
Files: .state/: verdicts.jsonl, controls.jsonl, misses/; reads jobs.jsonl, setup/bench.json; results of a bench in .runtime/work/kit/bench/.
Exit codes: 0 ok, 1 refused, 2 usage.
Sections: L198-258 bench · L259-296 command line"""
import json, os, random, re, secrets, statistics, subprocess, sys, time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import conf   # noqa: E402
from lib import No, ROOT, broken, lines, load, locked, WORK   # noqa: E402

STATE = Path(os.environ.get("MEDIA_STATE", ROOT / ".claude" / ".state"))
ENOUGH = 5


def rows(name):
    return lines(STATE / name)


def verdicts():
    return {r["job"]: r["pass"] for r in rows("verdicts.jsonl")}   # the last answer counts


def verdict(job, ok, by="", why=""):
    js = [r for r in rows("jobs.jsonl") if r.get("id")]
    j = js[-1] if job == "last" and js else next((r for r in js if r["id"] == job), None)
    if not j:
        raise No(f"no job {job}")
    with locked("verdicts"), (STATE / "verdicts.jsonl").open("a", encoding="utf-8") as h:
        h.write(broken(STATE / "verdicts.jsonl") + json.dumps({"job": j["id"], "pass": ok, "at": time.strftime("%Y-%m-%dT%H:%M:%S"), **({"by": by} if by else {}), **({"why": why[:600]} if why else {})}, ensure_ascii=False) + "\n")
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


def judged(made, ok, by="", why=""):
    """The answer for the job that made this file, if one did."""
    j = next((r for r in reversed(rows("jobs.jsonl")) if any(Path(m) == Path(made).resolve() for m in r.get("made") or [])), None)
    return verdict(j["id"], ok, by, why) if j else None


def refusal(made):
    """The last no with a reason about this file. Only the owner takes one back; a plain "pass" does not."""
    j = next((r for r in reversed(rows("jobs.jsonl")) if any(Path(m) == Path(made).resolve() for m in r.get("made") or [])), None)
    v = [r for r in rows("verdicts.jsonl") if j and r["job"] == j["id"] and (not r["pass"] and r.get("why") or r["pass"] and str(r.get("by")).startswith("owner"))][-1:]
    return v[0] if v and not v[0]["pass"] else None


def limit(tag, size=""):
    import learn
    return learn.limit(tag, size)


def checkers():
    """The machine check against picky's answers: what it misses is what people must look for."""
    v, n = verdicts(), {}
    for r in rows("jobs.jsonl"):
        for m in r.get("made") or [] if r.get("id") in v else []:
            f = Path(m + ".look.json")
            if f.is_file():
                k = "fault seen" if load(f)["found"] else "nothing seen"
                n.setdefault((v[r["id"]], k), []).append(Path(m).name)
    return "\n".join(f"picky {'passed' if ok else 'rejected'}, look.py {k}: {len(x)} ({', '.join(x[-4:])})" for (ok, k), x in sorted(n.items()))


PLANTS = {"double": "a part of the picture is there twice", "smear": "a part of the picture is smeared", "mirror": "left and right are swapped", "colour": "the colours change"}


def note(r):
    STATE.mkdir(parents=True, exist_ok=True)
    with locked("controls"), (STATE / "controls.jsonl").open("a", encoding="utf-8") as h:
        h.write(broken(STATE / "controls.jsonl") + json.dumps(r) + "\n")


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
    o = WORK / "kit" / "blind-takes" / f"take-{i}.mp4"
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
        raise No('nothing recorded. Put picky\'s words into this form: pass, or for each fault "no @<second> <what>", split by ";"')
    ts = [float(re.match(r"no @ ?(\d+(?:\.\d+)?)", t, re.I)[1]) for t in said] if not ok else []
    hit = any(c["a"] - 0.4 <= t <= c["b"] + 0.4 for t in ts)
    res = ("right" if ok else "unplanted") if c["kind"] == "clean" else "found" if hit else "missed"
    note({"id": i, "result": res, "words": words[:300]})
    what = "nothing was planted" if c["kind"] == "clean" else f"planted: {PLANTS[c['kind']]}, {c['a']} to {c['b']} s"
    return f"{res.upper()}. {what}." + (" Picky's passes of this round are in doubt: a second, fresh picky looks at those takes before the cut." if res == "missed" else " The clip itself may have these faults: look.py zoom at each one. Really there: whoever passed the clip was too lenient, look at it again: tune.py real " + i + ". Not there: tune.py unreal " + i + ", and look at picky's other refusals of this round before anything is made again." if res == "unplanted" else "")


def settle(i, real):
    """A fault nobody planted was looked at again: is it in the clip? The first "false alarm" was a real one that an earlier picky had passed."""
    r = {r["id"]: r["result"] for r in rows("controls.jsonl") if "result" in r}.get(i)
    if r not in ("unplanted", "false alarm"):
        raise No(f"{i} has no unplanted fault to settle")
    note({"id": i, "result": "real fault" if real else "invented"})
    return f"{i}: " + ("picky was right" if real else "picky saw what is not there")


def controls():
    n = list({r["id"]: r["result"] for r in rows("controls.jsonl") if "result" in r}.values())   # the last word counts
    k = n.count
    return f"control clips: {k('found')} of {k('found') + k('missed')} planted faults found; without a plant: {k('right')} passed, {k('real fault')} real faults found, {k('invented')} refused by mistake" + (f", {k('unplanted') + k('false alarm')} not looked at again yet: tune.py real|unreal <id>" if k("unplanted") + k("false alarm") else "") if n else ""


# ---- bench: the same jobs before and after; misses: faults a check must learn to see
def bench():
    import render
    d = WORK / "kit" / "bench" / time.strftime("%Y%m%d-%H%M%S")
    d.mkdir(parents=True)
    return d, [render.add(["media.py", *j["do"], "--out", str(d / j["name"]), "--wait", "1800"]) for j in fixed()]


def fixed():
    return json.loads((Path(__file__).resolve().parents[1] / "setup" / "bench.json").read_text("utf-8"))


def like(a, b):
    """SSIM of two pictures or clips: 1 = the same. None for sounds."""
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostdin", "-i", str(a), "-i", str(b), "-lavfi", "[0:v][1:v]ssim", "-f", "null", "-"], capture_output=True, text=True, encoding="utf-8", errors="replace").stderr
    m = re.search(r"All:([\d.]+)", r)
    return float(m[1]) if m else None


def benches():
    ds = sorted(d for d in (WORK / "kit" / "bench").glob("*-*") if d.is_dir())[-2:]
    if not ds:
        return "no bench yet: tune.py bench"
    done = {str(Path(m)).lower(): r for r in rows("jobs.jsonl") for m in r.get("made") or []}
    out = ["bench of " + " and ".join(d.name for d in ds)]
    for j in fixed():
        fs = [next((f for f in d.glob(j["name"] + ".*") if f.suffix in (".png", ".mp4", ".flac")), None) for d in ds]
        rs = [done.get(str(f).lower()) if f else None for f in fs]
        t = " -> ".join(f"{r['seconds']:.0f} s, {r.get('peak_mb', 0) / 1000:.1f} GB" if r else "not finished" for r in rs)
        if len(rs) == 2 and all(rs):
            t += f", {(rs[1]['seconds'] / max(0.1, rs[0]['seconds']) - 1):+.0%} time"
            if (s := like(*fs)) is not None:
                t += f", likeness {s:.3f}" + (" LOOK at both: the same seed gives another result" if s < 0.95 else "")
        out.append(f"{j['name']}: {t}")
    return "\n".join(out)


def miss(clip, at, what):
    d, f = STATE / "misses", Path(clip)
    if not f.is_file() or len(what.split()) < 2 or not re.fullmatch(r"\d+(\.\d+)?", at):
        raise No('miss <clip> <second> "<what is wrong, two words or more>"')
    d.mkdir(parents=True, exist_ok=True)
    with locked("misses"):
        n, a = max([0, *(int(x.stem) for x in d.glob("*.json"))]) + 1, max(0.0, float(at) - 1.5)
        r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{a:.2f}", "-t", "3", "-i", str(f), "-c:v", "libx264", "-crf", "12", "-c:a", "aac", "-map_metadata", "-1", str(d / f"{n:03d}.mp4")], capture_output=True, text=True)
        if r.returncode:
            raise No(f"not kept: {r.stderr.strip()[-200:]}")
        (d / f"{n:03d}.json").write_text(json.dumps({"what": what, "at": round(float(at) - a, 2), "from": f.name, "on": time.strftime("%Y-%m-%d")}, ensure_ascii=False), "utf-8")
    return n


def misses():
    out, look = [], Path(__file__).with_name("look.py")
    for f in sorted((STATE / "misses").glob("*.json")):
        x = json.loads(f.read_text("utf-8"))
        r = subprocess.run([sys.executable, "-X", "utf8", str(look), "check", str(f.with_suffix(".mp4"))], capture_output=True, text=True, encoding="utf-8")
        said = [l.strip() for l in r.stdout.splitlines() if l.strip().startswith(("HARD", "FLAG"))]
        out.append(f"{f.stem} {x['what']} ({x['at']:.1f} s): " + ("look.py says " + " | ".join(said)[:200] + ". Is it the same fault?" if said else "STILL MISSED, only an eye or ear finds it"))
    return out


# ---- command line: verbs
def main(a):
    if len(a) == 3 and a[0] == "verdict" and a[2] in ("pass", "fail"):
        print(verdict(a[1], a[2] == "pass"))
    elif a == ["bench"]:
        d, js = bench()
        print(f"jobs {', '.join(map(str, js))} -> {d}. render.py start, and afterwards tune.py bench show")
    elif a == ["bench", "show"]:
        print(benches())
    elif len(a) == 4 and a[0] == "miss":
        print(f"kept as miss {miss(*a[1:]):03d}: tune.py misses after every change of look.py")
    elif a == ["misses"]:
        print("\n".join(misses()) or "no miss on record")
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
