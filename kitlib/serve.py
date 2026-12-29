"""serve: dashboard and ComfyUI are up while a media session is open, and gone when nobody needs them. A Windows task looks every 5 minutes; a session's start looks at once.
Usage: python -X utf8 serve.py status                what is open, what is up, the task
       python -X utf8 serve.py tick [--plan]         look once and set things right; --plan: only say what it would do
       python -X utf8 serve.py install | uninstall   the Windows task, for this user, without a window; without it nothing starts by itself
A media session: Claude Code opened in D:/Media, or one that started a media job. Settings (conf.py): server.auto, server.free.
Never stopped: a running job, a queue at work, a ComfyUI this kit did not start. engine.py stop keeps ComfyUI off until the next session or job.
Files: .state/: serve.json, sessions/, dash.json, engine.pid; one Windows task.
Exit codes: 0 ok, 1 failed, 2 usage.
Sections: L26-75 sessions · L76-109 page · L110-169 rules · L170-186 engine · L187-249 task · L250-298 command line"""
import json, os, subprocess, sys, time, urllib.request
from pathlib import Path
from xml.sax.saxutils import escape

sys.path.insert(0, str(Path(__file__).resolve().parent))
import conf, engine, learn, mail, render   # noqa: E402
from lib import No, ROOT, locked, save   # noqa: E402

HERE = Path(__file__).resolve().parent
STATE = render.STATE
SESSIONS = Path(os.environ.get("CLAUDE_CONFIG_DIR", Path.home() / ".claude")) / "sessions"   # Claude Code writes one file for each open session: pid, cwd, procStart
MARKS, DASH, FREED = STATE / "sessions", STATE / "dash.json", STATE / "freed"
OFF = engine.OFF
PORT, TASK, EVERY = 8210, "claude-media-kit", 5


# ---- sessions: who is working
def read(f):
    try:
        d = json.loads(f.read_text("utf-8"))
        return d if isinstance(d, dict) else {}
    except (OSError, ValueError):
        return {}


def inside(cwd):
    try:
        return bool(cwd) and Path(cwd).resolve().is_relative_to(ROOT.resolve())
    except (OSError, ValueError):
        return False


def sessions():
    """{process: start time} of every open media session."""
    out = {}
    for f in SESSIONS.glob("*.json"):
        d = read(f)
        pid, born = str(d.get("pid") or ""), str(d.get("procStart") or "")
        if pid.isdigit() and inside(d.get("cwd")) and str(render.born(pid)) == born:   # numbers are used again: the start time must fit too
            out[pid] = born
    for f in MARKS.glob("*"):
        if f.name.isdigit():
            born = f.read_text() if f.exists() else ""
            if born and str(render.born(f.name)) == born:
                out[f.name] = born
            else:
                f.unlink(missing_ok=True)
    return out


def working():
    """A queue at work, or a job on the graphics card right now."""
    if render.alive(render.worker()):
        return "the queue is at work"
    try:
        with engine.gpu(0):
            pass
    except engine.Busy:
        return "a job is on the graphics card"
    try:
        q = engine.call("/queue", timeout=5) if engine.up() else {}
    except (OSError, ValueError, engine.EngineError):
        q = {}
    return "ComfyUI's own page has jobs" if q.get("queue_running") or q.get("queue_pending") else ""


# ---- page: up, stop, start
def dash_up():
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{PORT}/", timeout=5) as r:
            return r.status == 200
    except (OSError, ValueError):
        return False


def dash_stop():
    d = read(DASH)
    if not render.alive(d if d.get("pid") else None):
        return False
    subprocess.run(["taskkill", "/PID", str(d["pid"]), "/F"], capture_output=True)
    DASH.unlink(missing_ok=True)
    return True


def dash_start():
    engine.detach([sys.executable, "-X", "utf8", str(HERE / "dash.py"), "--port", str(PORT)], cwd=ROOT)
    end = time.time() + 20
    while time.time() < end:
        if dash_up():
            return True
        time.sleep(0.5)
    return False


def dash_old():
    """The kit's code changed after this dashboard started."""
    at = read(DASH).get("at")
    return bool(at) and any(f.stat().st_mtime > at for f in HERE.glob("*.py"))


# ---- rules: what goes on and off
def idle(now=None):
    """Minutes since the last job or start of ComfyUI, None when its memory was given back since."""
    last = max((f.stat().st_mtime for f in (STATE / "jobs.jsonl", STATE / "engine.pid") if f.exists()), default=0)
    if not last or FREED.exists() and FREED.stat().st_mtime >= last:
        return None
    return ((now or time.time()) - last) / 60


def kept_off(now):
    """engine.py stop holds for the sessions that were open then; a new one brings ComfyUI back."""
    if not OFF.exists():
        return False
    return not set(now.items()) - set((read(OFF).get("sessions") or {}).items())   # starting it clears the note


def tick(plan=False):
    """What was done, in words."""
    if not conf.get("server.auto"):
        return ["off by the setting server.auto"]
    out, now, work = [], sessions(), working()

    def do(words, fn):
        try:
            r = plan or fn()
        except Exception as e:   # no window, nobody watching: status, the log and the mail must say it
            learn.signal("failure", f"{type(e).__name__}: {e}"[:200], "serve", who="serve")
            return out.append(f"{words}: FAILED, {str(e).splitlines()[0][:160] if str(e) else type(e).__name__}")
        out.append(words + {None: ": later, a job is at work", False: ": FAILED"}.get(r, ""))
    if now:
        if not dash_up():
            do("dashboard started", dash_start)
        elif dash_old():
            do("dashboard started again with the new code", lambda: dash_stop() and dash_start())
        if not engine.up():
            if not (engine.BASE / ".ready").exists():
                out.append("ComfyUI is not set up yet: setup.py install")
            elif not work and not kept_off(now):
                do("ComfyUI started", comfy_start)
        elif not work and (wait := conf.get("server.free")) and (idle() or 0) >= wait:
            do(f"no job for {wait:g} min: ComfyUI gave its memory back", comfy_free)
        return out or [f"all right: {len(now)} media session(s) open" + (f", {work}" if work else "")]
    if work:
        return [f"no media session, but {work}: all stays on"]
    if engine.ours():
        do("no media session: ComfyUI stopped", comfy_stop)
    if render.alive(read(DASH) or None):
        do("no media session: dashboard stopped", dash_stop)
    return out or ["no media session, nothing of ours is up"]


def alone(fn):
    """Only while no job holds the graphics card: one may have begun since we looked."""
    try:
        with engine.gpu(0):
            return fn()
    except engine.Busy:
        return None


# ---- engine: start, stop, free
def comfy_start():
    return alone(lambda: engine.start(holder=True))   # a tick has the lock "setup"


def comfy_stop():
    return alone(lambda: engine.stop(hold=False))


def comfy_free():
    def go():
        engine.free()
        FREED.touch()
        return True
    return alone(go)


# ---- task: the Windows task
def task_xml():
    con = Path(os.environ.get("SystemRoot", r"C:\Windows")) / "System32" / "conhost.exe"   # --headless: no window flashes up
    start = time.strftime("%Y-%m-%dT%H:%M:%S", time.localtime(time.time() + 60))
    return f"""<?xml version="1.0" encoding="UTF-16"?>
<Task version="1.2" xmlns="http://schemas.microsoft.com/windows/2004/02/mit/task">
  <RegistrationInfo><Description>Media kit: dashboard and ComfyUI on while a media session is open, off when nobody needs them (serve.py)</Description></RegistrationInfo>
  <Triggers><TimeTrigger><StartBoundary>{start}</StartBoundary><Enabled>true</Enabled><Repetition><Interval>PT{EVERY}M</Interval></Repetition></TimeTrigger></Triggers>
  <Principals><Principal id="Author"><LogonType>InteractiveToken</LogonType><RunLevel>LeastPrivilege</RunLevel></Principal></Principals>
  <Settings><MultipleInstancesPolicy>IgnoreNew</MultipleInstancesPolicy><DisallowStartIfOnBatteries>false</DisallowStartIfOnBatteries>
    <StopIfGoingOnBatteries>false</StopIfGoingOnBatteries><StartWhenAvailable>true</StartWhenAvailable><ExecutionTimeLimit>PT{EVERY}M</ExecutionTimeLimit><Enabled>true</Enabled></Settings>
  <Actions Context="Author"><Exec><Command>{escape(str(con))}</Command><Arguments>{escape(f'--headless "{sys.executable}" -X utf8 "{HERE / "serve.py"}" tick')}</Arguments></Exec></Actions>
</Task>"""


def schtasks(*a):
    return subprocess.run(["schtasks", *a], capture_output=True, text=True, errors="replace", timeout=60)


def installed():
    return schtasks("/Query", "/TN", TASK).returncode == 0


def install():
    f = STATE / "task.xml"
    STATE.mkdir(parents=True, exist_ok=True)
    f.write_text(task_xml(), "utf-16")
    try:
        r = schtasks("/Create", "/F", "/TN", TASK, "/XML", str(f))
    finally:
        f.unlink(missing_ok=True)
    if r.returncode:
        raise No(f"Windows refused the task: {(r.stderr or r.stdout).strip()}")


def uninstall():
    if not installed():
        return False
    if (r := schtasks("/Delete", "/F", "/TN", TASK)).returncode:
        raise No(f"Windows kept the task: {(r.stderr or r.stdout).strip()}")
    return True


def note(words):
    """The last look and the last hundred changes, for status and for finding a fault. ComfyUI failing three times in a row waits for the next session."""
    old = read(STATE / "serve.json").get("fails")
    old = old if isinstance(old, dict) else {}
    bad = {w.split(": FAILED")[0]: w for w in words if "FAILED" in w}   # each thing has its own count
    fails = {k: old.get(k, 0) + 1 for k in bad}
    save(STATE / "serve.json", {"at": time.strftime("%Y-%m-%dT%H:%M:%S"), "did": words, "fails": fails})
    for k, w in bad.items():
        if fails[k] == 1:
            mail.event(f"start and stop by itself: {w}. engine.py status; it stays: kitty")
    if fails.get("ComfyUI started", 0) >= 3:
        save(OFF, {"sessions": sessions()})
        mail.event("ComfyUI did not start three times: no more tries until the next session or job. kitty reads .state/logs/comfyui.log")
    if not words[0].startswith(("all right", "no media session, ", "off by")):
        f = STATE / "logs" / "serve.log"
        f.parent.mkdir(parents=True, exist_ok=True)
        old = f.read_text("utf-8", "replace").splitlines()[-99:] if f.exists() else []
        f.write_text("\n".join([*old, time.strftime("%d %b %H:%M ") + "; ".join(words)]) + "\n", "utf-8")


# ---- command line: verbs
def main(a):
    if a == ["status"]:
        s, last = sessions(), read(STATE / "serve.json")
        print(f"media sessions open: {len(s)}\ndashboard: {'up http://127.0.0.1:' + str(PORT) if dash_up() else 'down'}\nComfyUI: {'up ' + engine.URL if engine.up() else 'down'}{' (kept off until the next session or job)' if OFF.exists() else ''}")
        print(f"Windows task: {f'every {EVERY} min' if installed() else 'missing: serve.py install'}" + (f"\nlast look {last['at'][11:16]}: {'; '.join(last['did'])}" if last else ""))
    elif a == ["session"]:   # the start hook: without the task nothing would stop them again
        if not installed():
            return 0
        end = time.time() + 20
        while not sessions() and time.time() < end:   # Claude may write its session file a moment after the hook
            time.sleep(0.5)
        return main(["tick"])
    elif a in (["tick"], ["tick", "--plan"]):
        if len(a) == 2:
            print("\n".join(tick(plan=True)))
            return 0
        try:
            with locked("serve", 1), locked("setup", 0):   # setup.py holds the second while it changes ComfyUI
                try:
                    words = tick()
                except Exception as e:   # a file in use for a moment: the next look tries again, but it is written down
                    words = [f"the look itself: FAILED, {type(e).__name__}: {e}"[:200]]
                note(words)
        except No:
            words = ["another look or the setup is at work"]
        print("\n".join(words))
        return any("FAILED" in w for w in words)
    elif a == ["install"]:
        install()
        print(f"Windows task {TASK}: every {EVERY} min")
    elif a == ["uninstall"]:
        print("task removed" if uninstall() else "there was no task")
        if why := working():
            print(f"{why}: ComfyUI and the dashboard stay up, and nothing stops them later. Then: engine.py stop, and serve.py uninstall once more")
        else:
            print("; ".join(w for w, done in (("ComfyUI stopped", engine.ours() and comfy_stop()), ("dashboard stopped", dash_stop())) if done) or "nothing of ours was up")
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except (No, engine.EngineError) as x:
        print("FAILED:", x)
        sys.exit(1)
