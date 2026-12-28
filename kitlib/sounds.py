"""sounds: more verbs for sound, speech, songs and music: repair, dynamics, space, loops, joining, mastering, scores.
Usage: python -X utf8 media.py <kind> <verb> <file...> [--out <path without suffix>] [options]     the door is media.py; media.py <kind> prints every verb
Files: writes <out>.<suffix>, nothing else: 24 bit where the format can, lowered when it would be over full scale. No model, no graphics card, unless the line says so.
Exit codes: those of media.py.
Sections: L44-199 in and out · L200-337 measuring · L338-403 moving in time · L404-671 editing · L672-876 dynamics · L877-1032 tone · L1033-1139 space ·
L1140-1349 repair · L1350-1484 time and pitch · L1485-1611 files · L1612-1685 checks · L1686-1986 made from nothing · L1987-2230 songs · L2231-2465 songs ·
L2466-2592 songs · L2593-2852 songs · L2853-3158 songs · L3159-3236 songs · L3237-3277 songs · L3278-3480 songs · L3481-3778 voices · L3779-3811 voices ·
L3812-4066 songs · L4067-4109 for clips.py"""
import contextlib, difflib, io, itertools, json, math, os, re, shutil, struct, subprocess, sys, tempfile
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import engine, media   # noqa: E402
from lib import No, patient   # noqa: E402
from media import EngineError, Graph, X264, ff, levels, probe   # noqa: E402

VERBS = {}
LONG = 1200   # seconds that verbs which hold the whole sound in memory take
F32 = ["-c:a", "pcm_f32le", "-rf64", "auto"]


def num(default=None, **k):
    return {"type": float, "default": default, **k}


def whole(default=None, **k):
    return {"type": int, "default": default, **k}


def verb(kind, name, use, what, options=None, files=1):
    """Puts a function into VERBS. files: how many it needs at least."""
    def put(do):
        def asked(o):
            if len(o.files) < files:
                raise EngineError(f"{kind} {name} {use}")
            return do(o)
        VERBS[(kind, name)] = (asked, use, what, options or {})
        return do
    return put


# ---- in and out: FFmpeg for any length, NumPy for what fits
def facts(f):
    """(samples a second, channels, seconds)"""
    p = probe(f)
    if not p["audio"]:
        raise EngineError(f"{Path(f).name} has no sound")
    return int(p["audio"]["sample_rate"]), int(p["audio"]["channels"]), float(p["audio"].get("duration") or p["seconds"])


@contextlib.contextmanager
def temp():
    with tempfile.TemporaryDirectory(prefix="sounds-", ignore_cleanup_errors=True) as d:
        yield Path(d)


def target(o, tail="", src=None):
    s = Path(src or (o.files or ["x.flac"])[0]).suffix.lower()
    return Path(f"{o.out}{tail}{s if s in ('.wav', '.flac', '.mp3') else '.flac'}")


def coding(out):
    return {".wav": ["-c:a", "pcm_s24le", "-rf64", "auto"], ".flac": ["-c:a", "flac", "-sample_fmt", "s32"], ".mp3": ["-b:a", "320k"]}.get(Path(out).suffix, [])


def top(f):
    """Highest sample in dB; over 0 is possible in a file of floats."""
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostdin", "-i", str(f), "-vn", "-af", "astats=measure_overall=Peak_level:measure_perchannel=none", "-f", "null", "-"], capture_output=True, text=True, encoding="utf-8", errors="replace").stderr
    m = re.search(r"Peak level dB: (-?[\d.]+|-?inf)", r)
    return -200.0 if not m or "inf" in m[1] else float(m[1])


def done(raw, out, src=None, say=()):
    """The last step of every verb: as loud as it came out, but never over full scale."""
    p, say = top(raw), list(say)
    if p > 60:
        raise EngineError("the sound came out broken: tell the owner of the kit which command it was")
    down = -1 - p if p > (-1.0 if out.suffix == ".mp3" else -0.1) else 0.0
    if down and p <= 0 and src and Path(src).suffix.lower() not in (".abc", ".mid") and p <= top(src) + 0.05:   # it came in like this: nothing got louder
        down = 0.0
    if down < -0.05:
        say.append(f"lowered by {-down:.1f} dB, it would have been cut off at the top")
    same = src and Path(src).suffix.lower() not in (".abc", ".mid") and abs(facts(raw)[2] - facts(src)[2]) < 0.02   # a new length: the note where the words end is wrong
    ff("-i", raw, *(["-i", src] if same else []), "-map", "0:a:0", "-map_metadata", 1 if same else -1, *(["-af", f"volume={down:.3f}dB"] if down else []), *coding(out), out)
    return {"files": [out], "say": say}


def run(o, chain, *inputs, tail="", say=(), before=()):
    """FFmpeg does it, piece by piece. chain: filters for the first file, or a graph that ends in [z]."""
    if o.files:
        facts(o.files[0])   # says it plainly when there is no sound
    with temp() as d:
        raw = d / "raw.wav"
        ff(*before, *(y for f in (inputs or o.files[:1]) for y in ("-i", f)), "-filter_complex", chain if "[z]" in chain else f"[0:a:0]{chain}[z]", "-map", "[z]", *F32, raw)
        return done(raw, target(o, tail), o.files[0] if o.files else None, say)


def load(f, rate=None, ch=None):
    """(samples x channels, rate)"""
    r, c, sec = facts(f)
    if c == 1 and ch == 2:   # FFmpeg would make it 3 dB softer
        x, r = load(f, rate, 1)
        return np.repeat(x, 2, 1), r
    if sec > LONG:
        raise EngineError(f"{Path(f).name} is {sec / 60:.0f} minutes long: {LONG // 60} at most here, cut it into parts (audio trim) and join them again")
    b = subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-i", str(f), "-map", "0:a:0", "-ar", str(rate or r), "-ac", str(ch or c), "-f", "f32le", "-"], capture_output=True).stdout
    x = np.frombuffer(b, np.float32).reshape(-1, ch or c).copy()
    if not len(x):
        raise EngineError(f"{Path(f).name} has no sound in it")
    return x, rate or r


def heard(x, f):
    """The same samples; an error when they are silent, where every guess would be made up."""
    if np.abs(x).max() < 1e-4:
        raise EngineError(f"{Path(f).name}: the sound is silent")
    return x


def pour(args, chunks):
    """Raw samples go into FFmpeg as they are made."""
    with tempfile.TemporaryFile() as err:
        p = subprocess.Popen(["ffmpeg", "-hide_banner", "-nostdin", "-v", "error", "-y", *map(str, args)], stdin=subprocess.PIPE, stderr=err)
        try:
            for c in chunks:
                p.stdin.write(np.ascontiguousarray(c, np.float32).tobytes())
        except (BrokenPipeError, OSError):   # it has read enough, or it has failed: the end code tells
            pass
        with contextlib.suppress(OSError):
            p.stdin.close()
        if p.wait():
            err.seek(0)
            raise EngineError("ffmpeg: " + err.read().decode("utf-8", "replace").strip()[-600:])


def store(o, x, rate, tail="", say=(), out=None):
    x = x[:, None] if x.ndim == 1 else x
    if not np.isfinite(x).all():
        raise EngineError("the sound came out broken: is the source damaged?")
    with temp() as d:
        raw = d / "raw.wav"
        pour(["-f", "f32le", "-ar", rate, "-ac", x.shape[1], "-i", "pipe:0", *F32, raw], (x[i:i + (1 << 20)] for i in range(0, len(x), 1 << 20)))
        return done(raw, out or target(o, tail), o.files[0] if o.files else None, say)


def shaped(o, gain, chain="[0:a:0][1:a]amultiply[z]", tail="", say=(), src=None):
    """Multiplies the sound with a curve that is made while it runs: exact to the sample, any length. gain(seconds) gives one factor for each."""
    src = src or o.files[0]
    rate, ch, sec = facts(src)
    n = int((sec + 1) * rate)

    def curve():
        for i in range(0, n, 1 << 19):
            yield np.repeat(np.asarray(gain(np.arange(i, min(i + (1 << 19), n)) / rate), np.float32)[:, None], ch, 1)
    layout = media.probe(src)["audio"].get("channel_layout") or {1: "mono", 2: "stereo"}.get(ch, f"{ch}c")
    with temp() as d:
        raw = d / "raw.wav"
        pour(["-i", src, "-f", "f32le", "-ar", rate, "-ac", ch, "-channel_layout", layout, "-i", "pipe:0", "-filter_complex", chain, "-map", "[z]", *F32, raw], curve())
        return done(raw, target(o, tail), src, say)


def steps(points):
    """A curve through (second, dB)."""
    t, g = zip(*points)
    return lambda s: 10 ** (np.interp(s, t, g) / 20)


def ab(o, sec, what="part"):
    """--from and --to inside the sound."""
    a, b = o.start or 0.0, sec if o.end is None else o.end
    if not 0 <= a < b or a >= sec:
        raise EngineError(f"--from {a:g} --to {b:g}: no {what} of a sound of {sec:.2f} s")
    return a, min(b, sec)


SPAN = {"--from": num(dest="start"), "--to": num(dest="end")}


def numbers(text, name, n=None):
    try:
        out = [float(x) for x in str(text).split(",")]
    except ValueError:
        raise EngineError(f"{name} takes numbers with commas, not {text}") from None
    if n and len(out) != n:
        raise EngineError(f"{name} needs {n} numbers, one for each file, here are {len(out)}")
    return out


def two(i, more=""):
    """Input i as 48 kHz stereo. One channel becomes two equal ones: FFmpeg's own way makes it 3 dB softer."""
    return f"[{i[0]}:a:0]aresample=48000,{'pan=stereo|c0=c0|c1=c0,' if i[1] == 1 else ''}aformat=channel_layouts=stereo{',' + more if more else ''}"


def pairs(files):
    return [(k, facts(f)[1]) for k, f in enumerate(files)]


# ---- measuring: loudness by time, where speech is, spectrum, pitch
def dbs(x):
    return 20 * np.log10(np.maximum(x, 1e-10))


def frames(f, ms=10, af="anull"):
    """(rms, peak) for each 10 ms, read piece by piece."""
    rate, ch, _ = facts(f)
    n = max(1, round(rate * ms / 1000))
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-nostdin", "-i", str(f), "-map", "0:a:0", "-af", af, "-ar", str(rate), "-f", "f32le", "-"], stdout=subprocess.PIPE)
    a, b = [], []
    while c := p.stdout.read(n * ch * 4 * 2000):
        x = np.frombuffer(c[:len(c) // 4 * 4], np.float32)
        x = np.pad(x, (0, -len(x) % (n * ch))).reshape(-1, n, ch)
        a.append(np.sqrt((x.astype(float) ** 2).mean((1, 2)))), b.append(np.abs(x).max((1, 2)))
    p.wait()
    if not a:
        raise EngineError(f"{Path(f).name} has no sound in it")
    return np.concatenate(a), np.concatenate(b)


def smooth(x, n):
    n = max(1, int(n))
    return np.convolve(np.pad(x, (n // 2, n - 1 - n // 2), "edge"), np.ones(n) / n, "valid") if n > 1 else x


def runs(on, step=0.01):
    """[(from, to)] in seconds where it is true."""
    e = np.flatnonzero(np.diff(np.concatenate([[0], on.astype(int), [0]])))
    return [(a * step, b * step) for a, b in zip(e[::2], e[1::2])]


def spoken(f, gap=0.35, least=0.06, need=True):
    """[(from, to)] where somebody speaks: the band of speech stands out from the quiet between."""
    v = dbs(np.sqrt(smooth(frames(f, 10, "highpass=f=200,lowpass=f=4000")[0] ** 2, 3)))
    loud, floor = np.percentile(v, 95), np.percentile(v, 10)
    if loud < -65:
        if need:
            raise EngineError(f"{Path(f).name}: nothing is heard in it")
        return []
    out = []
    for a, b in runs(v > max(loud - 30, min(floor + 8, loud - 12))):
        if out and a - out[-1][1] < gap:
            out[-1] = (out[-1][0], b)
        elif b - a >= least or out and a - out[-1][1] < gap:
            out.append((a, b))
    return out


def power(x, n=8192, pick=None):
    """Mean power spectrum of all channels; pick: only these starts."""
    x = np.pad(x, ((0, max(0, n - len(x))), (0, 0)))
    at = np.arange(0, len(x) - n + 1, n // 2) if pick is None else pick
    w = np.hanning(n)
    s = sum((np.abs(np.fft.rfft(x[i:i + n] * w[:, None], axis=0)) ** 2).mean(1) for i in at)
    return s / len(at) / (w ** 2).sum()


def thirds(p, rate, lo=40, hi=16000):
    """(middle pitches, dB) in thirds of an octave."""
    hz, mid = np.linspace(0, rate / 2, len(p)), []
    k = lo
    while k <= min(hi, rate / 2.3):
        mid.append(k)
        k *= 2 ** (1 / 3)
    mid = np.array(mid)
    return mid, np.array([10 * np.log10(max(1e-20, p[(hz >= m / 2 ** (1 / 6)) & (hz < m * 2 ** (1 / 6))].mean() if ((hz >= m / 2 ** (1 / 6)) & (hz < m * 2 ** (1 / 6))).any() else np.interp(m, hz, p))) for m in mid])


def conv(x, h):
    """Each channel folded with h (one curve, or one for each channel), in blocks."""
    h = h[:, None] if h.ndim == 1 else h
    n = 1 << max(12, math.ceil(math.log2(2 * len(h))))
    step, H = n - len(h) + 1, np.fft.rfft(h, n, axis=0)
    y = np.zeros((len(x) + len(h) - 1, x.shape[1]), np.float32)
    for i in range(0, len(x), step):
        z = np.fft.irfft(np.fft.rfft(x[i:i + step], n, axis=0) * H, n, axis=0)[:len(y) - i]
        y[i:i + len(z)] += z
    return y


def fir(x, rate, hz, db, taps=4095):
    """A filter without shift in time from a curve of dB by pitch."""
    g = 10 ** (np.interp(np.linspace(0, rate / 2, taps // 2 + 1), hz, db) / 20)
    h = np.roll(np.fft.irfft(g, taps), taps // 2) * np.blackman(taps)
    return conv(x, h)[taps // 2:taps // 2 + len(x)]


def spectral(x, change, n=2048, over=4):
    """The sound as a moving spectrum: change(S, first) gets frames x channels x pitches and gives them back; frame k stands around sample k * n / over - n / 2."""
    hop, L, ch = n // over, len(x), x.shape[1]
    w = np.sqrt(0.5 - 0.5 * np.cos(2 * np.pi * np.arange(n) / n)).astype(np.float32)
    x = np.pad(x, ((n, 2 * n), (0, 0)))
    y, k = np.zeros_like(x), (L + n) // hop + 1
    v = np.lib.stride_tricks.sliding_window_view(x, n, axis=0)
    for i in range(0, k, 512):
        m = min(512, k - i)
        z = np.fft.irfft(change(np.fft.rfft(v[i * hop:(i + m - 1) * hop + 1:hop] * w, axis=-1), i), n, axis=-1) * w
        for j in range(min(over, m)):
            b = z[j::over].transpose(0, 2, 1).reshape(-1, ch)
            y[(i + j) * hop:(i + j) * hop + len(b)] += b
    return y[n:n + L] / (over / 2)


def pitches(x, rate, lo=60, hi=1100, hop=0.01):
    """The sung or spoken pitch every 10 ms in hertz, 0 where there is none (the YIN way)."""
    x = x.mean(1)
    r = 16000
    x = np.interp(np.arange(0, len(x) / rate, 1 / r), np.arange(len(x)) / rate, fir(x[:, None], rate, [0, 6000, 7500, rate / 2], [0, 0, -80, -80], 255)[:, 0]) if rate != r else x
    w, far, h = int(0.032 * r), int(r / lo) + 2, int(hop * r)
    p = np.pad(x, (w // 2 + far // 2, w + far))
    at, out = np.arange(0, len(x), h), []
    loud = 0.0
    for i in range(0, len(at), 2000):
        s = np.lib.stride_tricks.sliding_window_view(p, w + far)[at[i:i + 2000]].astype(float)
        n = 1 << math.ceil(math.log2(2 * w + far))
        r_ = np.fft.irfft(np.conj(np.fft.rfft(s[:, :w], n)) * np.fft.rfft(s, n), n)[:, :far]
        e = np.cumsum(np.pad(s ** 2, ((0, 0), (1, 0))), 1)
        d = np.maximum(e[:, w:w + 1] + e[:, w:w + far] - e[:, :far] - 2 * r_, 0)
        c = np.ones_like(d)
        c[:, 1:] = d[:, 1:] * np.arange(1, far) / np.maximum(np.cumsum(d[:, 1:], 1), 1e-12)
        first = int(r / hi)
        for row, en in zip(c, e[:, w] / w):
            low = np.flatnonzero((row[first:-1] < 0.12) & (row[first:-1] <= row[first + 1:]) & (row[first:-1] <= row[first - 1:-2]))
            t = first + (low[0] if len(low) else row[first:-1].argmin())
            q = 0.0
            if row[t] < 0.3 and 0 < t < far - 1:
                a, b, g = row[t - 1], row[t], row[t + 1]
                q = r / (t + (0.5 * (a - g) / (a - 2 * b + g) if a - 2 * b + g > 1e-9 else 0))
            out.append((q, en))
    out = np.array(out)
    f, loud = out[:, 0], out[:, 1]
    f[loud < max(np.percentile(loud, 95) * 1e-4, 1e-9)] = 0   # 40 dB under the loud ones, or silent
    k = np.pad(f, 2, "edge")
    m = np.median(np.lib.stride_tricks.sliding_window_view(k, 5), 1)
    return np.where((m > 0) & (np.abs(np.log2(np.maximum(f, 1) / np.maximum(m, 1))) > 0.3), m, np.where(m == 0, 0, f))   # a single jump by an octave is an error


# ---- moving in time: reading at any place, stretching, pieces joined
def read(x, at):
    """The sound at places between the samples, silence outside: a smooth curve through four samples."""
    x = np.pad(x, ((2, 3), (0, 0)))
    at = np.clip(np.asarray(at) + 2, 1, len(x) - 3)
    i = at.astype(np.int64)
    t = (at - i)[:, None].astype(np.float32)
    a, b, c, d = x[i - 1], x[i], x[i + 1], x[i + 2]
    return b + 0.5 * t * (c - a + t * (2 * a - 5 * b + 4 * c - d + t * (3 * (b - c) + d - a)))


def wobble(x, rate, *waves):
    """Pitch that sways, (hertz, depth in seconds) each. FFmpeg's vibrato starts with rubbish from memory: now and then a bang."""
    t = np.arange(len(x), dtype=float)
    at = t.copy()
    for hz, deep in waves:
        at -= deep * rate * (1 - np.cos(2 * np.pi * hz * t / rate)) / 2
    return read(x, at)


def stretch(x, rate, src, dst, size=0.05):
    """The sound with src seconds moved to dst seconds, the pitch stays: overlapping pieces, each laid where it goes on best."""
    n = int(size * rate) // 2 * 2
    hop, seek, L = n // 2, n // 4, int(round(dst[-1] * rate))
    want = np.interp(np.arange(0, L + n, hop) / rate, dst, src) * rate
    p = np.pad(x, ((n, 3 * n), (0, 0)))
    m = p.mean(1)[::4]
    w = (0.5 - 0.5 * np.cos(2 * np.pi * np.arange(n) / n)).astype(np.float32)[:, None]
    y, last = np.zeros((L + 3 * n, x.shape[1]), np.float32), None
    for k, c in enumerate(want):
        s = int(min(max(c, -hop), len(x) + hop)) + n - hop
        if last is not None:
            go = last + hop
            if abs(go - s) > 3:
                t = m[go // 4:(go + n) // 4]
                a = max(0, (s - seek) // 4)
                area = m[a:(s + seek + n) // 4]
                if len(t) and len(area) > len(t):
                    v = np.correlate(area, t, "valid")
                    e = np.cumsum(np.pad(area.astype(float) ** 2, (1, 0)))
                    v = v / np.sqrt(e[len(t):] - e[:-len(t)] + 1e-6)
                    s = (a + int(v.argmax())) * 4
            else:
                s = go
        s = min(max(s, 0), len(p) - n)
        y[k * hop:k * hop + n] += p[s:s + n] * w
        last = s
    return y[hop:hop + L]


def joined(parts, rate, fade=0.01):
    """[(sound, from, to)] one after the other. Each begins a little early over the end of the one before, so nothing gets longer or shorter."""
    f, out = max(2, int(fade * rate)), []
    r = (np.arange(f) / f * np.pi / 2)[:, None].astype(np.float32)
    for k, (x, a, b) in enumerate(parts):
        i, j = int(round(a * rate)), int(round(b * rate))
        out.append(x[max(i, 0):j].copy())
        if k and len(out[-2]) >= f:
            lead = x[max(i - f, 0):max(i, 0)]
            lead = np.pad(lead, ((f - len(lead), 0), (0, 0)))
            e = out[-2][-f:]
            alike = float((e * lead).sum()) / (math.sqrt(float((e ** 2).sum() * (lead ** 2).sum())) + 1e-12)
            out[-2][-f:] = e * np.cos(r) + lead * np.sin(r) if alike < 0.7 else e * np.cos(r) ** 2 + lead * np.sin(r) ** 2   # the same sound on both sides: a straight fade, else it swells
    return np.concatenate(out)


# ---- editing: cut, join, insert, place, split
def same_sound(f, a, b, n=0.02):
    """Do 20 ms around two seconds of a file run in step?"""
    get = lambda t: np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-ss", str(max(0, t - n / 2)), "-t", str(n), "-i", str(f), "-map", "0:a:0", "-ac", "1", "-f", "f32le", "-"], capture_output=True).stdout, np.float32)
    x, y = get(a), get(b)
    m = min(len(x), len(y))
    return m > 8 and float((x[:m] * y[:m]).sum()) > 0.6 * math.sqrt(float((x[:m] ** 2).sum() * (y[:m] ** 2).sum())) > 0


@verb("audio", "cut", "F --from s --to s", "takes a passage out of the middle and closes the gap", SPAN)
def cut(o):
    rate, _, sec = facts(o.files[0])
    a, b = ab(o, sec, "passage")
    if a < 0.02 or b > sec - 0.02:
        raise EngineError("that is the start or the end: audio trim --from or --to does it")
    e = 0.005
    curve_ = "tri" if same_sound(o.files[0], a, b) else "qsin"   # equal power would swell where both sides are the same tone
    return run(o, f"[0:a:0]asplit[a][b];[a]atrim=0:{a + e:.6f}[x];[b]atrim={b - e:.6f},asetpts=PTS-STARTPTS[y];[x][y]acrossfade=ns={round(2 * e * rate)}:c1={curve_}:c2={curve_}[z]", say=[f"{sec:.2f} s -> {sec - b + a:.2f} s"])


@verb("audio", "crossfade", "A B [C ...] [--seconds 1]", "joins files, each fades into the next, equally loud all the way", {"--seconds": num(1.0)}, files=2)
def crossfade(o):
    n = [facts(f)[2] for f in o.files]
    if not 0 < o.seconds <= min(n) / 2:
        raise EngineError(f"--seconds up to {min(n) / 2:.2f}: half of the shortest file")
    g = ";".join(two(i) + f"[a{i[0]}]" for i in pairs(o.files))
    for k in range(1, len(n)):
        g += f";[{'a0' if k == 1 else f'x{k - 1}'}][a{k}]acrossfade=ns={round(o.seconds * 48000)}:c1=qsin:c2=qsin[{'z' if k == len(n) - 1 else f'x{k}'}]"
    return run(o, g, *o.files)


@verb("audio", "insert", "F SOUND --at s", "puts a sound into the middle of another, which goes on after it", {"--at": num(required=True)}, files=2)
def insert(o):
    a, b = pairs(o.files[:2])
    sec, e = facts(o.files[0])[2], 0.01
    if not e < o.at < sec - e:
        raise EngineError(f"--at between 0 and {sec:.2f}; before or after the sound: audio join")
    fade = f"acrossfade=ns={round(e * 48000)}:c1=qsin:c2=qsin"
    return run(o, f"{two(a)},asplit[a][b];[a]atrim=0:{o.at + e:.6f}[x];[b]atrim={o.at - e:.6f},asetpts=PTS-STARTPTS[y];{two(b)}[s];[x][s]{fade}[p];[p][y]{fade}[z]", *o.files[:2])


def side(p):
    """Filter that moves a stereo sound to -100 (left) to 100 (right) with the same power; both channels stay in it."""
    if not -100 <= p <= 100:
        raise EngineError("a side is -100 (left) to 100 (right)")
    s, c = math.sin(abs(p) / 100 * math.pi / 2), math.cos(abs(p) / 100 * math.pi / 2)
    k = 1 / math.sqrt(1 + s * s)
    near, far = f"{k:.5f}*c{{0}}+{k * s:.5f}*c{{1}}", f"{c:.5f}*c{{1}}"
    l, r = (near.format(0, 1), far.format(0, 1)) if p <= 0 else (far.format(1, 0), near.format(1, 0))
    return f"pan=stereo|c0={l}|c1={r}"


@verb("audio", "place", "BED SOUND [SOUND ...] --at 0.5,2.5 [--gains 0,-6] [--pan=-50,50]", "lays sounds over a bed, each from its own second on, with its loudness and side", {"--at": {"required": True}, "--gains": {}, "--pan": {}}, files=2)
def place(o):
    n = len(o.files) - 1
    at, db, pan = numbers(o.at, "--at", n), numbers(o.gains or ",".join("0" * n), "--gains", n), numbers(o.pan or ",".join("0" * n), "--pan", n)
    if min(at) < 0:
        raise EngineError("--at counts from the start of the bed, never under 0")
    p = pairs(o.files)
    g = two(p[0]) + "[a0];" + "".join(two(i, f"volume={d}dB,{side(x)},adelay={round(t * 48000)}S:all=1") + f"[a{i[0]}];" for i, t, d, x in zip(p[1:], at, db, pan))
    return run(o, g + "".join(f"[a{k}]" for k in range(n + 1)) + f"amix=inputs={n + 1}:duration=longest:normalize=0[z]", *o.files)


@verb("audio", "loop", "F --seconds N [--cross 1]", "a bed or ambience of any length without a seam; it can also be looped again", {"--seconds": num(required=True), "--cross": num(1.0)})
def loop(o):
    rate, _, sec = facts(o.files[0])
    c = min(o.cross, sec / 3)
    if o.seconds <= 0 or c <= 0:
        raise EngineError("--seconds and --cross over 0")
    k = max(1, math.ceil(o.seconds / (sec - c) - 1e-9))
    n, m = round(o.seconds / k * rate), max(2, round(min(c, o.seconds / k / 2) * rate))
    if m >= n:
        raise EngineError("too short for a loop")
    g = f"[0:a:0]asetnsamples=1024,asplit=3[a][b][c];[a]atrim=start_sample={n}:end_sample={n + m},asetpts=PTS-STARTPTS[t];[b]atrim=end_sample={m}[h];[c]atrim=start_sample={m}:end_sample={n},asetpts=PTS-STARTPTS[r];"
    g += f"[t][h]acrossfade=ns={m}:c1=qsin:c2=qsin[x];[x][r]concat=n=2:v=0:a=1,aloop=loop={k - 1}:size={n},atrim=end_sample={round(o.seconds * rate)}[z]"
    return run(o, g, say=[f"{k} times {n / rate:.2f} s, the seams faded over {m / rate:.2f} s"])


@verb("audio", "split", "F [--pause 0.5] [--keep 0.1]", "one file for each phrase, parted at the pauses", {"--pause": num(0.5), "--keep": num(0.1)})
def split(o):
    _, _, sec = facts(o.files[0])
    s = spoken(o.files[0], o.pause)
    files = []
    for k, (a, b) in enumerate(s, 1):
        a, b = max(0, a - min(o.keep, o.pause / 2)), min(sec, b + min(o.keep, o.pause / 2))
        files += run(o, f"atrim={a:.4f}:{b:.4f},asetpts=PTS-STARTPTS,afade=t=in:d=0.005,afade=t=out:st={b - a - 0.01:.4f}:d=0.01", tail=f"-{k:02}")["files"]
    return {"files": files, "say": [f"{len(s)} phrases: " + ", ".join(f"{a:.2f}-{b:.2f}" for a, b in s[:12])]}


@verb("audio", "trim-ends", "F [--keep 0.03] [--under dB]", "takes the silence off both ends, pauses inside stay", {"--keep": num(0.03), "--under": num()})
def trim_ends(o):
    v = dbs(frames(o.files[0], 5)[1])
    loud, floor = v.max(), np.percentile(v, 5)
    under = o.under if o.under is not None else max(loud - 45, min(floor + 10, loud - 20))   # over the hiss of the room, under the softest breath
    on = np.flatnonzero(v > under)
    if loud < -80 or not len(on):
        raise EngineError("the sound is silent")
    a, b = max(0.0, on[0] * 0.005 - o.keep), min(facts(o.files[0])[2], (on[-1] + 1) * 0.005 + o.keep)
    return run(o, f"atrim={a:.4f}:{b:.4f},asetpts=PTS-STARTPTS,afade=t=in:d=0.005,afade=t=out:st={max(b - a - 0.01, 0):.4f}:d=0.01", say=[f"{a:.2f} s off the start, {facts(o.files[0])[2] - b:.2f} s off the end"])


@verb("audio", "pad", "F [--before s] [--after s] [--seconds N]", "adds silence before, after, or up to an exact length", {"--before": num(0.0), "--after": num(0.0), "--seconds": num()})
def pad(o):
    sec = facts(o.files[0])[2]
    n = o.seconds if o.seconds else sec + o.before + o.after
    if min(o.before, o.after) < 0 or n < sec + o.before - 1e-3:
        raise EngineError(f"the sound is {sec:.2f} s, longer than that: audio trim makes it shorter")
    return run(o, f"adelay={o.before * 1000:.3f}:all=1,apad,atrim=0:{n:.6f}")


@verb("audio", "mute", "F --from s --to s [--bleep]", "silence, or a tone, over a passage; the length stays", {**SPAN, "--bleep": {"action": "store_true"}})
def mute(o):
    rate, ch, sec = facts(o.files[0])
    a, b = ab(o, sec, "passage")
    r = lambda t: np.clip(np.maximum((a - t) / 0.005, (t - b) / 0.005), 0, 1)
    if not o.bleep:
        return shaped(o, r)
    v = np.sqrt((frames(o.files[0])[0][int(a * 100):max(int(b * 100), int(a * 100) + 1)] ** 2).mean()) * 1.414
    tone = "|".join([f"{min(max(v, 0.02), 0.5):.5f}*sin(2*PI*1000*t)"] * ch)
    return shaped(o, r, f"[0:a:0][1:a]amultiply[m];aevalsrc=exprs='{tone}':s={rate}:d={b - a:.5f},afade=t=in:d=0.005,afade=t=out:st={max(b - a - 0.005, 0):.5f}:d=0.005,adelay={round(a * rate)}S:all=1[t];[m][t]amix=inputs=2:duration=first:normalize=0[z]")


@verb("audio", "reverse", "F", "plays it backwards")
def reverse(o):
    x, rate = load(o.files[0])
    return store(o, x[::-1], rate)


def onset(f, k=20):
    """Where the sound begins, in seconds."""
    v = dbs(frames(f, 2)[1])
    on = np.flatnonzero(v > max(v.max() - k, np.percentile(v, 5) + 10 if np.percentile(v, 5) < v.max() - 30 else -99))
    if v.max() < -70 or not len(on):
        raise EngineError(f"{Path(f).name}: nothing is heard in it")
    return on[0] * 0.002


def dying(rate, sec, ch, seed=5):
    """The echo of a room: noise that is 60 dB lower after sec."""
    t = np.arange(int(sec * rate)) / rate
    h = np.random.default_rng(seed).normal(0, 1, (len(t), ch)) * (np.exp(-6.9 / sec * t) * np.minimum(t / 0.004, 1))[:, None]
    return fir(h.astype(np.float32), rate, [0, 100, 200, 5000, 9000, rate / 2], [-60, -30, 0, 0, -18, -40], 511)


@verb("audio", "swell", "F [--seconds 1.5] [--db -6]", "its echo rises backwards before it begins, as before a blow or a ghost's word", {"--seconds": num(1.5), "--db": num(-6.0)})
def swell(o):
    x, rate = load(o.files[0])
    a, n = int(onset(o.files[0]) * rate), int(o.seconds * rate)
    head = x[a:a + int(0.35 * rate)] * np.linspace(1, 0, len(x[a:a + int(0.35 * rate)]))[:, None]
    w = conv(head[::-1], dying(rate, o.seconds, x.shape[1]))[::-1]   # ends where the head ends
    w = w[-(n + len(head)):]
    w[-len(head):] *= np.linspace(1, 0, len(head))[:, None] ** 2
    y = np.concatenate([np.zeros((n, x.shape[1]), np.float32), x])
    w *= 10 ** (o.db / 20) * np.sqrt((head ** 2).mean()) / (np.sqrt((w[-len(head) - rate // 5:-len(head)] ** 2).mean()) + 1e-9)
    y[a + n + len(head) - len(w):a + n + len(head)] += w
    return store(o, y.astype(np.float32), rate, say=[f"the sound now begins at {a / rate + o.seconds:.2f} s"])


@verb("audio", "curve", "F --points 0:0,2:-12,4:0", "loudness that changes along points, second:dB, straight lines between", {"--points": {"required": True}})
def curve(o):
    m = [re.fullmatch(r"([\d.]+):([+-]?[\d.]+)", p.strip()) for p in o.points.split(",")]
    if not all(m):
        raise EngineError("--points is written 0:0,2:-12,4:0, second and dB")
    p = sorted((float(x[1]), float(x[2])) for x in m)
    return shaped(o, steps(p))


def lag(a, b, rate, most):
    """How many samples b lies later than a: highest agreement of the two curves."""
    n = 1 << math.ceil(math.log2(len(a) + len(b)))
    c = np.fft.irfft(np.fft.rfft(b, n) * np.conj(np.fft.rfft(a, n)), n)
    c = np.concatenate([c[-most:], c[:most + 1]])
    k = int(c.argmax())
    return k - most, float(c[k] / (math.sqrt(float((a.astype(float) ** 2).sum() * (b.astype(float) ** 2).sum())) + 1e-12))


def later(f, ref):
    """(seconds f lies later than ref, how alike 0 to 1): by loudness first, then to the sample."""
    va, vb = (lambda v: v - v.mean())(smooth(frames(ref, 1)[0], 5)), (lambda v: v - v.mean())(smooth(frames(f, 1)[0], 5))
    most = max(len(va), len(vb)) - 1
    k, sure = lag(va, vb, 1000, most)
    x, y = (load(g, 48000, 1)[0][:, 0] for g in (ref, f))
    i = int(max(range(0, max(1, len(va) - 1000), 500), key=lambda i: float(np.abs(va[i:i + 5000]).sum()) if 0 <= i + k < len(vb) - 100 else -1)) * 48
    a = x[i:i + 48000 * 5]
    j = i + k * 48 - 2400
    b = y[max(j, 0):max(j, 0) + len(a) + 4800]
    m, fine = lag(a, b, 48000, 4800)
    if fine < 0.3:
        return k / 1000, sure
    return (max(j, 0) + m - i) / 48000, max(sure, fine)


@verb("audio", "align", "F --to REF", "moves a recording so that it is in step with another of the same event", {"--to": {"required": True, "dest": "ref"}})
def align(o):
    t, sure = later(o.files[0], o.ref)
    if sure < 0.3:
        raise EngineError(f"the two sounds are not of the same event (alike {sure:.0%})")
    r = run(o, f"atrim={t:.6f},asetpts=PTS-STARTPTS" if t > 0 else f"adelay={round(-t * facts(o.files[0])[0])}S:all=1")
    return {**r, "say": [f"it lay {abs(t):.3f} s too {'late' if t > 0 else 'early'}, alike {sure:.0%}", *r["say"]]}


@verb("audio", "batch", 'F ... --do "gain --db -6"', "the same audio verb for many files; --out is the folder", {"--do": {"required": True}})
def batch(o):
    import shlex
    d, w = Path(o.out), shlex.split(o.do)
    d.mkdir(parents=True, exist_ok=True)
    if len({Path(f).stem for f in o.files}) < len(o.files):
        raise EngineError("two files have the same name: they would write over each other")
    for f in o.files:
        with contextlib.redirect_stdout(io.StringIO()) if len(o.files) > 20 else contextlib.nullcontext():
            media.main(["audio", w[0], f, *w[1:], "--out", str(d / Path(f).stem)])
    return {"files": sorted(d.iterdir())}


@verb("audio", "erase", "F --from s --to s --low Hz --high Hz", "takes a noise out of one box in time and pitch (a phone ring behind speech)", {**SPAN, "--low": num(required=True), "--high": num(required=True)})
def erase(o):
    x, rate = load(o.files[0])
    a, b = ab(o, len(x) / rate, "passage")
    n, hop = 2048, 512
    i, j = int(o.low / rate * n), math.ceil(o.high / rate * n) + 1
    if not 0 <= o.low < o.high <= rate / 2:
        raise EngineError(f"--low under --high, up to {rate // 2}")
    k = lambda t: (t * rate + n / 2) / hop
    lo, hi = int(k(a)) - 2, math.ceil(k(b)) + 2
    v, near = np.lib.stride_tricks.sliding_window_view(np.pad(x, ((n, 2 * n), (0, 0))), n, axis=0), []
    for r in (range(max(0, lo - 10), max(1, lo)), range(hi, min(hi + 10, (len(x) + n) // hop))):   # what stands in the same pitches just before and after
        if len(r):
            near.append(np.median(np.abs(np.fft.rfft(v[[q * hop for q in r]] * np.sqrt(np.hanning(n)), axis=-1)[..., i:j]), axis=0))
    level = np.mean(near, 0)

    def change(S, first):
        for q in range(max(lo, first), min(hi, first + len(S))):
            m = np.abs(S[q - first, :, i:j])
            S[q - first, :, i:j] *= np.minimum(1, level / (m + 1e-9))
        return S
    return store(o, spectral(x, change, n), rate)


@verb("audio", "room-tone", "F [--seconds 10] [--from s --to s]", "new room tone that sounds like the pauses of a recording, to lay under cuts", {"--seconds": num(10.0), **SPAN})
def room_tone(o):
    x, rate = load(o.files[0])
    n = 4096
    at = np.arange(0, len(x) - n + 1, n // 4)
    if o.start is not None or o.end is not None:
        a, b = ab(o, len(x) / rate, "pause")
        at = at[(at >= a * rate) & (at + n <= b * rate)]
    if not len(at):
        raise EngineError("too short: 0.1 s of pause at least")
    v = np.array([float((x[i:i + n].astype(float) ** 2).mean()) for i in at])
    at = at[v <= max(np.sort(v)[: max(1, len(v) // 10)].max() * 1.6, 0)] if o.start is None and o.end is None else at
    level = dbs(math.sqrt(float(np.mean([(x[i:i + n].astype(float) ** 2).mean() for i in at]))))
    if level < -90:
        raise EngineError("the pauses are digital silence: there is no room in them. Take another recording, or audio tone --what pink --db -60")
    w = np.sqrt(np.hanning(n))
    S = np.stack([np.fft.rfft(x[i:i + n] * w[:, None], axis=0) for i in at])
    C = np.einsum("tfa,tfb->fab", S, S.conj()).real / len(at)   # both sides as alike as they are in the room
    C = np.stack([smooth(C[:, a, b], 5) for a in range(C.shape[1]) for b in range(C.shape[1])], -1).reshape(C.shape)
    val, vec = np.linalg.eigh(C)
    root = vec * np.sqrt(np.maximum(val, 0))[:, None, :]
    g, L, hop = np.random.default_rng(7), int(o.seconds * rate), n // 2
    y = np.zeros((L + 2 * n, x.shape[1]), np.float32)
    for i in range(0, L + n, hop):
        z = (g.normal(size=(n // 2 + 1, C.shape[1])) + 1j * g.normal(size=(n // 2 + 1, C.shape[1]))) / math.sqrt(2)
        y[i:i + n] += np.fft.irfft(np.einsum("fab,fb->fa", root, z), n, axis=0) * w[:, None]
    y = y[hop:hop + L]
    return store(o, y * 10 ** ((level - dbs(math.sqrt(float((y ** 2).mean())))) / 20), rate, say=[f"level {level:.1f} dB, as in the pauses"])


# ---- dynamics: compressor, limiter, gate, voice chain, ducking
PRESS = {"voice": (0, 3, 6, 120), "music": (2, 2, 30, 250), "hard": (-6, 8, 2, 60)}   # dB over the file's own loudness, ratio, attack, release


def press(kind, lufs, at=None, ratio=None, attack=None, release=None, makeup=0.0):
    if kind not in PRESS:
        raise EngineError("--what " + ", ".join(PRESS))
    t, r, a, s = PRESS[kind]
    t = min(0.0, max(-60.0, lufs + t if at is None else at))
    return t, f"acompressor=threshold={10 ** (t / 20):.6f}:ratio={ratio or r}:attack={attack or a}:release={release or s}:makeup={10 ** (max(0, makeup) / 20):.4f}:knee=2:detection=rms"


@verb("audio", "compress", "F [--what voice|music|hard] [--at dB] [--ratio 4] [--attack ms] [--release ms] [--makeup dB]", "loud parts down, soft ones stay; without --at it starts from the file's own loudness",
      {"--what": {"default": "voice"}, "--at": num(), "--ratio": num(), "--attack": num(), "--release": num(), "--makeup": num(0.0)})
def compress(o):
    t, c = press(o.what, levels(o.files[0])["lufs"], o.at, o.ratio, o.attack, o.release, o.makeup)
    return run(o, c, say=[f"works over {t:.1f} dB"])


@verb("audio", "multiband", "F [--ratio 3] [--at dB]", "a compressor for lows, middle and highs each on its own", {"--ratio": num(3.0), "--at": num()})
def multiband(o):
    v = frames(o.files[0], 50)[0]
    t = o.at if o.at is not None else float(dbs(np.percentile(v, 90))) - 8
    c = f"acompressor=threshold={10 ** (max(min(t, 0), -60) / 20):.6f}:ratio={o.ratio}:knee=2:detection=rms"
    return run(o, f"[0:a:0]acrossover=split=150 1200 5000:order=4th[a][b][c][d];[a]{c}:attack=20:release=250[e];[b]{c}:attack=12:release=160[f];[c]{c}:attack=6:release=100[g];[d]{c}:attack=3:release=70[h];[e][f][g][h]amix=inputs=4:normalize=0[z]", say=[f"each band works over {t:.1f} dB"])


def ceiling(db, rate):
    """No true peak over db: worked at four times the rate."""
    return f"aresample={max(rate * 4, 176400)},alimiter=limit={10 ** ((min(db, 0) - 0.3) / 20):.5f}:attack=4:release=60:level=false:latency=true,aresample={rate}"


def capped(f, out, gain, peak):
    """Louder by gain, no true peak over peak. What the limiter cuts at four times the rate can rise again on the way back: then once more, a little lower."""
    low = peak
    for _ in range(4):
        ff("-i", f, "-af", f"volume={gain:.3f}dB,{ceiling(low, facts(f)[0])}", "-map", "0:a:0", *F32, out)
        over = levels(out)["peak"] - peak
        if over <= 0.05:
            break
        low -= over + 0.05


@verb("audio", "limit", "F [--peak -1] [--push dB | --lufs -14]", "no peak goes over this; --push: louder against the ceiling; --lufs: exactly this loud", {"--peak": num(-1.0), "--push": num(0.0), "--lufs": num()})
def limit(o):
    if not -23 <= o.peak <= 0:
        raise EngineError("--peak -23 to 0 dB")
    if o.lufs is not None:
        return finished(o, o.files[0], o.lufs, o.peak, src=o.files[0])
    with temp() as d:
        capped(o.files[0], d / "a.wav", o.push, o.peak)
        return done(d / "a.wav", target(o), o.files[0])


@verb("audio", "gate", "F [--range -20] [--at dB]", "the noise between the words goes down, the words stay whole", {"--range": num(-20.0), "--at": num()})
def gate(o):
    v = dbs(np.sqrt(smooth(frames(o.files[0], 10)[0] ** 2, 3)))
    loud, floor = np.percentile(v, 95), np.percentile(v, 10)
    at = o.at if o.at is not None else max(loud - 32, min(floor + 9, loud - 10))
    s = []
    for a, b in runs(v > at):
        if s and a - s[-1][1] < 0.25:
            s[-1] = (s[-1][0], b)
        else:
            s.append((a, b))
    if not s:
        raise EngineError(f"nothing is louder than {at:.0f} dB: choose --at lower")
    return shaped(o, steps(valley(s, o.range, 0.0, 0.03, 0.02, 0.05, 0.12)), say=[f"open over {at:.0f} dB: {len(s)} times"])


def valley(spans, out, inside, early, fall, hold, rise):
    """Points of a curve that is `inside` dB in the spans and `out` dB between: there before the span begins, held a little after it."""
    p = [(-9.0, out)]
    for a, b in spans:
        t0, t1, t2, t3 = a - early - fall, a - early, b + hold, b + hold + rise
        if t0 <= p[-1][0]:   # the curve has not come back yet
            while len(p) > 1 and p[-1][0] >= t0:
                p.pop()
            if p[-1][1] != inside:
                p.append((max(p[-1][0] + 1e-4, t0), out))
        else:
            p.append((t0, out))
        p += [(max(t1, p[-1][0] + 1e-4), inside), (max(t2, t1 + 2e-4), inside), (max(t3, t1 + 3e-4), out)]
    return p


@verb("audio", "de-ess", "F [--by 6]", "softer s and sh, everything else stays", {"--by": num(6.0)})
def de_ess(o):
    x, rate = load(o.files[0])
    n = 1024
    hz = np.fft.rfftfreq(n, 1 / rate)
    hiss, body = (hz > 4500) & (hz < 11000), (hz > 250) & (hz < 3500)
    if not hiss.any():
        raise EngineError("this file has no highs: nothing to soften")
    shape = np.interp(hz, [3800, 4700, 11000, 14000], [0, 1, 1, 0.5])
    last, loud = [0.0], np.percentile(frames(o.files[0])[0], 90) ** 2 * n * n / 4 * 0.003
    met = []

    def change(S, first):
        p = (np.abs(S) ** 2).mean(1)
        h, b = p[:, hiss].sum(1), p[:, body].sum(1)
        on = np.clip((10 * np.log10((h + 1e-12) / (b + 1e-12)) + 6) / 6, 0, 1) * (h > loud)   # an s has more above than below
        g = np.empty(len(on))
        for i, q in enumerate(on):
            last[0] = q if q > last[0] else max(q, last[0] - 0.25)
            g[i] = last[0]
        met.append(int((g > 0.5).sum()))
        return S * 10 ** (-o.by * g[:, None, None] * shape / 20)
    y = spectral(x, change, n)
    return store(o, y, rate, say=[f"{sum(met) * n / 4 / rate:.1f} s of s and sh softened"])


def low_bursts(o, under, by, whole_too):
    """Thumps under a pitch lowered; whole_too: also a steady rumble."""
    x, rate = load(o.files[0])
    n = 4096
    hz = np.fft.rfftfreq(n, 1 / rate)
    low, shape = (hz > 15) & (hz < under), np.interp(hz, [under, under * 1.5], [1, 0])
    v = []
    spectral(x, lambda S, i: (v.append((np.abs(S[..., low]) ** 2).sum((1, 2))), S)[1], n, 8)
    v = 10 * np.log10(np.concatenate(v) + 1e-12)
    mid = np.median(v[v > v.max() - 60])
    g = np.clip(v - mid - 3, 0, by)
    g = np.maximum(g, np.maximum(np.roll(g, 1), np.roll(g, -1)))
    y = spectral(x, lambda S, i: S * 10 ** (-g[i:i + len(S)][:, None, None] * shape / 20), n, 8)
    if whole_too:
        y = fir(y, rate, [0, under * 0.5, under, rate / 2], [-40, -30, 0, 0], 8191)
    return store(o, y, rate, say=[f"{len(runs(g > 6))} thumps softened"])


@verb("audio", "de-pop", "F [--by 18]", "softer p and b pops against the microphone", {"--by": num(18.0)})
def de_pop(o):
    return low_bursts(o, 130, o.by, False)


@verb("audio", "de-wind", "F [--by 30]", "wind, steps and handling rumble off", {"--by": num(30.0)})
def de_wind(o):
    return low_bursts(o, 130, o.by, True)


@verb("audio", "level", "F [--most 12]", "soft and loud words or speakers become equally loud, slowly, without pumping; pauses do not rise", {"--most": num(12.0)})
def level(o):
    f = o.files[0]
    v = frames(f, 10, "highpass=f=150,lowpass=f=6000")[0] ** 2
    s = spoken(f, 0.18)
    means = [10 * np.log10(v[int(a * 100):int(b * 100) + 1].mean() + 1e-12) for a, b in s]
    goal = 10 * math.log10(sum((b - a) * 10 ** (m / 10) for (a, b), m in zip(s, means)) / sum(b - a for a, b in s))
    t, g = [], []
    for a, b in s:
        i, j = int(a * 100), max(int(b * 100), int(a * 100) + 1)
        w = v[i:j]
        k = 160   # what is spoken within 0.8 s to both sides, inside the phrase only
        c = np.cumsum(np.pad(w, (1, 0)))
        q = np.arange(len(w))
        l, h = np.maximum(q - k // 2, 0), np.minimum(q + k // 2, len(w))
        e = np.clip(goal - 10 * np.log10((c[h] - c[l]) / (h - l) + 1e-12), -o.most, o.most)
        for m in range(0, len(e), 5):
            t.append((i + m) / 100), g.append(e[m])
        t.append(b), g.append(e[-1])
    # between two phrases the lower gain holds: the room does not come up
    pt, pg = [t[0]], [g[0]]
    for a, b, x, y in zip(t, t[1:], g, g[1:]):
        if b - a > 0.1:
            low, e = min(x, y), min(0.06, (b - a) / 3)
            pt += [a + e, b - e]
            pg += [low, low]
        pt.append(b), pg.append(y)
    return shaped(o, steps(list(zip(pt, pg))), say=[f"{len(s)} phrases from {min(means) - goal:+.1f} to {max(means) - goal:+.1f} dB around the middle, evened out"])


@verb("audio", "duck", "MUSIC --under SPEECH [--db -10] [--at 0] [--middle]", "music goes down while somebody speaks: the mix, and the music alone (-music); --middle: only its middle pitches",
      {"--under": {"required": True}, "--db": num(-10.0), "--at": num(0.0), "--middle": {"action": "store_true"}})
def duck(o):
    if not -60 <= o.db < 0:
        raise EngineError("--db -60 to -1")
    s = [(a + o.at, b + o.at) for a, b in spoken(o.under, 0.9)]
    sec = facts(o.files[0])[2]
    if s[0][0] > sec:
        raise EngineError(f"the speech begins at {s[0][0]:.1f} s, the music ends at {sec:.1f} s")
    g = steps(valley(s, 0.0, o.db, 0.05, 0.35, 0.15, 0.6))
    if o.middle:
        x, rate = load(o.files[0])   # a filter without turned phases: lows and highs stay to the sample
        mid = fir(x, rate, [0, 170, 260, 4000, 6000, rate / 2], [-90, -60, 0, 0, -60, -90], 4095)
        r = store(o, x - mid * (1 - g(np.arange(len(x)) / rate))[:, None].astype(np.float32), rate, "-music")
    else:
        r = shaped(o, g, tail="-music")
    m = r["files"][0]
    p = pairs([m, o.under])
    mix = run(o, f"{two(p[0])}[a];{two(p[1], f'adelay={round(o.at * 48000)}S:all=1')}[b];[a][b]amix=inputs=2:duration=longest:normalize=0[z]", m, o.under)
    say = [f"down by {-o.db:g} dB at " + ", ".join(f"{a:.1f}-{b:.1f} s" for a, b in s[:12])]
    if facts(o.under)[2] + o.at > sec + 0.5:
        say.append(f"the music ends {facts(o.under)[2] + o.at - sec:.1f} s before the speech: song fit or audio loop makes it longer")
    return {"files": [*mix["files"], m], "say": say + mix["say"]}


@verb("audio", "punch", "F [--by 6]", "sharper beginnings of drums and steps; below 0 softer ones", {"--by": num(6.0)})
def punch(o):
    v = dbs(frames(o.files[0], 1)[0])
    before = np.lib.stride_tricks.sliding_window_view(np.pad(v, (40, 0), "edge"), 40).mean(1)[:len(v)]
    g = np.clip((np.maximum(v, -60) - np.maximum(before, -60) - 4) / 10, 0, 1) * o.by
    g = smooth(np.maximum.reduce([np.roll(g, k) for k in (-1, 0, 1, 2)]), 3)
    t = (np.arange(len(g)) + 0.5) / 1000
    return shaped(o, lambda s: 10 ** (np.interp(s, t, g) / 20))


# ---- tone: bands, filters, sweeps, matching, dirt
def equal(o, make, say=()):
    """A sound changed by dirt or filters, as loud as it was before."""
    f = o.files[0]
    with temp() as d:
        raw = d / "raw.wav"
        make(raw)
        a, b = levels(f)["lufs"], levels(raw)["lufs"]
        if min(a, b) < -60:   # too short or too soft for the meter
            a, b = (float(dbs(math.sqrt(float((frames(x)[0] ** 2).mean())))) for x in (f, raw))
        out = d / "even.wav"
        ff("-i", raw, "-af", f"volume={a - b:.3f}dB", *F32, out)
        return done(out, target(o), f, say)


def changed(o, chain, say=()):
    return equal(o, lambda raw: ff("-i", o.files[0], "-filter_complex", chain if "[z]" in chain else f"[0:a:0]{chain}[z]", "-map", "[z]", *F32, raw), say)


def bands(list_):
    out = []
    for b in list_:
        m = re.fullmatch(r"([\d.]+):([+-]?[\d.]+)(?::([\d.]+))?", b)
        if not m or not 10 <= float(m[1]) <= 24000 or abs(float(m[2])) > 40:
            raise EngineError(f"--band is written pitch:dB:width, 300:-6:1.4 (a larger width number is narrower), not {b}")
        out.append(f"equalizer=f={m[1]}:t=q:w={m[3] or 1}:g={m[2]}")
    return ",".join(out)


@verb("audio", "bands", "F --band 300:-6:1.4 [--band 3000:2 ...]", "an equalizer with free bands: pitch, dB, how narrow", {"--band": {"action": "append", "required": True}})
def eq_bands(o):
    return run(o, bands(o.band))


def cuts(low, high, steep=24):
    """High-pass and low-pass, -3 dB at the named pitch, 12, 24 or 48 dB an octave."""
    q = {12: (0.7071,), 24: (0.5412, 1.3066), 48: (0.5098, 0.6013, 0.9, 2.5629)}.get(int(steep))
    if not q:
        raise EngineError("--steep 12, 24 or 48")
    return ",".join([f"{k}=f={f}:t=q:w={w}" for k, f in (("highpass", low), ("lowpass", high)) if f for w in q])


@verb("audio", "filter", "F [--cut-low 100] [--cut-high 8000] [--steep 24]", "takes everything under or over a pitch away; both: only the band between stays", {"--cut-low": num(), "--cut-high": num(), "--steep": num(24)})
def filter_(o):
    half = facts(o.files[0])[0] / 2
    if not (o.cut_low or o.cut_high) or any(f and not 5 <= f < half for f in (o.cut_low, o.cut_high)):
        raise EngineError(f"--cut-low or --cut-high, 5 to {half:.0f} Hz")
    if o.cut_low and o.cut_high and o.cut_low >= o.cut_high:
        raise EngineError("--cut-low lies over --cut-high: nothing would stay")
    return run(o, cuts(o.cut_low, o.cut_high, o.steep))


@verb("audio", "sweep", "F [--from 12000] [--to 300] [--at s] [--seconds N]", "a low-pass that closes, or opens, over time", {"--from": num(12000.0, dest="start"), "--to": num(300.0, dest="end"), "--at": num(0.0), "--seconds": num()})
def sweep(o):
    x, rate = load(o.files[0])
    if min(o.start, o.end) < 30:
        raise EngineError("--from and --to are pitches over 30 Hz")
    n, long = 2048, o.seconds or max(len(x) / rate - o.at, 0.01)
    hz = np.fft.rfftfreq(n, 1 / rate)

    def change(S, first):
        t = ((first + np.arange(len(S))) * n / 4 - n / 2) / rate
        f = o.start * (o.end / o.start) ** np.clip((t - o.at) / long, 0, 1)
        return S / np.sqrt(1 + (hz[None] / f[:, None]) ** 8)[:, None]
    return store(o, spectral(x, change, n), rate)


def toned(x, rate, ref, most=12.0):
    """x with the mean spectrum of ref (thirds, dB); as loud as before."""
    hz, a = thirds(power(x), rate)
    d = np.interp(hz, ref[0], ref[1]) - a
    d -= np.median(d[(hz > 200) & (hz < 6000)])
    d = np.clip(d, -most, most)
    y = x
    for _ in range(3):   # thirds overlap: three small steps come nearer than one
        y = fir(x, rate, np.concatenate([[0], hz, [rate / 2]]), np.concatenate([[d[0]], d, [d[-1]]]), 8191)
        e = np.interp(hz, ref[0], ref[1]) - thirds(power(y), rate)[1]
        d = np.clip(d + 0.7 * (e - np.median(e[(hz > 200) & (hz < 6000)])), -most, most)
    return y * math.sqrt(float((x ** 2).mean()) / (float((y ** 2).mean()) + 1e-20)), d, hz


@verb("audio", "match-tone", "F --to REF [--most 12]", "gives a recording the tone of another: a line spoken later fits the first ones", {"--to": {"required": True, "dest": "ref"}, "--most": num(12.0)})
def match_tone(o):
    x, rate = load(o.files[0])
    r, rr = load(o.ref)
    heard(x, o.files[0]), heard(r, o.ref)
    y, d, hz = toned(x, rate, thirds(power(r), rr), o.most)
    return store(o, y, rate, say=["changed by " + ", ".join(f"{np.interp(h, hz, d):+.0f} dB at {h}" for h in (100, 300, 1000, 3000, 8000) if h < rate / 2.3)])


@verb("audio", "shine", "F [--by 6] [--at 7000]", "new highs from the harmonics of what is below: brighter, where an equalizer would only bring hiss", {"--by": num(6.0), "--at": num(7000.0)})
def shine(o):
    rate = facts(o.files[0])[0]
    v = float(np.percentile(frames(o.files[0], 10, f"highpass=f={o.at / 2.5:.0f}")[0], 90)) + 1e-5
    g = f"[0:a:0]asplit[a][b];[b]{cuts(o.at / 2.5, o.at)},aresample={rate * 4},aeval=exprs='tanh(val(ch)*{0.7 / v:.4f}+0.4)-0.38':c=same,volume={v:.6f},{cuts(o.at, None, 48)},aresample={rate},volume={o.by}dB[h];[a][h]amix=inputs=2:normalize=0:duration=first[z]"
    return run(o, g)


@verb("audio", "bass", "F [--by 6]", "deeper bass, with harmonics that small speakers can play", {"--by": num(6.0)})
def bass(o):
    rate = facts(o.files[0])[0]
    v = float(np.percentile(frames(o.files[0], 20, "lowpass=f=110,lowpass=f=110")[0], 90)) * 1.414 + 1e-5
    g = f"[0:a:0]asplit[a][b];[b]{cuts(28, 110)},asplit[c][d];[d]aresample={rate * 4},aeval=exprs='{v:.6f}*(tanh(val(ch)*{4 / v:.4f}+0.8)-0.35)':c=same,{cuts(70, 400)},aresample={rate},volume={o.by - 9}dB[h];[c]volume={10 ** (o.by / 20) - 1:.4f}[s];[a][s][h]amix=inputs=3:normalize=0:duration=first[z]"
    return run(o, g)


@verb("audio", "warm", "F [--what tape|tube|fuzz] [--drive 6]", "warmth or dirt of tape, a tube or an overdriven amplifier, as loud as before", {"--what": {"default": "tape"}, "--drive": num(6.0)})
def warm(o):
    rate = facts(o.files[0])[0]
    v = float(np.percentile(frames(o.files[0])[1], 95)) + 1e-5
    k = 10 ** (o.drive / 20) / v
    e = {"tape": f"tanh(val(ch)*{k * 0.7:.4f})", "tube": f"tanh(val(ch)*{k * 0.6:.4f}+0.35)-0.336", "fuzz": f"clip(val(ch)*{k * 3:.4f},-1,1)"}.get(o.what)
    if not e:
        raise EngineError("--what tape, tube or fuzz")
    return changed(o, f"aresample={rate * 4},aeval=exprs='{e}*0.5':c=same,highpass=f=12{',lowpass=f=14000' if o.what == 'tape' else ',lowpass=f=7000' if o.what == 'fuzz' else ''},aresample={rate}")


@verb("audio", "lofi", "F [--what vinyl|tape|8bit]", "as from an old record, a worn cassette or an old computer game", {"--what": {"default": "vinyl"}})
def lofi(o):
    rate, ch, sec = facts(o.files[0])
    crack = "|".join([f"if(lt(random({2 * c}),{9 / rate:.8f}),(random({2 * c + 1})*2-1)*0.9,0)" for c in range(ch)])
    hiss = "|".join(["(random(" + str(c) + ")*2-1)*0.004" for c in range(ch)])
    v = 10 ** (levels(o.files[0])["lufs"] / 20) * 5
    g = {"vinyl": f"[0:a:0]{cuts(70, 6000)}[a];aevalsrc=exprs='{crack}':s={rate}:d={sec},highpass=f=700,lowpass=f=5500,volume={v:.4f}[n];[a][n]amix=inputs=2:normalize=0:duration=first[z]",
         "tape": f"[0:a:0]acompressor=threshold=0.1:ratio=2,{cuts(60, 6500)}[a];aevalsrc=exprs='{hiss}':s={rate}:d={sec},highpass=f=900,volume={v:.4f}[n];[a][n]amix=inputs=2:normalize=0:duration=first[z]",
         "8bit": f"[0:a:0]{cuts(None, 5200)},acrusher=bits=6:samples={max(1, round(rate / 11025))}:mix=1:mode=lin:aa=0,{cuts(None, 6000)}[z]"}.get(o.what)
    if not g:
        raise EngineError("--what vinyl, tape or 8bit")
    if o.what == "8bit":
        return changed(o, g)
    x, rate = load(o.files[0])
    x = wobble(x, rate, *(((0.56, 0.0008),) if o.what == "vinyl" else ((1.3, 0.0006), (7, 0.00003))))
    with temp() as d:
        pour(["-f", "f32le", "-ar", rate, "-ac", ch, "-i", "pipe:0", *F32, d / "a.wav"], [x])
        return equal(o, lambda raw: ff("-i", d / "a.wav", "-filter_complex", g, "-map", "[z]", *F32, raw))


@verb("audio", "creature", "F [--what monster|giant|tiny|robot]", "a voice becomes a monster, a giant, something tiny or a robot; the length stays", {"--what": {"default": "monster"}})
def creature(o):
    rate, ch, sec = facts(o.files[0])
    if o.what == "robot":
        x, rate = load(o.files[0])
        n, hop = 1024, int(rate / 105)   # one pulse for each piece: a voice of 105 Hz without any tune
        w = np.hanning(n)[:, None]
        p, y = np.pad(x, ((n, 2 * n), (0, 0))), np.zeros((len(x) + 3 * n, ch))
        for i in range(0, len(x) + n, hop):
            y[i:i + n] += np.fft.fftshift(np.fft.irfft(np.abs(np.fft.rfft(p[i:i + n] * w, axis=0)), n, axis=0), axes=0) * w
        y = y[n:n + len(x)].astype(np.float32)
        return store(o, y * math.sqrt(float((x ** 2).mean()) / (float((y ** 2).mean()) + 1e-12)), rate)
    k = {"monster": 0.62, "giant": 0.78, "tiny": 1.55}.get(o.what)
    if not k:
        raise EngineError("--what monster, giant, tiny or robot")
    low = f"[0:a:0]asplit[a][b];[a]rubberband=pitch={k}:formant=shifted[x];[b]rubberband=pitch={k / 2}:formant=shifted,volume=-7dB[y];[x][y]amix=inputs=2:normalize=0,bass=g=4:f=140" if o.what == "monster" else f"[0:a:0]rubberband=pitch={k}:formant=shifted"
    return changed(o, f"{low},apad,atrim=0:{sec:.5f}[z]")


# ---- space: sides, rooms, echo, movement
@verb("audio", "space", "F --of ROOM [--mix 0.3]", "puts it into a real place: ROOM is the recording of a clap or balloon there", {"--of": {"required": True}, "--mix": num(0.3)})
def space(o):
    if not 0 < o.mix <= 1:
        raise EngineError("--mix over 0 to 1")
    x, rate = load(o.files[0])
    h, _ = load(o.of, rate)
    if len(h) > 15 * rate:
        raise EngineError("the recording of the room is longer than 15 s: only the clap and its echo")
    a = max(0, int(onset(o.of) * rate) - 16)
    h = h[a:].astype(float) / math.sqrt(float((h[a:].astype(float) ** 2).sum(0).max()))
    ch = max(x.shape[1], h.shape[1])
    x, h = (np.repeat(y, ch, 1) if y.shape[1] == 1 else y for y in (x, h))
    if x.shape[1] != h.shape[1]:
        h = np.repeat(h.mean(1, keepdims=True), ch, 1)
    w = conv(x, h)
    w[:len(x)] = w[:len(x)] * o.mix + x * (1 - o.mix)
    w[len(x):] *= o.mix
    return store(o, w, rate)


@verb("audio", "echo", "F [--every 0.35 | --bpm 92] [--times 3] [--fall 7]", "clear repeats, each softer by --fall dB; --bpm: one on each half beat", {"--every": num(0.35), "--bpm": num(), "--times": whole(3), "--fall": num(7.0)})
def echo(o):
    t = 30 / o.bpm if o.bpm else o.every
    if not 0.01 <= t <= 5 or not 1 <= o.times <= 20 or o.fall < 0.5:
        raise EngineError("--every 0.01 to 5 s, --times 1 to 20, --fall from 0.5 dB")
    k = range(1, o.times + 1)
    return run(o, f"[0:a:0]apad=pad_dur={t * o.times:.4f},asplit={o.times + 1}" + "".join(f"[s{i}]" for i in (0, *k)) + ";" + "".join(f"[s{i}]adelay={t * 1000 * i:.3f}:all=1,volume={-o.fall * i}dB[e{i}];" for i in k) + "[s0]" + "".join(f"[e{i}]" for i in k) + f"amix=inputs={o.times + 1}:duration=first:normalize=0[z]")


@verb("audio", "pan", "F --by -100..100", "to the left (-100) or right (100), with the same power", {"--by": num(required=True)})
def pan(o):
    return run(o, f"{two((0, facts(o.files[0])[1]))},{side(o.by)}[z]")


@verb("audio", "move", "F [--from -100] [--to 100] [--pass-by] [--kmh 45]", "goes across from one side to the other; --pass-by: drives past, with the fall in pitch",
      {"--from": num(-100.0, dest="start"), "--to": num(100.0, dest="end"), "--pass-by": {"action": "store_true"}, "--kmh": num(45.0)})
def move(o):
    x, rate = load(o.files[0], ch=2)
    if max(abs(o.start), abs(o.end)) > 100 or not 1 <= o.kmh <= 400:
        raise EngineError("--from and --to are sides from -100 to 100, --kmh 1 to 400")
    L = len(x)
    if o.pass_by:   # on a straight line, 4 m away in the middle
        t = np.arange(L) / rate
        way = (t - L / rate / 2) * o.kmh / 3.6 * (1 if o.end >= o.start else -1)
        far = np.sqrt(way ** 2 + 16)
        x = read(x, (t - (far - 4) / 343) * rate) * (4 / far)[:, None].astype(np.float32) ** 0.8
        p = way / far
    else:
        p = np.linspace(o.start, o.end, L) / 100
    a = (np.abs(p) * np.pi / 2)[:, None].astype(np.float32)
    k = 1 / np.sqrt(1 + np.sin(a) ** 2)
    l, r = x[:, :1], x[:, 1:]
    left = np.where(p[:, None] <= 0, k * (l + np.sin(a) * r), np.cos(a) * l)
    right = np.where(p[:, None] <= 0, np.cos(a) * r, k * (r + np.sin(a) * l))
    return store(o, np.concatenate([left, right], 1), rate)


@verb("audio", "width", "F [--by 1.5]", "wider (over 1) or narrower (0 = middle) stereo; a sound with one channel gets a width; the sum of both stays", {"--by": num(1.5)})
def width(o):
    rate, ch, _ = facts(o.files[0])
    if not 0 <= o.by <= 4 or ch > 2:
        raise EngineError("--by 0 to 4, for one or two channels")
    if ch == 1:
        return run(o, f"[0:a:0]asplit[m][s];[m]pan=stereo|c0=c0|c1=c0[a];[s]adelay=13:all=1,highpass=f=250,volume={0.45 * o.by},pan=stereo|c0=c0|c1=-1*c0[b];[a][b]amix=inputs=2:normalize=0:duration=first[z]")
    a, b = (1 + o.by) / 2, (1 - o.by) / 2
    return run(o, f"pan=stereo|c0={a}*c0+{b}*c1|c1={b}*c0+{a}*c1")


@verb("audio", "binaural", "F --angle -90", "for headphones: from the left (-90), right (90) or behind (180), by delay and shadow of the head", {"--angle": num(required=True)})
def binaural(o):
    a = math.radians((o.angle + 180) % 360 - 180)
    s, back = abs(math.sin(a)), max(0.0, -math.cos(a))
    t = math.asin(min(1, s))
    d = 0.0875 / 343 * (t + math.sin(t))   # the way around the head
    far = f"adelay={round(d * 192000)}S:all=1,highshelf=f=2500:g={-15 * s:.2f}:t=q:w=0.6,volume={-3 * s:.2f}dB"
    near = f"volume={1.5 * s:.2f}dB"
    l, r = (near, far) if math.sin(a) < 0 else (far, near)
    return run(o, f"[0:a:0]aresample=192000,pan=mono|c0={'c0' if facts(o.files[0])[1] == 1 else '0.5*c0+0.5*c1'},highshelf=f=5000:g={-5 * back:.2f},asplit[l][r];[l]{l},apad=pad_dur=0.001[a];[r]{r},apad=pad_dur=0.001[b];[a][b]join=inputs=2:channel_layout=stereo:map=0.0-FL|1.0-FR,aresample=48000[z]")


@verb("audio", "swirl", "F [--what chorus|flanger|phaser]", "many voices, a jet or a turning phase", {"--what": {"default": "chorus"}})
def swirl(o):
    g = {"chorus": "chorus=0.6:0.9:45|62:0.4|0.32:0.3|0.45:2|1.6", "flanger": "flanger=delay=1:depth=3:regen=30:width=80:speed=0.4:interp=quadratic", "phaser": "aphaser=in_gain=0.6:out_gain=0.9:delay=3:decay=0.5:speed=0.5"}.get(o.what)
    if not g:
        raise EngineError("--what chorus, flanger or phaser")
    return changed(o, g)


@verb("audio", "tremble", "F [--what loudness|pitch] [--hz 5] [--depth 0.5]", "trembling loudness or pitch", {"--what": {"default": "loudness"}, "--hz": num(5.0), "--depth": num(0.5)})
def tremble(o):
    if o.what not in ("loudness", "pitch") or not 0.1 <= o.hz <= 20 or not 0 < o.depth <= 1:
        raise EngineError("--what loudness or pitch, --hz 0.1 to 20, --depth up to 1")
    if o.what == "pitch":
        x, rate = load(o.files[0])
        return store(o, wobble(x, rate, (o.hz, o.depth * 0.035 / (math.pi * o.hz))), rate)   # 1 = half a note up and down
    return run(o, f"tremolo=f={o.hz}:d={o.depth}")


@verb("audio", "surround", "VOICE MUSIC [EFFECTS]", "one 5.1 file: voice in the centre, music around, bass to its own channel", files=2)
def surround(o):
    p = pairs(o.files[:3])
    n = "FL={0}*c0|FR={0}*c1|FC={1}*c0+{1}*c1|LFE={2}*c0+{2}*c1|BL={3}*c0|BR={3}*c1"
    g = "".join(f"{two(i)},pan=5.1|{n.format(*v)}[a{i[0]}];" for i, v in zip(p, [(0, 0.707, 0, 0), (0.85, 0, 0.12, 0.45), (0.8, 0.15, 0.2, 0.5)]))
    return run(o, g + "".join(f"[a{i[0]}]" for i in p) + f"amix=inputs={len(p)}:normalize=0:duration=longest[z]", *o.files[:3])


# ---- repair: noise, hum, clicks, clipping, room, holes, breath
@verb("audio", "de-noise-like", "F --from s --to s [--by 18]", "takes off the very noise that is heard alone between two seconds", {**SPAN, "--by": num(18.0)})
def de_noise_like(o):
    x, rate = load(o.files[0])
    a, b = ab(o, len(x) / rate, "noise")
    n = 2048
    part = x[int(a * rate):int(b * rate)]
    if len(part) < n * 2:
        raise EngineError("show at least 0.1 s of the noise alone")
    at, w = range(0, len(part) - n + 1, n // 4), np.sqrt(0.5 - 0.5 * np.cos(2 * np.pi * np.arange(n) / n))
    N = np.mean([np.abs(np.fft.rfft(part[i:i + n] * w[:, None], axis=0)).T ** 2 for i in at], 0) * 1.5 + 1e-14
    low = 10 ** (-o.by / 20)

    def change(S, first):
        P = np.pad(np.abs(S) ** 2 / N, ((1, 1), (0, 0), (1, 1)), "edge")
        P = (P[:-2] + 2 * P[1:-1] + P[2:]) / 4
        P = (P[..., :-2] + 2 * P[..., 1:-1] + P[..., 2:]) / 4   # judged with its neighbours, so that no single bubbles stay
        G = np.maximum(np.maximum(P - 1, 0) / np.maximum(P, 1e-9), low)
        k = np.pad(G, ((0, 0), (0, 0), (2, 2)), "edge")
        return S * (k[..., :-4] + k[..., 1:-3] + k[..., 2:-2] + k[..., 3:-1] + k[..., 4:]) / 5
    return store(o, spectral(x, change, n), rate)


def hum_of(f):
    """(50, 60 or 0, how many dB it stands out)"""
    x, rate = load(f, 2000, 1)
    if len(x) < 2000:
        raise EngineError(f"{Path(f).name}: a second of sound at least to find the hum, or --hz names it")
    n = min(len(x), 16000) // 2 * 2
    p = power(x, n)
    hz = np.linspace(0, rate / 2, len(p))
    out = lambda h: 10 * math.log10(p[(np.abs(hz - h) < 1)].max() / (np.median(p[(np.abs(hz - h) < 12) & (np.abs(hz - h) > 3)]) + 1e-20) + 1e-9)
    best = max((50, 60), key=lambda h: sum(max(0, out(h * k)) for k in (1, 2, 3)))
    s = max(out(best * k) for k in (1, 2, 3))
    return (best, s) if s > 12 else (0, s)


@verb("audio", "de-hum", "F [--hz 50|60]", "mains hum and its harmonics off", {"--hz": num()})
def de_hum(o):
    rate, _, _ = facts(o.files[0])
    with temp() as d:   # a long file: its first minutes tell which hum it is
        ff("-t", 300, "-i", o.files[0], "-map", "0:a:0", d / "a.wav")
        h, s = (o.hz, 0) if o.hz else hum_of(d / "a.wav")
    if not h:
        raise EngineError("no hum of 50 or 60 Hz stands out: --hz names another one")
    return run(o, ",".join(f"bandreject=f={h * k}:t=h:w={2 + k}" for k in range(1, 9) if h * k < rate / 2.2), say=[f"{h:g} Hz and its harmonics"])


@verb("audio", "de-click", "F [--more]", "clicks and crackle off", {"--more": {"action": "store_true"}})
def de_click(o):
    x, rate = load(o.files[0])
    y, met, k = x.copy(), 0, 4
    for c in range(x.shape[1]):
        s = np.pad(x[:, c].astype(float), (k, k), "edge")
        n, odd = max(16, rate // 100), np.zeros(len(x), bool)
        for h in ([1, -4, 6, -4, 1], [1, -2, 1]):   # what no neighbour foretells: hard edges, and rounder ones
            e = np.abs(np.convolve(s, h, "same"))[k:-k]
            m = np.pad(e, (0, -len(e) % n)).reshape(-1, n).max(1)
            base = np.percentile(np.lib.stride_tricks.sliding_window_view(np.pad(m, 4, "reflect" if len(m) > 4 else "edge"), 9), 60, axis=1)   # a voice makes an edge with every period, a click stands alone in its 0.1 s
            odd |= e > np.maximum(np.repeat(base, n)[:len(e)], 2e-5) * (2.5 if o.more else 4)
        hot = []
        for a, b in runs(np.convolve(odd, np.ones(2 * k + 1), "same") > 0, 1):   # one click has several edges
            if hot and a - hot[-1][1] < rate // 700:
                hot[-1] = (hot[-1][0], b)
            else:
                hot.append((a, b))
        for a, b in hot:
            if b - a > rate // 250:   # longer than 4 ms: that is a drum or a letter, no click
                continue
            met += 1
            fill(y[:, c], a, b, rate)
    return store(o, y, rate, say=[f"{met} clicks mended"])


def fill(x, a, b, rate, order=None):
    """Puts into x[a:b] what the sound on both sides foretells (least squares over its own echo in time)."""
    m, L = b - a, max(1024, 8 * (b - a))
    p = order or min(3 * m + 20, 400)
    l, r = x[max(0, a - L):a].astype(float), x[b:b + L].astype(float)
    if len(l) < 2 * p or len(r) < 2 * p:
        x[a:b] = np.interp(np.arange(a, b), [a - 1, b], [x[max(a - 1, 0)], x[min(b, len(x) - 1)]])
        return

    def on(s):
        n = 1 << math.ceil(math.log2(2 * len(s)))
        w = s * np.hanning(len(s))
        c = np.fft.irfft(np.abs(np.fft.rfft(w, n)) ** 2, n)[:p + 1]
        c[0] = c[0] * (1 + 1e-7) + 1e-12
        k = np.linalg.solve(c[np.abs(np.subtract.outer(np.arange(p), np.arange(p)))], c[1:p + 1])
        q = list(s[-p:])
        for _ in range(m):
            q.append(float(np.dot(k, q[:-p - 1:-1])))
        return np.array(q[p:])
    t = (np.arange(m) + 1) / (m + 1)
    top_ = max(np.abs(l[-p:]).max(), np.abs(r[:p]).max())
    x[a:b] = np.clip(on(l) * np.cos(t * np.pi / 2) ** 2 + on(r[::-1])[::-1] * np.sin(t * np.pi / 2) ** 2, -1.5 * top_, 1.5 * top_)


@verb("audio", "fill-gap", "F [--most 0.05]", "closes short holes (dropouts) with what the sound on both sides foretells", {"--most": num(0.05)})
def fill_gap(o):
    x, rate = load(o.files[0])
    quiet, met = np.abs(x).max(1) < 2e-4, []
    v = np.abs(x).max(1)
    for a, b in runs(quiet, 1):
        n = rate // 100
        if 0.001 * rate <= b - a <= o.most * rate and a > n and b < len(x) - n and min(v[a - n:a].max(), v[b:b + n].max()) > 0.003:
            a, b = a - 8, b + 8   # the edges of a hole are bent
            for c in range(x.shape[1]):
                fill(x[:, c], a, b, rate, 400)
            met.append(f"{a / rate:.2f} s")
    if not met:
        raise EngineError(f"no hole up to {o.most:g} s found")
    return store(o, x, rate, say=[f"{len(met)} holes closed: {', '.join(met[:12])}"])


@verb("audio", "de-clip", "F", "rounds off tops that were cut off by too much loudness")
def de_clip(o):
    x, rate = load(o.files[0])
    y, met = x.astype(float), 0
    for c in range(x.shape[1]):
        s = x[:, c]
        m = float(np.abs(s).max())
        for sign in (1, -1):
            on = s * sign > m * 0.985
            for a, b in runs(on, 1):
                if b - a < 3 or a < 4 or b > len(s) - 4 or b - a > rate // 100:
                    continue
                met += 1
                k = np.r_[a - 4:a, b:b + 4]   # the curve goes on as on both flanks, never lower than what is there
                t = (k - (a + b - 1) / 2) / (b - a)
                A = np.stack([np.ones(8), t, t ** 2, t ** 3], 1) * (w := np.r_[1, 2, 4, 8, 8, 4, 2, 1])[:, None]
                q = np.linalg.lstsq(A, s[k] * sign * w, rcond=None)[0]
                u = (np.arange(a, b) - (a + b - 1) / 2) / (b - a)
                y[a:b, c] = sign * np.clip(q[0] + q[1] * u + q[2] * u ** 2 + q[3] * u ** 3, s[a:b] * sign, m * 2.5)
    if not met:
        raise EngineError("no cut tops found: nothing to repair")
    return store(o, y * min(1, 0.891 / np.abs(y).max()), rate, say=[f"{met} tops rounded"])


@verb("audio", "de-room", "F [--room 0.6] [--by 15]", "less echo of the room in speech; --room: seconds the echo needs to die away", {"--room": num(0.6), "--by": num(15.0)})
def de_room(o):
    x, rate = load(o.files[0])
    n, late = 1024, 0.04
    k, low = max(1, round(late * rate / (n // 4))), 10 ** (-o.by / 20)
    fall = 10 ** (-6 * late / max(0.1, o.room))   # power left after that time
    old = [np.zeros((k, x.shape[1], n // 2 + 1)), np.zeros((x.shape[1], n // 2 + 1)), np.ones((x.shape[1], n // 2 + 1))]

    def change(S, first):
        P = np.abs(S) ** 2
        Q = np.concatenate([old[0], P])
        G = np.empty(P.shape, np.float32)
        for i in range(len(P)):
            old[1] = np.maximum(0.6 * old[1] + 0.4 * Q[i], 0)   # what sounded a moment ago, smoothed
            g = np.maximum(np.sqrt(np.maximum(1 - 1.2 * fall * old[1] / (P[i] + 1e-14), 0)), low)
            old[2] = g = np.where(g > old[2], 0.3 * old[2] + 0.7 * g, 0.5 * old[2] + 0.5 * g)
            G[i] = g
        old[0] = Q[-k:]
        return S * (G + np.roll(G, 1, -1) + np.roll(G, -1, -1)) / 3
    return store(o, spectral(x, change, n), rate)


def breaths(f):
    """[(from, to)] of noise without a tone between the words, softer than speech."""
    x, rate = load(f, 16000, 1)
    n, hop = 512, 160
    p = np.pad(x[:, 0], (n // 2, n))
    out = []
    for i in range(0, len(x) // hop, 4000):
        s = np.lib.stride_tricks.sliding_window_view(p, n)[i * hop:(i + 4000) * hop:hop][: len(x) // hop - i].astype(float)
        S = np.abs(np.fft.rfft(s * np.hanning(n), axis=1)) ** 2
        r = np.fft.irfft(np.abs(np.fft.rfft(s, 2 * n, axis=1)) ** 2, axis=1)
        out.append(np.stack([10 * np.log10((s ** 2).mean(1) + 1e-12), r[:, 40:230].max(1) / (r[:, 0] + 1e-12), S[:, 10:128].sum(1) / (S[:, 128:].sum(1) + 1e-12)], 1))
    v, tone, low = np.concatenate(out).T
    loud, floor = np.percentile(v, 95), np.percentile(v, 10)
    on = (v < loud - 10) & (v > max(floor + 6, loud - 45)) & (tone < 0.4) & (low > 0.6)   # an s lies higher
    on = smooth(on.astype(float), 7) > 0.5
    return [(a, b) for a, b in runs(on) if 0.1 <= b - a <= 1.2]


@verb("audio", "de-breath", "F [--by 14]", "breaths between the words softer", {"--by": num(14.0)})
def de_breath(o):
    s = breaths(o.files[0])
    if not s:
        raise EngineError("no breath found between the words")
    return shaped(o, steps(valley([(a - 0.02, b + 0.02) for a, b in s], 0.0, -o.by, 0.0, 0.03, 0.0, 0.03)), say=["softer at " + ", ".join(f"{a:.2f}-{b:.2f} s" for a, b in s[:12])])


def sides(f):
    """(how alike left and right are, -1 to 1; dB that are lost in mono; the constant offset)"""
    rate, ch, _ = facts(f)
    if ch != 2:
        raise EngineError(f"{Path(f).name} has {ch} channel{'s' * (ch > 1)}: this looks at left against right")
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-nostdin", "-i", str(f), "-map", "0:a:0", "-f", "f32le", "-"], stdout=subprocess.PIPE)
    s = np.zeros(6)
    while c := p.stdout.read(1 << 23):
        x = np.frombuffer(c[:len(c) // 8 * 8], np.float32).reshape(-1, 2).astype(float)
        s += [(x[:, 0] ** 2).sum(), (x[:, 1] ** 2).sum(), (x[:, 0] * x[:, 1]).sum(), x[:, 0].sum(), x[:, 1].sum(), len(x)]
    p.wait()
    l, r, lr, a, b, n = s
    lost = 10 * math.log10(((l + r + 2 * lr) / 4 + 1e-12) / ((l + r) / 2 + 1e-12))
    return lr / math.sqrt(l * r + 1e-20), lost, max(abs(a), abs(b)) / max(n, 1)


@verb("audio", "fix-sides", "F", "a constant offset off, a channel that is turned over turned back")
def fix_sides(o):
    ch = facts(o.files[0])[1]
    alike, _, dc = sides(o.files[0]) if ch == 2 else (1, 0, 0)
    return run(o, "highpass=f=8:p=2" + (",pan=stereo|c0=c0|c1=-1*c1" if alike < -0.3 else ""), say=[f"left and right were alike by {alike:+.2f}: {'the right one is turned back' if alike < -0.3 else 'nothing to turn'}", f"offset {dc:.4f}"])


# ---- time and pitch: tape, exact length, marks, tuning
@verb("audio", "tape", "F --by 1.1", "faster and higher together, or slower and lower, as a tape does it", {"--by": num(required=True)})
def tape(o):
    if not 0.1 <= o.by <= 10:
        raise EngineError("--by 0.1 to 10")
    rate = facts(o.files[0])[0]
    return run(o, f"aresample={rate * 4},asetrate={rate * 4 * o.by:.0f},aresample={rate}")


@verb("audio", "to-length", "F --seconds N", "faster or slower to an exact length, the pitch stays; up to a third", {"--seconds": num(required=True)})
def to_length(o):
    sec = facts(o.files[0])[2]
    k = sec / o.seconds if o.seconds > 0 else 0
    if not 0.74 <= k <= 1.35:
        raise EngineError(f"{sec:.2f} s to {o.seconds:g} s would be heard: {sec / 1.35:.2f} to {sec / 0.74:.2f} s can be done. Shorten the pauses (audio tight) or speak it again")
    return run(o, f"rubberband=tempo={k:.7f}:pitchq=quality,apad,atrim=0:{o.seconds:.6f},afade=t=out:st={o.seconds - 0.005:.5f}:d=0.005", say=[f"speed x{k:.3f}"])


@verb("audio", "warp", "F --marks 1.0=1.3,2.0=2.2", "moves places in time: what is at 1.0 s is then at 1.3 s; between the marks it is stretched, the pitch stays", {"--marks": {"required": True}})
def warp(o):
    x, rate = load(o.files[0])
    m = [re.fullmatch(r"([\d.]+)=([\d.]+)", p.strip()) for p in o.marks.split(",")]
    if not all(m):
        raise EngineError("--marks is written 1.0=1.3,2.0=2.2")
    p = sorted((float(q[1]), float(q[2])) for q in m)
    p = [(0.0, 0.0)] + [q for q in p if q[0] > 0.01] + ([(len(x) / rate, p[-1][1] + len(x) / rate - p[-1][0])] if p[-1][0] < len(x) / rate - 0.01 else [])
    for (a, b), (c, d) in zip(p, p[1:]):
        if not 0.4 <= (d - b) / max(c - a, 1e-6) <= 2.5:
            raise EngineError(f"{a:g}-{c:g} s would become {d - b:.2f} s long: between 0.4 and 2.5 times is possible")
    return store(o, stretch(x, rate, *zip(*p), 0.04), rate)


NOTES = ["C", "C#", "D", "Eb", "E", "F", "F#", "G", "Ab", "A", "Bb", "B"]
STEP = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
MAJOR, MINOR = (0, 2, 4, 5, 7, 9, 11), (0, 2, 3, 5, 7, 8, 10)


def key_of(text):
    """'Am', 'F# minor', 'Bb' -> (0 to 11, minor)"""
    m = re.fullmatch(r"\s*([A-Ga-g])([#b♯♭]?)\s*(m|min|minor|maj|major|)\s*", text or "", re.I)
    if not m or m[3] == "M":
        raise EngineError(f"a key is written C, Am, F# or Bbm, not {text}")
    return (STEP[m[1].upper()] + {"#": 1, "♯": 1, "b": -1, "♭": -1}.get(m[2], 0)) % 12, m[3].lower() in ("m", "min", "minor")


def scale(key):
    root, minor = key_of(key)
    return sorted((root + s) % 12 for s in (MINOR if minor else MAJOR))


def shift(x, rate, f, by):
    """Every period of the voice laid again, nearer or farther: the pitch changes by the factor by[k] (each 10 ms), the sound of the mouth stays. f: the pitch each 10 ms, 0 = no tone."""
    m = x.mean(1)
    at = lambda t, c: c[min(int(t / rate * 100), len(c) - 1)]
    marks, t, L = [], 0.0, len(x)
    while t < L:
        p = at(t, f)
        P = rate / p if p > 0 else rate * 0.005
        marks.append((t, P, p > 0))
        n = t + P
        if p > 0:   # the next period where it is most like this one: marks stay on the beat of the voice
            i, w, s = int(t), int(P), int(P * 0.15) + 1
            a, b = m[max(i - w // 2, 0):i + w // 2], m[max(int(n) - w // 2 - s, 0):int(n) + w // 2 + s]
            if len(a) > 8 and i - w // 2 >= 0 and len(b) >= len(a) + 2 * s:
                v = np.correlate(b, a, "valid")[:2 * s + 1]
                k = int(v.argmax())
                d = 0.5 * (v[k - 1] - v[k + 1]) / (v[k - 1] - 2 * v[k] + v[k + 1] - 1e-12) if 0 < k < len(v) - 1 else 0
                n = int(n) - s + k + d + (t - i)
        t = max(n, t + 8)
    T = np.array([q[0] for q in marks])
    y, W = np.zeros((L + rate, x.shape[1])), np.zeros(L + rate)
    pad = rate // 2
    z = np.pad(x, ((pad, pad), (0, 0)))
    y, W = np.zeros((L + 2 * pad, x.shape[1])), np.zeros(L + 2 * pad)
    u = 0.0
    while u < L:
        k = min(max(int(np.searchsorted(T, u)), 0), len(T) - 1)
        k = k - 1 if k and abs(T[k - 1] - u) < abs(T[k] - u) else k
        t, P, tone = marks[k]
        h = int(P) + 1
        q = np.arange(-h, h + 1)
        w = 0.5 + 0.5 * np.cos(np.clip(q / (P + 1), -1, 1) * np.pi)
        c = int(round(u)) + pad
        s = z[int(round(t)) + pad - h:int(round(t)) + pad + h + 1]
        if len(s) == len(w) and c + h + 1 <= len(y):
            y[c - h:c + h + 1] += s * w[:, None]
            W[c - h:c + h + 1] += w
        u += max(P / (at(u, by) if tone else 1.0), 8)
    return (y / np.maximum(W, 0.35)[:, None])[pad:pad + L].astype(np.float32)


def nearest(semi, notes):
    """The nearest note of a scale, for pitches counted in half tones."""
    r = np.arange(0, 128)
    r = r[np.isin(r % 12, notes)]
    return r[np.abs(np.asarray(semi)[..., None] - r).argmin(-1)]


@verb("audio", "tune", "F [--key Am] [--by 1.0]", "pulls one sung voice onto the notes of a key; --by 0.5 only half the way", {"--key": {}, "--by": num(1.0)})
def tune(o):
    if not 0 < o.by <= 1:
        raise EngineError("--by over 0 to 1")
    x, rate = load(o.files[0])
    f = pitches(x, rate)
    if (f > 0).mean() < 0.05:
        raise EngineError("no single voice with a clear pitch in it: take the voice out of the song first (audio stems --what voice)")
    s = 69 + 12 * np.log2(np.maximum(f, 1) / 440)
    calm = np.array([np.median(s[max(0, i - 6):i + 7][f[max(0, i - 6):i + 7] > 0]) if v > 0 else 0 for i, v in enumerate(f)])   # vibrato stays: the middle of the tone is moved
    goal = nearest(calm, scale(o.key) if o.key else list(range(12)))
    d = np.where(f > 0, (goal - calm) * o.by, 0)
    by = 2 ** (smooth(d, 4) / 12)
    return store(o, shift(x, rate, f, by), rate, say=[f"{np.median(np.abs(d[f > 0])) * 100:.0f} cents moved in the middle, {np.abs(d).max() * 100:.0f} at most"])


@verb("audio", "tape-stop", "F [--at s] [--seconds 1]", "stops like a record that is switched off; without --at at the end", {"--at": num(), "--seconds": num(1.0)})
def tape_stop(o):
    x, rate = load(o.files[0])
    n = int(o.seconds * rate)
    a = int(o.at * rate) if o.at is not None else max(0, len(x) - n // 2)
    if not 0 <= a < len(x) or n < 100:
        raise EngineError(f"--at inside the {len(x) / rate:.2f} s, --seconds over 0")
    t = np.arange(n) / n
    y = read(x, a + n * (t - t ** 2 / 2)) * np.minimum(1, (1 - t) * 6)[:, None].astype(np.float32)
    return store(o, np.concatenate([x[:a], y, np.zeros((rate // 10, x.shape[1]), np.float32)]), rate)


@verb("audio", "stutter", "F --at s [--piece 0.125] [--times 4]", "says or plays one small piece again and again", {"--at": num(required=True), "--piece": num(0.125), "--times": whole(4)})
def stutter(o):
    x, rate = load(o.files[0])
    a, b, sec = o.at, o.at + o.piece, len(x) / rate
    if not 0 <= a < b < sec or o.piece < 0.02 or not 2 <= o.times <= 64:
        raise EngineError(f"--at and --piece inside the {sec:.2f} s, --times 2 to 64")
    return store(o, joined([(x, 0, b), *[(x, a, b)] * (o.times - 1), (x, b, sec)], rate, 0.003), rate)


# ---- files: channels, formats, size, tags, chapters, equal loudness
@verb("audio", "mono", "F", "one channel out of two; a side that would cancel the other is turned first")
def mono(o):
    ch = facts(o.files[0])[1]
    alike, lost, _ = sides(o.files[0]) if ch == 2 else (1, 0, 0)
    g = "pan=mono|c0=c0" if ch == 1 else f"pan=mono|c0=0.5*c0{'-' if alike < -0.3 else '+'}0.5*c1" if ch == 2 else "aformat=channel_layouts=mono"
    say = ["left and right were turned against each other: one side turned back, else nothing would be left"] if alike < -0.3 else [f"{-lost:.1f} dB of the width are lost in one channel"] if lost < -2 else []
    return run(o, g, say=say)


@verb("audio", "sides", "F [--what split|swap] | LEFT RIGHT", "left and right as two files (-left, -right), swapped, or two files as left and right", {"--what": {"default": "split"}})
def sides_(o):
    if len(o.files) == 2:
        one = lambda i: f"[{i[0]}:a:0]aresample=48000,pan=mono|c0={'c0' if i[1] == 1 else '0.5*c0+0.5*c1'},apad"
        n = max(facts(f)[2] for f in o.files)
        a, b = pairs(o.files)
        return run(o, f"{one(a)}[a];{one(b)}[b];[a][b]join=inputs=2:channel_layout=stereo:map=0.0-FL|1.0-FR,atrim=0:{n:.6f}[z]", *o.files)
    if facts(o.files[0])[1] != 2:
        raise EngineError("this file has not two channels")
    if o.what == "swap":
        return run(o, "pan=stereo|c0=c1|c1=c0")
    if o.what != "split":
        raise EngineError("--what split or swap; two files become left and right")
    a, b = run(o, "pan=mono|c0=c0", tail="-left"), run(o, "pan=mono|c0=c1", tail="-right")
    return {"files": a["files"] + b["files"], "say": a["say"] + b["say"]}


KINDS = {"wav": "", "flac": "", "aiff": "", "mp3": "", "ogg": "libvorbis", "opus": "libopus", "m4a": "aac"}


@verb("audio", "export", "F [--to mp3] [--rate 44100] [--bits 16|24] [--channels 1|2] [--kbps 96 | --max-mb 5] [--bare]", "the file as somebody asks for it: rate, depth with dither, channels, size, no hidden tags",
      {"--to": {}, "--rate": whole(), "--bits": whole(24), "--channels": whole(), "--kbps": num(), "--max-mb": num(), "--bare": {"action": "store_true"}})
def export(o):
    f = o.files[0]
    rate, ch, sec = facts(f)
    to = (o.to or Path(f).suffix.lstrip(".")).lower()
    if to not in KINDS:
        raise EngineError("--to " + ", ".join(KINDS))
    if o.bits not in (16, 24) or o.channels not in (None, 1, 2) or o.rate and not 8000 <= o.rate <= 192000:
        raise EngineError("--bits 16 or 24, --channels 1 or 2, --rate 8000 to 192000")
    out, r, small = Path(f"{o.out}.{to}"), o.rate or rate, to in ("mp3", "ogg", "opus", "m4a")
    if (o.kbps or o.max_mb) and not small:
        raise EngineError(f"--kbps and --max-mb: {to} keeps everything, take --to mp3, m4a, ogg or opus")
    if to == "opus" and o.rate not in (None, 48000):
        raise EngineError("opus always runs at 48000")
    k = o.max_mb * 8000 / sec * 0.985 - 8 if o.max_mb else o.kbps
    if to == "mp3" and o.max_mb:   # only these steps exist
        k = max([s for s in (8, 16, 24, 32, 40, 48, 56, 64, 80, 96, 112, 128, 160, 192, 224, 256, 320) if s <= k] or [0])
    if k is not None and k < 8:
        raise EngineError(f"{o.max_mb or o.kbps:g} is too small for {sec:.0f} s of sound")
    k = min(k, 320) if k else None
    c = o.channels or ch
    g = ["pan=stereo|c0=c0|c1=c0" if c == 2 and ch == 1 else "pan=mono|c0=0.5*c0+0.5*c1" if c == 1 and ch == 2 else f"aformat=channel_layouts={'mono' if c == 1 else 'stereo'}"] if c != ch else []
    g += [f"aresample={r}:filter_size=64:cutoff=0.97"] if r != rate and to != "opus" else []
    deep = int(probe(f)["audio"].get("bits_per_raw_sample") or probe(f)["audio"].get("bits_per_sample") or 24)
    if small:
        code = [*(["-c:a", KINDS[to]] if KINDS[to] else []), *(["-vbr", "constrained"] if to == "opus" else []), "-b:a", f"{k or {'mp3': 320, 'm4a': 256, 'ogg': 256, 'opus': 160}[to]:.0f}k"]
    else:
        g += ["aresample=osf=s16:dither_method=triangular"] if o.bits == 16 and (deep != 16 or g) else []
        code = ["-c:a", "flac", "-sample_fmt", "s16" if o.bits == 16 else "s32"] if to == "flac" else ["-c:a", f"pcm_s{o.bits}{'be' if to == 'aiff' else 'le'}"]
    ff("-i", f, "-map", "0:a:0", *(["-map_metadata", -1, "-fflags", "+bitexact", "-flags:a", "+bitexact"] if o.bare else []), "-map_chapters", -1 if o.bare else 0, *(["-af", ",".join(g)] if g else []), *code, *(["-ar", r] if to != "opus" else []), out)
    if o.max_mb and out.stat().st_size > o.max_mb * 1e6:
        raise EngineError(f"came out at {out.stat().st_size / 1e6:.2f} MB: take --to opus or a smaller --kbps")
    return {"files": [out], "say": [f"{r} a second, {c} channel{'s' * (c > 1)}, {out.stat().st_size / 1e6:.2f} MB"]}


TAGS = ("title", "artist", "album", "album_artist", "composer", "genre", "date", "track", "language", "comment", "lyrics", "copyright")


@verb("audio", "tags", "F --title ... --artist ... --album ... --genre ... --date ... --track 1 --language en --cover PICTURE", "writes title, artist, cover and more; the sound is not touched",
      {**{f"--{t.replace('_', '-')}": {} for t in TAGS}, "--cover": {}})
def tags_(o):
    f, w = o.files[0], {t: v for t in TAGS if (v := getattr(o, t)) is not None}
    if not w and not o.cover:
        raise EngineError("which tag? " + ", ".join("--" + t.replace("_", "-") for t in (*TAGS, "cover")))
    out = Path(f"{o.out}{Path(f).suffix.lower()}")
    if o.cover and out.suffix not in (".mp3", ".flac", ".m4a"):
        raise EngineError(f"{out.suffix} takes no cover here: mp3, flac or m4a (audio export)")
    if out.suffix == ".wav" and (lost := [t for t in w if t in ("lyrics", "album_artist", "composer")]):
        raise EngineError(f"wav has no place for {', '.join(lost)}: use flac or mp3")
    text = [y for k, v in w.items() for y in ("-metadata", f"{k}={v}")] + (["-metadata:s:a:0", f"language={w['language']}"] if "language" in w else [])
    with temp() as d:
        pic = d / "cover.jpg"
        if o.cover:
            ff("-i", o.cover, "-frames:v", 1, "-update", 1, "-vf", "scale='min(iw,1400)':'min(ih,1400)':force_original_aspect_ratio=decrease,format=yuvj420p", "-q:v", 2, pic)
        ff("-i", f, *(["-i", pic, "-map", "0:a", "-map", "1:v", "-disposition:v", "attached_pic", "-metadata:s:v", "title=Cover", "-metadata:s:v", "comment=Cover (front)"] if o.cover else ["-map", "0:a", "-map", "0:v?"]), "-c", "copy", *text, *(["-id3v2_version", 3] if out.suffix == ".mp3" else []), out)
    return {"files": [out]}


@verb("audio", "chapters", 'F --marks "0=Start,61.5=The river"', "one long file with chapters (.m4b); .mp3 stays .mp3", {"--marks": {"required": True}})
def chapters(o):
    f, sec = o.files[0], facts(o.files[0])[2]
    m = re.findall(r"(?:^|,)\s*([\d.]+)=(.*?)(?=,\s*[\d.]+=|$)", o.marks)
    t = [float(a) for a, _ in m]
    if not m or t != sorted(set(t)) or t[-1] >= sec:
        raise EngineError(f'--marks is written "0=Start,61.5=The river", rising, inside {sec:.1f} s')
    safe = lambda s: re.sub(r"([=;#\\\n])", r"\\\1", s.strip())
    out = Path(f"{o.out}{'.mp3' if Path(f).suffix.lower() == '.mp3' else '.m4b'}")
    with temp() as d:
        (d / "m.txt").write_text(";FFMETADATA1\n" + "".join(f"[CHAPTER]\nTIMEBASE=1/1000\nSTART={round(a * 1000)}\nEND={round(b * 1000)}\ntitle={safe(n)}\n" for a, b, (_, n) in zip(t, [*t[1:], sec], m)), "utf-8")
        copy = Path(f).suffix.lower() in (".mp3", ".m4a", ".m4b")
        ff("-i", f, "-i", d / "m.txt", "-map", "0:a:0", "-map_metadata", 0, "-map_chapters", 1, *(["-c", "copy"] if copy else ["-c:a", "aac", "-b:a", "192k"]), *(["-f", "ipod"] if out.suffix == ".m4b" else []), out)
    return {"files": [out], "say": [f"{len(m)} chapters"]}


@verb("audio", "alike", "A B [C ...] [--lufs -16] [--album]", "several files equally loud; --album: all moved by the same step, the differences between them stay", {"--lufs": num(-16.0), "--album": {"action": "store_true"}}, files=2)
def alike(o):
    if len({Path(f).stem for f in o.files}) < len(o.files):
        raise EngineError("two files have the same name: they would write over each other")
    l = [levels(f) for f in o.files]
    if min(x["lufs"] for x in l) < -69:
        raise EngineError("one of them is silent")
    g = [o.lufs - x["lufs"] for x in l]
    if o.album:
        g = [min(g)] * len(g)
    if (over := max(x["peak"] + k for x, k in zip(l, g))) > -1 and o.album:
        g = [k - over - 1 for k in g]
    files, say = [], []
    for f, x, k in zip(o.files, l, g):
        out = Path(f"{o.out}-{Path(f).stem}{target(o, src=f).suffix}")
        with temp() as d:
            capped(f, d / "a.wav", k, -1) if x["peak"] + k > -1 else ff("-i", f, "-map", "0:a:0", "-af", f"volume={k:.3f}dB", *F32, d / "a.wav")
            files += done(d / "a.wav", out, f)["files"]
        say.append(f"{Path(f).name}: {x['lufs']:.1f} -> {x['lufs'] + k:.1f} LUFS")
    return {"files": files, "say": say}


# ---- checks: numbers to read, no file
@verb("audio", "phase", "F", "will it hold on one speaker: left against right, and what mono loses")
def phase(o):
    a, lost, dc = sides(o.files[0])
    word = "turned against each other: audio fix-sides" if a < -0.3 else "weak in mono" if a < 0 or lost < -4 else "holds in mono"
    return {"files": [], "say": [f"alike {a:+.2f} (-1 to 1), mono loses {-lost:.1f} dB, offset {dc:.4f}: {word}"]}


@verb("audio", "compare", "A B", "are two files the same sound? moved into step first; names the seconds that differ", files=2)
def compare(o):
    a, b = o.files[:2]
    t, sure = later(b, a)
    x, r = load(a, 48000, 2)
    y, _ = load(b, 48000, 2)
    heard(x, a), heard(y, b)
    k = round(t * r)
    x, y = (x, y[k:]) if k >= 0 else (x[-k:], y)
    n = min(len(x), len(y))
    x, y = x[:n], y[:n]
    g = float((x * y).sum() / ((y ** 2).sum() + 1e-12))
    h = r // 2
    lv = lambda s: float(dbs(math.sqrt(float((s.astype(float) ** 2).mean()))))
    whole_, own = lv(x - y), lv(x)
    diff = [(i / r, lv(x[i:i + h] - y[i:i + h])) for i in range(0, max(n - h // 4, 1), h)]
    bad = [(s, d) for s, d in diff if d > -80 and d > own - 60]
    span = []
    for s, _ in bad:
        if span and s - span[-1][1] < 0.01:
            span[-1][1] = s + 0.5
        else:
            span.append([s, s + 0.5])
    word = "the same sound" if not bad else "different sounds" if sure < 0.3 else "they differ at " + ", ".join(f"{p:.1f}-{min(q, n / r):.1f} s" for p, q in span[:12])
    return {"files": [], "say": [f"difference {whole_:.1f} dB: {word}", f"the second lies {t:+.3f} s later, lengths {facts(a)[2]:.2f} and {facts(b)[2]:.2f} s, loudness {levels(a)['lufs']:.1f} and {levels(b)['lufs']:.1f} LUFS, alike {g:.2f}"]}


@verb("audio", "noise-floor", "F", "how loud the noise in the pauses is; fit for an audio book? (noise under -60, voice -23 to -18, peak under -3)")
def noise_floor(o):
    v = frames(o.files[0], 50)[0]
    n = float(dbs(np.sqrt((np.sort(v)[:max(1, len(v) // 10)] ** 2).mean())))
    a = float(dbs(math.sqrt(float((v ** 2).mean()))))
    p = levels(o.files[0])["peak"]
    bad = [t for t, wrong in ((f"noise {n:.0f} dB: audio denoise", n > -60), (f"loudness {a:.0f} dB: audio loudness", not -23 <= a <= -18), (f"peak {p:.1f} dB: audio limit --peak -3", p > -3)) if wrong]
    return {"files": [], "say": [f"noise floor {n:.1f} dB, mean {a:.1f} dB, peak {p:.1f} dB", "fit for an audio book" if not bad else "not yet: " + "; ".join(bad)]}


@verb("audio", "small-speaker", "F", "a copy as a phone or a cheap laptop plays it: to check, not to give away")
def small_speaker(o):
    ch = facts(o.files[0])[1]
    g = "pan=mono|c0=c0" if ch == 1 else "pan=mono|c0=0.5*c0+0.5*c1" if ch == 2 else "aformat=channel_layouts=mono"
    a = frames(o.files[0], 50)[0]
    r = run(o, f"{g},{cuts(320, 9000)},acompressor=threshold=0.2:ratio=3")
    b = frames(r["files"][0], 50)[0]
    return {**r, "say": [f"{10 * math.log10((b ** 2).mean() / ((a ** 2).mean() + 1e-20) + 1e-20):+.1f} dB against the full sound: much under -6 means it lives in the bass", *r["say"]]}


@verb("audio", "clear", "SPEECH BED [--at 0] [--least 10]", "is the speech clear enough over music and effects: names each phrase that is not", {"--at": num(0.0), "--least": num(10.0)}, files=2)
def clear(o):
    band = "highpass=f=250,lowpass=f=5000"   # where words live
    s, b = (frames(f, 10, band)[0] ** 2 for f in o.files[:2])
    k, out = round(o.at * 100), []
    for a, e in spoken(o.files[0], 0.3):
        i, j = int(a * 100), max(int(e * 100), int(a * 100) + 1)
        under = b[i + k:j + k]
        out.append((a, e, 10 * math.log10((s[i:j].mean() + 1e-12) / ((under.mean() if len(under) else 0) + 1e-12))))
    bad = [x for x in out if x[2] < o.least]
    return {"files": [], "say": [f"speech over bed: {min(x[2] for x in out):.0f} to {max(x[2] for x in out):.0f} dB in {len(out)} phrases", *(f"LOOK {a:.2f}-{e:.2f} s: only {d:.0f} dB over it" for a, e, d in bad), "clear" if not bad else "audio duck lowers the bed there"]}


@verb("audio", "speech", "F [--gap 0.35]", "where somebody speaks and where not", {"--gap": num(0.35)})
def speech(o):
    s = spoken(o.files[0], o.gap)
    return {"files": [], "say": [f"{len(s)} parts, {sum(b - a for a, b in s):.1f} of {facts(o.files[0])[2]:.1f} s", *(f"{a:.2f} {b:.2f}" for a, b in s)]}


# ---- made from nothing: tones, noise, risers; sounds put on a point
@verb("audio", "tone", "[--what sine|sweep|white|pink|riser] [--hz 1000 | 100:8000] [--seconds 2] [--db -20]", "plain tones, sweeps, noise, or a riser with a boom at its end", {"--what": {"default": "sine"}, "--hz": {"default": ""}, "--seconds": num(2.0), "--db": num(-20.0)}, files=0)
def tone(o):
    rate, n = 48000, int(o.seconds * 48000)
    if not 0.0005 <= o.seconds <= LONG or o.db > 0:
        raise EngineError(f"--seconds up to {LONG}, --db 0 or lower")
    hz = numbers((o.hz or {"sweep": "100:8000", "riser": "200:9000"}.get(o.what, "1000")).replace(":", ","), "--hz")
    if min(hz) <= 0 or max(hz) >= rate / 2 or len(hz) > 2 or (o.what in ("sweep", "riser")) != (len(hz) == 2):
        raise EngineError("--hz 1000 for a tone, --hz 100:8000 for a sweep, under 24000")
    t, g = np.arange(n) / rate, np.random.default_rng(3)
    if o.what == "sine":
        x = np.sin(2 * np.pi * hz[0] * t)
    elif o.what in ("sweep", "riser"):
        k = math.log(hz[1] / hz[0])
        turn = 2 * np.pi * hz[0] * o.seconds / k * (np.exp(k * t / o.seconds) - 1)
        x = np.sin(turn)
        if o.what == "riser":
            size = 2048
            q = np.fft.rfftfreq(size, 1 / rate)

            def tight(S, first):
                f = hz[0] * (hz[1] / hz[0]) ** np.clip((first + np.arange(len(S))) * size / 4 / n, 0, 1)
                return S * np.exp(-0.5 * (np.log2(np.maximum(q, 1)[None] / f[:, None]) / 0.35) ** 2)[:, None]
            noise = spectral(g.normal(0, 1, (n, 2)).astype(np.float32), tight, size)
            rise = (t / o.seconds)[:, None] ** 2.5
            noise = noise / np.sqrt(smooth((noise ** 2).mean(1), 4800) + 1e-9)[:, None]
            m = int(2.2 * rate)
            u = np.arange(m) / rate
            boom = np.sin(2 * np.pi * (45 * u + 60 * 0.05 * (1 - np.exp(-u / 0.05)))) * np.exp(-u * 2.2) + 0.5 * fir(g.normal(0, 1, (m, 1)).astype(np.float32), rate, [0, 200, 1500, 24000], [0, 0, -30, -60], 1023)[:, 0] * np.exp(-u * 9)
            x = np.concatenate([(0.13 * noise + 0.08 * x[:, None]) * rise, np.repeat(boom[:, None], 2, 1)])
            x[n:] *= 0.9
    elif o.what in ("white", "pink"):
        x = g.normal(0, 1, (n, 2)).astype(np.float32)
        if o.what == "pink":
            q = np.geomspace(20, 24000, 60)
            x = fir(x, rate, np.concatenate([[0], q]), np.concatenate([[0], -10 * np.log10(q / 20)]), 8191)
        x = x / math.sqrt(float((x ** 2).mean())) / 1.414   # as strong as a sine of that loudness
    else:
        raise EngineError("--what sine, sweep, white, pink or riser")
    x = np.asarray(x, np.float32)
    x = x[:, None] if x.ndim == 1 else x
    e = min(240, n // 4)
    x[:e] *= np.linspace(0, 1, e, dtype=np.float32)[:, None]
    x[-e:] *= np.linspace(1, 0, e, dtype=np.float32)[:, None]
    return store(o, x * 10 ** (o.db / 20) * (4 if o.what == "riser" else 1), rate, say=[f"the boom is at {o.seconds:g} s"] if o.what == "riser" else ())


def hit(f):
    """The second of the strongest blow."""
    v = np.sqrt(smooth(frames(f, 2)[0] ** 2, 10))
    k = int(v.argmax())
    a = k
    while a and v[a - 1] < v[a] and v[a] > v[k] * 0.3:
        a -= 1
    return a * 0.002


@verb("audio", "peak-at", "F --at s", "cut or filled at the start so that its strongest blow falls on this second (a boom on a cut)", {"--at": num(required=True)})
def peak_at(o):
    t = hit(o.files[0])
    d = o.at - t
    if o.at < 0:
        raise EngineError("--at from 0")
    return run(o, f"adelay={d * 1000:.3f}:all=1" if d >= 0 else f"atrim={-d:.5f},asetpts=PTS-STARTPTS,afade=t=in:d={min(0.02, o.at / 2 + 1e-4):.4f}", say=[f"the blow was at {t:.2f} s: {'silence put before it' if d >= 0 else f'{-d:.2f} s cut off the start'}"])


def moves(f, most=40, least=0.12):
    """[(second, how strong)] where the picture moves or changes most, by the difference of one picture to the next."""
    p = probe(f)
    if not p["video"]:
        raise EngineError(f"{Path(f).name} is no clip")
    a, b = map(int, (p["video"].get("avg_frame_rate") or "24/1").split("/"))
    rate = a / max(b, 1)
    r = subprocess.Popen(["ffmpeg", "-v", "error", "-nostdin", "-i", str(f), "-map", "0:v:0", "-vf", "scale=96:54:flags=area,format=gray", "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
    last, d = None, []
    while len(c := r.stdout.read(96 * 54)) == 96 * 54:
        x = np.frombuffer(c, np.uint8).astype(float)
        d.append(0.0 if last is None else np.abs(x - last).mean())
        last = x
    r.wait()
    d = np.array(d)
    rise = np.maximum(d - np.median(np.lib.stride_tricks.sliding_window_view(np.pad(d, 6, "edge"), 13), 1), 0)
    out = []
    for i in np.argsort(-rise):
        if rise[i] < max(0.8, rise.max() * 0.25) or len(out) >= most:
            break
        if all(abs(i - j) / rate >= least for j, _ in out):
            out.append((int(i), float(rise[i])))
    return sorted((i / rate, s) for i, s in out)


@verb("audio", "foley", "CLIP --sound HIT [--sound HIT2 ...] [--db 0]", "a sound track with a hit on every sudden movement of a clip, the strong ones louder; several hits take turns", {"--sound": {"action": "append", "required": True}, "--db": num(0.0)})
def foley(o):
    m = moves(o.files[0])
    if not m:
        raise EngineError("no sudden movement found in this clip: audio place takes the seconds from you")
    if lost := [f for f in o.sound if not Path(f).is_file()]:
        raise EngineError(f"no such file: {lost[0]}")
    s = [(load(f, 48000, 2)[0], onset(f)) for f in o.sound]
    n, best = int(probe(o.files[0])["seconds"] * 48000), max(k for _, k in m)
    y = np.zeros((n, 2), np.float32)
    for i, (t, k) in enumerate(m):
        x, a = s[i % len(s)]
        x = x[int(a * 48000):] * 10 ** ((o.db + max(-9, 10 * math.log10(k / best))) / 20)
        j = int(t * 48000)
        y[j:j + len(x)] += x[:n - j]
    return store(o, y, 48000, out=Path(f"{o.out}.flac"), say=["hits at " + ", ".join(f"{t:.2f}" for t, _ in m) + " s", "video dub puts it on the clip"])


# ---- speech and effects with the models (graphics card)
def asked_words(t):
    if bad := media.strange(t):
        raise EngineError(f"the voice reads [{bad[0]}] aloud: it knows [" + "], [".join(media.FEEL) + "]")


def sample_of(f, words=None):
    sec = facts(f)[2]
    if not 2.5 <= sec <= 20:
        raise EngineError(f"the voice sample {Path(f).name} is {sec:.1f} s: use 3 to 10 s of one clear voice")
    return words or media.hear(f)["text"]


@verb("voice", "read", "--ref VOICE --text @file [--ref-text ...] [--speed 1.0] [--seed 1]", "reads a long text aloud, parted at the ends of sentences (graphics card)",
      {"--ref": {"required": True}, "--text": {"required": True}, "--ref-text": {}, "--speed": num(1.0), "--seed": whole(1)}, files=0)
def read_aloud(o):
    asked_words(o.text)
    g = Graph()
    a = g.add("OmniVoiceLongformTTS", model="OmniVoice", text=o.text.strip(), ref_text=sample_of(o.ref, o.ref_text), ref_audio=g.add("LoadAudio", audio=engine.put(o.ref)), seed=o.seed, speed=o.speed, duration=0.0, words_per_chunk=60)
    g.add("SaveAudio", audio=a, filename_prefix="kit/v")
    r = engine.run(g, out=o.out, tag="voice.read", size=f"{len(o.text.split())}w", seed=o.seed, prompt=o.text)
    media.peak_down(r["files"][0])
    return r


@verb("voice", "talk", '--ref A --ref B --text "1: Good evening. / 2: You are late." [--pause 0.3] [--seed 1]', "a talk between 2 to 10 voices in one go; the number is the voice, / or a new line parts the turns (graphics card)",
      {"--ref": {"action": "append", "required": True}, "--text": {"required": True}, "--pause": num(0.3), "--speed": num(1.0), "--seed": whole(1)}, files=0)
def talk(o):
    asked_words(o.text)
    n = len(o.ref)
    if not 2 <= n <= 10:
        raise EngineError("--ref once for each voice, 2 to 10")
    if lost := [f for f in o.ref if not Path(f).is_file()]:
        raise EngineError(f"no such file: {lost[0]}")
    turns = [re.fullmatch(r"\s*(\d+)\s*:\s*(.+?)\s*", l) for l in re.split(r"\n|\s/\s", o.text) if l.strip()]
    if not turns or not all(turns) or any(not 1 <= int(t[1]) <= n for t in turns):
        raise EngineError(f"each turn is written 1: words, with a number from 1 to {n}")
    g, voices = Graph(), {}
    for i, f in enumerate(o.ref, 1):
        voices[f"num_speakers.speaker_{i}_ref_text"] = sample_of(f)
        voices[f"num_speakers.speaker_{i}_audio"] = g.add("LoadAudio", audio=engine.put(f))
        voices[f"num_speakers.speaker_{i}_instruct"] = ""
    a = g.add("OmniVoiceMultiSpeakerTTS", model="OmniVoice", text="\n".join(f"[Speaker_{t[1]}]: {t[2]}" for t in turns), seed=o.seed, speed=o.speed, pause_between_speakers=o.pause, num_speakers=str(n), **voices)
    g.add("SaveAudio", audio=a, filename_prefix="kit/v")
    r = engine.run(g, out=o.out, tag="voice.talk", size=f"{len(o.text.split())}w", seed=o.seed, prompt=o.text)
    media.peak_down(r["files"][0])
    return r


def hush(a):
    """A command of media.py inside another verb, without its lines."""
    with contextlib.redirect_stdout(io.StringIO()):
        media.main([str(x) for x in (*a, "--wait", engine.WAIT or 100)])   # waits for the card as long as the caller would


@verb("voice", "fix-word", 'F --text "what is said" --to "what should be said" [--seed 1]', "one word or more changes in a finished recording, the rest stays (graphics card)", {"--text": {"required": True}, "--to": {"required": True, "dest": "new"}, "--seed": whole(1)})
def fix_word(o):
    import words
    a, b = o.text.split(), o.new.split()
    same = [m for m in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes() if m[0] != "equal"]
    if not same:
        raise EngineError("--text and --to are the same")
    (i, j), (k, l) = (same[0][1], same[-1][2]), (same[0][3], same[-1][4])
    with temp() as d:
        old = d / ("old" + Path(o.files[0]).suffix)
        shutil.copyfile(o.files[0], old)
        x, rate = load(old, ch=2)
        t = words.times(old, o.text)
        hush(["voice", "clone", "--ref", old, "--ref-text", o.text, "--text", o.new, "--seed", o.seed, "--out", d / "new"])
        y, _ = load(d / "new.flac", rate, 2)
        u = words.times(d / "new.flac", o.new)
        vx, vy = smooth(np.abs(x).max(1), rate // 200), smooth(np.abs(y).max(1), rate // 200)

        def still(v, a_, b_, sec):   # the quietest moment between two words
            m, n = int(max(0, min(a_, b_) - 0.05) * rate), int(min(sec, max(a_, b_) + 0.05) * rate)
            return (m + int(v[m:n].argmin())) / rate if n > m else a_
        sx, sy = len(x) / rate, len(y) / rate
        p = still(vx, t[i - 1][1], t[i][0] if i < len(t) else sx, sx) if i else 0.0
        q = still(vx, t[j - 1][1], t[j][0], sx) if j < len(t) else sx
        r = still(vy, u[k - 1][1], u[k][0] if k < len(u) else sy, sy) if k else 0.0
        s = still(vy, u[l - 1][1], u[l][0], sy) if l < len(u) else sy
        y, _, _ = toned(y, rate, thirds(power(x), rate), 8)
        return store(o, joined([z for z in ((x, 0, p), (y, r, s), (x, q, sx)) if z[2] - z[1] > 1e-3], rate, 0.02), rate, say=[f"{p:.2f}-{q:.2f} s is new: {' '.join(b[k:l]) or 'nothing, the word is out'}"])


@verb("voice", "srt", "F [--language en]", "a captions file straight from a recording or clip (graphics card)", {"--language": {}})
def srt(o):
    import film
    h = media.hear(o.files[0], o.language, facts(o.files[0])[2] > 25)
    if not h["words"]:
        raise EngineError("no words heard")
    out = Path(f"{o.out}.srt")
    film.srt(out, film.rows([(h["words"][0][0], h["words"][-1][1], h["text"], h["words"])], facts(o.files[0])[2]))
    return {"files": [out], "say": ["read it once: names are often misheard"]}


FILL = {"um", "uh", "uhm", "umm", "erm", "er", "hmm", "mm", "mhm", "ah", "äh", "ähm", "euh", "हम्म", "अं"}


@verb("voice", "drop-fillers", "F [--language en]", "takes um, uh and doubled words out (graphics card)", {"--language": {}})
def drop_fillers(o):
    w = media.hear(o.files[0], o.language)["words"]
    bare = lambda t: re.sub(r"[^\w]", "", t.lower())
    out = [k for k, x in enumerate(w) if bare(x[2]) in FILL or k + 1 < len(w) and bare(x[2]) and bare(x[2]) == bare(w[k + 1][2]) and w[k + 1][0] - x[1] < 0.5]
    if not out:
        raise EngineError("no filler heard: this listener leaves some out by itself")
    x, rate = load(o.files[0])
    keep, t = [], 0.0
    for k in out:
        a, b = w[k][0], w[k + 1][0] if k + 1 < len(w) and w[k + 1][0] - w[k][1] < 0.4 else w[k][1]
        if a - t > 0.02:
            keep.append((x, t, a))
        t = max(t, b)
    keep.append((x, t, len(x) / rate))
    return store(o, joined(keep, rate, 0.012), rate, say=["out: " + ", ".join(f"{w[k][2]} at {w[k][0]:.1f} s" for k in out)])


def tidy(f, sec):
    """As sfx make leaves it: exact length, soft end, safe peak."""
    t = f.with_name(f.stem + ".tmp" + f.suffix)
    ff("-i", f, "-af", f"atrim=0:{sec},afade=t=out:st={sec - min(0.3, sec / 4)}:d={min(0.3, sec / 4)}", t)
    patient(lambda: t.replace(f))
    media.peak_down(f)


def effect(o, text, latent, denoise, batch, tag, size, sec):
    """Stable Audio, from noise or from a sound."""
    g = Graph()
    m = g.add("CheckpointLoaderSimple", ckpt_name="stable_audio_3_small_sfx.safetensors")
    c = g.add("CLIPLoader", clip_name="t5gemma_b_b_ul2.safetensors", type="stable_audio")
    s = g.add("KSampler", model=m, positive=g.add("CLIPTextEncode", clip=c, text=text), negative=g.add("CLIPTextEncode", clip=c, text=""), latent_image=latent(g, Graph.out(m, 2)),
              seed=o.seed, steps=8, cfg=1.0, sampler_name="lcm", scheduler="simple", denoise=denoise)
    g.add("SaveAudio", audio=g.add("VAEDecodeAudio", samples=s, vae=Graph.out(m, 2)), filename_prefix="kit/s")
    return engine.run(g, out=o.out, tag=tag, size=size, seed=o.seed, prompt=text)


@verb("sfx", "choices", "--text ... [--count 4] [--seconds 8] [--seed 0]", "several versions of one effect to choose from, in one go (graphics card)", {"--text": {"required": True}, "--count": whole(4), "--seconds": num(8.0), "--seed": whole(0)}, files=0)
def choices(o):
    if not 2 <= o.count <= 12:
        raise EngineError("--count 2 to 12")
    r = effect(o, o.text, lambda g, vae: g.add("EmptyLatentAudio", seconds=o.seconds + media.SFX_TAIL, batch_size=o.count), 1.0, o.count, "sfx.choices", f"{o.seconds * o.count:g}s", o.seconds)
    for f in r["files"]:
        tidy(f, o.seconds)
    return r


def as_source(d, f, sec=None):
    """A sound as the effect model wants it, silence after it up to sec."""
    ff("-i", f, "-filter_complex", f"{two((0, facts(f)[1]))},aresample=44100{f',apad,atrim=0:{sec}' if sec else ''}[z]", "-map", "[z]", d / "source.wav")
    return engine.put(d / "source.wav")


@verb("sfx", "change", "F --text ... [--keep 0.4] [--seed 0]", "turns a sound into another with the same rhythm; --keep: how much of the old stays, 0 to 0.9 (graphics card)", {"--text": {"required": True}, "--keep": num(0.4), "--seed": whole(0)})
def change_sound(o):
    if not 0 <= o.keep <= 0.9:
        raise EngineError("--keep 0 to 0.9")
    sec = facts(o.files[0])[2]
    with temp() as d:
        src = as_source(d, o.files[0], sec + 1)
        r = effect(o, o.text, lambda g, vae: g.add("VAEEncodeAudio", audio=g.add("LoadAudio", audio=src), vae=vae), 1 - o.keep, 1, "sfx.change", f"{sec:g}s", sec)
    tidy(r["files"][0], sec)
    return r


@verb("sfx", "longer", "F --seconds N [--text ...] [--seed 0]", "an effect goes on where it ends; what was there stays (graphics card)", {"--seconds": num(required=True), "--text": {"default": ""}, "--seed": whole(0)})
def longer(o):
    sec = facts(o.files[0])[2]
    lead = min(0.5, sec / 4)   # this much of the old end is made again, so that there is something to fade over
    if o.seconds <= sec:
        raise EngineError(f"it is {sec:.1f} s already")

    def latent(g, vae):
        s = g.add("VAEEncodeAudio", audio=g.add("LoadAudio", audio=src), vae=vae)
        n = round(full * 44100 / 2048 / 2) * 2
        old = max(1, int((sec - lead) / full * n))
        mask = g.add("MaskComposite", destination=g.add("SolidMask", value=1.0, width=n, height=1), source=g.add("SolidMask", value=0.0, width=old, height=1), x=0, y=0, operation="multiply")
        return g.add("SetLatentNoiseMask", samples=s, mask=mask)
    full = o.seconds + media.SFX_TAIL
    with temp() as d:
        src = as_source(d, o.files[0], full)
        r = effect(o, o.text or "the same sound goes on", latent, 1.0, 1, "sfx.longer", f"{o.seconds:g}s", o.seconds)
    f = r["files"][0]
    x, _ = load(o.files[0], 48000, 2)
    y, _ = load(f, 48000, 2)
    k = int((sec - lead) * 48000)
    w = int(0.1 * 48000)
    g = math.sqrt(float((x[k:k + w * 4] ** 2).mean()) / (float((y[k:k + w * 4] ** 2).mean()) + 1e-12))
    y *= min(max(g, 0.25), 4)
    out = store(o, joined([(x, 0, k / 48000 + 0.1), (y, k / 48000 + 0.1, o.seconds)], 48000, 0.1), 48000, out=f)
    return {**r, "say": out["say"]}


# ---- songs: beats, bars, key, chords
def grid(f):
    """{"tempo", "beats", "bars", "regular", "sec"}: beats of the whole file. A steady song gets an exact grid, sharpened on the blows themselves."""
    import beats
    sec = facts(f)[2]
    with temp() as d:   # beats.py writes beside what it hears
        ff("-i", f, "-map", "0:a:0", "-ar", 44100, "-c:a", "pcm_s16le", d / "x.wav")
        try:
            q = beats.find(d / "x.wav", beats.score(f))
        except No as e:
            raise EngineError(str(e).replace("x.wav", Path(f).name)) from None
    b = np.array(q["beats"])
    per = float(np.median(np.diff(b)))
    k = np.concatenate([[0], np.cumsum(np.round(np.diff(b) / per))])
    per, t0 = np.polyfit(k, b, 1)
    regular = bool(np.abs(b - t0 - k * per).max() < 0.06 and q["steady"] > 0.8)
    one = int(np.abs(b - q["bars"][0]).argmin()) if q["bars"] else 0
    v = np.sqrt(smooth(frames(f, 1, "highpass=f=120")[0] ** 2, 6))
    rise = np.maximum(np.concatenate([v[6:], np.repeat(v[-1:], 6)]) - v, 0)   # strongest 3 ms before a blow
    rise = smooth(rise, 4)
    rise /= rise.max() + 1e-12

    def strong(p, t):
        i = np.round((t + p * np.arange(int((sec - t) / p) + 1)) * 1000).astype(int)
        return rise[i[(i >= 0) & (i < len(rise))]].mean()
    if regular:
        best = max(((strong(p, t0 + s), p, t0 + s) for p in per * (1 + np.linspace(-0.002, 0.002, 21)) for s in np.arange(-0.06, 0.0601, 0.002)), key=lambda q_: q_[0])
        per, t0 = best[1], best[2] + 0.003
        k0 = math.ceil((-0.02 - t0) / per)
        b = np.maximum(t0 + per * np.arange(k0, int((sec - 0.05 - t0) / per) + 1), 0)
        first = one_of_four(f, b, (int(k[one]) - k0) % 4)
    else:
        i = np.arange(-60, 61, 2)
        s = i[int(np.argmax([rise[np.clip(np.round(b * 1000).astype(int) + j, 0, len(rise) - 1)].mean() for j in i]))] / 1000
        b, first = np.maximum(b + s + 0.003, 0), one % 4
    return {"tempo": 60 / per, "beats": b, "bars": b[first::4], "regular": regular, "sec": sec, "per": per}


def fine(x, a, y, b, rate):
    """b moved by up to 6 ms so that y there runs in step with x at a: to the sample, where both play the same."""
    n, m = int(0.12 * rate), int(0.006 * rate)
    i, j = int(round((a - 0.03) * rate)), int(round((b - 0.03) * rate))
    if i < 0 or j < m or i + n > len(x) or j + n + m > len(y):
        return b
    k, sure = lag(x[i:i + n].mean(1), y[j - m:j + n + m].mean(1), rate, 2 * m)
    return b + (k - m) / rate if sure > 0.5 and 0 <= k <= 2 * m else b


def bar_near(g, t):
    return float(g["bars"][np.abs(g["bars"] - t).argmin()])


def one_of_four(f, b, guess):
    """Which of four beats is the first of the bar: the loudest blow, and where the chord changes. guess: what the bass says."""
    v = frames(f)[0]
    c, hop = chroma(f)
    c = c / (np.linalg.norm(c, axis=1, keepdims=True) + 1e-9)
    per, hits_, new = b[1] - b[0], [], []
    for t in b:
        i, m, w = int(t * 100), int(t / hop), max(1, int(per * 0.8 / hop))
        hits_.append(math.sqrt(float((v[i:i + 4] ** 2).mean())) if i < len(v) else 0)
        p, q = c[max(0, m - w):m], c[m + 1:m + 1 + w]
        new.append(1 - float(p.mean(0) @ q.mean(0)) / (np.linalg.norm(p.mean(0)) * np.linalg.norm(q.mean(0)) + 1e-9) if len(p) and len(q) else np.nan)
    hits_, new = np.array(hits_), np.array(new)
    a = np.array([np.median(hits_[k::4]) for k in range(4)])
    n = np.array([np.nanmedian(new[k::4]) if np.isfinite(new[k::4]).any() else 0 for k in range(4)])
    s = (a - a.mean()) / (a.max() + 1e-9) * 2 + (n - n.mean()) / (n.max() + 0.05)
    s[guess] += 0.25
    return int(s.argmax())


def steady(g, f):
    if not g["regular"]:
        raise EngineError(f"the beat of {Path(f).name} is not steady: song steady makes it so")
    return g


def chroma(f, hop=0.1):
    """How strong each of the 12 notes is, every 0.1 s: only tones that stand out, drums and hiss count little."""
    x, r = load(f, 11025, 1)
    heard(x, f)
    n, h = 4096, int(hop * 11025)
    p = np.pad(x[:, 0], (n // 2, n))
    k = max(1, len(x) // h)
    hz = np.fft.rfftfreq(n, 1 / r)
    on = np.flatnonzero((hz > 60) & (hz < 2100))
    note = 69 + 12 * np.log2(hz[on] / 440)
    W = np.stack([np.exp(-0.5 * (((note - c + 6) % 12 - 6) / 0.35) ** 2) for c in range(12)], 1) / (1 + (hz[on] / 900) ** 2)[:, None]
    out = []
    for i in range(0, k, 1000):
        s = np.lib.stride_tricks.sliding_window_view(p, n)[i * h:(i + 1000) * h:h][:k - i]
        m = np.abs(np.fft.rfft(s * np.blackman(n), axis=1))
        a, l, u = m[:, on], m[:, on - 1], m[:, on + 1]
        out.append(np.where((a >= l) & (a >= u) & (a > 0.04 * m.max(1, keepdims=True)), a, 0) @ W)
    c = np.sqrt(np.concatenate(out))
    return c, h / r


HOME_MAJOR = np.array([6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88])   # Krumhansl: how well each note fits a key
HOME_MINOR = np.array([6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17])


def keys(c):
    """[(how well, name)] best first."""
    m = c.mean(0)
    return sorted(((float(np.corrcoef(m, np.roll(p, k))[0, 1]), NOTES[k] + s) for k in range(12) for p, s in ((HOME_MAJOR, ""), (HOME_MINOR, "m"))), reverse=True)


@verb("song", "key", "F", "in which key it is, and the second guess")
def key(o):
    k = keys(chroma(o.files[0])[0])
    if k[0][0] < 0.3:
        raise EngineError("no clear key: is it music with tones?")
    s = Path(o.files[0]).with_suffix(".abc")
    m = re.search(r"(?m)^K:\s*(\S+)", s.read_text("utf-8", "replace")) if s.is_file() else None
    return {"files": [], "say": [f"key {k[0][1]} ({k[0][0]:.2f}), then {k[1][1]} ({k[1][0]:.2f})", *([f"its score says {m[1]}"] if m else [])]}


def chord_line(f, long=0.4):
    """[(from, to, chord)]"""
    c, hop = chroma(f)
    c = np.stack([smooth(c[:, k], 3) for k in range(12)], 1)
    T, names = [], []
    for k in range(12):
        for s, name in (((0, 4, 7), ""), ((0, 3, 7), "m")):
            t = np.zeros(12)
            t[[(k + i) % 12 for i in s]] = 1
            T.append(t / math.sqrt(3)), names.append(NOTES[k] + name)
    v = c / (np.linalg.norm(c, axis=1, keepdims=True) + 1e-9) @ np.array(T).T
    stay, back, best = 0.6 * long / hop / 4, [], v[0].copy()
    for row in v[1:]:   # changing costs something: no chord for one tenth of a second
        j = int(best.argmax())
        go = best[j] - stay > best
        back.append(np.where(go, j, np.arange(24)))
        best = np.where(go, best[j] - stay, best) + row
    k = [int(best.argmax())]
    for b in reversed(back):
        k.append(int(b[k[-1]]))
    k, out = k[::-1], []
    loud = np.linalg.norm(c, axis=1) > 0.05 * np.linalg.norm(c, axis=1).max()
    for i, q in enumerate(k):
        q = names[q] if loud[i] else "-"
        if out and out[-1][2] == q:
            out[-1][1] = (i + 1) * hop
        else:
            out.append([i * hop, (i + 1) * hop, q])
    return [tuple(x) for x in out if x[1] - x[0] >= 0.25]


@verb("song", "chords", "F", "its chords with their seconds, also as .json")
def chords(o):
    s = [(round(a, 2), round(b, 2), n) for a, b, n in chord_line(o.files[0])]
    out = Path(f"{o.out}.json")
    out.write_text(json.dumps(s), "utf-8")
    return {"files": [out], "say": [" ".join(n for *_, n in s), *(f"{a:.2f} {n}" for a, _, n in s[:24])]}


@verb("song", "sections", "F", "where its parts begin; the same letter = the same music")
def sections(o):
    f = o.files[0]
    g = grid(f)
    c, hop = chroma(f)
    x, rate = load(f, 22050, 1)
    b = [t for t in g["bars"] if t < g["sec"] - 0.4]
    ends = [*b[1:], g["sec"]]
    if len(b) < 8:
        raise EngineError("under 8 bars: that is one part")
    E = [thirds(power(x[int(s * rate):int(e * rate)], 4096), rate, 60, 8000)[1] for s, e in zip(b, ends)]
    E = np.array(E)
    E = np.clip((E - E.mean(0)) / 6, -2, 2) * 0.35
    C = np.array([c[int(s / hop):max(int(e / hop), int(s / hop) + 1)].mean(0) for s, e in zip(b, ends)])
    C /= np.linalg.norm(C, axis=1, keepdims=True) + 1e-9
    V = np.concatenate([(C - C.mean(0)) * 4, E], 1)
    far = lambda p, q: float(np.sqrt(((p.mean(0) - q.mean(0)) ** 2).mean()))
    new = np.array([far(V[max(0, i - 4):i], V[i:i + 4]) if 2 <= i <= len(V) - 2 else 0 for i in range(len(V))])
    at = [0]
    for i in np.argsort(-new):
        if new[i] < max(0.12, new.max() * 0.4):
            break
        if all(abs(i - j) >= 4 for j in at) and len(V) - i >= 4:
            at.append(int(i))
    at = sorted(at)
    parts, names, seen_ = list(zip(at, [*at[1:], len(b)])), [], []
    for s, e in parts:
        n = next((k for k, p in enumerate(seen_) if far(p, V[s:e]) < max(0.12, new.max() * 0.4)), None)
        if n is None:
            seen_.append(V[s:e])
            n = len(seen_) - 1
        names.append(chr(65 + n % 26))
    rows = [(round(b[s] if s else 0.0, 2), n, e - s) for (s, e), n in zip(parts, names)]
    out = Path(f"{o.out}.json")
    out.write_text(json.dumps(rows), "utf-8")
    return {"files": [out], "say": [" ".join(names), *(f"{t:.2f} {n}, {k} bars" for t, n, k in rows)]}


def fitted(f, out, tempo=1.0, half=0.0):
    """Another tempo and key, one step, high quality."""
    ff("-i", f, "-filter_complex", f"{two((0, facts(f)[1]))}{f',rubberband=tempo={tempo:.7f}:pitch={2 ** (half / 12):.7f}:pitchq=quality' if abs(tempo - 1) > 1e-5 or half else ''}[z]", "-map", "[z]", *F32, out)
    return out


def in_step(o, f, d, bpm, first=None, own=None, half=0.0):
    """f at that tempo with a bar line at `first` seconds (None: at its own place). (samples at 48 kHz, its grid, factor)"""
    g = steady(own or grid(f), f)
    k = bpm / g["tempo"]
    for m in (2, 0.5):   # 70 and 140 are the same beat, counted otherwise
        k = k * m if abs(math.log(k * m)) < abs(math.log(k)) else k
    if not 0.7 < k < 1.45:
        raise EngineError(f"{Path(f).name} has {g['tempo']:.1f} beats a minute, {bpm:.1f} is too far away")
    x, _ = load(fitted(f, Path(d) / f"{Path(f).stem}-{id(o)}.wav", k, half), 48000, 2)
    per, bar = g["per"] / k, 4 * g["per"] / k
    at = g["bars"][0] / k
    if first is not None:
        move_ = first - at
        move_ = move_ if abs(move_) < bar / 2 else (move_ + bar / 2) % bar - bar / 2
        n = round(move_ * 48000)
        x = np.pad(x, ((n, 0), (0, 0))) if n > 0 else x[-n:]
        at += move_
    return x, {"tempo": 60 / per, "per": per, "beats": np.arange(at % per, len(x) / 48000, per), "bars": np.arange(at % bar, len(x) / 48000, bar), "regular": True, "sec": len(x) / 48000}, k


@verb("song", "match", "F --to OTHER | --bpm 120 [--key]", "brings a song to the tempo of another and its bars onto the other's; --key: into its key too", {"--to": {"dest": "ref"}, "--bpm": num(), "--key": {"action": "store_true"}})
def match(o):
    if bool(o.ref) == bool(o.bpm):
        raise EngineError("--to another song, or --bpm")
    if o.ref and not Path(o.ref).is_file():
        raise EngineError(f"no such file: {o.ref}")
    f = o.files[0]
    half = key_step(f, o.ref) if o.key and o.ref else 0
    a = steady(grid(o.ref), o.ref) if o.ref else {"tempo": o.bpm, "bars": [None]}
    with temp() as d:
        x, g, k = in_step(o, f, d, a["tempo"], a["bars"][0], half=half)
        say = [f"speed x{k:.3f}, now {g['tempo']:.2f} beats a minute, first bar at {g['bars'][0]:.2f} s" + (f", {half:+d} half tones" if half else "")]
        if not 0.88 < k < 1.12:
            say.append("more than 12 %: listen, drums smear")
        return store(o, x, 48000, say=say)


def key_step(f, ref):
    """Half tones that bring f into the key of ref, or into its relative."""
    home = lambda n: (key_of(n)[0] + (3 if n.endswith("m") else 0)) % 12
    return (home(keys(chroma(ref)[0])[0][1]) - home(keys(chroma(f)[0])[0][1]) + 6) % 12 - 6


# ---- songs: bars out, in, again, joined
@verb("song", "splice", "A B [A ...] --at 8,16", "the best parts of several takes: from each second on the next file, joined on the nearest bar", {"--at": {"required": True}}, files=2)
def splice(o):
    at = numbers(o.at, "--at", len(o.files) - 1)
    if at != sorted(set(at)):
        raise EngineError("--at rises: one second for each change")
    with temp() as d:
        x, say = bars_joined(o, [(f, None) for f in o.files], at, d)
    return store(o, x, 48000, say=say)


def bars_joined(o, takes, at, d):
    """Takes of one tempo one after the other, changing on a bar line of the first."""
    names = [f for f, _ in takes]
    first = steady(grid(names[0]), names[0])
    lv = levels(names[0])["lufs"]
    got = {names[0]: (load(names[0], 48000, 2)[0], first)}
    for f in dict.fromkeys(names[1:]):
        if f in got:
            continue
        g = steady(grid(f), f)
        k = first["tempo"] / g["tempo"]
        if not 0.94 < k < 1.06:
            raise EngineError(f"{Path(f).name} has {g['tempo']:.1f} beats a minute, the first {first['tempo']:.1f}: song match first")
        y, g, _ = in_step(o, f, d, first["tempo"] if abs(k - 1) > 0.0005 else g["tempo"], own=g)
        got[f] = (y * 10 ** (np.clip(lv - levels(f)["lufs"], -6, 6) / 20), g)
    parts, t, say, here = [], 0.0, [], 0.0
    off = {names[0]: 0.0}   # how far each take is moved: when it comes back it stands where it stood
    for k, f in enumerate(names):
        x, _ = got[f]
        if k == len(at):
            parts.append((x, here, len(x) / 48000))
            break
        step = at[k] - (at[k - 1] if k else 0)
        goal = bar_near(g, here + step)
        if goal <= here + 0.5:
            raise EngineError(f"--at {at[k]:g}: less than a bar after the change before it")
        y, h = got[names[k + 1]]
        n = int(np.abs(h["bars"] - goal).argmin())   # the same bar of the next take
        if abs(h["bars"][n] - goal) > 4 * h["per"]:
            raise EngineError(f"{Path(names[k + 1]).name} ends before {goal:.1f} s")
        parts.append((x, here, goal - 0.004))   # the blow on the one comes from the new take
        t += goal - 0.004 - here   # as long as the result is so far
        say.append(f"{Path(names[k + 1]).name} from its {h['bars'][n]:.2f} s on, at {t + 0.004:.2f} s")
        here = fine(x, goal, y, float(h["bars"][n]), 48000) - 0.004
        old = off.setdefault(names[k + 1], here - t)
        if abs(here - t - old) < 0.01:
            here = t + old
        at = [*at[:k], at[k] + (t - at[k]), *at[k + 1:]]
    return joined(parts, 48000, 0.04), say


@verb("song", "drop", "F --from s --to s", "takes a section out, moved to whole bars; the beat goes on", SPAN)
def drop(o):
    f = o.files[0]
    a, b = ab(o, facts(f)[2], "section")
    g = steady(grid(f), f)
    a, b = bar_near(g, a), bar_near(g, b)
    if b - a < 0.5:
        raise EngineError("less than a bar")
    x, rate = load(f)
    b = fine(x, a, x, b, rate)
    e = 0.004
    n = len(x) / rate
    return store(o, joined([p for p in ((x, 0, a - e), (x, b - e, n)) if p[2] > p[1] + 0.05], rate, 0.04), rate, say=[f"out: {a:.2f}-{b:.2f} s, {round((b - a) / g['per'] / 4)} bars"])


@verb("song", "loop", "F [--bars N] [--from s]", "a music loop of whole bars without a seam: the place that fits best, or from a second on", {"--bars": whole(), "--from": num(dest="start")})
def song_loop(o):
    f = o.files[0]
    g = steady(grid(f), f)
    x, rate = load(f)
    c, hop = chroma(f)
    v = smooth(frames(f, 100)[0], 3)
    c = np.concatenate([c[:len(v)] / (c.max() + 1e-9), (v / v.max())[:len(c), None]], 1)
    bars, bar = g["bars"], 4 * g["per"]
    near_, best = int(bar / hop), None
    for n in ([o.bars] if o.bars else (8, 4, 2, 1)):
        for s in bars if o.start is None else [bar_near(g, o.start)]:
            e = s + n * bar
            if n < 1 or e > g["sec"] + 0.02:
                continue
            i, j = int(s / hop), int(e / hop)
            m = min(near_, len(c) - j)
            unlike = float(np.abs(c[i:i + m] - c[j:j + m]).mean()) if m > 3 else 0.2   # what comes after the end sounds like the start
            q = unlike - 0.02 * math.log2(n) + (0.05 if s < 0.01 else 0)
            if best is None or q < best[0]:
                best = (q, s, n)
    if not best:
        raise EngineError(f"the song has {len(bars)} bars, not {o.bars}")
    _, s, n = best
    e, w = 0.003, int(0.03 * rate)
    i = max(0, int((s - e) * rate))
    L = round(n * bar * rate)
    y = np.pad(x[i:i + L], ((0, max(0, i + L - len(x))), (0, 0)))
    if i >= w:   # the end leads into the start as the song itself does
        r = (np.arange(w) / w * np.pi / 2)[:, None].astype(np.float32)
        y[-w:] = y[-w:] * np.cos(r) ** 2 + x[i - w:i] * np.sin(r) ** 2
    else:
        y[-w // 4:] *= np.linspace(1, 0, len(y[-w // 4:]), dtype=np.float32)[:, None]
    return store(o, y, rate, say=[f"{n} bars from {s:.2f} s, {L / rate:.3f} s, {g['tempo']:.1f} beats a minute"])


def ring(x, rate, b, beat, tail):
    """The music up to b seconds, its last blow rings on in a hall."""
    i, n = int(b * rate), int(min(beat, 0.6) * rate)
    end = x[i:i + n] * (np.cos(np.linspace(0, np.pi / 2, len(x[i:i + n]))) ** 2)[:, None]
    h = dying(rate, tail, x.shape[1])
    w = conv(end.astype(np.float32), h)
    w *= 0.35 * np.abs(end).max() / (np.abs(w).max() + 1e-9)
    y = np.zeros((i + max(len(w), len(end)), x.shape[1]), np.float32)
    y[:i] = x[:i]
    y[i:i + len(end)] += end.astype(np.float32)
    y[i:i + len(w)] += w
    y = y[:i + int(tail * rate)].copy()
    f = min(int(0.3 * rate), len(y) - i)
    y[-f:] *= np.linspace(1, 0, f)[:, None].astype(np.float32)
    return y


@verb("song", "end", "F --at s [--tail 2.2]", "a real end: the last blow falls on this second, then it rings out", {"--at": num(required=True), "--tail": num(2.2)})
def end(o):
    f = o.files[0]
    g = steady(grid(f), f)
    b = min((t for t in g["bars"] if t > 0.5), key=lambda t: abs(t - o.at), default=0)
    if not b or not 0.94 < o.at / b < 1.06:
        b = min((t for t in g["beats"] if t > 0.5), key=lambda t: abs(t - o.at))
    if not 0.94 < o.at / b < 1.06:
        raise EngineError(f"the nearest beat is at {b:.2f} s: beats.py fit brings the music nearer to {o.at:g} s first")
    with temp() as d:
        x, rate = load(fitted(f, d / "a.wav", b / o.at) if abs(o.at / b - 1) > 1e-4 else f)
    return store(o, ring(x, rate, max(0, o.at - 0.004), g["per"], o.tail), rate, say=[f"it stopped on the beat at {b:.2f} s, speed x{b / o.at:.3f}"])


@verb("song", "sting", "F [--seconds 3] [--from s]", "a short sting out of a longer piece, with a clear end: from its strongest bar, or from a second", {"--seconds": num(3.0), "--from": num(dest="start")})
def sting(o):
    f = o.files[0]
    g = steady(grid(f), f)
    if not 1 <= o.seconds <= 12:
        raise EngineError("--seconds 1 to 12")
    n = max(1, int((o.seconds - 1.2) / g["per"]))
    v = frames(f)[0]
    ok = [t for t in g["bars"] if t + (n + 1) * g["per"] < g["sec"]]
    if not ok:
        raise EngineError("the piece is too short for that")
    a = bar_near(g, o.start) if o.start is not None else max(ok, key=lambda t: (v[int(t * 100):int((t + g["per"]) * 100)] ** 2).sum())
    x, rate = load(f)
    y = ring(x[max(0, int((a - 0.004) * rate)):], rate, n * g["per"], g["per"], max(0.4, o.seconds - n * g["per"] - g["per"] * 0.6))
    L = int(o.seconds * rate)
    y = np.pad(y, ((0, max(0, L - len(y))), (0, 0)))[:L].copy()
    y[:int(0.004 * rate)] *= np.linspace(0, 1, int(0.004 * rate), dtype=np.float32)[:, None]
    k = int(0.35 * rate)
    y[-k:] *= (np.linspace(1, 0, k, dtype=np.float32) ** 2)[:, None]
    return store(o, y, rate, say=[f"{n} beats from {a:.2f} s, then it rings out"])


@verb("song", "hits", "F --at 4.1,10.2", "music whose beats fall on given seconds of the picture; a little faster or slower between them, 6 % at most", {"--at": {"required": True}})
def hits(o):
    f = o.files[0]
    g = grid(f)
    at = numbers(o.at, "--at")
    src, dst, most = [0.0], [0.0], 0
    if at != sorted(set(at)) or at[0] <= 0:
        raise EngineError("--at are rising seconds over 0")
    for t in at:
        k = np.array([b for b in g["beats"] if b > src[-1] + 0.2])
        r = (k - src[-1]) / (t - dst[-1])
        if not len(k) or abs(r[np.abs(r - 1).argmin()] - 1) > 0.06:
            raise EngineError(f"no beat can come to {t:g} s without being heard" + (f" (the nearest needs {r[np.abs(r - 1).argmin()] - 1:+.0%})" if len(k) else ", the music is over") + ": move the picture, or give the song another tempo (song make with a Q: in the score)")
        src.append(float(k[np.abs(r - 1).argmin()])), dst.append(t)
        most = max(most, abs(r[np.abs(r - 1).argmin()] - 1))
    x, rate = load(f)
    left = len(x) / rate - src[-1]
    return store(o, stretch(x, rate, [*src, src[-1] + left], [*dst, dst[-1] + left], 0.08), rate, say=["beats " + ", ".join(f"{a:.2f} -> {b:g}" for a, b in zip(src[1:], dst[1:])) + f" s, speed changed by {most:.1%} at most"])


@verb("song", "steady", "F [--bpm N]", "a wavering tempo becomes steady", {"--bpm": num()})
def steady_(o):
    g = grid(o.files[0])
    b = g["beats"][g["beats"] > 0.05]
    per = 60 / o.bpm if o.bpm else float(np.median(np.diff(b)))
    new = b[0] + per * np.arange(len(b))
    if abs(new[-1] / b[-1] - 1) > 0.2:
        raise EngineError(f"it has about {60 / np.median(np.diff(b)):.0f} beats a minute, that is too far away")
    x, rate = load(o.files[0])
    n = len(x) / rate
    return store(o, stretch(x, rate, [0, *b, n], [0, *new, new[-1] + n - b[-1]] if n > b[-1] else [0, *new], 0.08), rate, say=[f"{60 / per:.1f} beats a minute, beats lay up to {np.abs(b - new).max() * 1000:.0f} ms beside"])


@verb("song", "dj", "A B [--bars 4]", "from one song into the next on the beat: B takes the tempo of A, the basses change over half way", {"--bars": whole(4)}, files=2)
def dj(o):
    a, b = o.files[:2]
    g = steady(grid(a), a)
    bar = 4 * g["per"]
    long = o.bars * bar
    out = [t for t in g["bars"] if t + long <= g["sec"] + 0.05]
    if not out or o.bars < 1:
        raise EngineError(f"--bars up to {int(len(g['bars'])) - 1}")
    with temp() as d:
        y, h, k = in_step(o, b, d, g["tempo"])
        x, _ = load(fitted(a, d / "a.wav"), 48000, 2)
    s, e = out[-1], h["bars"][0]
    y = y[int(e * 48000):] * 10 ** (np.clip(levels(a)["lufs"] - levels(b)["lufs"], -9, 9) / 20)
    n, i = int(long * 48000), int(s * 48000)
    if len(y) < n:
        raise EngineError(f"{Path(b).name} is shorter than the change")
    p, q = np.pad(x[i:i + n], ((0, max(0, i + n - len(x))), (0, 0))), y[:n]
    r = (np.arange(n) / n * np.pi / 2)[:, None]
    lows = lambda z: fir(z.astype(np.float32), 48000, [0, 150, 300, 24000], [0, 0, -50, -90], 2047)
    pl, ql = lows(p), lows(q)
    w = np.clip((np.arange(n) / n - 0.5) * long / (g["per"]) + 0.5, 0, 1)[:, None] * np.pi / 2   # within one beat
    mid = (p - pl) * np.cos(r) + (q - ql) * np.sin(r) + pl * np.cos(w) + ql * np.sin(w)
    return store(o, np.concatenate([x[:i], mid.astype(np.float32), y[n:].astype(np.float32)]), 48000, say=[f"the change lies at {s:.2f}-{s + long:.2f} s, {Path(b).name} at speed x{k:.3f}"])


@verb("song", "click", "F [--count-in 0] [--mix]", "a click on every beat, higher on the first of the bar; --mix: over the song", {"--count-in": whole(0), "--mix": {"action": "store_true"}})
def click(o):
    f = o.files[0]
    g = grid(f)
    x, rate = load(f)
    lead = 4 * o.count_in * g["per"]
    y = np.zeros((int((g["sec"] + lead) * rate) + rate // 10, x.shape[1]), np.float32)
    if o.mix:
        y[int(lead * rate):int(lead * rate) + len(x)] += x * 0.7
    t = np.arange(int(0.04 * rate)) / rate
    one = set(np.round(g["bars"], 4))
    # the count-in ends on the first beat that is there, counted back
    pre = [(g["beats"][0] + lead - k * g["per"], (np.round(g["beats"][0], 4) in one) == (k % 4 == 0)) for k in range(4 * o.count_in, 0, -1)]
    for b, high in [*pre, *((b + lead, np.round(b, 4) in one) for b in g["beats"])]:
        s = 0.5 * np.sin(2 * np.pi * (1760 if high else 1100) * t) * np.exp(-t * 120)
        i = max(0, int(b * rate))
        y[i:i + len(s)] += s[:len(y) - i, None].astype(np.float32)
    return store(o, y[:int((g["sec"] + lead) * rate)], rate, say=[f"{g['tempo']:.1f} beats a minute"])


# ---- songs: voices added, mixing, mastering
@verb("song", "harmony", "VOICE [--key Am] [--third 1 | --third=-1] [--db -8] [--alone]", "a second voice a third above (1) or below (-1) in the key, softer and a little later; one voice alone goes in",
      {"--key": {}, "--third": whole(1), "--db": num(-8.0), "--alone": {"action": "store_true"}})
def harmony(o):
    x, rate = load(o.files[0], ch=2)
    f = pitches(x, rate)
    if (f > 0).mean() < 0.05:
        raise EngineError("no single voice with a clear pitch in it: audio stems --what voice takes it out of a song")
    if not 1 <= abs(o.third) <= 4:
        raise EngineError("--third 1 to 4 or -1 to -4: how many thirds above or below")
    s = np.where(f > 0, 69 + 12 * np.log2(np.maximum(f, 1) / 440), 0)
    name = o.key or keys(np.bincount(np.round(s[f > 0]).astype(int) % 12, minlength=12)[None].astype(float) ** 0.5)[0][1]
    ladder = np.array([n for n in range(128) if n % 12 in scale(name)])
    calm = np.array([np.median(s[max(0, i - 6):i + 7][f[max(0, i - 6):i + 7] > 0]) if v > 0 else 0 for i, v in enumerate(f)])
    k = np.abs(calm[:, None] - ladder).argmin(1)
    d = np.where(f > 0, ladder[np.clip(k + 2 * o.third, 0, len(ladder) - 1)] - ladder[k], 0)
    y = shift(x, rate, f, 2 ** (smooth(d, 3) / 12))
    y *= math.sqrt(float((x ** 2).mean()) / (float((y ** 2).mean()) + 1e-12))
    late = int(0.015 * rate)
    y = np.pad(y, ((late, 0), (0, 0)))[:len(x)] * 10 ** (o.db / 20) * [0.8, 1.15]
    return store(o, y if o.alone else x + y, rate, say=[f"in {name}"])


PARTS = {"file", "gain", "pan", "at", "band", "cut_low", "cut_high", "compress", "echo", "from", "to"}


@verb("song", "mixdown", 'F ... --text @mix.json   [{"file": "voice.flac", "gain": 0, "pan": 0, "at": 0, "band": ["300:-3:1"], "cut_low": 90, "compress": "voice", "echo": 0.2}, ...]', "mixes tracks as a small file says; without \"file\" the tracks are the given files in order", {"--text": {"required": True}, "--lufs": num()}, files=0)
def mixdown(o):
    try:
        plan = json.loads(o.text)
        plan = plan["tracks"] if isinstance(plan, dict) else plan
        assert isinstance(plan, list) and plan and all(isinstance(t, dict) for t in plan)
    except (ValueError, KeyError, AssertionError):
        raise EngineError('the mix is a list: [{"file": "voice.flac", "gain": 0, "pan": -20}, ...]') from None
    given, files, g = iter(o.files), [], ""
    for i, t in enumerate(plan):
        if odd := set(t) - PARTS:
            raise EngineError(f"track {i + 1}: {', '.join(sorted(odd))} is not known; there are {', '.join(sorted(PARTS))}")
        f = t.get("file") or next(given, None)
        if not f or not Path(f).is_file():
            raise EngineError(f"track {i + 1}: " + (f"no such file: {f}" if f else "no file"))
        files.append(f)
        c = [f"atrim={t.get('from', 0)}:{t.get('to', 1e7)},asetpts=PTS-STARTPTS"] if "from" in t or "to" in t else []
        c += [cuts(t.get("cut_low"), t.get("cut_high"))] if t.get("cut_low") or t.get("cut_high") else []
        c += [bands(t["band"] if isinstance(t["band"], list) else [t["band"]])] if t.get("band") else []
        c += [press(t["compress"], levels(f)["lufs"])[1]] if t.get("compress") else []
        c += [f"volume={float(t.get('gain', 0))}dB", side(float(t.get("pan", 0))), f"adelay={round(float(t.get('at', 0)) * 48000)}S:all=1"]
        g += f"{two((i, facts(f)[1]), ','.join(c))}[t{i}];"
        if e := float(t.get("echo", 0)):   # the dry sound stays as loud, the room is added
            g += f"[t{i}]apad=pad_dur=1.8,asplit[d{i}][w{i}];[w{i}][{len(plan)}:a]afir=irnorm=2:irgain=1,highpass=f=180,volume={e:.3f}[v{i}];[d{i}][v{i}]amix=inputs=2:normalize=0:duration=first[t{i}];"
            if sum(bool(float(u.get("echo", 0))) for u in plan[:i]):
                g = g.replace(f"[w{i}][{len(plan)}:a]", f"[w{i}][r{i}]")
    wet = [i for i, t in enumerate(plan) if float(t.get("echo", 0))]
    with temp() as d:
        if wet:   # one hall for all, each track hears its own copy of it
            pour(["-f", "f32le", "-ar", 48000, "-ac", 2, "-i", "pipe:0", *F32, d / "hall.wav"], [dying(48000, 1.6, 2)])
            files.append(d / "hall.wav")
            g = f"[{len(plan)}:a]asplit={len(wet)}" + "".join(f"[r{i}]" for i in wet) + ";" + g.replace(f"[w{wet[0]}][{len(plan)}:a]", f"[w{wet[0]}][r{wet[0]}]")
        g += "".join(f"[t{i}]" for i in range(len(plan))) + f"amix=inputs={len(plan)}:duration=longest:normalize=0[z]"
        o.files = [str(x) for x in files]
        if o.lufs is None:
            r = run(o, g, *files)
        else:
            ff(*(y for f in files for y in ("-i", f)), "-filter_complex", g, "-map", "[z]", *F32, d / "mix.wav")
            r = finished(o, d / "mix.wav", o.lufs)
    return r


def finished(o, f, lufs, peak=-1.0, chain="", src=None, tail="", say=()):
    """Exactly that loud under a true ceiling: the limiter takes a little, so it is measured again."""
    with temp() as d:
        a = d / "a.wav"
        ff("-i", f, "-filter_complex", chain if "[z]" in chain else f"[0:a:0]{chain or 'anull'}[z]", "-map", "[z]", *F32, a)
        l = levels(a)
        if l["lufs"] < -69:
            raise EngineError("the sound is silent")
        k = lufs - l["lufs"]
        b = d / "b.wav"
        for _ in range(7):
            over = l["peak"] + k > peak
            capped(a, b, k, peak) if over else ff("-i", a, "-af", f"volume={k:.3f}dB", *F32, b)
            miss = lufs - levels(b)["lufs"]
            if abs(miss) < 0.15 or not over:
                break
            k += 1.4 * miss   # the limiter gives back only a part
        hard = l["peak"] + k - peak
        note = [f"{l['lufs']:.1f} -> {levels(b)['lufs']:.1f} LUFS, peak {levels(b)['peak']:.1f} dB"] + ([f"the limiter works hard, up to {hard:.0f} dB: a lower --lufs sounds freer"] if hard > 6 else [])
        return done(b, target(o, tail, src), None, [*say, *note])


def spread(x):
    m, s = (x[:, 0] + x[:, 1]) / 2, (x[:, 0] - x[:, 1]) / 2
    return float((s ** 2).mean() / ((m ** 2).mean() + 1e-12)) ** 0.5


@verb("song", "master", "F [--lufs -14] [--like REF] [--clean]", "the finished song: bass to the middle, glue, loudness, ceiling; --like: as a song you give; --clean: hiss off first",
      {"--lufs": num(), "--like": {}, "--clean": {"action": "store_true"}})
def master(o):
    f, say = o.files[0], []
    lufs = o.lufs if o.lufs is not None else levels(o.like)["lufs"] if o.like else -14.0
    if not -30 <= lufs <= -6:
        raise EngineError("--lufs -30 to -6")
    with temp() as d:
        a = d / "in.wav"
        c = []
        if o.clean:
            v = dbs(frames(f, 50)[0])
            nf = float(np.clip(np.percentile(v[v > -90], 3) if (v > -90).any() else -60, -75, -30))
            c = [f"afftdn=nr=18:nf={nf:.0f}:tn=1", "treble=g=2.5:f=9000"]
        ff("-i", f, "-filter_complex", two((0, facts(f)[1]), ",".join(["highpass=f=25:p=2", *c])) + "[z]", "-map", "[z]", *F32, a)
        if o.like:
            x, _ = load(a)
            r, _ = load(o.like, 48000, 2)
            y, m, hz = toned(x, 48000, thirds(power(r), 48000), 9)
            w, goal = spread(y), spread(r)
            k = min(max(goal / w, 0.3), 2.5) if w > 0.01 else 1
            mid, s = (y[:, :1] + y[:, 1:]) / 2, (y[:, :1] - y[:, 1:]) / 2 * k
            y = np.concatenate([mid + s, mid - s], 1).astype(np.float32)
            say.append(f"tone moved by up to {np.abs(m).max():.0f} dB, width x{k:.2f}")
            a = d / "like.wav"
            pour(["-f", "f32le", "-ar", 48000, "-ac", 2, "-i", "pipe:0", *F32, a], [y])
        l = levels(a)["lufs"]
        glue = f"acompressor=threshold={10 ** (min(0, max(-50, l + 1)) / 20):.5f}:ratio=1.6:attack=25:release=220:knee=4:detection=rms"
        chain = f"[0:a:0]asplit[a][b];[a]pan=mono|c0=0.5*c0+0.5*c1[m];[b]pan=mono|c0=0.5*c0-0.5*c1,highpass=f=110:p=2[s];[m][s]join=inputs=2:channel_layout=stereo:map=0.0-FL|1.0-FR,pan=stereo|c0=c0+c1|c1=c0-c1,{glue}[z]"   # only the sides lose their lows, the middle is not turned in phase
        return finished(o, a, lufs, chain=chain, src=f, say=say)


# ---- songs: scores (.abc), notes, MIDI
NOTE = r"(\^\^|\^|__|_|=)?([A-Ga-gzx])([,']*)(\d*)(/*)(\d*)"
TOKEN = re.compile(rf'(?P<name>"[^"]*")|(?P<deco>![^!]*!)|(?P<field>\[[A-Za-z]:[^\]]*\])|(?P<bar>:?\|+[:\]]?\d?|\[\||::)|(?P<tup>\(\d)|(?P<long>Z\d*)|(?P<group>\[[^\]|]+\]\d*/*\d*)|(?P<note>{NOTE})|(?P<tie>-)|(?P<dot>[<>]+)|(?P<rest>.)')
SHARPS = {"C": 0, "G": 1, "D": 2, "A": 3, "E": 4, "B": 5, "F#": 6, "C#": 7, "F": -1, "Bb": -2, "Eb": -3, "Ab": -4, "Db": -5, "Gb": -6, "Cb": -7}


def signature(k):
    """{"F": 1, ...} of a key like C, Am, F#m, Ddor"""
    m = re.match(r"\s*([A-G][#b]?)\s*([A-Za-z]*)", k or "C")
    if not m:
        return {}
    mode = {"": 0, "maj": 0, "ion": 0, "m": -3, "min": -3, "aeo": -3, "mix": -1, "dor": -2, "phr": -4, "lyd": 1, "loc": -5}.get(m[2].lower()[:3], 0)
    n = SHARPS.get(m[1], {"G#": 8, "D#": 9, "A#": 10}.get(m[1], 0)) + mode
    return {l: 1 for l in "FCGDAEB"[:max(n, 0)]} | {l: -1 for l in "BEADGCF"[:max(-n, 0)]}


def long_of(n, slashes, d):
    from fractions import Fraction as Q
    return Q(int(n or 1), 1) / (int(d) if d else 2 ** len(slashes)) if slashes else Q(int(n or 1), 1)


def parse(text):
    """A score: {"L", "M", "Q", "K", "voices": {name: {"notes": [[start, length, pitch]], "bars": [(number, line, length)], "long"}}, "chords": [(start, name)], "sections": [(start, name)]}. Times in quarter notes."""
    from fractions import Fraction as Q
    s = {"L": Q(1, 8), "M": Q(1), "Q": 120.0, "K": "C", "voices": {}, "chords": [], "sections": [], "odd": []}
    now, bent, base, tie, tup, dot = None, {}, signature("C"), None, [0, Q(1)], Q(1)

    def field(k, v):
        nonlocal now, base
        v = v.split("%")[0].strip()
        if k == "L":
            s["L"] = Q(v)
        elif k == "M":
            s["M"] = Q(1) if v in ("C", "C|") else Q(v) if re.fullmatch(r"\d+/\d+", v) else s["M"]
        elif k == "Q" and (m := re.search(r"(?:(\d+/\d+)\s*=\s*)?(\d+(?:\.\d+)?)", v)):
            s["Q"] = float(m[2]) * float(Q(m[1] or "1/4") * 4)
        elif k == "K":
            s["K"], base = v, signature(v)
        elif k == "V":
            now = s["voices"].setdefault(v.split()[0], {"notes": [], "bars": [], "long": Q(0), "in": Q(0)})

    def voice_():
        nonlocal now
        now = now or s["voices"].setdefault("1", {"notes": [], "bars": [], "long": Q(0), "in": Q(0)})
        return now

    def pitch_(m):
        a, l, o_ = m[1], m[2], m[3]
        k = (l.upper(), l.islower(), o_)
        if a:
            bent[k] = {"^^": 2, "^": 1, "=": 0, "_": -1, "__": -2}[a]
        return 60 + STEP[l.upper()] + 12 * l.islower() + 12 * o_.count("'") - 12 * o_.count(",") + bent.get(k, base.get(l.upper(), 0))
    for n, line in enumerate(text.splitlines(), 1):
        if m := re.fullmatch(r"%\s*([^%].*?)\s*", line):
            s["sections"].append((max([v["long"] for v in s["voices"].values()], default=Q(0)), m[1]))
            continue
        if line.startswith("%") or not line.strip():
            continue
        if m := re.match(r"([A-Za-z]):(.*)", line):
            field(m[1], m[2])
            continue
        for t in TOKEN.finditer(line.split("%")[0].rstrip()):
            v, kind, w = voice_(), t.lastgroup, t[0]
            if kind == "name":
                if re.match(r'"[A-G]', w):
                    s["chords"].append((v["long"], w.strip('"')))
            elif kind == "field":
                field(w[1], w[3:-1])
            elif kind == "bar":
                if v["in"]:
                    v["bars"].append((len(v["bars"]) + 1, n, v["in"]))
                v["in"] = Q(0)
                bent.clear()
            elif kind == "tup":
                k = int(w[1])
                tup = [k, Q({2: 3, 3: 2, 4: 3, 6: 2}.get(k, 2), k)]
            elif kind == "long":
                k = int(w[1:] or 1)
                v["bars"] += [(len(v["bars"]) + 1 + i, n, s["M"] * 4) for i in range(k)]
                v["long"] += k * s["M"] * 4
            elif kind == "tie":
                tie = v["notes"][-1] if v["notes"] else None
            elif kind == "dot":
                k = Q(1, 2 ** len(w))
                if v["notes"]:
                    d = v["notes"][-1][1] * ((1 - k) if w[0] == ">" else (k - 1))
                    v["notes"][-1][1] += d
                    v["long"] += d
                    v["in"] += d
                dot = k if w[0] == ">" else 2 - k
            elif kind in ("note", "group"):
                if kind == "group":
                    inner = [m for m in re.finditer(NOTE, w[1:w.index("]")])]
                    m = re.fullmatch(r"(\d*)(/*)(\d*)", w[w.index("]") + 1:])
                    d = long_of(m[1], m[2], m[3]) * (long_of(*inner[0].group(4, 5, 6)) if inner else 1)
                else:
                    inner = [re.fullmatch(NOTE, w)]
                    d = long_of(*inner[0].group(4, 5, 6))
                d = d * s["L"] * 4 * dot
                dot = Q(1)
                if tup[0]:
                    d *= tup[1]
                    tup[0] -= 1
                for m in inner:
                    if m[2] not in "zx":
                        p = pitch_(m)
                        if tie and tie[2] == p and tie[0] + tie[1] == v["long"]:
                            tie[1] += d
                        else:
                            v["notes"].append([v["long"], d, p])
                tie = None
                v["long"] += d
                v["in"] += d
            elif kind == "rest" and not w.isspace() and w not in "().{}~*`y":
                s["odd"].append(f"line {n}: '{w}'")
    for v in s["voices"].values():
        if v["in"]:
            v["bars"].append((len(v["bars"]) + 1, 0, v["in"]))
    if not s["voices"]:
        raise EngineError("no notes in this score")
    return s


def score_text(f):
    try:
        return Path(f).read_text("utf-8-sig")
    except UnicodeDecodeError:
        raise EngineError(f"{Path(f).name} is no score in UTF-8: save it as UTF-8 text") from None
    except OSError as e:
        raise EngineError(f"{Path(f).name} cannot be read: {e.strerror}") from None


def abc_of(o, k=0):
    f = Path(o.files[k])
    if f.suffix.lower() != ".abc":
        raise EngineError(f"{f.name}: a score with the ending .abc")
    return score_text(f)


@verb("song", "score-check", 'S.abc | --text "X:1 ..."', "are all bars full, do the voices run together, can a voice sing it", {"--text": {}}, files=0)
def score_check(o):
    if not (o.files or o.text):
        raise EngineError("which score? a file .abc, or --text")
    s, bad = parse(o.text or abc_of(o)), []
    full = s["M"] * 4
    for name, v in s["voices"].items():
        for n, line, d in v["bars"]:
            if d != full and not (n == 1 and d < full):
                bad.append(f"voice {name}, bar {n}{f' (line {line})' if line else ''}: {float(d):g} quarters, not {float(full):g}")
        if name == "Vocal" and (high := [p for *_, p in v["notes"] if not 45 <= p <= 86]):
            bad.append(f"voice {name}: {len(high)} notes nobody sings, from {min(high)} to {max(high)}")
    long = {n: float(v["long"]) for n, v in s["voices"].items()}
    if len(set(long.values())) > 1:
        bad.append("the voices are not equally long: " + ", ".join(f"{n} {d:g}" for n, d in long.items()) + " quarters")
    bad += s["odd"][:5]
    b = max(len(v["bars"]) for v in s["voices"].values())
    head = f"{b} bars, {sum(len(v['notes']) for v in s['voices'].values())} notes, {max(long.values()) * 60 / s['Q']:.1f} s at {s['Q']:g}, key {s['K']}"
    return {"files": [], "say": [f"{'WRONG' if bad else 'ok'}: {head}", *bad[:12]]}


def spell(p, sig, bent):
    """A pitch as ABC writes it under this key, after what already stands in the bar."""
    best = None
    for l, st in STEP.items():
        for a in (-1, 0, 1):
            if (st + a) % 12 == p % 12:
                cost = 0 if sig.get(l, 0) == a else 2 + abs(a) + (0.5 if a and sum(sig.values()) * a < 0 else 0)
                if best is None or cost < best[0]:
                    best = (cost, l, a, (p - st - a) // 12 - 5)
    _, l, a, oct_ = best
    k = (l, oct_)
    mark = "" if bent.get(k, sig.get(l, 0)) == a else {-1: "_", 0: "=", 1: "^"}[a]
    bent[k] = a
    return mark + (l.lower() + "'" * (oct_ - 1) if oct_ >= 1 else l + "," * -oct_)


def moved(text, half, key_=None):
    """Every note, chord name and key half tones higher."""
    out, sig, new, bent, was = [], {}, {}, {}, {}
    name = lambda n: re.sub(r"[A-G][#b]?", lambda m: NOTES[(STEP[m[0][0]] + {"#": 1, "b": -1}.get(m[0][1:], 0) + half) % 12], n)

    def key_line(v):
        nonlocal sig, new
        sig = signature(v)
        m = re.match(r"\s*([A-G][#b]?)(.*)", v)
        k = (key_ or name(m[1]) + ("" if m[2].strip().startswith("clef") else m[2])).replace("G#", "Ab" if not m or "m" not in m[2] else "G#").replace("D#", "Eb").replace("A#", "Bb") if m else "C"
        new = signature(k)
        return k

    def one(m):
        a, l, o_ = m[1], m[2], m[3]
        if l in "zx":
            return m[0]
        k = (l.upper(), l.islower(), o_)
        if a:
            was[k] = {"^^": 2, "^": 1, "=": 0, "_": -1, "__": -2}[a]
        p = 60 + STEP[l.upper()] + 12 * l.islower() + 12 * o_.count("'") - 12 * o_.count(",") + was.get(k, sig.get(l.upper(), 0))
        return spell(p + half, new, bent) + m[4] + m[5] + m[6]
    for line in text.splitlines():
        if re.match(r"K:", line):
            line = "K:" + key_line(line[2:])
        elif not (line.startswith("%") or re.match(r"[A-Za-z]:", line)):
            r = ""
            for t in TOKEN.finditer(line):
                k, w = t.lastgroup, t[0]
                if k == "bar":
                    bent.clear(), was.clear()
                r += '"' + name(w[1:-1]) + '"' if k == "name" and re.match(r'"[A-G]', w) else "[K:" + key_line(w[3:-1]) + "]" if k == "field" and w[1] == "K" else re.sub(NOTE, one, w) if k in ("note", "group") else w
            line = r
        out.append(line)
    return "\n".join(out) + "\n"


def silent_voice(text):
    """The sung line goes to the instrument where that rests; the voice gets rests."""
    ls, out = text.splitlines(), []
    head = [i for i, l in enumerate(ls) if re.match(r"V:\s*Vocal", l)]
    if not head or not any(re.match(r"V:\s*Ins", l) for l in ls):
        raise EngineError("a score of song make is needed, with the voices Vocal and Ins")
    music = lambda i: [j for j in itertools.takewhile(lambda j: j < len(ls) and not re.match(r"[A-Za-z]:|%", ls[j]), range(i + 1, len(ls) + 1)) if ls[j].strip()]
    bars_ = lambda js: [b for j in js for b in (x.strip() for x in ls[j].split("|")) if b]

    def open_(bs):
        return [y for b in bs for y in (["Z"] * int(b[1:] or 1) if re.fullmatch(r"Z\d*", b) else [b])]
    full = int(parse(text)["M"] / parse(text)["L"])
    done_ = set()
    for i, l in enumerate(ls):
        if i in done_:
            continue
        if re.match(r"V:\s*Vocal", l) and (v := music(i)):
            j = v[-1] + 1
            ins = music(j) if j < len(ls) and re.match(r"V:\s*Ins", ls[j]) else []
            a, b = open_(bars_(v)), open_(bars_(ins))
            b += ["Z"] * (len(a) - len(b))
            names = ["".join(f'{c}z{n}' if n else "" for c, n in chord_rests(x, full)) if x != "Z" else "Z" for x in a]
            tune = lambda x: re.sub(r'"[^"]*"', "", x)
            rests = lambda x: x == "Z" or not re.search(r"[A-Ga-g]", tune(x))
            out += [l, "|".join(names) + "|", ls[j] if ins else "V: Ins", "|".join(y if not rests(y) else tune(x) if x != "Z" else "Z" for x, y in zip(a, b)) + "|"]
            done_ |= {*v, j, *ins}
            continue
        out.append(l)
    return "\n".join(out) + "\n"


def chord_rests(bar, full):
    """[(chord name with its quotes or nothing, how long it lies)] of one bar, in the score's units."""
    out = [["", 0]]
    for t in TOKEN.finditer(bar):
        if t.lastgroup == "name":
            out.append([t[0], 0])
        elif t.lastgroup == "note":
            m = re.fullmatch(NOTE, t[0])
            out[-1][1] += long_of(m[4], m[5], m[6])
    n = sum(d for _, d in out)
    if n != full:   # a bar with tuplets: one chord name and a whole rest
        return [(next((c for c, _ in out if c), ""), full)]
    f = lambda d: f"{d.numerator if d.numerator != 1 or d.denominator == 1 else ''}{'/' + str(d.denominator) if d.denominator > 1 else ''}"
    return [(c, f(d) if d else "") for c, d in out if c or d]


# ---- songs: scores changed, MIDI out and in
@verb("song", "score-edit", "S.abc [--bpm 100] [--by 2 | --key D] [--no-voice]", "another tempo or key in a score; --no-voice: the instrument plays the tune, nobody sings", {"--bpm": num(), "--by": whole(), "--key": {}, "--no-voice": {"action": "store_true"}})
def score_edit(o):
    t = abc_of(o)
    s, say = parse(t), []
    if not (o.bpm or o.by or o.key or o.no_voice):
        raise EngineError("--bpm, --by half tones, --key or --no-voice")
    if o.bpm:
        line = f"Q:1/4={o.bpm:g}"
        t = re.sub(r"(?m)^Q:.*$", line, t) if re.search(r"(?m)^Q:", t) else re.sub(r"(?m)^K:", line + "\nK:", t, count=1)
        say.append(f"{s['Q']:g} -> {o.bpm:g} beats a minute")
    if o.by or o.key:
        a = key_of(re.match(r"\s*[A-G][#b]?m?", s["K"])[0])
        half = o.by or (key_of(o.key)[0] - a[0] + 6) % 12 - 6
        if o.key and key_of(o.key)[1] != a[1]:
            raise EngineError(f"the score is in {s['K']}: from major to minor every tune changes, give a key of the same kind")
        t = moved(t, half, o.key)
        say.append(f"{half:+d} half tones, now {parse(t)['K']}")
    if o.no_voice:
        t = silent_voice(t)
        say.append("the instrument plays the tune")
    n = parse(t)
    if [v["long"] for v in n["voices"].values()] != [v["long"] for v in s["voices"].values()]:
        raise EngineError("the bars did not stay whole: song score-check shows what is odd in this score")
    out = Path(f"{o.out}.abc")
    out.write_text(t, "utf-8")
    return {"files": [out], "say": say}


def midi_file(out, voices, bpm, marks=(), beats_in_bar=4):
    """voices: {name: [(start, length, pitch)]} in quarter notes."""
    T = 480

    def var(n):
        b = [n & 127]
        while n := n >> 7:
            b.append(n & 127 | 128)
        return bytes(b[::-1])

    def track(ev):
        b, last = b"", 0
        for t, _, m in sorted(ev, key=lambda e: e[:2]):
            b += var(t - last) + m
            last = t
        b += b"\0\xff\x2f\0"
        return b"MTrk" + struct.pack(">I", len(b)) + b
    text = lambda k, s: b"\xff" + bytes([k]) + var(len(s.encode())) + s.encode()
    ts = [track([(0, 0, b"\xff\x51\x03" + round(6e7 / bpm).to_bytes(3, "big")), (0, 0, b"\xff\x58\x04" + bytes([beats_in_bar, 2, 24, 8])), *((round(t * T), 1, text(6, n)) for t, n in marks)])]
    for c, (name, ns) in enumerate(voices.items()):
        c = c if c < 9 else c + 1
        ts.append(track([(0, 0, text(3, name)), *(e for a, d, p in ns for e in ((round(a * T), 2, bytes([0x90 | c & 15, p, 90])), (round((a + d) * T), 1, bytes([0x80 | c & 15, p, 0]))))]))
    Path(out).write_bytes(b"MThd" + struct.pack(">IHHH", 6, 1, len(ts), T) + b"".join(ts))


def midi_read(f):
    """{"bpm", "voices": {name: [(start, length, pitch)]}} in quarter notes."""
    b = Path(f).read_bytes()
    if b[:4] != b"MThd":
        raise EngineError(f"{Path(f).name} is no MIDI file")
    _, n, T = struct.unpack(">HHH", b[8:14])
    if T & 0x8000:
        raise EngineError("this MIDI file counts film pictures, not beats")
    i, bpm, voices = 14, None, {}
    for k in range(n):
        end_ = i + 8 + struct.unpack(">I", b[i + 4:i + 8])[0]
        i, t, run_, name, on, ns = i + 8, 0, 0, f"track {k}", {}, []

        def var():
            nonlocal i
            v = 0
            while True:
                c = b[i]
                i += 1
                v = v << 7 | c & 127
                if c < 128:
                    return v
        while i < end_:
            t += var()
            if b[i] >= 128:
                run_ = b[i]
                i += 1
            if run_ == 0xFF:
                kind = b[i]
                i += 1
                l = var()
                if kind == 0x51:
                    bpm = bpm or 6e7 / int.from_bytes(b[i:i + 3], "big")
                elif kind == 3:
                    name = b[i:i + l].decode("utf-8", "replace") or name
                i += l
            elif run_ in (0xF0, 0xF7):
                i += var()
            else:
                a = b[i:i + (1 if run_ >> 4 in (12, 13) else 2)]
                i += len(a)
                if run_ >> 4 in (8, 9) and run_ & 15 != 9:
                    if (s := on.pop(a[0], None)) is not None:
                        ns.append((s / T, (t - s) / T, a[0]))
                    if run_ >> 4 == 9 and a[1]:
                        on[a[0]] = t
        i = end_
        if ns:
            while name in voices:
                name += "'"
            voices[name] = sorted(ns)
    if not voices:
        raise EngineError("no notes in this MIDI file")
    return {"bpm": bpm or 120.0, "voices": voices}


@verb("song", "score-midi", "S.abc", "a score as a MIDI file, one track for each voice")
def score_midi(o):
    s = parse(abc_of(o))
    out = Path(f"{o.out}.mid")
    midi_file(out, {n: [(float(a), float(d), p) for a, d, p in v["notes"]] for n, v in s["voices"].items() if v["notes"]}, s["Q"], [(float(t), n) for t, n in s["sections"]], s["M"].numerator if s["M"].denominator == 4 else 4)
    return {"files": [out], "say": [f"{sum(len(v['notes']) for v in s['voices'].values())} notes at {s['Q']:g}"]}


def write_abc(tune, second, bpm, key_="C", names=(), title=""):
    """The two voices song make understands. Notes: (start, length, pitch) in sixteenths, one at a time; names: (start, chord)."""
    sig = signature(key_)
    n = max([a + d for a, d, _ in [*tune, *second]] or [16])
    count = -(-n // 16)

    def line(ns, bar, chords_):
        lo, hi, t, r, bent = bar * 16, bar * 16 + 16, bar * 16, "", {}
        cut_ = sorted({c for c, _ in chords_ if lo < c < hi})
        say_ = dict(chords_)

        def put(a, b, p, on):
            r_ = ""
            for u, w in zip([a, *[c for c in cut_ if a < c < b]], [*[c for c in cut_ if a < c < b], b]):
                r_ += f'"{say_[u]}"' if u in say_ else ""
                r_ += (spell(p, sig, bent) if p is not None else "z") + (str(w - u) if w - u > 1 else "") + ("-" if p is not None and (w < b or on) else "")
            return r_
        for a, d, p in ns:
            b = a + d
            if b <= lo or a >= hi:
                continue
            a, on = max(a, lo), b > hi
            if a > t:
                r += put(t, a, None, False)
            r += put(a, min(b, hi), p, on)
            t = min(b, hi)
        return r + (put(t, hi, None, False) if t < hi else "")
    out = ["X:1", f"T:{title}", "M:4/4", "L:1/16", f"Q:1/4={round(bpm)}", 'V: Vocal clef=treble name="Vocal Melody" snm="Vocal"', 'V: Ins clef=treble name="Ins Melody" snm="Inst."', f"K:{key_}", "% verse"]
    for k in range(0, count, 4):
        r = range(k, min(k + 4, count))
        out += ["V: Vocal", "|".join(line(tune, b, names) for b in r) + "|", "V: Ins", "|".join(line(second, b, ()) for b in r) + "|"]
    return "\n".join(out) + "\n"


def sixteenths(ns):
    """One voice in whole sixteenths: of notes that sound together the highest, none over the next."""
    q = sorted({(round(a * 4), max(1, round(d * 4)), p) for a, d, p in ns}, key=lambda n: (n[0], -n[2]))
    out = []
    for a, d, p in q:
        if out and out[-1][0] == a:
            continue
        if out and out[-1][0] + out[-1][1] > a:
            out[-1] = (out[-1][0], a - out[-1][0], out[-1][2])
        out.append((a, d, p))
    return out


@verb("song", "midi-score", "F.mid [--key C]", "a MIDI file as a score for song make: the first voice sings, the second plays", {"--key": {}})
def midi_score(o):
    m = midi_read(o.files[0])
    v = list(m["voices"].values())
    lead = m["voices"].get("Vocal", v[0])
    rest = next((x for x in v if x is not lead), [])
    k = o.key or keys(np.bincount([p % 12 for x in v for *_, p in x], [d for x in v for _, d, _ in x], 12)[None])[0][1]
    out = Path(f"{o.out}.abc")
    out.write_text(write_abc(sixteenths(lead), sixteenths(rest), m["bpm"], k), "utf-8")
    return {"files": [out], "say": [f"{len(lead)} notes sung, {len(rest)} played, key {k}, {m['bpm']:.0f} beats a minute", *([f"left out: {len(v) - 2} more tracks"] if len(v) > 2 else [])]}


def notes_heard(f):
    """[(from, to, pitch)] of one voice, seconds."""
    x, rate = load(f)
    p = pitches(x, rate, 55)
    v = dbs(np.sqrt(smooth(frames(f)[0] ** 2, 3)))
    n = min(len(p), len(v))
    p, v = p[:n], v[:n]
    s = np.where(p > 0, 69 + 12 * np.log2(np.maximum(p, 1) / 440), 0)
    if (p > 0).sum() < 5:
        raise EngineError("no single tune heard: audio stems --what voice or bass takes one out of a song")
    off = np.angle(np.exp(2j * np.pi * s[p > 0]).mean()) / (2 * np.pi)   # the whole tune may lie between two notes
    s = np.where(p > 0, s - off, 0)
    r = np.where(p > 0, np.round([np.median(s[max(0, i - 3):i + 4][p[max(0, i - 3):i + 4] > 0]) if p[i] > 0 else 0 for i in range(n)]), 0).astype(int)
    up = v[4:] - np.minimum.reduce([v[:-4], v[1:-3], v[2:-2]])
    blow = set(np.flatnonzero((up > 6) & (up >= np.maximum(np.roll(up, 1), np.roll(up, -1)))) + 2)
    out, a = [], 0
    for i in range(1, n + 1):
        if i == n or r[i] != r[a] or i in blow and i - a > 8:
            if r[a] and i - a >= 6:
                if out and out[-1][2] == r[a] and a - out[-1][1] <= 3 and a not in blow:
                    out[-1] = (out[-1][0], i, r[a])
                else:
                    out.append((a, i, int(r[a])))
            a = i
    return [(a / 100, b / 100, p_) for a, b, p_ in out]


def heard_score(f, bpm=None, key_=None, chords_=False):
    """The tune of one voice as (abc text, notes in quarters, tempo, key)."""
    ns = notes_heard(f)
    if not bpm:
        try:
            g = grid(f)
            bpm, zero = g["tempo"], g["beats"][0]
        except EngineError:   # a voice alone has no beat for a machine: 120 and its own rhythm
            bpm, zero = 120.0, ns[0][0]
    else:
        zero = ns[0][0]
    q = bpm / 60
    zero = zero % (4 / q) if ns[0][0] >= zero % (4 / q) - 0.05 else 0.0
    k = key_ or keys(np.bincount([p % 12 for *_, p in ns], [b - a for a, b, _ in ns], 12)[None])[0][1]
    notes_ = [((a - zero) * q, (b - a) * q, p) for a, b, p in ns]
    s16 = sixteenths(notes_)
    names = []
    if chords_:   # for each bar the triad of the key that holds most of its notes
        sc = scale(k)
        for bar in range(0, max(a + d for a, d, _ in s16), 16):
            w = np.zeros(12)
            for a, d, p in s16:
                w[p % 12] += max(0, min(a + d, bar + 16) - max(a, bar)) * (1.3 if a == bar else 1)
            tri = [(sc[i], sc[(i + 2) % 7], sc[(i + 4) % 7]) for i in range(7)]
            tri = [(t, w[list(t)].sum() + 0.5 * w[t[0]]) for t in tri if (t[2] - t[0]) % 12 == 7]
            r = max(tri, key=lambda t: t[1])[0]
            names.append((bar, NOTES[r[0]] + ("m" if (r[1] - r[0]) % 12 == 3 else "")))
    return write_abc(s16, [], bpm, k, names), notes_, bpm, k, zero


@verb("song", "melody", "F [--bpm N] [--key Am]", "writes down a sung or played tune, one voice: a score (.abc) and MIDI", {"--bpm": num(), "--key": {}})
def melody(o):
    t, ns, bpm, k, _ = heard_score(o.files[0], o.bpm, o.key)
    a, m = Path(f"{o.out}.abc"), Path(f"{o.out}.mid")
    a.write_text(t, "utf-8")
    midi_file(m, {"Vocal": [(max(0, x), d, p) for x, d, p in ns]}, bpm)
    return {"files": [a, m], "say": [f"{len(ns)} notes, key {k}, {bpm:.0f} beats a minute", " ".join(f"{NOTES[p % 12]}{p // 12 - 1}" for *_, p in ns[:40])]}


CHORD = {"": (0, 4, 7), "m": (0, 3, 7), "7": (0, 4, 7, 10), "m7": (0, 3, 7, 10), "maj7": (0, 4, 7, 11), "dim": (0, 3, 6), "sus4": (0, 5, 7), "sus2": (0, 2, 7), "aug": (0, 4, 8)}


def triad(name):
    m = re.match(r"([A-G])([#b]?)([^/]*)", name)
    root = (STEP[m[1]] + {"#": 1, "b": -1}.get(m[2], 0)) % 12
    return [root + i for i in CHORD.get(m[3], CHORD["m" if m[3].startswith("m") and not m[3].startswith("maj") else ""])]


def played(s, rate=48000):
    """A score as soft plucked tones."""
    q, total = 60 / s["Q"], float(max(v["long"] for v in s["voices"].values()))
    y = np.zeros((int((total * q + 1) * rate), 2), np.float32)

    def pluck(at_, long, p, loud, pan_):
        n = int((long * q + 0.25) * rate)
        t, f = np.arange(n) / rate, 440 * 2 ** ((p - 69) / 12)
        z = sum(np.sin(2 * np.pi * f * h * t) * np.exp(-t * (1.2 + 0.9 * h)) / h ** 1.6 for h in range(1, 7) if f * h < rate / 2.2)
        z *= np.minimum(t / 0.004, 1) * np.clip((n / rate - t) / 0.2, 0, 1) * loud
        i = int(at_ * q * rate)
        z = z[:len(y) - i]
        y[i:i + len(z)] += (z[:, None] * [1 - pan_, 1 + pan_]).astype(np.float32)
    for k, v in enumerate(s["voices"].values()):
        for a, d, p in v["notes"]:
            pluck(float(a), float(d), p, 0.22, 0.25 * (k % 2))
    cs = sorted({float(t): n for t, n in s["chords"]}.items())
    for (a, n), b in zip(cs, [*[t for t, _ in cs[1:]], total]):
        for p in triad(n):
            pluck(a, b - a, 48 + p, 0.06, -0.3)
    return y


@verb("song", "score-play", "S.abc", "a score at once as plain plucked tones, to hear the tune before the model sings it")
def score_play(o):
    s = parse(abc_of(o))
    return store(o, played(s), 48000, say=[f"{float(max(v['long'] for v in s['voices'].values())) * 60 / s['Q']:.1f} s"])


@verb("song", "drone", "[--key C] [--seconds 20]", "a steady tanpura drone on exact pitch, to lay under anything; it loops without a seam", {"--key": {"default": "C"}, "--seconds": num(20.0)}, files=0)
def drone(o):
    rate, root = 48000, key_of(o.key)[0]
    if not 4 <= o.seconds <= 600:
        raise EngineError("--seconds 4 to 600")
    base = 440 * 2 ** ((root + (48 if root < 8 else 36) - 69) / 12)
    k = max(1, round(o.seconds / 4.4))
    n, step = int(o.seconds * rate), o.seconds / (4 * k)
    y, g = np.zeros((n, 2), np.float32), np.random.default_rng(1)
    long = int(min(7.0, o.seconds) * rate)
    t = np.arange(long) / rate
    for i in range(4 * k):
        f = base * (1.5, 2, 2, 1)[i % 4]
        z = np.zeros(long)
        for h in range(1, 28):
            if f * h < 9000:   # the bridge of a tanpura lets the high tones bloom one after the other
                z += np.sin(2 * np.pi * f * h * t + g.uniform(0, 6.3)) * np.exp(-t * (0.45 + 0.035 * h)) * (0.35 + 0.65 * np.exp(-0.5 * ((t - 0.05 * h) / 0.35) ** 2)) / h ** 0.75
        z *= np.minimum(t / 0.012, 1) * np.clip((long / rate - t) / 0.8, 0, 1) * 0.07
        a = int((i * step + g.uniform(0, 0.03)) * rate)
        at_ = (a + np.arange(long)) % n   # what rings over the end goes on at the start
        side_ = (-0.25, 0.1, -0.1, 0.25)[i % 4]
        np.add.at(y, at_, (z[:, None] * [1 - side_, 1 + side_]).astype(np.float32))
    return store(o, y, rate, say=[f"Sa {NOTES[root]} at {base:.1f} Hz, Pa {NOTES[(root + 7) % 12]}"])


# ---- songs: checks
def walk(A, B, free=False):
    """How like two rows of notes are when one may run faster than the other: -1 to 1 (mean along the best way)."""
    z = lambda M: (lambda m: m / (np.linalg.norm(m, axis=1, keepdims=True) + 1e-6))(M - M.mean(1, keepdims=True))
    C = 1 - z(A) @ z(B).T
    n, m = C.shape
    D, N = np.full((n + 1, m + 1), np.inf), np.zeros((n + 1, m + 1))
    D[0, :] = 0 if free else np.inf
    D[0, 0] = 0
    for i in range(1, n + 1):
        d, k, row, up, un = D[i], N[i], C[i - 1], D[i - 1], N[i - 1]
        for j in range(1, m + 1):   # a step aside costs a little, so that nobody stands still for ever
            a, b, c = up[j - 1], up[j] + 0.15, d[j - 1] + 0.15
            if a <= b and a <= c:
                d[j], k[j] = a + row[j - 1], un[j - 1] + 1
            elif b <= c:
                d[j], k[j] = b + row[j - 1], un[j] + 1
            else:
                d[j], k[j] = c + row[j - 1], k[j - 1] + 1
    e = int((D[n, 1:] / np.maximum(N[n, 1:], 1)).argmin()) + 1 if free else m
    return 1 - D[n, e] / max(N[n, e], 1)


def coarse(c, hop, step=0.5):
    k = max(1, round(step / hop))
    c = c[:len(c) // k * k].reshape(-1, k, 12).mean(1)
    return c[np.linalg.norm(c, axis=1) > 0.05 * (np.linalg.norm(c, axis=1).max() + 1e-9)]


def score_notes(s, step=0.5):
    q, n = 60 / s["Q"], int(float(max(v["long"] for v in s["voices"].values())) * 60 / s["Q"] / step) + 1
    c = np.zeros((n, 12))
    cs = sorted({float(t): x for t, x in s["chords"]}.items())
    total = float(max(v["long"] for v in s["voices"].values()))
    for a, b, p, w in [*((float(a), float(a + d), p, 1.0) for v in s["voices"].values() for a, d, p in v["notes"]), *((a, b, p, 0.6) for (a, x), b in zip(cs, [*[t for t, _ in cs[1:]], total]) for p in triad(x))]:
        for i in range(int(a * q / step), min(n, int(b * q / step) + 1)):
            c[i, p % 12] += w * max(0, min(b * q, (i + 1) * step) - max(a * q, i * step))
    return np.sqrt(c[c.sum(1) > 0])


@verb("song", "follows", "SONG --abc S.abc", "does the take play the notes of its score? 1 = all of them", {"--abc": {"required": True}})
def follows(o):
    s = parse(score_text(o.abc))
    v = walk(coarse(*chroma(o.files[0])), score_notes(s))
    return {"files": [], "say": [f"follows {v:.2f}: " + ("it plays its score" if v >= 0.55 else "in part: listen" if v >= 0.4 else "another tune")]}


@verb("song", "ended", "SONG [--abc S.abc]", "did the song stop too early or in the middle of a tone", {"--abc": {}})
def ended(o):
    f, bad = o.files[0], []
    sec = facts(f)[2]
    v = dbs(frames(f, 50)[0])
    last, loud = float(v[-6:].max()), float(np.percentile(v, 90))
    if last > max(-40, loud - 22):
        bad.append(f"the last 0.3 s are still at {last:.0f} dB: it breaks off")
    s = Path(o.abc) if o.abc else Path(f).with_suffix(".abc")
    say = [f"{sec:.1f} s"]
    if o.abc or s.is_file():
        p = parse(score_text(s))
        want = float(max(v["long"] for v in p["voices"].values())) * 60 / p["Q"]
        heard = float((np.flatnonzero(v > loud - 35)[-1] + 1) * 0.05)
        say = [f"{heard:.1f} s of music, the score has {want:.1f} s"]
        if heard < 0.8 * want:
            bad.append(f"only {heard / want:.0%} of its score: it stopped too early")
    return {"files": [], "say": [*say, *(bad or ["it ended"])]}


@verb("song", "resembles", "SONG OTHER [OTHER2 ...]", "is the tune near to one of these songs, in any key and at any speed? only against files you give", files=2)
def resembles(o):
    a, say = coarse(*chroma(o.files[0])), []
    for f in o.files[1:]:
        b = coarse(*chroma(f))
        first = sorted(range(12), key=lambda k: -float(np.corrcoef(a.mean(0), np.roll(b.mean(0), k))[0, 1]))[:4]
        v, k = max((walk(a, np.roll(b, k, 1)), k) for k in first)
        say.append(f"{Path(f).name}: {v:.2f} " + ("VERY NEAR" if v > 0.75 else "partly alike" if v > 0.55 else "another tune") + (f", {(k + 6) % 12 - 6:+d} half tones" if k else ""))
    return {"files": [], "say": say}


# ---- songs: words and pictures
@verb("song", "visualizer", "F [--picture P] [--size 1080x1920] [--what bars|wave|notes] [--color #ffffff]", "a clip whose bars or waves move with the music, over a picture", {"--picture": {}, "--size": {"default": "1080x1920"}, "--what": {"default": "bars"}, "--color": {"default": "#ffffff"}})
def visualizer(o):
    m = re.fullmatch(r"([1-9]\d{1,3})x([1-9]\d{1,3})", o.size)
    if not m or not re.fullmatch(r"#[0-9a-fA-F]{6}", o.color) or o.what not in ("bars", "wave", "notes"):
        raise EngineError("--size 1080x1920, --color #ffffff, --what bars, wave or notes")
    w, h = int(m[1]) // 2 * 2, int(m[2]) // 2 * 2
    f, c, sec, k = o.files[0], "0x" + o.color[1:], facts(o.files[0])[2], h // 4 // 2 * 2
    gain = 10 ** ((-14 - levels(f)["lufs"]) / 20)   # a soft song moves as much as a loud one
    n = 36
    draw = {"bars": f"showfreqs=s={n * 2}x{k // 2}:rate=30:mode=bar:ascale=cbrt:fscale=log:win_size=4096:averaging=3:cmode=combined:colors=white|white,format=gray,scale={n}:{k // 2}:flags=area,scale={n * 16}:{k}:flags=neighbor,geq=lum='if(lt(mod(X,16),11),255*gt(lum(X,Y),110),0)',scale={int(w * 0.84) // 2 * 2}:{k}:flags=area",
            "wave": f"aformat=channel_layouts=mono,showwaves=s={int(w * 0.84) // 2 * 2}x{k}:rate=30:mode=cline:draw=full:scale=sqrt:colors=white,format=gray",
            "notes": f"showcqt=s={w}x{k}:fps=30:axis=0:sono_h=0:bar_g=4,format=gray,scale={int(w * 0.84) // 2 * 2}:{k}"}[o.what]
    back = f"[1:v]scale={w}:{h}:force_original_aspect_ratio=increase:flags=lanczos,crop={w}:{h},setsar=1,format=yuv444p[p]" if o.picture else f"color=0x15151c:s={w}x{h}:r=30:d={sec:.3f},format=yuv444p[p]"
    g = f"[0:a:0]volume={gain:.3f},{draw}[m];color={c}:s={int(w * 0.84) // 2 * 2}x{k}:r=30:d={sec:.3f},format=yuva444p[c];[c][m]alphamerge[a];{back};[p][a]overlay=(W-w)/2:H*0.72-h/2:shortest=0,format=yuv420p[v]"
    out = Path(f"{o.out}.mp4")
    ff("-i", f, *(["-loop", 1, "-framerate", 30, "-i", o.picture] if o.picture else []), "-filter_complex", g, "-map", "[v]", "-map", "0:a:0", *X264, "-r", 30, "-t", f"{sec:.4f}", "-movflags", "+faststart", out)
    return {"files": [out]}


@verb("song", "lrc", "SONG --text @lyrics.txt", "a file with timed lyrics for players (.lrc), and .srt (graphics card)", {"--text": {"required": True}})
def lrc(o):
    import film, words
    lines = [l for x in o.text.splitlines() if (l := re.sub(r"\[[^\]]*\]", "", x).strip())]
    if not lines:
        raise EngineError("no words in the text")
    with temp() as d:   # words.py keeps its times beside what it hears
        f = d / ("song" + Path(o.files[0]).suffix)
        shutil.copyfile(o.files[0], f)
        t = words.times(f, " ".join(lines))
    rows, i = [], 0
    for l in lines:
        n = len(l.split())
        rows.append((t[i][0], t[min(i + n, len(t)) - 1][1], l))
        i += n
    a, b = Path(f"{o.out}.lrc"), Path(f"{o.out}.srt")
    a.write_text("".join(f"[{int(s // 60):02}:{s % 60:05.2f}]{l}\n" for s, _, l in rows), "utf-8")
    film.srt(b, [(s, max(min(e, rows[k + 1][0] - 0.04) if k + 1 < len(rows) else e, s + 0.3), l) for k, (s, e, l) in enumerate(rows)])
    return {"files": [a, b]}


# ---- songs: with the models (graphics card)
def apart(f, d, what="all"):
    """{"voice": path, "karaoke": ...} in the folder d."""
    hush(["audio", "stems", f, "--what", what, "--out", d / "stem"])
    return {n: d / f"stem-{n}.flac" for n in ("karaoke", *media.STEMS) if (d / f"stem-{n}.flac").is_file()}


def singing(f, d):
    """The voice of a song; refused when nobody sings."""
    v = apart(f, d, "voice")["voice"]
    if levels(v)["lufs"] < levels(f)["lufs"] - 25:
        raise EngineError(f"nobody sings in {Path(f).name}")
    return v


def new_take(d, name, style, text, abc=None, seconds=0, seed=0):
    hush(["song", "make", "--style", style, "--text", text, *(["--abc", abc] if abc else []), *(["--seconds", seconds] if seconds else []), "--seed", seed, "--out", d / name])
    return d / f"{name}.flac"


MAKE = {"--style": {"required": True}, "--text": {"default": "[Verse]"}, "--abc": {}, "--seed": whole(0)}


@verb("song", "takes", "--style ... --text ... [--count 4] [--seconds 60] [--abc SCORE] [--seed 0]", "several takes of one score to choose from, with length and loudness (graphics card, one after the other)",
      {**MAKE, "--text": {"required": True}, "--count": whole(4), "--seconds": num(60.0)}, files=0)
def takes(o):
    if not 2 <= o.count <= 12:
        raise EngineError("--count 2 to 12")
    score_ = Path(f"{o.out}.abc")
    with temp() as d:
        if not o.abc:
            hush(["song", "score", "--style", o.style, "--text", o.text, "--seed", o.seed, "--out", d / "score"])
        t = score_text(o.abc or d / "score.abc")
        score_.write_text(t if o.abc else media.short_intro(t)[0], "utf-8")
    files, say = [], []
    for k in range(o.count):
        out = f"{o.out}-{k + 1}"
        hush(["song", "make", "--style", o.style, "--text", o.text, "--abc", score_, "--seconds", o.seconds, "--seed", o.seed + k + 1, "--out", out])
        files.append(Path(out + ".flac"))
        l = levels(files[-1])
        say.append(f"{files[-1].name}: {facts(files[-1])[2]:.1f} s, {l['lufs']:.1f} LUFS, follows its score {walk(coarse(*chroma(files[-1])), score_notes(parse(score_.read_text('utf-8')))):.2f}")
    return {"files": [*files, score_], "say": say}


@verb("song", "renew", "SONG --from s [--to s] --abc SCORE --style ... --text ... [--seed 1]", "sings one section again, the rest stays; without --to the song goes on with the longer score from there (graphics card)",
      {**SPAN, **MAKE, "--abc": {"required": True}, "--seed": whole(1)})
def renew(o):
    f = o.files[0]
    s = parse(score_text(o.abc))
    sec, want = facts(f)[2], float(max(v["long"] for v in s["voices"].values())) * 60 / s["Q"]
    a, _ = ab(o, sec, "section")
    if o.end is None and want < a + 4:
        raise EngineError(f"the score ends at {want:.0f} s: write the bars that come after {a:.0f} s into it")
    with temp() as d:
        n = new_take(d, "new", o.style, o.text, o.abc, math.ceil(want + 6), o.seed)
        files, at = ([f, n, f], [a, o.end]) if o.end is not None else ([f, n], [a])
        x, say = bars_joined(o, [(p, None) for p in files], at, d)
        return store(o, x, 48000, say=say)


@verb("song", "add", "SONG --style 'solo bansuri, 92 BPM' [--abc SCORE] [--db -6]", "a new instrument plays along, on the same beat (graphics card)", {**MAKE, "--db": num(-6.0)})
def add(o):
    f = o.files[0]
    g = steady(grid(f), f)
    abc = o.abc or (s if (s := Path(f).with_suffix(".abc")).is_file() else None)
    with temp() as d:
        if abc:
            t = score_text(abc)
            if re.search(r"(?m)^V:\s*Vocal", t):
                (d / "s.abc").write_text(silent_voice(t), "utf-8")
                abc = d / "s.abc"
        n = new_take(d, "new", o.style, o.text, abc, math.ceil(g["sec"]), o.seed)
        return laid(o, f, g, n, d, o.db)


def laid(o, f, g, n, d, db, half=0):
    """n in step with f and under it."""
    y, _, k = in_step(o, n, d, g["tempo"], g["bars"][0], half=half)
    x, _ = load(fitted(f, d / "base.wav"), 48000, 2)
    y = np.pad(y, ((0, max(0, len(x) - len(y))), (0, 0)))[:len(x)]
    y *= 10 ** ((levels(f)["lufs"] - levels(n)["lufs"] + db) / 20)
    return store(o, x + y, 48000, say=[f"the new part ran at speed x{k:.3f}"])


@verb("song", "band", "VOICE --style 'warm folk band, 92 BPM' [--bpm N] [--db -4]", "a band for a voice that is there: its tune is written down, played, laid under it (graphics card)", {**MAKE, "--bpm": num(), "--db": num(-4.0)})
def band(o):
    f = o.files[0]
    t, ns, bpm, k, zero = heard_score(f, o.bpm, None, True)
    with temp() as d:
        (d / "s.abc").write_text(silent_voice(t), "utf-8")
        n = new_take(d, "new", o.style + ", instrumental, no vocals", o.text, d / "s.abc", math.ceil(facts(f)[2] + 4), o.seed)
        r = laid(o, f, {"tempo": bpm, "bars": [zero]}, n, d, o.db)
    return {**r, "say": [f"key {k}, {bpm:.0f} beats a minute, {len(ns)} notes", *r["say"]]}


@verb("song", "remix", "SONG --style 'house, 120 BPM' [--abc SCORE]", "the old voice over a new band (graphics card)", {**MAKE})
def remix(o):
    f = o.files[0]
    g = steady(grid(f), f)
    with temp() as d:
        v = singing(f, d)
        n = new_take(d, "new", o.style + ", instrumental, no vocals", o.text, o.abc, math.ceil(g["sec"]), o.seed)
        w = steady(grid(n), n)
        x, _, k = in_step(o, v, d, w["tempo"], w["bars"][0], own=g)
        y, _ = load(n, 48000, 2)
        half = key_step(n, f)
        if half:
            y, _ = load(fitted(n, d / "tuned.wav", 1, half), 48000, 2)
        m = max(len(x), len(y))
        x, y = (np.pad(z, ((0, m - len(z)), (0, 0))) for z in (x, y))
        x *= 10 ** ((levels(n)["lufs"] + 2 - levels(v)["lufs"]) / 20)
        return store(o, x + y, 48000, say=[f"the voice at speed x{k:.3f}, the band {half:+d} half tones"])


@verb("song", "mashup", "A B", "the voice of A over the music of B, in B's tempo and key (graphics card)", files=2)
def mashup(o):
    a, b = o.files[:2]
    ga, gb = steady(grid(a), a), steady(grid(b), b)
    half = key_step(a, b)
    with temp() as d:
        (d / "a").mkdir(), (d / "b").mkdir()
        v, m = singing(a, d / "a"), apart(b, d / "b", "karaoke")["karaoke"]
        x, _, k = in_step(o, v, d, gb["tempo"], gb["bars"][0], own=ga, half=half)
        y, _ = load(m, 48000, 2)
        x = np.pad(x, ((0, max(0, len(y) - len(x))), (0, 0)))[:len(y)]
        x *= 10 ** ((levels(m)["lufs"] + 2 - levels(v)["lufs"]) / 20)
        return store(o, x + y, 48000, say=[f"the voice at speed x{k:.3f}, {half:+d} half tones"])


@verb("song", "rebalance", "SONG --gains voice=2,drums=-3", "voice, drums, bass or the other louder or softer in a finished mix (graphics card)", {"--gains": {"required": True}})
def rebalance(o):
    m = [re.fullmatch(r"\s*(voice|drums|bass|other)=([+-]?[\d.]+)\s*", p) for p in o.gains.split(",")]
    if not all(m):
        raise EngineError("--gains voice=2,drums=-3 with voice, drums, bass, other")
    with temp() as d:
        s = apart(o.files[0], d)
        x, _ = load(fitted(o.files[0], d / "mix.wav"), 48000, 2)
        for q in m:   # the mix itself stays, only the difference is laid on it: nothing gets lost
            y, _ = load(s[q[1]], 48000, 2)
            n = min(len(x), len(y))
            x[:n] += y[:n] * (10 ** (float(q[2]) / 20) - 1)
        return store(o, x, 48000)


@verb("song", "release", "SONG [--lufs -14] [--short 30]", "all versions at once, equally treated: -main, -novoice, -voice, -drums, -bass, -other, -short (graphics card)", {"--lufs": num(-14.0), "--short": num(30.0)})
def release(o):
    f = o.files[0]
    files, say = [], []
    with temp() as d:
        s = apart(f, d)
        whole_ = argparse_like(o, f, f"{o.out}-main", lufs=o.lufs, like=None, clean=False)
        r = master(whole_)
        main_ = r["files"][0]
        files, say = [main_], r["say"]
        k = levels(main_)["lufs"] - levels(f)["lufs"]
        for n in ("karaoke", "voice", "drums", "bass", "other"):
            r = run(o, f"[0:a:0]volume={k:.2f}dB,{ceiling(-1, facts(s[n])[0])}[z]", s[n], tail="-" + ("novoice" if n == "karaoke" else n))
            files += r["files"]
        if o.short and facts(f)[2] > o.short + 5:
            import beats
            t = d / ("main" + main_.suffix)
            shutil.copyfile(main_, t)
            try:
                files.append(beats.fit(t, o.short, Path(f"{o.out}-short.flac"))[0])
            except No as e:
                say.append(f"no short version: {e}")
    return {"files": files, "say": say}


def argparse_like(o, f, out, **k):
    import argparse
    return argparse.Namespace(**{**vars(o), "files": [str(f)], "out": out, **k})


@verb("song", "clean-word", "SONG --text 'all sung words' --word damn", "takes a word out of a song: the band plays on there (graphics card)", {"--text": {"required": True}, "--word": {"required": True}})
def clean_word(o):
    import words
    bare = lambda t: re.sub(r"[^\w]", "", t.lower())
    if bare(o.word) not in map(bare, o.text.split()):
        raise EngineError(f"{o.word} is not in --text")
    with temp() as d:
        s = apart(o.files[0], d, "all")
        t = [w for w in words.times(s["voice"], o.text) if bare(w[2]) == bare(o.word)]
        x, _ = load(fitted(o.files[0], d / "mix.wav"), 48000, 2)
        y, _ = load(s["karaoke"], 48000, 2)
        n = min(len(x), len(y))
        q = np.arange(n) / 48000
        g = np.zeros(n)
        for a, b, _ in t:
            g = np.maximum(g, np.clip(np.minimum(q - a + 0.05, b + 0.05 - q) / 0.02, 0, 1))
        x[:n] = x[:n] * (1 - g[:, None]) + y[:n] * g[:, None]
        return store(o, x.astype(np.float32), 48000, say=[f"out at {a:.2f}-{b:.2f} s" for a, b, _ in t])


@verb("song", "voice-in-it", "F", "is there a voice in an instrumental: how far the voice lies under the music (graphics card)")
def voice_in_it(o):
    with temp() as d:
        v = apart(o.files[0], d, "voice")["voice"]
        a, b = (frames(f, 50)[0] for f in (o.files[0], v))
        n = 10 * math.log10((np.sort(a ** 2)[-len(a) // 10:].mean() + 1e-12) / (np.sort(b ** 2)[-len(b) // 10:].mean() + 1e-12))
    return {"files": [], "say": [f"the voice lies {n:.0f} dB under the music: " + ("no voice" if n >= 20 else "maybe traces: listen" if n >= 12 else "somebody sings")]}


# ---- voices: whose it is, who speaks when, another voice for the same take
def mouth(x, rate):
    """(pitch, 20 numbers for the colour of the voice), both each 10 ms."""
    r, h, n = 16000, 160, 512
    m = x.mean(1)
    if rate != r:
        m = np.interp(np.arange(0, len(m) / rate, 1 / r), np.arange(len(m)) / rate, fir(m[:, None], rate, [0, 7000, 7900, max(rate / 2, 8000)], [0, 0, -80, -80], 255)[:, 0] if rate > r else m)
    f = pitches(m[:, None], r, 60, 500)
    P = np.abs(np.fft.rfft(np.lib.stride_tricks.sliding_window_view(np.pad(m, (n // 2, n)), n)[::h][:len(f)] * np.hamming(n))) ** 2
    mel = lambda hz: 2595 * np.log10(1 + hz / 700)
    q, e = mel(np.fft.rfftfreq(n, 1 / r))[:, None], np.linspace(mel(100), mel(7600), 32)
    B = np.maximum(0, np.minimum((q - e[:-2]) / (e[1] - e[0]), (e[2:] - q) / (e[1] - e[0])))
    C = np.log(P @ B + 1e-7) @ np.cos(np.pi * np.outer(np.arange(1, 20), np.arange(30) + 0.5) / 30).T / 15
    k = min(len(f), len(C))
    return f[:k], C[:k]


def voiceprint(f, C):
    """20 numbers that belong to the speaker more than to the words: the pitch and the mean colour of the tones."""
    on = f > 0
    return np.concatenate([[np.log2(np.median(f[on])) * 1.8], C[on].mean(0)]) if on.sum() >= 30 else None


SAME, OTHER = 1.2, 1.8   # 32 lines of 7 voices: same 1.1 (95% under 2.0), others 2.8 (5% under 1.2); 93 of 100 pairs stand in the right order


def print_of(f):
    x, r = load(f, 16000, 1)
    p = voiceprint(*mouth(x[:r * 60], r))
    if p is None:
        raise EngineError(f"{Path(f).name}: less than 0.3 s of clear voice in it")
    return p


@verb("voice", "same", "SAMPLE F [F2 ...]", "is it the voice of the sample? by pitch and colour of the voice; give a second sample's file to compare with", files=2)
def same(o):
    a = print_of(o.files[0])
    say = []
    for f in o.files[1:]:
        d = float(np.linalg.norm(print_of(f) - a))
        say.append((d, f"{Path(f).name}: {d:.2f} away, " + ("the same voice, as far as numbers tell" if d < SAME else "another voice" if d > OTHER else "not clear: listen")))
    return {"files": [], "say": [t for _, t in say] + ([f"nearest: {Path(min(zip(say, o.files[1:]))[1]).name}"] if len(say) > 1 else [])}


def speakers(f, count=0, refs=()):
    """[(from, to, number)]: phrases put together by voice, then the borders moved to where the voice changes."""
    x, r = load(f, 16000, 1)
    p, C = mouth(x, r)
    F = np.concatenate([np.log2(np.maximum(p, 1))[:, None] * 1.8, C], 1)
    seg = []
    for a, b in spoken(f, 0.25):
        n = max(1, round((b - a) / 2.5))   # a long phrase may hold two people
        seg += [(a + (b - a) * k / n, a + (b - a) * (k + 1) / n) for k in range(n)]
    pr = [voiceprint(p[int(a * 100):int(b * 100)], C[int(a * 100):int(b * 100)]) for a, b in seg]
    good = [i for i, q in enumerate(pr) if q is not None]
    if not good:
        raise EngineError("no clear voice in it")
    if refs:
        M = np.stack([print_of(q) for q in refs])
    else:
        G = [[i] for i in good]
        mid = lambda g: np.average([pr[i] for i in g], 0, [seg[i][1] - seg[i][0] for i in g])
        while len(G) > max(count, 1):
            d, i, j = min((float(np.linalg.norm(mid(G[i]) - mid(G[j]))), i, j) for i in range(len(G)) for j in range(i))
            if not count and d > OTHER:
                break
            G[j] += G.pop(i)
        G.sort(key=min)
        M = np.stack([mid(g) for g in G])
    on, half = np.flatnonzero(p > 0), 40
    for _ in range(4):   # each moment to the nearest voice, a change costs something; then the voices anew
        near_ = np.stack([smooth(np.where(p > 0, ((F - m) ** 2).sum(1), 0), half) / np.maximum(smooth((p > 0).astype(float), half), 0.05) for m in M], 1)
        best, back = near_[0].copy(), []
        for row in near_[1:]:
            j = int(best.argmin())
            back.append(np.where(best[j] + 25 < best, j, np.arange(len(M))))
            best = np.minimum(best, best[j] + 25) + row
        k = [int(best.argmin())]
        for b in reversed(back):
            k.append(int(b[k[-1]]))
        k = np.array(k[::-1])
        if not refs:
            M = np.stack([F[on][k[on] == i].mean(0) if (k[on] == i).sum() > 30 else M[i] for i in range(len(M))])
    out = []
    for a, b in spoken(f, 0.25):
        t = np.arange(int(a * 100), min(int(b * 100), len(k)))
        for g in np.split(t, np.flatnonzero(np.diff(k[t])) + 1) if len(t) else ():
            w = int(k[g[0]])
            if out and out[-1][2] == w and g[0] / 100 - out[-1][1] < 1.0:
                out[-1][1] = (g[-1] + 1) / 100
            else:
                out.append([g[0] / 100, (g[-1] + 1) / 100, w])
    return [tuple(q) for q in out if q[1] - q[0] > 0.15]


@verb("voice", "who", "F [--voices 2] [--sample NAME=FILE ...]", "who speaks when: turns with their seconds, also as .json; with samples by name", {"--voices": whole(0), "--sample": {"action": "append", "default": []}})
def who(o):
    ref = [s.split("=", 1) for s in o.sample]
    if any(len(s) != 2 or not Path(s[1]).is_file() for s in ref) or not 0 <= o.voices <= 12:
        raise EngineError("--sample is written NAME=FILE, --voices up to 12")
    t = speakers(o.files[0], o.voices, [s[1] for s in ref])
    name_ = lambda k: ref[k][0] if ref else f"voice {k + 1}"
    out = Path(f"{o.out}.json")
    out.write_text(json.dumps([{"from": round(a, 2), "to": round(b, 2), "who": name_(k)} for a, b, k in t], ensure_ascii=False, indent=1), "utf-8")
    return {"files": [out], "say": [f"{a:.2f}-{b:.2f} {name_(k)}" for a, b, k in t]}


def allowed(ref):
    """The sample of a voice that may be used: a library voice with consent on record, or one that was designed here."""
    import lib
    if re.fullmatch(r"voice/[a-z0-9-]+(@\d+)?", ref):
        try:
            _, d, data = lib.version(ref)
        except No as e:
            raise EngineError(str(e)) from None
        if not data.get("consent"):
            raise EngineError(f"{ref} has no consent on record: lib.py set {ref} consent=...")
        return d / data["files"]["sample"]
    if not Path(ref).is_file():
        raise EngineError(f"no file {ref}")
    os.environ.setdefault("MEDIA_STATE", str(engine.STATE))   # the job log that this engine writes
    if lib.proven(ref) != "voice.design":   # a clone may be of anybody
        raise EngineError(f"whose voice is {Path(ref).name}? It was not designed here: put it into the library with its consent (lib.py new voice/<name>) and give voice/<name>")
    return Path(ref)


VOICED = 5.0


def in_step_with(new, old, rate):
    """(seconds in new, seconds in old): the same words found in both, whoever speaks them."""
    def feel_(x):
        f, C = mouth(x, rate)
        v = dbs(np.sqrt(smooth(np.interp(np.arange(len(C)) * rate / 100, np.arange(len(x)), x.mean(1) ** 2 if len(x) else x), 2) + 1e-12))[:len(C)]
        v = np.clip(v - np.percentile(v, 95), -45, 0)
        on = v > -30
        Z = (C - C[on].mean(0)) / (C[on].std(0) + 1e-6)
        return np.concatenate([Z[::2, :13] * np.clip((v[::2, None] + 45) / 25, 0, 1), v[::2, None] / 8, VOICED * smooth((f > 0).astype(float), 3)[:len(C)][::2, None]], 1)   # a tone must land on a tone: a drawn-out hiss is no song
    A, B = feel_(old), feel_(new)
    D = np.sqrt(np.maximum((A ** 2).sum(1)[:, None] + (B ** 2).sum(1)[None] - 2 * A @ B.T, 0))
    n, m = D.shape
    S, W = np.full((n + 1, m + 1), np.inf), np.zeros((n, m), np.int8)
    S[0, 0] = 0
    for s in range(n + m - 1):   # one slanting line after the other, whole lines at once
        i = np.arange(max(0, s - m + 1), min(n, s + 1))
        j = s - i
        c = np.stack([S[i, j] + 1.6 * D[i, j], S[i, j + 1] + D[i, j] + 0.15, S[i + 1, j] + D[i, j] + 0.15])
        W[i, j] = c.argmin(0)
        S[i + 1, j + 1] = c.min(0)
    i, j, path = n - 1, m - 1, []
    while i >= 0 and j >= 0:
        path.append((i, j))
        w = W[i, j]
        i, j = i - (w != 2), j - (w != 1)
    q = np.array(path[::-1], float)
    t = np.unique(q[:, 0])
    u = np.array([q[q[:, 0] == a, 1].mean() for a in t])
    return np.maximum.accumulate(smooth(u, 2)) * 0.02, t * 0.02


def acted_like(new, take, rate, same_height=False, keep=1.0):
    """The new voice speaks as the take was spoken: its times, its tune, its loudness."""
    src, dst = in_step_with(new, take, rate)
    L = len(take) / rate
    src, dst = np.concatenate([[0], src[5:-5:5], [len(new) / rate]]), np.concatenate([[0], dst[5:-5:5], [L]])
    y = stretch(new, rate, src, dst)
    n = min(len(y), len(take))
    y, take = y[:n], take[:n]
    a, b = pitches(take, rate, 60, 1000 if same_height else 500), pitches(y, rate, 60, 500)
    k = min(len(a), len(b))
    a, b = a[:k], b[:k]
    if (a > 0).sum() > 10 and (b > 0).sum() > 10:
        la, lb = (np.interp(np.arange(k), np.flatnonzero(v > 0), np.log2(v[v > 0])) for v in (a, b))
        ma, mb = np.median(la[a > 0]), np.median(lb[b > 0])
        goal = la - round(ma - mb) if same_height else (la - ma) * keep + mb   # a song keeps its key: at most by octaves
        y = shift(y, rate, b, 2 ** np.clip(smooth(goal, 1) - lb, -1.6, 1.6))
    va, vb = (np.sqrt(smooth(smooth((v ** 2).mean(1), rate // 100), rate // 100)) + 1e-6 for v in (take, y))
    va, vb = va / np.percentile(va, 90), vb / np.percentile(vb, 90)
    g = np.clip(va / vb, 10 ** (-30 / 20), 10 ** (9 / 20))
    y = y * smooth(g, rate // 100)[:, None]
    return (y * math.sqrt((take ** 2).mean() / ((y ** 2).mean() + 1e-12))).astype(np.float32)


def other_voice(f, ref, text, ref_text, seed, d, sung=False, keep=1.0):
    """(samples, rate, words): spoken anew by the model with the wanted voice, then laid on the old acting."""
    import words
    x, rate = load(f, 48000, 1)
    sec = len(x) / rate
    text = text or media.hear(f, None, sung)["text"]
    text = re.sub(r"\[[^\]]*\]", " ", text).strip()
    if not text:
        raise EngineError("no words heard in it: --text")
    ref_text = ref_text or media.hear(ref)["text"]
    old = Path(d) / "take.flac"
    ff("-i", f, "-map", "0:a:0", "-ac", 1, "-ar", 48000, old)
    ph, w = spoken(old, 0.3), text.split()
    piece = [(0.0, sec, " ".join(w))]
    if sec > 12 or sung:   # by phrases: short pieces stay near the take
        t = words.times(old, text)
        cut_, piece, go = [0.0, *[(a[1] + b[0]) / 2 for a, b in zip(ph, ph[1:])], sec], [], 0.0
        for a, b in zip(cut_, cut_[1:]):
            if b - go >= (3 if sung else 6) or b == sec:
                s = " ".join(q[2] for q in t if go <= (q[0] + q[1]) / 2 < b or b == sec and q[0] >= b)
                piece.append((go, b, s))
                go = b
    y = np.zeros_like(x)
    for k, (a, b, s) in enumerate(piece):
        if not s:
            if any(min(q, b) - max(p, a) > 0.4 for p, q in ph):
                print(f"NOTE {a:.1f}-{b:.1f} s: a voice is there, but the text has no words for it: left silent")
            continue
        i, j = int(a * rate), int(b * rate)
        said = sum(min(q, b) - max(p, a) for p, q in ph if q > a and p < b)
        slow = min(said, max(1.0, 0.42 * len(s.split()) + 0.3)) if sung else said + 0.2   # sung words are long: spoken at an easy pace, drawn out after
        hush(["voice", "clone", "--ref", ref, "--ref-text", ref_text, "--text", s, "--seconds", f"{slow:.2f}", "--seed", seed, "--out", Path(d) / f"n{k}"])
        z, _ = load(Path(d) / f"n{k}.flac", rate, 1)
        z = acted_like(z, x[i:j], rate, sung, keep)
        y[i:i + len(z)] = z
    return y, rate, text


TURN = {"--ref": {"required": True}, "--text": {"default": ""}, "--ref-text": {"default": "", "dest": "ref_text"}, "--seed": whole(1)}


@verb("voice", "turn", "TAKE --ref VOICE [--text 'its words'] [--tune 1]", "a spoken take in another voice: same words, times, tune and loudness; a clip keeps its picture (graphics card)", {**TURN, "--tune": num(1.0)})
def turn(o):
    ref = allowed(o.ref)
    if not 0 <= o.tune <= 2:
        raise EngineError("--tune 0 to 2: how much of the ups and downs of the take")
    with temp() as d:
        y, rate, text = other_voice(o.files[0], ref, o.text, o.ref_text, o.seed, d, keep=o.tune)
        far = [np.linalg.norm(voiceprint(*mouth(q, rate)) - print_of(ref)) for q in (load(o.files[0], rate, 1)[0], y)]
        say = [f"said: {text}", f"distance to the wanted voice {far[0]:.2f} -> {far[1]:.2f}"]
        if probe(o.files[0])["video"]:
            r = store(o, y, rate, out=Path(d) / "sound.flac")
            out = Path(f"{o.out}.mp4")
            ff("-i", o.files[0], "-i", r["files"][0], "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", out)
            return {"files": [out], "say": say}
        return store(o, y, rate, say=say)


@verb("song", "sung-by", "SONG --ref VOICE --text @lyrics.txt", "the song in another voice that said yes: the words spoken by it, drawn out and laid on the old tune (graphics card)", {**TURN, "--db": num(0.0)})
def sung_by(o):
    ref = allowed(o.ref)
    with temp() as d:
        s = apart(o.files[0], d, "all")
        y, rate, _ = other_voice(s["voice"], ref, o.text, o.ref_text, o.seed, d, True)
        band_, _ = load(s["karaoke"], rate, 2)
        old, _ = load(s["voice"], rate, 1)
        k = min(len(y), len(band_))
        a, b = (pitches(v[:k], rate, 60, 1000) for v in (old, y))
        on = (a[:len(b)] > 0) & (b[:len(a)] > 0)
        c = np.abs(np.log2(b[:len(a)][on] / a[:len(b)][on]))
        fit = float((np.abs(c - np.round(c)) < 0.08).mean()) if on.any() else 0
        z = band_[:k] + y[:k] * 0.9 * 10 ** (o.db / 20)
        r = store(o, z.astype(np.float32), rate, say=[f"{fit:.0%} of its tones stand where the singer's stood"])
        v = store(o, y, rate, out=Path(f"{o.out}-voice.flac"))
        return {**r, "files": [*r["files"], *v["files"]]}


FEELING = {   # ups and downs of the tune, semitones higher, pace, loud against soft, dB at 3 kHz: measured habits of acted speech
    "angry": (1.7, 2.0, 1.10, 1.5, 5), "sad": (0.55, -1.5, 0.84, 0.8, -4), "happy": (1.6, 2.5, 1.06, 1.2, 2), "afraid": (1.3, 3.5, 1.15, 1.1, 0),
    "tired": (0.5, -2.0, 0.80, 0.7, -5), "shouting": (1.5, 4.5, 0.97, 0.6, 8), "calm": (0.75, -0.5, 0.94, 0.8, -1), "cold": (0.35, -1.0, 0.95, 0.9, 1)}


def felt(x, rate, what, much=1.0):
    wide, up, pace, punch, bright = FEELING[what]
    f = pitches(x, rate, 60, 500)
    if (f > 0).sum() < 20:
        raise EngineError("no clear voice in it")
    l = np.interp(np.arange(len(f)), np.flatnonzero(f > 0), np.log2(f[f > 0]))
    by = np.clip((l - np.median(l[f > 0])) * (wide - 1) * much + up * much / 12, -0.9, 0.9)
    y = shift(x, rate, f, 2 ** smooth(by, 2))
    v = np.sqrt(smooth((y ** 2).mean(1), rate // 12)) + 1e-6
    y = y * (np.clip(v / np.percentile(v, 80), 0.1, 2) ** ((punch - 1) * much))[:, None]
    y = fir(y, rate, [0, 900, 3000, min(6000, rate / 2.1), rate / 2], [0, 0, bright * much, bright * much * 0.6, 0], 511)
    L = len(y) / rate
    p = pace ** much
    y = stretch(y, rate, [0, L], [0, L / p])
    return (y * math.sqrt((x ** 2).mean() / ((y ** 2).mean() + 1e-12))).astype(np.float32)


@verb("voice", "feel", "F --what angry|sad|happy|afraid|tired|shouting|calm|cold [--much 1] [--text NEW --ref-text ...]",
      "a line said with a feeling; with --text F is the sample and the voice says the new words that way (graphics card)", {"--what": {"required": True}, "--much": num(1.0), "--text": {"default": ""}, "--ref-text": {"default": "", "dest": "ref_text"}, "--seed": whole(1)})
def feel(o):
    if o.what not in FEELING or not 0 < o.much <= 1.5:
        raise EngineError("--what " + ", ".join(FEELING) + "; --much up to 1.5")
    x, rate = load(o.files[0], ch=1)
    if not o.text:
        return store(o, felt(x, rate, o.what, o.much), rate)
    ref = allowed(o.files[0])
    with temp() as d:
        s = store(o, felt(x, rate, o.what, o.much), rate, out=Path(d) / "ref.flac")["files"][0]
        hush(["voice", "clone", "--ref", s, "--ref-text", o.ref_text or media.hear(ref)["text"], "--text", o.text, "--seed", o.seed, "--out", Path(d) / "new"])
        y, r = load(Path(d) / "new.flac", ch=1)
        return store(o, y, r, say=[f"the sample was made {o.what} first, the voice took it over"])


# ---- voices: which language
LISTEN = """
import sys, json, numpy as np, subprocess, torch
from transformers import WhisperForConditionalGeneration as W, WhisperProcessor as P
torch.set_num_threads(6)
d, f = sys.argv[1:3]
p, m = P.from_pretrained(d), W.from_pretrained(d, dtype=torch.float32).eval()
a = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-i", f, "-vn", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True).stdout, np.float32)
out = []
for s in ([0] if a.size < 60 * 16000 else [a.size // 4, a.size // 2, a.size * 3 // 4]):
    i = p(a[s:s + 30 * 16000].copy(), sampling_rate=16000, return_tensors="pt").input_features
    with torch.no_grad():
        l = m(i, decoder_input_ids=torch.tensor([[m.config.decoder_start_token_id]])).logits[0, -1]
    t = m.generation_config.lang_to_id
    q = torch.softmax(l[list(t.values())], 0)
    out.append({k[2:-2]: float(v) for k, v in zip(t, q)})
print(json.dumps({k: sum(o[k] for o in out) / len(out) for k in out[0]}))
"""


@verb("voice", "language", "F", "which language is spoken, and the second guess (on the processor, half a minute)")
def spoken_language(o):
    heard(load(o.files[0], 16000, 1)[0], o.files[0]) if facts(o.files[0])[2] < LONG else None
    d = next((engine.BASE / "models/audio_encoders/models--openai--whisper-large-v3-turbo/snapshots").glob("*"), None)
    if not d or not Path(engine.PY).is_file():
        raise EngineError("the Whisper model or ComfyUI's Python is not there: setup.py")
    r = subprocess.run([str(engine.PY), "-X", "utf8", "-c", LISTEN, str(d), str(o.files[0])], capture_output=True, text=True, encoding="utf-8")
    if r.returncode:
        raise EngineError(r.stderr.strip()[-300:])
    t = sorted(json.loads(r.stdout.splitlines()[-1]).items(), key=lambda q: -q[1])
    return {"files": [], "say": [f"{t[0][0]} {t[0][1]:.0%}, then {t[1][0]} {t[1][1]:.0%}" + (": not sure, listen" if t[0][1] < 0.6 else "")]}


# ---- songs: a recording sung anew, notes on paper
def plain_tune(ns, notes):
    """What a singer adds goes out: slides between tones, wrong octaves of the pitch finder, tiny gaps."""
    mid = lambda i: float(np.median([p for *_, p in ns[max(0, i - 4):i + 5]]))
    ns = [(a, d, p + 12 * round((mid(i) - p) / 12) if abs(p - mid(i)) > 8 else p) for i, (a, d, p) in enumerate(ns)]
    out = []
    for i, (a, d, p) in enumerate(ns):
        near_ = out and a - (out[-1][0] + out[-1][1]) <= 1
        after = ns[i + 1] if i + 1 < len(ns) and ns[i + 1][0] - a - d <= 1 else None
        if near_ and p == out[-1][2] and d == 1:
            out[-1][1] = a + d - out[-1][0]
        elif d == 1 and p % 12 not in notes and (near_ or after):   # a slide: it belongs to the tone it leads to, or comes from
            if after:
                ns[i + 1] = (a, after[0] + after[1] - a, after[2])
            else:
                out[-1][1] = a + d - out[-1][0]
        else:
            if near_:
                out[-1][1] = a - out[-1][0]
            out.append([a, d, p])
    return [tuple(n) for n in out]


def recorded_score(f, voice_):
    """A score out of a finished recording: the tune of its voice, the chords of its band, on its own bars."""
    g = grid(f)
    q, zero = 1 / g["per"], float(g["bars"][0])
    ns = [((a - zero) * q, (b - a) * q, p) for a, b, p in notes_heard(voice_)]
    early = math.ceil(max(0, -min(n[0] for n in ns)) / 4 - 0.02) * 4   # an upbeat needs a bar before the first
    k = keys(chroma(f)[0])[0][1]
    s16 = plain_tune(sixteenths([(a + early, d, p) for a, d, p in ns]), scale(k))
    names, was = [], None
    line = chord_line(f)
    for h in range(0, max(a + d for a, d, _ in s16), 8):   # one chord for every half bar
        a, b = zero + (h / 4 - early) / q, zero + (h / 4 + 2 - early) / q
        t = max(line, key=lambda c: min(b, c[1]) - max(a, c[0]), default=None)
        if t and t[2] != "-" and min(b, t[1]) > max(a, t[0]) and t[2] != was:
            names.append((h, t[2]))
            was = t[2]
    return write_abc(s16, [], g["tempo"], k, names), len(ns), g["tempo"], k


@verb("song", "cover", "SONG --style 'slow piano ballad, female voice' --text @lyrics.txt", "a finished recording sung and played anew: its tune and chords are written down first (graphics card)", {"--style": {"required": True}, "--text": {"required": True}, "--seed": whole(0), "--score-only": {"action": "store_true", "dest": "score_only"}})
def cover(o):
    out = Path(f"{o.out}.abc")
    with temp() as d:
        t, n, bpm, k = recorded_score(o.files[0], apart(o.files[0], d, "voice")["voice"])
        out.write_text(t, "utf-8")
        say = [f"{n} notes, key {k}, {bpm:.0f} beats a minute"]
        if o.score_only:
            return {"files": [out], "say": say}
        f = new_take(d, "new", o.style, o.text, out, math.ceil(facts(o.files[0])[2] + 4), o.seed)
        new = Path(f"{o.out}.flac")
        shutil.copyfile(f, new)
        say.append(f"follows the tune {walk(coarse(*chroma(new)), score_notes(parse(t))):.2f} (from 0.55 it is the tune)")
    return {"files": [new, out], "say": say}


def engrave(s, title=""):
    """The pages of a score, drawn: staves, clefs, key, bars, notes with flags, ties and dots, chords over them."""
    from PIL import Image, ImageDraw, ImageFont
    W, H, G, M = 1654, 2339, 14, 110   # A4 at 200 dots to the inch
    font = lambda n, z: ImageFont.truetype(n, z)
    try:
        sign, word_, small = font("seguisym.ttf", 74), font("arial.ttf", 25), font("arial.ttf", 20)
    except OSError:
        raise EngineError("the fonts of Windows are needed: seguisym.ttf, arial.ttf") from None
    vs = [(n, v) for n, v in s["voices"].items() if v["notes"]]
    if not vs:
        raise EngineError("no notes in the score")
    bar = float(s["M"] * 4)
    count = math.ceil(max(float(v["long"]) for _, v in vs) / bar - 1e-6)
    sig = signature(s["K"])
    sharp = sum(v > 0 for v in sig.values()) >= sum(v < 0 for v in sig.values())
    white = {k: STEP[k] for k in "CDEFGAB"}

    def seat(p, bent):
        """(steps from C0, sign to draw)"""
        for l, h in white.items():   # a tone of the key first, then the plain ones, then sharps or flats
            if (h + sig.get(l, 0)) % 12 == p % 12:
                a = sig.get(l, 0)
                break
        else:
            l, a = next(((l, a) for a in ((0, 1, -1) if sharp else (0, -1, 1)) for l, h in white.items() if (h + a) % 12 == p % 12))
        n = "CDEFGAB".index(l) + 7 * ((p - a - white[l]) // 12)
        now = bent.get(n, sig.get(l, 0))
        bent[n] = a
        return n, None if a == now else {0: "\u266e", 1: "\u266f", -1: "\u266d"}[a]

    def parts(a, b):
        """A length in lengths that can be written: (start, length)"""
        out = []
        while b - a > 0.06:
            n = next((x for x in (4, 3, 2, 1.5, 1, 0.75, 0.5, 0.25) if x <= b - a + 0.01), 0.25)
            out.append((a, n))
            a += n
        return out
    pages, y, at_bar, drawn = [], H, 0, 0
    per = 4 if max(len(v["notes"]) for _, v in vs) / max(count, 1) < 9 else 3
    high = {n: float(np.median([p for *_, p in v["notes"]])) for n, v in vs}
    tall = 13 * G
    while at_bar < count:
        if y + tall * len(vs) > H - M:
            im = Image.new("L", (W, H), 255)
            pages.append(im)
            d, y = ImageDraw.Draw(im), M
            if len(pages) == 1:
                d.text((W / 2, M), title, 0, font("arial.ttf", 44), "mm")
                d.text((M, M + 50), f"\u2669 = {s['Q']:.0f}", 0, sign.font_variant(size=30))
                y += 130
            d.text((W / 2, H - 60), str(len(pages)), 0, small, "mm")
        n_ = min(per, count - at_bar)
        x0 = M + 150 + 14 * sum(1 for v in sig.values() if v)
        wide = (W - M - x0) / per
        for r, (name, v) in enumerate(vs):
            top = y + r * tall + 4 * G
            low = high[name] < 57
            base = 23 if low else 35   # the middle line: D3 or B4, in steps from C0 where C5 of MIDI 60 is 35
            base = 5 * 7 - 6 if low else 5 * 7 + 6
            Y = lambda n: top + 2 * G - (n - base) * G / 2
            for k in range(5):
                d.line((M, top + k * G, x0 + wide * n_, top + k * G), 0, 2)
            d.text((M + 8, top + 2 * G + (0 if not low else -4)), "\U0001D122" if low else "\U0001D11E", 0, sign, "lm")
            if len(vs) > 1 and not at_bar:
                d.text((M + 6, top - 34), name, 90, small, "lm")
            for k, l in enumerate("FCGDAEB" if sharp else "BEADGCF"):
                if sig.get(l):
                    n = "CDEFGAB".index(l) + 7 * (4 if low else 5)
                    n = n + 7 if Y(n) > top + 3 * G + 2 else n
                    n = n - 7 if Y(n) < top - G / 2 else n
                    d.text((M + 78 + 14 * k, Y(n)), "\u266f" if sharp else "\u266d", 0, sign.font_variant(size=34), "mm")
            if not at_bar:
                for k, t in enumerate(str(s["M"] if s["M"].denominator > 1 else "4/4").split("/")):
                    d.text((x0 - 24, top + G + 2 * G * k), t, 0, font("arialbd.ttf", 34), "mm")
            for b in range(at_bar, at_bar + n_):
                left, lo, hi, bent = x0 + (b - at_bar) * wide, b * bar, (b + 1) * bar, {}
                X = lambda t: left + 30 + (t - lo) / bar * (wide - 44)
                d.line((left + wide, top, left + wide, top + 4 * G), 0, 2 if b < count - 1 else 7)
                drawn += r == 0
                if not r:
                    d.text((left + 4, top - 50), str(b + 1), 120, small, "lm")
                    for t, c in s["chords"]:
                        if lo <= t < hi:
                            d.text((X(float(t)), top - 74), c, 0, word_, "lm")
                t = lo
                ns = [(max(float(a), lo), min(float(a + n), hi), p, float(a + n) > hi + 0.01) for a, n, p in v["notes"] if a < hi and a + n > lo]
                for a, e, p, on in [*sorted(ns), (hi, hi, None, False)]:
                    for q, n in parts(t, a):   # rests
                        x, m = X(q) + 6, top + 2 * G
                        if n >= 2:
                            d.rectangle((x - 2, m - G if n >= 3 else m - G / 2, x + 18, m - G / 2 if n >= 3 else m), 0)
                        else:
                            d.text((x + 6, m), "\U0001D13D" if n >= 1 else "\U0001D13E" if n >= 0.5 else "\U0001D13F", 0, sign.font_variant(size=48), "mm")
                    if p is None:
                        break
                    n0, mark = seat(p, bent)
                    bits = parts(a, e) or [(a, 0.25)]
                    for k, (q, n) in enumerate(bits):
                        x, yy, up = X(q) + 8, Y(n0), n0 < base
                        for z in [*range(base + 6, n0 + 1, 2), *range(base - 6, n0 - 1, -2)]:
                            d.line((x - 16, Y(z), x + 16, Y(z)), 0, 2)
                        d.ellipse((x - 10, yy - 7, x + 10, yy + 7), 0 if n < 2 else 255, 0, 3)
                        if n in (3, 1.5, 0.75):
                            d.ellipse((x + 15, yy - 6, x + 20, yy - 1), 0)
                        if mark and not k:
                            d.text((x - 21, yy), mark, 0, sign.font_variant(size=32), "mm")
                        if n < 4:
                            sx, ey = (x + 9, yy - 3.5 * G) if up else (x - 9, yy + 3.5 * G)
                            d.line((sx, yy, sx, ey), 0, 3)
                            for c in range(0 if n >= 1 else 1 if n >= 0.5 else 2):
                                u = ey + c * 11 * (1 if up else -1)
                                d.line((sx, u, sx + 13, u + (16 if up else -16)), 0, 4)
                        if k < len(bits) - 1 or on:
                            nx = X(bits[k + 1][0]) + 8 if k < len(bits) - 1 else left + wide + 24
                            box = (x + 4, yy + 2, nx - 4, yy + 22) if up else (x + 4, yy - 22, nx - 4, yy - 2)
                            if box[2] > box[0] + 4:
                                d.arc(box, *((10, 170) if up else (190, 350)), 0, 3)
                    t = max(t, e)
        d.line((M, y + 4 * G, M, y + (len(vs) - 1) * tall + 8 * G), 0, 3)
        y += tall * len(vs) + 2 * G
        at_bar += n_
    return pages, drawn


@verb("song", "sheet", "S.abc [--title ...]", "the notes on paper: .pdf in A4 and a .png of the first page", {"--title": {}})
def sheet(o):
    t = score_text(o.files[0])
    s = parse(t)
    m = re.search(r"(?m)^T:[ \t]*(\S.*)$", t)
    pages, n = engrave(s, o.title or (m[1].strip() if m else Path(o.files[0]).stem))
    a, b = Path(f"{o.out}.pdf"), Path(f"{o.out}.png")
    pages[0].save(a, "PDF", resolution=200, save_all=True, append_images=pages[1:])
    pages[0].save(b)
    return {"files": [a, b], "say": [f"{n} bars on {len(pages)} page(s)"]}


# ---- recordings that run apart
@verb("audio", "drift", "F --to REF", "a long recording that slowly runs away from another of the same event is laid in step from start to end (up to a thousandth fast or slow)", {"--to": {"required": True, "dest": "ref"}})
def drift(o):
    f, sa, sb = o.files[0], facts(o.files[0])[2], facts(o.ref)[2]
    span = min(sa, sb)
    if span < 12:
        raise EngineError("12 seconds of both at least")
    n = min(60, max(9, int(span // 30)))
    pts, near_ = [], None
    with temp() as d:
        for q, w in (("a.wav", o.ref), ("b.wav", f)):
            ff("-t", min(span, 120), "-i", w, "-vn", "-ac", 1, "-ar", 48000, d / q)
        near_, sure = later(d / "b.wav", d / "a.wav")
        if sure < 0.3:
            raise EngineError("the two sounds are not of the same event")
        part, tried = min(8.0, span / n), 0
        for k in range(n):   # at many places half a second alone: in a longer piece the drift itself blurs the answer
            at_ = (span - part) * k / (n - 1)
            ff("-ss", f"{at_:.4f}", "-t", part, "-i", o.ref, "-vn", "-ac", 1, "-ar", 48000, d / "a.wav")
            x = load(d / "a.wav", 48000, 1)[0][:, 0]
            v = np.cumsum(np.pad(x.astype(float) ** 2, (1, 0)))
            v = (v[24000:] - v[:-24000])[::480]
            i = int(v.argmax()) * 480
            if v.max() < 1e-3:
                continue
            t = at_ + i / 48000
            slope, zero_ = np.polyfit(*np.array(pts).T, 1) if len(pts) > 2 else (1.0, pts[-1][1] - pts[-1][0] if pts else near_)
            go = slope * t + zero_
            room = (0.03 if len(pts) > 2 else 0.08) + (0.001 if len(pts) > 2 else 0.005) * (t - pts[-1][0] if pts else t)   # it cannot have run far since the last place: a song that repeats itself does not fool it
            lo = max(0.0, go - room)
            ff("-ss", f"{lo:.6f}", "-t", 0.5 + 2 * room, "-i", f, "-vn", "-ac", 1, "-ar", 48000, d / "b.wav")
            if not probe(d / "b.wav")["audio"] or facts(d / "b.wav")[2] < 0.5:   # past its end
                continue
            y = load(d / "b.wav", 48000, 1)[0][:, 0]
            tried += 1
            m, fine_ = lag(x[i:i + 24000], y, 48000, int(2 * room * 48000))
            if fine_ > 0.3 and m >= 0:
                pts.append((t + 0.25, lo + m / 48000 + 0.25))
    if len(pts) < 4:
        raise EngineError("too few places where both are heard: is it the same event?")
    p = np.array(pts)
    ok = np.ones(len(p), bool)
    for _ in range(3):   # a piece found wrongly pulls the line: out with it
        rate_, zero = np.polyfit(p[ok, 0], p[ok, 1], 1)
        off = np.abs(p[:, 1] - rate_ * p[:, 0] - zero)
        ok = off <= max(0.001, 3 * float(np.median(off)))
    if ok.sum() < 0.7 * tried or off[ok].max() > 0.002:
        raise EngineError(f"no steady drift found: the places lie up to {off.max() * 1000:.0f} ms off one line. Even tones and beats that repeat give no hold: take a part with speech or noises")
    if not 0.98 < rate_ < 1.02:
        raise EngineError(f"runs {rate_ - 1:+.2%} apart: that is another speed, not a drift")
    sr = facts(f)[0]
    r1 = min(range(sr, sr + 4000), key=lambda q: abs(round(q * rate_) / q - rate_))   # whole numbers only: the pair that comes nearest
    chain = (f"atrim={zero:.6f},asetpts=PTS-STARTPTS," if zero > 0 else f"adelay={round(-zero * sr)}S:all=1," if zero < 0 else "") + f"aresample={r1},asetrate={round(r1 * rate_)},aresample={sr}"
    if probe(f)["video"]:
        raise EngineError("a clip: give its sound alone, or put the sound recorder's file in step with the clip (F = recorder, --to = clip)")
    r = run(o, chain)
    return {**r, "say": [f"it began {zero:+.3f} s off and ran {(rate_ - 1) * 1e6:+.0f} millionths apart ({(rate_ - 1) * sb:+.3f} s at the end), measured at {int(ok.sum())} places", *r["say"]]}


# ---- for clips.py: the same for a film, its picture stays as it is
def onto(o, sound, rate="256k"):
    """The clip with this sound, as long as its picture."""
    c, out = o.files[0], Path(f"{o.out}.mp4")
    if not probe(c)["video"]:
        raise EngineError(f"{Path(c).name} has no picture: the same verb of audio is for sounds")
    ff("-i", c, "-i", sound, "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-af", "apad", "-t", f"{probe(c)['seconds']:.4f}", "-c:a", "aac", "-b:a", rate, "-movflags", "+faststart", out)
    return out


def film_surround(o):
    """CLIP MUSIC [EFFECTS], --lufs -23: 5.1 sound, what the clip says in the centre, the rest around."""
    import argparse
    if len(o.files) < 2:
        raise EngineError("CLIP MUSIC [EFFECTS]")
    lufs = -23.0 if getattr(o, "lufs", None) is None else o.lufs
    with temp() as d:
        a = surround(argparse.Namespace(files=o.files[:3], out=str(d / "six")))["files"][0]
        b = d / "loud.wav"
        ff("-i", a, "-af", "apad", "-t", f"{probe(o.files[0])['seconds']:.4f}", *F32, d / "long.wav")   # only what will be heard counts
        a = d / "long.wav"
        l = levels(a)
        if l["lufs"] < -69:
            raise EngineError("the sound is silent")
        k = min(lufs - l["lufs"], -1.0 - l["peak"])
        ff("-i", a, "-af", f"volume={k:.3f}dB", *F32, b)
        return {"files": [onto(o, b, "448k")], "say": [f"5.1, {l['lufs'] + k:.1f} LUFS" + (f", not {lufs:g}: its peaks stand in the way" if l["lufs"] + k < lufs - 0.3 else "")]}


def film_drift(o):
    """CLIP RECORDING: the long recording of a sound recorder is laid in step with the clip from start to end and becomes its sound."""
    import argparse
    if len(o.files) != 2:
        raise EngineError("CLIP RECORDING")
    with temp() as d:
        r = drift(argparse.Namespace(files=[o.files[1]], ref=o.files[0], out=str(d / "r")))
        return {"files": [onto(o, r["files"][0])], "say": r["say"]}


# ---- command line
if __name__ == "__main__":
    print(__doc__)
    sys.exit(2)
