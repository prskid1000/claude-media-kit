"""studio: the state of every production on disk, so work goes on after a restart or a compaction. Also lessons, time estimates and the hooks.
Usage: python -X utf8 studio.py new <kind> <name> "<idea in the owner's words>"      kinds: film series episode short anime manga song other
       studio.py status [name]        stage, approvals, open faults, next step
       studio.py stage <name> <stage> ["<next step>"]
       studio.py approve <name> <gate> --owner-said "<their words>"      gates: script design storyboard rough final
       studio.py mode <name> full|main|final|crew      gates that wait for the owner: all, or script design storyboard final, or only final, or none (the crew decides; needs --owner-said unless approval.mode is crew)
       studio.py pin <name> <asset id>@<version> ...
       studio.py fault <name> "<shot: what is wrong>" | fixed <name> <number>
       studio.py ask <name> "<question>" --options "A ...; B ..." --recommend A [--blocks s03,s04] [--from <your role>]     a question for the owner; only these shots wait
       studio.py answer <name> <number> --owner-said "<their words>"
       studio.py split <name> <shot or page> "<yes/no question>" [--owner]      two judges disagree: opens a discussion. --owner: taste, rights or money, no vote decides it
       studio.py say <name> <number> <role> yes|no|unsure "<evidence with second or place>"     prints whose turn it is. A second or third critic is critic-2, critic-3
       studio.py splits [name]      open discussions and what is missing
       studio.py rule <name> "<the owner's words>"     counts for this whole production, every agent sees it at the start; fix every shot it touches
       studio.py claim <name> <shot or page> <agent> ["<last step, file, next step>"] [--resume] | release <name> <shot or page>     so two agents never do the same thing
       studio.py learn "<what happened -> what to do>" --about <topic>    a lesson, unproven until counted
       studio.py count <lesson id> with|without worked|failed             evidence; the owner's word proves at once: count <id> owner
       studio.py lessons [topic]      proven ones first
       studio.py estimate <tag> [size] [times]     from this PC's own jobs
       studio.py stop [name] | go [name] --owner-said "<their words>"      the owner's stop word for everything or one production, and the way back
       studio.py find "<words>"     what was said in earlier sessions, after a compaction or a restart
       studio.py handover <role or words of its task>     order, files, commands and last words of the last agent of that role: for the one that takes over its work
       studio.py crew          which agents work now, on what, and their last step
       studio.py hook start|before|after|guard|owner|tool|failed|stop     (settings.json)
Exit codes: 0 ok, 1 refused, 2 usage (guard: 2 = blocked)."""
import hashlib, json, os, re, statistics, sys, time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib import No, PROJECTS, ROOT, heard, lines, load, locked, mask, save, version, yes   # noqa: E402

STATE = Path(os.environ.get("MEDIA_STATE", ROOT / ".claude" / ".state"))
OFF = {"full": [], "main": ["rough"], "final": ["script", "design", "storyboard", "rough"], "crew": ["script", "design", "storyboard", "rough", "final"]}   # gates each mode skips
GATES = ("script", "design", "storyboard", "rough", "final")
KINDS = ("film", "series", "episode", "short", "anime", "manga", "song", "other")


def file(n):
    p = PROJECTS / n / "project.json"
    if not p.exists():
        raise No(f"no project {n}: {', '.join(x.parent.name for x in PROJECTS.glob('*/project.json')) or 'none yet'}")
    return p


def edit(n, fn):
    with locked("project-" + n):
        d = load(file(n))
        fn(d)
        d["touched"] = time.strftime("%Y-%m-%dT%H:%M:%S")
        save(file(n), d)


def content(n, gate):
    """What the owner said yes to, as one number: changed content is not what they approved."""
    h, d = PROJECTS / n, load(file(n))
    skip = ("take", "seen", "seen_by", "seed", "passed", "still", "end", "from", "art", "focus")
    def bare(x):
        return {k: bare(v) for k, v in x.items() if k not in skip} if isinstance(x, dict) else [bare(v) for v in x] if isinstance(x, list) else x
    if gate == "design":
        x = d["assets"]
    elif gate == "storyboard":
        x = [bare(load(f)) for k in ("shots", "pages") for f in sorted((h / k).glob("*.json"))]
    else:
        fs = [h / "script.md"] if gate == "script" else sorted([*h.glob("*.json"), *h.glob("pages/*.json")])
        x = [f.read_text("utf-8") for f in fs if f.is_file() and f.name != "project.json"]
    return hashlib.sha256(json.dumps(x, sort_keys=True).encode()).hexdigest()[:12] if x else ""


def record(f, cap=1500):
    """What an agent was asked and what it did, from its own log: for the one that takes over, or itself after a compaction."""
    brief, files, cmds, last = "", [], [], ""
    for r in lines(f):
        c = (r.get("message") or {}).get("content")
        bs = [{"type": "text", "text": c}] if isinstance(c, str) else [b for b in c or [] if isinstance(b, dict)]
        for b in bs:
            if b.get("type") == "text" and b.get("text", "").strip():
                if r.get("type") == "user" and not brief:
                    brief = b["text"]
                elif r.get("type") == "assistant":
                    last = b["text"]
            elif b.get("type") == "tool_use":
                i = b.get("input") or {}
                if b.get("name") in ("Write", "Edit") and i.get("file_path") not in files:
                    files.append(i.get("file_path"))
                elif i.get("command"):
                    cmds.append(" ".join(str(i["command"]).split())[:200])
    return mask(f"Its order: {brief[:cap]}\nFiles it wrote: {', '.join(map(str, files[-20:])) or 'none'}\nIts last commands:\n" + "\n".join(cmds[-6:]) + f"\nIts last words: {last[-800:]}")


def sessions(home=None, hours=24 * 14):
    """Claude Code's logs of the sessions that work with this kit: those opened in this folder, and those opened above it that name the kit."""
    base, slug = Path(home or Path.home() / ".claude" / "projects"), lambda p: re.sub(r"[^A-Za-z0-9]", "-", str(p))
    out, names = list((base / slug(ROOT)).glob("*.jsonl")), [n.encode() for n in (f"{ROOT.as_posix()}/.claude", str(ROOT / ".claude").replace("\\", "\\\\"))]
    for f in (f for p in ROOT.parents for f in (base / slug(p)).glob("*.jsonl")):
        if time.time() - f.stat().st_mtime < hours * 3600:
            with f.open("rb") as h:
                h.seek(max(0, f.stat().st_size - 3000000))
                t = h.read()
            if any(n in t for n in names):
                out.append(f)
    return out


def agents(home=None, hours=24 * 14):
    base = Path(home or Path.home() / ".claude" / "projects") / re.sub(r"[^A-Za-z0-9]", "-", str(ROOT))
    fs = {*base.glob("*/subagents/agent-*.jsonl"), *(g for f in sessions(home, hours) for g in (f.with_suffix("") / "subagents").glob("agent-*.jsonl"))}
    return sorted(fs, key=lambda f: -f.stat().st_mtime)


def handover(role, home=None):
    ms = [(f, load(m)) for f in agents(home)[:120] if (m := f.with_name(f.stem + ".meta.json")).exists()]
    for f, m in [x for x in ms if x[1].get("agentType") == role] or [x for x in ms if role.lower() in str(x[1].get("description", "")).lower()]:
        return f"{role}, last seen {(time.time() - f.stat().st_mtime) / 60:.0f} min ago, '{m.get('description', '')}'\n{record(f, 6000)}"
    raise No(f"no log of a {role}")


def dead(who):
    """The logs of this role exist and none of them works any more."""
    s = [s for a, _, s, _, _ in crew() if a == re.split(r"-\d", who)[0]]
    return bool(s) and "working" not in s


def claim(n, item, who, note="", resume=False):
    """One agent per shot, page or scene. A claim older than 6 hours, or of an agent that is gone, is dead."""
    def fn(d):
        w = d.setdefault("working", {})
        h = w.get(item)
        fresh = h and time.time() - h["at"] < 6 * 3600
        if fresh and h["by"] == who and not note and not resume:
            raise No(f"{item} is claimed by a {who} already. That is you: --resume, or give your last step. You are a second one: take other work, or claim as {who}-2")
        if fresh and h["by"] != who and not (time.time() - h["at"] > 900 and dead(h["by"])):
            raise No(f"{item} belongs to {h['by']} since {(time.time() - h['at']) / 60:.0f} min: take other work")
        w[item] = {"by": who, "at": time.time(), "note": note or (h or {}).get("note", "")}
    edit(n, fn)


def new(kind, n, idea):
    if kind not in KINDS or not re.fullmatch(r"[a-z0-9][a-z0-9-]*", n):
        raise No(f"new <{'|'.join(KINDS)}> <name-in-lower-case> \"<idea>\"")
    if (PROJECTS / n).exists():
        raise No(f"{n} exists")
    save(PROJECTS / n / "project.json", {"name": n, "kind": kind, "idea": idea, "stage": "brief", "next": "write the brief", "gates_off": OFF[conf.get("approval.mode")], "approved": {},
                                         "assets": {}, "faults": [], "touched": time.strftime("%Y-%m-%dT%H:%M:%S")})


def line(d):
    ok = [g for g in GATES if g in d["approved"]]
    wait = [g for g in GATES if g not in d["approved"] and g not in d["gates_off"]]
    f = [x for x in d["faults"] if not x["fixed"]]
    was = lambda g: d["approved"][g].get("of")
    ok = [g + (" (CHANGED since the owner's yes: show it again)" if was(g) and was(g) != content(d["name"], g) else "") + (" (words not found in the owner's messages)" if d["approved"][g].get("unconfirmed") else "") for g in ok]
    return (f"{d['name']} ({d['kind']}) stage {d['stage']} | approved: {', '.join(ok) or 'nothing'} | waits for the owner's yes: {', '.join(wait) or 'nothing'}"
            + (f" | the owner lets these gates pass: {', '.join(d['gates_off'])}" if d["gates_off"] else "") + "\n"
            f"  next: {d['next']}" + "".join(f"\n  OWNER'S RULE: {x}" for x in d.get("rules", [])) + "".join(f"\n  ANSWERED {x['n']}: {x['q']} [{x['options']}] -> {x['answer']}" for x in [x for x in d.get("asks", []) if x.get("answer")][-6:]) + "".join(f"\n  ASK {x['n']}: {x['q']} [{x['options']}] recommended: {x['recommend']}" + (f", waits: {', '.join(x['blocks'])}" if x["blocks"] else "") for x in d.get("asks", []) if not x.get("answer")) + "".join(f"\n  {i}: {w['by']} works on it" + (f" ({w['note']})" if w.get('note') else '') for i, w in d.get("working", {}).items() if time.time() - w["at"] < 6 * 3600) + "".join(f"\n  fault {x['n']}: {x['text']}" for x in f[:6]))


def status(n=None, few=5):
    ps = [file(n)] if n else sorted(PROJECTS.glob("*/project.json"), key=lambda p: -p.stat().st_mtime)[:few]
    return "\n".join(line(load(p)) for p in ps)


def show(topic=None):
    xs = [x for x in learn.alive() if not topic or topic.lower() in x["about"].lower()]
    xs.sort(key=lambda x: (not learn.proven(x), -x.get("hits", 1), -x["id"]))
    return "\n".join(f"{x['id']} [{x['about']}] {'RULE' if learn.proven(x) else 'maybe'} {x['text']}" + ("" if x["owner"] else f" (with {x['with'][0]}/{sum(x['with'])}, without {x['without'][0]}/{sum(x['without'])})") for x in xs[:30])


def estimate(tag, size=None, times=1):
    rows = [r for r in lines(STATE / "jobs.jsonl") if r["tag"] == tag and r["ok"] and (not size or r["size"] == size)][-30:]
    if not rows:
        return f"{tag} {size or ''}: never measured on this PC, no estimate"
    m = statistics.median(r["seconds"] for r in rows)
    return f"{tag} {size or 'any size'}: {m:.0f} s each (middle of {len(rows)}), {times} = {m * times / 60:.0f} min, peak {max(r['peak_mb'] for r in rows)} MB"


# ---- hooks
KEEP = """The summary must hold, word for word where it is short:
- every owner request, correction and yes/no that still counts;
- the project name, its stage, the shot or page in work, and the next step;
- approvals given and gates still open; asset ids with versions;
- running jobs and agents (id, purpose); what failed and what worked instead.
Leave out: file contents, logs, prompts and pictures: they are on disk (studio.py status, takes/, jobs.jsonl)."""


def owner_said(j):
    """Every message of the owner, word for word, so a correction outlives a compaction and /learny can count repeats."""
    t = str(j.get("prompt") or "").strip()
    if not conf.get("learn.owner") or not t or t.startswith(("<task-notification", "<system-reminder", "[SYSTEM NOTIFICATION")):
        return
    with locked("owner"):
        with (STATE / "owner.jsonl").open("a", encoding="utf-8") as h:
            h.write(json.dumps({"at": time.strftime("%Y-%m-%dT%H:%M:%S"), "session": j.get("session_id", ""), "by": "brief" if os.environ.get("CLAUDE_CODE_ENTRYPOINT", "").startswith("sdk") else "owner", "text": mask(t)[:4000]}, ensure_ascii=False) + "\n")


def owner_last(session, cap=5000):
    """The newest messages of this session that fit, oldest first."""
    rows = lines(STATE / "owner.jsonl")
    out, n = [], 0
    for r in reversed([r for r in rows if r["session"] == session]):
        n += len(r["text"])
        if n > cap:
            break
        out.append("- " + r["text"])
    return "\n".join(reversed(out))


EVERY = 50000   # tokens between two reminders; the first: conf context.first


def find(q, home=None, n=12):
    """Lines of this folder's sessions that hold all the words, newest first."""
    w, out = q.lower().split(), []
    def said(b):
        k = b.get("type")
        return b.get("text", "") if k == "text" else json.dumps(b.get("input"), ensure_ascii=False) if k == "tool_use" else (b["content"] if isinstance(b.get("content"), str) else " ".join(x.get("text", "") for x in b.get("content") or [] if isinstance(x, dict))) if k == "tool_result" else ""
    for f in sorted([*sessions(home), *agents(home)], key=lambda f: -f.stat().st_mtime)[:40]:
        for r in reversed(lines(f)):
            c = (r.get("message") or {}).get("content") if r.get("type") in ("user", "assistant") else None
            for t in [c] if isinstance(c, str) else [said(b) for b in c or [] if isinstance(b, dict)]:
                if w and all(x in t.lower() for x in w):
                    i = max(0, t.lower().index(w[0]) - 80)
                    out.append(f"{str(r.get('timestamp'))[:16]} {f.stem[:8]} {'agent' if f.stem.startswith('agent-') else 'owner, brief or result' if r['type'] == 'user' else 'claude'}: {mask(' '.join(t[i:i + 300].split()))}")
            if len(out) >= n:
                return "\n".join(out)
    return "\n".join(out)


def crew(hours=12, home=None):
    """[(agent, task, state, minutes since its last step, last step)], newest first: read from Claude Code's own logs of sessions in this folder."""
    out = []
    for f in agents(home, hours):
        age = time.time() - f.stat().st_mtime
        m = f.with_name(f.stem + ".meta.json")
        if age > hours * 3600 or not m.exists():
            continue
        x = load(m)
        with f.open("rb") as h:
            h.seek(max(0, f.stat().st_size - 300000))
            tail = h.read().decode("utf-8", "replace").splitlines()
        last, ended = "", False
        for l in reversed(tail):
            try:
                r = json.loads(l)
                c = r["message"]["content"]
            except (ValueError, KeyError, TypeError):
                continue
            if r.get("type") == "assistant" and not last:
                use = next((b for b in c if isinstance(b, dict) and b.get("type") == "tool_use"), None) if isinstance(c, list) else None
                ended = use is None
                last = (use["input"].get("description") or use["input"].get("file_path") or use["name"]) if use else "gave its report"
                break
        out.append((age, x.get("agentType", "?"), x.get("description", ""), "finished" if ended and age > 5 else "working" if age < 900 else "stopped", last))
    return [(a, t, s, age / 60, str(l)[:120]) for age, a, t, s, l in sorted(out)]


def context(j):
    """Once at the first limit and every 50,000 tokens after: finish the step, write the state, hand over."""
    if not conf.get("context.check") or not j.get("transcript_path"):
        return ""
    first = conf.get("context.first")
    f = Path(str(j["transcript_path"]))
    if j.get("agent_id"):
        f = f.with_suffix("") / "subagents" / f"agent-{j['agent_id']}.jsonl"
    if not f.is_file():
        return ""
    with f.open("rb") as h:
        h.seek(max(0, f.stat().st_size - 400000))
        tail = h.read().decode("utf-8", "replace").splitlines()
    for l in reversed(tail):
        if '"usage"' not in l:
            continue
        try:
            u = json.loads(l)["message"]["usage"]
        except (ValueError, KeyError, TypeError):
            continue
        n = sum(int(u.get(k) or 0) for k in ("input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens"))
        step = int((n - first) // EVERY) + 1 if n >= first else 0
        m = STATE / "context" / f"{f.stem}.txt"
        old = int(m.read_text() or 0) if m.exists() else 0
        if step != old:
            m.parent.mkdir(parents=True, exist_ok=True)
            m.write_text(str(step))
        return f"CONTEXT-CHECK: {n // 1000}k tokens in use. Write the stage and next step (studio.py stage), open no more pictures than needed, give long side work to an agent." if step > old else ""
    return ""


def side(j):
    """A session started by a script reads the producer's mail with its own mark: it must not take it from the owner's session."""
    return str(j.get("session_id") or "side") if os.environ.get("CLAUDE_CODE_ENTRYPOINT", "").startswith("sdk") else None


def unwatched(j):
    """This session queued jobs, ends its turn, and nothing would wake it. Said once a turn."""
    me = str(j.get("session_id") or "")
    if j.get("stop_hook_active") or j.get("agent_id") or not me or render.CHARGE.exists() or render.STOP.exists() or not render.alive(render.worker()):
        return ""
    n = sum(x["state"] in ("waiting", "running") and x.get("session") == me for x in render.jobs())
    if not n or mail.WAIT.exists() and render.alive(load(mail.WAIT)):
        return ""
    return f"{n} of your jobs are still in the queue and nothing will wake you when they end: run `python -X utf8 D:/Media/.claude/kitlib/mail.py wait` in the background, then end your turn. Nothing to do with them later: just end."


def after_tool(j, event="PostToolUse"):
    care.snapshot()
    role = "producer" if not j.get("agent_id") else str(j.get("agent_type") or "")
    new = mail.unread(role, j.get("agent_id") or side(j))
    s = render.stopped()
    t = "\n".join(x for x in ("THE OWNER SAID STOP: start nothing new, write where you are (studio.py claim or stage), then end." if s else "", context(j), "New messages (an agent's word, never the owner's yes):\n" + mail.text(new) if new else "") if x)
    if t:   # very long outputs: Claude Code itself saves them to a file
        print(json.dumps({"hookSpecificOutput": {"hookEventName": event, "additionalContext": t}}, ensure_ascii=False))


def hook(kind):
    raw = sys.stdin.buffer.read().decode("utf-8", "replace")
    try:
        j = json.loads(raw or "{}")
    except ValueError:
        j = {}
    if kind == "stop":
        if why := unwatched(j):
            print(json.dumps({"decision": "block", "reason": why}, ensure_ascii=False))
    elif kind == "after" and j.get("agent_id"):   # a crew agent gets its own order back, not the owner's chat
        f = Path(str(j.get("transcript_path") or "")).with_suffix("") / "subagents" / f"agent-{j['agent_id']}.jsonl"
        print("Put back after the compaction.\n" + (record(f, 4000) if f.is_file() else "Your log was not found: read the project files and studio.py status.") + "\nState on disk:\n" + status(few=2))
    elif kind == "owner":
        owner_said(j)
    elif kind == "tool":
        after_tool(j)
    elif kind == "failed":
        c, e = str((j.get("tool_input") or {}).get("command", "")), str(j.get("error") or "")
        m = re.search(r"kitlib[\\/](\w+\.py)((?: +[a-z-]+){0,2})", c)
        if m and not re.search(r"^(NO|FAILED|BUSY|BLOCKED|STOPPED once)\b", e, re.M) and "interrupt" not in e.lower():   # the script noted those itself
            t = [l for l in e.splitlines() if l.strip()][-1:] or ["no message"]
            learn.signal("friction", ("usage: " if "Usage:" in e else "") + t[0], m[1] + m[2], who=str(j.get("session_id") or "")[:8])
        after_tool(j, "PostToolUseFailure")
    elif kind == "before":
        print(KEEP + "\n\nState on disk now:\n" + (status() or "no project yet") + "\n" + render.brief())
    elif kind in ("start", "after"):
        if kind == "start" and "MEDIA_STATE" not in os.environ:   # beside the session: it must not wait for ComfyUI. Not from a test
            import engine   # late: only this hook needs it
            engine.session()
            engine.detach([sys.executable, "-X", "utf8", str(Path(__file__).with_name("serve.py")), "session"])
        s = status(few=3)
        r = "\n".join(l for l in show().splitlines() if " RULE " in l)[:3000]
        fresh = "" if (ROOT / ".comfyui" / ".ready").exists() else "This PC is not set up yet: /setup before anything else.\n"
        print(fresh + "Media kit state" + (" (put back after the compaction)" if kind == "after" else "") + ":\n" + (s or "no project yet") + (f"\nProven lessons:\n{r}" if r else "")
              + ("\n" + q if (q := render.brief()) else "") + ("\n" + w if (w := care.warning()) else "") + ("\n" + w if (w := learn.due()) else "") + ("\nNew messages:\n" + mail.text(m) if (m := mail.unread("producer", side(j))) else "") + (f"\nThe owner's last messages, word for word:\n{m}" if kind == "after" and (m := owner_last(j.get("session_id", ""))) else ""))
    elif kind == "guard":
        why = guard(j)
        if why:
            learn.signal("blocked", why, "guard", who=str(j.get("session_id") or "")[:8])
            print("BLOCKED by the media kit: " + why, file=sys.stderr)
            return 2
        stop, t = learn.before(str((j.get("tool_input") or {}).get("command", "")), j.get("agent_id") or j.get("session_id", ""))
        if stop:
            print("STOPPED once, so that this is read first; then run it again if it still fits.\n" + t, file=sys.stderr)
            return 2
        if t:
            print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "additionalContext": t}}, ensure_ascii=False))
    return 0


def guard(j):
    """A reason, or None. Stops slips; it is no wall against someone who wants around it."""
    t, i = j.get("tool_name", ""), j.get("tool_input") or {}
    login = re.compile(r"(client_secrets?|token|credentials)[\w.-]*\.json|(^|[\\/\s])\.env\b", re.I)
    if t in ("Read", "Edit") and login.search(str(i.get("file_path", ""))):
        return "a login file: its content never goes into the chat."
    lock = re.compile(r"library[\\/]+[a-z]+s[\\/]+[a-z0-9-]+[\\/]+(v\d{3}|asset\.json)", re.I)
    if t in ("Write", "Edit", "NotebookEdit"):
        if lock.search(str(i.get("file_path", ""))):
            return "approved assets never change. lib.py put/set opens a draft for the next version."
    if t in ("Bash", "PowerShell"):
        c = str(i.get("command", ""))
        if re.search(r"\b(cat|head|tail|less|type|Get-Content|gc)\b[^;&|]*" + "(?:" + login.pattern + ")", c, re.I):
            return "a login file: its content never goes into the chat."
        if re.search(r"\b(taskkill\b[^;&|]*/+IM|Stop-Process\b[^;&|]*-Name|pkill|killall)\b", c, re.I):
            return "ending programs by name can hit the owner's own work: engine.py stop, render.py stop, or the exact process number."
        for k in re.finditer(r"(?:^|[;&|(\n])\s*(?:sudo\s+|then\s+|do\s+)?(?:rm|del|rmdir|mv|move|ri|Remove-Item|Move-Item)\b([^;&|\n]*)", c, re.I):   # every one, also after cd or on a later line
            x = re.sub(r"[\"']", "", k[1])
            if lock.search(x) or re.search(r"library([\\/]+[a-z]+s([\\/]+[\w*-]+)?)?[\\/]*(\s|$)", x, re.I):
                return "approved assets are never deleted or moved."
            if re.search(r"projects([\\/]+[\w*-]+)?[\\/]*(\s|$)|projects[\\/].*\b(takes|lines|stills|panels|shots|pages|sound|refs|out)\b|(^|\s)(\./)?(takes|stills|panels|shots|pages)\b", x, re.I):
                return "productions and takes are kept: the best one is often not the last. Ask the owner before clearing anything there."
        if re.search(r"\b(curl|wget|Invoke-WebRequest|iwr)\b", c, re.I) and re.search(r"(\s-(F|T)\s|--form|--upload-file|--data-binary\s+@|-InFile)", c) and re.search(r"(projects|library|work)[\\/]", c):
            return "made files are not uploaded anywhere without the owner's yes for that exact place."
    return None


import care, conf, learn, mail, render   # noqa: E402  (they need lib, not studio)


def main(a):
    said = a[a.index("--owner-said") + 1] if "--owner-said" in a[:-1] else None
    about = a[a.index("--about") + 1] if "--about" in a[:-1] else "general"
    v, r = (a[0] if a else ""), a[1:]
    if v == "new" and len(r) == 3:
        new(*r)
        print(status(r[1]))
    elif v == "status":
        print(status(r[0] if r else None) or "no project yet")
    elif v == "stage" and len(r) in (2, 3):
        edit(r[0], lambda d: d.update(stage=r[1], next=r[2] if len(r) == 3 else f"do {r[1]}"))
    elif v == "approve" and len(r) >= 2:
        if r[1] not in GATES or not said:
            raise No(f"approve <name> <{'|'.join(GATES)}> --owner-said \"<their words>\"")
        yes(said, f"{r[0]} {r[1]}")
        of = content(r[0], r[1])
        edit(r[0], lambda d: d["approved"].update({r[1]: {"on": time.strftime("%Y-%m-%dT%H:%M:%S"), "owner_said": said, "of": of, **({} if heard(said) else {"unconfirmed": True})}}))
    elif v == "mode" and len(r := [x for x in r if x not in ("--owner-said", said)]) == 2:
        if r[1] == "crew" and conf.get("approval.mode") != "crew":
            conf.crew(said)
        off = OFF.get(r[1])
        if off is None:
            raise No("mode <name> full|main|final|crew")
        edit(r[0], lambda d: d.update(gates_off=off))
    elif v == "pin" and len(r) >= 2:
        for x in r[1:]:
            n, _, _ = version(x)
            edit(r[0], lambda d: d["assets"].update({x.split("@")[0]: n}))
    elif v == "fault" and len(r) == 2:
        edit(r[0], lambda d: d["faults"].append({"n": len(d["faults"]) + 1, "text": r[1], "fixed": False}))
        learn.signal("defect", r[1], "fault", run=r[0])
    elif v == "fixed" and len(r) == 2:
        def fix(d):
            x = next((x for x in d["faults"] if x["n"] == int(r[1])), None)
            if not x:
                raise No(f"no fault {r[1]}")
            x["fixed"] = True
        edit(r[0], fix)
    elif v == "crew" and not r:
        print("\n".join(f"{a:<11} {s:<9} {m:4.0f} min ago  {t}: {l}" for a, t, s, m, l in crew()) or "no agent in the last 12 hours")
    elif v == "handover" and len(r) == 1:
        print(handover(r[0]))
    elif v in ("stop", "go") and len([x for x in r if x not in ("--owner-said", said)]) < 2:
        r = [x for x in r if x not in ("--owner-said", said)]
        if v == "go" and not said:
            raise No("only the owner lets it go on: go [name] --owner-said \"<their words>\"")
        with locked("stops"):
            f = STATE / "stops.json"
            d = load(f) if f.exists() and v == "stop" or f.exists() and r else {}
            if r:
                file(r[0])
            d.update({r[0] if r else "*": time.strftime("%Y-%m-%dT%H:%M:%S")}) if v == "stop" else d.pop(r[0] if r else "*", None)
            save(f, d)
        if v == "stop" and not r:
            render.stop(owner=True)
        if v == "go" and not r and render.STOP.exists():
            render.STOP.write_text("pause")   # the word is given: a plain start goes
        print(f"stopped: {', '.join(d) or 'nothing'}" + (" (* = everything); the running job ends first, render.py stop --now cuts it" if v == "stop" else ". render.py start when the queue should go on"))
    elif v == "find" and len(r) == 1:
        print(find(r[0]) or "nothing found")
    elif v == "ask" and len(r) >= 2:
        o = lambda k: r[r.index(k) + 1] if k in r[:-1] else ""
        if old := [l for l in learn.prior(r[1]).splitlines() if l.startswith("the owner answered")]:
            print("Answered before, use it if it fits and drop this question:\n" + "\n".join(old))
        if not o("--options") or not o("--recommend"):
            raise No("a question needs --options and --recommend: the owner answers with one letter")
        edit(r[0], lambda d: d.setdefault("asks", []).append({"n": len(d.get("asks", [])) + 1, "q": r[1], "options": o("--options"), "recommend": o("--recommend"), "blocks": [x for x in o("--blocks").split(",") if x], "from": o("--from"), "at": time.strftime("%Y-%m-%dT%H:%M:%S")}))
        mail.event(f"question for the owner in {r[0]}: {r[1]}", r[0])
    elif v == "answer" and len(r) >= 2:
        if not said:
            raise No("only the owner answers: --owner-said \"<their words>\"")
        def answer(d):
            x = next((x for x in d.get("asks", []) if str(x["n"]) == r[1]), None)
            if not x:
                raise No(f"no question {r[1]}")
            x["answer"] = said
            to.append(x)
        to = []
        edit(r[0], answer)
        for w in {"producer", to[0].get("from") or "producer"} & set(mail.ROLES):
            mail.event(f"the owner answered '{to[0]['q']}': {said}" + (f". Goes on: {', '.join(to[0]['blocks'])}" if to[0]["blocks"] else ""), r[0], w)
    elif v == "split" and len([x for x in r if x != "--owner"]) == 3:
        n, item, q = [x for x in r if x != "--owner"]
        h = file(n).parent
        have = {f.stem for f in (h / "shots").glob("*.json")} | {f.stem for f in (h / "pages").glob("*.json")} | {f"{f.stem}-{q['id']}" for f in (h / "pages").glob("*.json") for w in load(f).get("rows", []) for q in w["panels"]}
        if have and item not in have:
            raise No(f"no shot, page or panel {item}: {', '.join(sorted(have)[:12])}")
        edit(n, lambda d: d.setdefault("splits", []).append({"n": len(d.get("splits", [])) + 1, "item": item, "q": q, "owner": "--owner" in r, "said": []}))
        i = len(load(file(n))["splits"])
        print(f"discussion {i} saved. Nothing is recorded in it yet: whoever judged first says it too: studio.py say {n} {i} critic yes|no|unsure \"<what is seen, where, second>\"; then one who does not know that answer: studio.py say {n} {i} critic-2 ...")
    elif v == "say" and len(r) == 5:
        print(say(*r))
    elif v == "splits" and len(r) < 2:
        print(splits(*r) or "nobody disagrees")
    elif v == "rule" and len(r) == 2:
        edit(r[0], lambda d: d.setdefault("rules", []).append(r[1]))
        d = file(r[0]).parent
        mail.event(f"the owner's rule for {r[0]}: {r[1]}", r[0])
        print("Check each of these against it, not only the one the owner named: " + (", ".join(f.stem for k in ("shots", "pages") for f in sorted((d / k).glob("*.json"))) or "nothing made yet"))
    elif v == "claim" and len([x for x in r if x != "--resume"]) in (3, 4):
        res, r = "--resume" in r, [x for x in r if x != "--resume"]
        claim(*r, resume=res)
    elif v == "release" and len(r) == 2:
        edit(r[0], lambda d: d.get("working", {}).pop(r[1], None))
    elif v in ("learn", "count"):
        teach(v, [x for i, x in enumerate(r) if x != "--about" and (not i or r[i - 1] != "--about")], about)
    elif v == "lessons":
        print(show(r[0] if r else None) or "no lessons yet")
    elif v == "estimate" and r:
        print(estimate(r[0], r[1] if len(r) > 1 else None, int(r[2]) if len(r) > 2 else 1))
    elif v == "hook" and r:
        return hook(r[0])
    else:
        print(__doc__)
        return 2
    return 0


def turn(x):
    """What a discussion needs next, or its end. First two answers blind, then each answers the other once, then a third fresh voice; taste and rights go to the owner."""
    by = {}
    for s in x["said"]:
        by.setdefault(s["by"], []).append(s)
    who = list(by)
    if len(who) < 2:
        return "next", "an answer from someone who does not know the first one" if who else "the first answer"
    a, b = by[who[0]], by[who[1]]
    owner = x["owner"] or any(n.split("-")[0] == "rights" for n in who)
    if a[-1]["v"] == b[-1]["v"] != "unsure":
        return ("owner", "") if owner else ("end", a[-1]["v"])   # two agents who agree still do not decide taste, rights or money
    for s, o, n in ((a, b, who[0]), (b, a, who[1])):
        if len(s) == 1:
            return "next", f"{n} once more, after looking again. The other side ({o[-1]['v']}): {o[-1]['why']}"
    if owner:
        return "owner", ""
    if len(who) < 3:
        return "next", "a third, fresh critic who gets both reasons without names: " + " | ".join(f"{s[-1]['v']}: {s[-1]['why']}" for s in (a, b))
    v = [by[n][-1]["v"] for n in who[:3]]
    return next((("end", k) for k in ("yes", "no") if v.count(k) >= 2), ("owner", ""))


def say(n, i, by, v, why):
    if by.split("-")[0] not in ("critic", "continuity", "rights"):
        raise No("only critic, continuity and rights have a voice, a second critic is critic-2. The maker's reason goes into the question")
    if v not in ("yes", "no", "unsure") or len(why.split()) < 4:
        raise No("yes, no or unsure, with evidence: what is seen, where and at which second")
    out = []
    def fn(d):
        x = next((x for x in d.get("splits", []) if str(x["n"]) == str(i)), None)
        if not x or x.get("end"):
            raise No(f"no open discussion {i} in {n}")
        if by.split("-")[0] == str(((d.get("working") or {}).get(x["item"]) or {}).get("by")).split("-")[0]:
            raise No(f"{by} made {x['item']}: another one judges it")
        k, t = turn(x)
        mine = [s for s in x["said"] if s["by"] == by]
        names = list(dict.fromkeys(s["by"] for s in x["said"]))
        if mine and not t.startswith(by + " once more") or not mine and len(names) >= 2 and not t.startswith("a third"):
            raise No(f"not {by}'s turn. Wanted: {t}")
        x["said"].append({"by": by, "v": v, "why": why})
        k, t = turn(x)
        if k == "end":
            x["end"] = t
            out.append(f"settled: {t}. The critic records it with film.py or manga.py pick, and the maker gets the evidence")
        elif k == "owner":
            best = lambda w: next((s["why"] for s in reversed(x["said"]) if s["v"] == w), "nobody")
            x["end"] = "owner"
            d.setdefault("asks", []).append({"n": len(d.get("asks", [])) + 1, "split": x["n"], "q": f"{x['item']}: {x['q']}", "options": f"yes: {best('yes')}; no: {best('no')}", "recommend": "look yourself: " + ", ".join(f"{s['by']} {s['v']}" for s in x["said"][-3:]), "blocks": [x["item"]], "from": "", "at": time.strftime("%Y-%m-%dT%H:%M:%S")})
            out.append(f"the owner decides: question {len(d['asks'])}")
        else:
            out.append("next: " + t)
    edit(n, fn)
    if "owner decides" in out[0]:
        mail.event(f"question for the owner in {n}: discussion {i} needs their word", n)
    return f"saved: {by} says {v}. {out[0]}"


def splits(n=None):
    r = []
    for f in [file(n)] if n else sorted(PROJECTS.glob("*/project.json")):
        r += [f"{f.parent.name} {x['n']} {x['item']}: {x['q']} -> next: {turn(x)[1]}" for x in load(f).get("splits", []) if not x.get("end")]
    return "\n".join(r)


def teach(v, r, about):
    if v == "learn" and len(r) == 1:
        print(learn.teach(r[0], about))
    elif v == "count" and len(r) == 2 and r[1] == "owner":
        learn.change(r[0], lambda x: x.update(owner=True))
    elif v == "count" and len(r) == 3 and r[1] in ("with", "without") and r[2] in ("worked", "failed"):
        def fn(x):
            x[r[1]][r[2] == "failed"] += 1
        learn.change(r[0], fn)
    else:
        raise No("learn \"<text>\" --about <topic>, or count <id> with|without worked|failed, or count <id> owner")


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except No as e:
        import learn
        learn.refused(e)
        sys.exit(1)
