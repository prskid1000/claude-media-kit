"""learn: how the kit gets better by itself. Every failure, refusal and repeat is a signal; like signals make one issue; an issue stays open until a fix or lesson is on record, and opens again when it comes back.
Usage: python -X utf8 learn.py signal <kind> "<what happened>" [--about <script verb or topic>]     kinds: failure refused blocked defect retry friction cost win idea
       learn.py digest [n]                 open issues, heaviest first: times x agents x productions
       learn.py judge <issue> fix|lesson|study|reject "<what is done about it, or why nothing>"
       learn.py fixed <issue> "<file or check that now stops it>"      comes back = open again
       learn.py retro done [--rest "<why the small open ones can wait>"]     after /learny: every heavy or returned issue needs a verdict first
       learn.py cue <lesson> "<pattern>"   the lesson shows by itself before a matching command, once per agent; ! in front stops that command once; file:<pattern> before a matching file is read or changed; guide:<file> it stands in that guide; task:<pattern> at the first step of an agent with a matching order
       learn.py retire <lesson> "<why>" · tidy        same lessons become one, unused ones end after 60 days; the owner's never
       learn.py habits                     what the owner had to say on two days or more: ask, at most 5 a day
       learn.py habit <id> yes|no --owner-said "<their words>"       yes = a rule from now on
       learn.py prior "<words>"            before new work: lessons, assets, productions and passed or failed prompts like it
       learn.py todo                       what a review found in the kit and is still open or not yet proved; todo all, todo <n>
       learn.py todo add "<what is wrong -> smallest repair>" --where <file or place> --from <role> [--must]
       learn.py todo fixed <n> "<what was changed>" --by <role>     then somebody else: todo proved <n> "<how it was tried>" --by <role> · todo again <n> "<what still fails>" --by <role> · todo drop <n> "<why nothing is done>" --by <role>
       learn.py find "<words>" [n]         everything ever written down: lessons, verdicts, decisions, the owner's words, refusals, faults, notes, mail
       learn.py effect                     does each repair hold: how often before, how often since, per working day
       learn.py limits                     learned time limits and how each one moved
Lessons themselves: studio.py learn, count, lessons.
Files: .state/: signals.jsonl, issues.json, lessons.json, habits.json, limits.json, retro.json, todo.json, context/seen-*.json.
Exit codes: 0 ok, 1 refused, 2 usage.
Sections: L47-85 signals · L86-167 issues · L168-327 lessons · L328-391 habits · L392-506 limits · L507-556 to do · L557-655 memory · L656-723 command line"""
import hashlib, json, math, os, re, statistics, sys, time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import conf   # noqa: E402
from lib import broken, kept, mask, No, ROOT, lines, load, locked, save   # noqa: E402

STATE = Path(os.environ.get("MEDIA_STATE", ROOT / ".claude" / ".state"))
SIGNALS, ISSUES, LESSONS, HABITS, LIMITS = (STATE / n for n in ("signals.jsonl", "issues.json", "lessons.json", "habits.json", "limits.json"))
KINDS = ("failure", "refused", "blocked", "defect", "retry", "friction", "cost", "win", "idea")
SAME = {"error": "failure", "surprise": "friction", "slow": "cost", "waste": "cost", "success": "win", "lesson": "idea"}
STOP = set("the and for with that this was were are has have had not from into then than but its his her out all any you your they their when what which would will can only after before again already there here one two job try tries".split())
DAY, KEEP, EXPIRE = 86400, 180, 60
DUE, HEAVY = 10, 8   # signals since the last retro, or the weight of one issue, that ask for a retro
NOW = lambda: time.time()


def rows(p):
    return lines(p)


def read(p, empty):
    return kept(p, empty)


# ---- signals: what went wrong, once each
def signal(kind, text, about="general", who="", run=""):
    """Never raises: a kit that cannot note a fault must still report it."""
    try:
        kind = SAME.get(kind, kind)
        if kind not in KINDS or not conf.get("learn.signals"):
            return None
        r = {"id": hashlib.sha256(f"{NOW()}{os.getpid()}{text}".encode()).hexdigest()[:8], "t": NOW(), "kind": kind, "about": about, "text": mask(" ".join(str(text).split()))[:400],
             "who": who or os.environ.get("CLAUDE_CODE_SESSION_ID", "")[:8] or "owner", "run": run or os.environ.get("MEDIA_PROJECT", "")}
        with locked("signals"), SIGNALS.open("a", encoding="utf-8") as h:
            h.write(broken(SIGNALS) + json.dumps(r, ensure_ascii=False) + "\n")
        return r["id"]
    except Exception:   # noqa: BLE001
        return None


def verb(argv):
    """media.py video make a.png ... -> 'media.py video make': what issues and cues are about."""
    s = Path(argv[0]).name if argv else ""
    n = 2 if s == "media.py" else 1
    argv = [x for i, x in enumerate(argv) if x != "--as" and argv[i - 1:i] != ["--as"]]   # who runs it may stand first
    return " ".join([s, *(x for x in argv[1:1 + n] if re.fullmatch(r"[a-z-]+", x))])


def refused(e, word="NO"):
    """The one way out for a kit script that says no: printed, and remembered. The queue notes the project of its jobs."""
    print(f"{word}:", e)
    signal("failure" if word == "FAILED" else "refused", e, verb([sys.argv[0], *sys.argv[1:]]))


def words(t):
    t = re.sub(r"[A-Za-z]:[\\/]\S+|\S*[\\/]\S+|\b[0-9a-f]{8,}\b", " ", str(t).lower())
    return {re.sub(r"(ing|ed|es|s)$", "", w) for w in re.findall(r"[^\W\d_]{3,}", t) if w not in STOP}


def like(a, b):
    return len(a & b) / len(a | b) if a and b else 0.0


# ---- issues: like signals together, verdicts
def groups(rs=None):
    """Signals in time order; each joins the most alike group. The same command needs half the likeness."""
    gs = []
    for r in sorted(rows(SIGNALS) if rs is None else rs, key=lambda r: r["t"]):
        if NOW() - r["t"] > KEEP * DAY:
            continue
        w, best = words(r["text"]), (0, None)
        for g in gs:
            s = like(w, g["words"]) if (r["kind"] == "win") == (g["kind"] == "win") else 0
            if w == g["words"] and r["about"] == g["about"]:
                s = 1.0
            if s >= (0.3 if r["about"] == g["about"] else 0.6) and s > best[0]:
                best = (s, g)
        if g := best[1]:
            g["rows"].append(r)
        else:
            gs.append({"id": "g-" + r["id"][:6], "about": r["about"], "kind": r["kind"], "words": w, "rows": [r]})
    for g in gs:
        q = g["rows"]
        g["weight"] = len({(r["who"], int(r["t"] // 3600)) for r in q}) * max(1, len({r["who"] for r in q})) * max(1, len({r["run"] for r in q if r["run"]}))
        g["last"], g["text"] = q[-1]["t"], q[-1]["text"]
    return gs


def standing(g, led):
    """open, again (a fix that did not hold, or a rejected issue that doubled), or closed."""
    x = known(g, led)
    if not x:
        return "closed" if g["kind"] == "win" and len(g["rows"]) == 1 else "open"
    new = sum(r["t"] > x["t"] for r in g["rows"])
    if x["state"] == "judged" and x["verdict"] in ("fix", "study"):
        return "open"   # decided, not built yet
    if x["state"] == "fixed" or x["verdict"] == "lesson":
        return "again" if new else "closed"
    return "again" if new >= max(1, x["hits"]) else "closed"


def issues():
    led = read(ISSUES, {})
    out = [(standing(g, led), g, known(g, led)) for g in groups()]
    return sorted((x for x in out if x[0] != "closed"), key=lambda x: (x[0] != "again", -x[1]["weight"], -x[1]["last"]))


def decide(i, state, verdict, what):
    g = next((g for g in groups() if g["id"] == i), None)
    if not g:
        raise No(f"no issue {i}: learn.py digest")
    if not what.strip():
        raise No("say what is done about it, or why nothing")
    with locked("issues"):
        led = read(ISSUES, {})
        old = led.get(i)
        led[i] = {"state": state, "verdict": verdict, "what": what, "text": g["text"], "about": g["about"], "t": NOW(), "hits": len(g["rows"]), "before": ((old or {}).get("before") or []) + ([old["what"]] if old else [])}
        save(ISSUES, led)
    if verdict == "lesson" and state == "judged":
        return teach(what, g["about"])
    return None


def digest(n=12):
    out = []
    for s, g, x in issues()[:n]:
        near = max(((like(g["words"], words(l["text"])), l) for l in alive()), key=lambda z: z[0], default=(0, None))
        out.append(f"{g['id']} {'CAME BACK' if s == 'again' else 'to build' if x else 'open'} weight {g['weight']} ({len(g['rows'])}x) [{g['about']}] {g['kind']}: {g['text'][:220]}"
                   + (f"\n    did not hold: {x['what'][:160]}" if s == "again" else f"\n    decided: {x['what'][:160]}" if x else "")
                   + (f"\n    nearest lesson {near[1]['id']}: {near[1]['text'][:120]}" if near[0] >= 0.2 else ""))
    if q := silent():
        out.append(f"{len(q)} lessons reach nobody (cue them, write them into a guide, or retire): " + ", ".join(str(x["id"]) for x in q))
    return "\n".join(out)


def due():
    """One line for the start of a session, or nothing."""
    f = STATE / "retro.json"
    t = read(f, {"t": 0})["t"]
    n = sum(r["t"] > t and r["kind"] != "win" for r in rows(SIGNALS))
    q = issues()
    heavy = [g for s, g, x in q if (s == "again" or g["weight"] >= HEAVY) and g["last"] > t]
    return f"Learning: {n} new signals, {len(q)} open issues" + (f", {len(heavy)} heavy or came back" if heavy else "") + " -> /learny, then /studdy for what the crew did not know" if n >= DUE or heavy else ""


# ---- lessons: taught, shown, retired
def lessons():
    return read(LESSONS, [])


def alive():
    return [x for x in lessons() if not x.get("retired")]


def proven(x):
    """Helps only when tries with it do better than tries without it, at least 5 each; or the owner said so."""
    if x["owner"]:
        return True
    a, b = x["with"], x["without"]
    return sum(a) >= 5 and sum(b) >= 5 and a[0] / sum(a) > b[0] / sum(b)


NEG = re.compile(r"\b(never|not|don't|do not|avoid|stop|without)\b", re.I)


def against(a, b):
    """The same words, one of them with a never: they cannot both hold."""
    do = lambda t: t.split("->")[-1]
    drop = {"never", "avoid", "don", "stop", "without", "alway"}
    return bool(NEG.search(do(a))) != bool(NEG.search(do(b))) and like(words(do(a)) - drop, words(do(b)) - drop) >= 0.6


def teach(text, about="general", owner=False, cue=None):
    if text.lstrip().startswith("-") or len(text.split()) < 4:
        raise No("a lesson is a sentence: what happened -> what to do")
    with locked("lessons"):
        xs = lessons()
        for x in xs:
            if x.get("retired"):
                continue
            if against(x["text"], text):
                if not owner:   # only the owner changes the owner's rule
                    raise No(f"CONFLICT with lesson {x['id']}{' (the owner said it)' if x['owner'] else ''}: {x['text']} -> ask, or retire that one first")
                x["retired"] = {"why": "the owner said the opposite", "t": NOW()}
            elif like(words(x["text"]), words(text)) >= 0.7:
                if (a := re.findall(r"\d[\d.]*", x["text"])) != (b := re.findall(r"\d[\d.]*", text)) and a and b:   # same words, other numbers: the newer measurement counts, or it is another case
                    if like(words(x["text"]), words(text)) < 0.95 or len(a) != len(b):
                        continue
                    if x["owner"] and not owner:
                        raise No(f"CONFLICT with lesson {x['id']} (the owner said it): {x['text']}")
                    x["was"], x["text"] = [*x.get("was", []), x["text"]][-5:], text
                x["hits"], x["used"] = x.get("hits", 1) + 1, NOW()
                x["owner"] = x["owner"] or owner
                save(LESSONS, xs)
                return f"known already: lesson {x['id']}, now {x['hits']}x"
        n = max([0, *(x["id"] for x in xs)]) + 1
        xs.append({"id": n, "about": about, "text": text, "owner": owner, "with": [0, 0], "without": [0, 0], "on": time.strftime("%Y-%m-%d"), "hits": 1, "used": NOW(), **({"cue": cue} if cue else {})})
        save(LESSONS, xs)
        return f"lesson {n}" + ("" if cue else f'. Nobody sees it yet: learn.py cue {n} "<command it belongs to>", or write it into the guide of the agent who needs it and learn.py cue {n} guide:<file>')


def change(i, fn):
    with locked("lessons"):
        xs = lessons()
        x = next((x for x in xs if str(x["id"]) == str(i)), None)
        if not x:
            raise No(f"no lesson {i}")
        fn(x)
        save(LESSONS, xs)


def silent():
    """Lessons that reach nobody: neither shown before a command nor written in a guide."""
    return [x for x in alive() if not x.get("cue") and not x.get("guide")]


def cue(i, pat):
    if pat.startswith("guide:"):
        if not (ROOT / ".claude" / pat[6:]).is_file():
            raise No(f"no guide {pat[6:]}: a path inside the kit, like craft/camy/order.md")
        return change(i, lambda x: x.update(guide=pat[6:]))
    p = re.sub(r"^!?(file:|task:)?", "", pat)
    try:
        re.compile(p)
    except re.error as e:
        raise No(f"bad pattern: {e}") from None
    if not p or re.search(p, ""):
        raise No("this pattern fits every command")
    change(i, lambda x: x.update(cue=pat))


def retire(i, why):
    def fn(x):
        if x["owner"]:
            raise No("the owner's rule: only the owner ends it (learn a new one in their words)")
        x["retired"] = {"why": why, "t": NOW()}
    change(i, fn)


def seen_file(agent):
    return STATE / "context" / f"seen-{re.sub(r'[^A-Za-z0-9-]', '', str(agent)) or 'main'}.json"


def forget(agent):
    """After a compaction the lessons are gone from the summary: they may show again."""
    seen_file(agent).unlink(missing_ok=True)


def fits(cue, text, kind):
    """A cue counts for kit commands; with file: for a path that is read or written, with task: for an agent's order."""
    c = cue.lstrip("!")
    k = next((k for k in ("file:", "task:") if c.startswith(k)), "")
    return k == kind and re.search(c[len(k):], text.replace("\\", "/") if k == "file:" else text, re.I if k else 0)


def before(command, agent, kind="", cap=3):
    """(must stop, text): lessons whose cue fits this command, file or order and that this agent has not seen."""
    if not command or not kind and "kitlib" not in command:
        return False, ""
    f = seen_file(agent)
    seen = read(f, [])
    hit = [x for x in alive() if x.get("cue") and x["id"] not in seen and fits(x["cue"], command, kind)]
    hit.sort(key=lambda x: (not x["cue"].startswith("!"), not proven(x), -x.get("hits", 1), -x["id"]))
    hit = hit[:cap]
    if not hit:
        return False, ""
    save(f, seen + [x["id"] for x in hit])
    with locked("lessons"):
        xs = lessons()
        for x in xs:
            if x["id"] in [h["id"] for h in hit]:
                x["used"] = NOW()
        save(LESSONS, xs)
    return any(x["cue"].startswith("!") for x in hit), "Learned here before:\n" + "\n".join(f"- {'RULE' if proven(x) else 'seen'} {x['id']}: {x['text']}" for x in hit)


def tidy():
    out = []
    with locked("lessons"):
        xs = lessons()
        q = [x for x in xs if not x.get("retired")]
        for i, a in enumerate(q):
            for b in q[i + 1:]:
                if a.get("retired") or b.get("retired"):
                    continue
                s = like(words(a["text"]), words(b["text"]))
                if s >= 0.7 and not against(a["text"], b["text"]):
                    keep, go = (b, a) if (b["owner"], proven(b)) > (a["owner"], proven(a)) else (a, b)
                    for k in ("with", "without"):
                        keep[k] = [m + n for m, n in zip(keep[k], go[k])]
                    keep["hits"] = keep.get("hits", 1) + go.get("hits", 1)
                    go["retired"] = {"why": f"same as {keep['id']}", "t": NOW()}
                    out.append(f"{go['id']} joined {keep['id']}")
                elif against(a["text"], b["text"]):
                    out.append(f"{a['id']} and {b['id']} say the opposite: retire one")
                elif s >= 0.4:
                    out.append(f"{a['id']} and {b['id']} are alike: one lesson?")
        for x in q:
            if not x.get("retired") and not proven(x) and x.get("used") and NOW() - x["used"] > EXPIRE * DAY:
                x["retired"] = {"why": f"not used in {EXPIRE} days", "t": NOW()}
                out.append(f"{x['id']} ended: not used in {EXPIRE} days")
        save(LESSONS, xs)
    return out


# ---- habits: the owner's repeated words
FIX = re.compile(r"\b(no|not|n'?t|dont|didnt|never|again|told|said|why|wrong|instead|stop|always|should|must|only|use|want|bad|better|fix|change|remove)\b", re.I)


def grams(t):
    """Three-letter pieces: 'itold you' and 'i told you' stay alike in spite of typing slips."""
    t = "".join(re.findall(r"[^\W\d_]", t.lower()))
    return {t[i:i + 3] for i in range(len(t) - 2)}


def habits():
    """[(id, times, days, newest text)]: corrections said on two days or more within 30 days, not asked before."""
    rs = [r for r in rows(STATE / "owner.jsonl") if r.get("by", "owner") == "owner" and len(r["text"]) <= 600 and FIX.search(r["text"]) and NOW() - time.mktime(time.strptime(r["at"], "%Y-%m-%dT%H:%M:%S")) < 30 * DAY]
    gs = []
    for r in rs:
        g = max(gs, key=lambda g: like(grams(r["text"]), g["g"]), default=None)
        if g and like(grams(r["text"]), g["g"]) >= 0.4:
            g["rows"].append(r)
        else:
            gs.append({"id": "h-" + hashlib.sha256((r["at"] + r["text"]).encode()).hexdigest()[:6], "g": grams(r["text"]), "rows": [r]})
    known, out = read(HABITS, {}), []
    for g in gs:
        days, k = {r["at"][:10] for r in g["rows"]}, known.get(g["id"])
        if any(o["answer"] == "no" and o.get("text") and like(g["g"], grams(o["text"])) >= 0.4 for o in known.values()):
            continue   # by its words: the id changes when the oldest message leaves the 30 days
        if k and k["answer"] == "no" or k and not any(r["at"] > k["at"] for r in g["rows"]):
            continue   # refused: never asked again; a rule that is corrected again is asked again
        if len(days) >= 2:
            out.append((g["id"], len(g["rows"]), len(days), g["rows"][-1]["text"]))
    out += [h for h in answers() if h[0] not in known]
    asked = sum(k["at"][:10] == time.strftime("%Y-%m-%d") for k in known.values())
    return sorted(out, key=lambda x: -x[1])[:max(0, 5 - asked)]


def answers():
    """The same answer to the same kind of question in 3 productions: maybe a standing rule."""
    import lib
    gs = []
    for f in sorted(lib.PROJECTS.glob("*/project.json")):
        for x in load(f).get("asks", []):
            if x.get("answer"):
                w, a = words(x["q"]), " ".join(re.findall(r"\w+", x["answer"].lower()))
                g = next((g for g in gs if g["a"] == a and like(w, g["w"]) >= 0.5), None)
                if not g:
                    gs.append(g := {"w": w, "a": a, "q": x["q"], "said": x["answer"], "options": x["options"], "in": set(), "days": set()})
                g["in"].add(lib.code(f.parent))
                g["days"].add(x["at"][:10])
    return [("a-" + hashlib.sha256((g["q"] + g["a"]).encode()).hexdigest()[:6], len(g["in"]), len(g["days"]), f"{g['q']} [{g['options']}] -> {g['said']}") for g in gs if len(g["in"]) >= 3]


def habit(i, yes, said):
    h = next((h for h in habits() if h[0] == i), None)
    if not h:
        raise No(f"no such question {i}: learn.py habits")
    if not said:
        raise No("only the owner answers: --owner-said \"<their words>\"")
    r = teach(said if yes and len(said) > 15 else h[3], "owner", owner=True) if yes else "never asked again"
    with locked("habits"):
        d = read(HABITS, {})
        d[i] = {"answer": "yes" if yes else "no", "said": said, "text": h[3], "at": time.strftime("%Y-%m-%dT%H:%M:%S")}
        save(HABITS, d)
    return r


# ---- limits: learned time limits
FIRST, FLOOR, TOP = 7200, 600, 6 * 3600


def quantile(xs, q):
    xs = sorted(xs)
    p = (len(xs) - 1) * q
    a = math.floor(p)
    return xs[a] + (xs[min(a + 1, len(xs) - 1)] - xs[a]) * (p - a)


def calm(xs):
    """Without lone spikes: more than five middle deviations over the middle."""
    m = statistics.median(xs)
    d = max(statistics.median(abs(x - m) for x in xs), 0.05 * m)
    return [x for x in xs if x <= m + 5 * d]


def since_drift(xs):
    """Only the runs after the last lasting change of speed (CUSUM on logarithms): a new driver or model makes old times useless."""
    if len(xs) < 8:
        return xs
    l, start, i = [math.log(max(x, 0.01)) for x in xs], 0, 5
    while i < len(l):
        base = l[start:start + 5]
        m, s = statistics.mean(base), max(statistics.pstdev(base), 0.05)
        up = down = 0.0
        for j in range(start + 5, len(l)):
            z = max(-3, min(3, (l[j] - m) / s))   # one spike alone cannot trip it
            nu, nd = max(0, up + z - 0.5), max(0, down - z - 0.5)
            first = j if not (up or down) else first
            up, down = nu, nd
            if max(up, down) > 4.5 and j - first >= 2:   # one spike is no drift
                start = first
                break
        else:
            break
        i = start + 5
    return xs[start:]


def limit(tag, size=""):
    """Seconds after which a job of this kind hangs. Learned from its own runs, moved in small steps, put back when a change made it worse."""
    k = f"{tag}|{size}"
    rs = [r for r in rows(STATE / "jobs.jsonl") if r["tag"] == tag and r["size"] == size][-50:]
    good = [r["seconds"] for r in rs if r["ok"]]
    cut = [r for r in rs if not r["ok"] and str(r.get("error", "")).startswith("stopped after")]
    led = read(LIMITS, {})
    x = led.get(k)
    if not conf.get("learn.tune") or len(good) + len(cut) < 3:
        return x["value"] if x else FIRST
    if x and x["seen"] == [len(rs), rs[-1]["at"]]:
        return x["value"]   # nothing new
    old = x["value"] if x else None
    run = calm(since_drift(good)) if good else []
    if len(run) >= 3:
        want = quantile(run, 0.95) * 3 if len(run) >= 100 else quantile(run, 0.9) * 5   # few runs: more room
    else:
        want = old or FIRST
    want = min(max(want, FLOOR), TOP)
    x = x or {"value": want, "t": NOW(), "log": [], "frozen": False, "before": None}
    why = "" if old else "first value"
    stamp = time.strftime("%Y-%m-%dT%H:%M:%S", time.localtime(x["t"]))
    new = [r for r in rs if r["at"] > stamp]
    late = [r for r in new if r in cut]
    if old:
        hang = good and quantile(good, 0.99) < 0.1 * old   # normal runs are far below: a cut run hung, more time does not help
        if late and x["before"] and len(new) >= 5 and len(late) >= 2 and len(late) / len(new) > 2 * x["before"]["rate"]:
            x.update(value=x["before"]["value"], frozen=True, before=None, t=NOW())
            why = "put back: the change made more jobs stop"
        elif x["frozen"]:
            pass
        elif late and not hang:
            x.update(before=None, value=min(old * 1.5, TOP), t=NOW())
            why = "a job was stopped at the limit"
        elif NOW() - x["t"] > DAY and abs(want - old) > 0.1 * old:
            rate = len([r for r in rs if r in cut]) / len(rs)
            x.update(before={"value": old, "rate": rate}, value=min(max(want, old * 0.9), old * 1.25), t=NOW())
            why = "follows the measured times"
    x["seen"] = [len(rs), rs[-1]["at"]]
    if why:
        x["log"] = (x["log"] + [f"{time.strftime('%Y-%m-%d %H:%M')} {x['value']:.0f} s: {why}"])[-10:]
    with locked("limits"):
        led = read(LIMITS, {})
        led[k] = x
        save(LIMITS, led)
    return x["value"]


def prior(q, n=4):
    """What the kit already knows about a plan, so nobody starts from nothing or repeats a failed prompt."""
    import lib
    w, out = words(q), []
    def top(head, xs, least):
        """Share of the asked words that are found; a long text is not punished."""
        xs = sorted(((len(w & words(t)) / len(w), s) for t, s in xs), key=lambda x: -x[0])[:n]
        out.extend(f"{head} {s}" for k, s in xs if k >= least)
    if not w:
        return ""
    top("lesson", [(x["text"] + " " + x["about"], f"{x['id']} {'RULE' if proven(x) else 'seen'}: {x['text']}") for x in alive()], 0.25)
    top("asset", [(f"{d['text']} {d['id']}", f"{d['id']}@{v.name[1:].lstrip('0')}: {d['text'][:140]}") for v in lib.LIB.glob("*/*/v[0-9]*") if (v / "data.json").is_file() for d in [load(v / "data.json")]], 0.25)
    top("production", [(f"{d.get('name')} {d.get('idea')}", f"{d['name']} ({d.get('kind')}, {d.get('stage')}): {str(d.get('idea'))[:140]}") for f in lib.PROJECTS.glob("*/project.json") for d in [load(f)] if d.get("name")], 0.25)
    top("the owner answered", [(x["q"], f"{lib.code(f.parent)}: {x['q']} [{x['options']}] -> {x['answer']}") for f in lib.PROJECTS.glob("*/project.json") for x in load(f).get("asks", []) if x.get("answer")], 0.4)
    ok = {r["job"]: r["pass"] for r in rows(STATE / "verdicts.jsonl")}
    js = {r["prompt"]: r for r in rows(STATE / "jobs.jsonl") if r.get("prompt") and r.get("id") in ok}
    top("prompt", [(p, f"{'PASSED' if ok[r['id']] else 'FAILED'} {r['tag']} seed {r.get('seed')} {(r.get('made') or [''])[0]}: {' '.join(p.split())[:160]}") for p, r in js.items()], 0.4)
    return "\n".join(out)


def slow(tag, size=""):
    """Seconds after which a running job is worth a look: 1.8 times what nine of ten needed; None = unknown."""
    good = [r["seconds"] for r in rows(STATE / "jobs.jsonl") if r["tag"] == tag and r["size"] == size and r["ok"]][-50:]
    return quantile(calm(since_drift(good)), 0.9) * 1.8 if len(good) >= 5 else None


# ---- to do: what a review found in the kit
TODO = STATE / "todo.json"


def todos():
    return read(TODO, [])


def add_todo(what, where, by, must=False):
    """A finding of a review. The same words at the same place stand there once; a proved one that is found again is open again."""
    if len(what.split()) < 4 or not where or not by:
        raise No('todo add "<what is wrong -> smallest repair>" --where <file or place> --from <role>')
    with locked("todo"):
        xs = todos()
        x = next((x for x in xs if x["what"] == what and x["where"] == where), None)
        if x and x["state"] in ("proved", "dropped"):
            x.update(state="open", by="")
            x["log"].append(f"{time.strftime('%Y-%m-%d %H:%M')} {by}: found again")
        elif not x:
            xs.append(x := {"n": max((x["n"] for x in xs), default=0) + 1, "state": "open", "must": must, "where": where, "what": what, "from": by, "by": "", "log": [f"{time.strftime('%Y-%m-%d %H:%M')} {by}: found"]})
        save(TODO, xs)
    return x["n"]


def turn(n, state, text, by):
    """open -> fixed -> proved. Who repaired it does not prove it."""
    if not by or len(text.split()) < 2:
        raise No(f'todo {state} <n> "<what was done or seen>" --by <role>')
    with locked("todo"):
        xs = todos()
        x = next((x for x in xs if str(x["n"]) == str(n)), None)
        if not x:
            raise No(f"no point {n}: learn.py todo all")
        if state == "proved" and (x["state"] != "fixed" or x["by"] == by):
            raise No(f"{n} is {x['state']}: first todo fixed" if x["state"] != "fixed" else f"{by} repaired it: somebody else tries it and proves it")
        x["state"] = {"again": "open"}.get(state, state)
        if state == "fixed":
            x["by"] = by
        x["log"].append(f"{time.strftime('%Y-%m-%d %H:%M')} {by}: {state}: {text}")
        save(TODO, xs)
    return x


def left(xs=None):
    """How much is still to do, in one line; "" when nothing."""
    xs = todos() if xs is None else xs
    a, b = [x for x in xs if x["state"] == "open"], [x for x in xs if x["state"] == "fixed"]
    return f"kit to do: {len(a)} open ({sum(bool(x['must']) for x in a)} must), {len(b)} fixed and not yet proved: learn.py todo" if a or b else ""


# ---- memory: search in all records, and what a repair changed
def known(g, led):
    """The verdict about this issue: by its number, else, when its old signals are gone, by its words, as groups() joins them."""
    if g["id"] in led:
        return led[g["id"]]
    s, x = max(((like(g["words"], words(x["text"])) / (0.3 if x["about"] == g["about"] else 0.6), x) for x in led.values() if x.get("text")), key=lambda y: y[0], default=(0, None))
    return x if s >= 1 else None


def written():
    """[(time, where, text)] of everything somebody wrote down. A damaged file is left out: care.py health names it."""
    import gate, lib
    from story import stamp   # late: they import nearly everything
    out = []
    add = lambda t, where, *text: out.append((stamp(t), where, " ".join(" ".join(str(x) for x in text if x).split())))
    def safe(f, empty):
        try:
            return read(f, empty)
        except ValueError:
            return empty
    for x in safe(LESSONS, []):
        add(x.get("on"), f"lesson {x['id']}" + (" (the owner's)" if x.get("owner") else "") + (" retired" if x.get("retired") else ""), x["text"])
    text = {g["id"]: g["text"] for g in groups()}
    for i, x in safe(ISSUES, {}).items():
        add(x["t"], f"issue {i} {x['verdict']}", x.get("text") or text.get(i, ""), "->", x["what"])
    for x in safe(TODO, []):
        add(x["log"][-1][:16] if x.get("log") else 0, f"review {x['n']} {x['state']}", x["where"], x["what"])
    for x in rows(STATE / "owner.jsonl"):
        if x.get("by", "owner") == "owner":
            add(x["at"], "the owner wrote", x["text"])
    for x in rows(STATE / "mail.jsonl"):
        add(x["at"], f"mail {x['n']} {x['from']} to {x['to']}", x["text"])
    made = {r["id"]: Path((r.get("made") or ["?"])[0]).name for r in rows(STATE / "jobs.jsonl") if r.get("id")}
    for x in rows(STATE / "verdicts.jsonl"):
        if x.get("why"):
            add(x.get("at", 0), f"{made.get(x['job'], x['job'])} {'passed' if x['pass'] else 'refused'}", x["why"])
    for h in lib.PROJECTS.homes().values():
        n, d = lib.code(h), safe(h / "project.json", {})
        for x in d.get("decisions", []):
            add(x["on"], f"{n}: decided by {x['by']}", x["what"], "because", x["why"])
        for x in gate.rules(d):
            add(0, f"{n}: the owner's rule", x)
        for x in d.get("asks", []):
            add(x.get("answered") or x.get("at"), f"{n}: question {x['n']}", x["q"], f"[{x.get('options', '')}]", "->", x.get("answer") or "not answered yet")
        for x in d.get("faults", []):
            add(x.get("on") or x.get("at"), f"{n}: fault {x['n']}" + ("" if x.get("fixed") else " OPEN"), x["text"], x.get("proof") and f"-> {x['proof']}")
        for f in h.glob("notes/*.md"):
            for part in re.split(r"\n\s*\n|\n(?=[-*#])", f.read_text("utf-8", "replace")):
                if part.strip():
                    add(f.stat().st_mtime, f"{n}: notes/{f.name}", part)
    return out


def find(q, n=12):
    """At least half of the asked words must be there; the same words said twice stand there once."""
    w, hits = words(q), {}
    if not w:
        raise No("name two or three words that matter: learn.py find \"rain on glass\"")
    for t, where, text in written():
        k = len(w & words(f"{where} {text}")) / len(w)
        if k >= 0.5 and (k, t) > hits.get(text, (0, 0))[:2]:
            hits[text] = (k, t, where)
    out = []
    for text, (_, t, where) in sorted(hits.items(), key=lambda x: (-x[1][0], -x[1][1]))[:n]:
        at = max(0, min((i for x in w if (i := text.lower().find(x)) >= 0), default=0) - 60)
        cut = text if len(text) <= 260 else ("..." if at else "") + text[at:at + 260] + ("..." if len(text) > at + 260 else "")
        out.append(f"{time.strftime('%d %b %Y', time.localtime(t)) if t else 'no date'}  {where}: {cut}")
    return "\n".join(out)


def effect():
    """One line for each issue with a repair or a lesson. HOLDS: so many working days without it that chance would hardly do that (three times the usual distance)."""
    from story import stamp   # late
    day = lambda t: time.strftime("%Y-%m-%d", time.localtime(t))
    busy = {day(stamp(r["at"])) for r in rows(STATE / "jobs.jsonl")} | {day(r["t"]) for r in rows(SIGNALS)}
    led, out, met = read(ISSUES, {}), [], 0
    for g in groups():
        x = known(g, led)
        if not x or x["state"] != "fixed" and x["verdict"] != "lesson":
            continue
        met += 1
        old, new = [r["t"] for r in g["rows"] if r["t"] <= x["t"]], [r["t"] for r in g["rows"] if r["t"] > x["t"]]
        if not old:
            out.append(("DOES", f"DOES NOT HOLD: {g['id']} [{g['about']}] {g['text'][:90]} | came {len(new)} times since; how often before is lost with the old signals | {x['what'][:90]}"))
            continue
        was = len(old) / max(1, sum(day(old[0]) <= d <= day(x["t"]) for d in busy))
        since = sum(d > day(x["t"]) for d in busy)
        need = math.ceil(3 / was)
        if new:
            now = len(new) / max(1, since)
            word = "LESS OFTEN" if now < was / 2 else "DOES NOT HOLD"
        else:
            word = "HOLDS" if since >= need else f"TOO EARLY ({need - since} more working days)"
        out.append((word, f"{word}: {g['id']} [{g['about']}] {g['text'][:90]} | before {was:.1f} a working day, since then {len(new)} in {since} | {x['what'][:90]}"))
    order = ("DOES", "LESS", "TOO", "HOLDS")
    lost = sum(x["state"] == "fixed" or x["verdict"] == "lesson" for x in led.values()) - met
    return [t for _, t in sorted(out, key=lambda x: order.index(re.match(r"[A-Z]+", x[0])[0]))] + ([f"{lost} more repairs and lessons cannot be measured: the signals they answer are gone"] if lost > 0 else [])


# ---- command line: verbs
def main(a):
    val = lambda k: a[a.index(k) + 1] if k in a[:-1] else None
    about, said, rest = val("--about"), val("--owner-said"), val("--rest")
    v, r = (a[0] if a else ""), [x for i, x in enumerate(a) if i and not x.startswith("--") and a[i - 1] not in ("--about", "--owner-said")]
    if v == "todo":
        w = [x for i, x in enumerate(a) if i and not x.startswith("--") and a[i - 1] not in ("--where", "--from", "--by")]
        if w[:1] == ["add"] and len(w) == 2:
            print(f"point {add_todo(w[1], val('--where'), val('--from'), '--must' in a)}")
        elif len(w) == 3 and w[0] in ("fixed", "proved", "again", "drop"):
            x = turn(w[1], {"drop": "dropped"}.get(w[0], w[0]), w[2], val("--by"))
            print(f"point {x['n']} is {x['state']}")
        elif not w or w == ["all"]:
            xs = [x for x in todos() if w or x["state"] in ("open", "fixed")]
            print("\n".join(f"{x['n']} {x['state']}{' MUST' if x['must'] else ''} · {x['where']} · {x['what'][:200]}" for x in sorted(xs, key=lambda x: (x["state"] != "open", not x["must"], x["n"]))) or "nothing to do")
            print(left(xs))
        elif len(w) == 1 and w[0].isdigit() and (x := next((x for x in todos() if str(x["n"]) == w[0]), None)):
            print(f"{x['n']} {x['state']} · {x['where']}\n{x['what']}", *x["log"], sep="\n")
        else:
            raise No("todo | todo all | todo <n> | todo add|fixed|proved|again|drop ..: learn.py without arguments")
    elif v == "signal" and len(r) == 2:
        if SAME.get(r[0], r[0]) not in KINDS:
            raise No(f"kinds: {' '.join(KINDS)}")
        print(signal(r[0], r[1], about or "general") or "signals are off (conf.py learn.signals)")
    elif v == "digest" and len(r) < 2:
        print(digest(int(r[0]) if r else 12) or "no open issue")
    elif v == "judge" and len(r) == 3 and r[1] in ("fix", "lesson", "study", "reject"):
        print(decide(r[0], "judged", r[1], r[2]) or f"{r[0]}: {r[1]}")
    elif v == "fixed" and len(r) == 2:
        decide(r[0], "fixed", "fix", r[1])
        print(r[0], "fixed; it opens again when it comes back")
    elif v == "retro" and r in (["done"], ["done", rest]):
        q = issues()
        if big := [g["id"] for s, g, _ in q if s == "again" or g["weight"] >= HEAVY]:
            raise No(f"{len(big)} heavy or returned issues have no verdict: {', '.join(big[:12])}. learn.py judge <id> fix|lesson|study|reject \"<what, or why nothing>\"")
        if q and not rest:
            raise No(f"{len(q)} small issues are open: judge them, or say why they can wait: retro done --rest \"<why>\"")
        save(STATE / "retro.json", {"t": NOW(), "rest": rest or "", "open": len(q)})
    elif v == "cue" and len(r) == 2:
        cue(*r)
    elif v == "retire" and len(r) == 2:
        retire(*r)
    elif v == "tidy" and not r:
        print("\n".join(tidy()) or "nothing to tidy")
    elif v == "habits" and not r:
        print("\n".join(f"{i} said {n}x on {d} days: {t}" for i, n, d, t in habits()) or "nothing repeated")
    elif v == "habit" and len(r) == 2 and r[1] in ("yes", "no"):
        print(habit(r[0], r[1] == "yes", said))
    elif v == "prior" and len(r) == 1:
        print(prior(r[0]) or "nothing like it yet")
    elif v == "find" and len(r) in (1, 2) and (len(r) == 1 or r[1].isdigit()):
        print(find(r[0], int(r[1]) if len(r) == 2 else 12) or "nobody wrote anything down about it")
    elif v == "effect" and not r:
        print("\n".join(effect()) or "no repair and no lesson from an issue yet")
    elif v == "limits" and not r:
        print("\n".join(f"{k}: {x['value']:.0f} s{' (frozen)' if x['frozen'] else ''}\n  " + "\n  ".join(x["log"]) for k, x in sorted(read(LIMITS, {}).items())) or "nothing learned yet")
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except No as e:
        print("NO:", e)
        sys.exit(1)
