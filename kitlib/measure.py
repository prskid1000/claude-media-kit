"""measure: numbers out of made files, for the operations list (ops.py) and the tests. No model, no graphics card.
Usage: python -X utf8 measure.py <file>     size, length, sound, colours in one line each
In code: from measure import *; near(seconds(f), 3, 0.05); same(a, b, box) = largest difference; tone(f, 440) = dB of that tone.
Files: writes nothing.
Exit codes: 0 ok, 2 usage.
Sections: L62-144 pictures and frames · L145-199 pictures · L200-270 sound · L271-415 clips"""
import contextlib, json, subprocess, sys, re   # noqa: F401  re: the measures in operations/*.json use it
from functools import lru_cache
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
RATE = 48000


def key(f):
    s = Path(f).stat()
    return str(f), s.st_mtime_ns, s.st_size


def near(a, b, by):
    return abs(a - b) <= by


# ---- any file
def heard(*cmd, piece=1):
    """What FFmpeg writes. On a full PC it now and then loses a part of its answer, also from the middle: then once more, twice at most. What stays broken after three runs is the file's fault and is judged as it is."""
    def whole(r):
        with contextlib.suppress(ValueError):
            return r.returncode == 0 and r.stdout and len(r.stdout) % piece == 0 and (cmd[0] != "ffprobe" or json.loads(r.stdout) is not None)
    for _ in range(3):
        if whole(r := subprocess.run(cmd, capture_output=True)):
            break
    return r.stdout


@lru_cache(64)
def _probe(k):
    return json.loads(heard("ffprobe", "-v", "error", "-show_streams", "-show_format", "-show_chapters", "-of", "json", k[0]) or b"{}")


def info(f):
    return _probe(key(f))


def stream(f, kind):
    return next((s for s in info(f).get("streams", []) if s["codec_type"] == kind), None)


def seconds(f):
    return float(info(f)["format"]["duration"])


def tags(f):
    """All tags of the file and its streams, names in small letters."""
    d = info(f)
    return {k.lower(): v for x in [*d.get("streams", []), d.get("format", {})] for k, v in (x.get("tags") or {}).items()}


# ---- pictures and frames: height x width x colour, 0 to 255, red first
@lru_cache(16)
def _pic(k):
    from PIL import Image
    with Image.open(k[0]) as im:
        return np.asarray(im.convert("RGBA" if "A" in im.getbands() or "transparency" in im.info else "RGB")).astype(float)


def pic(f):
    return _pic(key(f)) if isinstance(f, (str, Path)) else np.asarray(f, float)


@lru_cache(8)
def _clip(k):
    s = stream(k[0], "video")
    w, h = int(s["width"]), int(s["height"])
    return np.frombuffer(heard("ffmpeg", "-v", "error", "-nostdin", "-i", k[0], "-f", "rawvideo", "-pix_fmt", "rgb24", "-", piece=w * h * 3), np.uint8).reshape(-1, h, w, 3)


def clip(f):
    """Every frame of a short clip: frames x height x width x colour."""
    return _clip(key(f))


def frame(f, at):
    c = clip(f)
    return c[min(len(c) - 1, round(at * fps(f)))].astype(float)


def fps(f):
    a, b = stream(f, "video")["avg_frame_rate"].split("/")
    return int(a) / int(b)


def size(f):
    if (s := stream(f, "video")) and Path(f).suffix.lower() in (".mp4", ".mov", ".mkv", ".webm"):
        return int(s["width"]), int(s["height"])
    p = pic(f)
    return p.shape[1], p.shape[0]


def cut(p, box):
    """box = x, y, width, height in pixels."""
    if not box:
        return p
    x, y, w, h = box
    return p[y:y + h, x:x + w]


def mean(f, box=None):
    """Mean colour (red, green, blue)."""
    return cut(pic(f), box)[..., :3].reshape(-1, 3).mean(0)


def spread(f, box=None):
    return float(cut(pic(f), box)[..., :3].std())


def diff(a, b, box=None):
    """Mean difference of two pictures of one size."""
    return float(np.abs(cut(pic(a), box)[..., :3] - cut(pic(b), box)[..., :3]).mean())


def same(a, b, box=None):
    """Largest difference of two pictures of one size: 0 = equal."""
    return float(np.abs(cut(pic(a), box)[..., :3] - cut(pic(b), box)[..., :3]).max())


def sharp(f, box=None):
    import cv2
    return float(cv2.Laplacian(cut(pic(f), box)[..., :3].mean(-1), cv2.CV_64F).var())


def white(f, box=None):
    """Share of white in a mask, 0 to 1."""
    return float((cut(pic(f), box)[..., :3].mean(-1) > 127).mean())


def iou(a, b):
    x, y = pic(a)[..., :3].mean(-1) > 127, pic(b)[..., :3].mean(-1) > 127
    return float((x & y).sum() / max(1, (x | y).sum()))


# ---- pictures: where two differ, clear parts, likeness
def where(a, b, over=8):
    """x, y, width, height of the box in which two pictures differ by more than `over` steps, or None."""
    d = np.abs(pic(a)[..., :3] - pic(b)[..., :3]).max(-1) > over
    ys, xs = np.nonzero(d.any(1))[0], np.nonzero(d.any(0))[0]
    return (int(xs[0]), int(ys[0]), int(xs[-1] - xs[0] + 1), int(ys[-1] - ys[0] + 1)) if len(ys) else None


def beside(a, b, mask, room=0):
    """Largest difference of two pictures outside a mask file, `room` pixels away from it."""
    import cv2
    on = cv2.dilate((pic(mask)[..., 0] > 2).astype(np.uint8), np.ones((2 * room + 1,) * 2, np.uint8)) > 0
    return float(np.abs(pic(a)[..., :3] - pic(b)[..., :3])[~on].max())


def within(f, mask):
    """Mean colour of the part under a mask file."""
    return pic(f)[..., :3][pic(mask)[..., 0] > 127].mean(0)


def alpha(f, box=None):
    """The clear channel, 0 clear to 255 solid; 255 everywhere when there is none."""
    p = cut(pic(f), box)
    return p[..., 3] if p.shape[-1] == 4 else np.full(p.shape[:2], 255.0)


def psnr(a, b, box=None):
    """Likeness in dB; 99 = equal."""
    m = ((cut(pic(a), box)[..., :3] - cut(pic(b), box)[..., :3]) ** 2).mean()
    return float(min(99, 10 * np.log10(255 ** 2 / max(m, 1e-9))))


def texture(f, box=None):
    """Spread within each colour, their mean: grain and pattern, not the colour itself."""
    return float(cut(pic(f), box)[..., :3].std((0, 1)).mean())


def rim(f, mask, by=5):
    """How much stronger the edges of a picture are along the border of a mask than elsewhere; 1: nothing of its shape is there."""
    import cv2
    a = pic(f)[..., :3].astype(np.float32).mean(-1)
    m = (pic(mask)[..., :3].astype(np.float32).max(-1) > 127).astype(np.uint8)
    m = cv2.resize(m, (a.shape[1], a.shape[0]), interpolation=cv2.INTER_NEAREST)
    k = np.ones((2 * by + 1,) * 2, np.uint8)
    on = cv2.dilate(m, k) - cv2.erode(m, k) > 0
    e = np.hypot(cv2.Sobel(a, cv2.CV_32F, 1, 0), cv2.Sobel(a, cv2.CV_32F, 0, 1))
    return float(e[on].mean() / max(e[~on].mean(), 1e-6))


def lab(f, box=None):
    """L 0 to 100, a, b of every point."""
    import cv2
    return cv2.cvtColor((cut(pic(f), box)[..., :3] / 255).astype(np.float32), cv2.COLOR_RGB2Lab)


# ---- sound: samples x channels, -1 to 1, 48,000 a second
@lru_cache(16)
def _wave(k):
    n = int((stream(k[0], "audio") or {"channels": 1})["channels"])
    r = subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-i", k[0], "-vn", "-ar", str(RATE), "-f", "f32le", "-"], capture_output=True)
    return np.frombuffer(r.stdout, np.float32).reshape(-1, n).astype(float)


def wave(f, a=0.0, b=None):
    x = _wave(key(f))
    return x[int(a * RATE): None if b is None else int(b * RATE)]


def db(x):
    return 20 * np.log10(max(1e-9, float(x)))


def rms(f, a=0.0, b=None, side=None):
    """Loudness as dB of the mean power. side 0 left, 1 right."""
    x = wave(f, a, b)
    return db(np.sqrt((x if side is None else x[:, side]).__pow__(2).mean()))


def peak(f, a=0.0, b=None):
    return db(np.abs(wave(f, a, b)).max())


def lufs(f):
    r = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-i", str(f), "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True, errors="replace").stderr
    return float(r[r.rindex("Integrated loudness"):].split("I:")[1].split()[0])


def tone(f, hz, a=0.0, b=None):
    """dB of one pure tone, 0 = full scale."""
    x = wave(f, a, b).mean(1)
    w = np.hanning(len(x))
    return db(abs((x * w * np.exp(-2j * np.pi * hz * np.arange(len(x)) / RATE)).sum()) * 2 / w.sum())


def band(f, lo, hi, a=0.0, b=None):
    """dB of everything between two pitches."""
    x = wave(f, a, b).mean(1)
    p = np.abs(np.fft.rfft(x)) ** 2
    hz = np.fft.rfftfreq(len(x), 1 / RATE)
    return db(np.sqrt(2 * p[(hz >= lo) & (hz < hi)].sum()) / len(x))


def pitch(f, a=0.0, b=None, lo=50, hi=2000):
    """The strongest tone in hertz."""
    x = wave(f, a, b).mean(1)
    p = np.abs(np.fft.rfft(x * np.hanning(len(x)), 1 << 20))
    hz = np.fft.rfftfreq(1 << 20, 1 / RATE)
    k = (hz >= lo) & (hz <= hi)
    return float(hz[k][p[k].argmax()])


def quiet(f, under=-50.0, least=0.1):
    """[(from, to)] where nothing is heard."""
    x = np.abs(wave(f)).max(1)
    n = RATE // 100
    on = np.append([10 ** (under / 20) > m for m in (x[: len(x) // n * n].reshape(-1, n).max(1) if len(x) >= n else [])], False)
    out, start = [], None
    for i, q in enumerate(on):
        if q and start is None:
            start = i
        elif not q and start is not None:
            out += [(start / 100, i / 100)] if (i - start) / 100 >= least else []
            start = None
    return out


# ---- clips: what moved, what stayed, what was only copied
def packets(f, kind="video"):
    """Sum of the packed stream: equal = copied bit for bit, never encoded again."""
    r = subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-i", str(f), "-map", f"0:{kind[0]}:0", "-c", "copy", "-f", "streamhash", "-"], capture_output=True, text=True).stdout
    return r.strip().split("=")[-1]


def streams(f, kind):
    return [s for s in info(f).get("streams", []) if s["codec_type"] == kind]


def middle(f, colour, by=60):
    """(x, y, points) of what has this colour: where a thing stands, in pixels."""
    ys, xs = np.nonzero(np.abs(pic(f)[..., :3] - np.array(colour, float)).max(-1) < by)
    return (float(xs.mean()), float(ys.mean()), len(xs)) if len(xs) else (-1.0, -1.0, 0)


def jumps(f):
    """Mean difference of each picture to the one before it."""
    c = clip(f)[:, ::4, ::4].astype(np.int16)
    return [float(np.abs(b - a).mean()) for a, b in zip(c, c[1:])]


def repeats(f, by=0.35):
    """How many pictures only repeat the one before."""
    return sum(j < by for j in jumps(f))


def cuts(f, over=12):
    """The seconds of hard cuts: one picture that differs far more than those beside it."""
    j = [0.0, *jumps(f), 0.0]
    return [k / fps(f) for k in range(1, len(j) - 1) if j[k] > over and j[k] > 2.5 * max(j[k - 1], j[k + 1])]


def like(a, b, shift=0.0, box=None):
    """Lowest likeness in dB over 6 pictures of two clips; shift: b is that much later in its own time."""
    n = min(seconds(a), seconds(b) - shift)
    return min(psnr(frame(a, n * k / 6 + 0.005), frame(b, n * k / 6 + 0.005 + shift), box) for k in range(6))


def onset(f, over=-40.0, a=0.0):
    """The first second after a where something is heard."""
    x = np.flatnonzero(np.abs(wave(f, a)).max(1) > 10 ** (over / 20))
    return a + x[0] / RATE if len(x) else -1.0


def colourful(f, box=None):
    """Mean distance between the strongest and weakest colour: 0 = grey."""
    p = cut(pic(f), box)[..., :3]
    return float((p.max(-1) - p.min(-1)).mean())


def rest(a, b, at=0.0, start=0.0, end=None, gain=0.0):
    """dB of what is left of a when b (louder by gain dB) is taken away; b begins at second `at` of a; start and end count in b. -180 = the same sound."""
    x, y = wave(a)[max(0, round((at + start) * RATE)):], wave(b)[round(start * RATE):None if end is None else round(end * RATE)]
    n = min(len(x), len(y))
    return db(np.sqrt(((x[:n] - y[:n] * 10 ** (gain / 20)) ** 2).mean())) if n else 0.0


def tilt(a, b, hz, ref=1000):
    """How many dB a third of an octave around hz fell or rose from b to a, against the one around ref."""
    d = lambda h: band(a, h * 0.89, h * 1.12) - band(b, h * 0.89, h * 1.12)
    return d(hz) - (d(ref) if ref else 0)


def comb(a, b, start, end=None):
    """In ms how late the copy lies that was mixed into a (chorus, flanger), measured against its source b; 0 when there is none."""
    x, y = (wave(f, start, end if end is not None else start + 0.1)[:, 0] for f in (b, a))
    n, k = min(len(x), len(y)), np.ones(5) / 5
    X, Y = (np.convolve(np.abs(np.fft.rfft(v[:n] * np.hanning(n))) ** 2, k, "same") for v in (x, y))
    q = np.abs(np.fft.irfft(np.log((Y + X.mean() * 1e-3 + 1e-20) / (X + X.mean() * 1e-3 + 1e-20))))
    i = 20 + int(q[20:480].argmax())
    return i * 1000 / int(stream(a, "audio")["sample_rate"]) if q[i] > 0.05 else 0.0


def track(f, n, hz, a=0.0, b=None):
    """tone() of the n-th sound track of a file, 0 = the first."""
    r = subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-i", str(f), "-map", f"0:a:{n}", "-ac", "1", "-ar", str(RATE), "-f", "f32le", "-"], capture_output=True)
    x = np.frombuffer(r.stdout, np.float32)[int(a * RATE):None if b is None else int(b * RATE)].astype(float)
    w = np.hanning(len(x))
    return db(abs((x * w * np.exp(-2j * np.pi * hz * np.arange(len(x)) / RATE)).sum()) * 2 / w.sum()) if len(x) else -180.0


def outline(a, b):
    """How alike the outlines of two pictures are, 1 = the same, near 0 = nothing in common; colours and size do not matter."""
    from PIL import Image
    def edges(p):
        g = np.asarray(Image.fromarray(np.asarray(pic(p)[..., :3], "uint8")).convert("L").resize((80, 45)), float)
        return np.hypot(np.diff(g, axis=0)[:, :-1], np.diff(g, axis=1)[:-1]).ravel()
    x, y = edges(a), edges(b)
    return float(np.corrcoef(x, y)[0, 1]) if x.std() > 0 and y.std() > 0 else 0.0


def apart(a, b):
    """Mean difference of two pictures of any size, seen from afar: 0 = the same, over 12 = another look."""
    from PIL import Image
    x, y = (np.asarray(Image.fromarray(np.asarray(pic(p)[..., :3], "uint8")).resize((80, 45)), float) for p in (a, b))
    return float(np.abs(x - y).mean())


def late(f, ref, start, end, most=1.0):
    """How many seconds later than in ref the sound between two seconds of ref comes in f; -most to most."""
    a = max(0.0, start - most)
    x, y = wave(ref, start, end).mean(1), wave(f, a, end + most).mean(1)
    n = 1 << (len(x) + len(y)).bit_length()
    c = np.fft.irfft(np.fft.rfft(y, n) * np.conj(np.fft.rfft(x, n)), n)[:max(1, len(y) - len(x))]
    return int(c.argmax()) / RATE + a - start


def likeness(text):
    """The middle likeness of each person in what look.py same printed, in its order."""
    return [float(x.split("likeness ")[1].split()[0]) for x in text.splitlines() if " faces, likeness " in x]


def left(whole, parts, start=0.0, end=None):
    """How many dB under the whole lies what remains of it when the sum of these tracks, all at one gain, is taken away."""
    x, *ys = (wave(f, start, end).mean(1) for f in (whole, *parts))
    n = min(map(len, (x, *ys)))
    x, y = x[:n], sum(y[:n] for y in ys)
    g = (x @ y) / max(y @ y, 1e-12)
    return db(np.sqrt(((x - g * y) ** 2).mean())) - db(np.sqrt((x ** 2).mean()))


def blow(f, at, early=0.03):
    """dB by which the sound jumps up at this second: over 6 = something begins there."""
    return rms(f, at - 0.002, at + 0.02) - rms(f, max(0, at - early), max(0.001, at - 0.006))


# ---- command line
def main(a):
    if len(a) != 1 or not Path(a[0]).is_file():
        print(__doc__)
        return 2
    f = a[0]
    if stream(f, "video"):
        print("size {}x{}".format(*size(f)))
    if stream(f, "audio"):
        print(f"{seconds(f):.3f} s, {lufs(f):.1f} LUFS, peak {peak(f):.1f} dB, strongest tone {pitch(f):.0f} Hz")
    elif Path(f).suffix.lower() in (".png", ".jpg", ".jpeg", ".webp"):
        print("mean colour {:.0f} {:.0f} {:.0f}, spread {:.0f}, sharpness {:.0f}".format(*mean(f), spread(f), sharp(f)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
