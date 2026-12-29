"""lib: the shared asset library. A character, place or voice is made once, approved by the owner, then every film, episode, short and manga uses that exact version.
Usage: python -X utf8 lib.py new <kind>/<name> "<look or sound in words>" [--tags a,b]     kinds: character costume place prop voice music sound style graphic
       lib.py put <id> <role>=<file> ...        add files to the draft (needed: character face front side back; costume front back, or front alone with seen_only="<where, from which side>" for a small part; place wide; prop main; voice sample; more roles are free, a place also reverse)
       lib.py drop <id> <role> ...              take files out of the draft
       lib.py facts <kind>                      what a sheet of this kind must say in words before it can be approved
       lib.py set <id> <field>=<value> ...      change the draft (value may be JSON)
       lib.py rights <id> clear|look|change --closest "<work or none>" --why "<text>"      righty's answer, needed before approve
       lib.py approve <id> --owner-said "<the owner's words>"      locks the draft as the next version; --test: only for a test production, recorded as not judged
       lib.py approve <id> --by picky      the same without the owner, only when the setting approval.mode is crew, the rights answer is clear and the job log shows that every file was made here (a voice: designed)
       lib.py show <id>[@n] · list [word] · check · where <id>[@n] · impact <id>
Files: D:/Media/library/<kind>s/<name>/{asset.json, draft/, v001/ ...}. A project pins versions in its project.json "assets": {"character/mira": 2}.
Files: library/<kind>s/<name>/: asset.json, v001 ..., draft/. Reads .state/owner.jsonl to confirm a yes.
Exit codes: 0 ok, 1 refused or a problem, 2 usage.
Sections: L38-143 productions · L144-381 basics · L382-530 assets · L531-621 approval · L622-653 overview · L654-735 command line"""
import contextlib, hashlib, json, os, random, re, shutil, stat, sys, tempfile, time
from pathlib import Path

ROOT = Path(os.environ.get("MEDIA_ROOT", Path(__file__).resolve().parents[2]))
WORK = ROOT / ".claude" / ".runtime" / "work"   # temporary and of no production: the kit's own. A production has projects/<name>/work: bench(), care.py desk
LIB = ROOT / "library"
ROOMS = {"design", "refs", "characters", "places", "props", "shots", "pages", "panels", "stills", "takes", "lines", "sound", "scores", "parts", "footage", "notes", "fonts", "faults", "measure", "out", "release", "work", "tools"}   # a production's own folders
FACTS = {   # what a finished sheet says in words, beside its pictures: what is not written here comes out different in every shot
    "character": {"height": "in cm, or beside the others", "build": "", "hair": "shape, colour, how it falls", "skin": "", "wears": "each piece with colour or tone; which costume/ is the main one"},
    "costume": {"pieces": "each with colour or tone, pattern and its size, shoes too", "materials": "cloth, leather: how it folds and shines", "state": "new, worn, wet"},
    "place": {"when": "country, years, hour", "light": "from where, how strong, colour; what stays dark", "materials": "walls, floor, sky: surface and age", "things": "what always stands there and where"},
    "prop": {"size": "beside a hand or a person", "materials": "each part: metal, wood; dull or shining", "parts": "from end to end", "held": "how a hand holds it, or: never held"},
    "voice": {"age": "", "tone": "height, colour, speed", "accent": "", "says": "names and words with how they are spoken, or: none special"},
    "music": {"tempo": "beats a minute", "key": "", "mood": "", "instruments": "", "used": "for whom or what it plays"},
    "sound": {"source": "what makes it, on what", "room": "near or far, dry or in which room", "used": "where it is heard"},
    "style": {"line": "or lens and grain, when filmed", "colours": "the few that carry the work, as values; or black, greys, white", "light": "", "never": "what this style never shows"},
    "graphic": {"font": "", "colours": "as values", "smallest": "size at which it can still be read"},
}
INSIDE = ROOMS | {"tmp", "cast", "songs"}   # no production lies in a folder of such a name
KINDS = {"character": ["face", "front", "side", "back"], "costume": ["front", "back"], "place": ["wide"], "prop": ["main"],
         "voice": ["sample"], "music": ["song"], "sound": ["sound"], "style": ["plate"], "graphic": ["main"]}   # files an approval needs


# ---- productions: a short name for commands, a folder people can read
_codes = {}


def code(d):
    """The short name of the production in this folder: from its project.json, also a damaged one; without it the folder's own."""
    try:
        s = (f := Path(d) / "project.json").stat()
        if _codes.get(f, ("",))[0] != (s.st_mtime_ns, s.st_size):
            t = f.read_text("utf-8", "replace")
            try:
                n = json.loads(t).get("name")
            except (ValueError, AttributeError):
                n = m[1] if (m := re.search(r'"name":\s*"([^"]+)"', t)) else ""
            _codes[f] = (s.st_mtime_ns, s.st_size), n if isinstance(n, str) else ""
        n = _codes[f][1]
    except OSError:
        n = ""
    if not n:   # damaged: studio.py new wrote the name a second time
        try:
            n = (Path(d) / ".name").read_text("utf-8", "replace").strip()
            n = n if re.fullmatch(r"[a-z0-9][a-z0-9-]*", n) else ""
        except OSError:
            pass
    return n or (x if re.fullmatch(r"[\w-]+", x := Path(d).name) and x == x.lower() else re.sub(r"[^a-z0-9]+", "-", x.lower()).strip("-"))


holds = lambda names: "project.json" in names or "series.json" in names


class Shelf(type(Path())):
    """projects/. PROJECTS / "tide-s01-e03" is the folder that holds this production, for instance projects/Tide/Season 1/Episode 3 - Arrival: people read the folder, commands use the short name."""
    strict = True   # the page only reads and shows the first of two; a command must never guess

    twins, seen = (), {}

    def with_segments(self, *a):
        return Path(*a)

    def homes(self):
        """{short name: folder} of every production, looked up anew; of two with one name the first is in it, the rest in twins."""
        out, todo, self.twins = {}, [(str(self), 0)], []
        while todo:
            d, deep = todo.pop(0)
            try:
                with os.scandir(d) as it:
                    xs = sorted(it, key=lambda x: x.name)
            except OSError:
                continue
            if deep and holds([x.name for x in xs]):
                if (n := code(d)) in out:
                    self.twins.append((n, Path(d)))
                else:
                    out[n] = Path(d)
            if deep < 5:
                todo += [(x.path, deep + 1) for x in xs if x.is_dir(follow_symlinks=False) and not x.name.startswith(".") and (not deep or x.name.lower() not in INSIDE)]
        self.seen = out
        return out

    def __truediv__(self, k):
        n, _, rest = str(k).replace("\\", "/").partition("/")
        f = getattr(self, "seen", {}).get(n)
        if not f or not any((f / x).is_file() for x in ("project.json", "series.json")):   # new, or somebody gave the folder another name
            f = self.homes().get(n) or Path(self, n)
        if self.strict and (two := [d for x, d in getattr(self, "twins", ()) if x == n]):
            raise No(f"two folders have the short name {n}: {f.name} and {two[0].name}. Nothing was done. The copy needs another \"name\" in its project.json, or it leaves projects/")
        return f / rest if rest else f

    def glob(self, pattern, **k):
        head, _, rest = pattern.partition("/")
        if head != "*":
            return super().glob(pattern, **k)
        hs = list(self.homes().values())
        hs += [d for d in (self.iterdir() if self.is_dir() else ()) if d.is_dir() and not any(d == h or d in h.parents for h in [*hs, *(t for _, t in self.twins)])]   # a second folder of one name is no production: care.py tree tells
        return iter(hs if not rest else [f for h in hs for f in (h.glob(rest) if "*" in rest else [h / rest]) if f.exists()])


PROJECTS = Shelf(ROOT / "projects")


def owned(f):
    """(folder of the production this file belongs to, the path inside it), or None. The nearest one: an episode lies inside the folder of its series."""
    top, r = PROJECTS.resolve(), Path(f).resolve()
    if top not in r.parents:
        return None
    parts = r.relative_to(top).parts
    k = next((k for k in range(len(parts), 0, -1) if any(Path(top, *parts[:k], x).is_file() for x in ("project.json", "series.json"))), 1)
    return Path(PROJECTS, *parts[:k]), "/".join(parts[k:])


def own(h):
    """All files of a production, without those of the works that lie inside its folder."""
    todo = [(str(h), 0)]
    while todo:
        d, deep = todo.pop()
        try:
            with os.scandir(d) as it:
                xs = list(it)
        except OSError:
            continue
        if deep and holds([x.name for x in xs]):
            continue
        todo += [(x.path, 1) for x in xs if x.is_dir(follow_symlinks=False)]
        yield from (Path(x.path) for x in xs if x.is_file())


# ---- basics: refusals, files, locks
def trial():
    """True only for the throwaway productions of ops.py: a folder ops-root-... that lies directly in the PC's folder for temporary files."""
    r = PROJECTS.resolve().parent
    return r.name.startswith("ops-root-") and r.parent == Path(tempfile.gettempdir()).resolve()


class No(Exception):
    pass


class Damaged(ValueError):
    """A file of the kit's own that cannot be read: half written, or changed by hand. Uncaught it ends a command with this one sentence."""


def last_word(kind, e, trace, old=sys.excepthook):
    if issubclass(kind, Damaged):
        print(f"NO: {e}", file=sys.stderr)
    else:
        old(kind, e, trace)


sys.excepthook = last_word


OLD = {"producer": "bossy", "writer": "scripty", "director": "camy", "artist": "arty", "inker": "inky", "mangaka": "panely", "designer": "posty", "animator": "toony", "sound": "soundy",   # old names
       "music": "tuney", "editor": "cutty", "effects": "fxy", "critic": "picky", "continuity": "matchy", "rights": "righty", "researcher": "rechy", "keeper": "kitty", "reader": "revy"}   # old names


# who("critic-2") -> "picky-2"   # old names
def who(x):
    """The present name of one of the crew; every other word comes back as it is. Used where a role is typed or read from a record: old records are never rewritten."""
    m = re.fullmatch(r"([a-z]+)(-.*)?", x) if isinstance(x, str) else None
    return OLD.get(m[1], m[1]) + (m[2] or "") if m else x


def crew_args(a):
    """The words of a command, with the present name after --by, --from and --role. <verb> --help: only the lines about that verb."""
    if a[1:2] and a[1] in ("--help", "-h") and (t := about(sys.modules["__main__"].__doc__ or "", a[0])):
        print(t)
        sys.exit(2)
    return [who(x) if i and a[i - 1] in ("--by", "--from", "--role") else x for i, x in enumerate(a)]


def about(doc, verb):
    """The lines of a help text that show this verb, each with the lines that go on after it."""
    out, on = [], False
    for l in doc.splitlines():
        new = re.match(r"(Usage:)?\s+python -X utf8|\S", l)
        on = bool(re.search(rf"(\.py (?:[a-z-]+ ?\| ?)*|· |\| ){re.escape(verb)}(?![\w-])", l)) if new else on or bool(re.match(rf"\s+{re.escape(verb)}(?![\w-])", l))
        out += [l.strip()] if on else []
    return "\n".join(out)


def patient(fn):
    """Windows refuses to replace a file that another process reads at that moment: try again for 10 seconds, at uneven times: two that wait alike meet again and again."""
    end = time.time() + 10
    while True:
        try:
            return fn()
        except PermissionError:
            if time.time() > end:
                raise
            time.sleep(random.uniform(0.005, 0.06))


def bench(sub, *files):
    """Where a result without a name of its own goes: into the work folder INSIDE the production its files come from; nobody's: the kit's own."""
    for f in files:
        if (x := owned(f)) and x[1]:
            return x[0] / "work" / sub
    return WORK / "kit" / sub


def load(p):
    t = patient(p.read_bytes)
    try:
        return json.loads(t.decode("utf-8"))   # wrong bytes are a ValueError too
    except ValueError as e:
        raise Damaged(f"{p} is damaged ({e}). A shot, page or script: care.py old \"{p}\" lists good copies; project.json: studio.py mend") from None


def kept(p, empty):
    """A state file of the kit; a damaged one goes aside and the work goes on with an empty one."""
    p = Path(p)
    if not p.exists():
        return empty
    try:
        return load(p)
    except Damaged:
        aside = p.with_name(f"{p.stem}.damaged-{time.strftime('%Y%m%d-%H%M%S')}{p.suffix}")
        try:
            patient(lambda: p.replace(aside))
        except OSError:
            return empty
        import mail   # late
        if p.name not in ("mail.jsonl", "mail-seen.json"):
            mail.event(f"{p.name} was damaged and is put aside as {aside.name}: look what of it can be saved")
        return empty


def save(p, d):
    swap(p, json.dumps(d, ensure_ascii=False, indent=1) + "\n")


def swap(p, text):
    """The whole new text or the whole old one, whatever happens."""
    p.parent.mkdir(parents=True, exist_ok=True)
    t = p.with_name(f"{p.name}.{os.getpid()}.tmp")
    with t.open("w", encoding="utf-8", newline="\n") as h:
        h.write(text)
        h.flush()
        os.fsync(h.fileno())   # a power cut leaves the old file or the new one, never half
    patient(lambda: t.replace(p))


def views(s):
    """[(second in the take, view)] of a shot file: the shot itself, then each of its "cuts" inside the same take."""
    return [(0.0, s), *((c.get("at", 0.0), c) for c in s.get("cuts") or [])]


def talk(s):
    """Every spoken line of a shot, those of its cuts too; "at" counts from the start of the take."""
    return [v["line"] for _, v in views(s) if v.get("line")]


def lines(p):
    """The rows of a .jsonl file; half a line after a crash is left out, the rest still counts."""
    out = []
    for l in p.read_text("utf-8", "replace").splitlines() if p.exists() else []:
        try:
            out.append(json.loads(l))
        except ValueError:
            pass
    return out


def broken(p):
    """What must stand before a new row: a line end, when a power cut left half a line. Called inside the lock of that file."""
    try:
        with open(p, "rb") as h:
            h.seek(-1, 2)
            return "" if h.read(1) == b"\n" else "\n"
    except OSError:   # new or empty
        return ""


class Watch:
    """Wakes when a file in a folder is written, made, renamed or deleted, or when the followed process ends: Windows tells, nobody asks again and again. Make it (and follow) BEFORE the first look, then nothing is missed between look and wait."""
    p = pid = None

    def __init__(self, folder):
        import ctypes
        folder.mkdir(parents=True, exist_ok=True)
        self.k = ctypes.WinDLL("kernel32", use_last_error=True)
        self.k.FindFirstChangeNotificationW.restype = ctypes.c_void_p
        self.k.FindFirstChangeNotificationW.argtypes = [ctypes.c_wchar_p, ctypes.c_int, ctypes.c_uint32]
        self.k.OpenProcess.restype = ctypes.c_void_p
        self.k.CloseHandle.argtypes = [ctypes.c_void_p]
        self.k.WaitForMultipleObjects.argtypes = [ctypes.c_uint32, ctypes.c_void_p, ctypes.c_int, ctypes.c_uint32]
        self.k.FindNextChangeNotification.argtypes = self.k.FindCloseChangeNotification.argtypes = [ctypes.c_void_p]
        self.h = self.k.FindFirstChangeNotificationW(str(folder), 0, 0x19)   # names, sizes, times of writing
        if self.h in (None, ctypes.c_void_p(-1).value):
            self.h = None

    def follow(self, pid):
        """Its end wakes too. One process at a time; one that is gone already is seen by the caller's own look."""
        if pid and pid != self.pid:
            self.leave()
            self.pid, self.p = pid, self.k.OpenProcess(0x100000, 0, int(pid))   # may wait for it, nothing else

    def leave(self):
        if self.p:
            self.k.CloseHandle(self.p)
            self.p = None

    def wait(self, most):
        """True when something changed or the process ended, False after so many seconds: what tells nobody (a battery) is looked at then."""
        import ctypes
        if not self.h:
            time.sleep(min(most, 1))
            return False
        hs = [h for h in (self.h, self.p) if h]
        n = self.k.WaitForMultipleObjects(len(hs), (ctypes.c_void_p * len(hs))(*hs), 0, int(most * 1000))
        if n == 0:
            self.k.FindNextChangeNotification(self.h)
        elif n == 1 and self.p:
            self.leave()   # an ended process would wake for ever
        else:
            if n != 0x102:   # the waiting itself failed: never spin
                time.sleep(min(most, 1))
            return False
        return True

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.leave()
        if self.h:
            self.k.FindCloseChangeNotification(self.h)
            self.h = None

    def __del__(self):
        self.__exit__()


@contextlib.contextmanager
def locked(name, wait=30):
    """Agents work side by side: read, change and write of one file is one step."""
    import msvcrt
    p = Path(os.environ.get("MEDIA_STATE", ROOT / ".claude" / ".state")) / "locks" / f"{name}.lock"
    p.parent.mkdir(parents=True, exist_ok=True)
    t = time.time()
    with open(p, "a+") as h:
        while True:
            try:
                h.seek(0)
                msvcrt.locking(h.fileno(), msvcrt.LK_NBLCK, 1)
                break
            except OSError:
                if time.time() - t > wait:
                    raise No(f"{name} is locked for {wait} s by another process") from None
                time.sleep(0.05)
        try:
            yield
        finally:
            h.seek(0)
            msvcrt.locking(h.fileno(), msvcrt.LK_UNLCK, 1)


def split(i):
    m = re.fullmatch(r"([a-z]+)/([a-z0-9][a-z0-9-]*)(?:@(\d+))?", i)
    if not m or m[1] not in KINDS:
        raise No(f"bad id {i}: <kind>/<name-in-lower-case>, kinds: {' '.join(KINDS)}")
    return m[1], m[2], int(m[3]) if m[3] else None


# ---- assets: versions, drafts, data
def home(i):
    k, n, _ = split(i)
    return LIB / f"{k}s" / n


def entry(i):
    p = home(i) / "asset.json"
    if not p.exists():
        raise No(f"no such asset: {i}")
    return load(p)


def version(i):
    """(number, folder, data) of id or id@n; no number = the current approved one."""
    e, n = entry(i), split(i)[2]
    n = n or e["current"]
    if not n:
        raise No(f"{i} is not approved yet")
    d = home(i) / f"v{n:03d}"
    if not d.exists():
        raise No(f"{i}: no version {n}")
    return n, d, load(d / "data.json")


def hashes(d):
    return {f.name: hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted(d.iterdir()) if f.is_file()}


def fingerprint(draft):
    """What the rights answer was about: any later change of a file or the words asks for a new one."""
    d = load(draft / "data.json")
    d.pop("rights", None)
    h = {k: v for k, v in hashes(draft).items() if k != "data.json"}
    return hashlib.sha256(json.dumps([d, h], sort_keys=True).encode()).hexdigest()


def heal(i):
    """A power cut between locking a version and noting it left a folder nobody knows: it is the draft again."""
    d = home(i) / "draft"
    if not d.exists() and (home(i) / "asset.json").exists():
        lost = [v for v in sorted(home(i).glob("v[0-9][0-9][0-9]")) if str(int(v.name[1:])) not in load(home(i) / "asset.json")["versions"]]
        if lost:
            lost[-1].rename(d)


def draft(i):
    heal(i)
    d = home(i) / "draft"
    if not d.exists():   # a change starts from the approved version
        _, v, _ = version(i.split("@")[0])
        shutil.copytree(v, d, copy_function=shutil.copyfile)
        data = load(d / "data.json")
        data.pop("rights", None)
        save(d / "data.json", data)
    return d


def new(i, text, tags):
    k, n, _ = split(i)
    h = home(i)
    if h.exists():
        raise No(f"{i} exists: ids are never used twice")
    save(h / "asset.json", {"id": f"{k}/{n}", "kind": k, "current": 0, "tags": tags, "versions": {}})
    save(h / "draft" / "data.json", {"id": f"{k}/{n}", "text": text, "never_change": [], "files": {}, "made": time.strftime("%Y-%m-%d")})


def put(i, pairs):
    d = draft(i)
    data = load(d / "data.json")
    for p in pairs:
        role, _, f = p.partition("=")
        src = Path(f)
        if not f or not re.fullmatch(r"[a-z0-9_]+", role) or not src.is_file():
            raise No(f"wanted <role>=<file>, got {p}")
        if (ROOT / "reference").resolve() in src.resolve().parents:
            raise No(f"{src.name} comes from reference/: other people's work is for study and tests only, never an asset")
        t = d / f"{role}{src.suffix.lower()}"
        new = d / f".{t.name}.part"
        shutil.copyfile(src, new)   # first the new one: it may be made from the very file it replaces
        by = maker(src)
        if role in data["files"]:
            (d / data["files"][role]).unlink(missing_ok=True)
        new.replace(t)
        data["files"][role] = t.name
        data.setdefault("made_by", {})[role] = by
    save(d / "data.json", data)


def maker(f):
    """Which job made this file, from the job log: tells righty the model."""
    log = Path(os.environ.get("MEDIA_STATE", ROOT / ".claude" / ".state")) / "jobs.jsonl"
    want = str(Path(f).resolve()).lower()
    for r in reversed(lines(log)):
        if want in [x.lower() for x in r.get("made", [])]:
            return f"{r['tag']} {(r.get('settings') or {}).get('model', '')} seed {r.get('seed')} job {r['id']}"
    return "unknown"


def proven(f):
    """The kind of job on this PC that made exactly this content, or "unknown". Names and labels do not count, and what was made from a file of unknown origin is unknown too: a retouched photo stays a photo."""
    s = Path(os.environ.get("MEDIA_STATE", ROOT / ".claude" / ".state"))
    want = hashlib.sha256(Path(f).read_bytes()).hexdigest()
    tags, ours = {r["id"]: r["tag"] for r in lines(s / "jobs.jsonl") if r.get("id")}, {}
    for r in lines(s / "made.jsonl"):   # in the order of the work, so every source comes before its result; rows before 29 Dec 2026 name no sources, so a cloned voice among them counts as unknown
        if (tag := r.get("tag") or tags.get(r["job"])) and ("from" in r or tag != "voice.clone") and all(x in ours for x in r.get("from", [])):
            ours.update(dict.fromkeys(r["sha"], tag))
    return ours.get(want, "unknown")


def drop(i, roles):
    d = draft(i)
    data = load(d / "data.json")
    for r in roles:
        if r not in data["files"]:
            raise No(f"{i} has no file {r}")
        (d / data["files"].pop(r)).unlink(missing_ok=True)
        data.get("made_by", {}).pop(r, None)
    save(d / "data.json", data)


def change(i, pairs):
    d = draft(i)
    data = load(d / "data.json")
    for p in pairs:
        k, eq, v = p.partition("=")
        if not eq or k in ("id", "files", "rights", "made_by"):
            raise No(f"cannot set {p}")
        try:
            v = json.loads(v)
        except ValueError:
            pass
        if k not in (*FACTS[split(i)[0]], *data, "text", "never_change", "consent", "licence", "source", "tags", "note"):
            print(f"{k} is no field anybody reads: {', '.join(FACTS[split(i)[0]])}, text, never_change")
        data[k] = v
    save(d / "data.json", data)


KEYS = re.compile(r"(hf_|sk-|ghp_|gho_|glpat-|xox[a-z]-|AIza)[A-Za-z0-9_-]{12,}|AKIA[0-9A-Z]{16}|eyJ[\w-]{15,}\.[\w.-]{15,}|(?i:(?<=password)|(?<=passwd)|(?<=token)|(?<=secret)|(?<=api key)|(?<=api_key))\s*(?:[:=]|is)\s*\S{6,}")


def mask(t):
    """Keys and passwords never go into the kit's own files."""
    return KEYS.sub(" [hidden]", str(t))


NOT_YES = re.compile(r"\?|\b(no|not|nope|never|don'?t|dont|isn'?t|wait|later|but|if|unless|except|until|wrong|bad|change|redo|nahi|nahin|mat)\b", re.I)


# ---- approval: words, rights, the yes
def yes(said, what):
    """An approval is a plain yes. "Not yet, the face is wrong" once would have locked the asset."""
    if not said or not said.strip():
        raise No(f"only the owner approves {what}: --owner-said \"<their words>\"")
    if m := NOT_YES.search(said):
        raise No(f"'{said[:80]}' is no plain yes to {what} ('{m[0]}'): do what it asks, show the result, ask again")
    return said


def heard(said, whole=False):
    """Did the owner write these words here? The hook keeps their messages. whole: at least three words, half of that message or more, and no 'not' or 'but' in the rest of it."""
    import os
    plain = lambda t: " ".join(re.findall(r"\w+", t.lower()))
    f = Path(os.environ.get("MEDIA_STATE", ROOT / ".claude" / ".state")) / "owner.jsonl"
    if not (q := plain(said)) or whole and len(q.split()) < 3:
        return False
    return any(r.get("by", "owner") == "owner" and f" {q} " in f" {(t := plain(r['text']))} " and (not whole or len(q) * 2 >= len(t) and not NOT_YES.search(r['text'])) for r in lines(f))


def rights(i, level, closest, why):
    if level not in ("clear", "look", "change") or not closest or not why:
        raise No("rights <id> clear|look|change --closest <work or none> --why <text>")
    heal(i)
    d = home(i) / "draft"
    if not d.exists():
        raise No(f"{i} has no draft")
    data = load(d / "data.json")
    data["rights"] = {"level": level, "closest": closest, "why": why, "on": time.strftime("%Y-%m-%d"), "of": fingerprint(d)}
    save(d / "data.json", data)


def bare_facts(k, data):
    """The facts of its kind that a sheet leaves open."""
    return [f"{f}{f' ({w})' if w else ''}" for f, w in FACTS[k].items() if len(str(data.get(f) or "").strip()) < 2]


def approve(i, said, test=False, by=None):
    k, n, _ = split(i)
    heal(i)
    e, d = entry(i), home(i) / "draft"
    if by is not None:
        import conf   # late: conf needs lib
        if said is not None or test:
            raise No("--by stands alone: never together with the owner's words or --test")
        if by.rstrip("-0123456789") != "picky":
            raise No("--by picky: nobody passes their own work")
        if conf.get("approval.mode") != "crew":
            raise No(f"only the owner approves {i}: the setting approval.mode is not crew")
    if test and not said:
        raise No("--test needs --owner-said \"<their words that allow a test>\"")
    if not test and by is None:
        yes(said, i)
    if not d.exists():
        raise No(f"{i} has no draft")
    data = load(d / "data.json")
    small = k in ("character", "costume") and len(str(data.get("seen_only") or "").strip()) > 11
    gone = [r for r in (["front"] if small else KINDS[k]) if r not in data["files"]]
    if gone:
        raise No(f"{i} still needs: {', '.join(gone)}" + ("" if small or k not in ("character", "costume") else f". A small part, never seen from there: lib.py set {i} seen_only=\"<the panels or shots, from which side>\""))
    import grade   # late: it needs this one
    if grade.on(home(i)) and (gone := bare_facts(k, data)):
        raise No(f"{i}: its sheet does not say {'; '.join(gone)}. lib.py set {i} <field>=\"...\"")
    r = data.get("rights") or {}
    if r.get("of") != fingerprint(d):
        raise No(f"{i} has no rights answer for this exact draft: righty looks first")
    if r["level"] == "change":
        raise No(f"{i} must change first: {r['why']}")
    if by is not None and r["level"] != "clear":
        raise No(f"{i}: the rights answer is '{r['level']}', that is for the owner: {r['why']}")
    if k == "voice" and not data.get("consent"):
        raise No("a voice needs consent on record: lib.py set <id> consent=\"designed\" or whose voice, who said yes, when")
    if by is not None:   # what came from outside may be a real person: the job log tells, not a word somebody typed
        own = {"voice": ("voice.design",), "sound": ("sfx.", "song.", "audio.")}.get(k, ("image.", "video.", "voice.design", "sfx.", "song."))
        odd = [f"{r} ({m})" for r, f in data["files"].items() if not (m := proven(d / f)).startswith(own)]
        if odd or (k == "voice" and str(data["consent"]).strip().lower() != "designed"):
            raise No(f"{i}: {', '.join(odd) or 'its consent is not designed'}: not made here from words alone as far as the job log shows, maybe a real person: only the owner approves it")
    if by is not None:
        if grade.on(home(i)):
            grade.shut("<project>", grade.lacks("", i))
    v = max([0, *map(int, e["versions"])]) + 1
    t = home(i) / f"v{v:03d}"
    d.rename(t)
    e["versions"][str(v)] = {"on": time.strftime("%Y-%m-%d"), **({"passed_by": by} if by is not None else {"owner_said": said}), **({} if by is not None else {"test": "locked for a test, the owner has not judged it"} if test else {} if heard(said) else {"unconfirmed": "these words are in no stored message of the owner"}), "rights": r["level"], "files": hashes(t)}
    e["current"] = v
    save(home(i) / "asset.json", e)
    for f in t.iterdir():
        f.chmod(stat.S_IREAD)
    return v


# ---- overview: lists, checks, use
def assets():
    return [load(p)["id"] for p in sorted(LIB.glob("*/*/asset.json"))]


def check():
    """Approved files must still be the approved files; projects must point at versions that exist."""
    bad = []
    for i in assets():
        for n, v in entry(i)["versions"].items():
            d = home(i) / f"v{int(n):03d}"
            now = hashes(d) if d.exists() else {}
            bad += [f"{i}@{n}: {f} changed or missing" for f, h in v["files"].items() if now.get(f) != h]
    for p in PROJECTS.glob("*/project.json"):
        for i, n in load(p).get("assets", {}).items():
            try:
                version(f"{i}@{n}")
            except No as e:
                bad.append(f"{code(p.parent)}: {e}")
    return bad


def where(i):
    """[(project, version, [shots])]: a shot names its assets in shots/*.json "assets": [ids]."""
    a, n, out = i.split("@")[0], split(i)[2], []
    for p in sorted(PROJECTS.glob("*/project.json")):
        v = load(p).get("assets", {}).get(a)
        if v and (not n or v == n):
            out.append((code(p.parent), v, [s.stem for s in sorted((p.parent / "shots").glob("*.json")) if a in load(s).get("assets", [])]))
    return out


# ---- command line: verbs
def main(a):
    if len(a) < 1:
        print(__doc__)
        return 2
    opt = {"--test": 1} if "--test" in a else {}
    a = [x for x in a if x != "--test"]
    for k in ("--tags", "--closest", "--why", "--owner-said", "--by"):
        if k in a:
            j = a.index(k)
            opt[k] = a[j + 1] if j + 1 < len(a) else ""
            del a[j:j + 2]
    v, r = a[0], a[1:]
    if v in ("new", "put", "drop", "set", "rights", "approve"):
        with locked("library"):
            return do(v, r, opt)
    return do(v, r, opt)


def do(v, r, opt):
    if v == "new" and len(r) == 2:
        new(r[0], r[1], [t for t in opt.get("--tags", "").split(",") if t])
        print(f"{r[0]}: draft made, needs {', '.join(KINDS[split(r[0])[0]])}")
    elif v == "put" and len(r) > 1:
        put(r[0], r[1:])
        print("in the draft:", " ".join(sorted(load(draft(r[0]) / "data.json")["files"])))
    elif v == "drop" and len(r) > 1:
        drop(r[0], r[1:])
        print("in the draft:", " ".join(sorted(load(draft(r[0]) / "data.json")["files"])))
    elif v == "set" and len(r) > 1:
        change(r[0], r[1:])
    elif v == "rights" and len(r) == 2:
        rights(r[0], r[1], opt.get("--closest"), opt.get("--why"))
        print(f"{r[0]}: rights {r[1]} recorded")
    elif v == "approve" and len(r) == 1:
        n = approve(r[0], opt.get("--owner-said"), "--test" in opt, opt.get("--by"))
        print(f"{r[0]}@{n} approved and locked")
        import conf, mail   # late: both need lib
        crew = conf.get("approval.mode") == "crew"
        for p, o, s in where(r[0]):
            if o != n:
                for to in ("bossy", "camy"):
                    mail.event(f"{r[0]} has version {n}; {p} still uses {o} in {len(s)} shots: {' '.join(s[:12])}. Nothing changes before {'camy' if crew else 'the owner'} decides.", p, to)
        for p, o, s in where(r[0]):
            if o != n:
                print(f" {p} still uses @{o} in {len(s)} shots: impact {r[0]}, then {'camy chooses' if crew else 'ask the owner'}")
    elif v == "show" and len(r) == 1:
        n, d, data = version(r[0]) if entry(r[0])["current"] or "@" in r[0] else ("draft", home(r[0]) / "draft", load(home(r[0]) / "draft" / "data.json"))
        print(f"{r[0].split('@')[0]}@{n} {d}\n{json.dumps(data, ensure_ascii=False)}")
    elif v == "facts" and len(r) == 1 and r[0] in FACTS:
        print("\n".join(f"{f}: {w}" if w else f for f, w in FACTS[r[0]].items()))
    elif v == "list":
        for i in assets():
            e = entry(i)
            line = f"{i:<28} {'@' + str(e['current']) if e['current'] else 'draft':<6} {'draft open ' if e['current'] and (home(i) / 'draft').exists() else ''}{' '.join(e['tags'])}"
            if not r or r[0].lower() in line.lower():
                print(line)
    elif v == "check":
        bad = check()
        print(*(f"PROBLEM {b}" for b in bad) if bad else ["library OK"], sep="\n")
        return 1 if bad else 0
    elif v in ("where", "impact") and len(r) == 1:
        cur = entry(r[0])["current"]
        for p, n, s in where(r[0]):
            if v == "where" or n != cur:
                print(f"{p}: @{n}{f' (current @{cur})' if n != cur else ''}: {len(s)} shots {' '.join(s)}")
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    try:
        import owner
        sys.exit(main(crew_args(owner.enter("lib.py", sys.argv[1:]))))
    except Exception as e:
        if type(e).__name__ != "No":   # owner.py has read this file a second time: its No is another one
            raise
        import learn
        learn.refused(e)
        sys.exit(1)
