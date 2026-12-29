"""mail: messages between agents and events for bossy. They reach an agent by themselves, after its next tool call.
Usage: python -X utf8 mail.py send <to> "<text>" --from <who> [--project P] [--kind note|order|question|blocked|handoff|done]
           to: bossy, crew (everyone at work on that project), or a role (scripty arty inky posty panely camy toony echoy soundy tuney fxy cutty picky matchy righty rechy kitty reversy revy)
           who may write to whom: owner.py talk [<role>]. A question waits for its answer:
       python -X utf8 mail.py answer <number> "<text>" --from <who>      goes back to the one who asked
       python -X utf8 mail.py open                     questions nobody has answered yet
       python -X utf8 mail.py inbox <reader>           unread ones, then they count as read
       python -X utf8 mail.py wait [--minutes 55]      bossy, in the background: ends when something arrives, which wakes the session
       python -X utf8 mail.py log [n]                  the last ones, read or not
Events the kit sends itself: a job failed, the queue is empty, an asset has a new version, a setting changed, downloads ended.
Files: .state/: mail.jsonl, mail-seen.json, wait.json, quiet.json, gone.txt.
Exit codes: 0 ok (wait: something came), 1 nothing or refused, 2 usage."""
import json, os, re, sys, time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib import broken, kept, No, PROJECTS, ROOT, Watch, lines, load, locked, save, swap, who as called, crew_args   # noqa: E402

STATE = Path(os.environ.get("MEDIA_STATE", ROOT / ".claude" / ".state"))
WAIT = STATE / "wait.json"
ON = STATE / "context"   # <agent id>.on: the productions an agent works for
BOX, SEEN = STATE / "mail.jsonl", STATE / "mail-seen.json"
ROLES = ("bossy", "scripty", "arty", "inky", "posty", "panely", "camy", "toony", "echoy", "soundy", "tuney", "fxy", "cutty", "picky", "matchy", "righty", "kitty", "rechy", "revy", "reversy")
KINDS = ("note", "order", "question", "blocked", "handoff", "done", "answer", "event")
KEEP = 12 * 3600   # an older message to a role is history: a new agent does not get it


def rows():
    """The messages, old ones with the present names."""
    return [{**r, "to": called(r.get("to")), "from": called(r.get("from"))} for r in lines(BOX)]


def works(agent):
    f = ON / f"{re.sub(r'[^A-Za-z0-9-]', '', str(agent))}.on"
    return f.read_text("utf-8").split() if f.is_file() else []


def waiting():
    """Questions without an answer, not older than KEEP."""
    rs = rows()
    said = {r.get("re") for r in rs}
    return [r for r in rs if r["kind"] in ("question", "blocked") and r["n"] not in said and time.time() - r["at"] < KEEP]


def answer(n, text, me):
    """To the one who asked; from the one who was asked, or bossy for them."""
    q = next((r for r in rows() if r["n"] == n and r["kind"] in ("question", "blocked")), None)
    if not q:
        raise No(f"message {n} is no question: mail.py open")
    if role_of(me) not in (q["to"], "bossy"):
        raise No(f"question {n} went to {q['to']}: only {q['to']} or bossy answers it")
    if role_of(q["from"]) not in ROLES:
        raise No(f"{q['from']} has no inbox")
    return send(role_of(q["from"]), text, me, q["project"], "answer", n), role_of(q["from"])


role_of = lambda t: called(re.sub(r"-\d+$", "", str(t or "")))


def send(to, text, who, project="", kind="note", re_=0):
    if to not in (*ROLES, "crew") or kind not in KINDS or not text.strip() or not who:
        raise No(f"send <{'|'.join(ROLES)}> \"<text>\" --from <who> [--kind {'|'.join(KINDS[:-1])}]")
    import owner   # late: it needs the operations' scripts
    if w := owner.letter(role_of(who), to, kind, bool(re_), owner.PROJECTS / project if project else None):
        raise No(w)
    with locked("mail"):
        all_ = lines(BOX)   # as they were written
        r = {"n": all_[-1]["n"] + 1 if all_ else 1, "at": time.time(), "to": to, "from": who, "project": project, "kind": kind, "text": text.strip()[:1500], **({"re": re_} if re_ else {})}
        BOX.parent.mkdir(parents=True, exist_ok=True)
        if BOX.exists() and BOX.stat().st_size > 1e6:   # every tool call reads this file
            swap(BOX, "".join(json.dumps(x, ensure_ascii=False) + "\n" for x in all_[-300:]))
        with BOX.open("a", encoding="utf-8") as h:
            h.write(broken(BOX) + json.dumps(r, ensure_ascii=False) + "\n")
    return r["n"]


def event(text, project="", to="bossy"):
    """Never stops the work that reports it."""
    try:
        send(to, text, "kit", project, "event")
    except (No, OSError, ValueError):
        pass


def unread(role, reader=None, take=True, upto=None):
    """New messages for the role. Each reader (an agent's own id) has its own mark; bossy has one for all sessions."""
    if not BOX.exists() or role not in ROLES:
        return []
    reader = reader or role
    with locked("mail"):
        seen = {called(k): v for k, v in kept(SEEN, {}).items()}
        last = seen.get(reader, seen.get(role, [0]) if role == "bossy" else [0])[0]   # a side session starts where bossy is and takes nothing away
        on = works(reader)
        mine = lambda r: r["to"] == role or r["to"] == "crew" and role != "bossy" and (not r["project"] or not on or r["project"] in on)
        out = [r for r in rows() if r["n"] > last and (upto is None or r["n"] <= upto) and mine(r) and (role == "bossy" or time.time() - r["at"] < KEEP)]
        if out and take:
            seen[reader] = [out[-1]["n"], time.time()]
            save(SEEN, {k: v for k, v in seen.items() if k in ROLES or time.time() - v[1] < 7 * 86400})
    return out


def quiet():
    """One event for each agent that stopped without a report: its session ended, it hangs, or it was cut off."""
    import render, studio   # late: they need mail
    g, w = render.gone(), STATE / "gone.txt"
    if not g:
        w.unlink(missing_ok=True)
    elif not w.exists():
        w.write_text(g)
        event(g + (": a job was cut in the middle, ask the owner once, then render.py start --owner-said" if render.cut() else ": render.py start"))
    for q in waiting():   # asked, and no word for 20 minutes
        if q["to"] not in ("bossy", "crew") and time.time() - q["at"] > 1200 and not any(r["kind"] == "event" and r["text"].startswith(f"question {q['n']} ") for r in rows()):
            event(f"question {q['n']} of {q['from']} to {q['to']} has no answer for 20 min: start a {q['to']} or answer it (mail.py answer {q['n']}): {q['text'][:200]}", q["project"])
    f = STATE / "quiet.json"
    told = [[called(x[0]), *x[1:]] for x in kept(f, [])]
    for role, task, state, minutes, last in studio.crew():
        at = time.time() - minutes * 60   # of its last step: the same agent can die twice
        if (state == "cut" or state == "stopped" and minutes >= 20 or state == "waits" and minutes >= 45 and not render.busy()) and not any(x[:2] == [role, task] and (len(x) < 3 or abs(x[2] - at) < 90) for x in told):
            told.append([role, task, at])
            save(f, told[-50:])
            event(f"{role} was CUT OFF in '{task}': {last}. It gave no report: go on later or with another model, from studio.py handover {role}" if state == "cut" else f"{role} has been silent for {minutes:.0f} min in '{task}', last step: {last}. ROUTER Events: agent stopped")


def text(rs):
    out = [f"[{r['kind']}{' ' + str(r['n']) if r['kind'] in ('question', 'blocked') else ' to your ' + str(r['re']) if r.get('re') else ''} from {r['from']}{' about ' + r['project'] if r['project'] else ''}, {max(0, time.time() - r['at']) / 60:.0f} min ago] {r['text']}" for r in rs[-12:]]
    return (f"({len(rs) - 12} older ones: mail.py log)\n" if len(rs) > 12 else "") + "\n".join(out)


def main(a):
    o = {}
    for k in ("--from", "--project", "--kind", "--minutes"):
        if k in a[:-1]:
            i = a.index(k)
            o[k] = a[i + 1]
            del a[i:i + 2]
    if len(a) > 1 and a[0] in ("send", "inbox"):
        a[1] = called(a[1])
    if len(a) == 3 and a[0] in ("send", "answer") and role_of(o.get("--from")) not in ROLES:
        raise No(f"--from <{'|'.join(ROLES)}>")
    if len(a) == 3 and a[0] == "answer" and a[1].isdigit():
        print("sent %d to %s" % answer(int(a[1]), a[2], o["--from"]))
    elif a == ["open"]:
        print("\n".join(f"{r['n']} {r['from']} -> {r['to']}, {(time.time() - r['at']) / 60:.0f} min: {r['text'][:200]}" for r in waiting()) or "every question has its answer")
    elif len(a) == 3 and a[0] == "send":
        if o.get("--project") and not (PROJECTS / o["--project"]).is_dir():
            raise No(f"no production {o['--project']}")
        if o.get("--kind") == "order" and not o.get("--project") and role_of(o["--from"]) != "bossy":
            raise No("an order needs --project: each work has one who directs it")
        n = send(a[1], a[2], o.get("--from"), o.get("--project", ""), o.get("--kind", "note"))
        import studio   # late: it needs mail
        if a[1] not in ("bossy", "crew") and not any(r == a[1] and s == "working" for r, _, s, _, _ in studio.crew(1)):
            if not any(r["kind"] == "event" and f"waits for a {a[1]}," in r["text"] and time.time() - r["at"] < 1800 for r in rows()[-60:]):
                event(f"message {n} from {o.get('--from')} waits for a {a[1]}, and none works now: start one or answer yourself: {a[2][:200]}", o.get("--project", ""))
            print(f"sent {n}, but no {a[1]} works now: bossy is told. Do not wait for an answer, go on with what does not need it")
        else:
            print("sent", n)
    elif len(a) == 2 and a[0] == "inbox" and re.split(r"-\d", a[1])[0] in ROLES:
        rs = unread(re.split(r"-\d", a[1])[0], a[1])
        print(text(rs) or "nothing new")
        return 0 if rs else 1
    elif a == ["wait"]:
        import render
        me = {"pid": os.getpid(), "born": render.born(os.getpid())}
        save(WAIT, me)
        asked = 0
        end, w = time.time() + float(o.get("--minutes", 55)) * 60, Watch(STATE)
        while time.time() < end:
            if load(WAIT) != me:
                print("another, newer wait gets the events now: do not start this one again")
                return 1
            if rs := unread("bossy", take=False):   # a burst is one waking: 15 quiet seconds, one minute at most; what is broken or blocked comes at once
                t0, n = time.time(), 0
                while n != len(rs) and time.time() - t0 < 60 and not os.environ.get("MEDIA_NOWAIT") and not any(r["kind"] in ("blocked", "question") or re.search(r"\bfailed\b|stopped|CUT OFF", r["text"]) for r in rs):
                    n = len(rs)
                    time.sleep(15)
                    rs = unread("bossy", take=False)
                print(text(rs), flush=True)
                unread("bossy", upto=rs[-1]["n"])   # counted as read only after it was told
                return 0
            if time.time() - asked > 60:
                asked = time.time()
                quiet()
                continue   # it may have found something
            w.wait(max(0.1, min(end - time.time(), 60)))
        print("nothing came")
        return 1
    elif a and a[0] == "log":
        print("\n".join(f"{time.strftime('%d %b %H:%M', time.localtime(r['at']))} {r['from']} -> {r['to']} [{r['kind']}] {r['text'][:200]}" for r in rows()[-int(a[1]) if len(a) > 1 else -20:]) or "no messages")
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(crew_args(sys.argv[1:])))
    except No as e:
        import learn
        learn.refused(e)
        sys.exit(1)
