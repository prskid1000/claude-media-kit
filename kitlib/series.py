"""series: what holds episodes together: order, facts that later episodes must obey, open story threads, recap, teaser, and the parts every episode shares.
Usage: python -X utf8 series.py new <series> "<title>" [--again "Previously"]        projects/<series>/series.json; --again: the word before a recap, in the series' language
       python -X utf8 series.py add <series> <episode project> [--season 1] [--point "<the one thing this episode is about>"]     in story order; the same call again changes season or point
       python -X utf8 series.py fact <series> <episode> <who or what> "<which>" "<value>" [--why "<what changed it>"]      e.g. meher "scar" "left hand". A new value for the same thing needs --why
       python -X utf8 series.py facts <series> [<episode>]       what is true at the start of that episode: give it to scripty and matchy
       python -X utf8 series.py thread <series> open <episode> "<question the audience now has>" | touch <n> <episode> | close <n> <episode>
       python -X utf8 series.py arc <series> <episode> <character> "<where they stand at its end>"
       python -X utf8 series.py manner <series> ["<how camera, light, pace and colour behave in every episode, in English, 20 to 300 characters>"]     goes into every new draft of its episodes; without words: shows it
       python -X utf8 series.py board <series>                   the season on one page: points, arcs, threads
       python -X utf8 series.py check <series>                   other asset versions, state that jumps between two episodes, threads left lying, facts that contradict each other
       python -X utf8 series.py recap <series> <episode> [--seconds 24]      writes recap.json there: picked shots of older episodes for the threads this one goes on with; then film.py cut <episode> recap
       python -X utf8 series.py teaser <series> <episode> [--seconds 15]     writes teaser.json from this episode's picked shots, never one marked "spoiler": true
       python -X utf8 series.py join <series> <episode>          recap + intro + episode + end card -> out/<episode>-full-vN.mp4. series.json "intro", "outro": files
In shots/*.json: "thread": [1] the threads a shot serves, "spoiler": true.
Files: projects/<series>/: series.json; writes its episodes' project.json and cuts, out/.
Exit codes: 0 ok, 1 refused or a fault, 2 usage.
Sections: L26-82 series · L83-146 facts · L147-223 arc · L224-297 parts · L298-342 join · L343-399 command line"""
import json, re, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cutting, media   # noqa: E402
from lib import No, PROJECTS, load, locked, save, talk   # noqa: E402


# ---- series: file, order, new
def file(s):
    f = PROJECTS / s / "series.json"
    if not f.is_file():
        raise No(f"no series {s}: series.py new")
    return f


def edit(s, fn):
    with locked("series-" + s):
        d = load(file(s))
        out = fn(d)
        save(file(s), d)
    return out


def names(d):
    return [e["project"] for e in d["episodes"]]


def place(d, ep):
    if ep not in names(d):
        raise No(f"{ep} is no episode of this series: {', '.join(names(d)) or 'none yet, series.py add'}")
    return names(d).index(ep)


def new(s, title, again):
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", s) or not title.strip():
        raise No("new <name-in-lower-case> \"<title>\"")
    if (PROJECTS / s / "series.json").exists():
        raise No(f"{s} exists")
    save(PROJECTS / s / "series.json", {"title": title, "again": again or "Previously", "episodes": [], "facts": [], "threads": [], "arcs": [], "intro": None, "outro": None})


def manner(s, words=None):
    """The one way of seeing that all episodes share: film.py puts it into the text of each new draft."""
    if words is None:
        return load(file(s)).get("manner") or "no manner yet: series.py manner <series> \"<words>\""
    if not 20 <= len(w := " ".join(words.split()).rstrip(".")) <= 300 or not w.isascii():
        raise No("the manner: English, 20 to 300 characters, as the video model reads it")
    edit(s, lambda d: d.update(manner=w))
    return w


def add(s, ep, season, point):
    if not (PROJECTS / ep / "project.json").is_file():
        raise No(f"no project {ep}: studio.py new episode {ep} \"<idea>\"")
    def fn(d):
        x = next((e for e in d["episodes"] if e["project"] == ep), None)
        if not x:
            d["episodes"].append(x := {"project": ep, "season": 1, "point": ""})
        x.update({k: v for k, v in (("season", season), ("point", point)) if v is not None})
        d["episodes"].sort(key=lambda e: e["season"])   # stable: the order inside a season stays as added
        return place(d, ep) + 1
    return edit(s, fn)


# ---- facts: what later episodes obey, open threads
def truth(d, ep=None):
    """{(who, which): fact} at the start of an episode: everything the ones before it said. Without an episode: at the end of all."""
    n = place(d, ep) if ep else len(d["episodes"])
    out = {}
    for f in sorted(d["facts"], key=lambda f: place(d, f["in"])):
        if place(d, f["in"]) < n:
            out[(f["who"], f["which"])] = f
    return out


def fact(s, ep, who, which, value, why):
    def fn(d):
        n, k = place(d, ep), (who.lower().split("/")[-1], which.lower())
        if not (who.strip() and which.strip() and value.strip()):
            raise No("a fact needs who, which and a value")
        same = [f for f in d["facts"] if (f["who"], f["which"]) == k]
        if old := next((f for f in sorted(same, key=lambda f: place(d, f["in"]), reverse=True) if place(d, f["in"]) <= n), None):
            if old["value"] == value:
                return f"known since {old['in']}"
            if not why:
                raise No(f"{k[0]}, {k[1]}: '{old['value']}' since {old['in']}. If the story changes it: --why \"<what happened>\"")
        if later := next((f for f in same if place(d, f["in"]) > n and f["value"] != value and not f.get("why")), None):
            raise No(f"{k[0]}, {k[1]}: {later['in']} already says '{later['value']}'")
        d["facts"] = [f for f in d["facts"] if not (f in same and f["in"] == ep)] + [{"who": k[0], "which": k[1], "value": value, "in": ep, **({"why": why} if why else {})}]
        return "noted"
    return edit(s, fn)


def thread(s, v, a, b):
    def fn(d):
        if v == "open":
            place(d, a)
            if not b.strip():
                raise No("which question does the audience have now?")
            d["threads"].append({"n": max([0, *(t["n"] for t in d["threads"])]) + 1, "text": b, "in": [a], "closed": None})
            return f"thread {d['threads'][-1]['n']}"
        t = next((t for t in d["threads"] if str(t["n"]) == a), None)
        if not t:
            raise No(f"no thread {a}")
        if t["closed"]:
            raise No(f"thread {a} was closed in {t['closed']}")
        if place(d, b) < place(d, t["in"][0]):
            raise No(f"thread {a} opens only in {t['in'][0]}")
        if v == "close" and place(d, b) < place(d, t["in"][-1]):
            raise No(f"thread {a} still goes on in {t['in'][-1]}, after {b}")
        t["in"] = sorted({*t["in"], b}, key=lambda e: place(d, e))
        if v == "close":
            t["closed"] = b
        return f"thread {a}: {'closed in' if v == 'close' else 'goes on in'} {b}"
    if v not in ("open", "touch", "close"):
        raise No("thread open|touch|close")
    return edit(s, fn)


def arc(s, ep, who, text):
    def fn(d):
        place(d, ep)
        if not (who.strip() and text.strip()):
            raise No("who, and where do they stand?")
        d["arcs"] = [a for a in d["arcs"] if (a["in"], a["who"]) != (ep, who)] + [{"in": ep, "who": who, "text": text}]
    edit(s, fn)


# ---- arc: board, shots, checks
def board(d):
    out = [d["title"]]
    for i, e in enumerate(d["episodes"], 1):
        ep = e["project"]
        out += ["", f"{i}. {ep} (season {e['season']}): {e['point'] or 'NO POINT YET: series.py add ... --point'}"]
        out += [f"   {a['who']}: {a['text']}" for a in d["arcs"] if a["in"] == ep]
        for t in d["threads"]:
            if ep in t["in"]:
                out.append(f"   thread {t['n']} {'closes' if t['closed'] == ep else 'opens' if t['in'][0] == ep else 'goes on'}: {t['text']}")
    return "\n".join(out)


def shots(ep):
    return [load(f) for f in sorted((PROJECTS / ep / "shots").glob("*.json"))]


def check(d):
    out, eps = [], names(d)
    if not eps:
        return ["no episodes yet"]
    pins, state, seen = {}, {}, {}
    for i, ep in enumerate(eps):
        f = PROJECTS / ep / "project.json"
        if not f.is_file():
            out.append(f"{ep}: its project is gone")
            continue
        for a, v in load(f).get("assets", {}).items():
            if a in pins and pins[a][0] != v:
                out.append(f"{ep}: {a} is version {v}, {pins[a][1]} has {pins[a][0]}: the story must show why, or pin the same one")
            pins[a] = (v, ep)
        first = {}
        for s in shots(ep):   # the first word an episode says about a thing against the last word of the ones before; a change seen in this episode explains itself
            for k, v in (s.get("before") or {}).items():
                first.setdefault(k, (v, s))
            for k in s.get("after") or {}:
                first.setdefault(k, (state[k][0] if k in state else None, s))
        for k, (v, s) in first.items():
            if k in state and state[k][0] != v and k not in str((s.get("before") or {}).get("handover", "")).lower():
                out.append(f"{state[k][1]} -> {ep} {s['id']}: {k} was '{state[k][0]}', now '{v}': name it in \"handover\" when the story explains it")
        for s in shots(ep):
            for k, v in (s.get("after") or {}).items():
                state[k] = (v, f"{ep} {s['id']}")
            if gone := [n for n in s.get("thread", []) if n not in [t["n"] for t in d["threads"]]]:
                out.append(f"{ep} {s['id']}: no thread {gone[0]}")
    for t in d["threads"]:
        gap = len(eps) - 1 - place(d, t["in"][-1])
        if not t["closed"] and gap >= 3:
            out.append(f"thread {t['n']} '{t['text']}': nothing since {t['in'][-1]}, {gap} episodes ago: go on with it or close it")
        for a, b in zip(t["in"], t["in"][1:]):
            if place(d, b) - place(d, a) > 3:
                out.append(f"thread {t['n']} '{t['text']}': silent from {a} to {b}: recall it for the audience in {b}")
    for f in d["facts"]:
        k = (f["who"], f["which"])
        if k in seen and seen[k]["value"] != f["value"] and not f.get("why") and place(d, f["in"]) >= place(d, seen[k]["in"]):
            out.append(f"{f['who']}, {f['which']}: '{seen[k]['value']}' in {seen[k]['in']}, '{f['value']}' in {f['in']} without a reason")
        seen[k] = f
    return out


def picked(ep):
    """The shots of an episode that have a finished take, with the best two to three seconds: around the line, else the middle."""
    out = []
    for s in shots(ep):
        f = PROJECTS / ep / str(s.get("take"))
        if s.get("take") and f.is_file():
            a, b = s.get("from", 0.0), s.get("from", 0.0) + s["seconds"]
            if (l := (talk(s) or [None])[0]) and (r := PROJECTS / ep / l.get("file", "-")).is_file():
                a = max(a, l.get("at", 0.6) - 0.3)
                b = min(b, l.get("at", 0.6) + media.probe(r)["seconds"] + 0.4)
            else:
                m = (a + b) / 2
                a, b = max(a, m - 1.25), min(b, m + 1.25)
            out.append((s, f, round(a, 3), round(min(b, media.probe(f)["seconds"]), 3)))
    return out


# ---- parts: recap, teaser, whole season
def write(ep, name, clips, titles, **k):
    f = PROJECTS / ep / f"{name}.json"
    if f.exists():
        raise No(f"{f.name} exists: change it by hand, or give it another name first")
    import film
    e = {"size": film.size(ep, True), "clips": clips, "sounds": [], "titles": titles, "captions": "none", **k}
    save(f, e)
    return f, cutting.starts(e)[1]


def recap(s, ep, seconds):
    d = load(file(s))
    n = place(d, ep)
    if not n:
        raise No(f"{ep} is the first episode")
    want = {t["n"] for t in d["threads"] if ep in t["in"] and t["in"][0] != ep} or {t["n"] for t in d["threads"] if not t["closed"] and place(d, t["in"][0]) < n}
    if not want:
        raise No("no thread goes on in this episode: series.py thread touch, and \"thread\": [n] in the shots")
    have = [(ep_, x) for ep_ in names(d)[:n] for x in picked(ep_) if want & set(x[0].get("thread", []))]
    if not have:
        raise No(f"no finished shot of an older episode has \"thread\" {sorted(want)}")
    if lost := want - {t for _, x in have for t in x[0].get("thread", [])}:
        print(f"no shot for thread {', '.join(map(str, sorted(lost)))}: say it in a spoken line")
    room, out, least = seconds - 1.5, [], min(x[3] - x[2] for _, x in have)
    while have and room > 0.8:   # one shot for each thread first, the newest; then more
        served = {t for _, x in out for t in x[0].get("thread", [])}
        i = max(range(len(have)), key=lambda i: (len((want - served) & set(have[i][1][0]["thread"])), i))
        e, x = have.pop(i)
        if x[3] - x[2] <= room:
            out.append((e, x))
            room -= x[3] - x[2]
    if not out:
        raise No(f"no picked shot is short enough for {seconds:g} s: the shortest is {least:.1f} s, and 1.5 s are the title")
    order = names(d)
    out.sort(key=lambda y: (order.index(y[0]), y[1][0]["id"]))
    clips = [{"card": "#000000", "seconds": 1.5}, *({"shot": f"{e} {x[0]['id']}", "file": x[1].resolve().as_posix(), "from": x[2], "to": x[3], "db": 0, "center": 0.5} for e, x in out)]
    return write(ep, "recap", clips, [{"kind": "title", "text": d["again"], "at": 0, "to": 1.5, "scale": 0.7}], close=0.4)


def teaser(s, ep, seconds):
    d = load(file(s))
    place(d, ep)
    have = [x for x in picked(ep) if not x[0].get("spoiler")]
    if len(have) < 2:
        raise No(f"{ep}: at least two finished shots without \"spoiler\"")
    ends = {t["n"] for t in d["threads"] if t["closed"] == ep}
    have = [x for x in have if not ends & set(x[0].get("thread", []))]   # the shot that answers a question is no teaser
    clips, room = [], seconds - 2
    for x in have:
        sec = min(x[3] - x[2], 2.5 if not talk(x[0]) else 9)
        if sec <= room:
            clips.append({"shot": x[0]["id"], "file": x[0]["take"], "from": x[2], "to": round(x[2] + sec, 3), "db": 0, "center": 0.5})
            room -= sec
    if not clips:
        raise No("every shot gives something away or is too long")
    t = sum(c["to"] - c["from"] for c in clips)
    return write(ep, "teaser", [*clips, {"card": "#000000", "seconds": 2}], [{"kind": "title", "text": d["title"], "at": round(t + 0.1, 2), "to": round(t + 2, 2)}], close=0.4)


def newest(ep, tag):
    fs = sorted((PROJECTS / ep / "out").glob(f"{tag}-v*.mp4"), key=lambda f: int(m[1]) if (m := re.search(r"-v(\d+)\.mp4$", f.name)) else 0)
    fs = [f for f in fs if re.fullmatch(re.escape(tag) + r"-v\d+\.mp4", f.name)]
    return fs[-1] if fs else None


def whole(f):
    """The seconds of a finished part in whole pictures of 24, whatever its own rate is."""
    v = media.probe(f)
    if not v["video"]:
        raise No(f"{f.name} has no picture: an intro or end card is a clip")
    return int(min(float(v["video"].get("duration") or 1e9), v["seconds"]) * cutting.R + 0.01) / cutting.R


# ---- join: the finished season
def judged(f):
    """What the check found when this part was cut: joined parts are not judged again."""
    x = f.with_name(f.name + ".cut.json")
    x = load(x) if x.is_file() else {}
    return x["found"] if x.get("bytes") == f.stat().st_size else None


def black(f):
    """Dark all over. Only said, not refused: a small line of end credits on black looks the same from far."""
    import subprocess
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-vf", "format=gray,scale=320:-2:flags=area,select='not(mod(n,6))'", "-fps_mode", "passthrough", "-f", "rawvideo", "-"], capture_output=True).stdout
    return bool(r) and max(r) < 30


def join(s, ep):
    d = load(file(s))
    place(d, ep)
    main_ = newest(ep, ep)
    if not main_:
        raise No(f"{ep} has no finished cut: film.py cut {ep}")
    extra = [PROJECTS / s / d[k] if d.get(k) else None for k in ("intro", "outro")]
    if gone := [str(f) for f in extra if f and not f.is_file()]:
        raise No(f"series.json: no file {gone[0]}")
    parts = [f for f in (newest(ep, f"{ep}-recap"), extra[0], main_, extra[1]) if f]
    if len(parts) < 2:
        raise No("only the episode itself: no recap, intro or outro yet")
    notes = []
    for f in parts:
        was = judged(f)
        if was and (hard := [t for lvl, t in was if lvl == "HARD"]):
            raise No(f"{f.name} has a fault from its own check: {hard[0]}. Repair and cut it first")
        whole(f)   # refuses what has no picture
        if black(f):
            notes.append(f"{f.name} looks black from start to end: open it")
        if was is None:
            notes.append(f"{f.name}: nobody checked it, look at it")
    v = media.probe(main_)["video"]
    e = {"size": f"{v['width']}x{v['height']}", "clips": [{"file": f.resolve().as_posix(), "from": 0, "to": round(whole(f), 4), "fit": "black"} for f in parts], "captions": "none", "joined": True}
    save(PROJECTS / ep / "full.json", e)   # made new every time from its parts
    import film
    out, t = film.cut(ep, "full")
    return out, "".join(x + "\n" for x in notes) + t, parts


# ---- command line: verbs
def main(a):
    keys = ("--season", "--point", "--why", "--seconds", "--again")
    val = lambda k: a[a.index(k) + 1] if k in a[:-1] else None
    r = [x for i, x in enumerate(a) if x not in keys and (not i or a[i - 1] not in keys)]
    v, n = r[0] if r else "", len(r)
    try:
        season = int(val("--season")) if val("--season") else None
        seconds = float(val("--seconds") or (15 if v == "teaser" else 24))
    except ValueError:
        raise No("--season and --seconds are numbers")
    if not 4 <= seconds <= 180:
        raise No("--seconds from 4 to 180")
    if v == "new" and n == 3:
        new(r[1], r[2], val("--again"))
        print(PROJECTS / r[1] / "series.json")
    elif v == "add" and n == 3:
        print(f"episode {add(r[1], r[2], season, val('--point'))}")
    elif v == "fact" and n == 6:
        print(fact(*r[1:], val("--why")))
    elif v == "facts" and n in (2, 3):
        t = truth(load(file(r[1])), r[2] if n == 3 else None)
        print(*(f"{f['who']}, {f['which']}: {f['value']}  (since {f['in']}{', ' + f['why'] if f.get('why') else ''})" for _, f in sorted(t.items())), sep="\n") if t else print("no facts before it")
    elif v == "thread" and n == 5:
        print(thread(*r[1:]))
    elif v == "arc" and n == 5:
        arc(*r[1:])
        print("noted")
    elif v == "manner" and n in (2, 3):
        print(manner(*r[1:]))
    elif v == "board" and n == 2:
        print(board(load(file(r[1]))))
    elif v == "check" and n == 2:
        bad = check(load(file(r[1])))
        print("\n".join(bad) or "the episodes agree")
        return 1 if bad else 0
    elif v in ("recap", "teaser") and n == 3:
        f, sec = (recap if v == "recap" else teaser)(r[1], r[2], seconds)
        print(f"{f}: {sec:.1f} s. Look at each clip, add music, then film.py cut {r[2]} {v}. Does every shot show what really happened, and nothing the audience should not know yet?")
    elif v == "join" and n == 3:
        out, t, parts = join(r[1], r[2])
        print(out, "parts: " + ", ".join(f.name for f in parts), t, sep="\n")
        return 1 if "HARD" in t else 0
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    try:
        import owner
        sys.exit(main(owner.enter("series.py", sys.argv[1:])))
    except (No, media.EngineError) as e:
        import learn
        learn.refused(e)
        sys.exit(1)
