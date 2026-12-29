"""ops: every operation on pictures, clips, sound, speech, songs: which command does it, and the proof that it works.
Usage: python -X utf8 ops.py find "<words>" [--kind image|video|av|audio|music]    the command for what you want to do
       python -X utf8 ops.py list [--kind K] [--missing]      all of them in groups, with their state
       python -X utf8 ops.py try <id ...> | --kind K [--with none|comfy|gpu]     runs them on made samples and measures the result; none: no ComfyUI, comfy: ComfyUI but no big model, gpu: the models. Slow ones into the queue: render.py add -- ops.py try ...
       python -X utf8 ops.py table            counts, what was never tried, what failed last time
A row (operations/<kind>.json): id, group, name, status have|part|missing|no, needs none|comfy|gpu, command, measure, check, value, build or why_no.
goes: the things of place.py its result can be, the usual one first.
command: {picture} {picture2} {face} {face_open} {face_shut} {cutout} {mask} {clip} {clip2} {speech_clip} {mask_clip} {sound} {sound2} {speech} {speech2} {song} {song2} {srt} {abc} are samples; {out} the result without suffix; " ; " parts two commands.
{project}: a production of its own for this row; files: what lies in it before, {"edit.json": {...}, "takes/s01-v1.mp4": "{clip}"}, samples by name also inside.
measure: a line of Python over measure.py; out = the first file that came out, outs = all, made("*.pdf") = the first with such a name, text = what was printed, s = the samples by name.
Files: reads operations/*.json; writes .state/ops.json (when each was tried, with what result); samples and results into a temporary folder.
Exit codes: 0 ok, 1 something failed, 2 usage, 3 GPU busy.
Sections: L65-163 samples · L164-403 try"""
import concurrent.futures, contextlib, fnmatch, hashlib, importlib, io, json, os, re, shlex, shutil, subprocess, sys, tempfile, threading, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
if "try" in sys.argv[1:2] and "MEDIA_ROOT" not in os.environ:   # productions of a trial never lie among the real ones; read once, when lib is loaded
    import atexit
    os.environ["MEDIA_ROOT"] = tempfile.mkdtemp(prefix="ops-root-")
    atexit.register(shutil.rmtree, os.environ["MEDIA_ROOT"], True)
import engine, measure, place   # noqa: E402
from lib import No, PROJECTS, locked, save   # noqa: E402

BOOK = HERE.parent / "operations"
KINDS = ("image", "video", "av", "audio", "music")
NEEDS = ("none", "comfy", "gpu")
FIELDS = {"id", "group", "name", "who", "status", "needs", "command", "files", "measure", "check", "value", "build", "why_no", "exit", "sources", "goes"}


def rows(kind=None):
    out = []
    for k in KINDS if not kind else (kind,):
        if (f := BOOK / f"{k}.json").is_file():
            out += [{**r, "kind": k} for r in json.loads(f.read_text("utf-8"))]
    return out


def lint():
    """What a row must have so that it can be believed."""
    bad, seen = [], set()
    for r in rows():
        i = r.get("id", "?")
        bad += [f"{i}: twice"] if i in seen else []
        seen.add(i)
        bad += [f"{i}: field {k} is not known" for k in r if k not in FIELDS | {"kind"}]
        if not (g := r.get("goes") or []) or [x for x in g if x not in place.THINGS and x not in place.WAYS]:
            bad.append(f"{i}: goes {g}: where does its result belong? place.py things")
        if r.get("status") not in ("have", "part", "missing", "no"):
            bad.append(f"{i}: status {r.get('status')}")
        elif r["status"] == "have":
            bad += [f"{i}: no {k}" for k in ("command", "measure", "needs") if not r.get(k)]
            if r.get("needs") not in NEEDS:
                bad.append(f"{i}: needs {r.get('needs')}")
            try:
                compile(r.get("measure") or "0", i, "eval")
            except SyntaxError as e:
                bad.append(f"{i}: measure: {e.msg}")
        elif r["status"] == "no" and not r.get("why_no"):
            bad.append(f"{i}: no why_no")
    return bad


# ---- samples: made here, the same each time
def draw(d):
    import cv2, numpy as np
    from PIL import Image, ImageDraw
    y, x = np.mgrid[0:360, 0:640].astype(np.float32)
    a = np.stack([60 + x / 5, 90 + y / 4, 150 - x / 8 + y / 10], -1) + np.random.default_rng(1).normal(0, 2, (360, 640, 1))
    im = Image.fromarray(a.clip(0, 255).astype(np.uint8))
    p = ImageDraw.Draw(im)
    p.ellipse((200, 80, 440, 300), fill=(205, 40, 40)), p.rectangle((60, 220, 160, 320), fill=(240, 240, 235)), p.line((0, 340, 640, 330), fill=(20, 20, 25), width=4)
    im.save(d / "picture.png")
    b = Image.new("RGB", (640, 360), (40, 70, 60))
    p = ImageDraw.Draw(b)
    for k in range(0, 640, 40):
        p.rectangle((k, 0, k + 19, 359), fill=(70, 110 + k // 8, 90))
    p.ellipse((300, 60, 420, 180), fill=(250, 220, 120))
    b.save(d / "picture2.png")
    m = Image.new("L", (640, 360), 0)
    ImageDraw.Draw(m).ellipse((200, 80, 440, 300), fill=255)
    m.save(d / "mask.png")
    c = im.convert("RGBA")
    c.putalpha(m)
    c.crop((190, 70, 450, 310)).save(d / "cutout.png")
    f = np.full((512, 512, 3), (205, 190, 175), np.uint8)   # a drawn head: enough for geometry, not for a face finder
    cv2.ellipse(f, (256, 270), (120, 160), 0, 0, 360, (225, 180, 150), -1), cv2.ellipse(f, (256, 150), (135, 80), 0, 0, 360, (40, 25, 20), -1)
    for ex in (205, 307):
        cv2.circle(f, (ex, 255), 14, (250, 250, 250), -1), cv2.circle(f, (ex, 255), 7, (50, 30, 20), -1)
    cv2.ellipse(f, (256, 350), (40, 12), 0, 0, 180, (150, 50, 50), -1)
    Image.fromarray(f).save(d / "face.png")
    g = f.copy()
    cv2.ellipse(g, (256, 352), (34, 24), 0, 0, 360, (90, 20, 25), -1)
    Image.fromarray(g).save(d / "face_open.png")
    for ex in (205, 307):
        cv2.circle(f, (ex, 255), 16, (225, 180, 150), -1), cv2.line(f, (ex - 14, 257), (ex + 14, 257), (90, 50, 40), 3)
    Image.fromarray(f).save(d / "face_shut.png")


def sing(d):
    """sound: a tone with a gap; sound2: hiss; song: chords and clicks at 120 a minute; speech: bursts like syllables, a real voice only for the models."""
    import numpy as np, wave
    R = 48000
    def put(n, x):
        x = np.stack([x, x], -1) if x.ndim == 1 else x
        with wave.open(str(d / n), "wb") as w:
            w.setnchannels(2), w.setsampwidth(2), w.setframerate(R), w.writeframes((x.clip(-1, 1) * 32767).astype("<i2").tobytes())
    t = np.arange(4 * R) / R
    put("sound.wav", 0.3 * np.sin(2 * np.pi * 440 * t) * ((t < 1.8) | (t > 2.6)))
    g = np.random.default_rng(2)
    put("sound2.wav", np.stack([g.normal(0, 0.05, 3 * R), g.normal(0, 0.05, 3 * R)], -1))
    def tune(bars, bpm, root):
        beat = int(R * 60 / bpm)
        x = np.zeros(bars * 4 * beat)
        for i in range(bars * 4):
            s = [0, 5, 7, 0][i // 4 % 4]   # I IV V I
            k = np.arange(beat) / R
            for n in (0, 4, 7, 12):
                x[i * beat:(i + 1) * beat] += 0.09 * np.sin(2 * np.pi * root * 2 ** ((s + n) / 12) * k) * np.exp(-2.5 * k)
            c = min(1200, beat)
            x[i * beat:i * beat + c] += (0.35 if i % 4 == 0 else 0.2) * g.normal(0, 1, c) * np.exp(-np.arange(c) / 200)
        return x
    put("song.wav", tune(8, 120, 261.63)), put("song2.wav", tune(8, 100, 220.0))
    x, at = np.zeros(4 * R), 0.3
    for i in range(14):
        n = int(R * (0.13 + 0.03 * (i % 3)))
        k = np.arange(n) / R
        f0 = 130 + 12 * (i % 4)
        v = sum(np.sin(2 * np.pi * f0 * h * k) / h * (2.2 if 500 < f0 * h < 900 or 1500 < f0 * h < 1900 else 1) for h in range(1, 22))
        a = int(at * R)
        x[a:a + n] += 0.13 * v * np.hanning(n)
        at += n / R + (0.55 if i in (4, 9) else 0.03)
    put("speech.wav", x + g.normal(0, 0.0008, len(x)))
    put("speech2.wav", np.interp(np.arange(0, len(x), 1.3), np.arange(len(x)), x) + g.normal(0, 0.0008, len(np.arange(0, len(x), 1.3))))


def samples(d, voice=False):
    """name -> path. The same files for every row: a command that changes its source is found."""
    d = Path(d)
    d.mkdir(parents=True, exist_ok=True)
    draw(d), sing(d)
    q = lambda *a: subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-y", *map(str, a)], check=True)
    x = ("-c:v", "libx264", "-crf", 12, "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k")
    lav = lambda t: ("-f", "lavfi", "-i", t)
    move = "color=0x305060:s=640x360:r=24:d={0}[a];color=0xe0a040:s=90x90:r=24:d={0}[b];[a][b]overlay=x=100+60*t:y=120"   # not drawbox: there t is the thickness, and nothing moved
    q(*lav("testsrc2=s=640x360:r=24:d=6"), *lav("sine=440:r=48000:d=6"), *x, d / "clip.mp4")   # each with a tone of its own: whose sound is heard?
    q(*lav(move.format(6)), *lav("sine=880:r=48000:d=6"), *x, d / "clip2.mp4")
    q(*lav(move.format(4)), "-i", d / "speech.wav", *x, d / "speech_clip.mp4")
    q(*lav("color=black:s=640x360:r=24:d=6[a];color=white:s=90x90:r=24:d=6[b];[a][b]overlay=x=100+60*t:y=120"), *x, d / "mask_clip.mp4")
    (d / "srt.srt").write_text("1\n00:00:00,300 --> 00:00:01,400\nThe lamp is still burning.\n\n2\n00:00:01,600 --> 00:00:02,800\nCome in, the tea is hot.\n", "utf-8")
    (d / "abc.abc").write_text("X:1\nT:Lamp\nM:4/4\nL:1/8\nQ:1/4=92\nK:C\n% verse\nV:1\n\"C\" C2 E2 G2 E2 | \"F\" F2 A2 c2 A2 | \"G\" G2 B2 d2 B2 | \"C\" c8 |]\n", "utf-8")
    s = {f.stem: f for f in d.iterdir() if f.is_file()}
    if voice:   # the models want a real voice: designed once by our own, no person
        v = engine.STATE / "ops" / "speech.flac"
        if not v.is_file():
            import media
            v.parent.mkdir(parents=True, exist_ok=True)
            media.main(["voice", "design", "--voice", "female, middle-aged", "--text", "The lamp is still burning. Come in, the tea is hot.", "--out", str(v.with_suffix(""))])
        s["speech"] = v
    return s


# ---- try: run and measure
class Split(io.TextIOBase):
    """What each thread prints, apart: commands run side by side in one Python."""
    def __init__(self, real):
        self.real, self.own = real, threading.local()

    def write(self, t):
        b = getattr(self.own, "b", None)
        return (b or self.real).write(t)

    def flush(self):
        self.real.flush()


def words(c, s, out):
    """The words of a command with its samples in place. No shell: paths with blanks stay whole."""
    return [re.sub(r"\{(\w+)\}", lambda m: str(out) if m[1] == "out" else str(s[m[1]]), w) for w in shlex.split(c, posix=True)]


def one(r, s, d, split):
    """(ok, why, seconds). ok only when the command ended as it should and the measure is true."""
    t0, home = time.time(), d / r["id"].replace("/", "_")
    may = r["exit"] if isinstance(r.get("exit"), list) else [r.get("exit") or 0]   # [0, 1]: a cut whose line no ear knows gets FIX where the hearing model is installed
    home.mkdir()
    out, given = home / "r", set()
    if "{project}" in r["command"]:
        if os.environ.get("MEDIA_ROOT") is None:
            return False, "a production needs MEDIA_ROOT: only through ops.py try or the test", 0
        name = "t-" + re.sub(r"[^a-z0-9]+", "-", r["id"].lower())
        s, home = {**s, "project": name}, PROJECTS / name
        shutil.rmtree(home, ignore_errors=True)
        for f, v in {"project.json": {"name": name, "kind": "film", "stage": "brief", "next": "", "assets": {}, "approved": {}, "faults": [], "gates_off": []}, **r.get("files", {})}.items():
            (home / f).parent.mkdir(parents=True, exist_ok=True)
            full = lambda t: re.sub(r"\{(\w+)\}", lambda m: Path(s[m[1]]).as_posix() if m[1] in s and m[1] != "project" else name if m[1] == "project" else m[0], t)
            if isinstance(v, str) and re.fullmatch(r"\{\w+\}", v):
                shutil.copyfile(s[v[1:-1]], home / f)
            else:
                (home / f).write_text(full(v if isinstance(v, str) else json.dumps(v)), "utf-8")
            given.add(home / f)
    split.own.b = io.StringIO()
    try:
        code = 0
        for c in r["command"].split(" ; "):
            script, *a = words(c, s, out)
            m = importlib.import_module(Path(script).stem)
            try:
                if script == "hear.py":   # it needs ComfyUI's Python: as its own process, as everybody starts it
                    p = subprocess.run([sys.executable, "-X", "utf8", m.__file__, *a], capture_output=True, encoding="utf-8", errors="replace")
                    print(p.stdout + (p.stderr if p.returncode else ""))
                    code = p.returncode
                else:
                    code = m.main(a)
            except SystemExit as e:
                code = e.code if isinstance(e.code, int) or e.code is None else 1
                if code not in (0, None):
                    raise
            if code not in (0, None) and code not in may:
                return False, f"ended with {code}: {split.own.b.getvalue()[-900:]}", time.time() - t0
        if (code or 0) not in may:
            return False, f"ended with {code or 0}, wanted {r['exit']}", time.time() - t0
        outs = sorted((f for h in {home, out.parent} for f in h.rglob("*") if f.is_file() and f not in given), key=lambda f: (f.stem != "r", f.suffix != ".mp4", f.name))
        env = {**{k: getattr(measure, k) for k in dir(measure) if not k.startswith("_")}, "s": s, "outs": outs, "out": outs[0] if outs else None, "made": lambda p: next((f for f in outs if fnmatch.fnmatch(f.name, p)), None), "text": split.own.b.getvalue()}
        ok = eval(r["measure"], env)   # our own list, read with the code
        if not bool(ok):
            return False, "measured something else: " + "; ".join(f"{p.strip()} = {show(p, env)}" for p in calls(r["measure"]))[:400], time.time() - t0
        return True, "", time.time() - t0
    except (Exception, SystemExit) as e:
        return False, f"{type(e).__name__}: {str(e)[:300]}", time.time() - t0
    finally:
        split.own.b = None


def calls(t):
    """The function calls inside a measure, to say what they gave."""
    import ast
    return list(dict.fromkeys(ast.unparse(n) for n in ast.walk(ast.parse(t, mode="eval")) if isinstance(n, ast.Call) and getattr(n.func, "id", "") not in ("near", "all", "any", "len", "abs", "max", "min")))[:4]


def show(p, env):
    try:
        v = eval(p, env)
        return repr(v)[:90]
    except Exception as e:
        return type(e).__name__


def run(rs, hands=6):
    """[(row, ok, why, seconds)]. Models one after the other, the rest side by side."""
    with tempfile.TemporaryDirectory(prefix="ops-", ignore_cleanup_errors=True) as t:
        d, split = Path(t), Split(sys.stdout)
        s = samples(d / "samples", any(r["needs"] == "gpu" for r in rs))
        sums = {k: hashlib.sha256(f.read_bytes()).hexdigest() for k, f in s.items()}
        for m in {c.split()[0] for r in rs for c in r["command"].split(" ; ")}:
            importlib.import_module(Path(m).stem)   # once, before the threads
        import media
        for m in set(media.MORE.values()):
            importlib.import_module(m)
        with contextlib.redirect_stdout(split), concurrent.futures.ThreadPoolExecutor(hands if all(r["needs"] == "none" for r in rs) else 1) as ex:
            out = list(ex.map(lambda r: (r, *one(r, s, d, split)), rs))
        if hurt := [k for k, f in s.items() if hashlib.sha256(f.read_bytes()).hexdigest() != sums[k]]:
            raise No(f"a command wrote over its source: {', '.join(hurt)}")
        return out


def mark(done):
    with locked("ops"):
        f = engine.STATE / "ops.json"
        d = json.loads(f.read_text("utf-8")) if f.is_file() else {}
        for r, ok, why, sec in done:
            d[r["id"]] = {"at": time.strftime("%Y-%m-%dT%H:%M:%S"), "ok": ok, "why": why, "seconds": round(sec, 1), "of": hashlib.sha256((r["command"] + r.get("measure", "")).encode()).hexdigest()[:10]}
        f.parent.mkdir(parents=True, exist_ok=True)
        save(f, d)


# ---- look up
def goes(r):
    """Where the result of a row belongs, in words."""
    return " | ".join(f"--goes <project>/{x}/<item> -> {place.THINGS[x][0]}" if x in place.THINGS else place.WAYS[x] for x in r.get("goes", []))


def descriptions():
    """{"image hatch": the words its own help uses}"""
    import importlib, media   # late
    out = {}
    for m in set(media.MORE.values()):
        for (k, v), (_, _, what, _) in importlib.import_module(m).VERBS.items():
            out[f"{k} {v}"] = set(re.findall(r"\w+", f"{v} {what}".lower()))
    for k in KINDS:   # the verbs of media.py itself: what its help says
        for r in rows(k):
            c = (r.get("command") or "").split(" ; ")[-1].split()
            if c[:1] == ["media.py"] and len(c) > 2 and (x := " ".join(c[1:3])) not in out and (t := media.helps(*c[1:3])):
                out[x] = set(re.findall(r"\w+", f"{c[2]} {t}".lower()))
    return out


ALIKE = {"remove": "off out away take", "delete": "off out away remove", "without": "off out remove", "erase": "out remove", "metronome": "click", "noise": "denoise hiss", "noisy": "denoise noise", "greenscreen": "green chroma", "bluescreen": "blue chroma",
         "subtitle": "captions", "subtitles": "captions", "blurry": "sharper", "photo": "picture", "vocals": "voice", "instrumental": "karaoke", "shorten": "trim", "enlarge": "upscale", "bigger": "upscale", "slower": "speed", "faster": "speed", "louder": "loudness"}   # what people say: what we call it


def stem(w):
    """breathing, breaths, breath: one word."""
    return re.sub(r"(ing|al|ed|es|s)$", "", w) if len(w) > 5 else w


def find(q, kind=None, n=8):
    want = [w for w in re.findall(r"\w+", q.lower()) if len(w) > 1 and w not in ("a", "an", "the", "to", "of", "in", "on", "it", "is", "and", "or", "my", "me", "from", "for", "with", "by", "at", "make", "into", "this", "that", "some", "how", "do", "can")] or re.findall(r"\w+", q.lower())
    said = descriptions()
    own = lambda r: said.get(" ".join((r.get("command") or "").split(" ; ")[-1].split()[1:3]), set())
    text = lambda r: (f"{r['id']} {r['name']}".lower(), f"{r['group']} {r.get('command', '')} {r.get('who', '')}".lower())
    all_ = [(r, name, {stem(x) for x in re.findall(r"[a-z0-9]+", name)}, {stem(x) for x in re.findall(r"[a-z0-9]+", rest)}, {stem(x) for x in own(r)}) for r in rows(kind) for name, rest in [text(r)]]
    rare = {w: 1 / (1 + sum(w in h | t | o for _, _, h, t, o in all_)) ** 0.6 for q_ in want for w in map(stem, (q_, *ALIKE.get(q_, "").split()))}   # "hum" says more than "recording"

    def point(w, name, heads, rest, mine):
        return rare[w] * (5 * (w in heads) + (w in name and len(w) > 4) + (w in rest) + 3 * (w in mine))

    def score(r, *x):
        return sum(max(point(stem(w), *x), *(0.9 * point(stem(k), *x) for k in ALIKE.get(w, "").split()), 0) for w in want)
    rs = [(score(*x), x[0]) for x in all_]
    best = max((x for x, _ in rs), default=0)
    hits = [r for x, r in sorted((y for y in rs if y[0] and y[0] * 2 >= best), key=lambda y: (y[1]["status"] != "have", -y[0]))][:n]   # what we can do first
    return [f"{r['id']}: {r['name']}\n   " + (r["command"] if r["status"] in ("have", "part") else f"NOT POSSIBLE YET{': ' + r['why_no'] if r.get('why_no') else ''}") + (" (only in part)" if r["status"] == "part" else "") + ("" if r["status"] == "no" else f"\n   goes to: {goes(r)} · done by: {by(r)}{first(r)}") for r in hits]


def table():
    f = engine.STATE / "ops.json"
    tried, out = json.loads(f.read_text("utf-8")) if f.is_file() else {}, [f"{'':8}{'have':>6}{'part':>6}{'missing':>9}{'no':>5}{'tried ok':>10}{'failed':>8}"]
    fresh = lambda r: (t := tried.get(r["id"])) and t["of"] == hashlib.sha256((r["command"] + r.get("measure", "")).encode()).hexdigest()[:10]
    never, bad = [], []
    for k in KINDS:
        rs = rows(k)
        have = [r for r in rs if r["status"] == "have"]
        good = [r for r in have if fresh(r) and tried[r["id"]]["ok"]]
        fail = [r for r in have if fresh(r) and not tried[r["id"]]["ok"]]
        never += [r["id"] for r in have if not fresh(r)]
        bad += [f"FAILED {r['id']}: {tried[r['id']]['why'][:160]}" for r in fail]
        n = lambda s: sum(r["status"] == s for r in rs)
        out.append(f"{k:8}{n('have'):6}{n('part'):6}{n('missing'):9}{n('no'):5}{len(good):10}{len(fail):8}")
    return out + bad + ([f"never tried as they are now: {len(never)}: {', '.join(never[:40])}"] if never else [])


# ---- command line
def first(r):
    """What must be there before it, inside a production."""
    import ready   # late
    x = dict.fromkeys(s for t in r.get("goes") or [] for s in ready.THINGS.get(t, ()))
    return f"\n   first: {', '.join(x)}, as far as the kind of work has them" if x else ""


def by(r):
    """Whose work a row is: its last command decides."""
    import owner   # late
    c = (r.get("command") or "").split(" ; ")[-1].split()
    return "" if not c else "nobody" if (o := owner.owners(c)) is None else " or ".join(o) or "free for all"


def main(a):
    val = lambda k, d=None: a[a.index(k) + 1] if k in a[:-1] else d
    r = [x for i, x in enumerate(a) if not x.startswith("--") and (not i or a[i - 1] not in ("--kind", "--with"))]
    v, kind = (r[0] if r else ""), val("--kind")
    if kind and kind not in KINDS:
        raise No(f"--kind {' | '.join(KINDS)}")
    if v == "find" and len(r) > 1:
        print(*(find(" ".join(r[1:]), kind) or ["nothing like it in the list: `reversy` or `rechy` looks for a way"]), sep="\n")
    elif v == "list":
        g = {}
        for x in rows(kind):
            if "--missing" not in a or x["status"] in ("missing", "part"):
                g.setdefault(f"{x['kind']}: {x['group']}", []).append(x["id"].split("/")[-1] + {"have": "", "part": " (part)", "missing": " (missing)", "no": " (no)"}[x["status"]])
        print(*(f"{k}: {', '.join(xs)}" for k, xs in g.items()), sep="\n")
    elif v == "table":
        print(*table(), sep="\n")
    elif v == "try":
        need = val("--with", "none")
        if need not in NEEDS:
            raise No(f"--with {' | '.join(NEEDS)}")
        rs = [x for x in rows(kind) if x["status"] == "have" and (x["id"] in r[1:] if len(r) > 1 else x["needs"] == need)]
        if lost := set(r[1:]) - {x["id"] for x in rs}:
            raise No(f"not in the list as something we have: {', '.join(sorted(lost))}")
        if not rs:
            raise No("nothing to try")
        t0, done = time.time(), run(rs)
        mark(done)
        bad = [x for x in done if not x[1]]
        print(*(f"FAILED {x['id']}: {why}" for x, _, why, _ in bad), f"{len(done) - len(bad)} of {len(done)} right, {time.time() - t0:.0f} s", sep="\n")
        return 1 if bad else 0
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except engine.Busy as e:
        print("BUSY:", e)
        sys.exit(3)
    except (No, engine.EngineError) as e:
        print("FAILED:", e)
        sys.exit(1)
