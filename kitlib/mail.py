"""mail: messages between agents and events for bossy. They reach an agent by themselves, after its next tool call.
Usage: python -X utf8 mail.py send <to> "<text>" --from <who> [--project P] [--kind note|question|blocked|handoff|done]
           to: bossy, crew (everyone at work on that project), or a role (scripty arty inky posty panely camy toony echoy soundy tuney fxy cutty picky matchy righty kitty rechy)
       python -X utf8 mail.py inbox <reader>           unread ones, then they count as read
       python -X utf8 mail.py wait [--minutes 55]      bossy, in the background: ends when something arrives, which wakes the session
       python -X utf8 mail.py log [n]                  the last ones, read or not
Events the kit sends itself: a job failed, the queue is empty, an asset has a new version, a setting changed, downloads ended.
Files: .state/: mail.jsonl, mail-seen.json, wait.json, quiet.json, gone.txt.
Exit codes: 0 ok (wait: something came), 1 nothing or refused, 2 usage."""
import json, os, re, sys, time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib import No, ROOT, Watch, lines, load, locked, save, who as called, crew_args   # noqa: E402

STATE = Path(os.environ.get("MEDIA_STATE", ROOT / ".claude" / ".state"))
WAIT = STATE / "wait.json"
ON = STATE / "context"   # <agent id>.on: the productions an agent works for
BOX, SEEN = STATE / "mail.jsonl", STATE / "mail-seen.json"
ROLES = ("bossy", "scripty", "arty", "inky", "posty", "panely", "camy", "toony", "echoy", "soundy", "tuney", "fxy", "cutty", "picky", "matchy", "righty", "kitty", "rechy", "revy", "reversy")
KINDS = ("note", "question", "blocked", "handoff", "done", "event")
KEEP = 12 * 3600   # an older message to a role is history: a new agent does not get it


def rows():
    """The messages, old ones with the present names."""
    return [{**r, "to": called(r.get("to")), "from": called(r.get("from"))} for r in lines(BOX)]


def works(agent):
    f = ON / f"{re.sub(r'[^A-Za-z0-9-]', '', str(agent))}.on"
    return f.read_text("utf-8").split() if f.is_file() else []


def send(to, text, who, project="", kind="note"):
    if to not in (*ROLES, "crew") or kind not in KINDS or not text.strip() or not who:
        raise No(f"send <{'|'.join(ROLES)}> \"<text>\" --from <who> [--kind {'|'.join(KINDS[:-1])}]")
    with locked("mail"):
        all_ = lines(BOX)   # as they were written
        r = {"n": all_[-1]["n"] + 1 if all_ else 1, "at": time.time(), "to": to, "from": who, "project": project, "kind": kind, "text": text.strip()[:1500]}
        BOX.parent.mkdir(parents=True, exist_ok=True)
        if BOX.exists() and BOX.stat().st_size > 1e6:   # every tool call reads this file
            BOX.write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in all_[-300:]), "utf-8")
        with BOX.open("a", encoding="utf-8") as h:
            h.write(json.dumps(r, ensure_ascii=False) + "\n")
    return r["n"]


def event(text, project="", to="bossy"):
    """Never stops the work that reports it."""
    try:
        send(to, text, "kit", project, "event")
    except (No, OSError, ValueError):
        pass


def unread(role, reader=None, take=True):
    """New messages for the role. Each reader (an agent's own id) has its own mark; bossy has one for all sessions."""
    if not BOX.exists() or role not in ROLES:
        return []
    reader = reader or role
    with locked("mail"):
        seen = {called(k): v for k, v in load(SEEN).items()} if SEEN.exists() else {}
        last = seen.get(reader, seen.get(role, [0]) if role == "bossy" else [0])[0]   # a side session starts where bossy is and takes nothing away
        on = works(reader)
        mine = lambda r: r["to"] == role or r["to"] == "crew" and role != "bossy" and (not r["project"] or not on or r["project"] in on)
        out = [r for r in rows() if r["n"] > last and mine(r) and (role == "bossy" or time.time() - r["at"] < KEEP)]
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
        event(g + ": ask the owner once, then render.py start --owner-said")
    f = STATE / "quiet.json"
    told = [[called(r), t] for r, t in load(f)] if f.exists() else []
    for role, task, state, minutes, last in studio.crew():
        if (state == "cut" or state == "stopped" and minutes >= 20) and [role, task] not in told:
            told.append([role, task])
            save(f, told[-50:])
            event(f"{role} was CUT OFF in '{task}': {last}. It gave no report: go on later or with another model, from studio.py handover {role}" if state == "cut" else f"{role} has been silent for {minutes:.0f} min in '{task}', last step: {last}. ROUTER Events: agent stopped")


def text(rs):
    out = [f"[{r['kind']} from {r['from']}{' about ' + r['project'] if r['project'] else ''}, {max(0, time.time() - r['at']) / 60:.0f} min ago] {r['text']}" for r in rs[-12:]]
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
    if len(a) == 3 and a[0] == "send":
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
                unread("bossy")   # counted as read only after it was told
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
