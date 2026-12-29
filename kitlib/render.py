"""render: the queue for slow jobs. Survives a restart, a crash or a closed session: a cut job simply runs again.
Usage: python -X utf8 render.py add [--as <role>] [--project P] [--shot S] [--first] [--after <job>] [--extra] [--why "<cause -> change>"] -- <script.py> <arguments>     script: media.py or another kit script
       render.py start [--owner-said "<words>"]     work through the queue in the background; after the owner's stop or a crash only with their word · stop [--now]   after this job, or at once · stop <id>   only this running job, the others go on
       render.py tries [project]     how many shots were right at the first try, and why the others were not
       render.py wait <id> [<id> ...] [--minutes 9]     ends when none of them waits or runs any more: for an agent, instead of sleep and looking again
       render.py list [--all] · retry <id>|failed · drop <id> · log <id>
States: waiting, running, done, failed. Tries per shot are limited (conf limits.*); --extra only with --owner-said "<their words>". A second try needs --why: what was wrong and what is different now. Commands are checked before they wait. One worker; a failed job never holds up the others, but three that fail alike do. What passes by itself (ComfyUI did not answer) is tried once more without anybody.
Files: .state/queue/: one .json and .log for each job, worker.json, STOP; .state/stops.json.
Exit codes: 0 ok, 1 refused, 2 usage.
Sections: L26-100 queue · L101-207 add · L208-309 recover · L310-346 power · L347-400 failures · L401-537 work · L538-650 command line"""
import glob, contextlib, hashlib, json, os, re, subprocess, sys, time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import care, conf, learn, mail   # noqa: E402
from lib import No, PROJECTS, ROOT, Watch, kept, load, locked, patient, save   # noqa: E402

HERE = Path(__file__).resolve().parent
STATE = Path(os.environ.get("MEDIA_STATE", ROOT / ".claude" / ".state"))
Q = STATE / "queue"
STOP, WORKER = Q / "STOP", Q / "worker.json"
BY_HAND = "stopped by hand"
HIDE = subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0


# ---- queue: jobs and worker
def alive(w):
    """The process number and its start time must both fit: numbers are used again."""
    return bool(w) and born(w["pid"]) == w["born"]


def born(pid):
    import ctypes
    from ctypes import wintypes
    k = ctypes.WinDLL("kernel32", use_last_error=True)
    k.OpenProcess.restype = wintypes.HANDLE
    h = k.OpenProcess(0x1000, False, int(pid))
    if not h:
        return 0
    try:
        code, t = wintypes.DWORD(), [wintypes.FILETIME() for _ in range(4)]
        k.GetExitCodeProcess(wintypes.HANDLE(h), ctypes.byref(code))
        k.GetProcessTimes(wintypes.HANDLE(h), *map(ctypes.byref, t))
        return (t[0].dwHighDateTime << 32 | t[0].dwLowDateTime) if code.value == 259 else 0
    finally:
        k.CloseHandle(wintypes.HANDLE(h))


def jobs():
    out = []
    for p in sorted(Q.glob("[0-9]*.json")):
        try:
            out.append(load(p))
        except ValueError:   # damaged: put aside, the other jobs go on
            p.replace(p.with_suffix(".broken"))
            mail.event(f"queue file {p.name} was damaged and put aside: add that job again")
        except FileNotFoundError:
            pass
    return out


def stopped(project=""):
    """The owner's stop word for everything or one production (studio.py stop). A damaged file means stopped."""
    f = STATE / "stops.json"
    try:
        d = load(f) if f.exists() else {}
    except ValueError:
        return "everything"
    return "everything" if "*" in d else project if project and project in d else ""


def put(j):
    save(Q / f"{j['id']:05d}.json", j)


def there(i):
    return str(i).isdigit() and (Q / f"{int(i):05d}.json").exists()


def get(i):
    p = Q / f"{int(i):05d}.json"
    if not p.exists():
        raise No(f"no job {i}")
    return load(p)


def worker():
    return kept(WORKER, None)


LADDER = ("Bad luck (one odd frame, texture): new seed. Wrong content (count, place, shape): change one thing in the text, or edit; a new seed repeats it. "
          "Same fault twice: other method: split the shot, fix first and last picture, keep the good part, hide it in the cut, or show the owner the best one")
def coming():
    """Files that waiting or running jobs will make, without suffix: a later job may already name them."""
    return {str(Path(j["cwd"], c[c.index("--out") + 1]).resolve()).lower() for j in jobs() if j["state"] in ("waiting", "running") for c in [j["cmd"]] if "--out" in c[:-1]}


MAKES = ("make", "edit", "extend", "set", "inpaint", "clone", "design")   # what counts as a try; a painted-over part once went past the owner's limit unseen


# ---- add: checked, no double, tries limited
def order(cmd, cwd):
    """What a job asks for without its seed and its file name: two tries with the same order differ by luck only."""
    out, skip = [], False
    for x in cmd:
        if skip or x in ("--seed", "--out", "--wait"):
            skip = not skip
            continue
        out.append(x)
        for f in {x.removeprefix("@"), x.partition("=")[2]} - {""}:   # what lies in a text, picture or sound counts, not only its name: one repaired in its place is another order. --also 3.0=<file>
            with contextlib.suppress(OSError, ValueError), Path(cwd, f).open("rb") as h:   # no file: a word of the command
                out[-1] = x[:len(x) - len(f)].rstrip("@") + hashlib.file_digest(h, "sha256").hexdigest()
    return hashlib.sha256(json.dumps(out).encode()).hexdigest()[:16]


def add(argv, project="", shot="", first=False, extra=False, why="", step="", after=0):
    """step: a final after a good draft is a new step, no second try."""
    s = (HERE / argv[0]).resolve() if argv else HERE
    if s.parent != HERE or s.suffix != ".py" or not s.is_file() or s.name == "render.py":
        raise No("the job must be a kit script: render.py add -- media.py ...")
    if x := stopped(project):
        raise No(f"the owner stopped {x}: studio.py go, only on their word")
    if after and not any(j["id"] == after for j in jobs()):
        raise No(f"--after {after}: no such job")
    if project and not extra and (most := conf.get("limits.hours")) and (h := sum(j.get("seconds", 0) for j in jobs() if j["project"] == project) / 3600) >= most:
        raise No(f"{project} has used {h:.1f} GPU hours, the owner's limit is {most:g}: ask them (studio.py ask) whether it goes on, or what may be left out")
    care.snapshot()
    if s.name == "media.py":
        import place   # late
        if "--goes" in argv:
            argv = place.goes(argv)
            try:
                return add(argv, project, shot, first, extra, why, step, after)
            finally:
                place.hold(argv[argv.index("--out") + 1], False)   # the job itself holds it now
    kind = argv[1] if s.name == "media.py" and len(argv) > 2 and argv[2] in MAKES else ""
    if kind:
        import media   # late: heavy
        if bad := media.ready(argv[1:], coming()) + media.loose(argv[1:]):
            raise No("; ".join(bad))
    cmd = [s.name, *argv[1:]]
    out = lambda c, d: str(Path(d, c[c.index("--out") + 1]).resolve()).lower() if "--out" in c[:-1] else ""
    with locked("queue"):
        if twin := next((j for j in jobs() if j["state"] in ("waiting", "running") and (j["cmd"] == cmd and j["cwd"] == os.getcwd() and not (project and shot) or out(cmd, os.getcwd()) and out(j["cmd"], j["cwd"]) == out(cmd, os.getcwd()))), None):
            raise No(f"job {twin['id']} ({twin['state']}) makes this already: render.py wait {twin['id']}, or give another --out")
        old = [j for j in jobs() if project and shot and kind and j["project"] == project and j["shot"] == shot and j["cmd"][:2] == ["media.py", kind] and j["cmd"][2] in MAKES]
        broke = [j for j in old if j["state"] == "failed"]   # a crash is no try of the shot: nothing was there to judge
        old = [j for j in old if j["state"] != "failed"]
        if len(broke) >= 3 and not extra:
            raise No(f"{project} {shot}: {len(broke)} jobs broke off by themselves, the machine or the call is wrong, not the picture: render.py log {broke[-1]['id']}, then kitty")
        again = [j for j in old if j.get("step", "") == step]
        if old and not extra:
            n = len(again if kind == "voice" and step.startswith("line ") else [j for j in old if not j.get("step", "").startswith("line ")])   # each spoken line of a take has its own tries
            if n >= conf.get(f"limits.{kind}"):
                raise No(f"{project} {shot}: {n} {kind} tries already. {LADDER} (more tries: --extra, only on the owner's word)")
        if again and len(why.split()) < 4:
            raise No(f"{project} {shot}: try {len(again) + 1}. The same again gives the same: --why \"<what was wrong -> what is different now>\"")
        want = order(cmd, os.getcwd()) if project and shot and kind else ""
        if again and not extra and want == again[-1].get("order") and not why.startswith("trial of the pass rate"):   # film.py trial: several seeds on purpose
            if len(again) > 1 and want == again[-2].get("order"):
                raise No(f"{project} {shot}: the same order twice already, a third seed mends nothing. Find the cause and change it where it comes from: text, reference, sheet or shot file. Then look through the pieces still to come for the same cause")
            if not re.search(r"\b(seed|luck)", why, re.I):
                raise No(f"{project} {shot}: nothing is different from the last try but the seed. Change what caused it where it comes from: text, reference, sheet or shot file. Only an accident that no word caused: say \"new seed\" in --why, it counts once")
        n = max([0, *(int(i) for p in Q.glob("[0-9]*") if (i := p.name.split(".")[0]).isdigit())]) + 1   # every file counts, also of dropped and damaged jobs: no number is given twice
        put({"id": n, "state": "waiting", "first": first, "project": project, "shot": shot, "cmd": cmd, "cwd": os.getcwd(), "tries": 0, "step": step, **({"order": want} if want else {}), **({"after": after} if after else {}), "session": os.environ.get("CLAUDE_CODE_SESSION_ID", ""), "cause": why, "added": time.strftime("%Y-%m-%dT%H:%M:%S")})
    if again:
        learn.signal("retry", why, f"{s.name} {kind} {argv[2]}", run=project)
        o = [c for c in again[-1]["cmd"]]
        if "--out" in o:
            import tune
            for e in (".png", ".mp4", ".wav", ".flac"):
                tune.judged(o[o.index("--out") + 1] + e, False)
    return n


def tries(project=""):
    """First-try share: the number that says if the kit makes fewer mistakes."""
    import tune
    v, said, g = tune.verdicts(), {}, {}
    for r in tune.rows("jobs.jsonl"):
        if r.get("id") in v:
            said |= {str(Path(m).with_suffix("")).lower(): v[r["id"]] for m in r.get("made") or []}
    answer = lambda j: said.get(str(Path(j["cwd"], j["cmd"][j["cmd"].index("--out") + 1]).resolve()).lower()) if "--out" in j["cmd"][:-1] else None
    right = lambda x: len(x) == 1 and answer(x[0]) is True   # refused is not right, and neither is what nobody judged
    for j in jobs():
        if j["project"] and j["shot"] and j["cmd"][0] == "media.py" and len(j["cmd"]) > 2 and j["cmd"][2] in MAKES and project in ("", j["project"]):
            g.setdefault((j["project"], j["cmd"][1]), {}).setdefault((j["shot"], j.get("step", "")), []).append(j)
    out = []
    for (p, k), q in sorted(g.items()):
        one, open_ = sum(map(right, q.values())), sum(len(x) == 1 and answer(x[0]) is None for x in q.values())
        day = lambda x: time.time() - time.mktime(time.strptime(x[0]["added"], "%Y-%m-%dT%H:%M:%S"))
        new, old = [x for x in q.values() if day(x) < 7 * 86400], [x for x in q.values() if 7 * 86400 <= day(x) < 14 * 86400]
        if new and old:
            pc = lambda xs: 100 * sum(map(right, xs)) // max(1, sum(len(x) > 1 or answer(x[0]) is not None for x in xs))
            out.append(f"{p} {k}: last 7 days {pc(new)}%, the 7 before {pc(old)}%")
        n = len(q) - open_
        out.append(f"{p} {k}: " + (f"{one} of {n} right at the first try ({100 * one // n}%)" if n else "nothing judged") + f", {sum(map(len, q.values()))} jobs" + (f"; {open_} not judged and not counted" if open_ else ""))
        out += [f"  {s} {t}: refused, not made again yet" for (s, t), x in q.items() if len(x) == 1 and answer(x[0]) is False]
        out += [f"  {s} {t}: {len(x)} tries" + "".join(f"\n    {j['cause']}" for j in x if j.get("cause")) for (s, t), x in q.items() if len(x) > 1]
    for f in PROJECTS.glob("*/project.json"):
        d = load(f)
        if d.get("planned") and project in ("", d["name"]):
            used = sum(j.get("seconds", 0) for j in jobs() if j["project"] == d["name"] and j["cmd"][:2] == ["media.py", "video"]) / 60
            out.append(f"{d['name']}: takes planned {d['planned'][0]} to {d['planned'][1]} min, used {used:.0f} min so far")
    return "\n".join(out)


# ---- recover: after a crash or restart
def whole(f):
    """It opens, to the end of its head at least: a power cut leaves empty and half files under the right name."""
    try:
        if f.suffix == ".png":
            from PIL import Image
            with Image.open(f) as im:
                im.load()
            return True
        r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(f)], capture_output=True, text=True, timeout=30, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        return not r.returncode and float(r.stdout.strip() or 0) > 0
    except (OSError, ValueError, SyntaxError, subprocess.SubprocessError):
        return False


def finished(j):
    """Its file is there, written after the job began. a.new.mp4 is only half of a.mp4."""
    c = j["cmd"]
    o = Path(j["cwd"], c[c.index("--out") + 1]) if "--out" in c[:-1] else None
    if c[1:2] == ["song"]:   # made louder and shorter after it is written: a cut there looks finished
        return False
    return bool(o and j.get("started") and any(whole(f) and f.suffix in (".png", ".mp4", ".wav", ".flac", ".mp3") and f.name == o.name + f.suffix and f.stat().st_mtime >= j["started"] for f in o.parent.glob(o.name + ".*")))


def recover():
    """Jobs that were running when their worker died wait again; three deaths = failed, so one job cannot crash the PC for ever."""
    for j in jobs():
        if j["state"] == "running":
            if finished(j):
                j.pop("child", None)
                j.update(state="done", why="its file was finished before the cut")
            else:
                j.update(state="failed" if j["tries"] >= 3 else "waiting", why="cut off (restart or crash)")
            put(j)


def adopt():
    """Only the worker died and its job went on: wait for it and take its result, never draw the same thing twice."""
    for j in jobs():
        if j["state"] == "running" and alive(j.get("child")):
            with Watch(Q) as w:
                w.follow(j["child"]["pid"])
                while alive(j["child"]):
                    w.wait(60)
            if finished(j):
                with locked("queue"):
                    j = get(j["id"])
                    j.pop("child", None)
                    j.update(state="done", seconds=round(time.time() - j.pop("started", time.time()), 1), why="finished without its worker")
                    put(j)


def cut():
    """A job was cut in the middle: worker and job are both gone. The owner says once if it goes on."""
    return not alive(worker()) and any(j["state"] == "running" and not alive(j.get("child")) for j in jobs())


def busy():
    """Something still waits or runs in the queue."""
    return any(j["state"] in ("waiting", "running") for j in jobs())


def gone():
    """The worker ended without its goodbye and work is left; "" when all is well."""
    if WORKER.exists() and not alive(worker()) and not STOP.exists() and any(j["state"] in ("waiting", "running") for j in jobs()):
        return f"the queue's worker is gone with work left ({sum(j['state'] != 'done' for j in jobs())} jobs)"
    return ""


def orphans():
    """A job whose --after failed cannot come right by waiting."""
    by = {j["id"]: j["state"] for j in jobs()}
    for j in jobs():
        if j["state"] == "waiting" and by.get(j.get("after")) == "failed":
            j.update(state="failed", why=f"job {j['after']} before it failed", ended=time.time())
            put(j)
            mail.event(f"job {j['id']} ({j['shot'] or ' '.join(j['cmd'][:3])}) was not started: job {j['after']} before it failed", j["project"])


def next_job():
    """In order, but like jobs one after the other: a clip after another kind of job took twice as long (28 Dec 2026: 466 s for 228 s), because the models are loaded again. At most 6 places are jumped, and nobody waits longer than 40 minutes for it."""
    by = {j["id"]: j["state"] for j in jobs()}
    w = [j for j in jobs() if j["state"] == "waiting" and not stopped(j["project"]) and by.get(j.get("after"), "done") == "done"]
    top = min(w, key=lambda j: (not j["first"], j["id"]), default=None)
    kind = lambda j: j["cmd"][:3]
    ran = max((j for j in jobs() if j["state"] == "done"), key=lambda j: j.get("ended", 0), default=None)
    if not top or top["first"] or not ran or top["cmd"][0] != "media.py" or time.time() - ran.get("ended", 0) > 900 or kind(top) == kind(ran):
        return top
    old = lambda j: time.time() - time.mktime(time.strptime(j["added"], "%Y-%m-%dT%H:%M:%S")) if j.get("added") else 0
    if old(top) > 2400:
        return top
    return min((j for j in sorted(w, key=lambda j: j["id"])[:7] if j["cmd"][0] == "media.py" and kind(j) == kind(ran) and not needs(j, w)), key=lambda j: j["id"], default=top)


def needs(j, w):
    """A file that an earlier waiting job still has to make."""
    outs = [str(Path(k["cwd"], k["cmd"][k["cmd"].index("--out") + 1]).resolve()).lower() for k in w if k["id"] < j["id"] and "--out" in k["cmd"][:-1]]
    own = j["cmd"].index("--out") + 1 if "--out" in j["cmd"][:-1] else -1
    mine = [str(Path(j["cwd"], c.lstrip("@")).resolve()).lower() for i, c in enumerate(j["cmd"][3:], 3) if i != own and re.search(r"\.\w{2,5}$", c)]
    return any(m.startswith(o) for o in outs for m in mine)


# ---- power: battery
def power():
    """(battery percent, plugged in), None without a battery. MEDIA_BATTERY="12 1" for tests."""
    if t := os.environ.get("MEDIA_BATTERY"):
        t = Path(t).read_text() if Path(t).is_file() else t
        return tuple(int(x) for x in t.split())
    if os.name != "nt":
        return None
    import ctypes
    b = (ctypes.c_ubyte * 12)()
    if not ctypes.windll.kernel32.GetSystemPowerStatus(b) or b[1] & 128 or b[2] == 255:
        return None
    return b[2], b[0]


CHARGE = Q.parent / "charging"   # the queue waits for the battery, also after a restart of the worker


def weak(waiting=False):
    """Low battery: the card runs at a tenth of its speed and the laptop may go off in the middle of a job."""
    p = power()
    low = lambda: conf.get("power.pause") if p[1] else max(40, conf.get("power.pause"))
    return bool(p) and p[0] < (max(conf.get("power.resume"), low() + 5) if waiting else low())


def rest():
    """A long pause: loaded models would hold the PC's memory for nobody (37 GB on 29 Dec 2026). They load again with the next job. Never stops the worker."""
    try:
        import engine
        if (STATE / "engine.pid").exists():   # only the one this kit started
            engine.free()
    except OSError:
        pass   # it is off: nothing is held
    except Exception as e:   # a strange answer, or engine.py half written: the queue must still go on
        learn.signal("failure", f"models not released in the battery pause: {type(e).__name__}: {e}"[:200], "render.py work", who="queue")


# ---- failures: once more, or a wall
PASSING = re.compile(r"timed out|did not start|does not answer|connection (was |is )?(refused|reset|aborted|closed)|actively refused|closed connection without response|WinError (32|10053|10054|10060|10061)\b|being used by another process|out of memory|Allocation on device", re.I)   # not the content's fault: the same job can come right. "stopped after N s" is not here: that costs hours twice
PAUSE, SAME = 20, 3


def wrote(j):
    """A file under its --out since it began, whole or not: a second run would write over it."""
    c = j["cmd"]
    o = Path(j["cwd"], c[c.index("--out") + 1]) if "--out" in c[:-1] else None
    began = j.get("ended", time.time()) - j.get("seconds", 0) - 2
    return bool(o and any(f.is_file() and f.stat().st_mtime >= began for f in o.parent.glob(glob.escape(o.name) + "*")))


def again(j, why):
    """Once, and only for a cause that passes by itself. Its number of tries for the shot does not grow: nothing was drawn."""
    if j.get("again") or not PASSING.search(why) or Path(j["cmd"][0]).name == "look.py" or wrote(j):
        return False
    with locked("queue"):
        j = get(j["id"])
        if j["state"] != "failed":
            return False
        j.pop("ended", None)
        j.update(state="waiting", tries=max(0, j["tries"] - 1), again=why[:200])
        put(j)
    mail.event(f"job {j['id']} runs again by itself, once: {why[:160]}", j["project"])
    return True


def alike(j, why):
    """(what to tell bossy, must the queue stop), or None. The last three jobs failed with the same words: the next one would too. A "NO:" is a fault of one order and costs no graphics time; a check that says no has worked: neither counts."""
    with locked("queue"):
        j = get(j["id"])
        j.pop("wall", None)
        j["said"] = why[:300]
        put(j)
        js = jobs()
        ran = sorted((x for x in js if x["state"] in ("done", "failed") and x.get("ended") and Path(x["cmd"][0]).name != "look.py" and (x["state"] == "done" or x.get("said"))), key=lambda x: x["ended"])[-SAME:]
        bare = lambda t: re.sub(r"\S*[\\/]\S+|\d+", "#", t).lower()
        if len(ran) < SAME or any(x["state"] == "done" or x.get("wall") or x["said"].startswith("NO:") for x in ran) or len({bare(x["said"]) for x in ran}) > 1:
            return None
        for x in ran:   # these three count once: after a repair the queue starts afresh
            x["wall"] = True
            put(x)
        ids, wait = ", ".join(str(x["id"]) for x in ran), [x for x in js if x["state"] == "waiting"]
        if len({tuple(x["cmd"][:3]) for x in ran}) > 1:
            return f"jobs {ids} failed alike though they are of different kinds: {why[:200]}. The queue stopped with {len(wait)} waiting. Mend the cause, then render.py retry failed and render.py start", True
        held = [x for x in wait if x["cmd"][:3] == ran[-1]["cmd"][:3]]
        for x in held:
            x.update(state="failed", ended=time.time(), why=f"held: jobs {ids} of this kind failed alike")
            put(x)
    kind = " ".join(ran[-1]["cmd"][:3])
    return f"jobs {ids} ({kind}) failed alike: {why[:200]}. " + (f"The {len(held)} others of this kind are held, all other jobs go on. " if held else "") + "Mend the cause, then render.py retry failed", False


# ---- work: one worker
def work():
    with locked("queue"):
        if alive(worker()):
            return
        save(WORKER, {"pid": os.getpid(), "born": born(os.getpid())})
    try:
        adopt()
        with locked("queue"):
            recover()
        while not STOP.exists():
            orphans()
            if care.free() < care.STOP:
                mail.event(f"the queue stopped: only {care.free():.0f} GB free on the disk. care.py disk, ask the owner what may go, then render.py start")
                return
            if next_job() and weak(CHARGE.exists()):
                CHARGE.touch()
                n, on = power()
                mail.event(f"the queue waits: battery at {n}%, {'plugged in, but the charger gives too little' if on else 'unplugged'}. It goes on by itself at {conf.get('power.resume'):g}%. Tell the owner: the laptop's own charger, straight into the wall")
                since, w = 0, Watch(Q)
                while weak(True) and not STOP.exists():
                    if time.time() - since > 600:   # again now and then: a drawing from outside the queue loads models too
                        rest()
                        since = time.time()
                    w.wait(1 if os.environ.get("MEDIA_BATTERY") else 20)   # the owner's stop wakes it at once; a battery tells nobody
                if not weak(True):
                    CHARGE.unlink(missing_ok=True)
                    mail.event(f"battery at {power()[0]}%: the queue goes on")
                continue
            with locked("queue"):
                j = next_job()
                if not j:
                    js = jobs()
                    mail.event(f"render queue is empty: {sum(x['state'] == 'done' for x in js)} done, {sum(x['state'] == 'failed' for x in js)} failed in all")
                    WORKER.unlink(missing_ok=True)   # inside the lock: a job added now starts a new worker
                    return
                j.pop("why", None)   # of an earlier stop
                j.update(state="running", tries=j["tries"] + 1, started=time.time())
                put(j)
            with (Q / f"{j['id']:05d}.log").open("ab") as h:
                try:   # a folder that is gone, a file nobody may start: this job failed, the others go on
                    p = subprocess.Popen([sys.executable, "-X", "utf8", str(HERE / j["cmd"][0]), *j["cmd"][1:]], cwd=j["cwd"], stdout=h, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, creationflags=HIDE, env={**os.environ, "MEDIA_PROJECT": j["project"], "MEDIA_JOB": str(j["id"])})
                    with locked("queue"):
                        if get(j["id"])["state"] == "running":
                            j["child"] = {"pid": p.pid, "born": born(p.pid)}
                            put(j)
                        else:   # stopped in the moment between the start and this note
                            p.kill()
                    code = p.wait()
                except (OSError, ValueError) as e:
                    h.write(f"FAILED: the job could not start: {e}\n".encode())
                    code = 1
            with locked("queue"):
                j = get(j["id"])
                j["ended"] = time.time()
                j["seconds"] = round(time.time() - j.pop("started", time.time()), 1)
                j.pop("child", None)
                if code == 3:   # someone uses the GPU: no fault of the job
                    j.update(state="waiting", tries=j["tries"] - 1)
                elif j["state"] == "running":
                    j.update(state="done" if code == 0 else "failed", code=code)
                put(j)
            if j["state"] == "failed" and j.get("why") != BY_HAND:
                t = (Q / f"{j['id']:05d}.log").read_text("utf-8", "replace").strip().splitlines()[-1:] or ["no output"]
                look = "look.py" in j["cmd"][0]   # a check that finds something works: only its finding counts, never its last line
                t = [x for x in (Q / f"{j['id']:05d}.log").read_text("utf-8", "replace").splitlines() if x.startswith("HARD")][:1] or t if look else t
                if not t[0].startswith(("NO:", "FAILED:")) and not (look and not t[0].startswith("HARD")):   # those were noted by the script itself
                    learn.signal("failure", t[0], learn.verb(j["cmd"]), who="queue", run=j["project"])
                if again(j, t[0]):
                    time.sleep(PAUSE)
                    continue
                mail.event(f"job {j['id']} failed ({j['shot'] or ' '.join(j['cmd'][:3])}): {t[0][:250]} | render.py log {j['id']}", j["project"])
                if wall := alike(j, t[0]):
                    mail.event(wall[0])
                    if wall[1]:
                        return
            if code == 3:
                time.sleep(5)
    finally:
        if (worker() or {}).get("pid") == os.getpid():
            WORKER.unlink(missing_ok=True)


def start(said=""):
    if STOP.exists() and STOP.read_text() == "owner" and not said:
        raise No("the owner stopped the queue: only their word starts it, start --owner-said \"<their words>\"")
    if cut() and not said:
        raise No("a crash or restart cut the queue in the middle of a job. Ask the owner once: go on with all, or drop <id> some? Then start --owner-said \"<their words>\"")
    STOP.unlink(missing_ok=True)
    if alive(worker()):
        return "already working"
    if not next_job() and not any(j["state"] == "running" for j in jobs()):
        return "nothing to do"
    subprocess.Popen([sys.executable, "-X", "utf8", __file__, "work"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, stdin=subprocess.DEVNULL, cwd=ROOT,
                     creationflags=(subprocess.DETACHED_PROCESS | subprocess.CREATE_NEW_PROCESS_GROUP) if os.name == "nt" else 0)
    return "started"


def halt(j, **to):
    """End a running job and its drawing. Inside the lock."""
    import engine
    try:
        h = json.loads((STATE / "gpu-holder.json").read_text("utf-8"))
        draws = h.get("prompt") if h.get("job") == str(j["id"]) else None
    except (OSError, ValueError, AttributeError):
        draws = None   # somebody else has the graphics card, or nobody
    if alive(j.get("child")):
        subprocess.run(["taskkill", "/PID", str(j["child"]["pid"]), "/T", "/F"], capture_output=True)
    j.update(to)
    put(j)
    try:   # ComfyUI is its own program: it would go on drawing for nobody
        if draws and (STATE / "engine.pid").exists():   # only the one this queue started: a test once cut two real jobs
            engine.cancel(draws)
    except (OSError, engine.EngineError):
        pass


def stop_one(i):
    with locked("queue"):
        j = get(i)
        if j["state"] != "running":
            raise No(f"job {i} is {j['state']}, not running" + (": drop it" if j["state"] == "waiting" else ""))
        halt(j, state="failed", why=BY_HAND)


def stop(now=False, owner=False):
    """The owner's stop holds until their word; an agent's own stop (kit update) does not."""
    Q.mkdir(parents=True, exist_ok=True)
    if not (STOP.exists() and STOP.read_text() == "owner"):
        STOP.write_text("owner" if owner else "pause")
    if now:
        with locked("queue"):
            for j in jobs():
                if j["state"] == "running":
                    halt(j, state="waiting", why=BY_HAND, tries=j["tries"] - 1)


# ---- command line: lists and verbs
def show(everything=False, project=""):
    js = [j for j in jobs() if not project or j["project"] == project]
    n = {s: sum(j["state"] == s for j in js) for s in ("waiting", "running", "done", "failed")}
    out = [" ".join(f"{v} {k}" for k, v in n.items()) + (" | worker on" if alive(worker()) else " | worker off") + (" (stopped)" if STOP.exists() else "")]
    for j in js:
        if everything or j["state"] in ("running", "failed", "waiting"):
            out.append(f"{j['id']} {j['state']} {j['project']} {j['shot']} {' '.join(j['cmd'])[:90]}" + (f" [{j['seconds']} s]" if "seconds" in j else "") + (f" ({j['why']})" if j.get("why") else ""))
    return "\n".join(out[:1] + (out[-30:] if everything else out[1:16]))


def brief():
    """One line for the hooks, nothing when the queue is empty."""
    js = [j for j in jobs() if j["state"] != "done"]
    if not js:
        return ""
    left = not alive(worker()) and not STOP.exists() and any(j["state"] in ("running", "waiting") for j in js)
    return "Render queue: " + show().splitlines()[0] + ("\n  the worker is gone with work left: " + ("a job was cut in the middle: ask the owner once, then render.py start --owner-said \"<their words>\"" if cut() else "render.py start") if left else "")


def main(a):
    v, r = (a[0] if a else ""), a[1:]
    if v == "add" and "--" in r:
        i = r.index("--")
        o, argv = r[:i], r[i + 1:]
        val = lambda k: o[o.index(k) + 1] if k in o[:-1] else ""
        if "--extra" in o and not val("--owner-said"):
            raise No("--extra needs --owner-said \"<their words>\"")
        import owner   # late
        argv = [argv[0], *owner.enter(Path(argv[0]).name, [*(["--as", val("--as")] if val("--as") else []), *argv[1:]])]
        print("job", add(argv, val("--project"), val("--shot"), "--first" in o, "--extra" in o, val("--why"), after=int(val("--after") or 0)))
        if conf.get("queue.autostart") and not STOP.exists() and not cut():
            print(start())
    elif v == "start":
        print(start(r[r.index("--owner-said") + 1] if "--owner-said" in r[:-1] else ""))
    elif v == "stop":
        if r and r[0].isdigit():
            stop_one(r[0])
            print(f"job {r[0]} stopped, the queue goes on; retry {r[0]} starts it again")
            return
        stop("--now" in r)
        print("stopped" if "--now" in r else "stops after this job")
    elif v == "tries":
        print(tries(r[0] if r else "") or "nothing made yet")
    elif v == "list":
        print(show("--all" in r, next((x for x in r if not x.startswith("--")), "")))
    elif v == "retry" and r:
        with locked("queue"):
            for j in jobs() if r[0] == "failed" else [get(r[0])]:
                if j["state"] == "failed":
                    j.update(state="waiting", tries=0)
                    j.pop("why", None)
                    put(j)
                    ids = {j["id"]}
                    for k in jobs():   # what only waited for it comes back with it
                        if k["state"] == "failed" and k.get("after") in ids and k.get("why") == f"job {k['after']} before it failed":
                            k.update(state="waiting", tries=0)
                            k.pop("why")
                            put(k)
                            ids.add(k["id"])
    elif v == "drop" and r:
        with locked("queue"):
            if get(r[0])["state"] == "running":
                raise No("it is running: stop --now first")
            if (get(r[0])["state"] != "done") and (w := [j["id"] for j in jobs() if j.get("after") == int(r[0]) and j["state"] == "waiting"]):
                raise No(f"jobs {w} wait for what it makes: drop them first")
            p = Q / f"{int(r[0]):05d}.json"
            patient(lambda: p.replace(p.with_suffix(".dropped")))   # keeps the number taken
    elif v == "log" and r and r[0].isdigit() and not there(r[0]):
        print(f"gone (dropped or never there): {r[0]}")
    elif v == "log" and r:
        get(r[0])
        p = Q / f"{int(r[0]):05d}.log"
        print("\n".join(p.read_text("utf-8", "replace").splitlines()[-15:]) if p.exists() else "no output yet")
    elif v == "wait" and r:
        end = time.time() + float(r[r.index("--minutes") + 1] if "--minutes" in r[:-1] else 9) * 60
        ids = [x for k, x in enumerate(r) if x != "--minutes" and (not k or r[k - 1] != "--minutes")]
        if gone := [i for i in ids if i.isdigit() and not there(i)]:   # a loop that asks for a dropped job would ask for ever
            print(f"gone (dropped or never there), do not ask again: {', '.join(gone)}")
            ids = [i for i in ids if i not in gone]
        w = Watch(Q)
        while time.time() < end:
            w.follow((worker() or {}).get("pid"))
            if not any(get(i)["state"] in ("waiting", "running") for i in ids):
                break
            if STOP.exists() or stopped() or not alive(worker()):
                time.sleep(2)   # a worker may just be starting
                if not alive(worker()):
                    raise No("the queue is not running: render.py start, or bossy")
            w.wait(max(0.1, min(end - time.time(), 60)))   # a file or the worker's end wakes it at once
        js = [get(i) for i in ids]
        print("\n".join(f"{j['id']} {j['state']} {j['project']} {j['shot']}" + (f": {j['cmd'][j['cmd'].index('--out') + 1]}" if j["state"] == "done" and "--out" in j["cmd"][:-1] else f": render.py log {j['id']}" if j["state"] == "failed" else "") for j in js))
        for j in js:   # a warning in a log nobody opens helps nobody
            f = Q / f"{int(j['id']):05d}.log"
            for x in (f.read_text("utf-8", "replace").splitlines() if j["state"] == "done" and f.exists() else []):
                if x.startswith("LOOK: "):
                    print(f"{j['id']} {x}")
        return 0 if not gone and all(j["state"] == "done" for j in js) else 1   # a job that is not there was never finished
    elif v == "work":
        work()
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
