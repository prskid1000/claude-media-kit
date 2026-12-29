"""clips: more verbs for clips: sound with the picture untouched, time, form, colour, effects, layers, masks, repair, delivery, subtitles, checks.
Usage: python -X utf8 media.py <kind> <verb> <file...> [--out <path without suffix>] [options]     the door is media.py; media.py <kind> prints every verb
       python -X utf8 clips.py plant <fault> <file> <new file>     puts a known fault into a clip, for the tests: PLANTS below names them
Places and sizes are shares of the picture, 0 to 1 from the left top. Points in time: "0=0.2,0.5;2=0.8,0.5" (second=values), straight lines between them.
Files: writes <out>.<suffix>, nothing else. No model, no graphics card, unless the line says so.
Exit codes: those of media.py.
Sections: L34-181 basics · L182-285 pictures · L286-532 sound · L533-742 time · L743-861 form · L862-986 follow · L987-1178 colour · L1179-1343 effects ·
L1344-1418 changes · L1419-1681 layers · L1682-1819 masks · L1820-2243 repair · L2244-2508 subtitles · L2509-2810 delivery · L2811-3102 checks · L3103-3537 by
itself · L3538-3762 models · L3763-4036 models, sound and depth"""
import collections, copy, difflib, json, math, re, shutil, subprocess, sys, tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cutting, engine, media, words   # noqa: E402
from media import EVEN, EngineError, Graph, X264, ff, probe, seen, square   # noqa: E402

VERBS = {}
AAC = ["-c:a", "aac", "-b:a", "256k"]
STILL = (".png", ".jpg", ".jpeg", ".webp", ".bmp")
TIME = {"--from": {"dest": "start", "type": float, "default": 0.0}, "--to": {"dest": "end", "type": float}}
NUM = lambda d=None: {"type": float, "default": d}
INT = lambda d=None: {"type": int, "default": d}
ON = {"action": "store_true"}


def verb(name, use, what, /, **opts):
    """Puts a function into VERBS; the options as keywords: db=NUM(-10) is --db."""
    def put(fn):
        VERBS[("video", name)] = (fn, use, what, {**(TIME if opts.pop("time", False) else {}), **{"--" + k.replace("_", "-"): v for k, v in opts.items()}})
        return fn
    return put


# ---- basics: files, lengths, points in time
def film(f):
    p = probe(f)
    if not p["video"] or Path(f).suffix.lower() in STILL:
        raise EngineError(f"{f} has no moving picture")
    return p


def heard(f):
    p = film(f)
    if not p["audio"]:
        raise EngineError(f"{f} has no sound: media.py video dub lays one in")
    return p


def rate(v):
    """The pictures a second as a fraction. A phone writes changing rates: then the middle one."""
    for k in ("r_frame_rate", "avg_frame_rate"):
        if 1 <= eval_rate(v.get(k)) <= 121:
            return v[k]
    return "24/1"


def eval_rate(t):
    a, _, b = str(t).partition("/")
    try:
        return float(a) / float(b or 1)
    except (ValueError, ZeroDivisionError):
        return 0.0


def fps(v):
    return eval_rate(rate(v))


def count(p):
    """Pictures of the clip at its own steady rate."""
    return max(1, round(seen(p) * fps(p["video"])))


def flat(v, r=None):
    """First filters of every graph: steady rate from second 0, square pixels, even sides."""
    w, h = square(v)
    return f"fps={r or rate(v)}:start_time=0," + (EVEN if w == v["width"] // 2 * 2 else f"scale={w}:{h}:flags=lanczos") + ",setsar=1"


def hdr(v):
    return v.get("color_transfer") in ("smpte2084", "arib-std-b67")


def encode(v, tags=True):
    """H.264 as the kit makes it, with the colour tags of the source: without them a player guesses."""
    out = list(X264)
    for k, opt in (("color_primaries", "-color_primaries"), ("color_transfer", "-color_trc"), ("color_space", "-colorspace")):
        if tags and v.get(k) not in (None, "", "unknown", "reserved", "gbr"):
            out += [opt, v[k]]
    return [*out, "-movflags", "+faststart"]


def own(p, i=0):
    """The sound of input i goes along bit for bit where MP4 can hold it."""
    if not p["audio"]:
        return []
    return ["-map", f"{i}:a"] + (["-c:a", "copy"] if p["audio"]["codec_name"] in ("aac", "mp3", "ac3", "eac3", "alac", "opus", "flac") else AAC)


def filtered(o, chain, p=None, ins=(), out=None, sec=None, tags=True):
    """The picture through one chain, or through a graph with [0:v] in and [v] out; the sound stays as it is."""
    F, out = o.files[0], out or Path(f"{o.out}.mp4")
    p = p or film(F)
    g = chain if "[v]" in chain else f"[0:v]{flat(p['video'])},{chain}[v]"
    ff("-i", F, *ins, "-filter_complex", g + ";[v]format=yuv420p[vv]", "-map", "[vv]", *encode(p["video"], tags), *own(p), *(["-t", f"{sec:.4f}"] if sec else []), out)
    return {"files": [out]}


def points(text, n, name):
    """'0=1,2;3=4,5' -> [(0.0, [1, 2]), (3.0, [4, 5])]; one group without a second stands for the whole time."""
    out = []
    for x in re.split(r"[;\s]+", str(text).strip()):
        t, _, v = x.rpartition("=")
        try:
            t, v = float(t or 0), [float(y) for y in v.split(",")]
        except ValueError:
            raise EngineError(f"{name}: {x} is not second=value, like 0=0.5;2=0.8") from None
        if not (len(v) in n if isinstance(n, tuple) else len(v) == n):
            raise EngineError(f"{name}: {x} has {len(v)} values, wanted {n}")
        out.append((t, v))
    if any(b[0] <= a[0] for a, b in zip(out, out[1:])) or out[0][0] < 0:
        raise EngineError(f"{name}: the seconds must rise from 0 on")
    return out


def at(ps, t, ease=False):
    """The values at one second."""
    if t <= ps[0][0]:
        return ps[0][1]
    for (a, x), (b, y) in zip(ps, ps[1:]):
        if t < b:
            k = (t - a) / (b - a)
            k = k * k * (3 - 2 * k) if ease else k
            return [p + (q - p) * k for p, q in zip(x, y)]
    return ps[-1][1]


def curve(ps, k=0):
    """The same as an FFmpeg expression of t."""
    return cutting.along([[t, v[k]] for t, v in ps], 0, 1)


def box(text, name="--box"):
    try:
        b = [float(x) for x in str(text).split(",")]
    except ValueError:
        b = []
    if len(b) != 4 or not (b[2] > 0 and b[3] > 0 and b[0] >= -0.001 and b[1] >= -0.001 and b[0] + b[2] <= 1.001 and b[1] + b[3] <= 1.001):
        raise EngineError(f"{name} is x,y,width,height in shares of the picture, inside it: 0.4,0.3,0.2,0.2")
    return b


def span(o, p):
    """--from and --to inside the clip."""
    a, b = o.start, o.end if o.end is not None else p["seconds"]
    if not 0 <= a < b or a >= p["seconds"]:
        raise EngineError(f"--from before --to, both inside the clip ({p['seconds']:.2f} s)")
    return a, min(b, p["seconds"])


def rgb(c, name="--color"):
    if not re.fullmatch(r"#?[0-9a-fA-F]{6}", c or ""):
        raise EngineError(f"{name} is a colour like #ff8800")
    return tuple(int(c.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4))


def path(f):
    """A file name inside a filter."""
    return "'" + str(Path(f).resolve()).replace("\\", "/").replace(":", "\\:").replace("'", r"\'") + "'"


def scenes(f):
    """The seconds of the cuts, a flash is none."""
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostdin", "-i", str(f), "-an", "-vf", "scale=320:-2,scdet=t=10", "-f", "null", "-"], capture_output=True, text=True, encoding="utf-8", errors="replace").stderr
    out = []
    for t in (float(x) for x in re.findall(r"lavfi\.scd\.time: ?([\d.]+)", r)):
        if t - (out[-1] if out else 0) >= 0.2:
            out.append(t)
    return out


# ---- pictures: one after the other through Python, a long clip never lies in memory
def matrix(v):
    return "bt709" if v.get("color_space") == "bt709" else "bt2020" if str(v.get("color_space")).startswith("bt2020") else "bt601"


def reading(f, vf, w, h, pix="bgr24", seek=()):
    """Every picture as an array height x width x colours."""
    import numpy as np
    v = probe(f)["video"]
    clear = ["-c:v", {"vp8": "libvpx", "vp9": "libvpx-vp9"}[v["codec_name"]]] if v["codec_name"] in ("vp8", "vp9") else []   # FFmpeg's own decoder drops the transparency
    n = w * h * {"bgr24": 3, "bgra": 4, "gray": 1}[pix]
    with tempfile.TemporaryFile() as err:
        q = subprocess.Popen(["ffmpeg", "-v", "error", "-nostdin", *map(str, seek), *clear, "-i", str(f), "-map", "0:v:0", "-vf", f"{vf},scale={w}:{h}:flags=lanczos+accurate_rnd+full_chroma_int,format={pix}", "-f", "rawvideo", "-"], stdout=subprocess.PIPE, stderr=err)
        try:
            while len(b := q.stdout.read(n)) == n:
                yield np.frombuffer(b, np.uint8).reshape((h, w) if pix == "gray" else (h, w, -1))
            if q.wait() and b"rror" in (err.seek(0), err.read())[1]:
                raise EngineError(f"cannot read {f} to its end")
        finally:
            q.kill()
            q.stdout.close()
            q.wait()


class Writer:
    """Takes pictures, gives a clip. sound: more FFmpeg words with their inputs, input 0 is the picture."""
    def __init__(self, out, w, h, r, v, ins=(), sound=(), pix="bgr24", codec=None):
        self.err = tempfile.TemporaryFile()
        m = matrix(v)
        vf = f"scale=out_color_matrix={m}:out_range=tv:flags=accurate_rnd+full_chroma_int+bicubic," if codec is None else ""
        self.q = subprocess.Popen([str(x) for x in ["ffmpeg", "-v", "error", "-nostdin", "-y", "-f", "rawvideo", "-pix_fmt", pix, "-s", f"{w}x{h}", "-r", r, "-i", "-", *ins, "-map", "0:v", *sound, "-vf", vf + "setsar=1", *(encode(v)[:8] if codec is None else codec), *(encode(v)[12:] if codec is None else []), out]], stdin=subprocess.PIPE, stderr=self.err)
        self.n = 0

    def put(self, im):
        try:
            self.q.stdin.write(im.tobytes())
        except OSError:
            self.close()
            raise EngineError("the encoder stopped") from None
        self.n += 1

    def close(self):
        try:
            self.q.stdin.close()
        except OSError:
            pass
        if self.q.wait():
            self.err.seek(0)
            raise EngineError("ffmpeg: " + self.err.read().decode("utf-8", "replace").strip()[-500:])
        self.err.close()

    def __enter__(self):
        return self

    def __exit__(self, kind, *_):
        if kind:
            self.q.kill()
            self.q.wait()
        else:
            self.close()


def redraw(o, fn, p=None, wide=None):
    """fn(picture, number, second) -> picture, for each one; the sound stays. A generator fn takes the whole row of pictures: it may look ahead."""
    import inspect
    F = o.files[0]
    p = p or film(F)
    v = p["video"]
    if hdr(v):
        raise EngineError("an HDR clip: first media.py video hdr F --to sdr")
    (w, h), r, out = square(v), fps(v), Path(f"{o.out}.mp4")
    W, H = wide or (w, h)
    ims = reading(F, flat(v), w, h)
    with Writer(out, W, H, rate(v), v, ["-i", F], own(p, 1)) as q:
        for im in fn(ims) if inspect.isgeneratorfunction(fn) else (fn(im, k, k / r) for k, im in enumerate(ims)):
            q.put(im)
    if not q.n:
        raise EngineError(f"no pictures in {F}")
    return {"files": [out]}


def mix(a, b, m):
    """b where the mask (0 to 1) is 1, a elsewhere."""
    import numpy as np
    m = m[..., None] if m.ndim == 2 else m
    return (a + (b.astype(np.float32) - a) * m + 0.5).clip(0, 255).astype(np.uint8)


def masks(f, w, h, r):
    """The mask beside each picture, 0 to 1; a still one stands for all, a short one holds its last."""
    import numpy as np
    still = Path(f).suffix.lower() in STILL
    m = None
    for m in reading(f, "null" if still else f"fps={r}:start_time=0", w, h, "bgr24"):
        m = m.max(-1).astype(np.float32) / 255
        if still:
            break
        yield m
    if m is None:
        raise EngineError(f"no picture in the mask {f}")
    while True:
        yield m


# ---- sound: changed, the picture copied bit for bit
def case(p):
    """(suffix, FFmpeg words) for a copied picture."""
    c, s = p["video"]["codec_name"], Path(p["file"]).suffix.lower()
    if c in ("h264", "hevc", "av1", "vp9", "mpeg4"):
        return ".mp4", ["-c:v", "copy", *(["-tag:v", "hvc1"] if c == "hevc" else []), "-movflags", "+faststart"]
    return (".mov" if s == ".mov" else ".mkv"), ["-c:v", "copy"]


def relaid(o, af, ins=(), p=None, out=None):
    """New sound beside the old picture. af: a chain, or a graph that ends in [a]."""
    F = o.files[0]
    p = p or heard(F)
    suffix, copied = case(p)
    out = out or Path(f"{o.out}{suffix}")
    g = af if "[a]" in af else f"[0:a:0]{af}[a]"
    subs = ["-map", "0:s?", "-c:s", "copy"] if Path(F).suffix.lower() == out.suffix else []
    ff("-i", F, *ins, "-filter_complex", g, "-map", "0:v:0", "-map", "[a]", *subs, *copied, *(["-c:a", "flac"] if out.suffix == ".mkv" else AAC), out)
    return {"files": [out]}


LIMIT = "aresample=192000,alimiter=limit=0.84:level=false:latency=true,aresample=48000"
STEPS = "aresample=48000,asetnsamples=n=64:p=0,"   # a loudness that moves is set every 1.3 ms: no steps are heard


def ramp(a, b, soft=0.01):
    """1 between two seconds, 0 outside, with soft ends."""
    return f"clip(min((t-{a:.4f})/{soft}+1,({b:.4f}-t)/{soft}+1),0,1)"


@verb("volume", "F --db N [--from s --to s]", "sound of a clip louder or quieter, the whole or one part; the picture is not touched", time=True, db={"type": float, "required": True})
def volume(o):
    p = heard(o.files[0])
    a, b = span(o, p)
    if not -90 <= o.db <= 40:
        raise EngineError("--db -90 to 40; silence: media.py video mute")
    whole = o.start == 0 and o.end is None
    top = media.levels(o.files[0])["peak"] + o.db
    r = relaid(o, (f"volume={o.db}dB" if whole else f"{STEPS}volume='pow(10,{o.db}/20*{ramp(a, b)})':eval=frame") + ("," + LIMIT if top > -1 and o.db > 0 else ""), p=p)
    return {**r, "say": [f"{o.db:+g} dB" + (f"; the peaks would reach {top:+.1f} dB, a limiter holds them at -1.5" if top > -1 and o.db > 0 else "")]}


@verb("loudness", "F [--lufs -14]", "a clip to a wanted loudness, peaks under -1 dB, picture untouched: -14 web, -16 film of the kit, -23 television", lufs=NUM(-14.0))
def loudness(o):
    p = heard(o.files[0])
    if not -40 <= o.lufs <= -5:
        raise EngineError("--lufs -40 to -5")
    a = media.levels(o.files[0])
    if a["lufs"] < -69:
        raise EngineError("the sound is silent")
    gain = o.lufs - a["lufs"]
    out, d = None, 0.0
    for _ in range(3):   # a limiter takes loudness away: once more with what is missing
        out = relaid(o, f"volume={gain + d:.2f}dB" + ("," + LIMIT if a["peak"] + gain + d > -1 else ""), p=p)
        now = media.levels(out["files"][0])
        if abs(now["lufs"] - o.lufs) < 0.3 or a["peak"] + gain + d <= -1:
            break
        d += o.lufs - now["lufs"]
    return {**out, "say": [f"{a['lufs']:.1f} -> {now['lufs']:.1f} LUFS, peak {now['peak']:.1f} dB"] + ([f"cannot get to {o.lufs:g} without crushing it: quiet parts louder first (volume --from --to)"] if abs(now["lufs"] - o.lufs) > 0.7 else [])}


def samples(f, sr=48000, ch=1, a=0.0, sec=None):
    """The sound as samples x channels."""
    import numpy as np
    r = subprocess.run(["ffmpeg", "-v", "error", "-nostdin", *(["-ss", str(a)] if a else []), "-i", str(f), "-map", "0:a:0", *(["-t", str(sec)] if sec else []), "-af", "aresample=async=1:first_pts=0", "-ar", str(sr), "-ac", str(ch), "-f", "f32le", "-"], capture_output=True)
    return np.frombuffer(r.stdout, np.float32).reshape(-1, ch)


def two(p):
    """The filter to two channels that leaves a one-channel sound as loud as it was: FFmpeg's own way makes it 3 dB softer."""
    return "pan=stereo|c0=c0|c1=c0" if p["audio"] and int(p["audio"].get("channels") or 2) == 1 else "aformat=channel_layouts=stereo"


def steps(f, hop=0.02):
    """Loudness in dB every 20 ms."""
    import numpy as np
    x = samples(f, 16000)[:, 0]
    n = int(16000 * hop)
    x = x[:len(x) // n * n].reshape(-1, n)
    return 20 * np.log10(np.sqrt((x ** 2).mean(1)) + 1e-9)


def talks(f, join=0.6):
    """[(from, to)] where something louder than the room is heard: in a clip with speech, the speech."""
    import numpy as np
    e = steps(f)
    if not len(e) or e.max() < -60:
        return []
    low, top = np.percentile(e, 5), np.percentile(e, 95)
    on, out = e > max(top - 25, min(low + 8, top - 6)), []
    for k in np.flatnonzero(on):
        if out and k * 0.02 - out[-1][1] < join:
            out[-1][1] = (k + 1) * 0.02
        else:
            out.append([k * 0.02, (k + 1) * 0.02])
    return [(a, b) for a, b in out if b - a >= 0.08]


@verb("clean-voice", "F [--strong]", "noise and rumble out of a clip's sound, the voice in front, as loud as before; the picture is not touched", strong=ON)
def clean_voice(o):
    import numpy as np
    F = o.files[0]
    p, e = heard(F), steps(F)
    e = e[e > -85]
    if len(e) < 10:
        raise EngineError("the sound is silent")
    floor = float(np.percentile(e, 8))   # the room in the pauses
    if floor > np.percentile(e, 90) - 6:
        raise EngineError("no pauses to learn the noise from, or no voice above it: media.py audio stems F --what voice (GPU)")
    nr, was = 30 if o.strong else 20, media.levels(F)["lufs"]
    keep = f"highpass=f=75:p=2,afftdn=nr={nr}:nf={min(max(floor + 2, -78), -21):.1f}:gs=8,agate=threshold={10 ** ((floor + 5) / 20):.5f}:ratio=2:range={0.2 if o.strong else 0.35}:attack=8:release=180:knee=4,equalizer=f=3000:t=q:w=1:g=2"
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
        ff("-i", F, "-map", "0:a:0", "-af", keep, "-c:a", "pcm_f32le", Path(d) / "a.wav")
        now = media.levels(Path(d) / "a.wav")
        gain = min(was - now["lufs"], 12)
        r = relaid(o, f"[1:a]volume={gain:.2f}dB" + ("," + LIMIT if now["peak"] + gain > -1 else "") + "[a]", ["-i", Path(d) / "a.wav"], p)
    return {**r, "say": [f"the room lay at {floor:.0f} dB; listen to the ends of words" + ("" if o.strong else ", more: --strong")]}


@verb("mute", "F [--from s --to s] [--beep]", "sound out: of the whole clip, or silence or a beep over one part; the picture is not touched", time=True, beep=ON)
def mute(o):
    p = film(o.files[0])
    if o.start == 0 and o.end is None:
        if o.beep:
            raise EngineError("--beep needs --from and --to")
        suffix, copied = case(p)
        out = Path(f"{o.out}{suffix}")
        ff("-i", o.files[0], "-map", "0:v:0", "-an", *copied, out)
        return {"files": [out]}
    p = heard(o.files[0])
    a, b = span(o, p)
    level = 10 ** (min(media.levels(o.files[0])["lufs"], -14) / 20)
    hole = f"{STEPS}volume='1-{ramp(a, b, 0.006)}':eval=frame"
    if not o.beep:
        return relaid(o, hole, p=p)
    return relaid(o, f"[0:a:0]{hole},{two(p)}[h];sine=1000:r=48000:d={b - a:.4f},volume={level * 8:.4f},afade=t=in:d=0.006,afade=t=out:st={b - a - 0.006:.4f}:d=0.006,pan=stereo|c0=c0|c1=c0,adelay={round(a * 48000)}S:all=1[b];[h][b]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.89:level=false:latency=true[a]", p=p)


@verb("sync", "F --by s", "moves the sound against the picture: --by 0.1 later, --by -0.1 earlier; the picture is not touched", by={"type": float, "required": True})
def sync(o):
    p = heard(o.files[0])
    if not 0.001 <= abs(o.by) < p["seconds"]:
        raise EngineError(f"--by in seconds, less than the clip ({p['seconds']:.1f} s)")
    move = f"adelay={round(o.by * 48000)}S:all=1" if o.by > 0 else f"atrim=start={-o.by:.5f},asetpts=PTS-STARTPTS"
    return relaid(o, f"aresample=48000:async=1:first_pts=0,{move},apad,atrim=0:{seen(p):.4f}", p=p)


def offset(a, b):
    """(seconds b lies behind a, how sure): two recordings of one event by their sound."""
    import numpy as np
    n = 1 << math.ceil(math.log2(len(a) + len(b)))
    A, B = np.fft.rfft(a, n), np.fft.rfft(b, n)
    x = B * np.conj(A)
    power = np.abs(x)
    c = np.fft.irfft(x / (power + power.mean() * 0.05 + 1e-12), n)   # mostly the timing counts, not which tone is loud
    k = int(np.argmax(c))
    top, c = c[k], np.abs(c)
    c[[(k + j) % n for j in range(-400, 401)]] = 0
    return (k - n if k > n // 2 else k) / 8000, float(top / max(c.max(), 1e-12))


@verb("camera-sound", "F --audio GOOD [--keep dB]", "a good recording in place of the camera's sound: finds by itself where it belongs, 0.01 s exact", audio={"required": True}, keep=NUM())
def camera_sound(o):
    p = heard(o.files[0])
    if not Path(o.audio).is_file() or not probe(o.audio)["audio"]:
        raise EngineError(f"--audio {o.audio}: no sound there")
    if max(p["seconds"], probe(o.audio)["seconds"]) > 3600:
        raise EngineError("an hour at most: cut it first (video trim)")
    by, sure = offset(samples(o.files[0], 8000)[:, 0], samples(o.audio, 8000)[:, 0])
    if sure < 1.4:
        raise EngineError(f"the two do not fit together clearly ({sure:.1f}): is it the same event? By hand: video dub, then video sync --by")
    # by > 0: the good one began earlier, its start goes away
    good = f"[1:a:0]aresample=48000,{two(probe(o.audio))},{f'atrim=start={by:.5f},asetpts=PTS-STARTPTS' if by >= 0 else f'adelay={round(-by * 48000)}S:all=1'},apad,atrim=0:{seen(p):.4f}"
    g = good + "[a]" if o.keep is None else f"[0:a:0]aresample=48000,{two(p)},volume={o.keep}dB[c];{good}[g];[g][c]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.89:level=false:latency=true[a]"
    return {**relaid(o, g, ["-i", o.audio], p), "say": [f"the recording begins {abs(by):.3f} s {'before' if by >= 0 else 'after'} the clip"]}


@verb("music", "F --audio SONG [--duck -10] [--db -8] [--fade 2] [--lufs -16]", "music under a finished clip: down while somebody speaks, faded at the end, the whole at one loudness", audio={"required": True}, duck=NUM(-10.0), db=NUM(-8.0), fade=NUM(2.0), lufs=NUM(-16.0))
def music(o):
    F = o.files[0]
    p = film(F)
    sec, song = seen(p), probe(o.audio) if Path(o.audio).is_file() else {"audio": None}
    if not song["audio"]:
        raise EngineError(f"--audio {o.audio}: no sound there")
    if not (-40 <= o.duck <= 0 and 0 <= o.fade < sec):
        raise EngineError("--duck -40 to 0, --fade shorter than the clip")
    said = talks(F) if p["audio"] else []
    base = media.levels(F)["lufs"] if said else -16
    near = "+".join(f"min(clip((t-{a - 0.35:.2f})/0.3,0,1),clip(({b + 0.55:.2f}-t)/0.5,0,1))" for a, b in said) or "0"
    if len(said) > 1:   # two parts nearer than the ramps: never lower than once
        near = f"min({near},1)"
    m = f"[1:a:0]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{sec:.4f},volume={base + o.db - media.levels(o.audio)['lufs'] + (0 if not said else -o.duck / 2):.2f}dB,asetnsamples=n=64:p=0,volume='pow(10,{o.duck}/20*{near})':eval=frame,afade=t=in:d=0.02,afade=t=out:st={sec - o.fade:.3f}:d={max(o.fade, 0.02)}[m]"
    old = f"[0:a:0]aresample=48000,aformat=channel_layouts=stereo,apad,atrim=0:{sec:.4f}[s]" if p["audio"] else f"anullsrc=r=48000:cl=stereo,atrim=0:{sec:.4f}[s]"
    loop = ["-stream_loop", -1] if song["seconds"] < sec else []
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
        raw, n = Path(d) / "raw.mkv", copy.copy(o)
        ff("-i", F, *loop, "-i", o.audio, "-filter_complex", f"{m};{old};[s][m]amix=inputs=2:duration=first:normalize=0[a]", "-map", "0:v:0", "-map", "[a]", "-c:v", "copy", "-c:a", "pcm_f32le", raw)
        n.files = [str(raw)]
        r = loudness(n)
    return {**r, "say": [f"music {-o.duck:g} dB lower in {len(said)} part{'s' * (len(said) != 1)} where something is said" if said else "nobody speaks: the music stays as it is"] + (["the song is shorter than the clip and begins again: beats.py fit SONG --seconds N hides the joint"] if loop else []) + r["say"]}


@verb("ride", "F [--db 0=0;3=-12] [--pan 0=-1;6=1]", "loudness and side of the sound by points in time: pan -1 left, 1 right; the picture is not touched", db={}, pan={})
def ride(o):
    p = heard(o.files[0])
    if not (o.db or o.pan):
        raise EngineError("--db or --pan")
    d, s = points(o.db or "0=0", 1, "--db"), points(o.pan or "0=0", 1, "--pan")
    if any(abs(v[0]) > 1 for _, v in s) or any(not -90 <= v[0] <= 24 for _, v in d):
        raise EngineError("--pan -1 to 1, --db -90 to 24")
    g = f"[0:a:0]{STEPS}volume='pow(10,({curve(d)})/20)':eval=frame,"
    if o.pan:   # equal power: as loud in the middle as at the side
        g += "pan=mono|c0=0.5*c0+0.5*c1," if int(p["audio"]["channels"]) > 1 else ""
        side = f"(({curve(s)})+1)*PI/4"
        return relaid(o, g + f"asplit[l][r];[l]volume='1.41421*cos({side})':eval=frame[L];[r]volume='1.41421*sin({side})':eval=frame[R];[L][R]join=inputs=2:channel_layout=stereo,alimiter=limit=0.89:level=false:latency=true[a]", p=p)
    return relaid(o, g + "alimiter=limit=0.89:level=false:latency=true[a]", p=p)


@verb("wave", "SOUND [--back PICTURE] [--how wave|bars] [--size 1280x720] [--color #ffffff]", "a clip out of a sound: a wave or bars that move with it over a picture", back={}, how={"choices": ["wave", "bars"], "default": "wave"}, size={"default": "1280x720"}, color={"default": "#ffffff"})
def wave(o):
    p = probe(o.files[0])
    if not p["audio"] or not re.fullmatch(r"\d+x\d+", o.size) or o.back and not Path(o.back).is_file():
        raise EngineError("a sound, --size like 1280x720, --back a picture that exists")
    w, h = (int(x) // 2 * 2 for x in o.size.split("x"))
    c, H, out = "0x%02x%02x%02x" % rgb(o.color), h * 3 // 10 // 2 * 2, Path(f"{o.out}.mp4")
    draw = f"showwaves=s={w}x{H}:mode=cline:rate=24:colors={c}:scale=sqrt:draw=full" if o.how == "wave" else f"showfreqs=s={w}x{H}:mode=bar:rate=24:colors={c}|{c}:fscale=log:ascale=sqrt:win_size=2048:averaging=2,format=rgba"
    back = ["-loop", 1, "-framerate", 24, "-i", o.back] if o.back else ["-f", "lavfi", "-i", f"color=0x14181f:s={w}x{h}:r=24"]
    ff("-i", o.files[0], *back, "-filter_complex", f"[1:v]scale={w}:{h}:force_original_aspect_ratio=increase:flags=lanczos,crop={w}:{h},setsar=1[b];[0:a:0]aresample=48000,asplit[x][a];[x]{draw},colorkey=black:0.1:0.1[s];[b][s]overlay=0:{round(h * 0.62)}:shortest=0,format=yuv420p[v]", "-map", "[v]", "-map", "[a]", "-t", f"{p['seconds']:.4f}", *X264, "-movflags", "+faststart", out)
    return {"files": [out]}


@verb("languages", "F --also hi=DUB [--also bn=DUB2] [--first en]", "one file with several sound languages to choose from, the picture once", also={"action": "append", "required": True}, first={"default": "en"})
def languages(o):
    p = heard(o.files[0])
    more = [x.partition("=")[::2] for x in o.also]
    if bad := [f for l, f in more if not re.fullmatch(r"[a-z]{2,3}", l) or not Path(f).is_file() or not probe(f)["audio"]]:
        raise EngineError(f"--also is written hi=dub.mp4, a file with sound, not {bad[0]}")
    suffix, copied = case(p)
    out, say = Path(f"{o.out}{suffix}"), [f"{l}: {probe(f)['seconds']:.1f} s, the film has {p['seconds']:.1f} s" for l, f in more if abs(probe(f)["seconds"] - p["seconds"]) > 0.2]
    ff("-i", o.files[0], *(x for _, f in more for x in ("-i", f)), "-map", "0:v:0", "-map", "0:a:0", *(x for i in range(len(more)) for x in ("-map", f"{i + 1}:a:0")), *copied, *AAC,
       *(x for i, l in enumerate([o.first, *(l for l, _ in more)]) for x in (f"-metadata:s:a:{i}", f"language={LANG.get(l, l)}", f"-disposition:a:{i}", "default" if not i else "0")), out)
    return {"files": [out], "say": say}


LANG = {"en": "eng", "hi": "hin", "bn": "ben", "de": "deu", "fr": "fra", "es": "spa", "it": "ita", "pt": "por", "ja": "jpn", "ko": "kor", "zh": "zho", "ta": "tam", "te": "tel", "mr": "mar", "gu": "guj", "pa": "pan", "kn": "kan", "ml": "mal", "or": "ori", "ur": "urd", "ar": "ara", "ru": "rus"}   # MP4 takes three letters


# ---- time: split, speed, backwards, hold
def pieces(F, keep, out, p):
    """The kept parts [(from, to)] one after the other, with 8 ms fades in the sound: no clicks."""
    v = p["video"]
    ff("-i", F, "-filter_complex", f"[0:v]{flat(v)},split={len(keep)}" + "".join(f"[s{i}]" for i in range(len(keep))) + ";" + "".join(
        f"[s{i}]trim={a:.4f}:{b:.4f},setpts=PTS-STARTPTS[v{i}];" + (f"[0:a:0]aresample=48000,atrim={a:.4f}:{b:.4f},asetpts=PTS-STARTPTS,afade=t=in:d=0.008,afade=t=out:st={max(b - a - 0.008, 0):.4f}:d=0.008[a{i}];" if p["audio"] else "") for i, (a, b) in enumerate(keep))
       + "".join(f"[v{i}]" + (f"[a{i}]" if p["audio"] else "") for i in range(len(keep))) + f"concat=n={len(keep)}:v=1:a={int(bool(p['audio']))}[x]" + ("[a]" if p["audio"] else "") + f";[x]fps={rate(v)},format=yuv420p[v]", "-map", "[v]", *(["-map", "[a]"] if p["audio"] else []), *encode(v), out)


@verb("split", "F --at 2,4 | --every 60 | --scenes", "one clip into pieces: at given seconds, every so many seconds, or at its own cuts", at={}, every=NUM(), scenes=ON)
def split(o):
    F = o.files[0]
    p = film(F)
    sec, r = seen(p), fps(p["video"])
    if (o.at is not None) + (o.every is not None) + o.scenes != 1:
        raise EngineError("one of --at 2,4, --every 60, --scenes")
    try:
        ts = scenes(F) if o.scenes else [float(x) for x in o.at.split(",")] if o.at else [k * o.every for k in range(1, math.ceil(sec / o.every - 0.01))]
    except (ValueError, ZeroDivisionError):
        raise EngineError("--at 2,4: seconds with commas; --every more than 0") from None
    ts = [round(t * r) for t in ts]
    if any(not 0 < t < count(p) for t in ts) or sorted(set(ts)) != ts or len(ts) > 500:
        raise EngineError(f"the seconds must rise, inside the clip ({sec:.2f} s), 500 at most")
    if o.scenes and not ts:
        raise EngineError("no cut found: it is one shot")
    out = []
    for i, (a, b) in enumerate(zip([0, *ts], [*ts, count(p)]), 1):
        f = Path(f"{o.out}-{i:0{len(str(len(ts) + 1))}d}.mp4")
        ff("-ss", f"{max(a - 0.5, 0) / r:.5f}", "-i", F, "-map", "0:v:0", "-map", "0:a?", "-vf", flat(p["video"]).replace(":start_time=0", ""), "-af", "aresample=48000:async=1:first_pts=0", "-t", f"{(b - a) / r:.5f}", *encode(p["video"]), f)
        out.append(f)
    return {"files": out, "say": [f"{len(out)} pieces, cut at " + ", ".join(f"{t / r:.2f}" for t in ts[:20]) + " s"]}


def stretch(x, src, n):
    """Sound whose speed changes, its pitch does not: short waves laid where they fit best (WSOLA). src(t): second of the source heard at second t."""
    import numpy as np
    W, H, S = 1920, 960, 480   # 40 ms, half of it over the next, looked for 10 ms around
    win = np.hanning(W + 1)[:W, None].astype(np.float32)
    x = np.concatenate([np.zeros((W, x.shape[1]), np.float32), x, np.zeros((2 * W, x.shape[1]), np.float32)])
    mono, out = x.mean(1), np.zeros((n + 2 * W, x.shape[1]), np.float32)
    last = None
    for k in range(0, n + W, H):
        a = int(min(max(src((k - H) / 48000), -0.02) * 48000, len(x) - 3 * W)) + W - H
        a = min(max(a, 0), len(x) - W - S - 1)
        if last is not None:
            want = mono[last + H:last + H + W]   # what would have come next
            lo = max(a - S, 0)
            part = mono[lo:lo + W + 2 * S]
            if len(want) == W and len(part) > W and np.abs(want).max() > 1e-5:
                m = np.fft.irfft(np.fft.rfft(part, 4096) * np.conj(np.fft.rfft(want, 4096)), 4096)[:len(part) - W]
                e = np.sqrt(np.convolve(part ** 2, np.ones(W, np.float32), "valid")[:len(m)] + 1e-9)
                a = lo + int(np.argmax(m / e))
        out[k:k + W] += x[a:a + W] * win if k + W <= len(out) else 0
        last = a
    return out[H:H + n]


@verb("ramp", "F --speed 0=1;2=0.4;4=1", "speed that changes smoothly inside a clip: at second (of the source) = speed, 0.1 to 8; pitch stays", speed={"required": True})
def ramping(o):
    import numpy as np
    F = o.files[0]
    p, ps = film(F), points(o.speed, 1, "--speed")
    sec, v = seen(p), p["video"]
    if any(not 0.1 <= x[0] <= 8 for _, x in ps) or sec > 900:
        raise EngineError("speeds 0.1 to 8, a clip of 15 minutes at most")
    s = np.linspace(0, sec, int(sec * 1000) + 1)
    slow = 1 / np.interp(s, [t for t, _ in ps], [x[0] for _, x in ps])
    T = np.concatenate([[0], np.cumsum((slow[1:] + slow[:-1]) / 2 * np.diff(s))])   # second in the new clip for each second of the old
    # the same as an expression: over a stretch where speed goes evenly from a to b, time grows as a logarithm
    ks = [(0.0, ps[0][1][0])] * (ps[0][0] > 0) + [(t, x[0]) for t, x in ps if t < sec] + [(sec + 1, at(ps, sec)[0])]
    e, t0, ex = [], 0.0, ""
    for (a, x), (b, y) in zip(ks, ks[1:]):
        m = (y - x) / (b - a)
        e.append((b, f"{t0:.6f}+" + (f"log(({x:.6f}+{m:.8f}*(T-{a:.6f}))/{x:.6f})/{m:.8f}" if abs(m) > 1e-6 else f"(T-{a:.6f})/{x:.6f}")))
        t0 += math.log(y / x) / m if abs(m) > 1e-6 else (b - a) / x
    for b, t in reversed(e):
        ex = f"if(lt(T,{b:.6f}),{t},{ex})" if ex else t
    new, r = float(T[-1]), rate(v)
    fill = f"minterpolate=fps={r}:mi_mode=mci:mc_mode=aobmc:vsbmc=1:scd=fdiff" if min(x[0] for _, x in ps) < 1 else f"fps={r}"
    n = round(new * fps(v))
    g = f"[0:v]{flat(v)},setpts='({ex})/TB',{fill},tpad=stop=-1:stop_mode=clone,trim=end_frame={n},format=yuv420p[v]"
    out = Path(f"{o.out}.mp4")
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
        ins = []
        if p["audio"]:
            y = stretch(samples(F, 48000, 2), lambda t: float(np.interp(t, T, s)), round(n / fps(v) * 48000))
            (Path(d) / "a.raw").write_bytes(y.astype("<f4").tobytes())
            ins = ["-f", "f32le", "-ar", 48000, "-ac", 2, "-i", Path(d) / "a.raw"]
        ff("-i", F, *ins, "-filter_complex", g, "-map", "[v]", *(["-map", "1:a"] if ins else []), *encode(v), out)
    return {"files": [out], "say": [f"{sec:.2f} s -> {n / fps(v):.2f} s"]}


@verb("fit-length", "F --seconds N", "a clip, or a spoken line, to an exact length by its speed; pitch stays", seconds={"type": float, "required": True})
def fit_length(o):
    F, p = o.files[0], probe(o.files[0])
    pic = p["video"] and p["video"]["codec_name"] not in ("mjpeg", "png")   # a cover picture in a sound file is none
    sec = seen(p) if pic else p["seconds"]
    by = sec / o.seconds if o.seconds > 0 else 0
    if not 0.25 <= by <= 20:
        raise EngineError(f"{sec:.2f} s to {o.seconds:g} s is x{by:.2f}: possible are 0.25 to 20")
    heavy = [f"x{by:.2f}: a voice sounds natural from 0.88 to 1.15"] if p["audio"] and not 0.88 <= by <= 1.15 else [f"x{by:.2f}"]
    if not pic:
        out = Path(f"{o.out}.flac")
        ff("-i", F, "-map", "0:a:0", "-af", f"aresample=48000,rubberband=tempo={by:.6f}:pitchq=quality,apad,atrim=0:{o.seconds:.5f}", out)
        return {"files": [out], "say": heavy}
    v, out = p["video"], Path(f"{o.out}.mp4")
    fill = f"minterpolate=fps={rate(v)}:mi_mode=mci:mc_mode=aobmc:vsbmc=1:scd=fdiff" if by < 0.97 else f"fps={rate(v)}"
    ff("-i", F, "-filter_complex", f"[0:v]{flat(v)},setpts=PTS/{by:.8f},{fill},tpad=stop=-1:stop_mode=clone,trim=end_frame={round(o.seconds * fps(v))},format=yuv420p[v]" + (f";[0:a:0]aresample=48000,{media.tempo(by)},apad,atrim=0:{o.seconds:.5f}[a]" if p["audio"] else ""), "-map", "[v]", *(["-map", "[a]"] if p["audio"] else []), *encode(v), out)
    return {"files": [out], "say": heavy}


def backwards(F, p, d):
    """The picture from its end to its start, in pieces: FFmpeg holds each piece in memory. Returns the list file for concat."""
    v, n = p["video"], count(p)
    (w, h), r = square(v), fps(v)
    size = min(max(12, 300_000_000 // (w * h * 3 // 2)), 240)
    names = []
    for i, b in enumerate(range(n, 0, -size)):
        a = max(b - size, 0)
        ff("-ss", f"{max(a - 0.5, 0) / r:.5f}", "-i", F, "-map", "0:v:0", "-an", "-vf", f"{flat(v).replace(':start_time=0', '')},trim=end_frame={b - a},setpts=PTS-STARTPTS,reverse,format=yuv420p", *encode(v)[:8], *encode(v)[12:], "-video_track_timescale", 90000, Path(d) / f"{i}.mp4")
        names.append(f"file '{i}.mp4'\n")
    (Path(d) / "l.txt").write_text("".join(names), "utf-8")
    return Path(d) / "l.txt"


@verb("reverse", "F [--sound back|off|keep]", "a clip from its end to its start, any length; the sound backwards too, off, or forwards as it was", sound={"choices": ["back", "off", "keep"], "default": "back"})
def reverse(o):
    F, out = o.files[0], Path(f"{o.out}.mp4")
    p = film(F)
    snd = p["audio"] and o.sound != "off"
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
        l = backwards(F, p, d)
        ff("-f", "concat", "-safe", 0, "-i", l, *(["-i", F] if snd else []), "-map", "0:v", *(["-map", "1:a:0", "-af", f"aresample=48000:async=1:first_pts=0,apad,atrim=0:{seen(p):.5f}" + (",areverse" if o.sound == "back" else "")] if snd else []), "-c:v", "copy", *(AAC if snd else []), "-movflags", "+faststart", out)
    return {"files": [out]}


@verb("boomerang", "F [--times 1]", "there and back again: forwards, then backwards, the turning picture once; loops without a jump", times=INT(1))
def boomerang(o):
    F, out = o.files[0], Path(f"{o.out}.mp4")
    p = film(F)
    v, n, r = p["video"], count(p), fps(p["video"])
    if n < 4 or not 1 <= o.times <= 20 or n * o.times > 7200 * r:
        raise EngineError("a clip of at least 4 pictures, --times 1 to 20")
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
        l, one = backwards(F, p, d), Path(d) / "one.mkv"
        s = f";[0:a:0]aresample=48000:async=1:first_pts=0,{two(p)},apad,atrim=0:{n / r:.5f},asplit[x][y];[y]areverse,atrim=start={1 / r:.5f}:end={(n - 1) / r:.5f},asetpts=PTS-STARTPTS[z];[x][z]concat=n=2:v=0:a=1[a]" if p["audio"] else ""
        ff("-i", F, "-f", "concat", "-safe", 0, "-i", l, "-filter_complex", f"[0:v]{flat(v)},trim=end_frame={n},format=yuv420p,settb=1/90000[f];[1:v]trim=start_frame=1:end_frame={n - 1},setpts=PTS-STARTPTS,fps={rate(v)},setsar=1,format=yuv420p,settb=1/90000[b];[f][b]concat=n=2:v=1:a=0,fps={rate(v)}[v]{s}", "-map", "[v]", *(["-map", "[a]"] if s else []), *encode(v)[:8], *encode(v)[12:-2], "-c:a", "flac", one)
        ff("-stream_loop", o.times - 1, "-i", one, "-c:v", "copy", *AAC, "-movflags", "+faststart", out)
    return {"files": [out]}


@verb("freeze", "F --at s|start|end --hold s [--sound silence|on]", "holds one picture inside a clip, or the first or last one; under it silence, or the sound goes on", at={"required": True}, hold={"type": float, "required": True}, sound={"choices": ["silence", "on"], "default": "silence"})
def freeze(o):
    F = o.files[0]
    p = film(F)
    v, n, r, out = p["video"], count(p), fps(p["video"]), Path(f"{o.out}.mp4")
    if o.at not in ("start", "end") and not re.fullmatch(r"\d+(\.\d+)?", o.at) or not 1 / r <= o.hold <= 600:
        raise EngineError("--at a second, start or end; --hold up to 600 seconds")
    k, add = 0 if o.at == "start" else n if o.at == "end" else round(float(o.at) * r), round(o.hold * r)
    if k > n or o.at not in ("start", "end") and k >= n:
        raise EngineError(f"--at {o.at}: the clip has {seen(p):.2f} s")
    pic = f"tpad=start={add}:start_mode=clone" if k == 0 else f"trim=end_frame={n},tpad=stop={add}:stop_mode=clone" if k == n else f"split[x][y];[x]trim=end_frame={k}[p];[y]trim=start_frame={k},setpts=PTS-STARTPTS,tpad=start={add}:start_mode=clone[q];[p][q]concat=n=2:v=1:a=0"
    snd, base = "", f"aresample=48000:async=1:first_pts=0,{two(p)}"
    if p["audio"]:
        c, s, end = k / r, add / r, (n + add) / r
        snd = f";[0:a:0]{base},apad,atrim=0:{end:.5f}[a]" if o.sound == "on" else f";[0:a:0]{base},apad,atrim=0:{end:.5f},asplit[s1][s2];[s1]atrim=0:{c:.5f},afade=t=out:st={max(c - 0.01, 0):.5f}:d=0.01[b];anullsrc=r=48000:cl=stereo,atrim=0:{s:.5f}[m];[s2]atrim=start={c:.5f}:end={n / r:.5f},asetpts=PTS-STARTPTS,afade=t=in:d=0.01[e];[b][m][e]concat=n=3:v=0:a=1[a]"
        if k == 0 and o.sound == "silence":
            snd = f";[0:a:0]{base},afade=t=in:d=0.01,adelay={round(s * 48000)}S:all=1,apad,atrim=0:{end:.5f}[a]"
    ff("-i", F, "-filter_complex", f"[0:v]{flat(v)},{pic},format=yuv420p[v]{snd}", "-map", "[v]", *(["-map", "[a]"] if snd else []), *encode(v), out)
    return {"files": [out]}


@verb("seamless", "F [--soft 1]", "a clip that loops without a seen or heard seam: its end flows into its beginning, shorter by --soft seconds", soft=NUM(1.0))
def seamless(o):
    F, out = o.files[0], Path(f"{o.out}.mp4")
    p = film(F)
    v, r, n = p["video"], fps(p["video"]), count(p)
    d = round(o.soft * r)
    if not 2 <= d <= n // 3:
        raise EngineError(f"--soft up to a third of the clip ({n / r / 3:.1f} s)")
    s = f";[0:a:0]aresample=48000:async=1:first_pts=0,{two(p)},apad,atrim=0:{n / r:.5f},asplit[x][y];[x]atrim=start={d / r:.5f},asetpts=PTS-STARTPTS[b];[y]atrim=0:{d / r:.5f}[c];[b][c]acrossfade=d={d / r:.5f}:c1=qsin:c2=qsin[a]" if p["audio"] else ""
    ff("-i", F, "-filter_complex", f"[0:v]{flat(v)},trim=end_frame={n},settb=1/90000,split[x][y];[x]trim=start_frame={d},setpts=PTS-STARTPTS,fps={rate(v)}[b];[y]trim=end_frame={d},setpts=PTS-STARTPTS,fps={rate(v)}[c];[b][c]xfade=duration={d / r:.5f}:offset={(n - 2 * d) / r:.5f},format=yuv420p[v]" + s, "-map", "[v]", *(["-map", "[a]"] if s else []), *encode(v), out)
    return {"files": [out], "say": [f"{n / r:.2f} s -> {(n - d) / r:.2f} s; loop it with video loop --times"]}


@verb("rate", "F [--to 30] [--smooth]", "another frame rate, same length; changing rates of phones become steady; --smooth makes the pictures between", to={}, smooth=ON)
def new_rate(o):
    p = film(o.files[0])
    v = p["video"]
    to = o.to or min((24, 25, 30, 50, 60, "24000/1001", "30000/1001", "60000/1001"), key=lambda x: abs(eval_rate(x) - eval_rate(v["avg_frame_rate"])))
    x = eval_rate(to)
    if not 1 <= x <= 240:
        raise EngineError("--to 1 to 240 pictures a second, or a fraction like 30000/1001")
    n = round(seen(p) * x)
    keep = flat(v, to if not o.smooth else None)
    if v["avg_frame_rate"] != v["r_frame_rate"] and not o.smooth:   # by the true times of the pictures, not by the middle rate
        keep = flat(v, to)
    chain = keep + (f",minterpolate=fps={to}:mi_mode=mci:mc_mode=aobmc:vsbmc=1:scd=fdiff" if o.smooth else "") + f",tpad=stop=-1:stop_mode=clone,trim=end_frame={n},setpts=N/({to}*TB)"
    return {**filtered(o, f"[0:v]{chain}[v]", p), "say": [f"{eval_rate(v['avg_frame_rate']):.3f} -> {x:.3f} pictures a second"]}


@verb("drop-doubles", "F", "takes out pictures that only repeat the one before; the clip gets shorter, its sound is off")
def drop_doubles(o):
    p = film(o.files[0])
    out = Path(f"{o.out}.mp4")
    ff("-i", o.files[0], "-an", "-vf", f"{flat(p['video'])},mpdecimate=hi=200:lo=100:frac=0.1,setpts=N/({rate(p['video'])}*TB),format=yuv420p", "-r", rate(p["video"]), *encode(p["video"]), out)
    n, m = count(p), count(probe(out))
    return {"files": [out], "say": [f"{n - m} of {n} pictures were doubles"] + (["the sound no longer fits and was left out"] if p["audio"] else [])}


# ---- form: crop, bars, turn, mirror, grid
@verb("crop-box", "F --size WxH --at x,y", "cuts an exact box out of a clip: size and left top corner in pixels", size={"required": True}, at={"required": True})
def crop_box(o):
    p = film(o.files[0])
    (W, H), a, b = square(p["video"]), re.fullmatch(r"(\d+)x(\d+)", o.size), re.fullmatch(r"(\d+),(\d+)", o.at)
    if not a or not b:
        raise EngineError("--size 320x240 --at 100,50, in pixels")
    w, h, x, y = *(int(i) for i in a.groups()), *(int(i) for i in b.groups())
    if w % 2 or h % 2 or min(w, h) < 16 or x + w > W or y + h > H:
        raise EngineError(f"both sides even, 16 at least, inside the clip ({W}x{H})")
    return filtered(o, f"format=yuv444p,crop={w}:{h}:{x}:{y}", p)


@verb("bars", "F --shape 2.39", "black bars for a cinema shape over a clip; the file keeps its size", shape=NUM(2.39))
def bars(o):
    p = film(o.files[0])
    w, h = square(p["video"])
    if not 0.4 <= o.shape <= 4 or abs(o.shape - w / h) < 0.01:
        raise EngineError(f"--shape 0.4 to 4, other than the clip's own {w / h:.2f}")
    if o.shape > w / h:
        k = round((h - w / o.shape) / 2)
        return filtered(o, f"drawbox=0:0:iw:{k}:black:fill,drawbox=0:ih-{k}:iw:{k}:black:fill", p)
    k = round((w - h * o.shape) / 2)
    return filtered(o, f"drawbox=0:0:{k}:ih:black:fill,drawbox=iw-{k}:0:{k}:ih:black:fill", p)


@verb("no-bars", "F", "finds black bars around a clip and cuts them away")
def no_bars(o):
    import numpy as np
    F = o.files[0]
    p = film(F)
    v, (w, h) = p["video"], square(p["video"])
    step = max(1, count(p) // 60)
    top = np.zeros((h, w), np.uint8)
    for im in reading(F, f"{flat(v)},select='not(mod(n,{step}))'", w, h, "gray"):
        top = np.maximum(top, im)   # what is black in every picture
    ys, xs = np.flatnonzero(np.percentile(top, 98, axis=1) > 28), np.flatnonzero(np.percentile(top, 98, axis=0) > 28)
    if not len(ys) or not len(xs):
        raise EngineError("the whole clip is black")
    x0, x1, y0, y1 = (int(i) for i in (xs[0] + 1 & ~1, xs[-1] + 1 & ~1, ys[0] + 1 & ~1, ys[-1] + 1 & ~1))
    if (x1 - x0, y1 - y0) == (w, h):
        raise EngineError("no black bars found")
    return {**filtered(o, f"crop={x1 - x0}:{y1 - y0}:{x0}:{y0}", p), "say": [f"{w}x{h} -> {x1 - x0}x{y1 - y0}, cut from {x0},{y0}"]}


@verb("turn", "F --by 90|180|270|N", "turns a clip, to the right: a quarter, half, or up to 20 degrees to straighten it, without empty corners", by={"type": float, "required": True})
def turn(o):
    p, by = film(o.files[0]), o.by % 360
    if by in (90, 180, 270):
        return filtered(o, {90: "transpose=clock", 180: "hflip,vflip", 270: "transpose=cclock"}[by], p)
    by = by - 360 if by > 180 else by
    if not 0.05 <= abs(by) <= 20:
        raise EngineError("--by 90, 180, 270, or up to 20 degrees to either side")
    w, h = square(p["video"])
    a = math.radians(abs(by))
    k = max(math.cos(a) + h / w * math.sin(a), math.cos(a) + w / h * math.sin(a)) * 1.002   # so much larger that no corner is empty
    W, H = math.ceil(w * k / 2) * 2, math.ceil(h * k / 2) * 2
    return {**filtered(o, f"scale={2 * W}:{2 * H}:flags=lanczos,rotate={math.radians(by):.7f}:ow=iw:oh=ih,crop={2 * w}:{2 * h},scale={w}:{h}:flags=area", p), "say": [f"{k - 1:.1%} larger, so that no corner is empty"]}


@verb("flip", "F [--up]", "mirrors a clip left to right, or upside down; words in the picture turn round too", up=ON)
def flip(o):
    return filtered(o, "vflip" if o.up else "hflip")


@verb("lens", "F --by -0.2", "bent lines of a wide lens made straight (below 0) or a fisheye bend added (above 0), -0.5 to 0.5", by={"type": float, "required": True})
def lens(o):
    import cv2, numpy as np
    p = film(o.files[0])
    if not 0.005 <= abs(o.by) <= 0.5:
        raise EngineError("--by -0.5 to 0.5")
    w, h = square(p["video"])
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    R = math.hypot(w, h) / 2
    x, y = (x - (w - 1) / 2) / R, (y - (h - 1) / 2) / R
    s = 1 + o.by * (x * x + y * y)
    s /= max(float(s[0].max()), float(s[h // 2, 0]), float(s[0, w // 2]))   # nothing from outside the picture
    X, Y = x * s * R + (w - 1) / 2, y * s * R + (h - 1) / 2
    return redraw(o, lambda im, k, t: cv2.remap(im, X, Y, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE), p)


@verb("grid", "A B [C D ...] [--sound first|mix|off]", "2 to 16 clips side by side in a grid, as large as the first, as long as the longest", sound={"choices": ["first", "mix", "off"], "default": "first"})
def grid(o):
    ps = [film(f) for f in o.files]
    n = len(ps)
    if not 2 <= n <= 16:
        raise EngineError("2 to 16 clips")
    v, sec = ps[0]["video"], max(seen(p) for p in ps)
    (W, H), c = square(v), math.ceil(math.sqrt(n))
    if n == 2:   # two lie the way that wastes less
        c = 2 if W <= H * 2 else 1
    rows = math.ceil(n / c)
    w, h = W // c // 2 * 2, H // rows // 2 * 2
    g = "".join(f"[{i}:v]{flat(p['video'], rate(v))},scale={w}:{h}:force_original_aspect_ratio=decrease:flags=lanczos,pad={w}:{h}:-1:-1,setsar=1,tpad=stop=-1:stop_mode=clone,trim=0:{sec:.4f},format=yuv420p[v{i}];" for i, p in enumerate(ps))
    g += "".join(f"[v{i}]" for i in range(n)) + f"xstack=inputs={n}:fill=black:layout=" + "|".join(f"{i % c * w}_{i // c * h}" for i in range(n)) + "[v]"
    who = [i for i, p in enumerate(ps) if p["audio"]][:1 if o.sound == "first" else 0 if o.sound == "off" else 16]
    if who:
        g += ";" + "".join(f"[{i}:a:0]aresample=48000,{two(ps[i])}[a{i}];" for i in who) + "".join(f"[a{i}]" for i in who) + f"amix=inputs={len(who)}:normalize=0,alimiter=limit=0.89:level=false:latency=true,apad,atrim=0:{sec:.4f}[a]"
    out = Path(f"{o.out}.mp4")
    ff(*(x for f in o.files for x in ("-i", f)), "-filter_complex", g, "-map", "[v]", *(["-map", "[a]"] if who else []), *encode(v), out)
    return {"files": [out]}


@verb("cameras", "A B [C ...] --switch 0=1;2=2;4=1", "switches between cameras of one event at given seconds; the sound of the first goes on without a break", switch={"required": True})
def cameras(o):
    ps, sw = [film(f) for f in o.files], points(o.switch, 1, "--switch")
    v, sec = ps[0]["video"], seen(ps[0])
    if len(ps) < 2 or any(int(x[0]) != x[0] or not 1 <= x[0] <= len(ps) for _, x in sw) or sw[0][0] != 0 or sw[-1][0] >= sec:
        raise EngineError(f"two clips or more; --switch 0=1;2=2 : from second 0 on, camera 1 to {len(ps)}, inside {sec:.1f} s")
    ends, r, (W, H) = [t for t, _ in sw[1:]] + [sec], fps(v), square(v)
    if bad := [int(x[0]) for (a, x), b in zip(sw, ends) if seen(ps[int(x[0]) - 1]) < b - 0.05]:
        raise EngineError(f"camera {bad[0]} is over before its turn ends")
    cut = [(int(x[0]) - 1, round(a * r), round(b * r)) for (a, x), b in zip(sw, ends)]
    g = "".join(f"[{i}:v]{flat(ps[i]['video'], rate(v))},scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},setsar=1,trim=start_frame={a}:end_frame={b},setpts=PTS-STARTPTS,format=yuv420p[c{k}];" for k, (i, a, b) in enumerate(cut))
    out = Path(f"{o.out}.mp4")
    ff(*(x for f in o.files for x in ("-i", f)), "-filter_complex", g + "".join(f"[c{k}]" for k in range(len(cut))) + f"concat=n={len(cut)}:v=1:a=0,fps={rate(v)}[v]", "-map", "[v]", *own(ps[0]), *encode(v)[:8], *encode(v)[12:], out)
    return {"files": [out]}


# ---- follow: where a thing is, picture by picture
def follow(F, b, start, p, wide=640):
    """[(x, y, size, sure)] for every picture: the middle of the thing in shares, its size against the start. Points that move together carry it, its own look at the start pulls it back."""
    import cv2, numpy as np
    v = p["video"]
    (W, H), r = square(v), fps(v)
    k = min(1.0, wide / W)
    w, h = round(W * k / 2) * 2, round(H * k / 2) * 2
    first = round(start * r)
    ims = reading(F, flat(v), w, h, "gray")
    before = []
    for im in ims:
        before.append(im)
        if len(before) > first:
            break
    if len(before) <= first:
        raise EngineError(f"--at {start:g}: the clip is shorter")
    if first * w * h > 1.5e9:
        raise EngineError("--at is too far from the start: cut the clip there first (video trim)")
    x0, y0, bw, bh = b[0] * w, b[1] * h, b[2] * w, b[3] * h
    if min(bw, bh) < 6:
        raise EngineError("the box is too small to follow")
    a = before[-1]
    ix, iy = max(int(x0), 0), max(int(y0), 0)
    look = a[iy:min(int(y0 + bh), h), ix:min(int(x0 + bw), w)].copy()
    flat_look = look.std() < 3

    def go(row):
        old, x, y, s = a, x0 + bw / 2, y0 + bh / 2, 1.0
        for im in row:
            half = bw * s / 2, bh * s / 2
            m = np.zeros((h, w), np.uint8)
            m[max(int(y - half[1]) - 2, 0):int(y + half[1]) + 3, max(int(x - half[0]) - 2, 0):int(x + half[0]) + 3] = 255
            q, sure, n = cv2.goodFeaturesToTrack(old, 80, 0.02, 4, mask=m) if m.any() else None, 0.0, 0
            if q is not None:
                q = q.reshape(-1, 1, 2).astype(np.float32)
                z, ok, _ = cv2.calcOpticalFlowPyrLK(old, im, q, None, winSize=(21, 21), maxLevel=4)
                back, ok2, _ = cv2.calcOpticalFlowPyrLK(im, old, z, None, winSize=(21, 21), maxLevel=4)
                good = (ok.ravel() == 1) & (ok2.ravel() == 1) & (np.abs(back - q).reshape(-1, 2).max(1) < 1.0)
                q, z = q.reshape(-1, 2)[good], z.reshape(-1, 2)[good]
                n = len(q)
                if n:
                    d = z - q
                    mid = np.median(d, 0)
                    near = np.abs(d - mid).max(1) < max(3.0, 0.06 * max(half))
                    q, z, sure = q[near], z[near], float(near.mean())
                    x, y = x + float(np.median(z[:, 0] - q[:, 0])), y + float(np.median(z[:, 1] - q[:, 1]))
                    if len(q) >= 6:
                        i, j = np.triu_indices(len(q), 1)
                        l = np.hypot(*(q[i] - q[j]).T)
                        far = l > 0.3 * max(half)
                        if far.sum() > 5:
                            g = float(np.median(np.hypot(*(z[i] - z[j]).T)[far] / l[far]))
                            s = min(max(s * min(max(g, 0.94), 1.06), 0.15), 7)
            t = cv2.resize(look, (max(int(look.shape[1] * s), 4), max(int(look.shape[0] * s), 4)), interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_LINEAR)
            th, tw = t.shape
            reach = 6 if n >= 6 and sure > 0.6 else max(16, int(max(half)))   # lost: looked for further away
            lx, ly = int(round(x - tw / 2)) - reach, int(round(y - th / 2)) - reach
            cx, cy = max(lx, 0), max(ly, 0)
            part = im[cy:max(ly + th + 2 * reach, 0), cx:max(lx + tw + 2 * reach, 0)]
            if not flat_look and part.shape[0] >= th and part.shape[1] >= tw:
                c = cv2.matchTemplate(part, t, cv2.TM_CCOEFF_NORMED)
                _, top, _, (px, py) = cv2.minMaxLoc(c)
                if top > 0.65:
                    fx = fy = 0.0
                    if 0 < px < c.shape[1] - 1 and 0 < py < c.shape[0] - 1:   # finer than a pixel
                        e = lambda l, m_, r_: 0.5 * (l - r_) / (l - 2 * m_ + r_) if abs(l - 2 * m_ + r_) > 1e-6 else 0.0
                        fx, fy = e(c[py, px - 1], top, c[py, px + 1]), e(c[py - 1, px], top, c[py + 1, px])
                    nx, ny = cx + px + fx + tw / 2, cy + py + fy + th / 2
                    q_ = 0.5 if n >= 6 else 1.0
                    x, y, sure = x + (nx - x) * q_, y + (ny - y) * q_, max(sure, float(top))
                elif n < 3:
                    sure = min(sure, max(float(top), 0) * 0.5)
            old = im
            yield x / w, y / h, s, sure
    back = list(go(reversed(before[:-1])))[::-1]
    return back + [((x0 + bw / 2) / w, (y0 + bh / 2) / h, 1.0, 1.0)] + list(go(ims))


def lost(tr, r):
    """Lines about the parts where the thing was not seen."""
    out, on = [], None
    for k, x in enumerate([*tr, (0, 0, 0, 1)]):
        if x[3] < 0.35 and on is None:
            on = k
        elif x[3] >= 0.35 and on is not None:
            if k - on > 2:
                out.append(f"LOOK: not found from {on / r:.2f} to {k / r:.2f} s, it stayed where it was last seen")
            on = None
    return out[:6]


def soft_path(xs, r, sec=0.25):
    """The same row without its trembling."""
    import numpy as np
    n = max(1, round(sec * r))
    k = np.hanning(2 * n + 3)[1:-1]
    return np.convolve(np.pad(np.asarray(xs, float), n, mode="edge"), k / k.sum(), "valid")


@verb("crop-follow", "F --aspect 9:16 --box x,y,w,h [--at s] | --what \"man\"", "a narrower clip whose frame goes along with a thing: marked by a box at one second, or found by its name (GPU)", aspect={"default": "9:16"}, box={}, at=NUM(0.0), what={})
def crop_follow(o):
    import cv2, numpy as np
    F = o.files[0]
    p = film(F)
    v, (w, h) = p["video"], square(p["video"])
    if not re.fullmatch(r"\d+(\.\d+)?:\d+(\.\d+)?", o.aspect) or bool(o.box) == bool(o.what):
        raise EngineError("--aspect like 9:16, and --box or --what")
    cw, ch, _, y = media.aspect_box(w, h, o.aspect)
    r, n, say = fps(v), count(p), []
    if o.what:
        z = cutting.follow(F, o.what, o.aspect)
        z = z if isinstance(z, list) else [[0, z]]
        xs = [float(np.interp(k / r, [t for t, _ in z], [c for _, c in z])) * (w - cw) for k in range(n + 2)]
    else:
        tr = follow(F, box(o.box), o.at, p)
        say, xs = lost(tr, r), [min(max(t[0] * w - cw / 2, 0), w - cw) for t in tr]
    xs = soft_path(xs, r, 0.5)
    ys = [y] * len(xs)
    if ch < h and not o.what:
        ys = soft_path([min(max(t[1] * h - ch / 2, 0), h - ch) for t in tr], r, 0.5)
    move = lambda im, k, t: cv2.warpAffine(im, np.float32([[1, 0, -xs[min(k, len(xs) - 1)]], [0, 1, -ys[min(k, len(ys) - 1)]]]), (cw, ch), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    return {**redraw(o, move, p, (cw, ch)), "say": say}


# ---- colour: looks, tables, balance, light range
def cube(fn, n=33):
    """A colour table as .cube text. fn: colours (n*n*n x 3, 0 to 1, red first) -> the new ones."""
    import numpy as np
    g = np.linspace(0, 1, n)
    b, gr, r = np.meshgrid(g, g, g, indexing="ij")   # red runs fastest
    x = np.clip(fn(np.stack([r.ravel(), gr.ravel(), b.ravel()], 1)), 0, 1)
    return f"LUT_3D_SIZE {n}\n" + "\n".join("%.6f %.6f %.6f" % tuple(q) for q in x) + "\n"


def shades(o):
    """[FFmpeg filters] from the options of look that change colours, in their order: look, inks for shadows, middle, lights, curve, tint."""
    f, name = [], o.look or ""
    l = {}
    if name:
        if "=" in name:
            try:
                l = {k.strip(): float(x) for k, x in (y.split("=") for y in name.split(","))}
            except ValueError:
                raise EngineError("--look a name, or light=0.2,warmth=0.3") from None
        else:
            l = name
        try:
            l = dict(cutting.look_of(l))
        except Exception as x:
            raise EngineError(str(x)) from None
    f += cutting.grade({k: x for k, x in l.items() if k != "vignette"})
    if o.shadows or o.mids or o.highs:   # like the three wheels of a colour room: each ink pushes its own part, black stays black and white white
        steps, bend = [i / 16 for i in range(17)], [[0.0] * 17 for _ in "rgb"]
        for c, weight in ((o.shadows, lambda x: (1 - x) ** 3 * min(1, 6 * x)), (o.mids, lambda x: 4 * x * (1 - x)), (o.highs, lambda x: x ** 3 * min(1, 6 * (1 - x)))):
            if c:
                a = rgb(c, "--shadows, --mids, --highs")
                m = 0.2126 * a[0] + 0.7152 * a[1] + 0.0722 * a[2]
                for i, y in enumerate(a):
                    bend[i] = [b + (y - m) / 255 * 0.25 * weight(x) for b, x in zip(bend[i], steps)]
        f.append("format=gbrp,curves=" + ":".join(f"{n}='" + " ".join(f"{x:.4f}/{min(max(x + b, 0), 1):.4f}" for x, b in zip(steps, bs)) + "'" for n, bs in zip("rgb", bend)))
    if o.curve:
        ps = [x.split("/") for x in o.curve.replace(",", " ").split()]
        try:
            ok = len(ps) > 1 and all(0 <= float(y) <= 1 for x in ps for y in x) and all(len(x) == 2 for x in ps)
        except ValueError:
            ok = False
        if not ok:
            raise EngineError("--curve \"0/0 0.5/0.6 1/1\": old brightness/new brightness, 0 to 1")
        f.append(f"format=gbrp,curves=all='{' '.join('/'.join(x) for x in ps)}'")
    if o.tint:
        a = [rgb(c, "--tint") for c in o.tint.split(",")]
        if len(a) != 2:
            raise EngineError("--tint takes two inks, for dark and light: #201008,#ffe8c0")
        f.append("format=gbrp,colorchannelmixer=" + ":".join(f"{i}r=0.2126:{i}g=0.7152:{i}b=0.0722" for i in "rgb") + ",curves=" + ":".join(f"{n}='0/{x / 255:.4f} 1/{y / 255:.4f}'" for n, x, y in zip(("r", "g", "b"), *a)))
    return f, l


HUES = {"red": 0, "orange": 30, "yellow": 60, "green": 120, "cyan": 180, "blue": 240, "magenta": 300}


def one_hue(x, only, hue, color, light):
    """Changes one range of colours, 25 degrees around it whole, faded out at 45. x: n x 3, 0 to 1."""
    import numpy as np
    mx, mn = x.max(1), x.min(1)
    d = mx - mn
    r, g, b = x.T
    with np.errstate(divide="ignore", invalid="ignore"):
        h = np.where(mx == r, (g - b) / d % 6, np.where(mx == g, (b - r) / d + 2, (r - g) / d + 4)) * 60
        s = np.where(mx > 0, d / mx, 0)
    h = np.where(d > 1e-9, h, 0)
    off = np.abs((h - HUES[only] + 180) % 360 - 180)
    k = np.clip((45 - off) / 20, 0, 1) * np.clip((s - 0.08) / 0.15, 0, 1)
    h2 = (h + ((HUES[hue] if hue in HUES else HUES[only]) - HUES[only])) % 360 / 60
    s2, v2 = np.clip(s * color, 0, 1), np.clip(mx * light, 0, 1)
    f = lambda n: v2 - v2 * s2 * np.clip(np.minimum((n + h2) % 6, 4 - (n + h2) % 6), 0, 1)
    y = np.stack([f(5), f(3), f(1)], 1)
    return x + (y - x) * k[:, None]


LOOK = {"look": {}, "shadows": {}, "mids": {}, "highs": {}, "curve": {}, "tint": {}}


@verb("look", "F [--look warm|light=0.2,warmth=0.3] [--shadows #c --mids #c --highs #c] [--curve \"0/0 1/1\"] [--tint #dark,#light] [--cube F.cube] [--then warm]", "a look on a finished clip; --then: changes slowly into this second look; the sound stays", cube={}, then={}, **LOOK)
def look(o):
    p = film(o.files[0])
    w, h = square(p["video"])

    def chain(o, tag):
        f, l = shades(o)
        soft = {k: x for k, x in l.items() if k in ("glow", "vignette", "grain")}
        if o.cube:
            if not Path(o.cube).is_file() or Path(o.cube).suffix.lower() not in (".cube", ".3dl", ".dat"):
                raise EngineError(f"--cube {o.cube}: no .cube file")
            f.append(f"format=gbrp10le,lut3d={path(o.cube)}:interp=tetrahedral")
        return ",".join([*([cutting.finish({"glow": soft["glow"]}, w, h, tag)] if soft.get("glow") else []), *f, *([cutting.finish({k: x for k, x in soft.items() if k != "glow"}, w, h, tag)] if {"vignette", "grain"} & set(soft) else [])])
    a = chain(o, "a")
    if not a and not o.then:
        raise EngineError("which look? --look, --shadows, --mids, --highs, --curve, --tint or --cube")
    if not o.then:
        return filtered(o, a, p)
    n = argp(o, look=o.then, shadows=None, mids=None, highs=None, curve=None, tint=None, cube=None)
    sec = max(seen(p) - 1 / fps(p["video"]), 0.01)
    return filtered(o, f"[0:v]{flat(p['video'])},split[x][y];[x]{a or 'null'},format=yuv444p[xx];[y]{chain(n, 'b')},format=yuv444p[yy];[xx][yy]blend=all_expr='A+(B-A)*clip(T/{sec:.4f},0,1)'[v]", p)


def argp(o, **new):
    """The options with some changed."""
    n = copy.copy(o)
    for k, v in new.items():
        setattr(n, k, v)
    return n


@verb("cube", "--look warm [other options of look]", "writes a look as a .cube file, for other programs and for video look --cube", **LOOK)
def write_cube(o):
    import numpy as np
    f, l = shades(o)
    if not f:
        raise EngineError("which look? --look, --shadows, --mids, --highs, --curve or --tint")
    n, out = 33, Path(f"{o.out}.cube")

    def through(x):
        r = subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-f", "rawvideo", "-pix_fmt", "rgb48le", "-s", f"{n * n}x{n}", "-i", "-", "-vf", "format=yuv444p16le," * any(y.startswith("eq") for y in f) + ",".join(f) + ",scale=flags=accurate_rnd+full_chroma_int,format=rgb48le", "-f", "rawvideo", "-"], input=(x * 65535 + 0.5).astype("<u2").tobytes(), capture_output=True)
        if r.returncode:
            raise EngineError("ffmpeg: " + r.stderr.decode("utf-8", "replace")[-300:])
        return np.frombuffer(r.stdout, "<u2").reshape(-1, 3) / 65535
    out.write_text(cube(through, n), "ascii")
    left = [k for k in ("vignette", "grain", "glow") if l.get(k)]
    return {"files": [out], "say": [f"{', '.join(left)} cannot stand in a colour table and are left out"] if left else []}


@verb("one-colour", "F --only red [--hue blue] [--color 1] [--light 1]", "changes one colour range only: another hue, more or less colour (0 = grey), lighter or darker", only={"choices": list(HUES), "required": True}, hue={"choices": list(HUES)}, color=NUM(1.0), light=NUM(1.0))
def one_colour(o):
    if not (o.hue or o.color != 1 or o.light != 1) or not (0 <= o.color <= 4 and 0 <= o.light <= 4):
        raise EngineError("--hue, --color or --light (0 to 4)")
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
        f = Path(d) / "c.cube"
        f.write_text(cube(lambda x: one_hue(x, o.only, o.hue, o.color, o.light), 65), "ascii")
        return filtered(o, f"format=gbrp10le,lut3d={path(f)}:interp=tetrahedral")


def sample(F, p, n=40, wide=320):
    """Some pictures spread over the clip, small, red first."""
    import numpy as np
    v = p["video"]
    w, h = square(v)
    k = min(1, wide / w)
    return np.stack(list(reading(F, f"{flat(v)},select='not(mod(n,{max(1, count(p) // n)}))',setpts=N/TB", round(w * k / 2) * 2, round(h * k / 2) * 2)))[..., ::-1]


@verb("balance", "F [--grey x,y,w,h] [--levels]", "takes a colour cast out: by a grey thing in the picture, else by the whole; --levels: also from black to white", grey={}, levels=ON)
def balance(o):
    import numpy as np
    F = o.files[0]
    p = film(F)
    x = sample(F, p).astype(np.float64)   # one change for the whole clip: one per picture flickers
    if o.grey:
        a, b, w, h = box(o.grey, "--grey")
        H, W = x.shape[1:3]
        c = x[:, int(b * H):max(int((b + h) * H), int(b * H) + 1), int(a * W):max(int((a + w) * W), int(a * W) + 1)].reshape(-1, 3).mean(0)
    else:
        c = ((x.reshape(-1, 3) / 255) ** 4).mean(0) ** 0.25 * 255   # bright things count more, they show the light
    k = np.clip(c.mean() / np.maximum(c, 1), 0.5, 2)
    k = k if o.grey else 1 + (k - 1) * 0.9
    f, say = [f"format=gbrp,colorchannelmixer=rr={k[0]:.4f}:gg={k[1]:.4f}:bb={k[2]:.4f}"], ["red x%.2f, green x%.2f, blue x%.2f" % tuple(k)]
    if o.levels:
        y = np.clip(x * k, 0, 255) @ (0.2126, 0.7152, 0.0722)
        a, b = np.percentile(y, 1), np.percentile(y, 99)
        if b - a < 25:
            raise EngineError("--levels: the picture is nearly one flat colour")
        g = (230 - 20) / (b - a)
        f.append("lutrgb=" + ":".join(f"{i}='clip((val-{a:.2f})*{g:.4f}+20,0,255)'" for i in "rgb"))
        say.append(f"brightness {a:.0f} to {b:.0f} -> 20 to 230")
    return {**filtered(o, ",".join(f), p), "say": say}


@verb("hdr", "F [--to sdr|hlg]", "an HDR clip of a phone in normal colours, or a normal clip as HLG for HDR screens (H.265, 10 bit)", to={"choices": ["sdr", "hlg"], "default": "sdr"})
def to_hdr(o):
    p = film(o.files[0])
    v, out = p["video"], Path(f"{o.out}.mp4")
    if o.to == "sdr":
        if not hdr(v):
            raise EngineError("this clip is not HDR (no PQ or HLG in its tags)")
        g = f"{flat(v)},zscale=t=linear:p=bt709:m=gbr:npl=203:rin=tv,format=gbrpf32le,tonemap=mobius:param=0.6:desat=0:peak=5,zscale=t=bt709:m=bt709:r=tv,format=yuv420p"
        ff("-i", o.files[0], "-map", "0:v:0", "-vf", g, *X264, *TAGS, "-movflags", "+faststart", *own(p), out)
        return {"files": [out]}
    if hdr(v):
        raise EngineError("this clip is HDR already")
    m = "bt709" if matrix(v) == "bt709" else "smpte170m"
    ff("-i", o.files[0], "-map", "0:v:0", "-vf", f"{flat(v)},zscale=tin=bt709:pin=bt709:min={m}:rin=tv:t=linear:p=bt2020:m=gbr:npl=203,format=gbrpf32le,zscale=t=arib-std-b67:m=bt2020nc:r=tv:npl=203,format=yuv420p10le", "-c:v", "libx265", "-crf", 16, "-preset", "medium", "-tag:v", "hvc1", "-x265-params", "log-level=error:colorprim=bt2020:transfer=arib-std-b67:colormatrix=bt2020nc", "-color_primaries", "bt2020", "-color_trc", "arib-std-b67", "-colorspace", "bt2020nc", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", *own(p), out)
    return {"files": [out]}


TAGS = ["-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-color_range", "tv"]


# ---- effects: one door, with a time range and a strength
def effects(o, w, h, r, n):
    """name -> fn(picture, number, second since the start of the effect, strength 0 to 1 of the ramp) -> picture."""
    import cv2, numpy as np
    s, rng, f32 = o.strength, np.random.default_rng(o.seed), np.float32
    blur = lambda im, q: cv2.GaussianBlur(im, (0, 0), q) if q > 0.15 else im
    screen = lambda a, b: 255 - (255 - a.astype(f32)) * (255 - b.astype(f32)) / 255
    byte = lambda x: np.clip(x + 0.5, 0, 255).astype(np.uint8)
    light = lambda im: im @ f32((0.114, 0.587, 0.299))
    y, x = np.mgrid[0:h, 0:w].astype(f32)
    big = max(w, h) / 1280

    def focus(im, k, t, a):
        return blur(im, h / 45 * s * a)

    def tilt(im, k, t, a):
        m = np.clip((np.abs(y / h - 0.55) - 0.13) / 0.2, 0, 1)
        return mix(im, blur(im, h / 70 * s), m * a)

    def halation(im, k, t, a):
        l = np.clip((light(im) - 200) / 45, 0, 1) * 255
        g = np.maximum(blur(l, h / 60) * 1.1, blur(l, h / 25) * 1.4)
        out = im.astype(f32)
        out[..., 2] = screen(out[..., 2], np.clip(g * 0.85 * s * a, 0, 255))
        out[..., 1] = screen(out[..., 1], np.clip(g * 0.12 * s * a, 0, 255))
        return byte(out)

    def mirror(im, k, t, a):
        out = im.copy()
        out[:, w - w // 2:] = im[:, :w // 2][:, ::-1]
        return out

    ink = {}

    def poster(im, k, t, a):   # the inks are chosen once, from the first picture on: chosen anew each time they flicker
        q = cv2.bilateralFilter(im, 7, 45, 5)
        if "p" not in ink:
            ink["p"] = cv2.kmeans(ink["seen"].reshape(-1, 3).astype(f32), 12, None, (3, 30, 0.5), 2, cv2.KMEANS_PP_CENTERS)[2]
        small = q.reshape(-1, 3)
        table = ink.get("t")
        if table is None:   # nearest ink for every colour in steps of 8
            c = np.stack(np.meshgrid(*[np.arange(32) * 8 + 4] * 3, indexing="ij"), -1).reshape(-1, 1, 3).astype(f32)
            table = ink["t"] = np.abs(c - ink["p"][None]).sum(-1).argmin(1).astype(np.uint8)
        i = small // 8
        return byte(ink["p"])[table[i[:, 0].astype(int) * 1024 + i[:, 1].astype(int) * 32 + i[:, 2]]].reshape(h, w, 3)

    def sketch(im, k, t, a):
        g = byte(light(im))
        d = byte(255.0 * g / np.maximum(blur(g, 4 * big + 1).astype(f32), 1))
        d = byte(255 * np.clip((d.astype(f32) / 255 - 0.55) / 0.43, 0, 1) ** 1.3)
        return cv2.cvtColor(d, cv2.COLOR_GRAY2BGR)

    def pixels(im, k, t, a):
        q = max(2, round(h / 45 * s))
        return cv2.resize(cv2.resize(im, (max(w // q, 1), max(h // q, 1)), interpolation=cv2.INTER_AREA), (w, h), interpolation=cv2.INTER_NEAREST)

    def dots(im, k, t, a):
        q = max(4.0, h / 80 * s)
        u, v = (x + y) / 1.41421 / q, (x - y) / 1.41421 / q
        cell = (np.cos(2 * np.pi * u) + np.cos(2 * np.pi * v)) / 4 + 0.5
        g = blur(byte(light(im)), q / 3).astype(f32) / 255
        return cv2.cvtColor(byte(255 * np.clip((g - (1 - cell)) * q * 0.7 + 0.5, 0, 1)), cv2.COLOR_GRAY2BGR)

    def glitch(im, k, t, a):
        e = np.random.default_rng((o.seed, k // 2))   # a new fault every second picture
        q = max(4, round(8 * s * big * (0.7 + 0.6 * e.random())))
        out = im.copy()
        out[:, q:, 2], out[:, :-q, 0] = im[:, :-q, 2], im[:, q:, 0]
        for _ in range(int(e.integers(2, 6))):
            a0, b0 = int(e.integers(0, h)), int(e.integers(max(2, h // 60), h // 10))
            out[a0:a0 + b0] = np.roll(out[a0:a0 + b0], int(e.integers(-w // 12, w // 12)), 1)
        return out

    def old_film(im, k, t, a):
        e = np.random.default_rng((o.seed, k))
        g = light(im)[..., None]
        z = (g + (im - g) * 0.25) * 0.86 + 20
        z = z * f32((0.86, 0.97, 1.04)) * (1 + 0.035 * s * (e.random() - 0.5) * 2)
        dx, dy = 1.6 * big * s * math.sin(k * 0.9) + e.normal(0, 0.5), 2.2 * big * s * math.sin(k * 0.37) + e.normal(0, 0.7)
        z = cv2.warpAffine(z.astype(f32), f32([[1, 0, dx], [0, 1, dy]]), (w, h), borderMode=cv2.BORDER_REFLECT)
        m = np.zeros((h, w), f32)
        line = np.random.default_rng((o.seed, k // 9))
        for _ in range(int(line.integers(1, 4))):   # a scratch stands for some pictures and trembles
            c = line.random() * w + e.normal(0, 0.8)
            cv2.line(m, (round(c), 0), (round(c + line.normal(0, 4)), h), float(line.choice([-70, 90]) * (0.5 + 0.5 * e.random())), max(1, round(big)), cv2.LINE_AA)
        for _ in range(int(e.integers(3, 12) * s + 1)):
            c, q = (int(e.random() * w), int(e.random() * h)), (int(e.integers(1, 4) * big + 1), int(e.integers(1, 3) * big + 1))
            cv2.ellipse(m, c, q, float(e.random() * 180), 0, 360, float(e.choice([-130, -90, 120])), -1, cv2.LINE_AA)
        z = z + (blur(m, 0.5) + cv2.resize(e.normal(0, 7 * s, (h // 2 + 1, w // 2 + 1)).astype(f32), (w, h)))[..., None]
        return byte(z * (1 - 0.35 * np.clip(np.hypot(x / w - 0.5, y / h - 0.5) - 0.35, 0, 1) / 0.36)[..., None])

    def hit(im, k, t, a):
        q = 0.022 * w * s * math.exp(-9 * t)
        if q < 0.3:
            return im
        z = 1 + 2.4 * q / h
        return cv2.warpAffine(im, f32([[z, 0, w * (1 - z) / 2 + q * math.cos(2.4 * k)], [0, z, h * (1 - z) / 2 + q * 0.8 * math.sin(3.1 * k + 1.2)]]), (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

    def speed_lines(im, k, t, a):
        e = np.random.default_rng((o.seed, k // 2))
        m, R = np.zeros((h, w), np.uint8), math.hypot(w, h)
        for _ in range(int(90 * s)):
            c, d, q = e.random() * 2 * math.pi, 0.62 + 0.3 * e.random(), e.uniform(0.002, 0.007)
            tip = (w / 2 + math.cos(c) * w / 2 * d, h / 2 + math.sin(c) * h / 2 * d)
            cv2.fillPoly(m, [np.int32([[tip[0] * 8, tip[1] * 8], *[[(w / 2 + math.cos(c + i * q) * R) * 8, (h / 2 + math.sin(c + i * q) * R) * 8] for i in (-1, 1)]])], 255, cv2.LINE_AA, 3)
        return mix(im, np.full_like(im, 255), m.astype(f32) / 255 * a)


    def falling(kind):
        """Near and far pieces; each crosses the picture a whole number of times, so the clip loops without a jump."""
        many, slow, size, side = {"rain": (420, 1.1, 1, 0.12), "snow": (260, 0.16, 2.2, 0.03), "petals": (45, 0.14, 5, 0.12), "dust": (120, 0.02, 1.6, 0.02)}[kind]
        c = int(many * s)
        px, py, near = rng.random(c), rng.random(c), rng.random(c) ** 2 * 0.75 + 0.25
        turns = np.maximum(1, np.round(slow * near * 1.6 * n / r)) if kind != "dust" else np.round(rng.uniform(-1, 1, c))
        away, phase = np.round(side * turns / np.maximum(slow, 0.05) * (0.12 if kind == "rain" else 0.4)), rng.random(c) * 6.28

        def draw(im, k, t, a):
            m, q = np.zeros((h, w), np.uint8), k / n
            Y, X = (py + turns * q) % 1, (px + away * q + (0.012 * np.sin(phase + 6.28 * np.round(3 * near) * q * max(1, round(n / r / 4))) if kind != "rain" else 0)) % 1
            for i in range(c):
                X_, Y_ = X[i] * w, Y[i] * h * 1.1 - 0.05 * h
                z = size * big * near[i] * 1.4 + 0.6
                if kind == "rain":
                    l = turns[i] / (n / r) * h * 0.022 + 6 * big
                    cv2.line(m, (round(X_ * 8), round(Y_ * 8)), (round((X_ - away[i] / max(turns[i], 1) * w / h * l) * 8), round((Y_ - l) * 8)), int(60 + 110 * near[i]), max(1, round(1.3 * big * near[i])), cv2.LINE_AA, 3)
                elif kind == "petals":
                    cv2.ellipse(m, (round(X_), round(Y_)), (round(z + 2), max(1, round((z + 2) * abs(math.sin(phase[i] + 9 * q)) * 0.7))), math.degrees(phase[i] + 6.28 * 2 * q), 0, 360, int(150 + 100 * near[i]), -1, cv2.LINE_AA)
                else:
                    cv2.circle(m, (round(X_ * 8), round(Y_ * 8)), round(z * 8), int((60 if kind == "dust" else 120) + 110 * near[i]), -1, cv2.LINE_AA, 3)
            m = blur(m, 0.6 * big + 0.2).astype(f32) / 255 * a
            return mix(im, np.full_like(im, f32((196, 170, 250) if kind == "petals" else (245, 238, 232))), m * (0.55 if kind == "rain" else 0.9))
        return draw
    if o.what in ("rain", "snow", "petals", "dust"):
        return falling(o.what), ink
    return {"blur": focus, "tilt-shift": tilt, "halation": halation, "mirror": mirror, "poster": poster, "sketch": sketch, "pixels": pixels, "dots": dots, "glitch": glitch, "old-film": old_film, "hit": hit, "speed-lines": speed_lines}[o.what], ink


EFFECTS = ["blur", "tilt-shift", "halation", "mirror", "poster", "sketch", "pixels", "dots", "glitch", "old-film", "hit", "speed-lines", "rain", "snow", "petals", "dust", "trails", "motion-blur", "strobe"]


@verb("effect", "F --what " + "|".join(EFFECTS) + " [--from s --to s] [--strength 1] [--soft s] [--seed 1]", "an effect on a whole clip or a part; --soft: comes and goes", time=True, what={"choices": EFFECTS, "required": True}, strength=NUM(1.0), soft=NUM(0.0), seed=INT(1))
def effect(o):
    p = film(o.files[0])
    v = p["video"]
    a, b = span(o, p)
    (w, h), r, n = square(v), fps(v), count(p)
    if not 0.1 <= o.strength <= 4 or not 0 <= o.soft <= (b - a) / 2:
        raise EngineError("--strength 0.1 to 4, --soft up to half of the part")
    if o.what in ("trails", "motion-blur", "strobe"):
        f = {"trails": f"format=gbrp,lagfun=decay={min(0.93 + 0.02 * o.strength, 0.985) if o.strength >= 1 else 0.8 + 0.15 * o.strength:.3f}",
             "motion-blur": f"minterpolate=fps={r * 8:.4f}:mi_mode=mci:mc_mode=aobmc:vsbmc=1:scd=fdiff,tmix=frames={max(2, min(round(5 * o.strength), 16))},fps={rate(v)}",
             "strobe": f"fps={r / max(2, round(4 * o.strength)):.5f}:round=down,fps={rate(v)}"}[o.what]
        return filtered(o, f"[0:v]{flat(v)},split[x][y];[y]{f},format=yuv420p,setsar=1[z];[x]format=yuv420p[x1];[x1][z]overlay=enable='between(t,{a:.4f},{b - 0.5 / r:.4f})'[v]", p)
    fn, ink = effects(o, w, h, r, n)
    if o.what == "poster":
        ink["seen"] = sample(o.files[0], p, 12, 96)[..., ::-1]

    def draw(im, k, t):
        if t < a - 1e-6 or t >= b - 1e-6 and b < p["seconds"] - 1e-3:
            return im
        q = min(1.0, (t - a) / o.soft, (b - t) / o.soft) if o.soft else 1.0
        return fn(im, k, t - a, max(q, 0.0))
    return redraw(o, draw, p)


# ---- changes: from one clip into the next
HOW = {"circle": "circleopen", "circle-close": "circleclose", "clock": "radial", "blur": "hblur", "pixels": "pixelize", "cover": "coverleft", "reveal": "revealleft", "squeeze": "squeezeh", "diagonal": "diagtl", "slices": "hlslice", "dissolve": "fade", "wipe": "wipeleft", "zoom": "zoomin"}
OWN = ("whip", "flow", "light", "matte")


@verb("change", "A B --how " + "|".join([*HOW, *OWN]) + " [--seconds 0.5] [--matte PICTURE]", "a soft change from one clip into the next; flow hides a jump cut; matte: dark parts of the picture change first", how={"choices": [*HOW, *OWN], "required": True}, seconds=NUM(0.5), matte={})
def change(o):
    import cv2, numpy as np
    if len(o.files) != 2:
        raise EngineError("two clips")
    A, B = o.files
    p, q = film(A), film(B)
    v, (w, h), r, out = p["video"], square(p["video"]), fps(p["video"]), Path(f"{o.out}.mp4")
    n, m, d = count(p), round(seen(q) * r), max(2, round(o.seconds * r))
    if d >= min(n, m):
        raise EngineError("--seconds is longer than one of the clips")
    if (o.how == "matte") != bool(o.matte) or o.matte and not Path(o.matte).is_file():
        raise EngineError("--how matte needs --matte PICTURE, and only it")
    fit = f"{flat(q['video'], rate(v))},scale={w}:{h}:force_original_aspect_ratio=increase:flags=lanczos,crop={w}:{h},setsar=1"
    k, base = d / r, "aresample=48000:async=1:first_pts=0,"

    def snd(i):
        """The two sounds, from the inputs i and i + 1."""
        return "".join((f"[{i + j}:a:0]{base}{two(x)},apad" if x["audio"] else "anullsrc=r=48000:cl=stereo") + f",atrim=0:{end:.5f}[s{j}];" for j, (x, end) in enumerate(((p, n / r), (q, m / r)))) + f"[s0][s1]acrossfade=d={k:.5f}:c1=qsin:c2=qsin[a]"
    if o.how in HOW:
        g = f"[0:v]{flat(v)},tpad=stop=-1:stop_mode=clone,trim=end_frame={n},format=yuv420p,settb=1/90000[x];[1:v]{fit},tpad=stop=-1:stop_mode=clone,trim=end_frame={m},format=yuv420p,settb=1/90000[y];[x][y]xfade=transition={HOW[o.how]}:duration={k:.5f}:offset={(n - d) / r:.5f}[v];{snd(0)}"
        ff("-i", A, "-i", B, "-filter_complex", g, "-map", "[v]", "-map", "[a]", *encode(v), out)
        return {"files": [out], "say": [f"{(n + m - d) / r:.2f} s: shorter by the {k:.2f} s of the change"]}
    ease = lambda x: x * x * (3 - 2 * x)
    f32 = np.float32
    if o.matte:
        mt = cv2.GaussianBlur(np.asarray(turned(o.matte).convert("L").resize((w, h)), f32), (0, 0), 1.5)
        rank = np.argsort(np.argsort(mt.ravel(), kind="stable")).reshape(h, w).astype(f32) / (w * h)   # by order, so that it goes evenly whatever the picture is
    flow = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    gx, gy = np.meshgrid(np.arange(w, dtype=f32), np.arange(h, dtype=f32))

    def between(a, b, i):
        t = (i + 1) / (d + 1)
        if o.how == "whip":
            e, speed = ease(t), 6 * t * (1 - t)
            s = round(e * w)
            both = np.concatenate([a, b], 1)[:, s:s + w]
            return cv2.blur(both, (max(1, round(speed * w / d * 0.9)) | 1, 1), borderType=cv2.BORDER_REPLICATE)
        if o.how == "matte":
            return mix(a, b, np.clip((t * 1.12 - rank) / 0.12, 0, 1))
        if o.how == "light":
            hard = a if t < 0.5 else b
            c = np.exp(-(((gx / w - (1.5 * t - 0.25)) / 0.42) ** 2 + ((gy / h - 0.35) / 0.9) ** 2))[..., None] * (math.sin(math.pi * t) ** 1.5 * 1.35)
            c = c * f32((70, 150, 255)) + 255 * max(0, 1 - abs(t - 0.5) * d / 1.6) * 0.75
            return (255 - (255 - hard.astype(f32)) * (255 - np.clip(c, 0, 255)) / 255 + 0.5).clip(0, 255).astype(np.uint8)
        ga, gb = (cv2.cvtColor(x, cv2.COLOR_BGR2GRAY) for x in (a, b))   # both pictures bent towards the place between them
        ab, ba = flow.calc(ga, gb, None), flow.calc(gb, ga, None)
        t = ease(t)
        x = cv2.remap(a, gx - t * ab[..., 0], gy - t * ab[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        y = cv2.remap(b, gx - (1 - t) * ba[..., 0], gy - (1 - t) * ba[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        return cv2.addWeighted(x, 1 - t, y, t, 0)
    hold = ",tpad=stop=-1:stop_mode=clone,trim=end_frame="
    a, b = reading(A, flat(v) + hold + str(n), w, h), reading(B, fit + hold + str(m), w, h)
    with Writer(out, w, h, rate(v), v, ["-i", A, "-i", B], ["-filter_complex", snd(1), "-map", "[a]", *AAC]) as wr:
        for _ in range(n - d):
            wr.put(next(a))
        for i in range(d):
            wr.put(between(next(a), next(b), i))
        for im in b:
            wr.put(im)
    return {"files": [out], "say": [f"{(n + m - d) / r:.2f} s: shorter by the {k:.2f} s of the change"]}


def turned(f, mode=None):
    """A picture the way the camera held it."""
    from PIL import Image, ImageOps
    im = ImageOps.exif_transpose(Image.open(f))
    return im.convert(mode) if mode else im


# ---- layers: something laid over a clip, keyed or cut out
def art(f, r, a=0.0):
    """Endless row of pictures with transparency, blue first; a clip holds its last picture."""
    import numpy as np
    if Path(f).suffix.lower() in STILL:
        im = np.asarray(turned(f, "RGBA"))[..., [2, 1, 0, 3]]
        while True:
            yield im
    p = film(f)
    w, h = square(p["video"])
    im = None
    for im in reading(f, flat(p["video"], r).replace(EVEN, f"crop={w}:{h}:0:0"), w, h, "bgra", ["-ss", a] if a else ()):
        yield im
    if im is None:
        raise EngineError(f"no picture in {f}")
    while True:
        yield im


def blend(a, b, how):
    """b on a, both 0 to 1, as every picture program names it."""
    import numpy as np
    return {"normal": lambda: b, "screen": lambda: 1 - (1 - a) * (1 - b), "multiply": lambda: a * b, "add": lambda: np.minimum(a + b, 1), "darken": lambda: np.minimum(a, b), "lighten": lambda: np.maximum(a, b),
            "overlay": lambda: np.where(a < 0.5, 2 * a * b, 1 - 2 * (1 - a) * (1 - b)), "soft": lambda: (1 - 2 * b) * a * a + 2 * b * a, "difference": lambda: np.abs(a - b)}[how]()


MODES = ["normal", "screen", "multiply", "add", "overlay", "soft", "darken", "lighten", "difference"]


@verb("overlay", "F --put PICTURE|CLIP [--path \"0=x,y,w[,turn];2=...\"] [--ease] [--mode screen|multiply|...] [--clear 1] [--from s --to s] [--stick x,y,w,h --at s] [--shadow]",
      "a picture or clip on top: moves along a path (x, y its middle, w its width), sticks to a moving thing, or blends", time=True,
      put={"required": True}, path={}, ease=ON, mode={"choices": MODES, "default": "normal"}, clear=NUM(1.0), stick={}, at=NUM(0.0), shadow=ON, soft=NUM(0.0))
def overlay(o):
    import cv2, numpy as np
    F, f32 = o.files[0], np.float32
    p = film(F)
    v = p["video"]
    (w, h), r = square(v), fps(v)
    a, b = span(o, p)
    if not Path(o.put).is_file() or not 0 <= o.clear <= 1:
        raise EngineError("--put a picture or clip that exists, --clear 0 to 1")
    ps = [(t, (x + [0.0])[:4]) for t, x in points(o.path, (3, 4), "--path")] if o.path else None
    if ps and any(not 0.005 <= x[2] <= 5 for _, x in ps):
        raise EngineError("--path x,y,w: w is the width as a share of the frame, 0.005 to 5")
    tr = follow(F, box(o.stick, "--stick"), o.at, p) if o.stick else None
    say, row = [], art(o.put, rate(v))
    if tr:
        say = lost(tr, r)
        xs, ys, ss = (soft_path([t[i] for t in tr], r, 0.09) for i in range(3))
        zero = min(round(o.at * r), len(xs) - 1)
        ps = ps or [(0.0, [float(xs[zero]), float(ys[zero]), box(o.stick)[2], 0.0])]
        x0, y0 = float(xs[zero]), float(ys[zero])

    def draw(im, k, t):
        if t < a - 1e-6 or t >= b - 1e-6 and b < p["seconds"] - 1e-3:
            return im
        pic = next(row)
        H, W = pic.shape[:2]
        if ps:
            x, y, z, turn_ = at(ps, t if tr else t, o.ease)
            if tr:   # the path is where it stands beside the thing at --at; it grows with it
                i = min(k, len(xs) - 1)
                x, y, z = xs[i] + (x - x0) * ss[i], ys[i] + (y - y0) * ss[i], z * ss[i]
            s = z * w / W
        else:
            x, y, turn_, s = 0.5, 0.5, 0.0, max(w / W, h / H)
        q = max(s, 1e-3)
        if q < 0.7:   # made small first: else it glitters
            pic = cv2.resize(pic, (max(1, round(W * q)), max(1, round(H * q))), interpolation=cv2.INTER_AREA)
            q *= W / pic.shape[1]
            H, W = pic.shape[:2]
        z = pic.astype(f32) / 255
        z[..., :3] *= z[..., 3:]
        c, d = math.cos(math.radians(turn_)) * q, math.sin(math.radians(turn_)) * q
        M = f32([[c, -d, x * w - 0.5 - c * (W - 1) / 2 + d * (H - 1) / 2], [d, c, y * h - 0.5 - d * (W - 1) / 2 - c * (H - 1) / 2]])
        ends = np.array([[0, 0], [W, 0], [0, H], [W, H]], f32) @ M[:, :2].T + M[:, 2]
        room = 8 + (h // 12 if o.shadow else 0)
        x1, y1 = (max(int(m) - room, 0) for m in ends.min(0))
        x2, y2 = min(int(ends[:, 0].max()) + room, w), min(int(ends[:, 1].max()) + room, h)
        if x2 <= x1 or y2 <= y1:
            return im
        M[:, 2] -= x1, y1
        z = cv2.warpAffine(z, M, (x2 - x1, y2 - y1), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
        base = im[y1:y2, x1:x2].astype(f32) / 255
        q = min(1.0, (t - a) / o.soft, (b - t) / o.soft) if o.soft else 1.0
        m = z[..., 3:] * o.clear * max(q, 0)
        if o.shadow:
            e = h / 90
            dark = cv2.GaussianBlur(cv2.warpAffine(m[..., 0], f32([[1, 0, e], [0, 1, e]]), (x2 - x1, y2 - y1)), (0, 0), e)[..., None]
            base = base * (1 - 0.5 * dark)
        if o.mode == "normal":
            new = base * (1 - m) + z[..., :3] * o.clear * max(q, 0)
        else:
            new = base + (blend(base, z[..., :3] / np.maximum(z[..., 3:], 1e-4), o.mode) - base) * m
        out = im.copy()
        out[y1:y2, x1:x2] = (new * 255 + 0.5).clip(0, 255).astype(np.uint8)
        return out
    return {**redraw(o, draw, p), "say": say}


def corners(text):
    try:
        c = [[float(y) for y in x.split(",")] for x in re.split(r"[;\s]+", text.strip())]
    except ValueError:
        c = []
    if len(c) != 4 or any(len(x) != 2 for x in c):
        raise EngineError("--corners \"x,y;x,y;x,y;x,y\": left top, right top, right bottom, left bottom, in shares")
    return c


@verb("pin", "F --put PICTURE|CLIP --corners \"x,y;x,y;x,y;x,y\" [--track --at s] [--front MASK]", "a picture or clip onto a screen, wall or page by its four corners; --track: the surface or camera moves", put={"required": True}, corners={"required": True}, track=ON, at=NUM(0.0), front={})
def pin(o):
    import cv2, numpy as np
    F, f32 = o.files[0], np.float32
    p = film(F)
    v = p["video"]
    (w, h), r = square(v), fps(v)
    if not Path(o.put).is_file() or o.front and not Path(o.front).is_file():
        raise EngineError("--put and --front must be files that exist")
    q0 = f32(corners(o.corners)) * f32((w, h))
    if not cv2.isContourConvex(q0) or cv2.contourArea(q0) < 64:
        raise EngineError("--corners: go round the surface, left top first; no two lines may cross")
    quads, say = None, []
    if o.track:
        first = round(o.at * r)
        k = min(1.0, 960 / w)
        W, H = round(w * k / 2) * 2, round(h * k / 2) * 2
        ims = reading(F, flat(v), W, H, "gray")
        before = [x for _, x in zip(range(first + 1), ims)]
        if len(before) <= first:
            raise EngineError(f"--at {o.at:g}: the clip is shorter")
        zero = q0 * f32((W / w, H / h))
        hole = np.zeros((H, W), np.uint8)
        cv2.fillConvexPoly(hole, np.int32(zero), 255)
        hole = cv2.dilate(hole, np.ones((9, 9), np.uint8))

        def go(row):
            """Points on the surface and its rim carry a plane from picture to picture."""
            old, q, weak = before[-1], zero.copy(), 0
            for im in row:
                m = np.zeros((H, W), np.uint8)
                cv2.fillConvexPoly(m, np.int32(q), 255)
                c = cv2.goodFeaturesToTrack(old, 200, 0.01, 5, mask=cv2.dilate(m, np.ones((9, 9), np.uint8)))
                M = None
                if c is not None and len(c) >= 4:
                    c = np.concatenate([c.reshape(-1, 1, 2), q.reshape(-1, 1, 2)]).astype(f32)
                    z, ok, _ = cv2.calcOpticalFlowPyrLK(old, im, c, None, winSize=(25, 25), maxLevel=4)
                    b, ok2, _ = cv2.calcOpticalFlowPyrLK(im, old, z, None, winSize=(25, 25), maxLevel=4)
                    good = (ok.ravel() == 1) & (ok2.ravel() == 1) & (np.abs(b - c).reshape(-1, 2).max(1) < 0.8)
                    if good.sum() >= 12:
                        M = cv2.findHomography(c[good], z[good], cv2.RANSAC, 1.5)[0]
                    elif good.sum() >= 3:   # too few for a tilt: moved, turned, grown
                        A = cv2.estimateAffinePartial2D(c[good], z[good], ransacReprojThreshold=1.5)[0]
                        M = np.vstack([A, [0, 0, 1]]) if A is not None else None
                if M is not None:
                    new = cv2.perspectiveTransform(q.reshape(-1, 1, 2), M).reshape(-1, 2)
                    if cv2.isContourConvex(new.astype(f32)) and 0.7 < cv2.contourArea(new) / max(cv2.contourArea(q), 1) < 1.4:
                        q, weak = new, 0
                old, weak = im, weak + (M is None)
                yield q * f32((w / W, h / H)), weak
        back = list(go(reversed(before[:-1])))[::-1]
        row = back + [(q0, 0)] + list(go(ims))
        quads = [x for x, _ in row]
        if any(k_ > 4 for _, k_ in row):
            say.append(f"LOOK: the surface was lost at {next(i for i, (_, k_) in enumerate(row) if k_ > 4) / r:.2f} s")
    row = art(o.put, rate(v))
    front = masks(o.front, w, h, rate(v)) if o.front else None

    def draw(im, k, t):
        pic, q = next(row), quads[min(k, len(quads) - 1)] if quads else q0
        side = max(np.hypot(*(q[1] - q[0])), np.hypot(*(q[2] - q[3]))) / pic.shape[1]
        if side < 0.7:
            pic = cv2.resize(pic, None, fx=float(side), fy=float(side), interpolation=cv2.INTER_AREA)
        H, W = pic.shape[:2]
        z = cv2.copyMakeBorder(pic, 2, 2, 2, 2, cv2.BORDER_REPLICATE).astype(f32) / 255   # its own colour beyond the rim, so the soft edge is not dark
        rim = np.zeros(z.shape[:2], f32)
        rim[2:-2, 2:-2] = 1
        z[..., 3] *= rim
        M = cv2.getPerspectiveTransform(f32([[2, 2], [W + 2, 2], [W + 2, H + 2], [2, H + 2]]) - 0.5, f32(q) - 0.5)
        m = cv2.warpPerspective(z[..., 3], M, (w, h), flags=cv2.INTER_LINEAR)
        z = cv2.warpPerspective(z[..., :3], M, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        if front is not None:
            m = m * (1 - next(front))
        return mix(im, (z * 255).clip(0, 255), m)
    return {**redraw(o, draw, p), "say": say}


def clear_film(o, p, ins, g):
    """A clip with transparency: ProRes 4444 for editing programs, WebM for web pages. g ends in [v] with its alpha."""
    out = Path(f"{o.out}.{o.type}")
    kind = ["-c:v", "prores_ks", "-profile:v", "4444", "-pix_fmt", "yuva444p10le", "-alpha_bits", 16, "-vendor", "apl0"] if o.type == "mov" else ["-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p", "-crf", 20, "-b:v", 0, "-row-mt", 1, "-cpu-used", 3, "-auto-alt-ref", 0]
    ff("-i", o.files[0], *ins, "-filter_complex", g, "-map", "[v]", *kind, *(["-map", "0:a:0", *(["-c:a", "pcm_s16le"] if o.type == "mov" else ["-c:a", "libopus", "-b:a", "160k"])] if p["audio"] else []), "-t", f"{seen(p):.4f}", out)
    return {"files": [out]}


@verb("key", "F --color green|blue|#00ff00 | --luma | --plate PICTURE [--back PICTURE|CLIP] [--reach 0.13] [--type mov|webm]", "takes out a green screen, black (--luma) or a background seen empty (--plate); without --back: transparent",
      color={}, luma=ON, plate={}, back={}, reach=NUM(0.13), type={"choices": ["mov", "webm"], "default": "mov"})
def key(o):
    F = o.files[0]
    p = film(F)
    v, (w, h) = p["video"], square(p["video"])
    if bool(o.color) + o.luma + bool(o.plate) != 1 or not 0.01 <= o.reach <= 0.6 or any(x and not Path(x).is_file() for x in (o.back, o.plate)):
        raise EngineError("one of --color, --luma, --plate PICTURE; --reach 0.01 to 0.6; --back a file that exists")
    base, ins = flat(v), []
    if o.color:
        if o.color in ("green", "blue"):   # the real colour of this screen, not the one of a book
            import numpy as np
            x = sample(F, p, 10).reshape(-1, 3).astype(int)
            i = 1 if o.color == "green" else 2
            lead = x[:, i] - np.delete(x, i, 1).max(1)
            if (lead > 40).mean() < 0.02:
                raise EngineError(f"no {o.color} screen seen: --color with its exact colour, like #20c040")
            c = np.median(x[lead > max(40, np.percentile(lead, 95) * 0.6)], 0).astype(int)
            hexa, spill = "0x%02x%02x%02x" % tuple(c), o.color
        else:
            c = rgb(o.color)
            hexa, spill = "0x%02x%02x%02x" % c, "green" if c[1] > c[2] and c[1] > c[0] else "blue" if c[2] > c[0] else None
        g = f"[0:v]{base},format=yuva444p,chromakey={hexa}:{o.reach}:0.06" + (f",despill=type={spill}:mix=0.5:expand=0" if spill else "") + "[k]"
    elif o.luma:
        g = f"[0:v]{base},format=gbrp,split[x][y];[y]format=yuvj444p,extractplanes=y,lut=c0='clip((val-10)*{255 / (255 * o.reach * 2):.4f},0,255)'[m];[x][m]alphamerge[k]"
    else:
        ins = ["-loop", 1, "-i", o.plate]
        g = f"[0:v]{base},format=gbrp,split[x][y];[1:v]scale={w}:{h}:flags=lanczos,setsar=1,format=gbrp[p];[y][p]blend=all_mode=difference:shortest=1,lutrgb=r='val':g='val':b='val',colorchannelmixer=" + ":".join(f"{i}r=.8:{i}g=.8:{i}b=.8" for i in "rgb") + f",format=gray,gblur=sigma={h / 400:.2f},lut=y='clip((val-{255 * o.reach * 0.6:.1f})*{8 / max(o.reach * 8, 0.3):.2f},0,255)',median=radius=2[m];[x][m]alphamerge[k]"
    if not o.back:
        return clear_film(o, p, ins, g + ";[k]null[v]")
    still = Path(o.back).suffix.lower() in STILL
    i = len(ins) // 4 + 1
    ins += (["-loop", 1, "-framerate", rate(v)] if still else ["-stream_loop", -1]) + ["-i", o.back]
    g += f";[{i}:v]fps={rate(v)},scale={w}:{h}:force_original_aspect_ratio=increase:flags=lanczos,crop={w}:{h},setsar=1,format=gbrp[b];[b][k]overlay=format=gbrp:shortest=1,format=yuv420p[v]"
    return filtered(o, g, p, ins, sec=seen(p))


@verb("cut-out", "F --mask MASK [--type mov|webm]", "a clip with a transparent background from its mask (video mask, mask-shape): ProRes 4444 or WebM", mask={"required": True}, type={"choices": ["mov", "webm"], "default": "mov"})
def cut_out(o):
    p = film(o.files[0])
    mask_fits(o.mask, p)
    w, h = square(p["video"])
    still = Path(o.mask).suffix.lower() in STILL
    return clear_film(o, p, [*(["-loop", 1, "-framerate", rate(p["video"])] if still else []), "-i", o.mask], f"[0:v]{flat(p['video'])},format=gbrp[x];[1:v]fps={rate(p['video'])}:start_time=0,scale={w}:{h}:flags=bicubic:out_range=pc,format=yuvj444p,extractplanes=y[m];[x][m]alphamerge[v]")


def mask_fits(m, p):
    if not Path(m).is_file():
        raise EngineError(f"--mask {m}: no such file")
    q = probe(m)
    if not q["video"] or Path(m).suffix.lower() not in STILL and seen(q) < seen(p) - 0.1:
        raise EngineError(f"the mask ends after {seen(q) if q['video'] else 0:.1f} s, the clip after {seen(p):.1f}: make one for this clip")


@verb("behind", "F --text \"WORDS\" --mask MASK [--from s --to s] [--at 0.5,0.4] [--size 0.3] [--color #ffffff]", "large words behind a person or thing: its mask (video mask --what \"man\") stays in front", time=True, text={"required": True}, mask={"required": True}, at={"default": "0.5,0.4"}, size=NUM(0.3), color={"default": "#ffffff"})
def behind(o):
    p = film(o.files[0])
    mask_fits(o.mask, p)
    (w, h), v = square(p["video"]), p["video"]
    a, b = span(o, p)
    still = Path(o.mask).suffix.lower() in STILL
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
        s = Path(d) / "t.ass"
        s.write_text(lettered(w, h, o.text, a, b, xy=o.at, size=o.size, color=o.color, how="fade", line=0, bold="Arial Black"), "utf-8")
        g = f"[0:v]{flat(v)},format=gbrp,split[x][y];[y]{words.burn(s)}[t];[1:v]fps={rate(v)}:start_time=0,scale={w}:{h},format=gbrp,setsar=1[m];[t][x][m]maskedmerge[v]"
        return filtered(o, g, p, [*(["-loop", 1, "-framerate", rate(v)] if still else []), "-i", o.mask], sec=seen(p))


# ---- masks: drawn, changed, and what is hidden by them
@verb("mask-shape", "F --box x,y,w,h | --path \"0=x,y,w,h;2=...\" [--shape box|oval] [--soft 0] [--invert]", "a mask for this clip, white in a box or oval; --soft: width of its edge in pixels; --path: it moves",
      box={}, path={}, shape={"choices": ["box", "oval"], "default": "box"}, soft=NUM(0.0), invert=ON)
def mask_shape(o):
    import numpy as np
    p = film(o.files[0])
    v = p["video"]
    (w, h), r, n, out = square(v), fps(v), count(p), Path(f"{o.out}.mp4")
    if bool(o.box) == bool(o.path) or o.soft < 0:
        raise EngineError("--box or --path, --soft from 0")
    ps = points(o.path, 4, "--path") if o.path else [(0.0, box(o.box))]
    if any(x[2] <= 0 or x[3] <= 0 for _, x in ps):
        raise EngineError("width and height above 0")
    y, x = np.mgrid[0:h, 0:w].astype(np.float32) + 0.5

    def one(t):
        a, b, c, d = at(ps, t)
        cx, cy, rx, ry = (a + c / 2) * w, (b + d / 2) * h, c * w / 2, d * h / 2
        if o.shape == "box":
            q = np.maximum(np.abs(x - cx) - rx, np.abs(y - cy) - ry)   # pixels outside the edge
        else:
            k = np.hypot((x - cx) / rx, (y - cy) / ry)
            q = (k - 1) * k / np.maximum(np.hypot((x - cx) / rx ** 2, (y - cy) / ry ** 2), 1e-6)
        m = np.clip(0.5 - q / max(o.soft, 1), 0, 1)
        return ((1 - m if o.invert else m) * 255 + 0.5).astype(np.uint8)
    still = one(0) if len(ps) == 1 else None
    with Writer(out, w, h, rate(v), {}, pix="gray") as wr:
        for k in range(n):
            wr.put(still if still is not None else one(k / r))
    return {"files": [out]}


@verb("mask-change", "MASK [--grow N] [--invert] [--with MASK2 --how add|cut|both] [--soft N]", "a mask grown or shrunk (below 0) by pixels, turned round, joined with another, softened; in this order", grow=INT(0), invert=ON, soft=NUM(0.0), how={"choices": ["add", "cut", "both"], "default": "add"}, **{"with": {"dest": "second"}})
def mask_change(o):
    import cv2, numpy as np
    p = film(o.files[0])
    (w, h), v = square(p["video"]), p["video"]
    if not (o.grow or o.invert or o.soft or o.second) or abs(o.grow) > 400 or o.soft < 0:
        raise EngineError("--grow -400 to 400, --invert, --soft, --with MASK2")
    if o.second:
        mask_fits(o.second, p)
    e = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * abs(o.grow) + 1,) * 2)
    two = masks(o.second, w, h, rate(v)) if o.second else None

    def fn(im, k, t):
        m = im.max(-1)
        if o.grow:
            m = (cv2.dilate if o.grow > 0 else cv2.erode)(m, e)
        m = 255 - m if o.invert else m
        if two:
            z = (next(two) * 255 + 0.5).astype(np.uint8)
            m = np.maximum(m, z) if o.how == "add" else np.minimum(m, 255 - z) if o.how == "cut" else np.minimum(m, z)
        m = cv2.GaussianBlur(m, (0, 0), o.soft / 2.5) if o.soft else m
        return cv2.cvtColor(m, cv2.COLOR_GRAY2BGR)
    return redraw(o, fn, p)


def face_boxes(F, p, sure=0.55):
    """Every face in every picture: [[(x, y, w, h) in shares]]. A lower bar than for judging: better one too many hidden."""
    import cv2, numpy as np
    f = engine.BASE / "models" / "faces" / "face_detection_yunet_2023mar.onnx"
    if not f.is_file():
        raise EngineError("the face finder is missing: fetch.py")
    w, h = square(p["video"])
    k = min(1.0, 960 / max(w, h))
    w, h = round(w * k / 2) * 2, round(h * k / 2) * 2
    find, out = cv2.FaceDetectorYN.create(str(f), "", (w, h), sure), []
    for im in reading(F, flat(p["video"]), w, h):
        got = find.detect(im)[1]
        out.append([tuple(float(x) for x in g[:14] / np.float32([w, h] * 7)) for g in (got if got is not None else [])])
    return out


@verb("hide", "F --box x,y,w,h [--at s] [--still] | --faces | --mask MASK [--how blur|pixels|black] [--grow 0.15]", "blurs, pixelates or blacks out a moving part: marked once by a box and followed, every face, or a mask",
      box={"action": "append"}, at=NUM(0.0), still=ON, faces=ON, mask={}, how={"choices": ["blur", "pixels", "black"], "default": "blur"}, grow=NUM(0.15))
def hide(o):
    import cv2, numpy as np
    F, f32 = o.files[0], np.float32
    p = film(F)
    v = p["video"]
    (w, h), r, n, say = square(v), fps(v), count(p), []
    if bool(o.box) + o.faces + bool(o.mask) != 1 or not 0 <= o.grow <= 2:
        raise EngineError("one of --box, --faces, --mask; --grow 0 to 2")
    rows, m2 = None, None
    if o.mask:
        mask_fits(o.mask, p)
        m2 = masks(o.mask, w, h, rate(v))
    elif o.faces:
        got = face_boxes(F, p)
        if not any(got):
            raise EngineError("no face found: --box x,y,w,h marks the place")
        near = round(r / 2)   # found a moment earlier or later: hidden here too, a turned head must not flash up
        rows = [[b[:4] for i in range(max(k - near, 0), min(k + near + 1, len(got))) for b in got[i] if abs(i - k) <= 2 or not got[k] or all(abs(b[0] - c[0]) > b[2] for c in got[k])] for k in range(len(got))]
        say.append(f"faces in {sum(map(bool, got))} of {len(got)} pictures; look at the others: a turned head is not always found")
    else:
        each = []
        for t in o.box:
            b = box(t)
            if o.still:
                each.append([b] * (n + 2))
                continue
            tr = follow(F, b, o.at, p)
            say += lost(tr, r)
            each.append([(x - b[2] * s / 2, y - b[3] * s / 2, b[2] * s, b[3] * s) for x, y, s, _ in tr])
        rows = [list(x) for x in zip(*each)]
    say.append("look at every second of it before it goes out")

    def cover(im, m):
        ys, xs = np.flatnonzero(m.max(1) > 0.02), np.flatnonzero(m.max(0) > 0.02)
        if not len(ys) or not len(xs):
            return im
        x1, x2, y1, y2 = xs[0], xs[-1] + 1, ys[0], ys[-1] + 1
        part = im[y1:y2, x1:x2]
        if o.how == "black":
            new = np.zeros_like(part)
        else:   # so few blocks that nothing can be worked back out of it
            k = max(2.0, min(y2 - y1, x2 - x1) / 7)
            small = cv2.resize(part, (max(1, round((x2 - x1) / k)), max(1, round((y2 - y1) / k))), interpolation=cv2.INTER_AREA)
            new = cv2.resize(small, (x2 - x1, y2 - y1), interpolation=cv2.INTER_NEAREST if o.how == "pixels" else cv2.INTER_CUBIC)
        out = im.copy()
        out[y1:y2, x1:x2] = mix(part, new, m[y1:y2, x1:x2])
        return out

    def fn(im, k, t):
        if m2 is not None:
            return cover(im, cv2.GaussianBlur(cv2.dilate(next(m2), np.ones((5, 5), np.uint8)), (0, 0), max(1, h / 360)))
        for a, b, c, d in rows[min(k, len(rows) - 1)] if rows else []:
            m = np.zeros((h, w), f32)
            cx, cy, q = (a + c / 2) * w, (b + d / 2) * h, 1 + o.grow
            if o.faces:
                cv2.ellipse(m, (round(cx), round(cy)), (max(2, round(c * w * q * 0.62)), max(2, round(d * h * q * 0.62))), 0, 0, 360, 1.0, -1, cv2.LINE_AA)
            else:
                cv2.rectangle(m, (round(cx - c * w * q / 2), round(cy - d * h * q / 2)), (round(cx + c * w * q / 2), round(cy + d * h * q / 2)), 1.0, -1)
            im = cover(im, m)
        return im
    return {**redraw(o, fn, p), "say": say}


# ---- repair: noise, flicker, steps, blocks, broken pictures
@verb("denoise", "F [--strong]", "noise out of the picture; --strong for dark phone clips (slower)", strong=ON)
def denoise(o):
    import cv2, numpy as np
    p = film(o.files[0])
    n = 2 if o.strong else 1   # so many pictures before and after

    def fn(ims):
        """Each picture with its neighbours, bent onto it by the movement; where they do not fit they do not count, so nothing leaves a ghost."""
        flow = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_FAST)
        f32, near = np.float32, collections.deque()
        soft = lambda im: cv2.GaussianBlur(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY), (0, 0), 1.6)

        def one(i):
            im, me = near[i]
            h, w = me.shape
            gy, gx = np.mgrid[0:h, 0:w].astype(f32)
            if one.noise is None:   # how strong the noise is: what is left when the picture is taken away, in the calm half of the tiles
                d = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(f32)
                d = d - cv2.medianBlur(d.astype(np.uint8), 3)
                t = [d[y:y + 16, x:x + 16].std() for y in range(0, h - 15, 16) for x in range(0, w - 15, 16)]
                one.noise = max(float(np.percentile(t, 40)), 0.6)
            sum_, weight = im.astype(f32), np.ones((h, w), f32)
            for j, (other, og) in enumerate(near):
                if j == i:
                    continue
                f = flow.calc(me, og, None)
                x, y = gx + f[..., 0], gy + f[..., 1]
                moved = cv2.remap(other, x, y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
                off = np.abs(cv2.GaussianBlur(moved.astype(f32) - im, (0, 0), 1.5)).max(-1)
                k = np.exp(-(off / (one.noise * 0.9 + 1)) ** 2)
                sum_ += moved * k[..., None]
                weight += k
            out = np.clip(sum_ / weight[..., None] + 0.5, 0, 255).astype(np.uint8)
            s = one.noise * (0.9 if not o.strong else 1.1)
            return cv2.fastNlMeansDenoisingColored(out, None, s, s * 1.3, 5, 15) if o.strong else cv2.bilateralFilter(out, 5, s * 3.2, 1.6)
        one.noise = None
        at_ = 0
        for im in ims:
            near.append((im, soft(im)))
            if len(near) > n:
                yield one(at_)
                if at_ == n:
                    near.popleft()
                else:
                    at_ += 1
        while at_ < len(near):
            yield one(at_)
            at_ += 1
    return redraw(o, fn, p)


@verb("deflicker", "F", "brightness that jumps from picture to picture made even; cuts and slow changes stay")
def deflicker(o):
    import numpy as np
    F = o.files[0]
    p = film(F)
    v = p["video"]
    small = np.stack([im.astype(np.float32) for im in reading(F, flat(v), 64, 36, "gray")])
    step = np.zeros(len(small))   # how much brighter than the one before, as most of the picture says: a thing that walks by does not count
    cut = [0]
    for k in range(1, len(small)):
        a, b = small[k - 1], small[k]
        use = (a > 12) & (a < 243) & (b > 12) & (b < 243)
        q = np.log(b[use] / a[use]) if use.sum() > 100 else np.zeros(1)
        if np.percentile(np.abs(q - np.median(q)), 60) > 0.15:
            cut.append(k)
        else:
            step[k] = np.median(q)
    gain, n = np.ones(len(small)), max(3, round(fps(v) / 3))
    for a, b in zip(cut, [*cut[1:], len(small)]):
        l = np.cumsum(step[a:b]) - step[a]
        m = min(n, (b - a - 1) // 2)
        if m:
            k = np.hanning(2 * m + 3)[1:-1]
            calm = np.convolve(np.pad(l, m, mode="reflect", reflect_type="odd"), k / k.sum(), "valid")
            gain[a:b] = np.exp(np.clip(calm - l, -0.35, 0.35))

    def fn(im, k, t):
        q = gain[min(k, len(gain) - 1)]
        x = np.arange(256) * q
        x = np.where(x > 235, 235 + 20 * (1 - np.exp(-(np.maximum(x, 235) - 235) / 20)), x) if q > 1 else x   # lights bend, they do not break off
        return (x + 0.5).clip(0, 255).astype(np.uint8)[im]
    return {**redraw(o, fn, p), "say": [f"changed by up to {np.abs(gain - 1).max():.1%}"]}


@verb("deband", "F [--ten]", "steps in skies and soft shades made smooth, with a little grain; --ten: H.265 with 10 bit, the best way", ten=ON)
def deband(o):
    p = film(o.files[0])
    v = p["video"]
    k = square(v)[1] / 720
    chain = f"format=yuv420p10le,deband=1thr=0.022:2thr=0.02:3thr=0.02:range={max(24, round(60 * k))}:blur=1:coupling=0,deband=1thr=0.012:2thr=0.012:3thr=0.012:range={max(12, round(26 * k))}:blur=1"
    if not o.ten:
        return filtered(o, f"{chain},noise=c0s=5:c0f=t+u", p)
    out = Path(f"{o.out}.mp4")
    ff("-i", o.files[0], "-map", "0:v:0", "-vf", f"{flat(v)},{chain}", "-c:v", "libx265", "-crf", 15, "-preset", "medium", "-x265-params", "log-level=error:aq-mode=3", "-tag:v", "hvc1", *encode(v)[12:], *own(p), out)
    return {"files": [out]}


@verb("deblock", "F [--strong]", "blocks and rims from strong compression made soft", strong=ON)
def deblock(o):
    return filtered(o, f"format=yuv420p,deblock=filter={'strong' if o.strong else 'weak'}:block=8:alpha=0.12:beta=0.07:gamma=0.06:delta=0.05,spp=quality=4:qp={18 if o.strong else 10}")


@verb("sharpen", "F [--by 1]", "a clip sharper without white rims, 0.1 to 3", by=NUM(1.0))
def sharpen(o):
    import cv2, numpy as np
    if not 0.1 <= o.by <= 3:
        raise EngineError("--by 0.1 to 3")
    p = film(o.files[0])
    q = max(1.0, square(p["video"])[1] / 1080)
    e = np.ones((2 * round(1.6 * q) + 1,) * 2, np.uint8)

    def fn(im, k, t):
        y = cv2.cvtColor(im, cv2.COLOR_BGR2YCrCb)
        l = y[..., 0].astype(np.float32)
        new = l + o.by * 1.2 * (l - cv2.GaussianBlur(l, (0, 0), 1.1 * q)) + o.by * 0.5 * (l - cv2.GaussianBlur(l, (0, 0), 2.2 * q))
        y[..., 0] = np.clip(new, cv2.erode(y[..., 0], e).astype(np.float32) - 3, cv2.dilate(y[..., 0], e).astype(np.float32) + 3).clip(0, 255) + 0.0   # never far beyond what lies beside it: no rims
        return cv2.cvtColor(y, cv2.COLOR_YCrCb2BGR)
    return redraw(o, fn, p)


@verb("deinterlace", "F [--film]", "the combs of old television and tape out; --film: cinema that was stretched to 30 pictures gets its 24 back", film=ON)
def deinterlace(o):
    p = film(o.files[0])
    v = p["video"]
    w, h = square(v)
    clean = f"scale={w}:{h}:flags=lanczos,setsar=1"
    if o.film:
        r = "24000/1001" if abs(fps(v) - 29.97) < 0.02 else f"{fps(v) * 0.8:.6f}"
        return filtered(o, f"[0:v]fieldmatch,yadif=deint=interlaced,decimate,{clean},fps={r}[v]", p)
    return filtered(o, f"[0:v]bwdif=mode=send_frame:deint=all,fps={rate(v)}:start_time=0,{clean}[v]", p)


def odd_ones(F, p):
    """Numbers of single pictures, or two or three in a row, that fit neither before nor after, while those fit each other."""
    import numpy as np
    x = np.stack([im.astype(np.float32) for im in reading(F, flat(p["video"]), 64, 36)])
    d = lambda i, j: float(np.abs(x[i] - x[j]).mean())
    near = [d(i, i + 1) for i in range(len(x) - 1)]
    usual, bad, i = float(np.median(near)) if near else 0, [], 1
    while i < len(x) - 1:
        n = next((n for n in (1, 2, 3) if i + n < len(x) and near[i - 1] > max(4 * usual, 5) and min(near[i - 1], near[i + n - 1]) > 2.2 * d(i - 1, i + n) and min(d(j, i - 1) for j in range(i, i + n)) > max(4 * usual, 5)), 0)
        bad += range(i, i + n)
        i += n + 1 if n else 1
    return bad


@verb("bad-frames", "F [--at 2.0,3.5]", "single broken or flashing pictures replaced by new ones between their neighbours; finds them, or takes the seconds", at={})
def bad_frames(o):
    import cv2, numpy as np
    F = o.files[0]
    p = film(F)
    r = fps(p["video"])
    try:
        bad = sorted({round(float(t) * r) for t in o.at.split(",")}) if o.at else odd_ones(F, p)
    except ValueError:
        raise EngineError("--at 2.0,3.5") from None
    if not bad:
        raise EngineError("no broken picture found: --at names the seconds")
    if len(bad) > max(6, count(p) // 5):
        raise EngineError(f"{len(bad)} odd pictures: that is flicker or an effect, not single faults")
    if bad[-1] >= count(p):
        raise EngineError(f"--at: the clip has {seen(p):.2f} s")
    flow = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)

    def between(a, b, t):
        h, w = a.shape[:2]
        gy, gx = np.mgrid[0:h, 0:w].astype(np.float32)
        ga, gb = (cv2.cvtColor(x, cv2.COLOR_BGR2GRAY) for x in (a, b))
        ab, ba = flow.calc(ga, gb, None), flow.calc(gb, ga, None)
        x = cv2.remap(a, gx - t * ab[..., 0], gy - t * ab[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        y = cv2.remap(b, gx - (1 - t) * ba[..., 0], gy - (1 - t) * ba[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        return cv2.addWeighted(x, 1 - t, y, t, 0)

    def fn(ims):
        last, hole = None, 0
        for k, im in enumerate(ims):
            if k in bad:
                hole += 1
                continue
            for i in range(hole):
                yield between(last, im, (i + 1) / (hole + 1)) if last is not None else im
            hole, last = 0, im
            yield im
        for _ in range(hole):
            yield last
    return {**redraw(o, fn, p), "say": ["replaced at " + ", ".join(f"{k / r:.2f}" for k in bad) + " s"]}


@verb("remove-logo", "F --box x,y,w,h", "a small logo, date or word at a fixed place painted over from its rim; only on material we own", box={"required": True})
def remove_logo(o):
    p = film(o.files[0])
    (w, h), (a, b, c, d) = square(p["video"]), box(o.box)
    x, y = max(1, round(a * w)), max(1, round(b * h))
    W, H = min(round(c * w), w - x - 1), min(round(d * h), h - y - 1)
    if W < 4 or H < 4:
        raise EngineError("the box is too small")
    return {**filtered(o, f"delogo=x={x}:y={y}:w={W}:h={H}", p), "say": ["a large one, or one over details: video inpaint with a mask"] if c * d > 0.03 else []}


@verb("dust", "F", "specks, scratches and dead points that stand in one picture only are taken out; moving things stay")
def dust(o):
    import cv2, numpy as np

    def fn(ims):
        a = b = None
        for c in ims:
            if b is not None:
                yield b if a is None else one(a, b, c)
            a, b = b, c
        if b is not None:
            yield b

    def one(a, b, c):
        x, y, z = (i.astype(np.int16) for i in (a, b, c))
        lo, hi = np.minimum(x, z), np.maximum(x, z)
        out = np.maximum(lo - y, y - hi).max(-1)   # how far outside of both neighbours
        spot = ((out > 18) & (np.abs(x - z).max(-1) < 14)).astype(np.uint8)
        n, lab, st, _ = cv2.connectedComponentsWithStats(cv2.dilate(spot, np.ones((3, 3), np.uint8)), connectivity=8)
        if n < 2:
            return b
        ok = st[:, 4] < spot.size * 0.004   # a large area is a movement or a flash
        ok[0] = False
        m = cv2.GaussianBlur(cv2.dilate(ok[lab].astype(np.uint8), np.ones((3, 3), np.uint8)).astype(np.float32), (3, 3), 0)
        return mix(b, ((x + z) / 2).astype(np.float32), m)
    return redraw(o, fn)


@verb("fringe", "F [--red x,y] [--blue x,y]", "coloured rims at edges put right: moves the red and blue picture by pixels, to the right and down", red={"default": "0,0"}, blue={"default": "0,0"})
def fringe(o):
    a = [re.fullmatch(r"(-?\d+),(-?\d+)", x) for x in (o.red, o.blue)]
    if not all(a) or o.red == o.blue == "0,0" or any(abs(int(i)) > 60 for x in a for i in x.groups()):
        raise EngineError("--red -3,0 --blue 3,0: whole pixels, up to 60")
    return filtered(o, "format=gbrp,rgbashift=rh={}:rv={}:bh={}:bv={}:edge=smear".format(*a[0].groups(), *a[1].groups()))


# ---- letters and shapes on a clip
def letters(t):
    """The text in letters that may stand alone: signs that belong to a letter, joined Indian ones too, stay with it."""
    import unicodedata
    out = []
    for c in t:
        if out and (unicodedata.category(c)[0] == "M" or c in "\u200c\u200d" or out[-1][-1] == "\u200d" or unicodedata.combining(out[-1][-1]) == 9):
            out[-1] += c
        else:
            out.append(c)
    return out


def lettered(w, h, text, a, b, xy="0.5,0.5", size=0.13, color="#ffffff", how="fade", turn=0.0, box=None, line=0.06, line_color="#000000", shadow=0.0, bold=None, over=None):
    """A caption file with one text at any place."""
    try:
        x, y = (float(i) for i in xy.split(","))
    except ValueError:
        raise EngineError("the place is x,y in shares, its middle: 0.5,0.4") from None
    if not (0 <= x <= 1 and 0 <= y <= 1 and 0.01 <= size <= 1.5):
        raise EngineError("place 0 to 1, size 0.01 to 1.5 of the shorter side")
    text = words.clean(text.replace("\\n", "\n"))
    if not text:
        raise EngineError("--text is empty")
    room = 2 * min(max(x, 0.15), 1 - min(x, 0.85)) * w * 0.94
    q, f = words.fit(text, round(size * min(w, h)), room), words.font(text, bold)
    ass = lambda c: words.color("#%02x%02x%02x" % rgb(c))
    m = round((w - room) / 2)
    st = f"Style: x,{f},{q},{ass(color)},{ass(color)},{ass(box if box and turn else line_color)},{ass(box or '#000000')},1,0,0,0,100,100,0,0,{1 if not box else 3 if turn else 4},{q * line if not box else q * 0.22 if turn else 0:.1f},{q * shadow if not box else 0 if turn else q * 0.22:.1f},5,{m},{m},0,1"
    X, Y, ms = round(x * w, 1), round(y * h, 1), (b - a) * 1000
    pos, tilt = f"\\pos({X},{Y})", f"\\frz{-turn:g}" if turn else ""
    dim = f"\\{'3' if box and turn else '4'}a&H{'30' if box else '60'}&"   # kind 4, one box round all lines, always stands upright; kind 3 turns with the words
    fade = min(300, ms / 4)
    ev = lambda s, e, tags, t: f"Dialogue: 0,{words.clock(s)},{words.clock(e)},x,,0,0,0,,{{{tags}{tilt}{dim}}}{t}\n"
    if how == "type":
        g = re.findall(r"\\N|[^\\]+|\\", text)
        g = [i for part in g for i in ([part] if part == r"\N" else letters(part))]
        n = len(g)
        over = min(over or min(0.07 * n, (b - a) * 0.6), b - a)
        body = "".join(ev(a + over * k / n, b if k == n else a + over * (k + 1) / n, pos, "".join(g[:k]) + (r"{\alpha&HFF&}" + "".join(g[k:]) if k < n else "")) for k in range(1, n + 1))   # what comes later is there, unseen: nothing moves
    else:
        tags = {"none": pos, "fade": f"{pos}\\fad({fade:.0f},{fade:.0f})", "pop": f"{pos}\\fscx20\\fscy20\\t(0,130,\\fscx112\\fscy112)\\t(130,220,\\fscx100\\fscy100)\\fad(40,{fade:.0f})",
                "up": f"\\move({X},{Y + q * 0.8:.1f},{X},{Y},0,{min(350, ms / 3):.0f})\\fad({fade:.0f},{fade:.0f})", "slide": f"\\move({-room / 2:.0f},{Y},{X},{Y},0,{min(400, ms / 3):.0f})\\fad(0,{fade:.0f})"}[how]
        body = ev(a, b, tags, text)
    return words.sheet(w, h, []).replace("\n\n[Events]", f"\n{st}\n\n[Events]") + body


@verb("title", "F --text \"WORDS\" [--from s --to s] [--how type|pop|up|slide|fade|none] [--at 0.5,0.5] [--size 0.13] [--turn 0] [--color #fff000|#a,#b] [--box #000000] [--line 0.06] [--line-color #000000] [--shadow 0] [--font F] [--over s]",
      "words on a finished clip at any place: typed, popping or sliding in; turned, with box, outline or shadow", time=True, text={"required": True}, how={"choices": ["type", "pop", "up", "slide", "fade", "none"], "default": "fade"}, at={"default": "0.5,0.5"}, size=NUM(0.13), turn=NUM(0.0),
      color={"default": "#ffffff"}, box={}, line=NUM(0.06), line_color={"default": "#000000"}, shadow=NUM(0.0), font={}, over=NUM())
def title(o):
    p = film(o.files[0])
    (w, h), v = square(p["video"]), p["video"]
    a, b = span(o, p)
    two = o.color.split(",")
    more = {"xy": o.at, "size": o.size, "how": o.how, "turn": o.turn, "bold": o.font, "over": o.over}
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
        s, m = Path(d) / "s.ass", Path(d) / "m.ass"
        s.write_text(lettered(w, h, o.text, a, b, color=two[0], box=o.box, line=o.line, line_color=o.line_color, shadow=o.shadow, **more), "utf-8")
        if len(two) == 1:
            return filtered(o, words.burn(s), p)
        m.write_text(lettered(w, h, o.text, a, b, color="#ffffff", line=0, **more).replace("&H80000000", "&HFF000000"), "utf-8")   # the letters alone, white: where the colours show
        c = ["0x%02x%02x%02x" % rgb(x) for x in two[:2]]
        y, q = float(o.at.split(",")[1]) * h, o.size * min(w, h) * 0.45
        return filtered(o, f"[0:v]{flat(v)},{words.burn(s)},format=gbrp[x];gradients=s={w}x{h}:r={rate(v)}:c0={c[0]}:c1={c[1]}:x0=0:y0={max(y - q, 0):.0f}:x1=0:y1={min(y + q, h - 1):.0f}:speed=0.00001:n=2:d={seen(p):.3f},format=gbrp[g];color=black:s={w}x{h}:r={rate(v)}:d={seen(p):.3f},format=gbrp,{words.burn(m)},format=gbrp[m];[x][g][m]maskedmerge[v]", p, sec=seen(p))


@verb("bubble", "F --text \"WORDS\" --at x,y --tail x,y [--from s --to s] [--size 0.06] [--how round|cloud|shout]", "a speech bubble on a clip: its middle, and the mouth its tail points to", time=True, text={"required": True}, at={"required": True}, tail={"required": True}, size=NUM(0.06), how={"choices": ["round", "cloud", "shout"], "default": "round"})
def bubble(o):
    from PIL import Image, ImageDraw, ImageFont
    p = film(o.files[0])
    (w, h), v = square(p["video"]), p["video"]
    a, b = span(o, p)
    try:
        (x, y), (tx, ty) = ([float(i) for i in s.split(",")] for s in (o.at, o.tail))
    except ValueError:
        raise EngineError("--at and --tail are x,y in shares") from None
    if not all(0 <= i <= 1 for i in (x, y, tx, ty)) or not 0.01 <= o.size <= 0.3:
        raise EngineError("--at and --tail 0 to 1, --size 0.01 to 0.3 of the shorter side")
    q = round(o.size * min(w, h))
    f = ImageFont.truetype("C:/Windows/Fonts/" + ("Nirmala.ttc" if media.language(o.text) else "arialbd.ttf"), q)
    ws, n = o.text.split(), max(1, round(math.sqrt(f.getlength(o.text) / q / 4)))
    best = [o.text]
    for wide in range(max(int(f.getlength(o.text) / n), int(max((f.getlength(i) for i in ws), default=1))), 9999, max(q // 4, 1)):   # lines of like length: a round text for a round bubble
        best = [""]
        for i in ws:
            if best[-1] and f.getlength(f"{best[-1]} {i}") > wide:
                best.append(i)
            else:
                best[-1] = f"{best[-1]} {i}".strip()
        if len(best) <= n:
            break
    tw, th = max(f.getlength(i) for i in best), len(best) * q * 1.3
    rx, ry = tw * 0.62 + q * 0.7, th * 0.66 + q * 0.6
    if 2 * rx > w * 0.96 or 2 * ry > h * 0.9:
        raise EngineError("the bubble is larger than the picture: fewer words or --size")
    cx, cy = min(max(x * w, rx + 4), w - rx - 4), min(max(y * h, ry + 4), h - ry - 4)
    k = 4   # drawn four times as large: smooth edges
    im = Image.new("RGBA", (w * k, h * k), (0, 0, 0, 0))
    d, line = ImageDraw.Draw(im), max(2, q * 0.09)
    ang = math.atan2(ty * h - cy, tx * w - cx)
    root = [(cx + math.cos(ang + s) * rx * 0.72, cy + math.sin(ang + s) * ry * 0.72) for s in (-0.28, 0.28)]
    tip = (tx * w - math.cos(ang) * line, ty * h - math.sin(ang) * line)

    def shape(g, c):
        if o.how == "shout":
            m = 22
            d.polygon([((cx + math.cos(i * math.pi / m) * (rx * (1.18 if i % 2 else 0.98) + g)) * k, (cy + math.sin(i * math.pi / m) * (ry * (1.22 if i % 2 else 0.98) + g)) * k) for i in range(2 * m)], fill=c)
        else:
            d.ellipse([(cx - rx - g) * k, (cy - ry - g) * k, (cx + rx + g) * k, (cy + ry + g) * k], fill=c)
        if o.how == "cloud":
            for i in range(12):
                u = i * math.pi / 6
                e = min(rx, ry) * 0.33 + g
                X, Y = cx + math.cos(u) * rx * 0.9, cy + math.sin(u) * ry * 0.9
                d.ellipse([(X - e) * k, (Y - e) * k, (X + e) * k, (Y + e) * k], fill=c)
            for i, z in ((0.45, 0.3), (0.72, 0.2), (0.93, 0.12)):   # thought, not said: small circles
                X, Y, e = cx + (tip[0] - cx) * i, cy + (tip[1] - cy) * i, q * z * 1.4 + g
                d.ellipse([(X - e) * k, (Y - e) * k, (X + e) * k, (Y + e) * k], fill=c)
        else:
            u = math.hypot(tip[0] - cx, tip[1] - cy) or 1
            far = (tip[0] + (tip[0] - cx) / u * g * 1.5, tip[1] + (tip[1] - cy) / u * g * 1.5)
            side = (-math.sin(ang) * g, math.cos(ang) * g)
            d.polygon([(i * k, j * k) for i, j in ((root[0][0] - side[0], root[0][1] - side[1]), far, (root[1][0] + side[0], root[1][1] + side[1]))], fill=c)
    shape(line, (15, 15, 18, 255)), shape(0, (255, 255, 255, 255))
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
        png, s = Path(t) / "b.png", Path(t) / "t.ass"
        im.resize((w, h), Image.LANCZOS).save(png)
        st = f"Style: x,{words.font(o.text)},{q},&H00120F0F,&H00120F0F,&H00FFFFFF,&H00FFFFFF,1,0,0,0,100,100,0,0,1,0,0,5,0,0,0,1"
        s.write_text(words.sheet(w, h, []).replace("\n\n[Events]", f"\n{st}\n\n[Events]") + f"Dialogue: 0,{words.clock(a)},{words.clock(b)},x,,0,0,0,,{{\\pos({cx:.1f},{cy:.1f})}}" + r"\N".join(words.clean(i) for i in best) + "\n", "utf-8")
        g = f"[0:v]{flat(v)}[x];[1:v]format=rgba[b];[x][b]overlay=format=auto:enable='between(t,{a:.4f},{b - 0.5 / fps(v):.4f})',{words.burn(s)}[v]"
        return filtered(o, g, p, ["-loop", 1, "-framerate", rate(v), "-i", png], sec=seen(p))


@verb("draw", "F --what line|arrow|box|oval|counter --path \"0=x,y;2=x,y\" [--from s --to s] [--color #ffcc00] [--width 0.01] [--count 0,100] [--size 0.15]", "a line or arrow that grows along a path (a route on a map), a box or oval that moves (x,y,w,h), or a number that counts", time=True,
      what={"choices": ["line", "arrow", "box", "oval", "counter"], "required": True}, path={"required": True}, color={"default": "#ffcc00"}, width=NUM(0.01), count={"default": "0,100"}, size=NUM(0.15))
def draw(o):
    import cv2, numpy as np
    from PIL import Image, ImageDraw, ImageFont
    p = film(o.files[0])
    (w, h), r = square(p["video"]), fps(p["video"])
    a, b = span(o, p)
    ps = points(o.path, 4 if o.what in ("box", "oval") else 2, "--path")
    if o.what in ("line", "arrow") and len(ps) < 2:
        raise EngineError("a line needs two points or more")
    c, f32, th = rgb(o.color)[::-1], np.float32, max(1, round(o.width * min(w, h)))
    if o.what == "counter":
        try:
            n0, n1 = (float(x) for x in o.count.split(","))
        except ValueError:
            raise EngineError("--count from,to: 0,100") from None
        whole, font = all(x == int(x) for x in (n0, n1)), ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", max(8, round(o.size * min(w, h))))
    P = lambda x: (round(x[0] * w * 16), round(x[1] * h * 16))

    def fn(im, k, t):
        if t < a - 1e-6 or t >= b - 1e-6 and b < p["seconds"] - 1e-3:
            return im
        x = at(ps, t)
        if o.what == "counter":   # one place, from the first number to the last between the first and last second of the path
            u = min(max((t - ps[0][0]) / (ps[-1][0] - ps[0][0]), 0), 1) if len(ps) > 1 else min((t - a) / max(b - a - 1 / r, 0.01), 1)
            s = n0 + (n1 - n0) * u
            z = Image.fromarray(im[..., ::-1])
            ImageDraw.Draw(z).text((x[0] * w, x[1] * h), f"{round(s):,}" if whole else f"{s:.1f}", font=font, fill=c[::-1], anchor="mm", stroke_width=max(1, font.size // 18), stroke_fill=(0, 0, 0))
            return np.asarray(z)[..., ::-1]
        m = np.zeros((h, w), np.uint8)
        if o.what in ("box", "oval"):
            if o.what == "box":
                cv2.rectangle(m, P(x), P((x[0] + x[2], x[1] + x[3])), 255, th, cv2.LINE_AA, 4)
            else:
                cv2.ellipse(m, P((x[0] + x[2] / 2, x[1] + x[3] / 2)), (round(x[2] * w * 8), round(x[3] * h * 8)), 0, 0, 360, 255, th, cv2.LINE_AA, 4)
        else:
            q = [y for s, y in ps if s < t] + [x]
            if len(q) > 1:
                d = np.subtract(q[-1], next((y for y in q[-2::-1] if y != q[-1]), q[-1])) * (w, h)
                l = math.hypot(*d)
                back = d / l * th * 3 if l and o.what == "arrow" else np.zeros(2)
                end = (q[-1][0] - back[0] / w, q[-1][1] - back[1] / h) if l > th * 3.2 else q[-1]
                cv2.polylines(m, [np.int32([P(y) for y in [*q[:-1], end]])], False, 255, th, cv2.LINE_AA, 4)
                if o.what == "arrow" and l > 1:
                    u = d / l * th * 4
                    e = f32(q[-1]) * f32((w, h))
                    cv2.fillPoly(m, [np.int32([(e) * 16, (e - u + (-u[1] * 0.55, u[0] * 0.55)) * 16, (e - u + (u[1] * 0.55, -u[0] * 0.55)) * 16])], 255, cv2.LINE_AA, 4)
        dark = cv2.GaussianBlur(m, (0, 0), max(1.0, th * 0.4)).astype(f32) / 255 * 0.45   # a soft shade: seen on light and dark ground
        return mix(mix(im, np.zeros_like(im), dark), np.full_like(im, c), m.astype(f32) / 255)
    return redraw(o, fn, p)


# ---- subtitles: heard, moved, checked, in the file
def lines(f):
    """[(from, to, text)] of an .srt, .vtt or .ass file."""
    f = Path(f)
    if not f.is_file():
        raise EngineError(f"no subtitles {f}")
    t = f.read_text("utf-8-sig", errors="replace")
    if f.suffix.lower() in (".ass", ".ssa"):
        t = subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-i", str(f), "-f", "srt", "-"], capture_output=True).stdout.decode("utf-8", "replace")
    sec = lambda x: sum(float(i) * k for i, k in zip(reversed(x.replace(",", ".").split(":")), (1, 60, 3600)))
    out = [(sec(a), sec(b), "\n".join(i.strip() for i in re.sub(r"<[^>]*>|\{[^}]*\}", "", x).split("\n") if i.strip())) for a, b, x in re.findall(r"([\d:,.]+) --> ([\d:,.]+)[^\n]*\n?(.*?)(?=\n\s*\n|\Z)", t.replace("\r\n", "\n"), re.S)]
    if not out:
        raise EngineError(f"no subtitles in {f}")
    return out


def write_lines(out, rs):
    import film as F
    F.srt(out, rs)
    return {"files": [out]}


def listened(o):
    """The words with their times: from the file in --words, else heard by Whisper (GPU)."""
    if getattr(o, "words", None):
        try:
            d = json.loads(Path(o.words).read_text("utf-8"))
        except (OSError, ValueError):
            raise EngineError(f"--words {o.words}: a .json with [[from, to, \"word\"], ...]") from None
        return d["words"] if isinstance(d, dict) else d
    heard(o.files[0])
    ws = media.hear(o.files[0], getattr(o, "language", None), probe(o.files[0])["seconds"] > 60)["words"]
    if not ws:
        raise EngineError("nobody speaks, or nothing was understood")
    return ws


def sentences(ws):
    """The words in parts: a new one after a full stop or a pause."""
    out = []
    for w in ws:
        if not out or w[0] - out[-1][-1][1] > 0.7 or re.search(r"[.!?\u0964\u3002]$", out[-1][-1][2]):
            out.append([])
        out[-1].append(w)
    return out


HEARING = {"language": {}, "words": {}}


@verb("transcribe", "F [--language en] [--words F.json]", "the speech of any clip as subtitles, .srt, in reading pieces (GPU for a short time)", **HEARING)
def transcribe(o):
    import film as F
    ws, sec = listened(o), probe(o.files[0])["seconds"]
    rs = F.rows([(s[0][0], s[-1][1], " ".join(x[2] for x in s), s) for s in sentences(ws)], sec)
    rs = [(a, min(b, rs[i + 1][0] - 2 / 24) if i + 1 < len(rs) and rs[i + 1][0] - 2 / 24 > a + 0.3 else b, t) for i, (a, b, t) in enumerate(rs)]   # two pictures free between two lines: the eye sees that they change
    return {**write_lines(Path(f"{o.out}.srt"), rs), "say": [f"{len(rs)} lines; read them against the sound, names above all"]}


@verb("captions-heard", "F [--style pop|one|sing|plain] [--language en] [--words F.json] [--color #ffd400] [--up 0.1]", "captions word by word on any finished clip, from its own speech (GPU for a short time)", style={"choices": list(words.STYLES), "default": "pop"}, color={"default": "#ffd400"}, up=NUM(), **HEARING)
def captions_heard(o):
    p = film(o.files[0])
    ws, (w, h) = listened(o), square(p["video"])
    said = [(s[0][0], s[-1][1], " ".join(x[2] for x in s), s) for s in sentences(ws)]
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
        s = Path(d) / "c.ass"
        s.write_text(words.sheet(w, h, said, captions=o.style, up=o.up, hue=o.color), "utf-8")
        return filtered(o, words.burn(s), p)


@verb("subs", "F --srt en=A.srt [--srt hi=B.srt]", "subtitles inside the file that a player can switch on, several languages; the picture is not touched", srt={"action": "append", "required": True})
def subs(o):
    p = film(o.files[0])
    more = [x.partition("=")[::2] for x in o.srt]
    if bad := [x for x in more if not re.fullmatch(r"[a-z]{2,3}", x[0]) or not Path(x[1]).is_file()]:
        raise EngineError(f"--srt is written en=file.srt, not {'='.join(bad[0])}")
    suffix, copied = case(p)
    out = Path(f"{o.out}{suffix}")
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
        ins, say = [], []
        for i, (l, f) in enumerate(more):
            rs = lines(f)   # read here, so a wrong file is refused, and any kind of it is taken
            if rs[-1][1] > p["seconds"] + 0.5:
                say.append(f"{l}: the last line ends at {rs[-1][1]:.1f} s, the clip at {p['seconds']:.1f}")
            write_lines(Path(d) / f"{i}.srt", rs)
            ins += ["-i", Path(d) / f"{i}.srt"]
        ff("-i", o.files[0], *ins, "-map", "0:v:0", "-map", "0:a?", *(x for i in range(len(more)) for x in ("-map", f"{i + 1}:0")), *copied, "-c:a", "copy", "-c:s", "mov_text" if suffix != ".mkv" else "srt", *(x for i, (l, _) in enumerate(more) for x in (f"-metadata:s:s:{i}", f"language={LANG.get(l, l)}")), out)
    return {"files": [out], "say": say}


@verb("subs-out", "F", "every subtitle track inside a file as its own .srt")
def subs_out(o):
    film(o.files[0])
    d = media.ask(o.files[0], "-select_streams", "s", "-show_entries", "stream=index,codec_name:stream_tags=language") or {}
    ss = [s for s in d.get("streams", []) if s["codec_name"] in ("mov_text", "subrip", "ass", "ssa", "webvtt", "text")]
    if not ss:
        raise EngineError("no subtitle text in this file" + (": its subtitles are pictures" if d.get("streams") else ""))
    out = []
    for i, s in enumerate(ss):
        out.append(Path(f"{o.out}-{i + 1}-{(s.get('tags') or {}).get('language', 'und')}.srt"))
        ff("-i", o.files[0], "-map", f"0:{s['index']}", "-c:s", "srt", out[-1])
        write_lines(out[-1], lines(out[-1]))
    return {"files": out}


@verb("subs-shift", "X.srt [--by s] [--rate 24:25]", "moves subtitles by seconds, or stretches them from one frame rate to another", by=NUM(0.0), rate={})
def subs_shift(o):
    m = re.fullmatch(r"([\d.]+):([\d.]+)", o.rate or "1:1")
    if not m or not float(m[1]) * float(m[2]) or not o.by and not o.rate:
        raise EngineError("--by 0.5, or --rate 24:25 (made for 24, played at 25)")
    k = float(m[1]) / float(m[2])
    rs = [(a * k + o.by, b * k + o.by, t) for a, b, t in lines(o.files[0])]
    keep = [(max(a, 0), b, t) for a, b, t in rs if b > 0.05]
    return {**write_lines(Path(f"{o.out}.srt"), keep), "say": [f"{len(rs) - len(keep)} lines fell before the start and are gone"] if len(keep) < len(rs) else []}


@verb("subs-convert", "X.srt|.vtt|.ass --to vtt|srt|ass|ttml", "subtitles as another kind of file", to={"choices": ["vtt", "srt", "ass", "ttml"], "required": True})
def subs_convert(o):
    from html import escape
    rs, out = lines(o.files[0]), Path(f"{o.out}.{o.to}")
    if o.to == "srt":
        return write_lines(out, rs)
    import film as F
    ms = lambda t: F.stamp(t).replace(",", ".")
    if o.to == "vtt":
        out.write_text("WEBVTT\n\n" + "\n".join(f"{ms(a)} --> {ms(b)}\n{escape(t, False)}\n" for a, b, t in rs), "utf-8")
    elif o.to == "ttml":
        out.write_text(f'<?xml version="1.0" encoding="utf-8"?>\n<tt xmlns="http://www.w3.org/ns/ttml" xml:lang="{media.language(rs[0][2]) or "en"}">\n<body><div>\n' + "\n".join(f'<p begin="{ms(a)}" end="{ms(b)}">{escape(t).replace(chr(10), "<br/>")}</p>' for a, b, t in rs) + "\n</div></body>\n</tt>\n", "utf-8")
    else:
        out.write_text(words.sheet(1280, 720, rs), "utf-8")
    return {"files": [out]}


@verb("subs-check", "X.srt [--film F]", "subtitles against the rules of the trade: length, speed, gaps, lines; --film: also lines over a cut or after the end", film={})
def subs_check(o):
    rs, out = lines(o.files[0]), []
    for i, (a, b, t) in enumerate(rs, 1):
        say = lambda x: out.append(f"FAULT line {i} at {a:.2f} s: {x}")
        ls, n, sec = t.split("\n"), len(letters(t.replace("\n", ""))), b - a
        many = len(words.CJK.findall(t)) > 0.3 * max(n, 1)
        if not t.strip():
            say("empty")
        if sec < 0.83:
            say(f"only {sec:.2f} s, at least 0.83")
        if sec > 7.01:
            say(f"{sec:.1f} s long, at most 7")
        if len(ls) > 2:
            say(f"{len(ls)} lines, at most 2")
        if (wide := max(len(letters(x)) for x in ls)) > (16 if many else words.LINE):
            say(f"{wide} letters in one line, at most {16 if many else words.LINE}")
        if sec > 0 and n / sec > (9 if many else 20):
            say(f"{n / sec:.0f} letters a second, at most {9 if many else 20}")
        if i < len(rs):
            gap = rs[i][0] - b
            if gap < -0.001:
                say(f"goes on {-gap:.2f} s under the next one")
            elif 0.001 < gap < 1.95 / 24:
                say(f"{gap:.3f} s to the next one: none at all or two pictures, 0.083")
    if o.film:
        p, cuts = film(o.film), scenes(o.film)
        out += [f"FAULT line {i} at {a:.2f} s: ends at {b:.2f}, the film at {p['seconds']:.2f}" for i, (a, b, _) in enumerate(rs, 1) if b > p["seconds"] + 0.05]
        out += [f"NOTE line {i}: stands {b - c:.2f} s over the cut at {c:.2f}: end it there" for i, (a, b, _) in enumerate(rs, 1) for c in cuts if a < c < b and b - c < 0.5]
    return verdict(out, f"{len(rs)} lines, no fault")


def verdict(out, fine):
    """What a check gives back: its lines, and 1 as exit code when there is a fault."""
    bad = any(x.startswith("FAULT") for x in out)
    return {"files": [], "say": out or ["OK: " + fine], "exit": int(bad)}


@verb("subs-notes", "X.srt [--note \"2.0-3.0=[door slams]\"] [--who 1=ANNA]", "subtitles for the deaf: sounds as their own lines, the speaker's name before a line", note={"action": "append", "default": []}, who={"action": "append", "default": []})
def subs_notes(o):
    rs = lines(o.files[0])
    if not o.note and not o.who:
        raise EngineError("--note or --who")
    for x in o.who:
        i, _, n = x.partition("=")
        if not i.isdigit() or not 1 <= int(i) <= len(rs) or not n:
            raise EngineError(f"--who is written 1=ANNA, the number of the line (1 to {len(rs)}), not {x}")
        a, b, t = rs[int(i) - 1]
        rs[int(i) - 1] = (a, b, words.two(f"{n.upper()}: {t}".replace("\n", " ")) or f"{n.upper()}: {t}")
    say = []
    for x in o.note:
        m = re.fullmatch(r"([\d.]+)-([\d.]+)=(.+)", x)
        if not m or float(m[1]) >= float(m[2]):
            raise EngineError(f"--note is written 2.0-3.0=[door slams], not {x}")
        a, b, t = float(m[1]), float(m[2]), f"[{m[3].strip('[] ')}]"
        hit = next((k for k, r in enumerate(rs) if r[0] < b and r[1] > a), None)
        if hit is None:
            rs.append((a, b, t))
        elif rs[hit][2].count("\n") < 1:   # somebody speaks then: both in one picture
            rs[hit] = (min(a, rs[hit][0]) if not any(r[1] > a and r[0] < rs[hit][0] for r in rs) else rs[hit][0], rs[hit][1], f"{t}\n{rs[hit][2]}")
        else:
            say.append(f"no room for {t} beside line {hit + 1}: another second")
    return {**write_lines(Path(f"{o.out}.srt"), sorted(rs)), "say": say}


@verb("subs-two", "F --srt A.srt --second B.srt", "two languages at once burned in: the first large, the second smaller above it", srt={"required": True}, second={"required": True})
def subs_two(o):
    p = film(o.files[0])
    w, h = square(p["video"])
    a, b = lines(o.srt), lines(o.second)
    base = 0.35 if h > w else 0.1
    flat_ = lambda rs: [(x, y, t.replace("\n", " "), None) for x, y, t in rs]
    size = (0.08 if h > w else 0.069) * min(w, h)
    room = w * (1 - sum(words.safe(w, h)[:2]))
    up = base + max(words.high(words.clean(t.replace("\n", " ")), size, room) for _, _, t in a) / h + 0.012   # above the tallest line of the first
    if up + max(words.high(words.clean(t.replace("\n", " ")), size * 0.75, room) for _, _, t in b) / h > 0.9:
        raise EngineError("the lines are too long for two languages at once: shorter ones")
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
        s = [Path(d) / "a.ass", Path(d) / "b.ass"]
        s[0].write_text(words.sheet(w, h, flat_(a), up=base), "utf-8")
        s[1].write_text(words.sheet(w, h, flat_(b), up=up, scale=0.75).replace("&H00FFFFFF,&H00FFFFFF", "&H0080E8FF,&H0080E8FF"), "utf-8")
        return filtered(o, f"{words.burn(s[0])},{words.burn(s[1])}", p)


FILLERS = {"en": "um uh uhm erm er hmm mhm", "de": "äh ähm hm öh", "hi": "अ उम हम्म अं", "fr": "euh heu hum", "es": "eh em este"}


@verb("cut-words", "F [--drop \"the red one,um\"] [--fillers] [--retakes] [--language en] [--words F.json]", "cuts words out of a clip: named ones, fillers, or all but the last try of a sentence (GPU for a short time)", drop={}, fillers=ON, retakes=ON, **HEARING)
def cut_words(o):
    import look
    F = o.files[0]
    p, ws = heard(F), listened(o)
    if not (o.drop or o.fillers or o.retakes):
        raise EngineError("--drop \"words,other words\", --fillers or --retakes")
    norm = ["".join(look.words(w[2])) for w in ws]
    gone, r = set(), fps(p["video"])
    for part in (o.drop or "").split(","):
        q = ["".join(look.words(x)) for x in part.split()]
        hits = [k for k in range(len(norm) - len(q) + 1) if q and norm[k:k + len(q)] == q]
        if q and not hits:
            raise EngineError(f"'{part.strip()}' is not said; heard: {' '.join(w[2] for w in ws)[:300]}")
        gone |= {k + i for k in hits for i in range(len(q))}
    if o.fillers:
        f = set(FILLERS.get(o.language or media.language(" ".join(norm)) or "en", FILLERS["en"]).split())
        gone |= {k for k, x in enumerate(norm) if x in f}
        left = [k for k in range(len(norm)) if k not in gone]
        gone |= {a for a, b in zip(left, left[1:]) if norm[a] and norm[a] == norm[b] and ws[b][0] - ws[a][1] < 0.5}   # said twice in a row: the second stays
    if o.retakes:
        k, ss = 0, []
        for s in sentences(ws):
            ss.append((k, k + len(s), " ".join(norm[k:k + len(s)])))
            k += len(s)
        for i, (a, b, t) in enumerate(ss):
            if len(t.split()) > 2 and any(difflib.SequenceMatcher(None, t, u[:len(t) + x]).ratio() > 0.75 for _, _, u in ss[i + 1:i + 3] for x in (0, 8)):
                gone |= set(range(a, b))
    if not gone or len(gone) == len(ws):
        raise EngineError("nothing to cut" if not gone else "nothing would be left")
    keep, t = [], 0.0
    for k in sorted(gone):
        a = ws[k][0] - min(0.04, max(ws[k][0] - ws[k - 1][1], 0) / 2) if k else ws[k][0]
        b = ws[k + 1][0] - min(0.05, max(ws[k + 1][0] - ws[k][1], 0) / 2) if k + 1 < len(ws) else ws[k][1]   # the pause after it goes too
        a, b = round(a * r) / r, round(b * r) / r
        if a - t > 1.5 / r:
            keep.append((t, a))
        t = max(t, b)
    if p["seconds"] - t > 1.5 / r:
        keep.append((t, seen(p)))
    out = Path(f"{o.out}.mp4")
    pieces(F, keep, out, p)
    return {"files": [out], "say": ["cut: " + " ".join(ws[k][2] for k in sorted(gone)), f"{p['seconds']:.1f} s -> {sum(b - a for a, b in keep):.1f} s; each cut is a jump in the picture: video change --how flow, or a cutaway"]}


# ---- delivery: for a place, a size, a program
PLACES = {"youtube": {"long": 3840, "lufs": -14, "crf": 16}, "reel": {"long": 1920, "rate": 60, "lufs": -14, "crf": 17}, "web": {"long": 1920, "lufs": -16, "crf": 20}, "whatsapp": {"long": 1280, "rate": 30, "lufs": -16, "mb": 15.5}}


def as709(v):
    """True colours of the web. Unmarked: a player takes a high clip for BT.709 and a low one for BT.601, so do we."""
    m = v.get("color_space")
    old = "bt709" if m == "bt709" or m in (None, "unknown", "", "reserved") and square(v)[1] >= 720 else "bt2020" if str(m).startswith("bt2020") else "bt601"
    return f"scale=in_color_matrix={old}:out_color_matrix=bt709:in_range={'pc' if v.get('color_range') == 'pc' else 'tv'}:out_range=tv:flags=lanczos+accurate_rnd+full_chroma_int,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv"


def web(F, out, p, long=None, top=None, crf=20, kbps=None, lufs=None, high=None):
    """H.264 High as every player likes it: 4:2:0, BT.709, a key picture every half second to two, the index in front."""
    v = p["video"]
    if hdr(v):
        raise EngineError("an HDR clip: first media.py video hdr F --to sdr")
    (w, h), r = square(v), rate(v)
    r = str(top) if top and fps(v) > top + 0.01 else r
    k = min(1.0, (long or 1e9) / max(w, h), (high or 1e9) / min(w, h))
    W, H = round(w * k / 2) * 2, round(h * k / 2) * 2
    vf = f"{flat(v, r)},{as709(v).replace('scale=', f'scale={W}:{H}:')},format=yuv420p"
    g = max(12, round(eval_rate(r) / 2 if long != 1280 else eval_rate(r) * 2))
    enc = ["-c:v", "libx264", "-profile:v", "high", "-preset", "slow", "-pix_fmt", "yuv420p", "-g", g, "-bf", 2, "-flags", "+cgop", *TAGS, "-map_metadata", -1]
    af = []
    if p["audio"]:
        a = media.levels(F)
        gain = lufs - a["lufs"] if lufs is not None and a["lufs"] > -69 else 0
        af = ["-map", "0:a:0", "-af", f"volume={gain:.2f}dB" + ("," + LIMIT if a["peak"] + gain > -1 else "") + ",aresample=48000", "-ac", 2, "-c:a", "aac", "-ar", 48000]
    if not kbps:
        ff("-i", F, "-map", "0:v:0", "-vf", vf, *enc, "-crf", crf, *af, *(["-b:a", "320k"] if af else []), "-movflags", "+faststart", out)
        return
    sound = min(192, max(48, round(kbps * 0.12))) if af else 0
    pic = max(kbps - sound, 30)
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
        rate_ = ["-b:v", f"{pic:.0f}k", "-maxrate", f"{pic * 1.8:.0f}k", "-bufsize", f"{pic * 3:.0f}k"]
        log = ["-passlogfile", Path(d) / "log"]
        ff("-i", F, "-map", "0:v:0", "-vf", vf, *enc, *rate_, "-pass", 1, *log, "-an", "-f", "null", "-")
        ff("-i", F, "-map", "0:v:0", "-vf", vf, *enc, *rate_, "-pass", 2, *log, *af, *(["-b:a", f"{sound}k"] if af else []), "-movflags", "+faststart", out)


def under(F, out, p, mb, long=None, top=None, lufs=None):
    """A file under so many million bytes, as near as it goes."""
    kbps = mb * 8000 * 0.975 / p["seconds"]
    if kbps < 90:
        raise EngineError(f"{p['seconds']:.0f} s do not fit into {mb:g} MB: at least {p['seconds'] * 90 / 7800:.1f} MB, or cut it")
    w, h = square(p["video"])
    r = min(fps(p["video"]), top or 1e9)
    lines_ = max(360, int(math.sqrt(kbps * 0.88 * 1000 / r / 0.045 / (max(w, h) / min(w, h)))))   # 0.045 bits for each point: below it a smaller picture looks better
    for _ in range(4):
        web(F, out, p, long, top, kbps=kbps, lufs=lufs, high=lines_)
        got = out.stat().st_size / 1e6
        if got <= mb and (got > mb * 0.9 or kbps * p["seconds"] / 8000 > mb * 3):
            break
        kbps *= min(mb * 0.965 / got, 1.8)
    if got > mb:
        raise EngineError(f"it stays at {got:.2f} MB: fewer seconds")
    q = probe(out)["video"]
    return [f"{got:.2f} MB, {q['width']}x{q['height']}"]


@verb("export", "F --for youtube|reel|whatsapp|web|edit|archive|small [--codec hevc|av1|vp9]", "a clip as the place wants it: size, colours, loudness; edit: ProRes; archive: no loss; small: H.265 or AV1",
      codec={"choices": ["hevc", "av1", "vp9"], "default": "hevc"}, **{"for": {"dest": "place", "choices": [*PLACES, "edit", "archive", "small"], "required": True}})
def export(o):
    F, say = o.files[0], []
    p = film(F)
    v = p["video"]
    out = Path(f"{o.out}.mp4")
    if o.place in PLACES:
        q = PLACES[o.place]
        w, h = square(v)
        if o.place == "reel" and h <= w:
            say.append("a reel is upright, 9:16: video crop-follow or film.py shape")
        if q.get("mb"):
            say += under(F, out, p, q["mb"], q["long"], q["rate"], q["lufs"])
        else:
            web(F, out, p, q["long"], q.get("rate"), q["crf"], lufs=q["lufs"])
    elif o.place == "edit":
        out = Path(f"{o.out}.mov")
        ten = "bt2020" in str(v.get("color_space"))
        ff("-i", F, "-map", "0:v:0", "-map", "0:a?", "-vf", flat(v) + ("" if ten else "," + as709(v)) + ",format=yuv422p10le", "-c:v", "prores_ks", "-profile:v", "hq", "-vendor", "apl0", *([] if ten else TAGS), "-c:a", "pcm_s24le", "-ar", 48000, out)
    elif o.place == "archive":
        out = Path(f"{o.out}.mkv")
        ff("-i", F, "-map", "0:v:0", "-map", "0:a?", "-c:v", "ffv1", "-level", 3, "-g", 1, "-slices", 16, "-slicecrc", 1, "-c:a", "flac", out)
    else:
        c = {"hevc": ["-c:v", "libx265", "-crf", 24, "-preset", "medium", "-tag:v", "hvc1", "-x265-params", "log-level=error"], "av1": ["-c:v", "libsvtav1", "-crf", 32, "-preset", 6, "-svtav1-params", "tune=0"], "vp9": ["-c:v", "libvpx-vp9", "-crf", 31, "-b:v", 0, "-row-mt", 1, "-cpu-used", 2]}[o.codec]
        ff("-i", F, "-map", "0:v:0", "-map", "0:a:0?", "-vf", f"{flat(v)},{as709(v)},format=yuv420p" + ("10le" if o.codec != "vp9" else ""), *c, *TAGS, "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", out)
        say.append(f"{out.stat().st_size / max(Path(F).stat().st_size, 1):.0%} of the source")
    return {"files": [out], "say": say}


@verb("fit-size", "F --mb 16", "a clip under so many megabytes, as good as that allows; a smaller picture only when it must, never under 360 lines", mb={"type": float, "required": True})
def fit_size(o):
    p, out = film(o.files[0]), Path(f"{o.out}.mp4")
    if not 0.05 <= o.mb <= 100000:
        raise EngineError("--mb 0.05 or more")
    return {"files": [out], "say": under(o.files[0], out, p, o.mb)}


@verb("gif", "F [--width 480] [--rate 12] [--mb 8] [--webp] [--from s --to s]", "an animated picture that plays for ever, under a size; --webp: smaller, more colours", time=True, width=INT(480), rate=NUM(12.0), mb=NUM(8.0), webp=ON)
def gif(o):
    F = o.files[0]
    p = film(F)
    a, b = span(o, p)
    if b - a > 60 or not 1 <= o.rate <= 30 or not 32 <= o.width <= 1920:
        raise EngineError("60 seconds at most (--from --to), --rate 1 to 30, --width 32 to 1920")
    w, r, out = min(o.width, square(p["video"])[0]), o.rate, Path(f"{o.out}.{'webp' if o.webp else 'gif'}")
    for _ in range(8):
        base = f"[0:v]{flat(p['video'], r)},scale={w}:-2:flags=lanczos+accurate_rnd"
        cut = ["-ss", a, "-t", f"{b - a:.4f}", "-i", F]
        if o.webp:
            ff(*cut, "-filter_complex", base + ",format=yuv420p[v]", "-map", "[v]", "-c:v", "libwebp_anim", "-loop", 0, "-q:v", 75, "-compression_level", 5, out)
        else:
            ff(*cut, "-filter_complex", base + ",split[x][y];[x]palettegen=stats_mode=diff[p];[y][p]paletteuse=dither=sierra2_4a:diff_mode=rectangle[v]", "-map", "[v]", "-loop", 0, out)
        mb = out.stat().st_size / 1e6
        if mb <= o.mb:
            break
        w, r = max(int(w * max(math.sqrt(o.mb / mb) * 0.95, 0.5)) // 2 * 2, 120), max(r * 0.9, 8)
    if mb > o.mb:
        raise EngineError(f"it stays at {mb:.1f} MB: a shorter part, or --webp")
    return {"files": [out], "say": [f"{mb:.2f} MB, {w} wide, {r:.3g} pictures a second"]}


@verb("container", "F --to mp4|mov|mkv [--repair]", "another container without a new encode; --repair: rebuilds a file that does not open or seek", to={"choices": ["mp4", "mov", "mkv"], "required": True}, repair=ON)
def container(o):
    F, out = o.files[0], Path(f"{o.out}.{o.to}")
    p = film(F)
    fits = p["video"]["codec_name"] in ("h264", "hevc", "av1", "mpeg4", "vp9") + (("prores", "dnxhd", "mjpeg") if o.to == "mov" else ()) and (not p["audio"] or p["audio"]["codec_name"] in ("aac", "mp3", "ac3", "eac3", "alac", "flac", "opus") + (("pcm_s16le", "pcm_s24le") if o.to == "mov" else ()))
    if o.to != "mkv" and not fits:
        raise EngineError(f"{p['video']['codec_name']} with {p['audio']['codec_name'] if p['audio'] else 'no sound'} does not fit into {o.to}: mkv, or video export")
    ff(*(["-fflags", "+genpts+discardcorrupt", "-err_detect", "ignore_err"] if o.repair else []), "-i", F, "-map", "0:v:0", "-map", "0:a?", *(["-map", "0:s?", "-c:s", "srt" if o.to == "mkv" else "mov_text"] if not o.repair else []), "-c:v", "copy", "-c:a", "copy", *(["-movflags", "+faststart"] if o.to != "mkv" else []), *(["-tag:v", "hvc1"] if p["video"]["codec_name"] == "hevc" and o.to != "mkv" else []), out)
    q = probe(out)
    return {"files": [out], "say": [f"{q['seconds']:.2f} s" + (f", the old file said {p['seconds']:.2f}" if abs(q["seconds"] - p["seconds"]) > 0.05 else "")]}


@verb("tags", "F [--title T] [--maker M] [--year Y] [--note N] [--cover PICTURE] | --none", "title, maker, year, cover picture written into a file, or every tag taken out (--none); picture and sound untouched", title={}, maker={}, year={}, note={}, cover={}, none=ON)
def tags(o):
    F = o.files[0]
    p = film(F)
    suffix, copied = case(p)
    out, new = Path(f"{o.out}{suffix}"), {"title": o.title, "artist": o.maker, "date": o.year, "comment": o.note}
    if o.none == bool(any(new.values()) or o.cover) or o.cover and not Path(o.cover).is_file():
        raise EngineError("--title, --maker, --year, --note, --cover PICTURE, or --none alone")
    streams = ["-map", "0:v:0", "-map", "0:a?"]
    if o.none:
        ff("-i", F, *streams, "-map_metadata", -1, "-map_chapters", -1, "-c", "copy", *copied, "-fflags", "+bitexact", "-flags:v", "+bitexact", "-flags:a", "+bitexact", out)
        left = [x for x in re.findall(r'"([^"]+)": "([^"]*)"', media.told(out)) if x[0] not in ("language", "handler_name", "major_brand", "minor_version", "compatible_brands", "vendor_id", "DURATION")]
        return {"files": [out], "say": [f"still in it: {k} = {x}" for k, x in left]}
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
        art_ = []
        if o.cover:
            if suffix != ".mp4":
                raise EngineError("a cover needs an MP4 file: video container --to mp4")
            turned(o.cover, "RGB").save(Path(d) / "c.jpg", quality=92)
            art_ = ["-i", Path(d) / "c.jpg"]
        ff("-i", F, *art_, *streams, *(["-map", "1:v:0"] if art_ else []), "-c", "copy", *copied, *(["-c:v:1", "copy", "-disposition:v:1", "attached_pic"] if art_ else []), *(x for k, y in new.items() if y for x in ("-metadata", f"{k}={y}")), out)
    return {"files": [out]}


def clock(t):
    t = int(t)
    return f"{t // 3600}:{t // 60 % 60:02d}:{t % 60:02d}" if t >= 3600 else f"{t // 60:02d}:{t % 60:02d}"


@verb("chapters", "F --at 0=Intro --at 12.5=The lamp", "chapters inside the file, and as .txt for the page under the film", at={"action": "append", "required": True})
def chapters(o):
    p = film(o.files[0])
    try:
        cs = [(float(a), n.strip()) for a, _, n in (x.partition("=") for x in o.at)]
    except ValueError:
        raise EngineError("--at is written 12.5=Name") from None
    if any(not n for _, n in cs) or any(b[0] <= a[0] for a, b in zip(cs, cs[1:])) or cs[0][0] != 0 or cs[-1][0] >= p["seconds"]:
        raise EngineError(f"each with a name, rising, the first at 0, all inside {p['seconds']:.1f} s")
    suffix, copied = case(p)
    out, txt = Path(f"{o.out}{suffix}"), Path(f"{o.out}.txt")
    esc = lambda s: re.sub(r"([=;#\\\n])", r"\\\1", s)
    ends = [t for t, _ in cs[1:]] + [p["seconds"]]
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
        m = Path(d) / "m.txt"
        m.write_text(";FFMETADATA1\n" + "".join(f"[CHAPTER]\nTIMEBASE=1/1000\nSTART={round(a * 1000)}\nEND={round(b * 1000)}\ntitle={esc(n)}\n" for (a, n), b in zip(cs, ends)), "utf-8")
        ff("-i", o.files[0], "-i", m, "-map", "0:v:0", "-map", "0:a?", "-map_metadata", 0, "-map_chapters", 1, "-c", "copy", *copied, out)
    txt.write_text("".join(f"{clock(a)} {n}\n" for a, n in cs), "utf-8")
    short = [n for (a, n), b in zip(cs, ends) if b - a < 10]
    return {"files": [out, txt], "say": (["YouTube shows chapters only from three on"] if len(cs) < 3 else []) + ([f"YouTube wants 10 s for each: {', '.join(short)}"] if short else [])}


@verb("pictures", "F [--every 1] [--from s --to s] [--type png|jpg]", "the pictures of a clip as numbered files", time=True, every=INT(1), type={"choices": ["png", "jpg"], "default": "png"})
def pictures(o):
    p = film(o.files[0])
    a, b = span(o, p)
    r = fps(p["video"])
    n = math.ceil(round((b - a) * r) / max(o.every, 1))
    if not 1 <= o.every <= 10000 or n > 20000:
        raise EngineError(f"{n} pictures: --every N, or a part with --from --to" if n > 20000 else "--every 1 or more")
    there = lambda: {f: f.stat().st_mtime_ns for f in Path(o.out).parent.glob(re.sub(r"([\[\]*?])", r"[\1]", Path(o.out).name) + f"-?????.{o.type}")}
    old = there()
    ff("-i", o.files[0], "-map", "0:v:0", "-vf", f"{flat(p['video'])},trim=start_frame={round(a * r)}:end_frame={round(b * r)},select='not(mod(n,{o.every}))'", "-fps_mode", "passthrough", *(["-q:v", 2] if o.type == "jpg" else []), f"{str(o.out).replace('%', '%%')}-%05d.{o.type}")
    now = there()
    out = sorted(f for f, at_ in now.items() if old.get(f) != at_)
    late = len(now) - len(out)
    return {"files": out[:1] + out[-1:] * (len(out) > 1), "say": [f"{len(out)} pictures"] + ([f"{late} more with this name are of an earlier run: another --out keeps them apart"] if late else [])}


@verb("from-pictures", "A.png B.png ... | --folder DIR [--rate 24]", "a clip out of pictures in the order of their names' numbers, one for each frame", folder={}, rate=NUM(24.0))
def from_pictures(o):
    import numpy as np
    fs = [Path(f) for f in o.files]
    if o.folder:
        num = lambda f: [int(x) if x.isdigit() else x.lower() for x in re.split(r"(\d+)", f.name)]
        fs = sorted((f for f in Path(o.folder).glob("*") if f.suffix.lower() in STILL), key=num)
    if not fs or not 1 <= o.rate <= 120:
        raise EngineError("no pictures there, or --rate not 1 to 120")
    w, h = turned(fs[0]).size
    W, H, out = max(w // 2 * 2, 2), max(h // 2 * 2, 2), Path(f"{o.out}.mp4")
    with Writer(out, W, H, f"{o.rate:g}", {}) as wr:
        for f in fs:
            im = turned(f, "RGBA")
            if im.size != (w, h):
                raise EngineError(f"{f.name} is {im.size[0]}x{im.size[1]}, the first {w}x{h}")
            x = np.asarray(im)
            wr.put(mix(np.zeros((H, W, 3), np.uint8), x[:H, :W, 2::-1], x[:H, :W, 3].astype(np.float32) / 255))
    return {"files": [out], "say": [f"{len(fs)} pictures, {len(fs) / o.rate:.2f} s"]}


@verb("best-frame", "F [--count 1]", "the best pictures of a clip for a cover: sharp, well lit, no soft change, a large face if there is one", count=INT(1))
def best_frame(o):
    import cv2, numpy as np
    F = o.files[0]
    p = film(F)
    v, r = p["video"], fps(p["video"])
    (w, h), n = square(v), count(p)
    k = min(1.0, 640 / w)
    W, H, step = round(w * k / 2) * 2, round(h * k / 2) * 2, max(1, n // 240)
    if not 1 <= o.count <= 12:
        raise EngineError("--count 1 to 12")
    got, old = [], None
    f = engine.BASE / "models" / "faces" / "face_detection_yunet_2023mar.onnx"
    find = cv2.FaceDetectorYN.create(str(f), "", (W, H), 0.8) if f.is_file() else None
    for i, im in enumerate(reading(F, flat(v), W, H)):
        g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
        moved = float(np.abs(g.astype(int) - old).mean()) if old is not None else 0.0
        old = g.astype(int)
        if i % step:
            continue
        lo, hi = np.percentile(g, (2, 98))
        s = math.log1p(cv2.Laplacian(g, cv2.CV_64F).var()) / 8 + min(hi - lo, 200) / 200 - 0.6 * float(((g < 8) | (g > 250)).mean()) - min(moved, 20) / 25 - abs(float(g.mean()) - 118) / 200
        face = find.detect(im)[1] if find else None
        s += min(max(float(x[3]) for x in face) / H, 0.5) * 1.5 if face is not None else 0
        got.append((s, i))
    pick = []
    for s, i in sorted(got, key=lambda x: (-x[0], x[1])):
        if len(pick) < o.count and all(abs(i - j) > n / (o.count * 3) for j in pick):
            pick.append(i)
    out = []
    for c, i in enumerate(pick, 1):
        out.append(Path(f"{o.out}{f'-{c}' if o.count > 1 else ''}.png"))
        ff("-ss", f"{max(i - 0.5, 0) / r:.4f}", "-i", F, "-frames:v", 1, "-update", 1, out[-1])
    return {"files": out, "say": ["at " + ", ".join(f"{i / r:.2f}" for i in pick) + " s"]}


@verb("timeline", "--project NAME [--name edit]", "a cut as files other programs open: .edl and .fcpxml (Resolve, Premiere, Final Cut)", project={"required": True}, name={"default": "edit"})
def timeline(o):
    from html import escape
    from lib import PROJECTS, load
    h = PROJECTS / o.project
    if not (h / f"{o.name}.json").is_file():
        raise EngineError(f"no {h / o.name}.json")
    e = load(h / f"{o.name}.json")
    (at_, total), R = cutting.starts(e), cutting.R
    tc = lambda t: (lambda n: f"{n // R // 3600:02d}:{n // R // 60 % 60:02d}:{n // R % 60:02d}:{n % R:02d}")(round(t * R))
    w, hh = e["size"].split("x")
    edl, assets, spine, left = [f"TITLE: {o.project}", "FCM: NON-DROP FRAME", ""], {}, [], []
    sec = lambda t: f"{round(t * R)}/{R}s"
    for i, (c, a) in enumerate(zip(e["clips"], at_), 1):
        n, f = cutting.length(c), c.get("file")
        src = (h / f).resolve() if f else None
        s0 = c.get("from", 0) if f and not cutting.is_still(c) else 0.0
        s1 = c["to"] if f and not cutting.is_still(c) else n
        edl += [f"{i:03d}  {'AX' if f else 'BL':8} V     C        {tc(s0)} {tc(s1)} {tc(3600 + a)} {tc(3600 + a + n)}"] + ([f"M2   AX             {R * c['speed']:05.1f}                {tc(s0)}"] if c.get("speed", 1) != 1 and f else []) + ([f"* FROM CLIP NAME: {src.name}", f"* SOURCE FILE: {src}"] if f else [])
        if c.get("into"):
            left.append(f"clip {i}: {c['into']} into the next is a hard cut here")
        if not f:
            spine.append(f'<gap name="{escape(c.get("card") or "layers")}" offset="{sec(a)}" start="0s" duration="{sec(n)}"/>')
            continue
        still = cutting.is_still(c)
        if src not in assets:
            q = probe(src)
            assets[src] = (f"r{len(assets) + 2}", 0 if still else math.floor(seen(q) * R) / R, bool(q["audio"]))
        r_, long, snd = assets[src]
        if still:
            spine.append(f'<video ref="{r_}" name="{escape(src.stem)}" offset="{sec(a)}" start="0s" duration="{sec(n)}"/>')
        else:
            k = c.get("speed", 1)
            speed = f'<timeMap><timept time="0s" value="0s" interp="linear"/><timept time="{sec(long / k)}" value="{sec(long)}" interp="linear"/></timeMap>' if k != 1 else ""
            spine.append(f'<asset-clip ref="{r_}" name="{escape(c.get("shot") or src.stem)}" offset="{sec(a)}" start="{sec(s0 / k)}" duration="{sec(n)}"{"" if snd else " srcEnable=" + chr(34) + "video" + chr(34)}>{speed}</asset-clip>')
    left += [f"{len(e[k])} {k} are not in it: film.py deliver writes the sound as tracks" for k in ("sounds", "titles", "overlays") if e.get(k)]
    x = f'<?xml version="1.0" encoding="UTF-8"?>\n<!DOCTYPE fcpxml>\n<fcpxml version="1.9">\n<resources>\n<format id="r1" frameDuration="1/{R}s" width="{w}" height="{hh}"/>\n' + "\n".join(f'<asset id="{i}" name="{escape(f.stem)}" start="0s" duration="{sec(l)}" hasVideo="1" format="r1"{" hasAudio=" + chr(34) + "1" + chr(34) + " audioSources=" + chr(34) + "1" + chr(34) + " audioChannels=" + chr(34) + "2" + chr(34) if s else ""}><media-rep kind="original-media" src="{escape(f.as_uri())}"/></asset>' for f, (i, l, s) in assets.items())
    x += f'\n</resources>\n<library><event name="{escape(o.project)}"><project name="{escape(o.name)}"><sequence format="r1" duration="{sec(total)}" tcStart="0s" tcFormat="NDF"><spine>\n' + "\n".join(spine) + "\n</spine></sequence></project></event></library>\n</fcpxml>\n"
    a, b = Path(f"{o.out}.edl"), Path(f"{o.out}.fcpxml")
    a.write_text("\n".join(edl) + "\n", "utf-8"), b.write_text(x, "utf-8")
    return {"files": [a, b], "say": left}


# ---- checks: they print FAULT lines; "exit" 1 is for media.py
@verb("flashes", "F", "danger for people who cannot bear flashes, by WCAG 2.3.1: more than three in a second, red ones counted apart")
def flashes(o):
    import cv2, numpy as np
    p = film(o.files[0])
    v = p["video"]
    r, W, H = fps(v), 64, 36
    lin = np.arange(256) / 255
    lin = np.where(lin <= 0.04045, lin / 12.92, ((lin + 0.055) / 1.055) ** 2.4).astype(np.float32)
    state = {}

    def turns(name, x, step, dark=None):
        """Which parts have just gone up or down by a step since their last turn. A flash is up and down."""
        if name not in state:
            state[name] = [x.copy(), x.copy(), np.zeros(x.shape, np.int8)]   # lowest and highest since the last turn, and its direction
            return x < -9, x < -9
        lo, hi, way = state[name]
        np.minimum(lo, x, out=lo), np.maximum(hi, x, out=hi)
        up = (x - lo >= step) & (way <= 0) & (True if dark is None else lo < dark)
        down = (hi - x >= step) & (way >= 0) & (True if dark is None else x < dark)
        way[up], way[down] = 1, -1
        # after a turn only what comes later counts; inside one direction the far end moves along
        lo[up], hi[up] = x[up], x[up]
        lo[down], hi[down] = x[down], x[down]
        return up, down
    field = lambda m: float(cv2.boxFilter(m.astype(np.float32), -1, (W // 3, H // 3), borderType=cv2.BORDER_CONSTANT).max())   # a third of the width and height: 10 degrees of what is seen
    events = {"general": [], "red": []}
    for k, im in enumerate(reading(o.files[0], f"{flat(v)},scale={W}:{H}:flags=area", W, H)):
        b, g, d = (lin[im[..., i]] for i in range(3))
        y = 0.2126 * d + 0.7152 * g + 0.0722 * b
        red = np.where(d / np.maximum(d + g + b, 1e-4) >= 0.8, np.maximum(d - g - b, 0) * 320, 0)
        for n, (up, down) in (("general", turns("y", y, 0.1, 0.8)), ("red", turns("r", red, 20))):
            for way, m in ((1, up), (-1, down)):
                if field(m) > 0.25 and (not events[n] or events[n][-1][1] != way):
                    events[n].append((k / r, way))
    out = []
    for n, e in events.items():
        worst = max(((sum(1 for t, _ in e if a <= t < a + 1), a) for a, _ in e), default=(0, 0))
        if worst[0] // 2 > 3:
            out.append(f"FAULT {worst[0] // 2} {'red ' if n == 'red' else ''}flashes in the second from {worst[1]:.2f} s, at most 3: slower, darker or smaller")
    return verdict(out, f"at most {max((sum(1 for t, _ in e if a <= t < a + 1) // 2 for e in events.values() for a, _ in e), default=0)} flashes in one second")


def atoms(f):
    """The order of the boxes of an MP4."""
    out = []
    with open(f, "rb") as h:
        end = h.seek(0, 2)
        at_ = 0
        while at_ + 8 <= end and len(out) < 50:
            h.seek(at_)
            b = h.read(16)
            n = int.from_bytes(b[:4], "big")
            n = int.from_bytes(b[8:16], "big") if n == 1 else n or end - at_
            out.append(b[4:8].decode("latin-1"))
            if n < 8:
                break
            at_ += n
    return out


@verb("spec", "F --for youtube|reel|whatsapp|web", "a finished file against the rules of a place: codec, colours, key pictures, index, sound, size", **{"for": {"dest": "place", "choices": list(PLACES), "required": True}})
def spec(o):
    F, q, out = o.files[0], PLACES[o.place], []
    p = film(F)
    v, a, no = p["video"], p["audio"], lambda t: out.append("FAULT " + t)
    if v["codec_name"] != "h264":
        no(f"codec {v['codec_name']}, wanted h264")
    elif v.get("profile") not in ("High", "Main", "Constrained Baseline"):
        no(f"profile {v.get('profile')}, wanted High")
    if v.get("pix_fmt") != "yuv420p":
        no(f"pixels {v.get('pix_fmt')}, wanted yuv420p")
    if bad := [f"{k} {v.get(k) or 'not said'}" for k in ("color_primaries", "color_transfer", "color_space") if v.get(k) != "bt709"]:
        no(f"colours: {', '.join(bad)}, wanted bt709")
    if v.get("field_order") not in (None, "progressive", "unknown"):
        no("interlaced")
    if abs(eval_rate(v["r_frame_rate"]) - eval_rate(v["avg_frame_rate"])) > 0.01 * eval_rate(v["avg_frame_rate"]):
        no(f"the frame rate changes ({eval_rate(v['r_frame_rate']):.2f}, on average {eval_rate(v['avg_frame_rate']):.2f}): video rate")
    if fps(v) > q.get("rate", 60) + 0.01:
        no(f"{fps(v):.3g} pictures a second, at most {q.get('rate', 60)}")
    keys = [float(x) for x in re.findall(r"^([\d.]+),K", subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "packet=pts_time,flags", "-of", "csv=p=0", F], capture_output=True, text=True).stdout, re.M)]
    far = max((b - a_ for a_, b in zip(keys, [*keys[1:], seen(p)])), default=0)
    if far > 5.1:
        no(f"{far:.1f} s without a key picture, at most 5: it seeks badly")
    boxes = atoms(F) if Path(F).suffix.lower() in (".mp4", ".mov", ".m4v") else []
    if not boxes:
        no(f"container {Path(F).suffix}, wanted .mp4")
    elif "moov" in boxes and "mdat" in boxes and boxes.index("moov") > boxes.index("mdat"):
        no("the index lies at the end: it starts late on the web (video container --to mp4)")
    w, h = square(v)
    if max(w, h) > q["long"]:
        no(f"{w}x{h}: longer side at most {q['long']}")
    if o.place == "reel" and abs(w / h - 9 / 16) > 0.01:
        no(f"{w}x{h}, wanted 9:16")
    if a:
        if a["codec_name"] != "aac":
            no(f"sound {a['codec_name']}, wanted aac")
        if int(a["sample_rate"]) != 48000:
            no(f"sound {a['sample_rate']} Hz, wanted 48000")
        l = media.levels(F)
        if l["peak"] > -0.9:
            no(f"peak {l['peak']:.1f} dB, at most -1")
        if l["lufs"] > -69 and abs(l["lufs"] - q["lufs"]) > 2:
            out.append(f"NOTE loudness {l['lufs']:.1f} LUFS, usual there {q['lufs']}: video loudness")
    if q.get("mb") and Path(F).stat().st_size > 16e6:
        no(f"{Path(F).stat().st_size / 1e6:.1f} MB, at most 16")
    return verdict(out, f"fit for {o.place}")


def blocky(F, p):
    """How much stronger small steps are at every eighth row and column than between: 1 = no blocks. Large steps are drawn edges and do not count."""
    import numpy as np
    g = sample(F, p, 8, 1 << 20).astype(np.float32).mean(-1)
    rim = inside = m = n = 0
    for a in (g, g.transpose(0, 2, 1)):
        d = np.abs(np.diff(a, axis=2))
        d = np.where(d < 14, d, 0)
        rim, inside, m, n = rim + d[:, :, 7::8].sum(), inside + d[:, :, 3::8].sum(), m + d[:, :, 7::8].size, n + d[:, :, 3::8].size
    return (rim / m + 0.05) / (inside / n + 0.05)


def combed(F, p):
    """Share of the picture where a dozen rows below each other go up and down in turn, as two half pictures of a moving thing do."""
    import numpy as np
    d = np.diff(sample(F, p, 12, 1 << 20).astype(np.int16)[..., 1], axis=1)
    s = np.where(np.abs(d) > 12, np.sign(d), 0)
    run = s[:, 1:] * s[:, :-1] == -1
    for _ in range(10):
        run = run[:, 1:] & run[:, :-1]
    return float(run[:, :-1].mean() if run.size else 0)


@verb("footage", "F", "faults of clips from outside: interlaced, changing rate, blocks, not sharp, bars, HDR; with the verb that repairs each")
def footage(o):
    F, out = o.files[0], []
    p = film(F)
    v = p["video"]
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostdin", "-i", F, "-an", "-vf", "vfrdet,idet,blurdetect,cropdetect=limit=24:round=2:reset=0", "-f", "null", "-"], capture_output=True, text=True, errors="replace").stderr
    last = lambda x, d=0.0: float(m[-1]) if (m := re.findall(x, r)) else d
    tff, bff, prog = (int(x) for x in (re.findall(r"Multi frame detection: TFF:\s*(\d+) BFF:\s*(\d+) Progressive:\s*(\d+)", r) or [(0, 0, 1)])[-1])
    if tff + bff > 0.2 * max(tff + bff + prog, 1) and combed(F, p) > 2e-5:   # idet alone takes fine moving patterns for it
        out.append(f"FAULT interlaced: {tff + bff} of {tff + bff + prog} pictures: video deinterlace")
    if (x := last(r"VFR:([\d.]+)")) > 0.01:
        out.append(f"FAULT the frame rate changes ({x:.0%} of the pictures): video rate")
    if (x := blocky(F, p)) > 1.6:
        out.append(f"FAULT blocks from compression (steps at the rims of blocks {x:.1f} times those inside): video deblock, or video upscale")
    if (x := last(r"blur mean: ([\d.]+)")) > 9:
        out.append(f"FAULT not sharp ({x:.1f}): video sharpen, or video upscale")
    if m := re.findall(r"crop=(\d+):(\d+):", r):
        w, h = (int(x) for x in m[-1])
        if 0 < w < v["width"] * 0.96 or 0 < h < v["height"] * 0.96:
            out.append(f"FAULT black bars around {w}x{h}: video no-bars")
    if hdr(v):
        out.append("FAULT HDR: video hdr --to sdr")
    return verdict(out, "nothing found")


def quality(A, B):
    """{psnr, ssim, vmaf} of B against its source A."""
    p, q = film(A), film(B)
    w, h = square(p["video"])
    r, n = rate(p["video"]), min(count(p), max(1, round(seen(q) * fps(p["video"]))))
    one = lambda i: f"[{i}:v]fps={r}:start_time=0,scale={w}:{h}:flags=bicubic,setsar=1,trim=end_frame={n},setpts=PTS-STARTPTS,format=yuv420p"
    cores = "n_threads=4"
    t = subprocess.run(["ffmpeg", "-hide_banner", "-nostdin", "-i", str(B), "-i", str(A), "-filter_complex", f"{one(0)},split=3[a][b][c];{one(1)},split=3[x][y][z];[a][x]psnr[p];[b][y]ssim[q];[c][z]libvmaf={cores}[s]", *(i for k in "pqs" for i in ("-map", f"[{k}]", "-f", "null", "-"))], capture_output=True, text=True, errors="replace").stderr
    f = lambda x: (float(m[1].replace("inf", "100")) if (m := re.search(x, t)) else None)
    out = {"psnr": f(r"PSNR .*?average:([\d.]+|inf)"), "ssim": f(r"SSIM .*?All:([\d.]+)"), "vmaf": f(r"VMAF score: ([\d.]+)")}
    if None in out.values():
        raise EngineError("could not compare: " + t.strip()[-300:])
    return out


@verb("loss", "SOURCE COPY", "how much a copy lost against its source: PSNR, SSIM, VMAF (100 = not to be seen)")
def loss(o):
    if len(o.files) != 2:
        raise EngineError("the source and its copy")
    q = quality(*o.files)
    size = Path(o.files[1]).stat().st_size / max(Path(o.files[0]).stat().st_size, 1)
    return {"files": [], "say": [f"PSNR {q['psnr']:.2f} dB, SSIM {q['ssim']:.4f}, VMAF {q['vmaf']:.1f}, size {size:.0%}: " + ("not to be told apart" if q["vmaf"] >= 95 else "good" if q["vmaf"] >= 88 else "seen on a large screen" if q["vmaf"] >= 75 else "clearly worse")]}


@verb("versus", "A B [--how side|wipe|difference] [--names A,B]", "two versions of a clip beside each other, under a line that wanders, or their difference made strong", how={"choices": ["side", "wipe", "difference"], "default": "side"}, names={})
def versus(o):
    if len(o.files) != 2:
        raise EngineError("two clips")
    p, q = (film(f) for f in o.files)
    v, (w, h), sec = p["video"], square(p["video"]), min(seen(p), seen(q))
    names = (o.names or ",".join(Path(f).stem for f in o.files)).split(",")
    if len(names) != 2:
        raise EngineError("--names old,new")
    base = lambda i: f"[{i}:v]{flat((p, q)[i]['video'], rate(v))},scale={w}:{h}:force_original_aspect_ratio=decrease:flags=lanczos,pad={w}:{h}:-1:-1,setsar=1"
    out = Path(f"{o.out}.mp4")
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
        if o.how == "side":
            W, g = 2 * w, f"{base(0)}[a];{base(1)}[b];[a][b]hstack"
        elif o.how == "wipe":
            W, g = w, f"{base(0)},format=yuv444p[a];{base(1)},format=yuv444p[b];color=white:s=2x{h}:r={rate(v)}[l];[a][b]blend=all_expr='if(lt(X/SW,W*(0.5-0.45*cos(2*PI*T/{max(sec, 1):.3f}))),A,B)'[m];[m][l]overlay=x='W*(0.5-0.45*cos(2*PI*t/{max(sec, 1):.3f}))':shortest=1"
        else:
            W, g = w, f"{base(0)},format=gbrp[a];{base(1)},format=gbrp[b];[a][b]blend=all_mode=difference,lutrgb=r='val*8':g='val*8':b='val*8'"
        s = Path(d) / "n.ass"
        size = max(14, h // 22)
        s.write_text(words.sheet(W, h, []).replace("\n\n[Events]", f"\nStyle: x,Arial,{size},&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,1,0,0,0,100,100,0,0,1,2,0,7,0,0,0,1\n\n[Events]") + "".join(f"Dialogue: 0,0:00:00.00,9:00:00.00,x,,0,0,0,,{{\\an{a}\\pos({x},{h // 40})}}{words.clean(n)}\n" for a, x, n in ((7, size // 2, names[0]), (7, w + size // 2, names[1]) if o.how == "side" else (9, w - size // 2, names[1]))), "utf-8")
        ff("-i", o.files[0], "-i", o.files[1], "-filter_complex", g + f",{words.burn(s)},format=yuv420p[v]", "-map", "[v]", *own(p)[:0], *(["-map", "0:a:0"] if p["audio"] else []), "-t", f"{sec:.4f}", *encode(v), out)
    return {"files": [out]}


@verb("scopes", "F [--at s]", "waveform, vectorscope and histogram of one moment as a picture, beside the picture itself", at=NUM(0.0))
def scopes(o):
    p, out = film(o.files[0]), Path(f"{o.out}.png")
    if not 0 <= o.at < seen(p):
        raise EngineError(f"--at inside the clip ({seen(p):.2f} s)")
    ff("-ss", o.at, "-i", o.files[0], "-frames:v", 1, "-update", 1, "-filter_complex", f"[0:v]{flat(p['video']).split(',', 1)[1]},scale=640:-2,format=yuv444p,split=4[a][b][c][d];[a]scale=640:360:force_original_aspect_ratio=decrease,pad=640:360:-1:-1:color=0x202020,setsar=1,format=gbrp[pic];"
       "[b]waveform=mode=column:mirror=1:components=1:intensity=0.12:graticule=green:flags=numbers+dots:scale=digital,scale=640:360:flags=area,setsar=1,format=gbrp[w];[c]vectorscope=mode=color3:graticule=green:flags=name+white,scale=360:360,pad=640:360:-1:-1:color=0x202020,setsar=1,format=gbrp[v];[d]format=gbrp,histogram=display_mode=overlay:level_height=240,scale=640:360,setsar=1,format=gbrp[h];[pic][w]hstack[x];[v][h]hstack[y];[x][y]vstack", out)
    return {"files": [out]}


@verb("in-step", "F [--most 0.5]", "is the sound in step with the picture? Mouths, or hits and flashes, against the loudness", most=NUM(0.5))
def in_step(o):
    import numpy as np
    F = o.files[0]
    p = heard(F)
    v = p["video"]
    (w, h), r = square(v), fps(v)
    k = min(1.0, 480 / w)
    W, H = round(w * k / 2) * 2, round(h * k / 2) * 2
    try:
        got = face_boxes(F, p, 0.75)
    except EngineError:
        got = []
    faces = sum(map(bool, got)) > 0.6 * max(len(got), 1)
    move, old = [], None
    for i, im in enumerate(reading(F, flat(v), W, H, "gray")):
        im = im.astype(np.float32)
        a = (slice(None), slice(None))
        if faces and i < len(got) and got[i]:
            g = max(got[i], key=lambda x: x[2] * x[3])
            cx, cy, s = (g[10] + g[12]) / 2 * W, (g[11] + g[13]) / 2 * H, g[2] * W * 0.3
            a = (slice(max(int(cy - s * 0.6), 0), max(int(cy + s), 2)), slice(max(int(cx - s), 0), max(int(cx + s), 2)))
        move.append(float(np.abs(im[a] - old[a]).mean()) if old is not None else 0.0)
        old = im
    if len(move) < 2 * r:
        raise EngineError("two seconds at least")
    fine = 200
    x = np.interp(np.arange(0, len(move) / r, 1 / fine), np.arange(len(move)) / r, np.asarray(move))
    e = np.maximum(steps(F, 1 / fine), -60)
    y = np.maximum(np.diff(np.convolve(e, np.hanning(9) / np.hanning(9).sum(), "same"), prepend=e[0]), 0) if not faces else np.convolve(e, np.hanning(21) / np.hanning(21).sum(), "same")
    if not faces:   # a flash has two jumps, on and off, and only the first has a sound: count what comes after quiet
        first = lambda q, k: np.maximum(q - np.array([q[max(i - k, 0):i].max(initial=0) for i in range(len(q))]), 0)
        x, y = first(np.repeat(np.asarray(move), 1)[np.minimum((np.arange(len(x)) * r / fine).astype(int), len(move) - 1)], fine // 5), y
    x = np.convolve(x, np.hanning(13) / np.hanning(13).sum(), "same")
    n, m = min(len(x), len(y)), int(o.most * fine)
    z = lambda q: (q - q.mean()) / (q.std() + 1e-9)
    x, y = z(x[:n]), z(y[:n])
    c = np.array([(x[max(-l, 0):n - max(l, 0)] * y[max(l, 0):n + min(l, 0)]).mean() for l in range(-m, m + 1)])   # l > 0: the sound comes later
    l = int(c.argmax()) - m
    rest = c[[i for i in range(len(c)) if abs(i - m - l) > fine * 0.15]]
    if c.max() < 0.12 or c.max() < 1.25 * rest.max():
        return {"files": [], "say": [f"CANNOT TELL: nothing in the picture goes with the sound clearly ({c.max():.2f}): judge by eye"]}
    by = l / fine
    return verdict([f"FAULT the sound comes {abs(by) * 1000:.0f} ms too {'late' if by > 0 else 'early'}: video sync --by {-by:+.3f}"] if abs(by) > 0.06 else [], f"in step to {abs(by) * 1000:.0f} ms (judged by {'the mouth' if faces else 'hits and flashes'})")


@verb("words-safe", "F --srt X.srt", "do captions stand over a face, or outside the area that the apps leave free? Each line measured as it is drawn", srt={"required": True})
def words_safe(o):
    import cv2, numpy as np
    F = o.files[0]
    p, rs = film(F), lines(o.srt)
    v, (w, h), out = p["video"], square(p["video"]), []
    l, r, t, b = words.safe(w, h)
    f = engine.BASE / "models" / "faces" / "face_detection_yunet_2023mar.onnx"
    find = cv2.FaceDetectorYN.create(str(f), "", (w, h), 0.7) if f.is_file() else None
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
        for i, (a, e, x) in enumerate(rs, 1):
            s = Path(d) / "c.ass"
            s.write_text(words.sheet(w, h, [(0, 9, x.replace("\n", " "), None)]), "utf-8")
            r_ = subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-f", "lavfi", "-i", f"color=black:s={w}x{h}:d=1:r=1", "-vf", words.burn(s), "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True).stdout
            m = np.frombuffer(r_, np.uint8).reshape(h, w) > 60
            ys, xs = np.flatnonzero(m.any(1)), np.flatnonzero(m.any(0))
            if not len(ys):
                continue
            x0, x1, y0, y1 = xs[0], xs[-1] + 1, ys[0], ys[-1] + 1
            if x0 < l * w - 2 or x1 > (1 - r) * w + 2 or y0 < t * h - 2 or y1 > (1 - b) * h + 2:
                out.append(f"FAULT line {i} at {a:.2f} s: outside the safe area")
            for q in (a + 0.1, (a + e) / 2, e - 0.1) if find else ():
                im = next(iter(reading(F, flat(v), w, h, seek=["-ss", f"{min(max(q, 0), seen(p) - 0.1):.3f}"])), None)
                got = find.detect(im)[1] if im is not None else None
                if hit := [g for g in (got if got is not None else []) if min(g[0] + g[2], x1) - max(g[0], x0) > 0.1 * g[2] and min(g[1] + g[3], y1) - max(g[1], y0) > 0.1 * g[3]]:
                    out.append(f"FAULT line {i} at {q:.2f} s: over a face, {hit[0][0] / w:.0%} from the left, {hit[0][1] / h:.0%} from the top")
                    break
    return {**verdict(out, f"{len(rs)} lines stand free"), **({} if find else {"say": out + ["NOT CHECKED: faces, the finder is missing (fetch.py)"]})}


# ---- by itself: finds moments, gaps, speakers, repeats; stickers, puppets, focus
@verb("highlights", "F [--seconds 30] [--least 2] [--words F.json]", "the best moments of a long film, in their order: loud, lively, spoken; pieces begin and end at a cut or a pause", seconds=NUM(30.0), least=NUM(2.0), words={})
def highlights(o):
    import numpy as np
    F = o.files[0]
    p = film(F)
    sec, v = seen(p), p["video"]
    if not o.least <= o.seconds < sec or o.least < 0.5:
        raise EngineError(f"--seconds from --least up to less than the film ({sec:.1f} s), --least from 0.5")
    hop, w, h = 0.25, 160, 90
    n, old, move = int(sec / hop), None, []
    for im in reading(F, f"fps={1 / hop:g}:start_time=0", w, h, "gray"):
        move.append(float(np.abs(im.astype(np.float32) - old).mean()) if old is not None else 0.0)
        old = im.astype(np.float32)
    move = np.resize(np.asarray(move), n) if len(move) >= n else np.pad(move, (0, n - len(move)))
    loud = np.full(n, -90.0)
    if p["audio"]:
        e = np.maximum(steps(F, hop), -90)
        loud[:min(n, len(e))] = e[:n]
    said = np.zeros(n)
    for a, b, *_ in listened(o) if o.words else ():
        said[int(a / hop):int(b / hop) + 1] = 1
    cuts_ = scenes(F)
    for c in cuts_:   # the jump of a cut is no movement
        move[max(int(c / hop) - 1, 0):int(c / hop) + 2] = np.median(move)
    even = lambda x: (x - np.median(x)) / (np.percentile(x, 95) - np.percentile(x, 5) + 1e-6)
    score = np.convolve(even(loud) + even(move) + 0.7 * said, np.ones(5) / 5, "same")
    marks = {0.0, sec, *cuts_}
    if p["audio"]:   # the middle of each pause
        e = steps(F)
        still = e < max(np.percentile(e, 95) - 25, -60)
        edge = np.flatnonzero(np.diff(np.r_[0, still.astype(int), 0]))
        marks |= {(a + b) / 2 * 0.02 for a, b in zip(edge[::2], edge[1::2]) if b - a >= 10}
        marks |= {q for a, b in talks(F) for q in (max(a - 0.12, 0), min(b + 0.2, sec))}
    ms = [0.0]
    for m in sorted(marks):
        if m - ms[-1] > 0.3:
            ms.append(m)
    ms += [m for i in range(len(ms) - 1) if ms[i + 1] - ms[i] > 8 for m in np.arange(ms[i] + 4, ms[i + 1] - 2, 4)]   # nothing to hold on to for long: every four seconds
    ms = sorted(ms)
    of = lambda a, b: float(score[int(a / hop):max(int(b / hop), int(a / hop) + 1)].mean())
    took, room = [], o.seconds
    part = sorted(((a, b) for a, b in zip(ms, ms[1:])), key=lambda x: -of(*x))
    for a, b in part:
        if b - a <= room + 0.5 and room > 0.5:
            took.append((a, b))
            room -= b - a
    joined = []
    for a, b in sorted(took):
        joined = joined[:-1] + [(joined[-1][0], b)] if joined and a - joined[-1][1] < 0.01 else joined + [(a, b)]
    keep = [x for x in joined if x[1] - x[0] >= o.least - 0.05] or joined[:1]
    if not keep:   # one long scene: its best stretch
        k = int(o.seconds / hop)
        a = int(np.argmax(np.convolve(score, np.ones(k), "valid"))) * hop
        keep = [(a, a + o.seconds)]
    r, out = fps(v), Path(f"{o.out}.mp4")
    pieces(F, [(round(a * r) / r, round(b * r) / r) for a, b in keep], out, p)
    return {"files": [out], "say": [f"{a:.2f} to {b:.2f} s, score {of(a, b):.2f}" for a, b in keep] + [f"{sum(b - a for a, b in keep):.1f} s in {len(keep)} piece{'s' * (len(keep) > 1)}: watch it, a machine does not know what the story needs"]}


@verb("repeats", "F [MORE...] [--least 1]", "the same piece of picture used twice, in one film or in several; standing pictures do not count", least=NUM(1.0))
def repeated(o):
    import numpy as np
    if not 0.4 <= o.least <= 60:
        raise EngineError("--least 0.4 to 60 seconds")
    R, sums, moves, of, lively = 12, [], [], [], []
    for i, f in enumerate(o.files):
        p, old = film(f), None
        if seen(p) > 7200:
            raise EngineError("two hours at most")
        for k, im in enumerate(reading(f, f"fps={R}:start_time=0", 32, 18, "gray")):
            x = im.astype(np.float32)
            y = x - old if old is not None else x * 0
            lively.append(float(np.abs(y).mean()) > 0.25)
            old = x
            x = x - x.mean()
            sums.append((x / max(np.sqrt((x ** 2).sum()), 80)).ravel()), moves.append((y / max(np.sqrt((y ** 2).sum()), 16)).ravel()), of.append((i, k / R))   # brightness and contrast do not matter
    x, y, n, need = np.asarray(sums, np.float32), np.asarray(moves, np.float32), len(sums), round(o.least * R)
    lively, run, hits = np.asarray(lively), {}, []
    busy = np.convolve(lively, np.ones(need), "same") > need * 0.5
    for a in range(0, n, 2000):   # a long film in stripes, each picture against all later ones
        i, j = np.nonzero((x[a:a + 2000] @ x.T > 0.97) & (y[a:a + 2000] @ y.T > 0.8))   # the same picture, and moving the same way: two moments of one still shot are no repeat
        i = i + a
        ok = (j - i >= need) & busy[i] & busy[j]
        for i_, d in zip(i[ok].tolist(), (j - i)[ok].tolist()):
            run.setdefault(d, []).append(i_)
    for d, ks in run.items():
        a = b = None
        for k in [*sorted(ks), 1 << 40]:
            if a is not None and k - b <= 2 and of[min(k, n - 1)][0] == of[a][0]:
                b = k
                continue
            if a is not None and b - a + 1 >= need * 0.9 and of[b + d][0] == of[a + d][0]:
                hits.append((b - a + 1, a, a + d))
            a = b = k
    out, used = [], []
    for m, a, b in sorted(hits, reverse=True):
        if any(abs(a - q) < l and abs(b - w) < l for l, q, w in used):
            continue
        used.append((m, a, b))
        name = lambda k: (f"{Path(o.files[of[k][0]]).name} " if len(o.files) > 1 else "") + f"{of[k][1]:.2f} s"
        out.append(f"FAULT {m / R:.1f} s are seen twice: at {name(a)} and again at {name(b)}")
    return verdict(out[:40], f"no piece of {o.least:g} s or more is used twice")


@verb("speakers", "A B [C ...] [--mic A.wav --mic B.wav ...] [--least 1.5]", "cuts to the camera of the one who speaks: one microphone for each camera (else the sound in its clip)", mic={"action": "append"}, least=NUM(1.5))
def speakers(o):
    import numpy as np
    ps = [film(f) for f in o.files]
    mics = o.mic or o.files
    if len(ps) < 2 or len(mics) != len(ps) or any(not Path(f).is_file() or not probe(f)["audio"] for f in mics) or not 0.5 <= o.least <= 20:
        raise EngineError("two cameras or more, each with sound of its own or one --mic for each, in the same order; --least 0.5 to 20")
    sec, hop = seen(ps[0]), 0.05
    n = int(sec / hop)
    e = np.full((len(mics), n), -90.0)
    for i, f in enumerate(mics):
        x = np.maximum(steps(f, hop), -90)[:n]
        e[i, :len(x)] = x
    top = np.percentile(e, 95, axis=1)
    e = e - top[:, None]   # each microphone against its own loud parts
    if n > 20 and np.corrcoef(10 ** (e / 20)).min() > 0.97:
        raise EngineError("the microphones hear the same: give one for each person with --mic")
    e = np.stack([np.convolve(np.pad(x, 6, "edge"), np.ones(13) / 13, "valid") for x in e])
    loudest, on = e.argmax(0), e.max(0) > -18
    now = int(loudest[np.flatnonzero(on)[0]]) if on.any() else 0
    turns = [(0.0, now)]
    need = round(0.4 / hop)   # a cough or a yes is no turn
    k = 0
    while k < n:
        c = int(loudest[k])
        if on[k] and c != now and (loudest[k:k + need] == c).all() and on[k:k + need].mean() > 0.6 and e[c, k:k + need].mean() > e[now, k:k + need].mean() + 6:
            t = max(k * hop - 0.1, 0)
            if t - turns[-1][0] >= o.least and sec - t >= o.least:
                turns.append((t, c))
                now = c
        k += 1
    o.switch = ";".join(f"{t:.3f}={c + 1}" for t, c in turns)
    return {**cameras(o), "say": [f"--switch \"{o.switch}\"", f"{len(turns)} turns; the sound is the first clip's"]}


def put_in(o, new, a, b, fade=0.02):
    """The sound of a clip with samples (n x 2, 48 kHz) in place of what is between two seconds; soft at both ends."""
    import numpy as np
    F = o.files[0]
    p = heard(F)
    x = samples(F, 48000, 2).copy() if int(p["audio"].get("channels") or 2) > 1 else np.repeat(samples(F, 48000, 1), 2, 1)
    i, f = round(a * 48000), round(fade * 48000)
    m = min(len(new), len(x) - i)
    k = np.minimum(np.minimum(np.arange(m) / f, 1), np.minimum((m - 1 - np.arange(m)) / f, 1))[:, None]
    x[i:i + m] = x[i:i + m] * np.sqrt(1 - k) + new[:m] * np.sqrt(k)
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
        raw = Path(d) / "a.f32"
        raw.write_bytes(x.astype("<f4").tobytes())
        return relaid(o, f"[1:a]alimiter=limit=0.89:level=false:latency=true,apad,atrim=0:{seen(p):.4f}[a]", ["-f", "f32le", "-ar", 48000, "-ac", 2, "-i", raw], p)


@verb("fix-word", "F --drop \"lamp\" --say RECORDING [--nth 1] [--words F.json]", "one word or phrase said anew inside a take: the recording takes its place, as long and as loud; the picture stays", drop={"required": True}, say={"required": True}, nth=INT(1), **HEARING)
def fix_word(o):
    import look, numpy as np
    F = o.files[0]
    p, ws = heard(F), listened(o)
    if not Path(o.say).is_file() or not probe(o.say)["audio"]:
        raise EngineError(f"--say {o.say}: no recording there. In the voice of the take: media.py voice clone")
    norm, q = ["".join(look.words(w[2])) for w in ws], ["".join(look.words(x)) for x in o.drop.split()]
    at_ = [k for k in range(len(norm) - len(q) + 1) if q and norm[k:k + len(q)] == q]
    if not 1 <= o.nth <= len(at_):
        raise EngineError(f"'{o.drop}' is heard {len(at_)} times; heard: {' '.join(w[2] for w in ws)[:300]}")
    k = at_[o.nth - 1]
    a, b = ws[k][0], ws[k + len(q) - 1][1]
    if b > seen(p) + 0.1:
        raise EngineError("the word times go on after this clip has ended: --words of another clip?")
    lo, hi = ws[k - 1][1] if k else 0.0, ws[k + len(q)][0] if k + len(q) < len(ws) else p["seconds"]
    a, b = max(a - 0.03, min(lo, a)), min(b + 0.03, max(hi, b))   # word times are a little rough: into the pauses, never into the next word
    x = samples(o.say, 48000, 2) if int(probe(o.say)["audio"].get("channels") or 2) > 1 else np.repeat(samples(o.say, 48000, 1), 2, 1)
    e = np.abs(x).max(1)
    on = np.flatnonzero(e > max(e.max() * 0.03, 1e-4))
    if not len(on):
        raise EngineError("--say is silent")
    x = x[max(on[0] - 480, 0):on[-1] + 960]
    room, long = b - a, len(x) / 48000
    speed = long / room
    if speed > 1.35:
        b, room = min(hi, a + long / 1.2), min(hi, a + long / 1.2) - a   # the pause after it helps
        speed = long / room
    if speed > 1.35 or speed < 0.6:
        raise EngineError(f"the recording is {long:.2f} s, the hole {room:.2f} s: say it {'faster' if speed > 1 else 'slower'}, or name more words with --drop")
    n = round(room * 48000)
    if abs(speed - 1) > 0.02:
        x = stretch(x, lambda t: t * speed, n)
    x = x[:n]
    old = samples(F, 48000, 2) if int(p["audio"].get("channels") or 2) > 1 else np.repeat(samples(F, 48000, 1), 2, 1)
    def level(y):
        """Loudness of the loud parts only, so that a pause does not count."""
        z = np.sqrt((y[:len(y) // 960 * 960].reshape(-1, 960, 2) ** 2).mean((1, 2))) if len(y) >= 960 else np.array([np.sqrt((y ** 2).mean() + 1e-12)])
        return float(np.sqrt((z[z > z.max() * 0.3] ** 2).mean())) + 1e-9
    near = np.concatenate([old[max(round((a - 1.2) * 48000), 0):round(a * 48000)], old[round(b * 48000):round((b + 1.2) * 48000)]])
    x = x * min(level(near if len(near) > 4800 else old) / level(x), 8)
    return {**put_in(o, x, a, a + len(x) / 48000), "say": [f"'{o.drop}' at {a:.2f} to {b:.2f} s, the recording {'x%.2f' % speed if abs(speed - 1) > 0.02 else 'as it is'}: listen to the joins; the mouth: video lips"]}


@verb("describe", "F --put 3.0=RECORDING [--put ...] [--duck -9] [--gaps]", "a spoken description for the blind between the lines, as a second sound track; --gaps lists the room there is", put={"action": "append", "default": []}, duck=NUM(-9.0), gaps=ON)
def describe(o):
    F = o.files[0]
    p = film(F)
    sec, free, t = seen(p), [], 0.0
    for a, b in [*(talks(F, 0.3) if p["audio"] else []), (sec, sec)]:
        if a - 0.1 - t >= 0.6:
            free.append((t, a - 0.1))
        t = b + 0.15
    if o.gaps or not o.put:
        return {"files": [], "say": [f"free from {a:.2f} to {b:.2f} s: {b - a:.1f} s, about {int((b - a) * 2.5)} words" for a, b in free] or ["no pause of 0.6 s: a longer cut, or video freeze for a described picture"]}
    want = []
    for x in o.put:
        t, _, f = x.partition("=")
        if not re.fullmatch(r"\d+(\.\d+)?", t) or not Path(f).is_file() or not probe(f)["audio"]:
            raise EngineError(f"--put {x}: written 3.0=recording.wav, a second and a file with sound")
        want.append((float(t), f, probe(f)["seconds"]))
    laid = []
    for t, f, long in sorted(want):
        spots = []
        for a, b in free:
            for q, w, l in laid:
                a = max(a, q + l + 0.2) if q < b and q + l > a else a
            if b - a >= long:
                s = min(max(t, a), b - long)
                spots.append((abs(s - t), s))
        if not spots or min(spots)[0] > 4:
            raise EngineError(f"{Path(f).name} is {long:.1f} s: no pause that long within 4 s of {t:.1f} s. --gaps shows the room; say it shorter")
        laid.append((min(spots)[1], f, long))
    near = "+".join(f"min(clip((t-{s - 0.3:.2f})/0.25,0,1),clip(({s + l + 0.3:.2f}-t)/0.25,0,1))" for s, _, l in laid)
    base = media.levels(F)["lufs"] if p["audio"] else -20.0
    base = base if base > -60 else -20.0
    g = (f"[0:a:0]aresample=48000,{two(p)},apad" if p["audio"] else "anullsrc=r=48000:cl=stereo") + f",atrim=0:{sec:.4f},asetnsamples=n=64:p=0,volume='pow(10,{o.duck}/20*min({near},1))':eval=frame[m];"
    g += "".join(f"[{i}:a:0]aresample=48000,{two(probe(f))},volume={base - media.levels(f)['lufs']:.2f}dB,adelay={round(s * 48000)}S:all=1[d{i}];" for i, (s, f, _) in enumerate(laid, 1))
    g += "[m]" + "".join(f"[d{i}]" for i in range(1, len(laid) + 1)) + f"amix=inputs={len(laid) + 1}:duration=first:normalize=0,alimiter=limit=0.89:level=false:latency=true[x]"
    suffix, copied = case(p)
    out = Path(f"{o.out}{suffix}")
    first = ["-map", "0:a:0"] if p["audio"] else []
    k = len(first) // 2
    ff("-i", F, *(x for _, f, _ in laid for x in ("-i", f)), "-filter_complex", g, "-map", "0:v:0", *first, "-map", "[x]", *copied, *AAC, *(["-disposition:a:0", "default"] if k else []), f"-disposition:a:{k}", "visual_impaired", f"-metadata:s:a:{k}", "title=Audio description", f"-metadata:s:a:{k}", "handler_name=Audio description", out)
    return {"files": [out], "say": [f"{Path(f).name}: {s:.2f} to {s + l:.2f} s" for s, f, l in laid] + ["track 1: the film, track 2: with the description"]}


def sticker(what, size):
    """A picture file, or an emoji as a picture; blue first, with transparency."""
    import numpy as np
    from PIL import Image, ImageDraw, ImageFont
    if Path(what).is_file():
        im = turned(what, "RGBA")
    elif len(what) > 8 or what.isascii():
        raise EngineError(f"{what}: no such picture, and no emoji")
    else:
        try:
            f = ImageFont.truetype("seguiemj.ttf", 218)
        except OSError:
            raise EngineError("no font with emoji here: give a picture") from None
        im = Image.new("RGBA", (400, 400), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((200, 200), what, font=f, embedded_color=True, anchor="mm")
        if not im.getbbox():
            raise EngineError(f"{what} is not in the emoji font")
        im = im.crop(im.getbbox())
    k = size / max(im.size)
    return np.asarray(im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS))[..., [2, 1, 0, 3]].astype(np.float32) / 255


@verb("stickers", "F --put \"lamp=PICTURE or emoji\" [--put ...] [--at 0.5,0.3] [--size 0.25] [--hold 0.9] [--words F.json]", "a picture or emoji pops up each time its word is spoken", put={"action": "append", "required": True}, at={"default": "0.5,0.3"}, size=NUM(0.25), hold=NUM(0.9), **HEARING)
def stickers(o):
    import cv2, look, numpy as np
    p = film(o.files[0])
    (w, h), ws = square(p["video"]), listened(o)
    try:
        X, Y = (float(x) for x in o.at.split(","))
    except ValueError:
        X = -1
    if not (0 <= X <= 1 and 0 <= Y <= 1 and 0.03 <= o.size <= 1 and 0.2 <= o.hold <= 10):
        raise EngineError("--at x,y in shares, --size 0.03 to 1 of the shorter side, --hold 0.2 to 10 s")
    show, norm = [], ["".join(look.words(x[2])) for x in ws]
    for x in o.put:
        word, _, f = x.partition("=")
        hits = [ws[i][0] for i, y in enumerate(norm) if y == "".join(look.words(word))]
        if not f or not hits:
            raise EngineError(f"--put {x}: written word=picture; heard: {' '.join(w_[2] for w_ in ws)[:300]}")
        show += [(t, sticker(f, o.size * min(w, h) * 1.12)) for t in hits]
    if any(q >= seen(p) for q, _ in show):
        raise EngineError("the word times go on after this clip has ended: --words of another clip?")
    show.sort(key=lambda q: q[0])
    ends = [min(t + o.hold, show[i + 1][0] if i + 1 < len(show) else 1e9) for i, (t, _) in enumerate(show)]

    def draw(im, k, t):
        i = next((i for i, (a, _) in enumerate(show) if a - 0.02 <= t < ends[i]), None)
        if i is None:
            return im
        s, pic = t - show[i][0] + 0.02, show[i][1]
        z = min(1.12, 0.3 + s / 0.12 * 0.82) if s < 0.12 else 1.12 - min((s - 0.12) / 0.1, 1) * 0.12   # over its size and back: a pop
        z = z / 1.12 * min(1, max((ends[i] - t) / 0.1, 0.05))
        q = cv2.resize(pic * np.concatenate([pic[..., 3:]] * 3 + [np.ones_like(pic[..., 3:])], -1), None, fx=z, fy=z, interpolation=cv2.INTER_AREA)
        H, W = q.shape[:2]
        x0, y0 = round(min(max(X * w - W / 2, 0), max(w - W, 0))), round(min(max(Y * h - H / 2, 0), max(h - H, 0)))
        q = q[:h - y0, :w - x0]
        out = im.copy()
        part = out[y0:y0 + q.shape[0], x0:x0 + q.shape[1]]
        part[:] = (part * (1 - q[..., 3:]) + q[..., :3] * 255 + 0.5).clip(0, 255).astype(np.uint8)
        return out
    return {**redraw(o, draw, p), "say": [f"{t:.2f} s" for t, _ in show]}


@verb("puppet", "FIGURE.png --joint \"x,y\" --joint \"0=x,y;1=x,y;2=x,y\" ... [--back PICTURE|CLIP] [--seconds N] [--type mov|webm]", "bends a cut-out figure by its joints: one place holds a joint still, a row of places moves it",
      joint={"action": "append", "required": True}, back={}, seconds=NUM(), rate=NUM(24.0), type={"choices": ["mov", "webm"], "default": "mov"})
def puppet(o):
    import cv2, numpy as np
    f32, F = np.float32, o.files[0]
    if Path(F).suffix.lower() not in STILL:
        raise EngineError("a picture with a clear background: media.py image cutout")
    rows = [points(j, 2, "--joint") for j in o.joint]
    if len(rows) < 2 or not any(len(r) > 1 for r in rows):
        raise EngineError("two joints or more, one of them moving: \"0=0.3,0.5;1=0.4,0.3\"; those that shall stay: \"0.5,0.9\"")
    im = np.asarray(turned(F, "RGBA"))[..., [2, 1, 0, 3]].astype(f32) / 255
    h, w = im.shape[:2]
    if im[..., 3].min() > 0.99:
        raise EngineError("this picture has no clear background: media.py image cutout first")
    W, H = w // 2 * 2, h // 2 * 2
    im[..., :3] *= im[..., 3:]
    from_ = f32([r[0][1] for r in rows]) * f32((w, h))
    if min(np.hypot(*(a - b)) for i, a in enumerate(from_) for b in from_[:i]) < 2:
        raise EngineError("two joints at one place")
    sec = o.seconds or max(r[-1][0] for r in rows)
    if not 0.1 <= sec <= 600:
        raise EngineError("--seconds 0.1 to 600")
    G = 8   # the bend is counted on a grid of 8 pixels and drawn out smooth
    gy, gx = np.mgrid[0:H + G:G, 0:W + G:G].astype(f32)
    v = np.stack([gx.ravel(), gy.ravel()], 1)

    def back_of(to):
        """Where each place of the new picture comes from: as stiff as it can be (moving least squares), the joints exact."""
        k = 1 / (((v[:, None] - to[None]) ** 2).sum(-1) + 1e-3) ** 1.5
        k /= k.sum(1, keepdims=True)
        p_, q_ = k @ to, k @ from_
        P, Q, u = to[None] - p_[:, None], from_[None] - q_[:, None], v - p_
        c = (k * (P * Q).sum(-1)).sum(1)
        s = (k * (P[..., 0] * Q[..., 1] - P[..., 1] * Q[..., 0])).sum(1)
        n = np.sqrt(c * c + s * s) + 1e-9
        c, s = c / n, s / n
        z = np.stack([c * u[:, 0] - s * u[:, 1], s * u[:, 0] + c * u[:, 1]], 1) + q_
        m = z.reshape(*gx.shape, 2)
        grid = np.mgrid[0:H, 0:W].astype(f32) / G
        return cv2.remap(m, grid[1], grid[0], cv2.INTER_LINEAR)
    n, out = max(1, round(sec * o.rate)), Path(f"{o.out}.{'mp4' if o.back else o.type}")
    if o.back and not Path(o.back).is_file():
        raise EngineError(f"--back {o.back}: no such file")
    behind = art(o.back, f"{o.rate:g}") if o.back else None
    codec = None if o.back else ["-c:v", "prores_ks", "-profile:v", "4444", "-pix_fmt", "yuva444p10le", "-alpha_bits", "16"] if o.type == "mov" else ["-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p", "-crf", "20", "-b:v", "0", "-auto-alt-ref", "0"]
    with Writer(out, W, H, f"{o.rate:g}", {}, pix="bgr24" if o.back else "bgra", codec=codec) as wr:
        for i in range(n):
            m = back_of(f32([at(r, i / o.rate, True) for r in rows]) * f32((w, h)))
            x = cv2.remap(im, m[..., 0], m[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT).clip(0, 1)
            a = x[..., 3:]
            if o.back:
                b = next(behind)
                k = max(W / b.shape[1], H / b.shape[0])
                b = cv2.resize(b, None, fx=k, fy=k, interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC)
                y0, x0 = (b.shape[0] - H) // 2, (b.shape[1] - W) // 2
                x = b[y0:y0 + H, x0:x0 + W, :3].astype(f32) / 255 * (1 - a) + x[..., :3]
            else:
                x = np.concatenate([x[..., :3] / np.maximum(a, 1e-3), a], -1)
            wr.put((x * 255 + 0.5).clip(0, 255).astype(np.uint8))
    return {"files": [out], "say": [f"{n / o.rate:.2f} s, {sum(len(r) > 1 for r in rows)} moving and {sum(len(r) == 1 for r in rows)} still joints"]}


@verb("focus", "F --depth MAP --at 0.8 | --at \"0=0.9;3=0.2\" [--strength 1] [--reach 0.08]", "sharp at one distance and softer the farther from it, or a focus pull; --depth: clip or picture, white is near", depth={"required": True}, at={"required": True}, strength=NUM(1.0), reach=NUM(0.08))
def focus(o):
    import cv2, numpy as np
    p, f32 = film(o.files[0]), np.float32
    mask_fits(o.depth, p)
    (w, h), ps = square(p["video"]), points(o.at, 1, "--at")
    if any(not 0 <= x[0] <= 1 for _, x in ps) or not 0.1 <= o.strength <= 4 or not 0 <= o.reach <= 0.5:
        raise EngineError("--at 0 (far) to 1 (near), --strength 0.1 to 4, --reach 0 to 0.5: how deep the sharp part is")
    deep, most = masks(o.depth, w, h, rate(p["video"])), h / 45 * o.strength
    levels = [0.0] + [most * 0.5 ** k for k in (3, 2, 1, 0)]

    def draw(im, k, t):
        d = next(deep).astype(f32)
        d = d / 255 if d.max() > 1.5 else d
        d = cv2.GaussianBlur(d[..., 0] if d.ndim == 3 else d, (0, 0), max(h / 400, 0.8))
        z = at(ps, t, True)[0]
        off = np.clip((np.abs(d - z) - o.reach) / 0.6, 0, 1) * most
        near = d > z + o.reach
        x = (im.astype(f32) / 255) ** 2.2   # light is blurred, not numbers: bright points stay bright
        out = x.copy()
        for i in range(1, len(levels)):
            part = off > levels[i - 1] * 1.001 if i > 1 else off > 0.05
            own_ = (off >= levels[i - 1] * 0.7).astype(f32)   # a sharp thing in front does not bleed into the soft ground behind it
            a = cv2.GaussianBlur(own_, (0, 0), levels[i])
            y = cv2.GaussianBlur(x * own_[..., None], (0, 0), levels[i]) / np.maximum(a, 0.02)[..., None]
            q = np.clip((off - levels[i - 1]) / (levels[i] - levels[i - 1]), 0, 1) * part
            q = np.maximum(q, cv2.GaussianBlur((near & (off >= levels[i])).astype(f32), (0, 0), levels[i] * 0.6)) if near.any() else q   # a soft thing in front has a soft rim over what lies behind
            out = out + (y - out) * np.clip(q, 0, 1)[..., None]
        return (np.clip(out, 0, 1) ** (1 / 2.2) * 255 + 0.5).astype(np.uint8)
    return redraw(o, draw, p)


@verb("no-voices", "TRACK [TRACK ...] | a file of the folder film.py deliver made [--film F]", "music and effects without the voices in one file, for foreign versions; --film: laid under its picture", film={})
def no_voices(o):
    fs = [Path(f) for f in o.files]
    if len(fs) == 1 and fs[0].name in ("voice.flac", "web.mp4", "phone.mp4", "master.mkv"):   # a file of the folder stands for the folder
        fs = [q for k in ("music", "effects") if (q := fs[0].with_name(f"{k}.flac")).is_file()]
    if not fs or any(f.name.lower().startswith("voice") for f in fs):
        raise EngineError("music.flac and effects.flac of the delivered folder, or any file of that folder; never the voices")
    g = "".join(f"[{i}:a:0]aresample=48000,{two(probe(f))}[t{i}];" for i, f in enumerate(fs)) + "".join(f"[t{i}]" for i in range(len(fs))) + (f"amix=inputs={len(fs)}:duration=longest:normalize=0" if len(fs) > 1 else "anull") + ",alimiter=limit=0.98:level=false:latency=true[a]"
    ins = [x for f in fs for x in ("-i", f)]
    if o.film:
        p = film(o.film)
        suffix, copied = case(p)
        out = Path(f"{o.out}{suffix}")
        ff(*ins, "-i", o.film, "-filter_complex", g, "-map", f"{len(fs)}:v:0", "-map", "[a]", *copied, *AAC, "-map_metadata", -1, "-t", f"{seen(p):.4f}", out)
    else:
        out = Path(f"{o.out}.flac")
        ff(*ins, "-filter_complex", g, "-map", "[a]", "-c:a", "flac", "-sample_fmt", "s32", out)
    return {"files": [out], "say": ["from " + ", ".join(f.name for f in fs) + ": listen whether a voice is left in the effects"]}


@verb("surround", "F MUSIC [EFFECTS] [--lufs -23]", "5.1 sound under a clip: its own sound in the centre, music and effects around", lufs=NUM(-23.0))
def surround(o):
    import sounds
    heard(o.files[0])
    return sounds.film_surround(o)


@verb("drift", "F RECORDING", "the sound recorder's file laid under a long clip, in step from start to end though its clock ran apart")
def drift(o):
    import sounds
    if len(o.files) == 2:
        heard(o.files[0])
    return sounds.film_drift(o)


# ---- models: only a part made new, longer, another style (needs the graphics card)
def asked(*a):
    """The options as media.py reads them."""
    return media.parser().parse_intermixed_args([str(x) for x in a])


def filled(o, src, mask, w, h, n, text, new, say=None, sat=0.0):
    """H3 with its Fun ControlNet: src and mask are clips of w x h; white is made new, the rest is what the model sees."""
    F, g = media.FAST, Graph()
    vid = lambda f: g.add("GetVideoComponents", video=g.add("LoadVideo", file=engine.put(f)))
    vae, avae = g.add("VAELoader", vae_name="minimax_h3_video_vae_int8_convrot.safetensors"), g.add("VAELoader", vae_name="minimax_h3_audio_vae_fp32.safetensors")
    clip = g.add("CLIPLoader", clip_name="qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors", type="minimax")
    c = g.add("MiniMaxH3ReferenceToVideo", clip=clip, vae=vae, audio_vae=avae, prompt=text, width=w, height=h, length=n, ref_image_size="match")
    lat, pos = Graph.out(c, 1), c
    if say:
        pos = g.add("MiniMaxH3AddGuide", positive=c, latent=lat, audio_vae=avae, audio=g.add("LoadAudio", audio=engine.put(say)), frame_idx=0)
    m = g.add("MiniMaxH3SigmaShift", model=g.add("UNETLoader", unet_name=F["model"], weight_dtype="default"), shift_video=12.0, shift_audio=3.0)
    m = g.add("BlockSparseAttention", model=g.add("ModelAttentionBackend", model=m, attention="comfy kitchen attention"), **{"selection": "vsa", "selection.keep_percent": 10.0})
    m = g.add("MiniMaxH3FunControlNetApply", model=m, model_patch=g.add("ModelPatchLoader", name="minimax_h3_fun_controlnet_union_2.0_pruned_int8_convrot.safetensors"), vae=vae, strength=o.strength, start_percent=0.0, end_percent=1.0,
              mask=g.add("ImageToMask", image=vid(mask), channel="red"), source_video=vid(src))
    s = g.add("SamplerCustomAdvanced", noise=g.add("RandomNoise", noise_seed=o.seed), guider=g.add("BasicGuider", model=m, conditioning=pos), sampler=g.add("KSamplerSelect", sampler_name=F["sampler"]),
              sigmas=g.add("BasicScheduler", model=m, scheduler=F["scheduler"], steps=F["steps"], denoise=1.0), latent_image=lat)
    g.add("SaveVideo", video=g.add("CreateVideo", images=g.add("VAEDecode", samples=s, vae=vae), audio=g.add("VAEDecodeAudio", samples=s, vae=avae), fps=24.0), filename_prefix="kit/v", **{"format": "auto", "format.codec": "auto"})
    return engine.run(g, out=str(new), tag=f"video.{o.verb}", size=f"{w}x{h}x{n}", final=Path(f"{o.out}.mp4"), seed=o.seed, prompt=text, settings=dict(F))


def close_up(tr, W, H):
    """(x, y, width, height) around a face on its whole way, with room: the model works on it enlarged, small eyes and mouths come out as smears else. tr: x, y, w, h in shares."""
    x0, y0, x1, y1 = (tr[:, 0] * W).min(), (tr[:, 1] * H).min(), ((tr[:, 0] + tr[:, 2]) * W).max(), ((tr[:, 1] + tr[:, 3]) * H).max()
    s = min(max(x1 - x0, y1 - y0) * 1.7, W, H)
    if s > 0.8 * min(W, H):
        return None
    s = int(s) // 2 * 2
    return *(int(min(max((a + b) / 2 - s / 2, 0), z - s)) // 2 * 2 for a, b, z in ((x0, x1, W), (y0, y1, H))), s, s


def as_beside(new, base, mask, w, h):
    """An FFmpeg filter that gives the new clip the colours of the old one, measured in a ring around the mask, where both should be the same."""
    import cv2, numpy as np
    a, b, vf = [], [], f"fps=2,scale={w}:{h}:flags=area"
    for x, y, m in zip(reading(new, vf, w, h), reading(base, vf, w, h), reading(mask, vf, w, h, "gray")):
        m = m > 20
        k = max(9, min(w, h) // 6) | 1
        ring = (cv2.dilate(m.astype(np.uint8), np.ones((k, k), np.uint8)) > 0) & ~(cv2.dilate(m.astype(np.uint8), np.ones((9, 9), np.uint8)) > 0)
        a.append(x[ring]), b.append(y[ring])
    a, b = np.concatenate(a).astype(float), np.concatenate(b).astype(float)
    if len(a) < 500:
        return "null"
    k = np.clip(b.std(0) / (a.std(0) + 1e-6), 0.5, 1.5)
    return "format=gbrp,lutrgb=" + ":".join(f"{c}='clip((val-{a[:, i].mean():.2f})*{k[i]:.4f}+{b[:, i].mean():.2f},0,255)'" for c, i in (("b", 0), ("g", 1), ("r", 2)))


def fill(o, base, mask, W, H, sec, p, text, say=None, soft=6, sound=None, part=None):
    """base (W x H, 24 a second) with the white part of the mask made new, everything else laid back from base. sound: another input for the ear. part: only this box is shown to the model."""
    if not text or not text.strip():
        raise EngineError("--text: what is seen in the whole picture, the new part too")
    if not 0 < o.strength <= 2:
        raise EngineError("--strength above 0, up to 2")
    if not 1 <= sec <= 15.1:
        raise EngineError(f"the clip has {sec:.1f} s: 1 to 15 s, cut it first (video trim)")
    out, n, total = Path(f"{o.out}.mp4"), media.frames(sec), round(sec * 24)
    X, Y, PW, PH = part or (0, 0, W, H)
    w, h = (544, 544) if part else (W, H) if not (W % 32 or H % 32) and W * H <= 864 * 480 else media.small(W, H)
    box_ = f"crop={PW}:{PH}:{X}:{Y}," if part else ""
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
        d = Path(d)
        long = f"tpad=stop=-1:stop_mode=clone,trim=end_frame={n},setsar=1"
        ff("-i", base, "-an", "-vf", f"{box_}scale={w}:{h}:flags=lanczos,{long}", *X264[:8], d / "src.mp4")
        ff("-i", mask, "-an", "-vf", f"{box_}scale={w}:{h}:flags=bilinear,{long},format=gray,dilation,dilation,dilation,dilation,format=yuv420p", *X264[:8], d / "mask.mp4")   # a little more than is asked: the new part may meet the old
        r = filled(o, d / "src.mp4", d / "mask.mp4", w, h, n, text, f"{o.out}.new", say)
        new = r["files"][0]
        like_ = as_beside(new, d / "src.mp4", d / "mask.mp4", w, h)
        snd = ["-i", sound] if sound else ["-i", o.files[0]]
        ear = ["-map", "3:a:0", "-af", f"aresample=48000,apad,atrim=0:{sec:.4f}"] if sound or p["audio"] else []
        ff("-i", base, "-i", new, "-i", mask, *snd, "-filter_complex", f"[0:v]setsar=1,format=gbrp[a];[1:v]fps=24,{like_},scale={PW}:{PH}:flags=lanczos,pad={W}:{H}:{X}:{Y},setsar=1,tpad=stop=-1:stop_mode=clone,trim=end_frame={total},format=gbrp[b];[2:v]scale={W}:{H}:flags=bilinear,setsar=1,format=gray,gblur=sigma={soft},format=gbrp[m];[a][b][m]maskedmerge,format=yuv420p[v]", "-map", "[v]", *ear, *X264, "-movflags", "+faststart", "-frames:v", total, out)
    return {**r, "files": [out], "say": [f"the model's own clip: {Path(new).name}; look at the rim of the new part"]}


MAKE = {"text": {}, "seed": INT(0), "strength": NUM(1.0)}


@verb("inpaint", "F --mask MASK --text \"the whole picture in words\" [--seed N] [--strength 1]", "only the white part of the mask is made new, everything else stays as it is (GPU). Masks: video mask, mask-shape", mask={"required": True}, **MAKE)
def inpaint(o):
    p = film(o.files[0])
    mask_fits(o.mask, p)
    (W, H), sec = square(p["video"]), seen(p)
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
        a, m = Path(d) / "a.mp4", Path(d) / "m.mp4"
        ff("-i", o.files[0], "-an", "-vf", flat(p["video"], "24"), "-c:v", "libx264", "-crf", 8, "-pix_fmt", "yuv420p", a)
        still = Path(o.mask).suffix.lower() in STILL
        ff(*(["-loop", 1, "-framerate", 24] if still else []), "-i", o.mask, "-an", "-vf", f"fps=24:start_time=0,scale={W}:{H}:flags=bilinear,setsar=1", "-t", f"{sec:.4f}", *X264[:8], m)
        return fill(o, a, m, W, H, sec, p, o.text)


@verb("outpaint", "F --aspect 9:16 --text \"the whole new picture in words\" [--at 0.5,0.5] [--seed N] [--strength 1]", "new picture around a clip for another shape; the old one stays as it is inside (GPU)", aspect={"required": True}, at={"default": "0.5,0.5"}, **MAKE)
def outpaint(o):
    p = film(o.files[0])
    (w, h), sec = square(p["video"]), seen(p)
    m = re.fullmatch(r"(\d+(?:\.\d+)?):(\d+(?:\.\d+)?)", o.aspect)
    try:
        x, y = (float(i) for i in o.at.split(","))
    except ValueError:
        m = None
    if not m or not float(m[1]) * float(m[2]) or not (0 <= x <= 1 and 0 <= y <= 1):
        raise EngineError("--aspect like 9:16, --at x,y: where the old picture stands, 0 to 1")
    k = float(m[1]) / float(m[2])
    W, H = (round(h * k / 2) * 2, h) if k > w / h else (w, round(w / k / 2) * 2)
    if W * H > 3.2 * w * h:
        raise EngineError(f"{W}x{H} is more than three times the old picture: in two steps")
    if W * H <= w * h * 1.02:
        raise EngineError("the clip has this shape already")
    X, Y, rim = round((W - w) * x / 2) * 2, round((H - h) * y / 2) * 2, max(4, round(min(w, h) / 60))   # a small rim of the old one is made new too: no seam
    l, r, t, b = (rim * (q > 0) for q in (X, W - w - X, Y, H - h - Y))
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
        a, q = Path(d) / "a.mp4", Path(d) / "m.mp4"
        ff("-i", o.files[0], "-an", "-vf", f"{flat(p['video'], '24')},pad={W}:{H}:{X}:{Y}:gray", "-c:v", "libx264", "-crf", 8, "-pix_fmt", "yuv420p", a)
        ff("-f", "lavfi", "-i", f"color=white:s={W}x{H}:r=24:d={sec:.4f}", "-vf", f"drawbox={X + l}:{Y + t}:{w - l - r}:{h - t - b}:black:fill", *X264[:8], q)
        return fill(o, a, q, W, H, sec, p, o.text, soft=max(2, rim / 3))


@verb("lips", "F --say RECORDING --text \"the face in words, and what it says\" [--say-at 0.6] [--seed N] [--strength 1]", "new words in a mouth: only the mouth is made new, the rest of the picture stays (GPU)", say={"required": True}, say_at=NUM(0.6), **MAKE)
def lips(o):
    import cv2, numpy as np
    F = o.files[0]
    p = film(F)
    (W, H), sec = square(p["video"]), seen(p)
    if not Path(o.say).is_file() or o.say_at + probe(o.say)["seconds"] > sec:
        raise EngineError(f"--say: a recording that ends inside the clip ({sec:.1f} s)")
    got = [max(x, key=lambda g: g[2] * g[3]) if x else None for x in face_boxes(F, p, 0.6)]
    if sum(g is not None for g in got) < 0.7 * len(got):
        raise EngineError("no face in many of the pictures: video edit --say makes the whole picture new")
    known = [k for k, g in enumerate(got) if g]
    tr = np.array([[np.interp(k, known, [got[j][i] for j in known]) for i in (2, 3, 10, 11, 12, 13)] for k in range(len(got))])
    tr = np.stack([soft_path(tr[:, i], fps(p["video"]), 0.12) for i in range(6)], 1)
    part = close_up(np.array([got[k][:4] for k in known]), W, H)
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
        a, m0, m, voice = (Path(d) / x for x in ("a.mp4", "m0.mp4", "m.mp4", "v.flac"))
        ff("-i", F, "-an", "-vf", flat(p["video"], "24"), "-c:v", "libx264", "-crf", 8, "-pix_fmt", "yuv420p", a)
        with Writer(m0, W, H, rate(p["video"]), {}, pix="gray") as wr:
            for fw, fh, rx, ry, lx, ly in tr:   # from under the nose to the chin: the jaw moves with the lips
                z = np.zeros((H, W), np.uint8)
                cv2.ellipse(z, (round((rx + lx) / 2 * W), round(((ry + ly) / 2 + 0.05 * fh) * H)), (max(4, round(fw * W * 0.36)), max(4, round(fh * H * 0.2))), 0, 0, 360, 255, -1)
                wr.put(z)
        ff("-i", m0, "-vf", "fps=24", *X264[:8], m)
        ff("-i", o.say, "-af", f"aresample=48000,adelay={round(o.say_at * 1000)}:all=1,apad,atrim=0:{media.frames(sec) / 24:.3f}", voice)
        return fill(o, a, m, W, H, sec, p, o.text, voice, max(3, H / 120), sound=voice, part=part)


@verb("before", "F --text \"what happens before\" [--seconds 5] [--seed N]", "makes what happened before a take and joins it on in front; the take itself stays (GPU)", text={"required": True}, seconds=NUM(5.0), seed=INT(0))
def before(o):
    F, p = o.files[0], film(o.files[0])
    (W, H), sec, LAP = square(p["video"]), seen(p), media.LAP
    if sec < 1:
        raise EngineError("the take has less than a second")
    w, h = (W, H) if not (W % 32 or H % 32) and W * H <= 864 * 480 else media.small(W, H)
    n, out, g = media.frames(o.seconds + LAP / 24), Path(f"{o.out}.mp4"), Graph()
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
        lap = Path(d) / "lap.mp4"
        ff("-i", F, *([] if p["audio"] else ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo"]), "-map", "0:v:0", "-map", "0:a:0" if p["audio"] else "1:a", "-vf", f"{flat(p['video'], '24')},scale={w}:{h}:flags=lanczos,trim=end_frame={LAP}", "-t", f"{LAP / 24:.4f}", *X264, lap)
        c = g.add("GetVideoComponents", video=g.add("LoadVideo", file=engine.put(lap)))
        vae, avae = g.add("VAELoader", vae_name="minimax_h3_video_vae_int8_convrot.safetensors"), g.add("VAELoader", vae_name="minimax_h3_audio_vae_fp32.safetensors")
        clip = g.add("CLIPLoader", clip_name="qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors", type="minimax")
        q = g.add("MiniMaxH3ReferenceToVideo", clip=clip, vae=vae, audio_vae=avae, prompt=o.text, width=w, height=h, length=n, ref_image_size="match")
        pos = g.add("MiniMaxH3AddGuide", positive=q, latent=Graph.out(q, 1), vae=vae, audio_vae=avae, image=c, audio=Graph.out(c, 1), frame_idx=n - LAP)   # the first pictures of the take are the last of the new clip
        r = media.h3_run(g, o, pos, Graph.out(q, 1), vae, avae, f"{w}x{h}x{n}", o.text, f"{o.out}.new", out)
        new, x, cut = r["files"][0], 8 / 24, (n - LAP + 6) / 24
        base = "aresample=48000,aformat=channel_layouts=stereo"
        ff("-i", new, "-i", F, "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-filter_complex", f"[0:v]fps=24,scale={W}:{H}:flags=lanczos,setsar=1,trim=end_frame={n - LAP + 14},settb=1/24,setpts=N,format=yuv420p[a];[1:v]{flat(p['video'], '24')},trim=start_frame=6,settb=1/24,setpts=N,format=yuv420p[b];[a][b]xfade=duration={x}:offset={cut}[v];"
           f"[0:a]{base},apad,atrim=0:{cut + x}[s];[{1 if p['audio'] else 2}:a]aresample=48000,{two(p)},atrim=start=0.25:end={sec:.4f},asetpts=PTS-STARTPTS[t];[s][t]acrossfade=d={x}[z]", "-map", "[v]", "-map", "[z]", *X264, out)
    return {**r, "files": [out], "say": [f"the take begins at {(n - LAP) / 24:.2f} s; look at the seam"]}


@verb("long", "F --text \"what goes on\" --to 30 [--step 8] [--seed N]", "goes on with a take, part after part, up to 60 seconds (GPU, minutes for each part)", text={"required": True}, to={"type": float, "required": True}, step=NUM(8.0), seed=INT(0))
def longer(o):
    p = film(o.files[0])
    sec, now, r, k = seen(p), o.files[0], None, 0
    if not sec + 1 < o.to <= 60 or not 3 <= o.step <= 14:
        raise EngineError(f"--to more than {sec + 1:.0f} and at most 60, --step 3 to 14")
    while sec < o.to - 0.5:
        k += 1
        add = min(max(o.to - sec, 4.3), o.step)
        q = asked("video", "extend", now, "--text", o.text, "--seconds", f"{add:.2f}", "--seed", o.seed + k, "--out", f"{o.out}-part{k}")
        r = media.h3_source(q)
        now, was = r["files"][0], sec
        sec = seen(probe(now))
        if sec <= was + 0.5:
            raise EngineError("the clip does not grow")
    out = Path(f"{o.out}.mp4")
    ff("-i", now, "-t", o.to, *X264, "-movflags", "+faststart", out)
    return {**r, "files": [out], "say": [f"{k} parts; look at the face at the start and at the end: look.py same"]}


@verb("bridge", "A B --text \"how one leads into the other\" [--seconds 5] [--seed N]", "a made shot that leads from the last picture of one clip into the first of the next, all joined (GPU)", text={"required": True}, seconds=NUM(5.0), seed=INT(0))
def bridge(o):
    if len(o.files) != 2:
        raise EngineError("two clips")
    p, q = (film(f) for f in o.files)
    (W, H), n = square(p["video"]), count(p)
    w, h = media.small(W, H)
    a, b, one = Path(f"{o.out}-a.png"), Path(f"{o.out}-b.png"), Path(f"{o.out}-bridge")
    ff("-i", o.files[0], "-vf", f"{flat(p['video'])},trim=start_frame={n - 1},scale={w}:{h}:flags=lanczos", "-frames:v", 1, "-update", 1, a)
    ff("-i", o.files[1], "-vf", f"{flat(q['video'])},scale={w}:{h}:force_original_aspect_ratio=increase:flags=lanczos,crop={w}:{h}", "-frames:v", 1, "-update", 1, b)
    r = media.h3_video(asked("video", "make", a, b, "--first", a, "--last", b, "--size", f"{w}x{h}", "--seconds", o.seconds, "--seed", o.seed, "--out", one,
                             "--text", f"<Picture 1> is the exact first frame of the video. <Picture 2> is the exact last frame of the video. {o.text}"))
    j = asked("video", "join", o.files[0], r["files"][0], o.files[1], "--out", o.out)
    media.video(j)
    return {**r, "files": [Path(f"{o.out}.mp4"), r["files"][0]]}


@verb("restyle", "F --style \"hand-drawn anime, flat colours\" [--seed N]", "a clip in another style, live to drawn or back; movement and places stay (GPU)", style={"required": True}, seed=INT(0))
def restyle(o):
    t = (f"subject_definitions:\n<Video 1> is the source clip.\n\nsummary:\n[video editing] The target video is <Video 1> drawn anew in another style: {o.style}.\n\nretention_analysis:\n<Video 1> (appears in [Shot 1]): partially_preserved - composition, camera movement, poses and the timing of every movement stay; lines, surfaces, light and colours follow the new style in every frame.\n"
         f"\ndetailed_description:\n[Shot 1] The same single shot as <Video 1>, the same camera, everything in this style: {o.style}. The style is even from the first to the last frame.\n\noverall_soundscape:\nThe same sound of the place as in <Video 1>.\n\nnon_diegetic_music:\nN/A")
    return media.h3_source(asked("video", "edit", o.files[0], "--text", t, "--seed", o.seed, "--out", o.out))


@verb("colourise", "F [--text \"what colours\"] [--seed N]", "colour for a black-and-white clip: light and lines of the source stay, only colour is taken from the model (GPU)", text={"default": "natural colours, true skin"}, seed=INT(0))
def colourise(o):
    F, p = o.files[0], film(o.files[0])
    r = media.h3_source(asked("video", "edit", F, "--text", f"Change the black and white picture into natural colours: {o.text}", "--seed", o.seed, "--out", f"{o.out}-model"))
    w, h = square(p["video"])
    r["files"] = filtered(o, f"[0:v]{flat(p['video'])},format=yuv444p,extractplanes=y[y];[1:v]fps={rate(p['video'])}:start_time=0,scale={w}:{h}:flags=bicubic,tpad=stop=-1:stop_mode=clone,format=yuv444p,extractplanes=u+v[u][w];[u]gblur=sigma=1.5[u2];[w]gblur=sigma=1.5[w2];[y][u2][w2]mergeplanes=0x001020:yuv444p[v]", p, ["-i", r["files"][0]], sec=seen(p))["files"]
    return r


# ---- models, sound and depth: foley, voices, faces, distance, slow motion (needs the graphics card)
@verb("foley", "F --text \"steps on gravel, a door shuts\" [--keep dB] [--seed N]", "sounds that fit what is seen, made by the model; the picture is not touched (GPU)", text={"required": True}, keep=NUM(), seed=INT(0))
def foley(o):
    p = film(o.files[0])
    r = media.h3_source(asked("video", "edit", o.files[0], "--sound", "new", "--text", f"The picture stays exactly as it is. Its sound is made new and follows what is seen: {o.text}. Nobody speaks, no music.", "--seed", o.seed, "--out", f"{o.out}-model"))
    new = r["files"][0]
    old = f"[0:a:0]aresample=48000,{two(p)},volume={o.keep}dB[o];" if o.keep is not None and p["audio"] else ""
    g = f"{old}[1:a:0]aresample=48000,aformat=channel_layouts=stereo,apad,atrim=0:{seen(p):.4f}" + ("[n];[n][o]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.89:level=false:latency=true[a]" if old else "[a]")
    r["files"] = relaid(o, g, ["-i", new], p)["files"]
    return r


@verb("voice-only", "F [--keep dB]", "music and noise out from under a voice, by the model that parts a mix; the picture is not touched (GPU)", keep=NUM())
def voice_only(o):
    p = heard(o.files[0])
    r = media.stems(asked("audio", "stems", o.files[0], "--what", "voice", "--out", o.out))
    v = r["files"][0]
    rest = f"[0:a:0]aresample=48000,{two(p)},volume={o.keep}dB[o];[v][o]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.89:level=false:latency=true[a]" if o.keep is not None else "[v]anull[a]"
    r["files"] = relaid(o, f"[1:a:0]aresample=48000,aformat=channel_layouts=stereo[v];{rest}", ["-i", v], p)["files"]
    return r


@verb("face-repair", "F [--seed N]", "a small or damaged face made good: only the part around it is enlarged by the model and laid back (GPU)", seed=INT(0))
def face_repair(o):
    F, p = o.files[0], film(o.files[0])
    (w, h), sec = square(p["video"]), seen(p)
    got = [max(x, key=lambda g: g[2] * g[3]) for x in face_boxes(F, p) if x]
    if not got or sec > 15.5:
        raise EngineError("no face found" if not got else "15 seconds at most: single takes, before the cut")
    x0, y0, x1, y1 = min(g[0] for g in got), min(g[1] for g in got), max(g[0] + g[2] for g in got), max(g[1] + g[3] for g in got)
    m = max(g[2] for g in got) * 0.4
    x0, y0, x1, y1 = (int(max(x0 - m, 0) * w) & ~1, int(max(y0 - m, 0) * h) & ~1, int(min(x1 + m, 1) * w) & ~1, int(min(y1 + m * w / h, 1) * h) & ~1)
    W, H = x1 - x0, y1 - y0
    if W * H > 0.55 * w * h:
        raise EngineError("the face is large, or walks through the whole picture: video upscale")
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
        part = Path(d) / "part.mp4"
        ff("-i", F, "-an", "-vf", f"{flat(p['video'])},crop={W}:{H}:{x0}:{y0}", "-c:v", "libx264", "-crf", 8, "-pix_fmt", "yuv420p", part)
        r = media.upscale(asked("video", "upscale", part, "--by", 2, "--seed", o.seed, "--out", f"{o.out}-face"))
        s = max(4, min(W, H) // 12)
        rim = lambda a, b: f"clip(min({a},{b}-1-{a})/{s},0,1)"
        r["files"] = filtered(o, f"[0:v]{flat(p['video'])},format=gbrp[a];[1:v]fps={rate(p['video'])}:start_time=0,scale={W}:{H}:flags=area,setsar=1,format=gbrap,geq=r='r(X,Y)':g='g(X,Y)':b='b(X,Y)':a='255*{rim('X', 'W')}*{rim('Y', 'H')}'[b];[a][b]overlay={x0}:{y0}:format=gbrp:eof_action=repeat[v]", p, ["-i", r["files"][0]], sec=sec)["files"]
    return r


def model_of(node, folder, name, size, source):
    """The first model file a loader of ComfyUI offers, or a clear word about what is missing."""
    d = [f for b in (engine.BASE / "models", engine.BASE / "ComfyUI" / "models") for f in sorted((b / folder).glob("*.safetensors"))] if engine.BASE.is_dir() else []
    if not d:
        raise EngineError(f"the model for this is not here: {name} ({size}, {source}) belongs into models/{folder}. The owner decides about new models")
    return d[0].name


def by_node(o, chain, tag, r, short, long):
    """Pictures of a clip through ComfyUI nodes. chain(graph, images) -> images."""
    p = film(o.files[0])
    (W, H), n = square(p["video"]), count(p)
    if n > short:
        raise EngineError(f"{n} pictures, {short} at most in one go: cut it first (video trim)")
    k = min(1.0, long / max(W, H))
    w, h = round(W * k / 2) * 2, round(H * k / 2) * 2
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
        a, g = Path(d) / "a.mp4", Graph()
        ff("-i", o.files[0], "-an", "-vf", f"{flat(p['video'])},scale={w}:{h}:flags=area", "-c:v", "libx264", "-crf", 8, "-pix_fmt", "yuv420p", a)
        c = g.add("GetVideoComponents", video=g.add("LoadVideo", file=engine.put(a)))
        g.add("SaveVideo", video=g.add("CreateVideo", images=chain(g, c), fps=r), filename_prefix="kit/v", format="mp4", codec="h264")
        return p, engine.run(g, f"{o.out}-model", tag=tag, size=f"{w}x{h}x{n}")


@verb("fit-ends", "F [--first PICTURE] [--last PICTURE]", "the colours and light of a made clip drawn back to its first and last given picture, gliding from one to the other", first={}, last={})
def fit_ends(o):
    import cv2, numpy as np
    p = film(o.files[0])
    (w, h), n, fs = square(p["video"]), count(p), [o.first, o.last]
    if not any(fs) or any(f and not Path(f).is_file() for f in fs):
        raise EngineError("--first or --last, or both: the pictures the clip was made from")
    ends = [next(iter(reading(o.files[0], f"{flat(p['video'])},trim=start_frame={k}", w, h))) for k in (0, n - 1)]
    fit = []
    for f, im in zip(fs, ends):
        if not f:
            continue
        q = np.asarray(turned(f, "RGB"))[..., ::-1]
        k = max(w / q.shape[1], h / q.shape[0])
        q = cv2.resize(q, (max(w, round(q.shape[1] * k)), max(h, round(q.shape[0] * k))), interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC)
        y, x = (q.shape[0] - h) // 2, (q.shape[1] - w) // 2
        a, b = (cv2.GaussianBlur(z, (0, 0), 3).reshape(-1, 3).astype(np.float32) for z in (im, q[y:y + h, x:x + w]))
        g = np.clip(((a - a.mean(0)) * (b - b.mean(0))).mean(0) / (a.var(0) + 1e-3), 0.5, 1.8)   # what lies elsewhere in the two counts little: a plain line through all points
        fit.append((g, b.mean(0) - g * a.mean(0)))
    if any((g <= 0.5).all() for g, _ in fit):
        raise EngineError("the clip does not begin or end with this picture: nothing in common to fit")
    fit = fit * 2 if len(fit) < 2 else fit

    def draw(im, k, t):
        z = k / max(n - 1, 1)
        g, c = (fit[0][i] * (1 - z) + fit[1][i] * z for i in (0, 1))
        return (im * g + c + 0.5).clip(0, 255).astype(np.uint8)
    return redraw(o, draw, p)


@verb("depth", "F", "how near everything is: white near, black far; for video focus and guides (GPU, needs Depth Anything 3)")
def depth(o):
    m = model_of("LoadDA3Model", "geometry_estimation", "depth_anything_3_small.safetensors", "137 MB", "huggingface.co/Comfy-Org/Depth-Anything-3")

    def chain(g, c):
        geo = g.add("DA3Inference", da3_model=g.add("LoadDA3Model", model_name=m, weight_dtype="default"), image=c, resolution=504, resize_method="upper_bound_resize", mode="mono")
        return g.add("DA3Render", da3_geometry=geo, output="depth", **{"output.normalization": "min_max", "output.apply_sky_clip": False})
    p, r = by_node(o, chain, "video.depth", eval_rate(rate(film(o.files[0])["video"])), 400, 768)
    W, H = square(p["video"])
    out = Path(f"{o.out}.mp4")
    ff("-i", r["files"][0], "-vf", f"scale={W}:{H}:flags=bicubic,tmix=frames=3,setsar=1", *X264[:8], out)
    return {**r, "files": [out], "say": ["white is near: look at three things whose order you know"]}


@verb("slower", "F --by 0.5", "slow motion with new pictures by a model, clean with fast movement: 0.5, 0.25 or 0.125 (GPU, needs RIFE)", by=NUM(0.5))
def slower(o):
    m = {0.5: 2, 0.25: 4, 0.125: 8}.get(o.by)
    if not m:
        raise EngineError("--by 0.5, 0.25 or 0.125. Any other speed: video speed")
    f = model_of("FrameInterpolationModelLoader", "frame_interpolation", "rife_v4.26.safetensors", "23 MB", "huggingface.co/Comfy-Org/frame_interpolation")
    p, r = by_node(o, lambda g, c: g.add("FrameInterpolate", interp_model=g.add("FrameInterpolationModelLoader", model_name=f), images=c, multiplier=m), "video.slower", eval_rate(rate(film(o.files[0])["video"])), 400, 1344)
    out, sec = Path(f"{o.out}.mp4"), seen(p) * m
    snd = ["-filter_complex", f"[1:a:0]aresample=48000,{','.join(['atempo=0.5'] * round(math.log2(m)))},apad,atrim=0:{sec:.4f}[a]", "-map", "0:v", "-map", "[a]"] if p["audio"] else ["-map", "0:v"]
    ff("-i", r["files"][0], "-i", o.files[0], *snd, "-vf", f"tpad=stop=-1:stop_mode=clone,trim=0:{sec:.4f}", *encode(p["video"]), out)
    return {**r, "files": [out]}


@verb("eyes", "F [--text \"the whole picture in words\"] [--seed N] [--strength 1]", "the eyes of the speaker look into the camera: only the eyes are made new, the rest stays (GPU)", **MAKE)
def eyes(o):
    import cv2, numpy as np
    F = o.files[0]
    p = film(F)
    (W, H), sec = square(p["video"]), seen(p)
    got = [max(x, key=lambda g: g[2] * g[3]) if x else None for x in face_boxes(F, p, 0.6)]
    if sum(g is not None for g in got) < 0.7 * len(got):
        raise EngineError("no face in many of the pictures")
    known = [k for k, g in enumerate(got) if g]
    tr = np.stack([soft_path(np.interp(range(len(got)), known, [got[j][i] for j in known]), fps(p["video"]), 0.12) for i in (2, 3, 4, 5, 6, 7)], 1)
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
        a, m0, m = (Path(d) / x for x in ("a.mp4", "m0.mp4", "m.mp4"))
        ff("-i", F, "-an", "-vf", flat(p["video"], "24"), "-c:v", "libx264", "-crf", 8, "-pix_fmt", "yuv420p", a)
        with Writer(m0, W, H, rate(p["video"]), {}, pix="gray") as wr:
            for fw, fh, rx, ry, lx, ly in tr:
                z = np.zeros((H, W), np.uint8)
                for x, y in ((rx, ry), (lx, ly)):
                    cv2.ellipse(z, (round(x * W), round(y * H)), (max(4, round(fw * W * 0.17)), max(3, round(fh * H * 0.085))), 0, 0, 360, 255, -1)
                wr.put(z)
        ff("-i", m0, "-vf", "fps=24", *X264[:8], m)
        return fill(o, a, m, W, H, sec, p, o.text or "A close-up of the face of one person who talks to the camera, natural soft light, natural skin and colours, sharp focus. The person looks straight into the lens, at the viewer, the whole time: calm open eyes, clear natural irises, the pupils in the middle, no glasses.", soft=max(2, H / 200), part=close_up(np.array([got[k][:4] for k in known]), W, H))


# ---- faults put in on purpose, so that a test can see them found and repaired
PLANTS = {   # name: (video filter, more FFmpeg words)
    "noise": ("noise=alls=22:allf=t", ()), "flicker": ("eq=eval=frame:brightness='0.07*sin(2.7*n)*cos(1.3*n)'", ()), "badframe": ("negate=enable='eq(n,60)'", ()), "flash": ("drawbox=color=white:t=fill:enable='eq(n,60)'", ()),
    "black": ("drawbox=color=black:t=fill:enable='between(t,2,2.49)'", ()), "freeze": ("loop=loop=24:size=1:start=48,setpts=N/(24*TB)", ()), "bars": ("scale=640:264,pad=640:360:0:48,setsar=1", ()), "cast": ("format=gbrp,colorchannelmixer=rr=1.12:gg=0.95:bb=0.75", ()),
    "interlaced": ("minterpolate=fps=48,tinterlace=interleave_top,setfield=tff", ("-flags", "+ilme+ildct", "-x264-params", "tff=1")), "blocks": ("null", ("-crf", 44, "-x264-params", "no-deblock=1:aq-mode=0")), "flash5": ("drawbox=color=white:t=fill:enable='between(t,2,3)*lt(mod(t-2,0.2),0.1)'", ()),
    "flash2": ("drawbox=color=white:t=fill:enable='between(t,2,3)*lt(mod(t-2,0.5),0.1)'", ()), "red5": ("drawbox=color=0x000040:t=fill,drawbox=color=0xc00000:t=fill:enable='between(t,2,3)*lt(mod(t-2,0.2),0.1)'", ()), "tilt": ("drawbox=color=0x506070:t=fill,drawbox=0:176:640:8:white:fill,rotate=-3*PI/180:fillcolor=0x506070", ()),
    "steps": ("format=gray,geq=lum='90+4*floor(X/80)',format=yuv420p", ()), "ramp": ("format=gbrp,geq=r='X*255/(W-1)':g='X*255/(W-1)':b='X*255/(W-1)'", ()), "doubles": ("setpts='if(gte(N,30),PTS+6/(24*TB),PTS)',fps=24", ()), "patch": ("drawbox=300:200:60:60:0xff00ff:fill:enable='between(n,50,54)'", ()),
    "specks": ("split=3[a][b][c];[b]scale=6:6,drawbox=color=white:t=fill[w];[c]scale=6:4,drawbox=color=black:t=fill[k];[a][w]overlay=x='mod(n*137,600)':y=40:enable='mod(n,2)'[d];[d][k]overlay=x='mod(n*211,600)':y=290:enable='mod(n,2)'", ()), "fringe": ("format=gbrp,rgbashift=rh=4:bh=-4", ()), "shaky": ("scale=704:396,crop=640:360:x='32+14*sin(n*1.1)+9*sin(n*2.3)':y='18+9*sin(n*1.7)'", ()),
    "hits": ("drawbox=color=black:t=fill,drawbox=200:100:240:160:white:fill:enable='lt(mod(t+0.37*floor(t),1.0),0.08)'", ()), "logo": ("drawbox=520:20:70:30:white:fill", ()),
    "green": ("format=gbrp,geq=r='if(lt(hypot(X-320,Y-180),90),200,20)':g='if(lt(hypot(X-320,Y-180),90),60,190)':b='if(lt(hypot(X-320,Y-180),90),50,50)'", ()), "room": ("drawbox=0:0:640:360:0x305060:fill", ()),
    "room-grey": ("drawbox=540:0:100:100:0xa0a0a0:fill", ()), "pale": ("eq=contrast=0.45:saturation=0.6", ()), "high-line": ("drawbox=color=0x506070:t=fill,drawbox=0:16:640:8:white:fill", ()), "lamp": ("drawbox=color=0x101418:t=fill,drawbox=300:140:100:70:white:fill", ()),
    "soft": ("gblur=sigma=2.5", ()), "plate": ("drawbox=x=0:y=0:w=640:h=360:color=0x305060:t=fill,split[a][b];[b]scale=60:60,geq=lum='if(mod(floor(X/5)+floor(Y/5),2),235,16)':cb=128:cr=128,format=yuv420p[c];[a][c]overlay=x='115+60*t':y=135", ()),
    "wall": ("format=gbrp,geq=r='128+60*sin(X/9)*sin(Y/11)+50*sin((X+Y)/31)':g='110+70*sin(X/13+Y/17)':b='128+60*cos(X/19)*sin(Y/7)',scale=720:405,crop=640:360:x='8*t':y='22'", ())}


TALKER = ("A calm interview shot in a plain bright kitchen, soft daylight, sharp focus, the camera stands still. On the left, close to the camera, a middle-aged woman with short grey hair and a green shirt sits facing the camera, her head and shoulders large in the picture. "
          "On the right, a young man with a black beard and a white shirt sits facing the camera, silent, his mouth closed. The woman says calmly <d>[English] The lamp is still burning. Come in, the tea is hot.</d>")


def plant(fault, f, new, *more):
    """One known fault in a copy of a clip."""
    if fault == "changing-rate":   # every third picture of the second half is missing, the times stay
        ff("-i", f, "-vf", "select='lt(t,3)+gt(mod(n,3),0)'", "-fps_mode", "vfr", *X264, new)
    elif fault == "hdr":
        ff("-i", f, "-vf", "zscale=tin=bt709:pin=bt709:min=smpte170m:rin=tv:t=linear:p=bt2020:m=gbr:npl=203,format=gbrpf32le,zscale=t=smpte2084:m=bt2020nc:r=tv:npl=203,format=yuv420p10le", "-c:v", "libx265", "-crf", 12, "-x265-params", "log-level=error", "-color_primaries", "bt2020", "-color_trc", "smpte2084", "-colorspace", "bt2020nc", "-c:a", "copy", new)
    elif fault == "beeps":   # a tone at each hit of "hits"
        ff("-i", f, "-vf", PLANTS["hits"][0], "-af", f"aeval='0.4*sin(2*PI*900*t)*lt(mod(t-{more[0] if more else 0}+0.37*floor(t-{more[0] if more else 0}),1.0),0.08)*gte(t,{more[0] if more else 0})':c=same", *X264, new)
    elif fault == "late":   # the same sound, begun 1.234 s earlier than the camera
        ff("-i", f, "-vn", "-af", "atrim=start=1.234,asetpts=PTS-STARTPTS,volume=-5dB", new)
    elif fault == "event":   # 24 s of knocks at no regular times, as life sounds
        import numpy as np, wave
        g, x = np.random.default_rng(4), np.zeros(24 * 48000)
        for a in np.sort(g.uniform(0.2, 23.5, 70)):
            k = np.arange(int(48000 * g.uniform(0.08, 0.4))) / 48000
            i = int(a * 48000)
            x[i:i + len(k)] += (0.25 * np.convolve(g.normal(0, 1, len(k)), np.ones(40) / 6.3, "same") * np.exp(-g.uniform(9, 40) * k))[:len(x) - i]
        with wave.open(str(new), "wb") as w:
            w.setnchannels(1), w.setsampwidth(2), w.setframerate(48000), w.writeframes(((x + g.normal(0, 0.002, len(x))).clip(-1, 1) * 32767).astype("<i2").tobytes())
    elif fault == "own-clock":   # a recorder begun 0.3 s before, its clock 0.05% slow
        ff("-i", f, "-vn", "-af", "aresample=48000,asetrate=47976,aresample=48000,adelay=300:all=1", new)
    elif fault == "hiss":
        ff("-i", f, "-f", "lavfi", "-i", "anoisesrc=r=48000:a=0.02:seed=3", "-filter_complex", "[0:a][1:a]amix=2:duration=first:normalize=0[a]", "-map", "0:v", "-map", "[a]", "-c:v", "copy", *X264[6:], new)
    elif fault == "short-sound":   # ends a second before the picture
        ff("-i", f, "-c:v", "copy", "-af", "atrim=end=5", *X264[6:], new)
    elif fault in ("turn-a", "turn-b"):   # two microphones: a speaks 0 to 2 and 4 to 6 s, b 2 to 4 s; each hears the other softly
        on = "between(t,2,4)" if fault == "turn-b" else "not(between(t,2,4))"
        ff("-i", f, "-c:v", "copy", "-af", f"volume='if({on},1,0.1)':eval=frame", *X264[6:], new)
    elif fault == "dull":   # 24 s: a standing wall and soft hiss; from 6 to 9 and 15 to 18 s the clip itself, loud
        ff("-i", f, "-filter_complex", "[0:v]split=2[a][b];[0:a]asplit=2[c][d];[a]trim=0:3,setpts=PTS+6/TB[a2];[b]trim=3:6,setpts=PTS+12/TB[b2];color=0x305060:s=640x360:r=24:d=24[w];[w][a2]overlay=eof_action=pass[x];[x][b2]overlay=eof_action=pass[v];"
           "[c]atrim=0:3,adelay=6000:all=1[c2];[d]atrim=3:6,asetpts=PTS-STARTPTS,adelay=15000:all=1[d2];anoisesrc=r=48000:a=0.002:d=24[n];[n][c2][d2]amix=3:duration=first:normalize=0[s]", "-map", "[v]", "-map", "[s]", *X264, new)
    elif fault == "twice":   # one second, 1 to 2 s, comes again at 6 s
        ff("-i", f, "-i", f, "-filter_complex", "[0:v]settb=1/24[a];[1:v]trim=1:2,setpts=PTS-STARTPTS,settb=1/24[b];[a][b]concat=n=2:v=1[v]", "-map", "[v]", *X264, new)
    elif fault == "figure":   # a cut-out arm: a bar with a white hand
        from PIL import Image, ImageDraw
        im = Image.new("RGBA", (400, 400), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle((180, 60, 220, 360), 18, fill=(200, 120, 60, 255)), d.ellipse((190, 70, 210, 90), fill=(255, 255, 255, 255)), d.ellipse((190, 330, 210, 350), fill=(20, 40, 200, 255))
        im.save(new)
    elif fault in ("key-a", "key-b"):   # two key drawings: a figure on paper with its arm down, and up
        from PIL import Image, ImageDraw
        im = Image.new("RGB", (864, 480), (244, 240, 230))
        d, ink = ImageDraw.Draw(im), {"fill": (25, 25, 30), "width": 7}
        d.ellipse((380, 70, 480, 170), outline=(25, 25, 30), width=7), d.ellipse((408, 105, 418, 118), fill=(25, 25, 30)), d.ellipse((444, 105, 454, 118), fill=(25, 25, 30))
        d.line((430, 170, 430, 330), **ink), d.line((430, 330, 380, 440), **ink), d.line((430, 330, 480, 440), **ink), d.line((430, 205, 350, 290), **ink), d.line((40, 442, 820, 442), **ink)
        end = (540, 280) if fault == "key-a" else (560, 110)
        d.line((430, 205, *end), **ink), d.ellipse((end[0] - 16, end[1] - 16, end[0] + 16, end[1] + 16), fill=(190, 40, 40))
        im.save(new)
    elif fault == "test-verdict":   # stands in for a judge, says so, and only in a production that ops.py throws away
        import film, lib
        if not lib.trial() or not more or not more[0].startswith("t-"):
            raise EngineError("only for a trial production of ops.py: a real film needs a real verdict")
        _, _, cut, known = film.newest(more[0])
        Path(f"{cut}.verdict.json").write_text(json.dumps({"bytes": cut.stat().st_size, "edit": known["edit"], "before": [], "pass": True, "by": "ops.py trial", "test": "nobody has judged this film"}), "utf-8")
    elif fault in ("talker", "small-talker", "low-talker", "talker-still", "face-a", "face-b"):   # a person who does not exist, made once by our own model
        s = engine.STATE / "ops" / "talker.mp4"
        if not s.is_file():
            s.parent.mkdir(parents=True, exist_ok=True)
            media.main(["video", "make", "--seed", "11", "--seconds", "5", "--size", "864x480", "--text", TALKER, "--out", str(s.with_suffix("")), "--wait", "3600"])
        if fault == "talker":
            shutil.copyfile(s, new)
        elif fault == "small-talker":   # far away: the face is about 40 pixels high, and hurt by compression
            ff("-i", s, "-vf", "scale=432:240:flags=area,pad=864:480:216:120:0x808078", "-c:v", "libx264", "-crf", 33, "-pix_fmt", "yuv420p", "-c:a", "copy", new)
        elif fault == "low-talker":   # her face stands where captions stand
            ff("-i", s, "-vf", "crop=460:300:0:0,pad=640:480:90:180:0x808078", *X264, new)
        elif fault == "talker-still":
            ff("-ss", 0.1, "-i", s, "-frames:v", 1, new)
        else:   # face-a: the woman who speaks, face-b: the man beside her
            ff("-ss", 1, "-i", s, "-vf", f"crop=iw/2:ih:{'0' if fault == 'face-a' else 'iw/2'}:0", "-frames:v", 1, new)
    elif fault == "broken":   # the index lies: cut off in the middle
        b = Path(f).read_bytes()
        ff("-i", f, "-c", "copy", "-f", "mpegts", str(new) + ".ts")
        b = Path(str(new) + ".ts").read_bytes()
        Path(new).write_bytes(b[:len(b) // 3] + b[len(b) // 3 + 1000:]), Path(str(new) + ".ts").unlink()
    elif fault == "bad-srt":
        Path(new).write_text("1\n00:00:00,000 --> 00:00:00,500\nShort\n\n2\n00:00:01,000 --> 00:00:03,000\nOne\nTwo\nThree\n\n3\n00:00:03,042 --> 00:00:04,042\nThirty letters are far too many now\n\n4\n00:00:05,000 --> 00:00:06,500\nThis one is good.\n", "utf-8")
    elif fault == "words":
        t = [0.3, 0.6, 0.9, 1.3, 1.8, 2.1, 2.4, 2.8, 3.2]
        Path(new).write_text(json.dumps([[a, round(a + 0.25, 2), w] for a, w in zip(t, "The um lamp is is still burning uh bright.".split())]), "utf-8")
    elif fault == "retakes":   # the line begun twice
        Path(new).write_text(json.dumps([[round(0.3 + 0.4 * k, 2), round(0.6 + 0.4 * k, 2), w] for k, w in enumerate("The lamp is... The lamp is still burning.".split())]), "utf-8")
    elif fault == "over":   # a sound driven over full scale
        ff("-i", f, "-vn", "-af", f"volume={(more or ('24',))[0]}dB", "-c:a", "pcm_s16le", new)
    elif fault in PLANTS:
        vf, enc = PLANTS[fault]
        ff("-i", f, "-vf", vf, *X264[:4], *X264[6:], *enc, new)
    else:
        raise EngineError(f"no fault {fault}: {', '.join([*PLANTS, 'changing-rate', 'hdr', 'beeps', 'over', 'late', 'event', 'own-clock', 'hiss', 'short-sound', 'broken', 'bad-srt', 'words', 'retakes', 'turn-a', 'turn-b', 'dull', 'twice', 'figure', 'test-verdict', 'talker', 'small-talker', 'low-talker', 'talker-still', 'face-a', 'face-b', 'key-a', 'key-b'])}")


# ---- command line
def main(a):
    if len(a) >= 4 and a[0] == "plant" and Path(a[2]).is_file() and Path(a[2]).resolve() != Path(a[3]).resolve():
        plant(*a[1:])
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except EngineError as e:
        print("FAILED:", e)
        sys.exit(1)
