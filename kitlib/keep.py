"""keep: what an agent keeps through a compaction, and what its context is spent on.
Usage: python -X utf8 keep.py spend [<role or words of the task>] [--hours 48]     what filled the context of the agents: share of all tokens sent again with each call, by kind; the largest results
The hooks (studio.py hook ...) use the rest:
  before    what the summary must hold: for everyone, and for this role
  after     the order and every later message to this agent, word for word with its sender: a summary forgets the third correction
  dropped   at the first call after: exact files, jobs, takes, assets and states that were in use and are not in the summary
  shell     a print of long files in the shell (cat, sed -n, head, tail, awk, grep) shows its first 12,000 characters; all of it lies in .state/long, the last line says where
  read      a whole Read of a very long file shows its first part and says how to go on; a large picture opens as a copy of 1280 pixels, except for those who judge
Files: reads Claude Code's own logs; writes .state/small (smaller pictures), .state/long (what a print would have shown, 60 files).
Exit codes: 0 ok, 1 nothing found, 2 usage.
Sections: L59-119 log · L120-209 compaction · L210-269 reading · L270-325 shell · L326-403 spend · L404-420 command line"""
import ast, hashlib, json, os, re, sys, time
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib import ROOT, mask, who as called   # noqa: E402

COMMON = """The summary must hold, word for word where it is short:
- your order and every later message still in force, each "do not", "only", "until";
- the project, its stage, the shot or page in work, the step you are at and the next step;
- exact names: files, takes, assets with version, job numbers, state ids;
- what failed and why, which refusal you met and what worked instead;
- jobs and agents still running (id, purpose) and what you wait for.
Leave out: file contents, logs, prompts and pictures: they are on disk."""
ROLES = {
    "": "Owner requests, corrections and answers word for word; approvals given and gates open; promises made; each running agent and its job; questions open to the owner.",
    "camy": "The scene's question and turn, who stands where, what carries over each cut; per shot: take, try number, fault, what was changed for the next try.",
    "toony": "Per cut: route, timing chosen, take, fault, what was changed for the next try; what must not move.",
    "arty": "Per picture: the asset it belongs to, version kept, seed and words that worked, light and colours that must stay the same.",
    "panely": "Page plan, reading order, which panels are drawn, picked or refused and why, balloons moved.",
    "inky": "Values and line widths chosen, layer files, faults left.",
    "picky": "Per item the answers given with second or place, the verdict, what you saw yourself and what nobody checked. Not: who made it or how often.",
    "matchy": "Facts found with shot and second, contradictions open and closed, which seams were looked at.",
    "cutty": "Version of the cut, lock, changes since with the reason, places where sound and picture part, checks still red.",
    "echoy": "Per scene: who listens, what leads, where it is silent; per line: wish and heavy word; changes asked of soundy and tuney; what no ear has heard.",
    "soundy": "Which recording belongs to which line, voice sample, levels chosen, lines still wrong.",
    "tuney": "Brief, tempo and key, takes with verdict, places of cues.",
    "scripty": "What is decided about people and story, picky's points by number: done, refused with reason, open; exact lines the owner liked.",
    "righty": "Each answer with its source, country and date; what is only a reading; what is forbidden.",
    "rechy": "Each claim with its source and how sure; dead ends; sources not read yet.",
    "revy": "State id, each fault with file and line, how you proved it, what you did not check.",
    "reversy": "The question; each claim with proved or guess and its file:line; licence of what you read; where the plan lies.",
    "kitty": "What was changed or deleted, how to put it back, what is still broken.",
    "posty": "Version kept, fonts and colours with values, sizes still to make.",
    "fxy": "Per clip: operation, settings that worked, second of each fault left."}
ROOM, IDS = 9000, 4000   # characters: Claude Code shows 10,000 of one hook whole
SHARP = ("picky", "matchy", "inky", "righty")   # they look for small faults: always the full picture
SIDE = 1280   # longest side of a picture for the others: about 1,200 tokens instead of 2,600
WHOLE = 40000   # bytes of a file one Read may bring at once, about 10,000 tokens
LIMIT = re.compile(r"\b(do not|don't|never|only|until|must|no [A-Z]|not yet|stop)\b", re.I)
FACT = {"Assets": re.compile(r"\b(?:character|place|prop|voice|sound|style|music)/[a-z0-9][a-z0-9-]+\b(?![./])"),
        "Takes": re.compile(r"\b(?:s\d{2}[a-z]?|\d{3}-p\d+|[a-z])-v\d+\b"),
        "Jobs": re.compile(r"\bjobs? (\d{2,5})\b"),
        "States": re.compile(r"\b(?=[0-9a-f]*[a-f])(?=[0-9a-f]*\d)[0-9a-f]{12}\b")}
PATH = re.compile(r"(?:\b[A-Za-z]:[\\/]|(?<![\w.])/[a-z]/)[^\s\"'`|<>*,;:()\[\]{}$]+\.\w{2,5}\b")


# ---- log: rows, roles, messages of an agent
def log_of(j):
    """The agent's own log: the hook names the log of the session."""
    f = Path(str(j.get("transcript_path") or "none"))
    return f.with_suffix("") / "subagents" / f"agent-{j['agent_id']}.jsonl" if j.get("agent_id") else f


def role_of(j):
    r = str(called(j.get("agent_type")) or "") if j.get("agent_id") else ""
    if j.get("agent_id") and r not in ROLES:   # a general agent that was told to work as one of the crew
        first = next((t for _, t in told(tail(log_of(j)))), "")
        m = re.search(r"agents[\\/](\w+)\.md", first)
        r = called(m[1]) if m and called(m[1]) in ROLES else "?"
    return r


def tail(f, most=20 << 20):
    """The rows of a log, of a very long one its end."""
    if not f.is_file():
        return []
    with f.open("rb") as h:
        n = f.stat().st_size
        h.seek(max(0, n - most))
        b = h.read().split(b"\n")[1 if n > most else 0:]
    out = []
    for l in b:
        try:
            r = json.loads(l)
        except ValueError:
            continue
        if isinstance(r, dict):
            out.append(r)
    return out


def blocks(r):
    c = (r.get("message") or {}).get("content")
    return [{"type": "text", "text": c}] if isinstance(c, str) else [b for b in c or [] if isinstance(b, dict)]


def told(rows):
    """[(who, words)]: the order, then everything sent to this agent later. Never a tool's output: anyone can write there."""
    out = []
    for r in rows:
        a = r.get("attachment") or {}
        if r.get("type") == "user" and not r.get("isCompactSummary"):
            who, bs = (r.get("origin") or {}).get("kind"), blocks(r)
            t = "" if any(b.get("type") == "tool_result" for b in bs) else "\n".join(b.get("text", "") for b in bs if b.get("type") == "text")
            if r.get("isMeta") and not who:
                continue
        elif a.get("type") == "queued_command":
            who, t = (a.get("origin") or {}).get("kind"), a.get("prompt") if isinstance(a.get("prompt"), str) else ""
        else:
            continue
        t = re.sub(r"^The coordinator sent a message while you were working:\n", "", (t or "").strip())
        if not t or who == "task-notification" or t.startswith(("<task-notification", "<system-reminder", "<command-", "<local-command", "[SYSTEM NOTIFICATION", "[Request interrupted")):
            continue
        out.append(("your order" if not out else {"human": "the owner", "coordinator": "bossy"}.get(who, who or "sender not known"), t))
    return out


# ---- compaction: before, after, what was dropped
def before(j):
    r = role_of(j)
    return COMMON + ("\n- " + ROLES[r] if r in ROLES else "")


def put_back(rows, room=ROOM):
    """The order whole, the newest messages whole, older ones down to the lines that forbid or limit something."""
    ms = told(rows)
    if not ms:
        return ""
    order = ms[0][1] if len(ms[0][1]) <= room * 0.5 else ms[0][1][:int(room * 0.35)] + "\n[... middle left out ...]\n" + ms[0][1][-int(room * 0.12):]
    left, new, old = room - len(order) - 300, [], []
    for who, t in reversed(ms[1:]):
        if not old and len(t) + 40 <= left * 0.8:
            new.append(f"[{who}] {t}")
            left -= len(t) + 40
        else:
            short = " / ".join(l.strip()[:240] for l in t.splitlines() if LIMIT.search(l))[:500] or t[:160]
            old.append(f"[{who}, cut] {short}")
    keep = []
    for x in old:
        if len(x) + 2 > left:
            break
        keep.append(x)
        left -= len(x) + 2
    cut = len(old) - len(keep)
    return mask("YOUR ORDER, word for word:\n" + order + ("\n\nSENT TO YOU LATER, oldest first; the newest counts:\n" + "\n\n".join([*reversed(keep), *reversed(new)]) if ms[1:] else "")
                + (f"\n{cut} older message(s) left out" if cut else "") + ("\nMore: studio.py find \"<words>\"" if cut or old or len(ms[0][1]) > room * 0.5 else ""))


def facts(rows):
    """{kind: {exact name: place of its newest use}} of the calls and messages; a file counts when it was written or named twice."""
    got, seen, wrote = {k: {} for k in ("Files", *FACT, "Refusals")}, Counter(), set()
    for n, r in enumerate(rows):
        for b in blocks(r):
            if b.get("type") == "tool_use":
                i = b.get("input") or {}
                t = " ".join(str(v) for v in i.values())
                if b.get("name") in ("Write", "Edit"):
                    wrote.add(slash(str(i.get("file_path"))))
                    t = str(i.get("file_path"))
            elif b.get("type") == "text" and not r.get("isCompactSummary") and r.get("type") in ("user", "assistant"):
                t = b.get("text", "")
            elif b.get("type") == "tool_result" and b.get("is_error"):
                c = b.get("content")
                c = c if isinstance(c, str) else " ".join(x.get("text", "") for x in c or [] if isinstance(x, dict))
                if m := re.search(r"^(?:NO|BLOCKED|FAILED|STOPPED)\b.{5,200}", c, re.M):
                    got["Refusals"][m[0]] = n
                continue
            else:
                continue
            for x in {slash(x) for x in PATH.findall(t)}:
                seen[x] += 1
                got["Files"][x] = n
            for k, rx in FACT.items():
                for x in rx.findall(t):
                    got[k][x] = n
    got["Files"] = {x: n for x, n in got["Files"].items() if x in wrote or seen[x] > 1}
    return got


def slash(p):
    p = re.sub(r"[\\/]+", "/", p)
    return re.sub(r"^/([a-z])/", lambda m: m[1].upper() + ":/", p)


def dropped(rows):
    """The exact names in use before the newest compaction that its summary lacks. None: the summary is not on disk yet."""
    ends = [k for k, r in enumerate(rows) if r.get("subtype") == "compact_boundary"]
    s = next((k for k in range(len(rows) - 1, (ends[-1] if ends else len(rows)) - 1, -1) if rows[k].get("isCompactSummary")), None) if ends else None
    if s is None:
        return None
    have = slash(" ".join(b.get("text", "") for r in rows[ends[-1]:] for b in blocks(r) if b.get("type") == "text")).lower()
    out, room = [], IDS
    for k, xs in facts(rows[ends[-2] if len(ends) > 1 else 0:ends[-1]]).items():
        words = set(re.findall(r"[a-z]{4,}", have)) if k == "Refusals" else ()
        gone = [x for x, _ in sorted(xs.items(), key=lambda z: -z[1]) if not ((w := set(re.findall(r"[a-z]{4,}", x.lower()))) and len(w & words) >= 0.6 * len(w) if k == "Refusals"
                else re.search(rf"\b{x}\b", have) if k == "Jobs" else (x.split("/")[-1] if k == "Files" else x).lower() in have)]
        line = []
        for x in gone[:25]:
            if room - len(x) - 3 < 0:
                break
            line.append(x)
            room -= len(x) + 3
        if line:
            out.append(f"- {k}: " + " · ".join(line))
    return mask("NOT IN YOUR SUMMARY but in use before (exact, newest first; what is finished needs nothing):\n" + "\n".join(out)) if out else ""


# ---- reading: long files, large pictures
def outline(f):
    """'name a-b' of each function of a Python file, '' when it does not parse."""
    try:
        t = ast.parse(f.read_bytes())
    except (SyntaxError, ValueError, OSError):
        return ""
    return " · ".join(f"{n.name} {n.lineno}-{n.end_lineno}" for n in t.body if isinstance(n, (ast.FunctionDef, ast.ClassDef, ast.AsyncFunctionDef)))[:5000]


def small(f, role):
    """The path of a smaller copy, or None when it is small enough, judged, or cannot be made."""
    if role in SHARP or not f.is_file() or not f.resolve().is_relative_to(ROOT.resolve()):
        return None
    try:
        from PIL import Image
        with Image.open(f) as im:
            if max(im.size) <= SIDE * 1.1 or min(im.size) * 3 < max(im.size):   # long strips and sheets would become unreadable
                return None
            d = Path(os.environ.get("MEDIA_STATE", ROOT / ".claude" / ".state")) / "small"
            to = d / f"{f.stem[:40]}-{hashlib.sha256(f'{f.resolve()}{f.stat().st_mtime_ns}'.encode()).hexdigest()[:10]}.png"
            if not to.is_file():
                d.mkdir(parents=True, exist_ok=True)
                for old in sorted(d.glob("*.png"), key=lambda x: x.stat().st_mtime)[:-200]:
                    old.unlink(missing_ok=True)
                w = im.convert("RGBA" if "A" in im.getbands() else "RGB")
                w.thumbnail((SIDE, SIDE), Image.LANCZOS)
                w.save(to)
            return to, im.size
    except Exception:   # noqa: BLE001: then the picture itself opens
        return None


def read(i, role=""):
    """(new input, what to say) for a whole Read of a long text file of this workspace, else None. Nothing is refused: the rest stays one call away."""
    f = Path(str(i.get("file_path") or ""))
    if f.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp") and i.get("limit") is None and (x := small(f, role)):
        return {**i, "file_path": str(x[0])}, f"A copy with {SIDE} pixels on the long side; the picture has {x[1][0]}x{x[1][1]}. For hands, faces, small print or a verdict open the full one: the same Read with limit 1."
    if i.get("limit") is not None or i.get("pages") or f.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp", ".gif", ".pdf", ".ipynb"):
        return None
    try:
        if not f.is_file() or not f.resolve().is_relative_to(ROOT.resolve()) or f.stat().st_size <= WHOLE:
            return None
        rows = f.read_bytes().splitlines(keepends=True)
        at = max(1, int(i.get("offset") or 1))
    except (OSError, ValueError, TypeError):
        return None
    if sum(map(len, rows[at - 1:])) <= WHOLE:
        return None
    n = size = 0
    for l in rows[at - 1:]:
        if n and size + len(l) > WHOLE:
            break
        n, size = n + 1, size + len(l)
    o = outline(f) if f.suffix == ".py" and at == 1 else ""
    if o:
        n = min(n, 60)
    return {**i, "limit": n}, f"Lines {at} to {at + n - 1} of {len(rows)} shown ({f.stat().st_size // 1000} kB). " + (f"The rest: {o}. Read only the lines you need." if o else f"Search it with Grep, or go on with offset {at + n}.")


# ---- shell: long prints
PRINTS = {"cat", "sed", "head", "tail", "awk", "grep", "rg", "ls", "echo", "wc", "cut", "sort", "uniq", "tr", "find", "nl", "column", "printf", "date", "true"}
SHOWN = 12000   # characters of one print: 58 % of all that agents took in came this way


def shell(i, cwd="."):
    """New input for a command that only prints files and would print much, else None. Its first lines, its exit code and its folder stay what they were."""
    import guard   # late
    c = str(i.get("command") or "")
    if len(c) > 4000 or "keep.py cut" in c or re.search(r"<<|[^2&]>(?!&|\s*/dev/null)|\$\(|`", c) or i.get("run_in_background"):
        return None
    ws = [w for w, _ in guard.statements(c) if w]
    lead = re.match(r"\s*cd\s+(\"[^\"]+\"|'[^']+'|[^\s;&|]+)\s*(?:&&|;)\s*", c)
    ws = ws[1:] if lead else ws
    words_ = [w[0] for w in ws]
    if not ws or not all(x in PRINTS or x in ("for", "do", "done", "in") for x in words_) or not {"cat", "sed", "head", "tail", "awk", "nl"} & set(words_) or any("-i" in w or "--in-place" in w for w in ws if w[0] == "sed") or any(x in w for w in ws if w[0] == "find" for x in ("-delete", "-exec", "-execdir")):
        return None
    at = Path(cwd)
    if lead:
        d = lead[1].strip("\"'")
        at = Path(re.sub(r"^/([a-zA-Z])/", r"\1:/", d)) if re.match(r"/[a-zA-Z]/|\w:", d) else at / d
    size = 0
    for x in (y for w in ws for y in w[1:]):
        if "$" in x or "*" in x:
            size = SHOWN + 1   # nobody knows: the cut itself lets short ones through
        elif not x.startswith("-"):
            try:
                f = Path(re.sub(r"^/([a-zA-Z])/", r"\1:/", x))
                size += (f if f.is_absolute() else at / f).stat().st_size if len(x) < 250 else 0
            except (OSError, ValueError):
                pass
    if size <= SHOWN:
        return None
    a = lead[0] if lead else ""
    return {**i, "command": f"{a}{{ {c[len(a):].rstrip().rstrip(';')}\n}} 2>&1 | python -X utf8 {Path(__file__).resolve().as_posix()} cut; ( exit ${{PIPESTATUS[0]}} )"}


def cut():
    """The end of such a pipe."""
    t = sys.stdin.buffer.read().decode("utf-8", "replace").replace("\r\n", "\n")
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    if len(t) <= SHOWN * 1.1:
        sys.stdout.write(t)
        return
    d = Path(os.environ.get("MEDIA_STATE", ROOT / ".claude" / ".state")) / "long"
    d.mkdir(parents=True, exist_ok=True)
    for old in sorted(d.glob("*.txt"), key=lambda x: x.stat().st_mtime)[:-60]:
        old.unlink(missing_ok=True)
    f = d / f"{hashlib.sha256(t.encode()).hexdigest()[:10]}.txt"
    f.write_text(t, "utf-8")
    end = t[-1200:]   # errors stand at the end
    end = end[end.find("\n") + 1:]
    n = t.rfind("\n", 0, SHOWN - len(end)) + 1 or SHOWN - len(end)
    sys.stdout.write(f"{t[:n]}[{n} of {len(t)} characters, {t[:n].count(chr(10))} of {t.count(chr(10))} lines; its last lines stand below. The whole: {f.as_posix()}. By name instead of whole: heads.py show <script or text> \"<function, section or heading>\"; heads.py json <file> --get <path>; who uses it: links.py reach <name>]\n{end}")


# ---- spend: what filled the context
def spend(who="", hours=48.0, home=None):
    """What fills the context: each token counts once for every call it is sent with."""
    import studio   # late: studio needs this file
    carried, added, calls, peaks, starts, big, packed, typed = Counter(), Counter(), Counter(), [], [], [], 0, Counter()
    for f in studio.agents(home, hours):
        if time.time() - f.stat().st_mtime > hours * 3600:
            continue
        m = f.with_name(f.stem + ".meta.json")
        x = json.loads(m.read_text("utf-8")) if m.exists() else {}
        if who and who.lower() not in f"{called(x.get('agentType', ''))} {x.get('description', '')}".lower():
            continue
        now, names, seen, peak, first = Counter(), {}, set(), 0, 0
        for r in tail(f):
            if r.get("subtype") == "compact_boundary":
                now, packed = Counter(), packed + 1
            msg = r.get("message") or {}
            if (u := msg.get("usage")) and msg.get("id") not in seen:
                seen.add(msg.get("id"))
                n = sum(int(u.get(k) or 0) for k in ("input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens"))
                peak, first = max(peak, n), first or n
                carried.update(now)
            for b in blocks(r):
                k = b.get("type")
                key = (k, b.get("id") or b.get("tool_use_id"))
                if key[1] and key in seen:
                    continue
                seen.add(key)
                if k == "tool_use":
                    i = b.get("input") or {}
                    what = str(i.get("command") or i.get("file_path") or i.get("pattern") or "")
                    names[b["id"]] = (kind(b["name"], what), what)
                    typed.update(shape(what) if b["name"] in ("Bash", "PowerShell") else ())
                    name, s = "what the agent wrote", len(json.dumps(i, ensure_ascii=False)) / 4
                elif k == "tool_result":
                    name, what = names.get(b.get("tool_use_id"), ("other", ""))
                    c = b.get("content")
                    s = sum(len(y.get("text", "")) / 4 if y.get("type") == "text" else 1600 for y in ([{"type": "text", "text": c}] if isinstance(c, str) else c or []) if isinstance(y, dict))
                    calls[name] += 1
                    big.append((round(s), name, what[-80:]))
                elif k == "text":
                    name, s = "what the agent wrote" if msg.get("role") == "assistant" else "orders, summaries, notices", len(b["text"]) / 4
                else:
                    continue
                now[name] += s
                added[name] += s
        if peak:
            peaks.append(peak)
            starts.append(first)
    if not peaks:
        return ""
    mid, total = lambda a: sorted(a)[len(a) // 2] // 1000, sum(carried.values()) or 1
    return "\n".join([f"{len(peaks)} agents: start {mid(starts)}k, fullest {mid(peaks)}k tokens (middle one), {packed} compactions", "share  added  calls  what (share of all tokens sent; pictures about 1.6k each; estimated from text length)",
                      *(f"{v / total:5.0%} {added[k] / 1000:5.0f}k {calls[k] or '':>6}  {k}" for k, v in carried.most_common(12)), *again(typed), "largest results:", *(f"  {s / 1000:.1f}k {n}: {w}" for s, n, w in sorted(set(big), reverse=True)[:6])])


def shape(c):
    """What a home-made snippet is made of: the calls and commands in it, so that two of the same kind meet."""
    if not re.search(r"python[^\n|;]* (-c|-|<<)|\bfor \w+ in\b|\bwhile\b", c) or re.search(r"kitlib[\\/]\w+\.py", c):
        return ()
    w = sorted({x for x in re.findall(r"\b(json\.loads?|json\.dumps?|Image\.open|\.crop|\.resize|\.paste|\.replace|\.write_text|re\.sub|ast\.parse|np\.mean|np\.abs|subprocess\.run|ffmpeg|ffprobe|curl|sleep|cat|sed|grep|git)\b", c)})
    return (" + ".join(w[:5]),) if w else ()


def again(typed):
    xs = [(k, n) for k, n in typed.most_common(6) if n >= 5]
    return ["home-made snippets that come back (each a command the kit could have):", *(f"  {n} times: {k}" for k, n in xs)] if xs else []


def kind(name, what):
    if name == "Read":
        return "pictures opened" if re.search(r"\.(png|jpe?g|webp)$", what, re.I) else "files read"
    if name in ("Bash", "PowerShell"):
        m = re.search(r"kitlib[\\/](\w+\.py)", what)
        return m[1] if m else "files read in the shell" if re.search(r"\b(cat|sed -n|head|tail)\b", what) else "other shell output"
    return name


# ---- command line: verbs
def main(a):
    if a == ["cut"]:
        cut()
        return 0
    if a[:1] != ["spend"]:
        print(__doc__)
        return 2
    hours = float(a[a.index("--hours") + 1]) if "--hours" in a[:-1] else 48.0
    words = [x for i, x in enumerate(a[1:], 1) if x != "--hours" and a[i - 1] != "--hours"]
    t = spend(called(" ".join(words)), hours)
    print(t or "no agent of that name worked in this time")
    return 0 if t else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
