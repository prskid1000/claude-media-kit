"""dash_view: the dashboard's sections as HTML, made from the figures of dash_data. Every text from a record goes through e().
Usage: python -X utf8 dash_view.py <section>     prints one section; sections: flags now productions work quality machine kit library settings
In code: part(name, query) -> HTML or None; frame(key, version, theme, note, full) -> the page around them.
Colours stand for one thing each: green = amount, five colours = kind of work, blue, red and yellow with a sign = passed, refused, out of date. Exit codes: 0 ok, 2 usage.
Sections: L22-135 words · L136-157 flags · L158-227 now · L228-337 productions · L338-383 work · L384-481 machine · L482-557 quality · L558-618 kit · L619-637
library · L638-680 settings"""
import html, json, sys, time
from pathlib import Path
from urllib.parse import quote, urlencode

sys.path.insert(0, str(Path(__file__).resolve().parent))
import dash_data as D   # noqa: E402
from lib import who as called   # noqa: E402

NAME = "Claude Media Crew"
TABS = {"now": ("Now", ("now", "productions")), "work": ("Work", ("work",)), "quality": ("Quality", ("quality",)), "machine": ("Machine", ("machine",)), "kit": ("Crew and kit", ("kit", "library", "settings"))}
STATES = {"good": "good", "refused": "refused", "open": "not judged"}
e = lambda x: html.escape(str(x), quote=True)
many = lambda n, word: f"{n:,} {word}{'' if n == 1 else 's'}"


# ---- words: figures, tables and tiles as text
def dur(s):
    if s is None:
        return "–"
    return f"{s:.0f} s" if s < 90 else f"{s / 60:.1f} min" if s < 600 else f"{s / 60:.0f} min" if s < 5400 else f"{s / 3600:.1f} h"


def clock(t):
    l = time.localtime(t)
    return time.strftime("%H:%M" if l[:3] == time.localtime()[:3] else "%d %b %H:%M", l)


def ago(t, before="", after=" ago"):
    """The page counts on by itself, so the text of an unchanged part stays the same."""
    return f"<time data-ago={t:.0f} data-after='{e(after)}' data-tip='{e(time.strftime('%a %d %b, %H:%M:%S', time.localtime(t)))}'>{e(before)}{clock(t)}</time>" if t else "<span class=m>no time recorded</span>"


def size(b):
    return f"{b / 1e9:.1f} GB" if b >= 1e9 else f"{b / 1e6:.1f} MB" if b >= 1e6 else f"{b / 1e3:.0f} kB"


def short(n):
    return f"{n / 1e6:.1f}M" if n >= 1e6 else f"{n / 1e3:.0f}k" if n >= 1e3 else str(n)


tip = lambda t: f" data-tip='{e(t)}'" if t else ""
url = lambda f: "/file/" + quote(f)
chip = lambda text, how="", t="": f"<span class='chip {how}'{tip(t)}>{e(text)}</span>"
dot = lambda k: f"<i class='dot k-{e(k)}'></i>"
empty = lambda t: f"<p class=empty>{e(t)}</p>"
count = lambda t: f"<i hidden data-cnt='{e(t)}'></i>"
state = lambda s, why="", name="": f"<span class='vd v-{s}'{tip((name or STATES[s]) + (': ' + why if why else ''))}>{ {'good': '✓', 'refused': '✕', 'open': '○'}[s]} {e(name) or STATES[s]}</span>"
percent = lambda a, b: f"{100 * a // b}%" if b else "–"


def choice(part, key, options, on, label):
    """Buttons that change what a section shows. options: [(value, text, how many or None)]."""
    return f"<div class=tabs role=group aria-label='{e(label)}'>" + "".join(f"<button type=button data-set='{part}.{key}={e(v)}' aria-pressed={'true' if v == on else 'false'}>{t}{f' <b>{n}</b>' if n is not None else ''}</button>" for v, t, n in options) + "</div>"


def table(key, head, body, more=""):
    """head: [(name, hover text)], a name that starts with # is a figure; body: rows of cells, each HTML or (HTML, value to sort by)."""
    if not body:
        return empty("Nothing recorded yet")
    h = "".join(f"<th{' class=n' if n[0] == '#' else ''}{tip(t)} tabindex=0 role=button>{e(n.lstrip('#'))}</th>" for n, t in head)
    rows = "".join(f"<tr data-fk data-k='{e(i)}'>" + "".join(f"<td{' class=n' if n[0] == '#' else ''} data-h='{e(n.lstrip('#'))}'" + (f" data-v='{e(c[1])}'>{c[0]}" if isinstance(c, tuple) else f">{c}") + "</td>" for (n, _), c in zip(head, r)) + "</tr>" for i, r in enumerate(body))
    return f"<div class=tw data-sort='{e(key)}'><table><thead><tr>{h}</tr></thead><tbody>{rows}</tbody></table></div><p class=under>{more}<button type=button class=copy data-tip='Copies the table; paste it into a sheet'>Copy table</button></p>"


def fold(key, title, inside, note="", open_=True, cls="sub", lazy=""):
    return f"<details class='{cls}'{' data-wide' if key in ('lessons', 'issues', 'mail', 'allagents', 'repos') else ''} data-k='{e(key)}'{' open' if open_ else ''}><summary><h3>{e(title)}</h3><span class=cnt>{note}</span></summary><div class=bd{f' data-lazy={chr(39)}{e(lazy)}{chr(39)}' if lazy else ''}>{inside}</div></details>"


def pop(what, **q):
    """The panel of dash_pop.py that opens over this thing."""
    return f" data-pop='{e(urlencode({'w': what, **{k: f'{v:.0f}' if isinstance(v, float) else v for k, v in q.items()}}))}'"


def cell(v, top, text, hover, cls="", hue="", to=""):
    a = 0 if not v or not top else 18 + 82 * min(1, v / top)
    return f"<i class='{cls}{' hi' if a > 55 else ''}{hue}' style='--a:{a:.0f}%'{tip(hover)}{to}>{text if v else ''}</i>"


def pair(n, top, y, full, hover, to="", cls=""):
    """Two amounts in one cell: results above in blue, minutes below in green, each with its own scale."""
    if not n and y < .5:
        return f"<i class='w2 {cls}'></i>"
    a, b = (0 if not v or not t else 18 + 82 * min(1, v / t) for v, t in ((n, top), (y, full)))
    return f"<i class='w2 {cls}'{tip(hover)}{to}><b class='{'hi' if a > 55 else ''}' style='--a:{a:.0f}%'>{n or ''}</b><u class='{'hi' if b > 55 else ''}' style='--a:{b:.0f}%'>{f'{y:.0f}' if y >= .5 else '·' if y else ''}</u></i>"


PAIR = "<span class=lg><span><i class='sw res' style='--a:80%'></i><small>results made</small></span><span><i class=sw style='--a:80%'></i><small>minutes of work</small></span></span>"


def hours_head(es, day=True):
    n = len(es) - 1
    if day:
        return "".join(f"<b{' class=nw' if i == n - 1 else ''}>{'Now' if i == n - 1 else time.strftime('%H', time.localtime(t)) if time.localtime(t)[3] % 6 == 0 and i < n - 2 else ''}</b>" for i, t in enumerate(es[:-1]))
    return "".join(f"<b{' class=nw' if i == n - 1 else ''}>{'Today' if i == n - 1 else time.strftime('%a %d', time.localtime(t))}</b>" for i, t in enumerate(es[:-1]))


def when(es, i):
    a = time.localtime(es[i])
    return time.strftime("%H:00 to ", a) + time.strftime("%H:00", time.localtime(es[i + 1])) if es[i + 1] - es[i] < 7200 else time.strftime("%A %d %b", a)


def tile(x, name="", more="", extra="", play=False):
    """One picture, clip or sound to click. x: {file, state, why}. play: a clip moves by itself."""
    f = x["file"]
    kind = "clip" if f.lower().endswith(D.CLIPS) else "audio" if f.lower().endswith(D.AUDIO) else "pic"
    if not f:
        return f"<div class='tile none' data-fk data-k='{e(name)}'><span class=pic>no picture</span><span class=cap><b>{e(name)}</b>{extra}</span><span class=sm>{e(x.get('why', ''))}</span></div>"
    move = f"<video class=auto src='{url(f)}' muted loop playsinline preload=metadata></video>" if play and kind == "clip" else ""
    return (f"<button type=button class='tile t-{'still' if move else kind}' data-fk data-k='{e(f)}' data-f='{e(f)}'{pop('file', f=f)}><span class=pic><img loading=lazy src='/thumb/{quote(f)}' alt='{e(name or f.rsplit('/', 1)[1])}'>{move or ('<span class=play aria-hidden=true>▶</span>' if kind != 'pic' else '')}</span>"
            f"<span class=cap><b>{e(name or f.rsplit('/', 1)[1].rsplit('.', 1)[0])}</b>{extra}</span><span class=sm>{state(x['state'], x.get('why', ''), x.get('say', ''))}{more}</span></button>")


def fig(key, title, body, tip_="", cnt="", legend="", say="", rows=None, cls="", tools="", span=""):
    """One drawing: title, the explanation behind "?", legend, the drawing with its words for a screen reader, the same figures as a table on request."""
    q = f"<button type=button class=q aria-label='What is this?'{tip(tip_)}>?</button>" if tip_ else ""
    t = f"<details class=tv data-k='tv-{e(key)}'><summary>Table</summary>{rows}</details>" if rows else ""
    return f"<section class='fig {cls}' data-k='{e(key)}'{f' data-span={span}' if span else ''}><div class=fh><h3>{e(title)}</h3>{q}<span class=cnt>{cnt}</span><span class=sp></span>{legend}{tools}</div>" + (f"<div role=group aria-label='{e(say)}'>{body}</div>" if say else body) + t + "</section>"


def ramp(a, b, hue=""):
    """The legend of an amount: one hue, light to dark."""
    return f"<span class=lg><small>{e(a)}</small>" + "".join(f"<i class='sw{hue}' style='--a:{x}%'></i>" for x in (18, 38, 59, 80, 100)) + f"<small>{e(b)}</small></span>"


SIGN = {"good": "✓", "refused": "✕", "old": "!", "open": "○", "run": "▸", "wait": "…", "none": "", "na": "–"}
SAYS = {"good": "passed", "refused": "refused", "old": "out of date", "open": "nobody judged it yet", "run": "runs now", "wait": "waits in the queue", "none": "not there yet", "na": "not needed"}
signs = lambda *ks: "<span class=lg>" + "".join(f"<span><i class='sg s-{k}'>{SIGN[k]}</i><small>{SAYS[k]}</small></span>" for k in ks) + "</span>"


# ---- flags: the strip over every tab
def flags(q):
    fs = D.flags()
    kinds = {"ACT": ("needs you", "need you", "bad"), "CREW": ("for the crew", "for the crew", "warn"), "WATCH": ("to know", "to know", "")}
    n = {k: sum(f["level"] == k for f in fs) for k in kinds}
    def one(f):
        row = (f"{chip(kinds[f['level']][0], kinds[f['level']][2])}{f'<b>{e(f_p)}</b>' if (f_p := f['project']) else ''}<span class=w>{e(f['what'])}</span><span class=hp>{e(f['help'])}</span>{ago(f['since']) if f['since'] else ''}")
        t = tip(f["what"] + chr(10) + f["help"])
        if f["list"]:
            return f"<li class='flag {f['level']}' data-fk data-k='{e(f['id'])}'><details data-k='{e(f['id'])}'><summary{t}>{row}</summary><ol>{''.join(f'<li>{e(x)}</li>' for x in f['list'])}</ol></details></li>"
        return f"<li class='flag {f['level']}' data-fk data-k='{e(f['id'])}'{t}>{row}</li>"
    h = f"<i hidden data-act={n['ACT']} data-watch={len(fs)}></i>"
    if fs:   # one line when folded: how many of each, and the first of them
        h += (f"<details class=fbox data-k=flagbox{' open' if n['ACT'] else ''}><summary><h3>Flags</h3>{''.join(chip(f'{n[k]} {t[n[k] > 1]}', t[2]) for k, t in kinds.items() if n[k])}"
              f"<span class=w>{e(fs[0]['what'])}</span></summary><ul class=flags>{''.join(map(one, fs))}</ul></details>")
    if q.get("history"):
        rs = [r for r in D.rows("flags.jsonl") if D.NOW() - D.num(r.get("t")) < D.DAY][::-1]
        h += "" if fs else "<p class=calm>✓ Nothing needs you or the crew</p>"
        h += fold("fhist", "Last 24 hours", table("flags", [("Time", ""), ("What", "opened: it began; closed: it is over"), ("Level", ""), ("Production", ""), ("Text", "")], [((clock(r["t"]), r["t"]), e(r.get("do")), e(r.get("level")), e(r.get("project")), e(r.get("what"))) for r in rs[:200]]) if rs else empty("Nothing opened or closed"), many(len(rs), "change"), False)
    return h


# ---- now: the running job, the last results, the queue
def timeline(n):
    """The queue as bars on one time line, a lane for each production."""
    t = D.NOW()
    r = n["run"]
    js = []   # what is done stands in the hour of the stage
    if r:
        js.append({**r, "start": r["started"] or t, "end": max(t + 30, (r["started"] or t) + (r["usual"] or 0)), "how": "run"})
    at = t if n["on"] else None
    js += [{**x, "end": x["start"] + (x["usual"] or 90), "how": "wait" if x["usual"] else "wait unknown"} for x in n["next"]]
    if not js:
        return ""
    a, b = min(t - 60, min(x["start"] for x in js)), max(t + 600, max(x["end"] for x in js))
    a = max(a, t - D.HOUR / 2)
    pos = lambda x: 100 * (x - a) / (b - a)
    step = next(s for s in (300, 600, 900, 1800, 3600, 7200, 14400, 28800, 86400, 1e9) if (b - a) / s <= 9)
    ticks = "".join(f"<i style='left:{pos(x):.2f}%'><small>{time.strftime('%H:%M', time.localtime(x))}</small></i>" for k in range(12) if a <= (x := (a // step + 1 + k) * step) < b - (b - a) * .02)
    lanes = {}
    for x in js:
        lanes.setdefault(x["project"], []).append(x)
    def bar(x):
        l, w = max(0, pos(max(a, x["start"]))), pos(x["end"]) - max(0, pos(max(a, x["start"])))
        words = {"ok": "done", "bad": "FAILED", "run": "runs now"}.get(x["how"], "waits")
        more = f"{clock(x['start'])} to {clock(x['end'])}, " + (f"about {dur(x['usual'])}: the middle of {x['n']} jobs ({x['like']})" if x.get("usual") else dur(x["end"] - x["start"]) if x["how"] in ("ok", "bad") else "no like job yet, the length is a guess")
        return f"<i class='jb j-{x['how']} k-{e(x['kind'])}' data-fk='{e(x['shot'] + ' ' + x['words'])}' style='left:{l:.2f}%;width:{max(w, .3):.2f}%'{tip(f'{x['project'] or 'no production'} {x['shot']}: {x['words']}, {words}{chr(10)}job {x['id']}, {more}' + (chr(10) + 'Why again: ' + x['cause'] if x.get('cause') else ''))}{pop('job', i=x['id'])}>{'✕' if x['how'] == 'bad' else ''}{e(x['shot']) if w > 2.2 else ''}</i>"
    body = "".join(f"<div class=lane data-k='l-{e(p)}'><span class=gn>{e(p or 'no production')}</span><div class=lt>{''.join(map(bar, v))}</div></div>" for p, v in lanes.items())
    kinds = [k for k in D.KINDS if any(x["kind"] == k for x in js)]
    why = "stopped by you" if n["stop"] == "owner" else "paused by the kit" if n["stop"] else "waits for the battery" if n["charge"] else "" if n["on"] else "at rest" if not n["next"] else "stands still"
    say = f"{many(len(n['next']), 'job')} waiting"
    end = f", all done {'about' if not n['unknown'] else 'not before'} {clock(n['end'])}" if n["on"] and n["end"] else ""
    tab = table("queue", [("Start", ""), ("Production", ""), ("Shot", ""), ("Work", ""), ("#Time", ""), ("State", "")], [((clock(x["start"]), x["start"]), e(x["project"]), e(x["shot"]), e(x["words"]), (dur(x["end"] - x["start"]), x["end"] - x["start"]), {"ok": "done", "bad": "failed", "run": "runs now"}.get(x["how"], "waits")) for x in js])
    tools = f"<button type=button class=sb data-do=start{'' if not n['on'] and n['next'] or n['stop'] else ' disabled'} data-tip='Works through all waiting jobs, one after the other'>Start queue</button><button type=button class=sb data-do=stop{'' if n['on'] and not n['stop'] else ' disabled'} data-tip='The running job is finished, then the queue rests until you start it again'>Stop after this job</button>"
    return fig("queue", "Queue", f"<div class=tl><div class=lane><span class=gn></span><div class=lt><div class=tks>{ticks}</div></div></div>{body}<div class=nl><span></span><div><i style='left:{pos(t):.2f}%'></i></div></div></div>", "Each bar is one job, as long as such a job usually takes. The upright line is now. One job runs at a time",
               f"{say}{end}{f' · <b class=off>{why}</b>' if why else ''}{f' · held by your word: {e(', '.join(n['held']))}' if n['held'] else ''}", "<span class=lg>" + "".join(f"<span>{dot(k)}<small>{D.KINDS[k]}</small></span>" for k in kinds) + "</span>", f"{say}{end}", tab, tools=tools)


READY = lambda f, make=True: True   # dash.py: is the small picture of a file there?


def now(q):
    """Beside the stage: what comes next and what came out last; under it: the queue."""
    n = D.now()
    def nx(x):
        pic = f"<img loading=lazy src='/thumb/{quote(x['file'])}' alt=''>" if x["file"] else f"<em>{e(x['words'])}</em>"
        return f"<div class='nx k-{x['kind']}' data-k='{x['id']}' data-fk{pop('job', i=x['id'])}><span class=pic>{pic}</span><span class=cap><b>{e(x['shot'] or x['words'])}</b></span><small>{f'{'' if x['sure'] else 'not before: '}<time data-in={x['start']:.0f}>{'next' if x['start'] - D.NOW() <= 5 else 'in ' + dur(x['start'] - D.NOW())}</time>' if n['on'] else 'waits'}</small></div>"
    more = len(n["next"]) - 5
    nxt = fig("next", "Next", f"<div class=nxs>{''.join(map(nx, n['next'][:5]))}</div>", cnt=f"and {more} more" if more > 0 else "") if n["next"] else ""
    last = D.work(n=12)["items"]
    there = {i["file"] for n_, i in reversed(list(enumerate(last))) if READY(i["file"], n_ < 6)}   # a new result comes when its picture is there; until then the wall stays as it is
    last = sorted(last, key=lambda i: i["file"] not in there)[:6]
    last.sort(key=lambda i: -i["at"])
    wall = f"<div class=last data-list>{''.join(tile(i, '', '', '', True) for i in last)}</div>" if last else empty("Nothing made yet")
    lost = f"<p class=calm>{chip('cut off', 'bad')} The program that works through the queue is gone; the job is not finished</p>" if n["run"] and not n["on"] else ""
    return f"<div class=side1>{lost}{nxt}{fig('last', 'Just finished', wall)}</div>" + timeline(n)


def stage():
    """The frame of the player; dash_live.js fills it."""
    icon = lambda d: f"<svg viewBox='0 0 24 24' width=18 height=18 aria-hidden=true><path d='{d}' fill=currentColor /></svg>"
    back, on = "M11 5v14l-9-7zM21 5v14l-9-7z", "M3 5v14l9-7zM13 5v14l9-7z"
    rates = "".join(f"<button type=button data-rate={r} aria-pressed=false>{r}×</button>" for r in ("0.5", 1, 2, 4, 8, 16, 32))
    return ("<section id=stage class='fig stage' aria-label='The running job, live and played back'><div class=fh><span class=lvm role=status></span><span class=ttl tabindex=0><i class=dot></i><b class=ti></b> <span class='wh m'></span></span><span class=sp></span><span class='clk m'></span>"
            f"<button type=button class=q aria-label='What is this?'{tip('The picture of the running job gets clearer step by step; a clip shows its first frame. The last hour can be played again, it lies in the memory of this page only. Keys: space holds and plays, arrows go 10 seconds, L is live')}>?</button></div>"
            "<div class=scr><div class=pics></div><div class=nopic aria-hidden=true><i></i><i></i><i></i><i></i><i></i><b class=npw></b></div><span class=cap role=status></span><div class=ring data-tip=''><svg viewBox='0 0 36 36' aria-hidden=true><circle cx=18 cy=18 r=15.915 /><circle cx=18 cy=18 r=15.915 pathLength=100 /></svg><b class=big2></b><small class=un></small></div></div>"
            "<div class=film role=group aria-label='Steps, with the time each one took'></div>"
            "<div class=tbar role=slider tabindex=0 aria-label='The last hour' aria-valuemin=0 aria-valuemax=60 aria-valuenow=60><div class=tj aria-hidden=true></div><i class=ph></i><div class=peek hidden><img alt=''><span></span></div></div>"
            f"<div class=ctl><button type=button data-jump=-10 aria-label='10 seconds back' data-tip='10 seconds back'>{icon(back)}</button><button type=button class=pl aria-label=Pause><span class=ic1>{icon('M7 4v16l13-8z')}</span><span class=ic2>{icon('M6 4h4v16H6zM14 4h4v16h-4z')}</span></button><button type=button data-jump=10 aria-label='10 seconds on' data-tip='10 seconds on'>{icon(on)}</button>"
            f"<span class=rates role=group aria-label=Speed>{rates}</span><button type=button class=sk aria-pressed=true data-tip='Goes on to the next change when nothing moves'>Skip still parts</button><span class=sp></span><button type=button class=golive data-tip='Back to now (L)'><i></i>Live</button></div></section>")


# ---- productions: rows and the inside of one
def strip(r, es, top):
    """The last 24 hours of a production: results above, minutes below."""
    if not any(r["strip"]):
        return "<div class='hm z'>" + "<i></i>" * 24 + "</div>"
    return "<div class='hm dbl'>" + "".join(pair(n, top, s / 60, 60, f"{r['name']}, {when(es, i)}: {many(n, 'result')}, {dur(s)} of work", pop("hour", p=r["name"], a=es[i], b=es[i + 1]), "nw" if i == 23 else "") for i, (n, s) in enumerate(zip(r["made"], r["strip"]))) + "</div>"


def ends(r):
    """The sums of a production as small coloured chips."""
    ok, n, op = r["first"]
    ks = sorted(r["kinds"].items(), key=lambda x: -x[1])
    return (f"<span class=ends>" + "".join(f"<i class='ec k-{k}'{tip(f'{D.KINDS[k]}: {dur(s)} since the record began')}>{dur(s)}</i>" for k, s in ks[:3]) + (f"<i class='ec first'{tip(f'{ok - op} of {n - op} judged shots, lines or panels were right at the first try')}>{percent(ok - op, n - op)} first try</i>" if n > op else "") + f"<i class='ec sum'{tip(many(r['jobs'], 'job') + ' since the record began')}>{r['hours']:.1f} h</i></span>") if r["jobs"] else "<span class=ends>–</span>"


def way(r):
    segs = "".join(f"<i class='{'on' if on else ''}{' here' if i == r['seen'] else ''}'{tip(f'{s}: {why}')}></i>" for i, (s, on, why) in enumerate(r["path"]))
    return f"<span class=way>{segs}</span><span class=sm>{e(r['path'][r['seen']][0])}</span>"


def prod_row(r, es, top):
    done, all_, what, _, _ = r["progress"]
    f, op = r["poster"], r["open"]
    c = lambda name, v, t, cls="": f"<span class='pc {cls}' data-h='{name}'{tip(t)}>{v}</span>"
    return (f"<details class=pr data-k='{e(r['name'])}' data-fk='{e(' '.join((r['name'], r['kind'], r['title'])))}'><summary><span class=pst>{f'<img loading=lazy src={chr(39)}/thumb/{quote(f)}{chr(39)} alt={chr(39)}{chr(39)}>' if f else ''}</span>"
            f"<span class=pn><b>{e(r['name'])}</b> {chip(r['kind'], 'flat')}{chip(r['rest'], 'flat', 'Nobody works on it: ' + r['rest']) if r['rest'] else ''}<small{tip(r['idea'] + chr(10) + 'Next, as recorded: ' + (r['next'] or 'nothing'))}>{e(r['title'] or r['idea'])}</small></span><span class=pw>{way(r)}</span>"
            + c("Done", f"<b>{done if done is not None else '–'}<i>/{all_ if all_ is not None else '–'}</i></b><span class=meter><i style='width:{100 * (done or 0) / (all_ or 1):.0f}%'></i></span>", f"{what} with a chosen take, of all")
            + f"<span class=ps>{strip(r, es, top)}</span>{ends(r)}"
            + c("Open", f"<b>{len(op) if op else '?' if op is None else '✓' if done and done == all_ else '–'}</b>", "Before the release:" + chr(10) + chr(10).join("• " + x for x in op[:9]) + (f"{chr(10)}and {len(op) - 9} more" if len(op) > 9 else "") if op else ("Nothing is open before the release" if done and done == all_ else "Not finished yet, and nobody wrote down a fault or a question") if op is not None else "A damaged file: it cannot be read", "warn" if op else "z")
            + f"<span class='pc last' data-h='Last work'>{ago(r['last'], after='') if r['last'] else '–'}</span></summary><div class=bd data-lazy='production?name={quote(r['name'])}'></div></details>")


def productions(q):
    x = D.productions()
    live, rest = [r for r in x["rows"] if not r["rest"]], [r for r in x["rows"] if r["rest"]]
    if not x["rows"]:
        return count("none") + empty("No production yet. Tell bossy your idea")
    head = f"<div class=prh><span></span><span></span><span>Stage</span><span>Done</span><span class=hrs>{hours_head(x['edges'])}</span><span>Graphics card, all time</span><span>Open</span><span>Last work</span></div>"
    top = max((n for r in x["rows"] for n in r["made"]), default=1)
    body = lambda rs: "".join(prod_row(r, x["edges"], top) for r in rs)
    return fig("prods", "Productions", head + (body(live) or empty("Nothing live now")) + (fold("rested", "Rested", body(rest), f"{len(rest)} tests, refused and finished ones", False, "sub rest") if rest else ""),
               f"Stage: filled = something of it lies on the disk, outlined = the furthest one. Cells, one for each hour of the last 24: above, the results made; below, the minutes the graphics card worked. At the end: its hours by kind of work, and how much was right at the first try. Open: points before the release. Click a row to look inside.{f' {x['lost']:.1f} h of work went to files outside every production.' if x['lost'] > .05 else ''}",
               f"{len(live)} live", PAIR + "<span class=lg>" + "".join(f"<span>{dot(k)}<small>{D.KINDS[k]}</small></span>" for k in D.KINDS if any(k in r["kinds"] for r in x["rows"])) + "</span>")


def shotmap(n, x):
    """Rows = shots or panels, columns = steps, colour = state; the number of tries as an amount."""
    top = max([c["take"][1] for _, rs in x["groups"] for r in rs for c in [r["cells"]]] + [r["cells"]["still"][1] for _, rs in x["groups"] for r in rs if "still" in r["cells"]] + [4])
    def one(r, k, name):
        s, m, why = r["cells"][k]
        t = f"{r['id']}, {name}: {why}" + (f"{chr(10)}{many(r['jobs'], 'job')}, {dur(r['seconds'])} on the graphics card" if r["jobs"] else "") + (f"{chr(10)}Next: {r['next']}" if r["next"] else "")
        to = pop("shot", p=n, i=r["id"])
        return cell(m, top, str(m), t, to=to) if s == "made" else f"<i class='sg s-{s}'{tip(t)}{to}>{SIGN[s]}</i>"
    def row(r):
        pic = f"<button type=button class=mt data-f='{e(r['file'])}' aria-label='{e(r['id'])}, large'{pop('shot', p=n, i=r['id'])}><img loading=lazy src='/thumb/{quote(r['file'])}' alt=''></button>" if r["file"] else "<span class=mt></span>"
        return f"<div class=mr data-k='{e(r['id'])}' data-fk='{e(r['id'])}'>{pic}<span class=gn>{e(r['id'])}</span><div class='hm c{len(x['cols'])}'>{''.join(one(r, k, a) for k, a, _ in x['cols'])}</div></div>"
    head = lambda g: f"<div class='mr mh'><span></span><span class=gn>{e(g)}</span><div class='hrs c{len(x['cols'])}'>{''.join(f'<b{tip(t)}>{e(a)}</b>' for _, a, t in x['cols'])}</div></div>"
    begun = lambda rs: any(c[0] not in ("none", "na") for r in rs for c in r["cells"].values())
    draw = lambda gs: "".join(f"<div class=mg data-k='g-{e(g)}'>{head(g)}{''.join(map(row, rs))}</div>" for g, rs in gs)
    on = [g for g in x["groups"] if begun(g[1])] or x["groups"]
    rest = [g for g in x["groups"] if g not in on]
    body, later = draw(on), f"<details class='tv later' data-k='later-{e(n)}'><summary>+{len(rest)} not begun</summary><div class=map data-list>{draw(rest)}</div></details>" if rest else ""
    rs, seen = [r for _, v in x["groups"] for r in v], sum(len(v) for _, v in on)
    word = lambda c: c[2] if c[0] == "made" else SAYS[c[0]]
    tab = table(f"map-{n}", [("Shot", "")] + [(a, t) for _, a, t in x["cols"]] + [("Next", "")], [(e(r["id"]), *(e(word(r["cells"][k])) for k, _, _ in x["cols"]), e(r["next"])) for r in rs])
    good = sum(r["cells"]["take_ok"][0] == "good" for r in rs)
    return fig(f"{n}-map", "Pages and panels" if x["d"]["kind"] == "manga" else "Shots", f"<div class=map data-list>{body}</div>{later}", "Each row is one shot or panel, each column one step on its way into the film or book. The number: how many were made. Point at a cell for the last answer and the next step; click the picture for the large view",
               f"{good} of {len(rs)} passed", ramp("1 made", "many") + signs("good", "refused", "open", "old", *(["run"] if any(c[0] == "run" for r in rs for c in r["cells"].values()) else []), *(["wait"] if any(c[0] == "wait" for r in rs for c in r["cells"].values()) else [])), f"{good} of {len(rs)} shots or panels passed", tab, span="9" if seen > 40 else "most" if seen > 14 else "")


def production(q):
    x = D.production(q.get("name", ""))
    if not x:
        return None
    d, n = x["d"], x["d"]["name"]
    if x["songs"]:
        main = fig(f"{n}-songs", "Versions", f"<div class='wall sml' data-list>{''.join(tile(s) for s in x['songs'])}</div>")
    else:
        main = shotmap(n, x) if x["groups"] else empty("No shot and no page yet" + (": " + x["whole"][0] if x["whole"] else ""))
    op, side = x["open"], ""
    if op:
        sign = lambda t: ("refused", "fault") if t.startswith("fault") else ("open", "question") if t.startswith(("question", "the owner")) else ("old", "changed") if "changed" in t or "was passed" in t or "the cut uses" in t else ("open", "open")
        side += fig(f"{n}-open", "Before the release", f"<ul class=pl>{''.join(f'<li data-fk class=op><i class={chr(34)}sg s-{sign(t)[0]}{chr(34)}>{SIGN[sign(t)[0]]}</i><span class=clip2{tip(t)}>{e(t)}</span></li>' for t in op)}</ul>", "What gate.py finds: nothing leaves the house while one of these is open", f"{len(op)} open")
    if x["whole"]:
        side += fig(f"{n}-next", "Next", f"<p class=n>{e('; '.join(x['whole'][:3]))}</p>")
    if vs := x["versions"]:
        shapes = [s for s in ("wide 16:9", "phone 9:16", "square", "book", "?") if any(v["shape"] == s for v in vs)]
        names = list(dict.fromkeys(v["name"] for v in vs))
        at = {(v["name"], v["shape"]): v for v in vs}
        one = lambda v: f"<i class='sg s-{v['state']}'{tip(v['name'] + ', ' + v['shape'] + ': ' + v['text'] + (chr(10) + 'captions: ' + ', '.join(v['captions']) if v['captions'] else ''))}>{SIGN[v['state']] or 'not cut'} {e(v['v'])}{' ↗' if v['out'] else ''}</i>" if v else "<i></i>"
        side += fig(f"{n}-vers", "Versions", f"<div class=grid><div class='gr gv gh'><span></span><div class=hrs style='grid-template-columns:repeat({len(shapes)},minmax(0,1fr))'>{''.join(f'<b>{e(s)}</b>' for s in shapes)}</div></div>" + "".join(f"<div class='gr gv' data-fk><span class=gn{tip(m)}>{e({'edit': 'the film'}.get(m, m))}</span><div class='hm vs' style='grid-template-columns:repeat({len(shapes)},minmax(0,1fr))'>{''.join(one(at.get((m, s))) for s in shapes)}</div></div>" for m in names) + "</div>", "Every cut, language and book, by its shape. v3: the third cut; an arrow: it was given out")
    if ps := x["promises"]:
        side += fig(f"{n}-prom", "Promises of the script", "<div class=pch>" + "".join(f"<i class='sg s-{'good' if by else 'refused'}'{tip(f'{t}{chr(10)}' + ('shown in ' + ', '.join(by) if by else 'no shot shows it'))}>{SIGN['good' if by else 'refused']} {e(k)}</i>" for k, t, by in ps) + "</div>", "What the story promises, and whether a shot shows it")
    if ds := x["decisions"]:
        side += fig(f"{n}-dec", "Decided", f"<ul class=pl>{''.join(f'<li data-fk class=op>{chip('assumed', 'warn', 'Taken for granted: say so if it is wrong') if y.get('assumed') else chip(str(called(y.get('by', ''))), 'flat')}<span{tip('Because ' + str(y.get('why', '')))}>{e(y.get('what', ''))}</span></li>' for y in reversed(ds))}</ul>", "What was chosen, point at it for the reason", f"{sum(bool(y.get('assumed')) for y in ds)} assumed")
    files = "".join(f"<li><a href='{url(p['file'])}' target=_blank rel=noopener>{e(p['file'].split('/', 2)[2])}</a> <span class=m>{size(p['size'])}</span></li>" for p in x["pack"])
    if x["script"]:
        files = f"<li><a href='{url(f'projects/{n}/script.md')}' target=_blank rel=noopener>script.md</a> <span class=m>the script</span></li>" + files
    deep = fold(f"{n}-idea", "Idea and your rules", f"<p class=idea>{e(d['idea'])}</p>" + "".join(f"<p class=n><b>Your rule:</b> {e(r)}</p>" for r in D.gate.rules(d)), "", False, "sub card")
    if x["events"]:
        side += fig(f"{n}-hist", "What happened", "<ul class=pl>" + "".join(f"<li data-fk><span class=m>{clock(t)}</span> <b>{e(who)}</b> {e(text[:260])}</li>" for t, who, _, text in reversed(x["events"][-60:])) + "</ul>", cnt=many(len(x["events"]), "step"), cls="hist")
    deep += fold(f"{n}-pack", "Script and release files", f"<ul class=pl>{files}</ul>", "", False, "sub card") if files else ""
    fs = [f for f in d["faults"] if f.get("fixed")]
    deep += fold(f"{n}-faults", "Repaired faults", f"<ul class=pl>{''.join(f'<li>{e(f.get('text', ''))}</li>' for f in fs)}</ul>" + (f"<div class='wall sml' data-list>{''.join(tile({'file': f, 'state': 'refused', 'why': 'picture of a fault'}) for f in x['proof'])}</div>" if x["proof"] else ""), str(len(fs)), False, "sub card") if fs or x["proof"] else ""
    asked = [a for a in d["asks"] if a.get("answer")]
    deep += fold(f"{n}-asks", "Your answers", "<ul class=pl>" + "".join(f"<li>{e(a.get('q', ''))} → <b>{e(a['answer'])}</b></li>" for a in asked) + "</ul>", str(len(asked)), False, "sub card") if asked else ""
    go = f"<button type=button class=sb data-goto=work data-set='work.p={e(n)}'>All its pictures and films</button>"
    return f"<div class=pack data-min=420 data-k='in-{e(n)}'>{main}{side}{deep}<p class=go data-k=go>{go}</p></div>"


# ---- work: section 2 and the large view
def work(q):
    k, p, v = q.get("k", ""), q.get("p", ""), q.get("v", "")
    try:
        n = min(600, max(24, int(q.get("n") or 48)))
    except ValueError:
        n = 48
    x = D.work(k, p, v, n)
    names = {**D.KINDS, "cut": "Films"}
    h = "<div class=filters>"
    h += choice("work", "k", [("", "All but finishing", None)] + [(a, dot(a) + b, x["kinds"].get(a, 0)) for a, b in names.items()], k, "Kind")
    h += choice("work", "v", [("", "Any answer", None)] + [(a, b.capitalize(), x["states"].get(a, 0)) for a, b in STATES.items()], v, "Answer of picky")
    h += "<label class=sel>Production <select data-pick='work.p'><option value=''>all</option>" + "".join(f"<option value='{e(a)}'{' selected' if a == p else ''}>{e(a)} ({b})</option>" for a, b in sorted(x["projects"].items(), key=lambda y: -y[1])) + f"</select></label><button type=button class=q aria-label='What is this?'{tip('Point at a clip to see it move. Click for the large view: arrow keys go on, Esc closes. Finishing: masks, crops, larger copies and other helper files')}>?</button></div>"
    if not x["items"]:
        return h + empty("Nothing fits this choice")
    h += "<div class=wall data-list>" + "".join(tile(i, "", f" · {ago(i['at'])}", f"<small>{dot(i['kind'])}{e(i['project'])}</small>") for i in x["items"]) + "</div>"
    return h + (f"<p class=under><button type=button data-set='work.n={n + 48}'>Show more</button> <span class=m>{n} of {x['all']:,}</span></p>" if x["all"] > n else "")


def media(f, large=True):
    u = url(f)
    s = f.lower()
    if s.endswith(D.CLIPS):
        return f"<video src='{u}' {'controls loop' if large else 'muted loop playsinline'} preload=metadata></video>"
    if s.endswith(D.AUDIO):
        return f"<div class=wave><img src='/thumb/{quote(f)}?w=960' alt='the sound as a picture'><audio src='{u}' controls preload=metadata></audio></div>"
    return f"<img src='{u}' alt='{e(f.rsplit('/', 1)[1])}'>"


def item(q):
    x = D.item(q["f"]) if "/" in q.get("f", "") else None
    if not x:
        return None
    j, f = x["job"], x["file"]
    s = x["settings"] if isinstance(x["settings"], dict) else {}
    facts = [("Answer", state(x["state"], "")), ("Why", e(x["why"]) or "no reason recorded"), ("Production", e(x["project"] or "library")), ("Made", ago(j["t"] if j else x["at"])), ("File size", size(x["bytes"]))]
    facts += [("Work", e(j["tag"])), ("Picture size", e(j["size"]) or "not recorded"), ("Time needed", dur(j["s"])), ("Graphics memory", f"{j['mb'] / 1024:.1f} GB at most"), ("Seed", e(x["seed"]) if x["seed"] is not None else "not recorded")] if j else [("Record", "This file has no entry in the job record: it was cut or copied, not drawn")]
    facts += [(e(a), e(b)) for a, b in s.items()]
    h = f"<div class=vm>{media(f)}</div><div class=vf><h3>{e(f.rsplit('/', 1)[1])}</h3><p class='sm path'>{e(f)} <a href='{url(f)}' target=_blank rel=noopener>open the file</a></p><dl>{''.join(f'<dt>{a}</dt><dd>{b}</dd>' for a, b in facts)}</dl>"
    h += (f"<h4>Text it was made from</h4><p class=prompt>{e(x['prompt'])}</p>" if x["prompt"] else "")
    h += (f"<form class=say data-file='{e(f)}'><h4>Note to bossy</h4><textarea name=text rows=3 maxlength=1200 required placeholder='What do you see? What should change?' aria-label='Note to bossy'></textarea><div class=acts><label>Second <input name=sec type=number min=0 step=0.1 aria-label='Second in the clip'></label><button>Send note</button></div><p class=sm>It goes to bossy as a message. It never counts as an approval.</p></form></div>")
    if len(x["takes"]) > 1:
        h += f"<div class=vt><h4>All takes of this one, side by side</h4><div class=side>{''.join(f'<figure class={chr(39)}{'me' if g == f else ''}{chr(39)}>{media(g, g.lower().endswith(D.AUDIO))}<figcaption><button type=button data-f={chr(39)}{e(g)}{chr(39)}>v{n}</button> {state(st, why)}<span class=sm>{e(why) if st == 'refused' else ''}</span></figcaption></figure>' for n, g, st, why in x['takes'])}</div></div>"
    return h


# ---- machine: section 4, lines and the hour cells
def line(key, name, unit, top, hint, now="", mark=None):
    """One figure over the last 24 hours, its own scale; holes where the page did not run."""
    xs = D.lines(key)
    known = [x for x in xs if x is not None]
    n, segs, run = len(xs), [], []
    top = top or max(known, default=1) * 1.15 or 1
    for i, x in enumerate(xs + [None]):
        if x is None:
            segs += [run] if run else []
            run = []
        else:
            run.append(f"{i * 100 / (n - 1):.1f},{100 - 100 * min(1, x / top):.1f}")
    show = lambda x: f"{x:.0f}" if x >= 20 or x == int(x) else f"{x:.1f}"
    svg = "".join(f"<polyline points='{' '.join(s if len(s) > 1 else s * 2)}' />" for s in segs) + (f"<line class=lim x1=0 x2=100 y1={100 - 100 * mark[0] / top:.1f} y2={100 - 100 * mark[0] / top:.1f} />" if mark else "")
    t0, hours = D.NOW() - D.DAY, []
    h = (t0 // D.HOUR + 1) * D.HOUR
    while h < D.NOW():
        if time.localtime(h)[3] % 6 == 0:
            hours.append(f"<small style='left:{100 * (h - t0) / D.DAY:.1f}%'>{time.strftime('%H', time.localtime(h))}</small>")
        h += D.HOUR
    say = f"{name}, last 24 hours: lowest {show(min(known))} {unit}, highest {show(max(known))} {unit}" if known else f"{name}: nothing written down yet"
    body = (f"<div class=lc data-line='{e(json.dumps([None if x is None else round(x, 1) for x in xs], separators=(',', ':')))}' data-t0={t0 // 600 * 600:.0f} data-unit='{e(unit)}'><span class=ly><small>{show(top)}</small><small>0</small></span><div class=lp2><svg viewBox='0 0 100 100' preserveAspectRatio=none aria-hidden=true>{svg}</svg><i class=lx hidden></i>"
            + (f"<small class='lm{' dn' if mark[0] > .6 * top else ''}' style='bottom:{100 * mark[0] / top:.0f}%'>{e(mark[1])}</small>" if mark else "") + f"</div><span></span><div class=lh>{''.join(hours)}</div></div>")
    tab = table(f"line-{key}", [("Time", ""), ("#" + unit, "")], [((clock(t0 + D.DAY * i / n), i), (show(x), x)) for i, x in enumerate(xs) if x is not None and i % 6 == 0]) if known else None
    return fig(f"line-{key}", name, body, hint, f"<b class=big1>{now}</b>", say=say, rows=tab, cls="lf")


def stack(k, name, x, more=""):
    """The memory of one thing as a bar of parts, the free one last."""
    if not x:
        return f"<div class=mm data-k={k}><span><b>{name}</b></span><span class=m>not measured yet</span></div>"
    parts, total = x
    fmt = lambda a: f"{a:.1f}" if total < 100 else f"{a:.0f}"
    bar = "".join(f"<i class='{'p6' if n == 'Free' else f'p{i}'}' style='flex:{a / total:.4f}'></i>" for i, (n, a, _) in enumerate(parts))
    return (f"<div class=mm data-k={k}{pop('mem', k=k)} aria-label='{e(name)}: {e(', '.join(f'{n} {fmt(a)} GB' for n, a, _ in parts))}'><span class=mn><b>{name}</b> <span class=m>{fmt(parts[-1][1])} of {fmt(total)} GB free{f' · {more}' if more else ''}</span></span><div class=stk>{bar}</div>"
            f"<div class=ml>{''.join(f'<span><i class={chr(34)}dot {'p6' if n == 'Free' else f'p{i}'}{chr(34)}></i>{e(n)} <b>{fmt(a)}</b></span>' for i, (n, a, _) in enumerate(parts) if a > total / 200)}</div></div>")


def spans_table():
    """Today, yesterday, 7 days, 30 days, all: the same figures under each other."""
    rs = D.ranges()
    if not rs[-1]["made"]:
        return ""
    def row(r):
        total, judged = sum(r["s"].values()) or 1, r["good"] + r["refused"]
        bar = "".join(f"<i class=k-{k} style='flex:{s / total:.4f}'></i>" for k, s in r["s"].items() if s)
        c = lambda v, cls="": f"<span class='{cls}'>{v}</span>"
        return (f"<div class='gr sp5' data-k='{r['name']}' data-fk{pop('hour', a=r['a'], b=r['b'])}><span class=gn>{r['name']}</span>{c(f'<b>{dur(r['busy'])}</b>')}{c(percent(int(r['busy']), int(r['b'] - r['a'])))}<div class=stk>{bar}</div>{c(f'<b>{r['made']:,}</b>')}{c(dur(r['film']) if r['film'] else '–')}"
                f"{c(percent(r['good'], judged) + f' <small>of {judged}</small>' if judged else '–')}{c(dur(r['lost']) if r['lost'] else '–')}{c(str(r['failed'] or '–'), 'v-refused' if r['failed'] else '')}{c(dur(r['idle']) if r['idle'] > 60 else '–')}</div>")
    head = "".join(f"<span{tip(t)}>{n}</span>" for n, t in (("", ""), ("Worked", "Jobs side by side count once"), ("Of the time", "Share of the whole time in which the card worked"), ("Kinds of work", ""), ("Results", "Masks, crops and copies are not counted"), ("Film", "Length of all clips made"), ("Good", "Of all that were judged"), ("Refused", "Time that went into refused takes"), ("Failed", "Jobs that ended with an error"), ("Idle", "Jobs waited and none ran")))
    return fig("ranges", "Day, week, month", f"<div class=grid><div class='gr sp5 gh'>{head}</div>{''.join(map(row, rs))}</div>", f"The record begins {clock(rs[-1]['a'])}. Point at a row for more")


def machine(q):
    x, span, m = D.machine(), "week" if q.get("span") == "week" else "day", q.get("m") if q.get("m") in ("vram", "failed") else "minutes"
    g, pw = x["live"].get("gpu") or {}, x["power"]
    v = lambda k, u, d=1, f="{:.0f}": f.format(g[k] / d) + " " + u if g.get(k) is not None else "–"
    gb = lambda k: g.get(k) and g[k] / 1024
    full = f"full in about {x['full']:.0f} h" if x["full"] and x["full"] < 72 else f"full in about {x['full'] / 24:.0f} days" if x["full"] else ""
    since = "Written down once a minute while this page runs; a hole: it did not run"
    lines = "".join((line("gpu", "Graphics card busy", "%", 100, "How much the graphics card works. " + since, v("busy", "%")),
                     line("vram", "Graphics memory", "GB", gb("total") or 12, "Used by all programs together. What holds it now stands in the bar below. " + since),
                     line("temp", "Temperature", "°C", 100, "Of the graphics card. " + since, v("temp", "°C"), (87, "87 slows down")),
                     line("watt", "Power", "W", 0, "What the graphics card draws. " + since, v("watt", "W"))))
    mm = D.memory()
    mems = f"<div class=mms>{stack('gpu', 'Graphics memory', mm['gpu'])}{stack('ram', 'Memory of the PC', mm['ram'])}{stack('disk', 'Disk', mm['disk'], full or '')}</div>"
    gr = D.grid(span)
    es, data, made = gr["edges"], gr[m], gr["made"]
    n = len(es) - 1
    top = {"minutes": (es[1] - es[0]) / 60, "vram": gb("total") or 12}.get(m) or max((y for xs in data.values() for y in xs), default=0)
    if m == "minutes" and span == "week":
        top = max((y for xs in data.values() for y in xs), default=0)
    show = (lambda y: f"{y:.1f}" if y < 9.95 else f"{y:.0f}") if m == "vram" else (lambda y: f"{y:.0f}" if y >= .5 else "·")
    whole = data["all"] if m == "minutes" else [max(c_) if m == "vram" else sum(c_) for c_ in zip(*(data[k] for k in D.KINDS))]
    made = {**made, "all": [sum(c_) for c_ in zip(*(made[k] for k in D.KINDS if k != "finish"))]}
    mt = max((y for k in D.KINDS for y in made[k]), default=1)
    names = [("all", "All", whole, "", "Results without finishing; minutes in which at least one job ran" if m == "minutes" else "")] + [(k, a, data[k], "", "Masks, crops, larger copies and checks" if k == "finish" else "") for k, a in D.KINDS.items() if any(data[k])]
    if m == "minutes" and any(data["idle"]):
        names.append(("idle", "Idle, jobs waited", data["idle"], " lost", "Lost time: a job waited in the queue and none ran. The record does not say why: stopped, battery, a crash or loading"))
    total = lambda xs: (max(xs) if m == "vram" else sum(xs))
    end = lambda k, xs: ((f"<i class='ec res'>{sum(made[k])}</i>" if k in made else "") + f"<i class='ec sum'>{dur(total(xs) * 60)}</i>" if m == "minutes" else show(total(xs)) + (" GB" if m == "vram" else "")) if total(xs) else "–"
    unit = {"vram": "GB", "failed": "failed"}.get(m)
    def one(k, a, y, i, hue):
        to, nw = pop("hour", a=es[i], b=es[i + 1], **({"k": k} if k in D.KINDS else {})), "nw" if i == n - 1 else ""
        if m == "minutes" and k != "idle":
            return pair(made[k][i], max(made["all"]) if k == "all" else mt, y, top, f"{a}, {when(es, i)}: {many(made[k][i], 'result')}, {y:.0f} min", to, nw)
        y = 0 if k == "idle" and y < 1 else y
        return cell(y, top, show(y), f"{a}, {when(es, i)}: " + (dur(y * 60) if k == "idle" else f"{y:.1f} {unit}" if m == "vram" else f"{y} failed") if y else "", nw, hue, to if y else "")
    rows = "".join(f"<div class='gr{' tot' if k == 'all' else ''}' data-k={k} data-fk><span class=gn{tip(t)}>{dot(k) if k in D.KINDS else ''}{a}</span><div class='hm d{n}{' dbl' if m == 'minutes' and k != 'idle' else ''}'>" + "".join(one(k, a, y, i, hue) for i, y in enumerate(xs)) + f"</div><span class=ge>{end(k, xs)}</span></div>" for k, a, xs, hue, t in names)
    tab = table("hours", [("Work", "")] + [("#" + time.strftime("%H" if span == "day" else "%a", time.localtime(t)), "") for t in es[:-1]], [(a, *((show(y) if y else "", y) for y in xs)) for _, a, xs, _, _ in names])
    tools = choice("machine", "m", [("minutes", "Results and minutes", None), ("vram", "Memory", None), ("failed", "Failed", None)], m, "Measure") + choice("machine", "span", [("day", "24 hours", None), ("week", "7 days", None)], span, "Time")
    heat = fig("hours", "Work of the graphics card", f"<div class=grid><div class='gr gh'><span class=gn></span><div class='hrs d{n}'>{hours_head(es, span == 'day')}</div><span class=ge>{'Most' if m == 'vram' else 'Sum'}</span></div>{rows}</div>",
               {"minutes": "Above: results made, below: minutes of work, in each hour or day", "vram": "The most graphics memory one job used, in GB", "failed": "Jobs that ended with an error"}[m] + ". The outlined cell is now; a running job counts when it ends", "", PAIR if m == "minutes" else ramp("little", "much"), rows=tab, tools=tools)
    bat = f"<p class=under>{chip(f'battery {pw[0]}%, ' + ('plugged in' if pw[1] else 'unplugged'), 'ok' if pw[1] else 'warn', 'The queue waits when the battery is low')}</p>" if pw else ""
    return f"<div class=four>{lines}</div>{mems}{heat}{spans_table()}{bat}"


# ---- quality: section 3, time and answers as heat tables
OPS = {"video.make": "New clip", "video.edit": "Changed clip", "video.extend": "Longer clip", "video.upscale": "Larger clip", "image.make": "New picture", "image.edit": "Changed picture", "image.inpaint": "Painted-over part", "image.outpaint": "Wider picture", "voice.clone": "Spoken line", "voice.design": "New voice",
       "sfx.make": "Sound effect", "audio.sfx": "Sound effect to a clip", "song.make": "Song", "song.score": "Notes of a song", "image.mask": "Mask", "image.stitch": "Pictures joined", "image.upscale": "Larger picture"}
WHYS = {"Hands, faces or bodies not as asked": "Hands, faces", "Person, clothes or thing not as approved": "Not as approved", "Letters, marks or a frame where none belong": "Letters, marks", "Wrong number of things": "Wrong number", "Movement or timing not as asked": "Movement", "Light or colour": "Light, colour", "Something else": "Else"}


def grid_of(cols, rows, head="", wide="150px", end=False):
    """A heat table: cols [(name, hover)], rows [(key, name as HTML, cells as HTML, sum as HTML)]."""
    empty_ = lambda c: c == "<i></i>"
    on = [i for i in range(len(cols)) if not all(empty_(r[2][i]) for r in rows)] or list(range(len(cols)))
    full = [r for r in rows if not all(map(empty_, r[2]))]
    quiet = ([str(cols[i][0]) for i in range(len(cols)) if i not in on]) + [html.unescape(str(r[0])) for r in rows if r not in full]
    cols, rows = [cols[i] for i in on], [(k, name, [cs[i] for i in on], s) for k, name, cs, s in full or rows]
    n = f"grid-template-columns:repeat({len(cols)},minmax(0,1fr))"
    g = f"grid-template-columns:{wide} minmax(0,1fr)" + (" 52px" if end else "")
    return (f"<div class=grid><div class='gr gx gh' style='{g}'><span class=gn>{e(head)}</span><div class=hrs style='{n}'>{''.join(f'<b{tip(t)}>{e(c)}</b>' for c, t in cols)}</div>{'<b class=ge>All</b>' if end else ''}</div>"
            + "".join(f"<div class='gr gx' style='{g}' data-k='{e(k)}' data-fk='{e(k)}'><span class=gn>{name}</span><div class=hm style='{n}'>{''.join(cs)}</div>{f'<b class=ge>{s}</b>' if end else ''}</div>" for k, name, cs, s in rows) + "</div>" + (f"<p class=quiet{tip('Nothing in it: ' + ', '.join(quiet))}>+{len(quiet)} quiet</p>" if quiet else ""))


def quality(q):
    import math
    by, all_ = "day" if called(q.get("by")) == "day" else "size", bool(q.get("all"))
    s, x = D.speed(by, all_), D.quality()
    def pace(r, c):
        z = r["cells"].get(c)
        if not z:
            return "<i></i>"
        u = z["usual"]
        t = (f"{OPS.get(r['tag'], r['tag'])}, {c}: {dur(u)} {r['unit']}" + (f"{chr(10)}nine of ten under {dur(z['slow'])}" if z["slow"] else "") + f"{chr(10)}{many(z['jobs'], 'job')}, {z['failed']} failed, {dur(z['total'])} in all{chr(10)}at most {z['vram']:.1f} GB of graphics memory"
             + (chr(10) + "sizes: " + ", ".join(f"{a} ({b})" for a, b in z["sizes"]) if z["sizes"] else "") + (chr(10) + "stopped as hung after: " + ", ".join(f"{a} {dur(b)}" for a, b in list(z["limits"].items())[:3]) if z["limits"] else ""))
        marks = (f"<u class=mf>✕{z['failed']}</u>" if z["failed"] else "") + ("<u class=ms>▲</u>" if z["hang"] else "")
        return cell(max(.05, math.log(max(1, u))) if u else 0, math.log(300), (f"{u:.1f} s" if u < 9.95 else dur(u)) + marks, t, to=pop("pace", t=r["tag"], c=c, by=by)) if u else f"<i{tip(t)}{pop('pace', t=r['tag'], c=c, by=by)}>{marks}</i>"
    rows = [(r["tag"], f"<span{tip(r['tag'])}>{dot(r['kind'])}{e(OPS.get(r['tag'], r['tag']))}</span>{f'<small> 1 s of film</small>' if r['unit'] != 'each' else ''}", [pace(r, c) for c in s["cols"]], dur(r["total"])) for r in s["rows"]]
    tab = table("pace", [("Work", ""), ("Size or day", ""), ("#Usual", "Half were faster; for clips: for one second of film"), ("#Nine of ten under", ""), ("#Jobs", ""), ("#Failed", ""), ("#Memory", ""), ("#Sum", "")], [((e(OPS.get(r["tag"], r["tag"])), r["tag"]), e(c), (dur(z["usual"]), z["usual"] or 0), (dur(z["slow"]), z["slow"] or 0), (z["jobs"], z["jobs"]), (z["failed"], z["failed"]), (f"{z['vram']:.1f} GB", z["vram"]), (dur(z["total"]), z["total"])) for r in s["rows"] for c, z in r["cells"].items()])
    sizes = {n: t for n, _, t in D.SIZES}
    a = fig("pace", "How long the work takes", grid_of([(c, sizes.get(c, "")) for c in s["cols"]], rows, wide="215px", end=True) if rows else empty("No job yet"), "The usual time: half of the jobs were faster. Clips: time for one second of film; all else: for one piece. ✕: jobs that failed. ▲: one in ten takes much longer than usual. Right: all time together",
            "", ramp("1 s", "5 min"), rows=tab, tools=choice("quality", "by", [("size", "By size", None), ("day", "By day", None)], by, "Columns") + choice("quality", "all", [("", "Making", None), ("1", "All work", None)], "1" if all_ else "", "Work"))
    kinds = {"image": "Pictures", "video": "Clips", "voice": "Voices", "sfx": "Sounds", "song": "Songs"}
    g = {}
    for r in x["first"]:
        g.setdefault(r["project"], {})[r["kind"]] = r
    cols = [k for k in kinds if any(k in v for v in g.values())]
    def one(p, k):
        r = g[p].get(k)
        if not r:
            return "<i></i>"
        ok, n, op = r["share"]
        seen = n - op
        t = f"{p}, {kinds[k]}: {ok - op} of {seen} judged were right at the first try" + (f"{chr(10)}{op} more made once, nobody judged them yet" if op else "") + f"{chr(10)}{many(r['jobs'], 'job')} in all"
        dt, to = "<u class=md></u>" if op else "", pop("first", p=p, k=k)
        return f"<i class='hi0' {tip(t)}{to}>{dt}</i>" if not seen else cell(max(.001, (ok - op) / seen), 1, f"{ok - op}/{seen}{dt}", t, to=to)
    order = sorted(g, key=lambda p: -sum(r["jobs"] for r in g[p].values()))
    tab = table("first", [("Production", ""), ("Work", ""), ("#Right", ""), ("#Judged", ""), ("#Not judged", ""), ("#Jobs", "")], [(e(p), kinds.get(k, e(k)), (r["share"][0] - r["share"][2],) * 2, (r["share"][1] - r["share"][2],) * 2, (r["share"][2],) * 2, (r["jobs"],) * 2) for p in order for k, r in g[p].items()])
    b = fig("first", "Right at the first try", grid_of([(kinds[k], "") for k in cols], [(p, e(p), [one(p, k) for k in cols], "") for p in order], wide="130px") if order else empty("No job of the queue yet"), "Shots, lines and panels that needed only one try, of all that picky judged. A dot: some are not judged yet and are left out", "", ramp("none", "all") + "<span class=lg><span><i class=dt1></i><small>not judged</small></span></span>", rows=tab)
    ws = [w for w in WHYS if any(w in v for v in x["where"].values())]
    top = max((len(z) for v in x["where"].values() for z in v.values()), default=1)
    def no(p, w):
        z = x["where"][p].get(w)
        return cell(len(z), top, str(len(z)), f"{p or 'place not sure'}, {w}:" + "".join(f"{chr(10)}{nm}: {an or qu}"[:190] for _, nm, qu, an in z[-4:]), to=pop("why", r=w, p=p or "?")) if z else "<i></i>"
    ps = sorted(x["where"], key=lambda p: (not p, -sum(map(len, x["where"][p].values()))))
    tab = table("whys", [("Production", ""), ("Why", ""), ("File", ""), ("Question", ""), ("Answer", "")], [(e(p or "not sure"), e(w), e(nm), e(qu), e(an)) for p in ps for w, z in x["where"][p].items() for _, nm, qu, an in z])
    sum_ = [("sum", "All", [cell(k := sum(len(x["where"][p].get(w, [])) for p in ps), max(sum(len(x["where"][p].get(w_, [])) for p in ps) for w_ in ws), str(k), w, to=pop("why", r=w)) for w in ws], "")] if len(ps) > 1 else []
    lost = sum(x["lost"].values())
    c = fig("whys", "Why takes were refused", grid_of([(WHYS[w], w) for w in ws], sum_ + [(p or "?", e(p) if p else "<span data-tip='The same file name lies in several productions'>not sure</span>", [no(p, w) for w in ws], "") for p in ps], wide="130px") if ps else empty("No refusal with a reason recorded"),
            "Sorted by the words of picky's answer. Point at a cell for the newest answers; all of them stand in the table", f"{dur(lost)} of work refused, {percent(int(lost), int(x['all']))}" if lost else "", ramp("1", str(top)), rows=tab)
    def set_(tag, r, i):
        return (f"<li class='op{' xr' if i else ''}'{' hidden' if i else ''} data-fk data-k='{e(tag)}{i}'><b>{e(OPS.get(tag, tag))}</b>{f'<small class=m>{i + 1}.</small>' if i else ''}<span class=bar{tip(f'{r[1]} of {r[2]} good with this setting')}><i style='width:{100 * r[1] // max(1, r[2])}%'></i></span><span class=m>{r[1]}/{r[2]}</span>"
                f"<span class='m clip1'{tip(', '.join(f'{k} {v}' for k, v in r[0].items()))}>{'' if x['tune'] and r[2] >= x['enough'] else 'too few answers · '}{e(', '.join(f'{v}'.removesuffix('.safetensors') for v in r[0].values()))}</span></li>")
    tune = "".join(set_(tag, r, i) for tag, rs in x["best"] for i, r in enumerate(rs[:4]))
    d = fig("tune", "Settings that gave the most good takes", f"<ul class=pl>{tune}</ul>" if tune else empty("No answers yet"), f"The kit uses the setting with the most good answers; it needs {x['enough']} answers first", cls="half")
    bn = "".join(f"<li class=op data-fk><b>{e(n)}</b>" + (f"<span class=m>{a_:.0f} s → {b_:.0f} s</span><span class='{'v-refused' if b_ > 1.1 * a_ else 'm'}'>{100 * (b_ / max(.1, a_) - 1):+.0f}%</span>{f'<span class={chr(34)}{'v-refused' if k < .95 else 'm'}{chr(34)}>likeness {k:.2f}</span>' if k else ''}" if a_ is not None and b_ is not None else f"<span class=m>{e(t)}</span>") + "</li>" for n, a_, b_, k, t in x["bench"])
    ms = "".join(f"<li class=op data-fk><i class='sg s-refused'>✕</i><span>{e(w)} <span class=m>at {at:.1f} s{', ' + e(on) if on else ''}</span></span></li>" for w, at, on in x["misses"])
    f = "" if not bn and not ms else fig("bench", "Did a change of the kit make it better?", (f"<ul class=pl>{bn}</ul>" if bn else "") + (f"<h4>Faults the machine check missed</h4><ul class=pl>{ms}</ul>" if ms else ""), "The same jobs before and after a change of the kit (tune.py bench). Below: faults that only an eye or ear found, kept to teach the check", cls="half")
    return f"<div class=pack data-min=600>{a}{b}{c}{d}{f}</div>"


# ---- kit: section 5, crew, learning, models and engine as one part
def kit(q):
    x, y = D.crew(), D.engine()
    a, c = x["agents"], y["live"]
    on = [r for r in a or [] if r[2] == "working"]
    quiet = [r for r in a or [] if r[2] == "stopped" and r[3] < 360]
    li = lambda r: f"<li class=op data-fk{pop('agent', r=r[0], t=r[1])}><i class='sg s-{'run' if r[2] == 'working' else 'old'}'{tip('at work' if r[2] == 'working' else 'silent: it stopped without a report')}>{SIGN['run' if r[2] == 'working' else 'old']}</i><b class=clip1>{e(r[1] or r[0])}</b><span class='m clip1'{tip(r[4])}>{e(r[4])}</span><span class=m>{dur(r[3] * 60)}</span></li>"
    done = [r for r in a or [] if r not in on and r not in quiet][:14]
    old = "".join(f"<li class='op xr' hidden data-fk{pop('agent', r=r[0], t=r[1])}><i class='sg s-good'>✓</i><span class=clip1>{e(r[1] or r[0])}</span><span class='m clip1'>{e(r[0])}</span><span class=m>{dur(r[3] * 60)}</span></li>" for r in done if r[2] not in ("working", "stopped"))
    ag = fig("agents", "Agents at work", (f"<ul class=pl>{''.join(map(li, on + quiet))}{old}</ul>" if on or quiet else empty("Nobody works now" if a is not None else "Reading the logs")), "Task, last step and how long ago that was. !: it fell silent without a report. ✓: finished, shown when there is room", f"{len(on)}{f' · {len(quiet)} silent' if quiet else ''}")
    tk = x["tokens"] or []
    top, h0 = max([max(r[1]) for r in tk] + [1]), int(D.NOW() // 3600) - 23
    es = [(h0 + i) * 3600 for i in range(25)]
    rows = "".join(f"<div class='gr tk' data-k='{e(r)}' data-fk><span class=gn>{e(r)}</span><div class='hm d24'>" + "".join(cell(z, top, short(z) if z >= 1000 else "", f"{r}, {when(es, i)}: {z:,} tokens written" if z else "", "nw" if i == 23 else "", to=pop("role", r=r, h=h0 + i) if z else "") for i, z in enumerate(hs)) + f"</div><b class=ge{tip(f'Written {s[2]:,}{chr(10)}Read for the first time {s[0]:,}{chr(10)}Read again from the store {s[1]:,}')}{pop('role', r=r)}>{short(s[2])}</b></div>" for r, hs, s in tk[:7])
    tk_ = fig("tokens", "Text written by each role", f"<div class=grid><div class='gr gh tk'><span class=gn></span><div class='hrs d24'>{hours_head(es)}</div><b class=ge>24 h</b></div>{rows}</div>" if tk else empty("Still counting, the logs are long"), "Tokens in each hour; a token is about three quarters of a word. Point at the sum for what was read", "", ramp("little", "much"))
    by = {}
    for z in x["lessons"]:
        by.setdefault(z["about"] or "other", []).append(z)
    top = max(map(len, by.values()), default=1)
    ls = "".join(cell(len(v), top, f"{e(k)} {len(v)}", f"{k}:" + "".join(f"{chr(10)}• {z['text'][:150]}" for z in v[:4]) + (f"{chr(10)}and {len(v) - 4} more" if len(v) > 4 else ""), "ls", to=pop("lesson", a=k)) for k, v in sorted(by.items(), key=lambda t: -len(t[1])))
    more_ = "".join(f"<li class='op xr' hidden data-fk><b>{e(z['about'] or 'other')}</b><span class=clip1{tip(z['text'])}>{e(z['text'])}</span></li>" for z in x["lessons"][:14])
    ln = fig("learned", "What was learned", f"<div class='hm lsn'>{ls}</div><ul class=pl>{more_}</ul>" if ls else empty("Nothing yet"), "Lessons by topic: the darker, the more. Point at one to read it; all of them stand below under All lessons", f"{sum(z['owner'] for z in x['lessons'])} by your word", ramp("1", str(top)))
    g, me = {}, y["edges"]
    for m in y["models"]:   # files that serve the same work stand in one row
        o = g.get(m["job"])
        g[m["job"]] = {**m, "names": [m["name"]]} if not o else {**o, "size": o["size"] + m["size"], "part": o["part"] + m["part"], "here": o["here"] and m["here"], "names": o["names"] + [m["name"]]}
    ms = sorted(g.values(), key=lambda m: -m["size"])
    big, use = max([m["size"] for m in ms] + [1]), max([w for m in ms for w in m["week"] or []] + [1])
    days = [i for i in range(7) if any((m["week"] or [0] * 7)[i] for m in ms)] or [6]
    dn = f"grid-template-columns:repeat({len(days)},minmax(0,1fr))"
    def model(m):
        idle = m["here"] and m["uses"] is not None and (not m["last"] or D.NOW() - m["last"] > 30 * D.DAY)
        st = "" if m["here"] else chip(f"{size(m['part'])} so far" if m["part"] else "not here", "warn")
        return (f"<div class='gr gm' data-k='{e(m['name'])}' data-fk='{e(' '.join(m['names']) + ' ' + m['job'])}'><span class=gn{tip(chr(10).join(m['names']) + chr(10) + 'from ' + m['from'])}>{e(m['job'])}</span><span class=sz><i style='width:{100 * m['size'] / big:.1f}%'></i><small>{size(m['size']) if m['size'] else '–'}</small></span>"
                f"<div class=hm style='{dn}'>{''.join(cell(w, use, str(w), f'{m['job']}, {when(me, i)}: {many(w, 'job')}', to=pop('model', m=m['job'], a=me[i], b=me[i + 1])) if (w := (m['week'] or [0] * 7)[i]) else '<i></i>' for i in days)}</div><span class='m'>{st or (chip('unused 30 days', 'warn') if idle else ago(m['last']) if m['last'] else 'no record' if m['uses'] is None else 'never used')}</span></div>")
    md = fig("models", "Models", f"<div class=grid><div class='gr gm gh'><span class=gn></span><span>Size</span><div class=hrs style='{dn}'>{''.join(f'<b>{time.strftime('%a', time.localtime(me[i]))}</b>' for i in days)}</div><span>Last used</span></div>{''.join(map(model, ms))}</div>", "Bar: size on the disk. Cells: jobs that needed it, each day. 'No record': the job record does not name this model", f"{size(sum(m['size'] for m in ms))}", ramp("1 job", str(use)))
    bad = [r for r in y["repos"] if r["here"] != r["pinned"]]
    fact = lambda k, v, t="": f"<span class=ef{tip(t)}><small>{k}</small> <b>{e(v)}</b></span>" if v else ""
    eng = f"<div class=eng data-k=engine data-full>{chip('ComfyUI ' + ('answers' if c.get('up') else 'does not answer' if c else 'not asked yet'), 'ok' if c.get('up') else 'warn' if c else 'flat', 'The program that draws. It starts by itself with the first job')}{fact('version', c.get('version'))}{fact('Python', c.get('python') or y['python'])}{fact('PyTorch', c.get('torch'))}{fact('card', (D.LIVE.get('gpu') or {}).get('name'))}{fact('own plugins', ', '.join(f'{n} ({'in ComfyUI' if on else 'not in ComfyUI'})' for n, on in y['plugins']), 'Small programs of this kit that work inside ComfyUI; each one passed its test')}{chip('programs as wanted', 'ok') if not bad else chip(f'{len(bad)} programs stand at another version', 'warn', ', '.join(r['name'] for r in bad))}</div>"
    deep = "".join(fold(k, t, "", "", False, "sub card", lazy="log?what=" + k) for k, t in (("lessons", "All lessons"), ("issues", "What goes wrong most"), ("mail", "Messages"), ("allagents", "Agents of the last 12 hours"), ("repos", "Programs and patches")))
    return f"{eng}{ag}{ln}{md}{tk_}{deep}"


def log(q):
    """The long lists of the kit, each fetched when it is opened."""
    w = q.get("what")
    if w == "repos":
        return table("repos", [("Program", ""), ("Wanted version", "The one the kit was tested with"), ("State", ""), ("Our patches", "Small changes of ours on top of it")], [(e(r["name"]), f"<code>{e(r['pinned'][:10])}</code>", chip("as wanted", "ok") if r["here"] == r["pinned"] else chip(f"stands at {r['here'][:10]}", "warn") if r["here"] else chip("not found", "warn"), e(", ".join(r["patches"])) or "–") for r in D.engine()["repos"]])
    x = D.crew()
    if w == "mail":
        return "<ul class=pl>" + "".join(f"<li data-fk>{chip(r.get('kind', ''), 'warn' if r.get('kind') in ('question', 'blocked') else 'flat')} <b>{e(r.get('from', ''))} → {e(r.get('to', ''))}</b> {ago(D.num(r.get('at')))} {f'<span class=m>{e(p)}</span>' if (p := r.get('project')) else ''}<br>{e(r['text'][:600])}</li>" for r in x["mail"]) + "</ul>"
    if w == "issues":
        return "<ul class=pl>" + "".join(f"<li data-fk>{chip('came back', 'bad') if s == 'again' else chip(f'weight {k}', 'flat', f'{c} times. Weight counts how often, in how many sessions and productions')} <b>{e(ab)}</b> {e(t[:240])}{f'<br><span class=m>Decided: {e(d[:200])}</span>' if d else ''}</li>" for s, k, c, ab, _, t, d in x["issues"]) + "</ul>"
    if w == "lessons":
        pf = lambda z: f"with it {z['with'][0]} of {sum(z['with'])} went well, without it {z['without'][0]} of {sum(z['without'])}"
        return "<ul class=pl>" + "".join(f"<li data-fk>{chip('your word', 'ok', 'You said it: it counts') if z['owner'] else chip('proven', 'ok', pf(z)) if z['rule'] else chip('not proven yet', 'flat', pf(z) if sum(z['with']) + sum(z['without']) else 'Nobody counted yet if it helps')} <b>{e(z['about'])}</b> {e(z['text'])}</li>" for z in x["lessons"]) + "</ul>"
    if w == "allagents":
        return table("agents", [("Agent", "Its role"), ("Task", ""), ("State", "Silent: it stopped without a report"), ("Last step", ""), ("#Quiet for", "Since its last step")], [(e(r), e(t), (chip(*{"working": ("working", "ok"), "stopped": ("silent", "warn")}.get(s, (s, "flat"))), s), e(l), (f"{m:.0f} min", m)) for r, t, s, m, l in x["agents"] or []])
    return None


# ---- library: who and what is used where
def library(q):
    xs = D.library()
    if not xs:
        return count("empty") + empty("No character, place, prop, voice or look yet")
    ps = list(dict.fromkeys(p for x in xs for p, _, _ in x["use"]))
    top = max([len(s) for x in xs for _, _, s in x["use"]] + [1])
    n = f"grid-template-columns:repeat({len(ps) or 1},minmax(0,1fr))"
    def row(x):
        main = next((x["files"][r] for r in ("face", "wide", "main", "plate", "front", "sample", "song", "sound") if r in x["files"]), next(iter(x["files"].values()), ""))
        mark = chip(f"v{x['current']}", "ok", f"Locked on {x['on']} by {called(x['by']) or 'nobody named'}" + (f"{chr(10)}test only: {x['test']}" if x["test"] else "")) if x["current"] else chip("draft", "warn", "Nobody approved it yet")
        use = {p: (v, s) for p, v, s in x["use"]}
        cs = "".join(cell(max(.3, len(use[p][1])), top, str(len(use[p][1]) or "·"), f"{x['name']} in {p}, version {use[p][0]}: {many(len(use[p][1]), 'shot')}{chr(10)}{' '.join(use[p][1])}", to=pop("use", i=x["id"], p=p)) if p in use else "<i></i>" for p in ps)
        return (f"<details class=lr data-k='{e(x['id'])}' data-fk='{e(x['id'] + ' ' + x['text'])}'><summary><span class=lp>{f'<img loading=lazy src={chr(39)}/thumb/{quote(main)}{chr(39)} alt={chr(39)}{chr(39)}>' if main else ''}</span><span class=ln><b>{e(x['name'])}</b> <small>{e(x['kind'])}</small></span>{mark}<div class=hm style='{n}'>{cs}</div></summary>"
                f"<div class=bd><p class=n>{e(x['text'])}</p><div class='wall sml' data-list>{''.join(tile({'file': f, 'state': 'good' if x['current'] else 'open', 'say': 'locked' if x['current'] else 'draft'}, r) for r, f in x['files'].items())}</div><p class=n>{f'<b>Rights:</b> {e(x['rights'].get('level', ''))}. {e(x['rights'].get('why', ''))}' if x['rights'] else 'No rights answer recorded'}</p></div></details>")
    head = f"<div class='lr lrh'><span></span><span></span><span></span><div class=hrs style='{n}'>{''.join(f'<b{tip(p)}>{e(p)}</b>' for p in ps)}</div></div>"
    return fig("lib", "Library", f"<div class=lib2>{head}{''.join(map(row, xs))}</div>", "Characters, places, things and voices for all productions. Cells: in how many shots each production uses it. Click a row for all its pictures", f"{sum(bool(x['current']) for x in xs)} locked · {sum(not x['current'] or x['draft'] for x in xs)} drafts", ramp("1 shot", str(top)))


# ---- settings: the switches, and the frame
def settings(q):
    say = lambda v: {True: "on", False: "off"}.get(v, v) if isinstance(v, bool) else v
    def one(x):
        k, a, v = x["key"], x["allowed"], x["value"]
        box = (f"<input name=value type=number step=any min={a[0]} max={a[1]} value='{e(v)}' aria-label='{e(k)}'>" if isinstance(a, tuple) else f"<select name=value aria-label='{e(k)}'>" + "".join(f"<option value='{e(o)}'{' selected' if o == v else ''}>{e(say(o))}</option>" for o in a) + "</select>")
        ch = v != x["default"]
        return (f"<form class='set{' ch' if ch else ''}' method=post action=/set data-k='{e(k)}' data-fk='{e(k + ' ' + x['what'])}'><input type=hidden name=name value='{e(k)}'><p><b>{e(k)}</b>{chip('changed', 'ok', 'Not the default any more') if ch else ''}</p><p class=n>{e(x['what'])}</p>"
                f"<div class=acts>{box}<button>Save</button><span class=m>default {e(say(x['default']))}{f', from {a[0]} to {a[1]}' if isinstance(a, tuple) else ''}</span></div>" + "".join(f"<p class=sm>{e(str(r.get('at'))[:16].replace('T', ' '))}: {e(say(r.get('old')))} → {e(say(r.get('new')))}</p>" for r in x["log"]) + "</form>")
    g = D.settings()
    n = sum(map(len, g.values()))
    ch = sum(x["value"] != x["default"] for v in g.values() for x in v)
    cards = "".join(f"<details class='ci sc' data-k='{e(a)}'><summary><b>{e(a)}</b><span class=cnt>{len(v)}</span>{chip(f'{c} changed', 'ok') if (c := sum(x['value'] != x['default'] for x in v)) else ''}<span class=mb><i style='width:{100 * c // len(v)}%'></i></span></summary><div class='bd pack' data-min=330>{''.join(map(one, v))}</div></details>" for a, v in g.items())
    return count(f"{n} settings · {ch} changed") + f"<div class=filters><input type=search id=setq placeholder='Search settings' aria-label='Search settings'><button type=button id=setch aria-pressed=false>Changed only</button></div><div class='cards sets'>{cards}</div>"


PARTS = {"flags": flags, "now": now, "productions": productions, "production": production, "work": work, "item": item, "machine": machine, "quality": quality, "kit": kit, "log": log, "library": library, "settings": settings}


def part(name, q=None):
    return PARTS[name](q or {}) if name in PARTS else None


SUN = "<svg viewBox='0 0 24 24' width=16 height=16 aria-hidden=true><path d='M12 3a9 9 0 1 0 9 9 7 7 0 0 1-9-9z' fill=currentColor /></svg>"
TURN = "<svg viewBox='0 0 24 24' width=16 height=16 aria-hidden=true><path d='M20 12a8 8 0 1 1-2.3-5.7M20 4v4h-4' fill=none stroke=currentColor stroke-width=2 stroke-linecap=round /></svg>"


def frame(key, version, theme="", note="", full=False):
    """full: with all sections inside, for `dash.py print`; else the page fetches them."""
    nav = "".join(f"<a href='#{k}' data-tab={k} aria-current=false>{t}<kbd>{i}</kbd></a>" for i, (k, (t, _)) in enumerate(TABS.items(), 1))
    inside = lambda k: part(k) if full else "<p class=empty>Reading…</p>"
    one = lambda k: f"<details class='sub sec' id=sec-{k} data-part={k} data-full><summary><h3>Settings</h3><span class=cnt></span></summary><div class=bd>{inside(k)}</div></details>" if k == "settings" else f"<div class=sec id=sec-{k} data-part={k}><div class=bd>{inside(k)}</div></div>"
    secs = "".join(f"<section class='tab{' pack' if k == 'kit' else ''}' id=tab-{k} data-min=600 aria-label='{t}'>{stage() if k == 'now' else ''}{''.join(map(one, ps))}</section>" for k, (t, ps) in TABS.items())
    return (f"<!doctype html><html lang=en{f' data-theme={theme}' if theme in ('dark', 'light') else ''}><head><meta charset=utf-8><meta name=viewport content='width=device-width,initial-scale=1'><title>{NAME}</title><link rel=icon type=image/svg+xml href=/icon.svg><link rel=icon type=image/png sizes=64x64 href=/favicon.ico><link rel=stylesheet href='/dash.css?{version}'><script src='/dash.js?{version}' defer></script><script src='/dash_live.js?{version}' defer></script><script src='/dash_pack.js?{version}' defer></script></head><body data-version='{version}' data-tab=now>"
            f"<form id=k hidden><input type=hidden name=key value='{key}'></form><header class=top><div class=brand><img src=/icon.svg width=28 height=28 alt=''><span>{NAME}</span></div><nav class=jl aria-label=Sections>{nav}</nav><span class=sp></span>"
            f"<div class=tb><button type=button class='chip warn' id=watch data-set='flags.history=1' data-tip='Flags that opened and closed in the last 24 hours'>–</button><span class='chip ok' id=live data-tip='When this page last heard from the kit'>starting</span><input type=search id=q placeholder='Filter ( / )' aria-label='Filter all rows'><button type=button class=ib id=again aria-label='Refresh now' data-tip='Refresh now'>{TURN}</button><button type=button class=ib id=theme aria-label='Dark or light' data-tip='Dark or light'>{SUN}</button></div></header>"
            f"<p id=note role=status{'' if note else ' hidden'}>{e(note)}</p><main class=wrap><div class=sec id=sec-flags data-part=flags><div class=bd>{part('flags') if full else ''}</div></div>{secs}</main><dialog id=view aria-label='Large view'><div class=vb><button type=button id=prev aria-label=Previous>←</button><span class=cnt id=vpos></span><button type=button id=next aria-label=Next>→</button><span class=sp></span><button type=button id=vclose>Close</button></div><div id=vin></div></dialog><div id=pop role=dialog aria-label='More about this' hidden></div><div id=tip role=tooltip hidden></div><noscript><p class=empty>This page needs JavaScript.</p></noscript></body></html>")


if __name__ == "__main__":
    h = part(sys.argv[1]) if len(sys.argv) == 2 and sys.argv[1] in PARTS else None
    print(__doc__ if h is None else h)
    sys.exit(2 if h is None else 0)
