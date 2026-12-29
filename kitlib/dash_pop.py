"""dash_pop: what opens over a cell, a bar or a small picture of the dashboard: figures, shares, what to look at, the files behind it.
Usage: python -X utf8 dash_pop.py hour [p=<production>]     prints one; dash.py serves them as /part/pop?w=<what>&...
In code: part(query, lock) -> HTML or None. What: hour shot pace why first job agent role model lesson use file thing mem.
Every figure comes from dash_data. Files: reads what dash_data and keep.py read, writes nothing. Exit codes: 0 ok, 2 usage.
Sections: L20-44 panel · L45-138 work · L139-196 queue and crew · L197-268 things"""
import contextlib, re, statistics, sys, time
from collections import Counter
from pathlib import Path
from urllib.parse import quote

sys.path.insert(0, str(Path(__file__).resolve().parent))
import dash_data as D, dash_view as V   # noqa: E402
from lib import who as called   # noqa: E402

e, dur, many = V.e, V.dur, V.many
short = lambda f: f.rsplit("/", 1)[-1]
one = lambda t: V.OPS.get(t, t)


# ---- panel: one form for all
def panel(title, sub="", figs=(), parts=(), head=("", ""), look=(), pics=(), end=("", ()), text=""):
    """figs [(figure, name)], parts [(name, amount, shown, class or "", more)], look [(state, words)], pics [(file, state, words)], end (title, [(words, figure)])."""
    parts = [p for p in parts if p[1] > 0]
    total = sum(p[1] for p in parts) or 1
    shade = lambda i, c: c or f"p{min(i, 6)}"
    bar = "<div class=stk>" + "".join(f"<i class='{shade(i, p[3])}' style='flex:{p[1] / total:.4f}'></i>" for i, p in enumerate(parts)) + "</div>" if len(parts) > 1 else ""
    more = any(len(p) > 4 and p[4] for p in parts)
    rows = (f"<table><thead><tr><th>{e(head[0])}</th>{f'<th class=n>{e(head[2])}</th>' if more else ''}<th class=n>{e(head[1])}</th><th class=n>Share</th></tr></thead><tbody>"
            + "".join(f"<tr><td><i class='dot {shade(i, p[3])}'></i>{e(p[0])}</td>{f'<td class=n>{e(p[4])}</td>' if more else ''}<td class=n>{e(p[2])}</td><td class=n>{100 * p[1] / total:.0f}%</td></tr>" for i, p in enumerate(parts)) + "</tbody></table>") if parts else ""
    pic = lambda f, st, w: f"<button type=button class=pt data-f='{e(f)}'><img src='/thumb/{quote(f)}' alt=''><span><b><i class='sg s-{st}'>{V.SIGN[st]}</i> {e(short(f))}</b>{f'<small>{e(w if len(w) < 190 else w[:180] + " …")}</small>' if w else ''}</span></button>"
    return (f"<div class=ph><b>{e(title)}</b><small>{e(sub)}</small></div>" + (f"<div class=pf>{''.join(f'<span><b>{e(a)}</b><small>{e(b)}</small></span>' for a, b in figs)}</div>" if figs else "") + bar + rows
            + (f"<h4>Look here</h4><ul>{''.join(f'<li><i class={chr(34)}sg s-{s}{chr(34)}>{V.SIGN[s]}</i><span>{e(t)}</span></li>' for s, t in look)}</ul>" if look else "")
            + (f"<div class='pp{' few' if any(p[2] for p in pics) else ''}' data-list>{''.join(pic(*p) for p in pics)}</div>" if pics else "")
            + (f"<h4>{e(end[0])}</h4><table><tbody>{''.join(f'<tr><td>{e(a)}</td><td class=n>{e(b)}</td></tr>' for a, b in end[1])}</tbody></table>" if end[1] else "") + (f"<p class=pq>{e(text)}</p>" if text else ""))


when = lambda x, d: float(x) if re.fullmatch(r"\d{1,12}", x or "") else d   # what comes in an address is checked
kinds = lambda js, sec: [(D.KINDS[k], s, dur(s), f"k-{k}", many(sum(j["kind"] == k for j in js), "job")) for k in D.KINDS if (s := sum(sec(j) for j in js if j["kind"] == k))]
state = lambda f: D.judged(f, D.chosen(f.split("/")[1]) if f.startswith("projects/") else ())
shown = lambda fs: [(f, *state(f)) for f in fs if (D.ROOT / f).is_file()]
name = lambda j: short(j["files"][0]) if j["files"] else one(j["tag"])
model = lambda j: str((j["raw"].get("settings") or {}).get("model") or "") if isinstance(j["raw"].get("settings"), dict) else ""


# ---- work: an hour, a shot, a kind of work, a refusal
def hour(q, js=None, title=""):
    """A span of time, of one production, one kind of work or all."""
    a, b = when(q.get("a"), D.NOW() - D.HOUR), min(when(q.get("b"), D.NOW()), D.NOW())
    p, k = q.get("p", ""), q.get("k", "")
    every = D.log() if js is None else js
    here = [j for j in every if j["t"] > a and j["t"] - j["s"] < b and p in ("", j["project"]) and k in ("", j["kind"])]
    done = [j for j in here if a <= j["t"] < b]
    v = D.verdicts()
    good, no, bad = [j for j in done if v.get(j["id"])], [j for j in done if v.get(j["id"]) is False], [j for j in done if not j["ok"]]
    busy = sum(D.spread(D.union(D.spans(here)), [a, b]))
    made = [f for j in reversed(done) if j["ok"] and j["kind"] != "finish" for f in j["files"][:1]]
    film = sum(D.film_seconds(j) or 0 for j in done if j["ok"] and j["kind"] == "clip")
    look = []
    if no:
        look.append(("refused", f"{dur(sum(j['s'] for j in no))} went into {many(len(no), 'refused take')}"))
    look += [("refused", f"{n} times failed: {t}" if n > 1 else f"Failed: {t}") for t, n in Counter((j["error"] or "no reason recorded")[:120] for j in bad).most_common(2)]
    ms = [m for j in here if (m := model(j))]
    if (n := sum(x != y for x, y in zip(ms, ms[1:]))) > 1:
        look.append(("old", f"The main model changed {n} times; each change loads it anew"))
    if not (p or k or js) and (s := sum(D.spread(D.idle(), [a, b]))) > 60:
        look.append(("old", f"For {dur(s)} jobs waited and none ran"))
    if (n := sum(v.get(j["id"]) is None for j in done if j["ok"] and j["kind"] in ("clip", "picture"))) and len(done) > 1:
        look.append(("open", f"{many(n, 'result')} nobody judged yet"))
    span = V.clock(a) + " to " + ("now" if D.NOW() - b < 5 else time.strftime("%H:%M", time.localtime(b)) if b - a < D.DAY else V.clock(b))
    figs = [(dur(busy), f"worked, of {dur(b - a)}"), (len(done), "jobs ended"), (f"{len(good)} / {len(no)}", "good / refused")] + ([(f"{film:.0f} s", "of film made")] if film else [(len(made), "results")])
    return panel(title or p or D.KINDS.get(k, "") or "All work", span, figs, kinds(here, lambda j: D.spread([(j["t"] - j["s"], j["t"])], [a, b])[0]), ("Work", "Time", "Jobs"), look, [(f, state(f)[0], "") for f in made[:8] if (D.ROOT / f).is_file()],
                 ("Longest jobs", [(f"{name(j)} · {one(j['tag'])}", dur(j["s"])) for j in sorted(done, key=lambda j: -j["s"])[:3]]) if len(done) > 3 else ("", ()))


def shot(q):
    n, i = q.get("p", ""), q.get("i", "")
    d = D.projects().get(n)
    r = next((r for _, rs in D.board(d)[0] for r in rs if r["id"] == i), None) if d else None
    t = next((t for t in D.shelf(n) if t["id"] == i and t["what"] in ("shot", "panel")), None) if d else None
    if not r:   # a take of a shot that is not in the list any more
        return thing({"t": "/".join([n, *D.key_of(t)])}) if t else None
    js = [j for j in D.log() if j["project"] == n and j["files"] and (j["files"][0] in t["files"] if t else D.story.item_of(j["files"][0].split("/", 2)[-1]) == i)]
    v, c = D.verdicts(), r["cells"]
    fs = [f.split("/", 2)[2] for f in (t["files"] if t else ()) if t["kinds"].get(f) != "finish"]
    no = [j for j in js if v.get(j["id"]) is False]
    look = ([("run" if any(x[0] == "run" for x in c.values()) else "wait" if any(x[0] == "wait" for x in c.values()) else "open", "Next: " + r["next"])] if r["next"] else []) + [(x[0], x[2]) for x in c.values() if x[0] in ("old", "run", "wait")]
    if no:
        look.append(("refused", f"{dur(sum(j['s'] for j in no))} went into {many(len(no), 'refused take')}"))
    s = next((s for s in D.shots(n) if s["id"] == i), {})
    return panel(f"{n} {i}", str(s.get("title") or s.get("what") or "")[:90], [(r["jobs"], "try" if r["jobs"] == 1 else "tries"), (dur(sum(j["s"] for j in js)), "graphics card"), (len(fs), "versions kept"), (f"{sum(v.get(j['id']) is True for j in js)} / {len(no)}", "good / refused")],
                 kinds(js, lambda j: j["s"]), ("Work", "Time", "Jobs"), look, shown([f"projects/{n}/{f}" for f in fs[:6]]), text=t["text"][:300] if t else "")


def pace(q):
    t, c, by = q.get("t", ""), q.get("c", ""), "day" if called(q.get("by")) == "day" else "size"
    js = D.by_col(by, True)[0].get(t, {}).get(c)
    if not js:
        return None
    ok = [j for j in js if j["ok"]]
    each = "for 1 s of film" if t.startswith("video.") and any(map(D.film_seconds, js)) else "each"
    xs = sorted(map(D.pace, ok))
    sets = Counter(", ".join(f"{k} {v}" for k, v in (j["raw"].get("settings") or {}).items() if k in ("model", "steps", "sampler")) or "not recorded" for j in js if isinstance(j["raw"].get("settings") or {}, dict))
    days = D.by_col("day", True)
    mid = [(d, statistics.median(z)) for d in days[1] if (z := [D.pace(j) for j in days[0].get(t, {}).get(d, []) if j["ok"] and (by == "day" or j in js)])]
    look = [("refused", f"{n} failed: {x}") for x, n in Counter((j["error"] or "no reason recorded")[:120] for j in js if not j["ok"]).most_common(2)]
    if len(xs) > 9 and D.learn.quantile(xs, .9) > 2.5 * statistics.median(xs):
        look.append(("old", "One in ten takes much longer than usual"))
    if len(mid) > 1 and mid[-1][1] > 1.3 * mid[-2][1]:
        look.append(("old", f"Slower than on {mid[-2][0]}: {dur(mid[-1][1])} instead of {dur(mid[-2][1])}"))
    return panel(one(t), f"{c}, {each}", [(dur(statistics.median(xs)) if xs else "–", "usual"), (dur(xs[-1]) if xs else "–", "slowest"), (f"{max(j['mb'] for j in js) / 1024:.1f} GB", "most memory"), (len(js), "jobs")],
                 [(k, n, str(n), "") for k, n in sets.most_common(6)], ("Settings in use", "Jobs"), look, [(j["files"][0], state(j["files"][0])[0], "") for j in ok[::-1] if j["files"] and (D.ROOT / j["files"][0]).is_file()][:4],
                 ("Usual time by day", [(d, dur(x)) for d, x in mid]) if len(mid) > 1 else ("Slowest jobs", [(name(j), dur(j["s"])) for j in sorted(ok, key=lambda j: -j["s"])[:3]]))


def why(q):
    """The pictures and picky's words behind a reason; p "?" = the place is not sure, p "" = all."""
    w, p, mk = q.get("r", ""), q.get("p", ""), D.makers()
    xs = [(t, n, a or b, f) for t, n, qa, f in D.refused() for b, a in qa if D.why_of(b, a) == w and (not p or (f.split("/")[1] if f else "?") == p)][::-1]
    if not xs:
        return None
    fs = dict.fromkeys(f for *_, f in xs if f)
    where = Counter(f.split("/")[1] if f else "place not sure" for *_, f in xs)
    seen = [x for x in {f: (f, "refused", a) for _, _, a, f in reversed(xs) if f}.values() if (D.ROOT / x[0]).is_file()][::-1]
    return panel(w, {"": "all productions", "?": "place not sure"}.get(p, p), [(len(xs), "refusals"), (dur(sum(mk[f]["s"] for f in fs if f in mk)), "work lost"), (V.ago(xs[0][0]) and V.clock(xs[0][0]), "the newest")], [(k, n, str(n), "") for k, n in where.most_common(7)] if not p else (), ("Production", "Refusals"), (),
                 seen[:6], ("", ()) if seen else ("Answers", [(f"{n}: {a}"[:160], "") for _, n, a, _ in xs[:6]]))


def first(q):
    p, k = q.get("p", ""), q.get("k", "")
    g = D.tried().get((p, k))
    if not g:
        return None
    ok, n, op = D.share(list(g.values()))
    worst = [x for x in sorted(g.items(), key=lambda x: -x[1][2]) if x[1][2] > 1]
    return panel(p, {"image": "Pictures", "video": "Clips", "voice": "Voices", "sfx": "Sounds", "song": "Songs"}.get(k, k), [(V.percent(ok - op, n - op), "right at the first try"), (n, "shots, lines, panels"), (sum(x[2] for x in g.values()), "jobs")],
                 [("Right at the first try", ok - op, str(ok - op), "s-good"), ("Needed more tries, or refused", n - ok, str(n - ok), "s-refused"), ("Made once, not judged", op, str(op), "k-finish")], ("", "Number"), (), (), ("Most tries", [(f"{s} {st}".strip(), str(x[2])) for (s, st), x in worst[:7]]))


# ---- queue and crew: a job, an agent, a role, a lesson
def job(q):
    js = D.queue()
    j = next((x for x in js if str(x["id"]) == q.get("i")), None)
    if not j:
        return None
    s, n, like = D.usual(j, js)
    lim = D.limit(j, js)
    t = D.num(j.get("seconds"))
    figs = {"done": [(dur(t), "it took")], "failed": [(dur(t), "until it failed")], "running": [(dur(D.NOW() - D.num(j.get("started"), D.NOW())), "so far")]}.get(j["state"], [])
    out = next((f for f in D.makers() if D.target(j) and f.rsplit(".", 1)[0].lower() == D.target(j).lower()), "") if j["state"] == "done" else ""
    f, what = (out, "") if out else D.picture(j)
    look = ([("refused", str(j.get("why") or "It failed without a reason")[:220])] if j["state"] == "failed" else []) + ([("old", "Why again: " + str(j["cause"]))] if j.get("cause") else []) + ([] if s else [("open", "Nothing like it is in the record: its length is a guess")])
    return panel(f"{j['project'] or 'no production'} {j['shot']}", f"{D.words_of(j)}, job {j['id']}, {dict(waiting='waits', running='runs now').get(j['state'], j['state'])}", figs + ([(dur(s), "usual")] if s else []) + ([(dur(lim), "cut off after")] if lim else []) + [(v, o[2:]) for o, v in zip(D.OPTS, D.shape(j)[1]) if v][:3],
                 look=look, pics=[(f, state(f)[0], what)] if f else (), end=("Reckoned from", [(f"{many(n, 'done job')}, {like}", "")]) if s else ("", ()), text=D.text_of(j)[:420])


def agent(q):
    """What filled an agent's context, by keep.py spend. Reads its whole log, so without the lock."""
    import keep, studio   # late: only here
    role, task = q.get("r", ""), q.get("t", "")
    def work():
        s = D.sure(keep.spend, f"{role} {task}", 24)
        h = Counter()
        for f in studio.agents(None, 24):
            m = D.kept(str(f.with_name(f.stem + ".meta.json"))) or {}
            if m.get("description") == task and str(f) in D.BOOK:
                h.update({k: c[2] for k, c in D.BOOK[str(f)]["hours"].items()})
        return s or "", h
    s, h = D.once(("agent", role, task), int(time.time() // 60), work)
    x = next((r for r in D.LIVE.get("agents") or [] if r[:2] == (role, task) or list(r[:2]) == [role, task]), None)
    if not s and not x:
        return None
    m = re.match(r"(\d+) agents: start (\d+)k, fullest (\d+)k tokens .*?, (\d+) compactions", s)
    rows = re.findall(r"^ *(\d+)% +(\d+)k +(\d*) +(.+)$", s, re.M)
    big = re.findall(r"^  ([\d.]+k) (.+)$", s, re.M)
    figs = [(f"{m[3]}k", "fullest context"), (f"{m[2]}k", "at the start"), (m[4], "times packed")] if m else []
    look = ([("run" if x[2] == "working" else "old", f"{V.dur(x[3] * 60)} ago: {x[4]}")] if x else []) + ([("old", f"{many(int(m[1]), 'agent')} had this task; the figures are the middle one")] if m and int(m[1]) > 1 else [])
    saw = (D.minds().get((role, task)) or {}).get("thoughts", ())
    more = f"<h4>What it thought</h4><ul class=minds>{''.join(f'<li><small>{V.ago(t)}</small><span>{e(w)}</span></li>' for t, w in reversed(saw))}</ul>" if saw else ""
    return panel(task or role, role, figs + ([(len(h), "hours with work")] if h else []), [(n, D.num(int(p)), f"{a}k", "", many(int(c), "call") if c else "") for p, a, c, n in rows], ("Sent with every call", "New text", "Calls"), look, end=("Largest results", [(w, k) for k, w in big[:5]]), text="" if s else "Its log could not be read") + more


def role(q):
    r, h = q.get("r", ""), q.get("h", "")
    xs = [(b, c) for b in D.BOOK.values() if called(b["role"]) == r for k, c in b["hours"].items() if (k == h if h else int(k) > D.NOW() // 3600 - 24)]
    if not xs:
        return None
    a = [sum(c[i] for _, c in xs) for i in range(3)]
    return panel(r, f"{V.clock(when(h, 0) * 3600)}, one hour" if h else "last 24 hours", [(V.short(a[2]), "written"), (V.short(sum(a)), "in all"), (len({id(b) for b, _ in xs}), "logs")], [("Read again from the store", a[1], V.short(a[1]), ""), ("Read for the first time", a[0], V.short(a[0]), ""), ("Written", a[2], V.short(a[2]), "")], ("Tokens", "Number"),
                 text="Reading again costs about a tenth of reading for the first time.")


def lesson(q):
    xs = [z for z in D.lessons() if (z["about"] or "other") == q.get("a")]
    return panel(q["a"], many(len(xs), "lesson"), look=[("good" if z["owner"] or z["rule"] else "open", z["text"][:260] + (" (your word)" if z["owner"] else "")) for z in xs[:9]]) if xs else None


# ---- things: a model, a library part, a file, the memory
def used(q):
    if (j := q.get("m")) not in D.USES:
        return None
    return hour(q, [x for x in D.log() if re.match(D.USES[j], x["tag"])], f"Model for {j}")


def use(q):
    i, p = q.get("i", ""), q.get("p", "")
    x = next((x for x in D.library() if x["id"] == i), None)
    u = next(((v, s) for n, v, s in x["use"] if n == p), None) if x else None
    if not u:
        return None
    ss = {s["id"]: s for s in D.shots(p)}
    fs = [(f"projects/{p}/{f}", *state(f"projects/{p}/{f}")) for s in u[1] if (f := ss.get(s, {}).get("take") or ss.get(s, {}).get("still"))]
    look = [("old", f"{p} uses version {u[0]}, the locked one is version {x['current']}")] if x["current"] and u[0] != x["current"] else []
    return panel(f"{x['name']} in {p}", x["kind"], [(len(u[1]), "shots"), (f"v{u[0]}", "version used")], look=look, pics=[(f, s, "") for f, s, _ in fs[:8] if (D.ROOT / f).is_file()], text="Shots: " + ", ".join(u[1]) if u[1] else "Taken into the production, no shot names it")


def file(q):
    f = q.get("f", "")
    x = D.item(f) if f.count("/") > 1 else None
    if not x:
        return None
    j, s = x["job"], x["settings"] if isinstance(x["settings"], dict) else {}
    figs = [(dur(j["s"]), "to make"), (f"{j['mb'] / 1024:.1f} GB", "most memory")] if j else []
    figs += [(j["size"], "size")] if j and j["size"] else []
    look = [(x["state"], x["why"] or "refused, no reason recorded")] + ([("old", str(c))] if j and (c := j["raw"].get("cause")) else [])
    return panel(short(f), x["project"] or "library", figs + [(V.size(x["bytes"]), "file")], look=look, pics=[(g, st, w if st == "refused" else "") for n, g, st, w in reversed(x["takes"]) if g != f][:4], end=("Made with", [(k, str(v)[:60]) for k, v in {**s, **({"seed": x["seed"]} if x["seed"] is not None else {})}.items()][:6]), text=x["prompt"][:300])


def thing(q):
    """An asset, a page, a film, a sound: its state, its tries, where it is used."""
    t = D.find(q.get("t", ""))
    if not t:
        return None
    mk, v, use = D.makers(), D.verdicts(), [str(u) for u in t.get("use") or []]
    js = list({j["id"]: j for f in t["files"] if (j := mk.get(f))}.values())
    real = [f for f in t["files"] if t["kinds"].get(f) != "finish" and not f.lower().endswith(D.BOOKS)]
    no = sum(v.get(j["id"]) is False for j in js)
    look = ([(t["state"], (t["say"] + ": " if t["say"] and t["why"] else t["say"]) + t["why"])] if t["why"] or t["say"] else []) + ([t["busy"]] if t["busy"] else []) + ([("old", "A newer version is not the passed one")] if t.get("old") else [])
    pics = t.get("panels") if t["what"] == "page" else [f for f in real if f != t["main"]] or real
    return panel(t["name"], f"{t['project'] or 'library'}, {t.get('kind') or t['what']}{', ' + t['info'][:120] if t['info'] else ''}", [(len(real), "file" if len(real) == 1 else "files")] + ([(dur(sum(j["s"] for j in js)), "graphics card"), (f"{sum(v.get(j['id']) is True for j in js)} / {no}", "good / refused")] if js else []) + ([(f"{t['done'][0]} / {t['done'][1]}", "panels chosen")] if "done" in t else []),
                 look=look, pics=[(f, t["marks"].get(f, "open"), "") for f in (pics or [])[:8] if (D.ROOT / f).is_file() and f.lower().endswith(D.PICS + D.CLIPS + D.AUDIO)], end=("Used in", [(", ".join(use[:24]) + (f" and {len(use) - 24} more" if len(use) > 24 else ""), "")]) if use else ("", ()), text=t["text"][:420])


def mem(q):
    k = q.get("k", "")
    x = D.memory().get(k)
    if not x:
        return None
    parts, total = x
    look = [("old", t) for n, a, t in parts if t and n.startswith("Models, other")] + ([("open", f"The kit warns below {D.conf.get('disk.warn'):g} GB and starts nothing big below {D.care.STOP} GB")] if k == "disk" else [])
    end = ("Largest models", [(f"{m['name']} · {m['job']}", V.size(m["size"])) for m in D.engine()["models"][:5]]) if k == "disk" else ("Most used by one job today", [(name(j), f"{j['mb'] / 1024:.1f} GB") for j in sorted((j for j in D.log() if D.NOW() - j["t"] < D.DAY), key=lambda j: -j["mb"])[:3]]) if k == "gpu" else ("", ())
    return panel({"gpu": "Graphics memory", "ram": "Memory of the PC", "disk": "Disk"}[k], f"{total:.0f} GB in all", [(f"{total - parts[-1][1]:.1f} GB" if total < 200 else f"{total - parts[-1][1]:.0f} GB", "used"), (f"{parts[-1][1]:.1f} GB", "free")], [(n, a, f"{a:.1f} GB", "p6" if n == "Free" else f"p{i}") for i, (n, a, _) in enumerate(parts)], ("What", "Size"), look, end=end)


WHAT = {"hour": hour, "shot": shot, "pace": pace, "why": why, "first": first, "job": job, "agent": agent, "role": role, "model": used, "lesson": lesson, "use": use, "file": file, "thing": thing, "mem": mem}


def part(q, lock=None):
    f = WHAT.get(q.get("w"))
    if not f:
        return None
    with lock if lock and f is not agent else contextlib.nullcontext():
        return f(q)


if __name__ == "__main__":
    h = part({"w": sys.argv[1], **dict(a.split("=", 1) for a in sys.argv[2:] if "=" in a)}) if len(sys.argv) > 1 else None
    print(__doc__ if h is None else h)
    sys.exit(2 if h is None else 0)
