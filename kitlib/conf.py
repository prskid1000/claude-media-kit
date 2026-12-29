"""conf: every switch and number of the kit the owner can change. The dashboard's Settings use the same list.
Usage: python -X utf8 conf.py list | set <key> <value> | reset <key>, both --owner-said "<their words>" | log
       python -X utf8 conf.py sets | keep <name> | use <name>, both --owner-said "<their words>"     all changed settings under one name (night, travel, final week); use shows what becomes different
In code: conf.get("limits.video"). Only changed values are stored, in D:/Media/.claude/kit.json.
Not here on purpose: the guard, one GPU job at a time, rights before approval.
Files: writes kit.json, .state/settings.jsonl, .state/sets.json (every change with the owner's words).
Exit codes: 0 ok, 1 refused, 2 usage.
Sections: L98-118 sets · L119-163 command line"""
import json, os, sys, time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib import No, ROOT, broken, load, locked, save   # noqa: E402

LOG = Path(os.environ.get("MEDIA_STATE", ROOT / ".claude" / ".state")) / "settings.jsonl"
FILE = Path(os.environ.get("MEDIA_KIT", ROOT / ".claude")) / "kit.json"
# key: (area, default, allowed: list of values or (lowest, highest), what it does)
ALL = {
    "approval.mode": ("Approvals", "full", ["full", "main", "final", "crew"], "New productions wait for your yes: at every gate, at the main ones, only at the end, or never: the crew decides with an independent picky, and asks only about money, rights, privacy, deleting and publishing"),
    "limits.video": ("Tries", 3, (1, 10), "Video takes per shot before the queue refuses more"),
    "limits.image": ("Tries", 6, (1, 20), "Pictures per shot or panel"),
    "limits.voice": ("Tries", 4, (1, 10), "Takes per spoken line"),
    "limits.sfx": ("Tries", 4, (1, 10), "Takes per sound effect"),
    "limits.song": ("Tries", 8, (1, 10), "Takes per song"),
    "limits.hours": ("Tries", 0, (0, 1000), "GPU hours for one production before the queue asks you; 0 = no limit"),
    "queue.autostart": ("Queue", False, [True, False], "Start working as soon as a job is added"),
    "server.auto": ("Server", True, [True, False], "Dashboard and ComfyUI start with a media session and stop when none is open and no job runs. Switched off, what is up stays up"),
    "server.free": ("Server", 15, (0, 600), "Minutes without a job until ComfyUI gives its memory back; 0 = never"),
    "power.pause": ("Queue", 15, (0, 90), "Laptop: the queue waits below this battery percent, and unplugged below 40"),
    "power.resume": ("Queue", 30, (5, 100), "Laptop: after such a wait the queue goes on by itself at this battery percent"),
    "learn.tune": ("Learning", True, [True, False], "image make without --mp: the picture size that passed most often so far"),
    "learn.signals": ("Learning", True, [True, False], "Note every failure, refusal and repeat, so /learny can stop the cause"),
    "learn.owner": ("Learning", True, [True, False], "Keep your messages for corrections and compactions"),
    "context.check": ("Context", True, [True, False], "Remind an agent to save its state when its memory fills up"),
    "context.first": ("Context", 150000, (50000, 900000), "Tokens at the first reminder"),
    "disk.warn": ("Disk", 60, (10, 500), "Warn below this many GB free"),
    "loud.music": ("Sound", -14, (-30, -8), "Loudness of finished music, LUFS"),
    "loud.speech": ("Sound", -16, (-30, -8), "Loudness of finished speech, LUFS"),
    "loud.film": ("Sound", -16, (-30, -8), "Loudness of finished films and shorts, LUFS"),
}


def stored():
    try:
        return load(FILE)
    except (OSError, ValueError):
        return {}


def valid(k, v):
    a = ALL[k][2]
    if isinstance(a, tuple):
        return isinstance(v, (int, float)) and not isinstance(v, bool) and a[0] <= v <= a[1]
    return any(v == x and type(v) is type(x) for x in a)


def get(k):
    v = stored().get(k, ALL[k][1])
    return v if valid(k, v) else ALL[k][1]


def put(k, text, said="on the dashboard"):
    """text as typed; None = back to the default. Every change is kept with the old value."""
    if k not in ALL:
        raise No(f"no setting {k}")
    a, v = ALL[k][2], text
    if text is not None:
        if isinstance(a, tuple):
            try:
                v = float(text)
                v = int(v) if v == int(v) else v
            except (ValueError, OverflowError):
                v = None
        else:
            v = next((x for x in a if str(x).lower() == str(text).lower()), None)
        if not valid(k, v):
            raise No(f"{k}: {f'{a[0]} to {a[1]}' if isinstance(a, tuple) else ' or '.join(map(str, a))}")
    with locked("conf"):
        d, old = stored(), get(k)
        d.pop(k, None)
        if text is not None and v != ALL[k][1]:
            d[k] = v
        save(FILE, d)
    if get(k) != old:
        LOG.parent.mkdir(parents=True, exist_ok=True)
        with LOG.open("a", encoding="utf-8") as h:
            h.write(broken(LOG) + json.dumps({"at": time.strftime("%Y-%m-%dT%H:%M:%S"), "key": k, "old": old, "new": get(k), "said": said}, ensure_ascii=False) + "\n")


def crew(said):
    """No gate waits any more: only on a plain yes that the owner wrote here."""
    from lib import heard, yes
    yes(said, "crew mode")
    if not heard(said, whole=True):   # "ok" stands in many messages
        raise No("crew mode: quote the owner's stored message itself (three words or more, at least half of it), or the owner sets it on the dashboard")


# ---- sets: settings under a name
SETS = LOG.with_name("sets.json")


def sets():
    return load(SETS) if SETS.is_file() else {}


def use(name, said):
    """approval.mode is never part of a set: who decides is said each time."""
    if name not in sets():
        raise No(f"no set {name}: {', '.join(sets()) or 'none yet, conf.py keep <name>'}")
    want, out = sets()[name], []
    for k in ALL:
        v = want.get(k, ALL[k][1])
        if k != "approval.mode" and v != get(k):
            out.append(f"{k}: {get(k)} -> {v}")
            put(k, v if k in want else None, said)
    return out


# ---- command line: verbs
def main(a):
    said = a[a.index("--owner-said") + 1] if "--owner-said" in a[:-1] else ""
    if said:
        i = a.index("--owner-said")
        a = a[:i] + a[i + 2:]
    if a[:1] in (["set"], ["reset"], ["keep"], ["use"]) and not said:
        raise No("only the owner changes a setting: --owner-said \"<their words>\", or the dashboard")
    if a == ["log"]:
        print(LOG.read_text("utf-8") if LOG.exists() else "never changed")
    elif a == ["list"]:
        for k, (_, d, _, what) in ALL.items():
            print(f"{k} = {get(k)}{'' if get(k) == d else f' (default {d})'}: {what}")
    elif a == ["sets"]:
        print("\n".join(f"{n}: " + (", ".join(f"{k} {v}" for k, v in x.items()) or "all defaults") for n, x in sets().items()) or "no set yet")
    elif len(a) == 2 and a[0] == "keep":
        if not all(c.isalnum() or c in "-_ " for c in a[1]):
            raise No("a name of letters, numbers, - and _")
        LOG.parent.mkdir(parents=True, exist_ok=True)
        with locked("conf"):
            save(SETS, {**sets(), a[1]: {k: v for k, v in stored().items() if k in ALL and k != "approval.mode"}})
        print(f"kept as {a[1]}")
    elif len(a) == 2 and a[0] == "use":
        print("\n".join(use(a[1], said)) or "nothing is different")
    elif len(a) == 3 and a[0] == "set":
        if a[1] == "approval.mode" and a[2].lower() == "crew" and get(a[1]) != "crew":
            crew(said)
        put(a[1], a[2], said)
        print(a[1], "=", get(a[1]))
    elif len(a) == 2 and a[0] == "reset":
        put(a[1], None, said)
        print(a[1], "=", get(a[1]))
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
