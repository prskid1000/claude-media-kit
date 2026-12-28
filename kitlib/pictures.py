"""pictures: more verbs for pictures: words, cut-outs, grading, masks, repair, lines, flats, tones, formats, checks.
Usage: python -X utf8 media.py <kind> <verb> <file...> [--out <path without suffix>] [options]     the door is media.py; media.py <kind> prints every verb
Points are "x,y" in pixels from the top left, boxes "x,y,w,h", several points stand in one pair of quotes. A value that begins with a minus: --at=-20,10
Phone photos are turned upright, colour profiles become sRGB, 16 bit stays 16 bit, clear parts stay clear.
Files: writes <out>.<suffix>, nothing else. No model, no graphics card, unless the line says so.
Exit codes: those of media.py.
Sections: L33-275 basics · L276-526 layers · L527-968 words · L969-1247 shape · L1248-1664 grade · L1665-1818 detail · L1819-2034 light · L2035-2138 repair ·
L2139-2332 masks · L2333-2633 lines · L2634-2804 tones · L2805-3064 sheets · L3065-3440 formats · L3441-3707 checks · L3708-3847 windows · L3848-4108 shape and
depth · L4109-4317 with the models · L4318-4538 eyes · L4539-4770 parts"""
import contextlib, io, json, math, re, shutil, struct, subprocess, sys, tempfile, zipfile, zlib
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from media import EngineError, ff, patient   # noqa: E402

VERBS = {}
MASK = {"--mask": {}, "--soft": {"type": float, "default": 0.0}}
MASKED = " [--mask M [--soft N]]"
NUM, WHOLE, YES = (lambda d=None: {"type": float, "default": d}), (lambda d=None: {"type": int, "default": d}), {"action": "store_true"}
PICS = (".png", ".jpg", ".jpeg", ".webp", ".avif", ".tif", ".tiff", ".bmp", ".gif", ".jp2", ".heic", ".heif")


def verb(name, use, what, more=None):
    """Puts a function into the list of verbs."""
    def put(f):
        VERBS[("image", name)] = (f, use, what, more or {})
        return f
    return put


# ---- basics: open, save, numbers, colours
class Pic:
    """a: height x width x 3, 0 to 1; alpha: height x width or None; deep: the file had 16 bit."""
    def __init__(self, a, alpha=None, deep=False):
        self.a, self.alpha, self.deep = a, alpha, deep
        self.h, self.w = a.shape[:2]


def cv():
    import cv2
    return cv2


def srgb():
    from PIL import ImageCms
    return ImageCms.ImageCmsProfile(ImageCms.createProfile("sRGB"))


def in_srgb(im):
    """Phone photos often come in Display P3: read as sRGB they look flat."""
    from PIL import ImageCms
    icc = im.info.get("icc_profile")
    if icc and im.mode in ("RGB", "CMYK", "L"):
        with contextlib.suppress(ImageCms.PyCMSError, OSError):
            p = ImageCms.ImageCmsProfile(io.BytesIO(icc))
            if "srgb" not in ImageCms.getProfileDescription(p).lower() or im.mode == "CMYK":
                return ImageCms.profileToProfile(im, p, srgb(), outputMode="RGB")
    return im.convert("RGB")


TURNED = {2: lambda a: a[:, ::-1], 3: lambda a: a[::-1, ::-1], 4: lambda a: a[::-1], 5: lambda a: a.swapaxes(0, 1), 6: lambda a: np.rot90(a, -1), 7: lambda a: np.rot90(a, 2).swapaxes(0, 1), 8: lambda a: np.rot90(a)}


def opened(f):
    """A Pillow picture; what Pillow cannot read (HEIC, JPEG XL) goes through FFmpeg."""
    from PIL import Image
    if Path(f).suffix.lower() in CAMERA and Path(f).is_file():   # first: Pillow and FFmpeg give a small preview or one tile of these
        return from_camera(f)
    try:
        im = Image.open(f)
        im.load()
        return im
    except Image.DecompressionBombError:
        raise EngineError(f"{Path(f).name} has more than 179 megapixels, too many for the memory of this verb: make it smaller first, ffmpeg -i IN -vf scale=12000:-1 OUT.png") from None
    except (OSError, SyntaxError, ValueError):
        r = subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-i", str(f), "-frames:v", "1", "-f", "image2pipe", "-c:v", "png", "-"], capture_output=True)
        if r.returncode or not r.stdout:
            raise EngineError(f"{Path(f).name} is no picture that can be read here") from None
        return Image.open(io.BytesIO(r.stdout))


def take(f):
    """The picture as numbers, upright, in sRGB."""
    im = opened(f)
    way, deep = im.getexif().get(274, 1), im.mode.startswith("I;16") or im.mode == "I"
    if not deep and im.format == "PNG":
        with open(f, "rb") as x:
            deep = x.read(25)[24:25] == b"\x10"
    elif im.format == "TIFF":
        deep = max(im.tag_v2.get(258, (8,))) == 16
    if deep:
        b = cv().imdecode(np.fromfile(f, np.uint8), cv().IMREAD_UNCHANGED)
        deep = b is not None and b.dtype == np.uint16
    if deep:
        b = b.astype(np.float32) / 65535
        b = np.repeat(b[..., None], 3, 2) if b.ndim == 2 else b[..., [2, 1, 0, *range(3, b.shape[2])]]
        alpha = b[..., 3] if b.shape[2] == 4 else None
        a = b[..., :3]
    else:
        clear = "A" in im.getbands() or "a" in im.getbands() or "transparency" in im.info
        alpha = np.asarray(im.convert("RGBA").getchannel("A"), np.float32) / 255 if clear else None
        if clear or im.mode not in ("RGB", "CMYK", "L"):
            icc = im.info.get("icc_profile")
            im = im.convert("RGBA").convert("RGB") if clear else im.convert("RGB")
            if icc:
                im.info["icc_profile"] = icc
        a = np.asarray(in_srgb(im), np.float32) / 255
    if way in TURNED:
        a, alpha = TURNED[way](a), None if alpha is None else TURNED[way](alpha)
    return Pic(np.ascontiguousarray(a), None if alpha is None else np.ascontiguousarray(alpha), bool(deep))


def eight(a):
    return np.clip(np.rint(np.asarray(a) * 255), 0, 255).astype(np.uint8)


def image(a, alpha=None):
    from PIL import Image
    im = Image.fromarray(eight(a))
    if alpha is not None:
        im.putalpha(Image.fromarray(eight(alpha)))
    return im


def give(o, a, alpha=None, deep=False, tail=""):
    """Writes <out><tail>.png and returns its path."""
    out = Path(f"{o.out}{tail}.png")
    if deep:
        b = a if a.ndim == 2 else np.dstack([a[..., ::-1]] + ([alpha] if alpha is not None else []))
        ok, z = cv().imencode(".png", np.clip(np.rint(b.astype(np.float64) * 65535), 0, 65535).astype(np.uint16))
        out.write_bytes(z.tobytes())
    else:
        image(a, alpha).save(out)
    return out


def beside_nothing(a, alpha=None):
    """A picture for a model, as a file in a folder of its own: beside --out it could lie on the source. The caller takes the folder away."""
    f = Path(tempfile.mkdtemp(prefix="kit-")) / "in.png"
    image(a if alpha is None else a * alpha[..., None] + 1 - alpha[..., None]).save(f)
    return f


def one(o, n=1):
    if len(o.files) != n:
        raise EngineError(f"image {o.verb} takes {n} picture{'s' if n > 1 else ''}, not {len(o.files)}")
    return take(o.files[0]) if n == 1 else [take(f) for f in o.files]


def hexa(c, what="a colour"):
    """#rrggbb as three numbers from 0 to 1."""
    if not re.fullmatch(r"#[0-9a-fA-F]{6}", (c or "").strip()):
        raise EngineError(f"{what} is written like #ffcc00, not {c}")
    c = c.strip()
    return np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255


def hexed(c):
    return "#" + "".join(f"{v:02x}" for v in eight(c))


def colours(t):
    return [hexa(x) for x in re.split(r"[,\s]+", (t or "").strip()) if x]


def numbers(t, n=None, what="the value"):
    try:
        v = [float(x) for x in re.split(r"[,\sx]+", str(t).strip()) if x]
    except ValueError:
        v = []
    if not v or n and len(v) != n:
        raise EngineError(f"{what}: {f'{n} numbers' if n else 'numbers'} like {','.join(['10', '20', '300', '200'][:n or 2])}, not {t}")
    return v


def points(t, n=None, what="the points"):
    v = numbers(t, None, what)
    if len(v) % 2 or n and len(v) != 2 * n:
        raise EngineError(f"{what}: {n or 'some'} points like \"10,20 300,40\", not {t}")
    return np.array(v, np.float32).reshape(-1, 2)


def sized(t):
    if not re.fullmatch(r"[1-9]\d{0,4}x[1-9]\d{0,4}", t or ""):
        raise EngineError(f"--size is written 1080x1920, not {t}")
    return [int(x) for x in t.split("x")]


def boxed(t, w, h, what="--box"):
    """A box inside the picture as x, y, w, h in whole pixels."""
    x, y, bw, bh = (round(v) for v in numbers(t, 4, what))
    x2, y2 = min(x + bw, w), min(y + bh, h)
    x, y = max(x, 0), max(y, 0)
    if x2 <= x or y2 <= y:
        raise EngineError(f"{what} {t} lies outside the {w}x{h} picture")
    return x, y, x2 - x, y2 - y


def soft(m, r):
    return cv().GaussianBlur(m, (0, 0), r) if r > 0 else m


def disc(r):
    r = max(0, round(r))
    y, x = np.mgrid[-r:r + 1, -r:r + 1]
    return (x * x + y * y <= (r + 0.4) ** 2).astype(np.uint8)


def light(a):
    """Brightness as the eye weighs it, 0 to 1."""
    return a @ np.array([0.2126, 0.7152, 0.0722], np.float32)


def linear(a):
    return np.where(a <= 0.04045, a / 12.92, ((np.maximum(a, 0) + 0.055) / 1.055) ** 2.4).astype(np.float32)


def coded(a):
    a = np.maximum(a, 0)
    return np.where(a <= 0.0031308, a * 12.92, 1.055 * a ** (1 / 2.4) - 0.055).astype(np.float32)


def lab(a):
    return cv().cvtColor(np.asarray(a, np.float32), cv().COLOR_RGB2Lab)


def unlab(a):
    return cv().cvtColor(np.asarray(a, np.float32), cv().COLOR_Lab2RGB)


def mask_of(f, p, blur=0.0):
    """A mask file as numbers 0 to 1, in the picture's size."""
    if not Path(f).is_file():
        raise EngineError(f"no such mask: {f}")
    m = take(f)
    if (m.w, m.h) != (p.w, p.h):
        raise EngineError(f"the mask is {m.w}x{m.h}, the picture {p.w}x{p.h}")
    return np.clip(soft(light(m.a), blur), 0, 1)


def masked(o, p, new):
    """The change only where the mask is white; where it is black the source's own numbers stay."""
    if not getattr(o, "mask", None):
        return new
    m = mask_of(o.mask, p, o.soft)
    if not m.any():
        raise EngineError("the mask is empty")
    return p.a + (new - p.a) * m[..., None]


def changed(o, p, new, *say, tail=""):
    return {"files": [give(o, masked(o, p, new), p.alpha, p.deep, tail)], "say": list(say)}


def scaled(a, w, h):
    """Smaller by area, larger by Lanczos."""
    c = cv()
    w, h = max(1, round(w)), max(1, round(h))
    if (w, h) == (a.shape[1], a.shape[0]):
        return a
    if w < a.shape[1] and h < a.shape[0]:
        return c.resize(a, (w, h), interpolation=c.INTER_AREA)
    return np.clip(c.resize(a, (w, h), interpolation=c.INTER_LANCZOS4), 0, 1)


def even_out(g, i, r, eps):
    """Guided filter: smooths i but keeps the edges of g."""
    b = lambda x: cv().blur(x, (2 * r + 1, 2 * r + 1), borderType=cv().BORDER_REFLECT)
    mg, mi = b(g), b(i)
    k = (b(g * i) - mg * mi) / (b(g * g) - mg * mg + eps)
    return b(k) * g + b(mi - k * mg)


# ---- layers: one picture over another
MODES = ("normal", "multiply", "screen", "overlay", "darken", "lighten", "dodge", "burn", "hard-light", "soft-light", "difference", "exclusion", "add", "subtract", "divide", "hue", "saturation", "colour", "luminosity")


def _lum(c):
    return (c @ np.array([0.3, 0.59, 0.11], np.float32))[..., None]


def _set_lum(c, l):
    c = c + (l - _lum(c))
    n, x = c.min(-1, keepdims=True), c.max(-1, keepdims=True)
    c = np.where(n < 0, l + (c - l) * l / np.maximum(l - n, 1e-6), c)
    return np.where(x > 1, l + (c - l) * (1 - l) / np.maximum(x - l, 1e-6), c)


def _set_sat(c, s):
    n, x = c.min(-1, keepdims=True), c.max(-1, keepdims=True)
    return np.where(x > n, (c - n) * s / np.maximum(x - n, 1e-6), 0)


def mixed(b, s, mode):
    """The W3C formulas: b lies below, s above."""
    mode = (mode or "normal").replace("_", "-").replace("color", "colour")
    if mode not in MODES:
        raise EngineError(f"--mode: one of {', '.join(MODES)}")
    sat = lambda c: c.max(-1, keepdims=True) - c.min(-1, keepdims=True)
    hard = lambda b, s: np.where(s <= 0.5, 2 * b * s, 1 - 2 * (1 - b) * (1 - s))
    r = {"normal": lambda: s, "multiply": lambda: b * s, "screen": lambda: b + s - b * s, "overlay": lambda: hard(s, b), "darken": lambda: np.minimum(b, s), "lighten": lambda: np.maximum(b, s),
         "dodge": lambda: np.where(b <= 0, 0, np.where(s >= 1, 1, np.minimum(1, b / np.maximum(1 - s, 1e-6)))), "burn": lambda: np.where(b >= 1, 1, np.where(s <= 0, 0, 1 - np.minimum(1, (1 - b) / np.maximum(s, 1e-6)))),
         "hard-light": lambda: hard(b, s), "soft-light": lambda: np.where(s <= 0.5, b - (1 - 2 * s) * b * (1 - b), b + (2 * s - 1) * (np.where(b <= 0.25, ((16 * b - 12) * b + 4) * b, np.sqrt(b)) - b)),
         "difference": lambda: np.abs(b - s), "exclusion": lambda: b + s - 2 * b * s, "add": lambda: b + s, "subtract": lambda: b - s, "divide": lambda: b / np.maximum(s, 1e-6),
         "hue": lambda: _set_lum(_set_sat(s, sat(b)), _lum(b)), "saturation": lambda: _set_lum(_set_sat(b, sat(s)), _lum(b)), "colour": lambda: _set_lum(s, _lum(b)), "luminosity": lambda: _set_lum(b, _lum(s))}[mode]()
    return np.clip(r, 0, 1).astype(np.float32)


def lay(p, c, m, x, y, mode="normal"):
    """Colours c with cover m onto the picture p, top left corner at x, y; what hangs over the edge is left out."""
    x, y = round(x), round(y)
    h, w = m.shape
    l, t, r, b = max(x, 0), max(y, 0), min(x + w, p.w), min(y + h, p.h)
    if r <= l or b <= t:
        return p
    c, m = (np.broadcast_to(c, (h, w, 3)))[t - y:b - y, l - x:r - x], m[t - y:b - y, l - x:r - x, None]
    a, al = p.a.copy(), None if p.alpha is None else p.alpha.copy()
    below = a[t:b, l:r]
    if al is None:
        a[t:b, l:r] = below + ((mixed(below, c, mode) if mode != "normal" else c) - below) * m
    else:
        q = al[t:b, l:r, None]
        c = c * (1 - q) + mixed(below, c, mode) * q if mode != "normal" else c
        z = m + q * (1 - m)
        a[t:b, l:r] = np.where(z > 0, (c * m + below * q * (1 - m)) / np.maximum(z, 1e-6), below)
        al[t:b, l:r] = z[..., 0]
    return Pic(a, al, p.deep)


def turn(c, m, deg):
    """Turned clockwise about its middle on a canvas that holds all of it; clear colours never bleed in."""
    if not deg % 360:
        return c, m
    k, (h, w) = cv(), m.shape
    M = k.getRotationMatrix2D(((w - 1) / 2, (h - 1) / 2), -deg, 1)
    cw, ch = (math.ceil(abs(M[0, 0]) * a + abs(M[0, 1]) * b - 1e-6) + 2 for a, b in ((w, h), (h, w)))
    M[:, 2] += (cw - w) / 2, (ch - h) / 2
    z = np.clip(k.warpAffine(np.dstack([c * m[..., None], m]), M, (cw, ch), flags=k.INTER_CUBIC), 0, 1)
    return np.clip(z[..., :3] / np.maximum(z[..., 3:], 1e-4), 0, 1), z[..., 3]


def resized(c, m, w, h):
    """The same for size: colours weighed by their cover."""
    z = scaled(np.dstack([c * m[..., None], m]).astype(np.float32), w, h)
    return np.clip(z[..., :3] / np.maximum(z[..., 3:], 1e-4), 0, 1), z[..., 3]


SPOTS = {"top-left": (0, 0), "top": (0.5, 0), "top-right": (1, 0), "left": (0, 0.5), "middle": (0.5, 0.5), "right": (1, 0.5), "low-left": (0, 1), "low": (0.5, 1), "low-right": (1, 1)}


def spot(o, W, H, w, h):
    """The top left corner: --at with --anchor (which point of the thing stands there), or --place with --margin."""
    if o.at:
        x, y = numbers(o.at, 2, "--at")
        ax, ay = SPOTS[o.anchor]
        return round(x - ax * w), round(y - ay * h)
    ax, ay = SPOTS[o.place]
    e = o.margin * min(W, H)
    return round(e + ax * (W - w - 2 * e)), round(e + ay * (H - h - 2 * e))


WHERE = {"--at": {}, "--anchor": {"choices": list(SPOTS), "default": "top-left"}, "--place": {"choices": list(SPOTS), "default": "middle"}, "--margin": NUM(0.03)}


def shaded(m, by, blur, dark):
    """The cover of a shadow: the same shape, moved, soft. Returns it with its own corner."""
    e = math.ceil(3 * blur) + 1
    return soft(np.pad(m, e), blur) * dark, by[0] - e, by[1] - e


@verb("place", "BACK FIGURE [--at x,y | --place middle|low-right|...] [--width N] [--turn deg] [--mix 1] [--mode normal] [--shadow 0.5] [--ground 0.5] [--fit-in]", "a cut-out, logo or picture onto another; --fit-in: colours, light and grain of the place",
      {**WHERE, "--width": WHOLE(), "--height": WHOLE(), "--turn": NUM(0.0), "--mix": NUM(1.0), "--mode": {"default": "normal"}, "--shadow": NUM(0.0), "--shadow-by": {"default": "8,10"}, "--shadow-soft": NUM(8.0), "--ground": NUM(0.0), "--fit-in": YES, "--flip": YES})
def place(o):
    b, f = one(o, 2)
    c, m = f.a, np.ones((f.h, f.w), np.float32) if f.alpha is None else f.alpha
    ys, xs = np.nonzero(m > 0.004)
    if not len(ys):
        raise EngineError("the second picture is clear everywhere")
    c, m = c[ys.min():ys.max() + 1, xs.min():xs.max() + 1], m[ys.min():ys.max() + 1, xs.min():xs.max() + 1]   # the empty room around a figure does not count
    if o.flip:
        c, m = c[:, ::-1], m[:, ::-1]
    if o.width or o.height:
        c, m = resized(c, m, o.width or m.shape[1] * o.height / m.shape[0], o.height or m.shape[0] * o.width / m.shape[1])
    c, m = turn(c, m, o.turn)
    h, w = m.shape
    x, y = spot(o, b.w, b.h, w, h)
    if x >= b.w or y >= b.h or x + w <= 0 or y + h <= 0:
        raise EngineError(f"the place {x},{y} lies outside the {b.w}x{b.h} picture")
    say = [f"figure {w}x{h} at {x},{y}"]
    if o.fit_in:
        c, m, how = settled(b, c, m, x, y)
        say.append(how)
    m, p = m * min(max(o.mix, 0), 1), b
    dark = np.zeros(3, np.float32)
    if o.ground:   # where the feet or the bottom touch: flat, dark near the figure
        low = m[int(h * 0.88):]
        s = np.pad(scaled(low, w, max(2, h * 0.05)), ((round(h * 0.04),) * 2, (round(w * 0.12),) * 2))
        s = np.clip(cv().GaussianBlur(s, (0, 0), sigmaX=max(1, w * 0.035), sigmaY=max(1, h * 0.012)), 0, 1) * o.ground
        p = lay(p, dark, s, x - round(w * 0.12), y + h - s.shape[0] * 0.55)
    if o.shadow:
        s, dx, dy = shaded(m, numbers(o.shadow_by, 2, "--shadow-by"), o.shadow_soft, o.shadow)
        p = lay(p, dark, s, x + dx, y + dy)
    p = lay(p, c, m, x, y, o.mode)
    return {"files": [give(o, p.a, p.alpha, p.deep)], "say": say}


def settled(b, c, m, x, y):
    """The figure takes on the light of its place: brightness and colour part of the way, the background's light on its edge, its grain."""
    h, w = m.shape
    e = round(max(w, h) * 0.25)
    l, t, r, d = max(0, x - e), max(0, y - e), min(b.w, x + w + e), min(b.h, y + h + e)
    around, L = lab(b.a[t:d, l:r]), lab(c)
    on = m > 0.5
    mb, sb, mf, sf = around.reshape(-1, 3).mean(0), around.reshape(-1, 3).std(0), L[on].mean(0), L[on].std(0)
    step = np.clip((mb - mf) * (0.35, 0.45, 0.45), (-14, -10, -10), (14, 10, 10))   # part of the way: a red coat stays red
    k = np.array([np.clip((sb[0] + 8) / (sf[0] + 8), 0.85, 1.15), 1, 1])
    c = np.clip(unlab((L - mf) * k + mf + step), 0, 1)
    wide = max(1.0, min(w, h) * 0.012)
    glow = soft(np.pad(b.a, ((h, h), (w, w), (0, 0)), "edge")[y + h:y + 2 * h, x + w:x + 2 * w] if -h < y < b.h and -w < x < b.w else np.zeros_like(c), wide * 3)
    if glow.shape == c.shape:
        rim = np.clip(1 - soft(m, wide), 0, 1) * 0.5 * m
        c = c + (glow - c) * rim[..., None]
    noise = lambda a: float(np.median(np.abs(a - cv().medianBlur(a, 3)))) * 1.48
    n = math.sqrt(max(0, noise(light(b.a)) ** 2 - noise(light(c)) ** 2))
    if n > 0.002:
        c = c + np.random.default_rng(1).normal(0, n, m.shape)[..., None]
    return np.clip(c, 0, 1).astype(np.float32), m, f"brightness {step[0]:+.0f}, red-green {step[1]:+.0f}, yellow-blue {step[2]:+.0f} (Lab), grain {n * 255:.1f}"


@verb("blend", "A B [--mix 0.5] [--mode normal|multiply|screen|overlay|darken|dodge|colour|luminosity|...]", "lays B over A by one of 19 mixing modes", {"--mix": NUM(0.5), "--mode": {"default": "normal"}})
def blend(o):
    a, b = one(o, 2)
    c, m = b.a, b.alpha if b.alpha is not None else np.ones((b.h, b.w), np.float32)
    if (a.w, a.h) != (b.w, b.h):   # fills the first one, cut from the middle
        k = max(a.w / b.w, a.h / b.h)
        c, m = resized(c, m, max(a.w, b.w * k), max(a.h, b.h * k))
        y, x = (c.shape[0] - a.h) // 2, (c.shape[1] - a.w) // 2
        c, m = c[y:y + a.h, x:x + a.w], m[y:y + a.h, x:x + a.w]
    p = lay(a, c, m * min(max(o.mix, 0), 1), 0, 0, o.mode)
    return {"files": [give(o, p.a, p.alpha, p.deep)]}


@verb("layers", "[LIST.json] [--size WxH] [--layer \"file=F at=x,y width=N turn=d mix=1 mode=multiply mask=M shadow=0.5 text=... name=...\"] ... [--ora]", "many layers into one picture, from the bottom up; writes the list too; --ora: layers for Krita and GIMP",
      {"--size": {}, "--layer": {"action": "append"}, "--ora": YES, "--color": {}})
def layers(o):
    base = Path(o.files[0]).parent if o.files else Path()
    d = json.loads(Path(o.files[0]).read_text("utf-8")) if o.files else {"layers": []}
    d = {"layers": d} if isinstance(d, list) else d
    if not isinstance(d, dict) or not isinstance(d.get("layers"), list) or not all(isinstance(l, dict) for l in d["layers"]):
        raise EngineError('the list is {"size": "1080x1920", "layers": [{"file": ...}, ...]}')
    d["layers"] += [dict((k, v.strip()) for k, v in re.findall(r"(\w+)=(.*?)(?=\s+\w+=|$)", t, re.S)) for t in o.layer or []]
    d["size"] = o.size or d.get("size")
    known = {"file", "text", "at", "width", "height", "turn", "mix", "mode", "mask", "shadow", "name", "size", "color", "hidden", "font"}
    if not d["layers"] or any(set(l) - known or not (l.get("file") or l.get("text")) for l in d["layers"]):
        raise EngineError(f"every layer needs file= or text=, and may have {', '.join(sorted(known - {'file', 'text'}))}")
    path = lambda f: f if Path(f).is_absolute() else str(base / f)
    if gone := [l[k] for l in d["layers"] for k in ("file", "mask") if l.get(k) and not Path(path(l[k])).is_file()]:
        raise EngineError(f"no such file: {gone[0]}")
    if not d["size"]:
        first = take(path(d["layers"][0]["file"])) if d["layers"][0].get("file") else None
        if not first:
            raise EngineError("--size 1080x1920 is needed when the lowest layer is text")
        d["size"] = f"{first.w}x{first.h}"
    W, H = sized(d["size"])
    p, sheets = Pic(np.zeros((H, W, 3), np.float32), np.zeros((H, W), np.float32)), []
    if o.color or d.get("color"):
        p = lay(p, hexa(o.color or d["color"]), np.ones((H, W), np.float32), 0, 0)
    for n, l in enumerate(d["layers"], 1):
        if str(l.get("hidden", "")).lower() in ("true", "1", "yes"):
            continue
        if l.get("file"):
            q = take(path(l["file"]))
            c, m = q.a, np.ones((q.h, q.w), np.float32) if q.alpha is None else q.alpha
            if l.get("mask"):
                m = m * mask_of(path(l["mask"]), q)
        else:
            c, m = lettered(l["text"].replace("\\n", "\n"), size=float(l.get("size", 48)), font=l.get("font"), color=l.get("color", "#ffffff"))
        if l.get("width") or l.get("height"):
            w, h = float(l.get("width") or 0), float(l.get("height") or 0)
            c, m = resized(c, m, w or m.shape[1] * h / m.shape[0], h or m.shape[0] * w / m.shape[1])
        c, m = turn(c, m, float(l.get("turn", 0)))
        x, y = numbers(l.get("at", "0,0"), 2, "at")
        m = m * float(l.get("mix", 1))
        if l.get("shadow"):
            s, dx, dy = shaded(m, (6, 8), 6, float(l["shadow"]))
            p = lay(p, np.zeros(3, np.float32), s, x + dx, y + dy)
        p = lay(p, c, m, x, y, l.get("mode", "normal"))
        sheets.append((l.get("name") or Path(l.get("file") or "text").stem, l.get("mode", "normal"), lay(Pic(np.zeros((H, W, 3), np.float32), np.zeros((H, W), np.float32)), c, m, x, y)))
    whole = p.alpha.min() > 0.999
    files = [give(o, p.a, None if whole else p.alpha)]
    for l in d["layers"]:
        for k in ("file", "mask"):
            if l.get(k):
                l[k] = Path(path(l[k])).resolve().as_posix()
    j = Path(f"{o.out}.json")
    j.write_text(json.dumps(d, ensure_ascii=False, indent=1), "utf-8")
    files.append(j)
    if o.ora:
        files.append(ora(Path(f"{o.out}.ora"), W, H, sheets, image(p.a, p.alpha)))
    return {"files": files, "say": [f"{len(sheets)} layers, {W}x{H}; change {j.name} and give it to image layers again"]}


def ora(out, W, H, sheets, whole):
    """OpenRaster: a zip with one PNG for each layer; Krita and GIMP open it."""
    from xml.sax.saxutils import quoteattr
    ops = {"normal": "src-over", "colour": "color", "dodge": "color-dodge", "burn": "color-burn", "add": "plus"}
    def png(im):
        b = io.BytesIO()
        im.save(b, "PNG")
        return b.getvalue()
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("mimetype", "image/openraster", zipfile.ZIP_STORED)
        rows = []
        for n, (name, mode, q) in enumerate(sheets):
            z.writestr(f"data/{n}.png", png(image(q.a, q.alpha)))
            op = ops.get(mode, mode)
            rows.insert(0, f'<layer name={quoteattr(name)} src="data/{n}.png" x="0" y="0" opacity="1.0" composite-op="svg:{op}"/>')
        z.writestr("stack.xml", f'<?xml version="1.0" encoding="UTF-8"?><image version="0.0.3" w="{W}" h="{H}"><stack>{"".join(rows)}</stack></image>')
        z.writestr("mergedimage.png", png(whole))
        whole.thumbnail((256, 256))
        z.writestr("Thumbnails/thumbnail.png", png(whole))
    return out


# ---- words: letters drawn by libass, which joins Hindi and Bengali; everything around them in numbers
def letters(rows, size, font=None, bold=False, slant=False):
    """Every row as its own grey picture (0 to 1) with the pen starting at the same point: (pictures, x of the pen)."""
    import words
    more, wish = "", font
    if font and Path(font).suffix.lower() in (".ttf", ".otf", ".ttc"):
        from PIL import ImageFont
        if not Path(font).is_file():
            raise EngineError(f"no such font file: {font}")
        wish = ImageFont.truetype(font).getname()[0]
        more = ":fontsdir='" + str(Path(font).resolve().parent).replace("\\", "/").replace(":", "\\:") + "'"
    face = words.font(" ".join(rows), wish)
    if not re.fullmatch(r"[\w .\-]+", face):
        raise EngineError(f"no font has the name {face}")
    rows = [words.clean(r) or " " for r in rows]
    size = max(size, 4)
    W, H, pen = int(max(len(r) for r in rows) * size * 1.2 + 3 * size) // 2 * 2, int(2.6 * size) // 2 * 2 + 2, round(size)
    clock = lambda t: f"{t // 3600}:{t // 60 % 60:02d}:{t % 60:02d}.00"
    with tempfile.TemporaryDirectory(prefix="letters-", ignore_cleanup_errors=True) as t:
        s = Path(t) / "w.ass"
        s.write_text(f"[Script Info]\nScriptType: v4.00+\nWrapStyle: 2\nScaledBorderAndShadow: yes\nPlayResX: {W}\nPlayResY: {H}\n\n[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, Italic, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
                     f"Style: w,{face},{size:.2f},&H00FFFFFF,&H00000000,&H00000000,{-int(bold)},{-int(slant)},1,0,0,1,0,0,0,1\n\n[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
                     + "".join(f"Dialogue: 0,{clock(i)},{clock(i + 1)},w,,0,0,0,,{{\\pos({pen},{int(1.8 * size)})}}{r}\n" for i, r in enumerate(rows)), "utf-8")
        r = subprocess.run(["ffmpeg", "-hide_banner", "-nostdin", "-v", "verbose", "-f", "lavfi", "-i", f"color=black:s={W}x{H}:r=1:d={len(rows)},format=yuv444p", "-vf", words.burn(s) + more, "-pix_fmt", "rgb24", "-f", "rawvideo", "-"], capture_output=True)
    said = r.stderr.decode("utf-8", "replace")   # drawn in yuv444p: on RGB libass gives white as 235
    if r.returncode or len(r.stdout) != W * H * 3 * len(rows):
        raise EngineError("the letters could not be drawn: " + said.strip()[-300:])
    if wish and (m := re.search(r"fontselect: \(" + re.escape(face) + r",[^)]*\) -> ([^,\n]+)", said)) and m[1].lower().startswith("arial") and not face.lower().startswith("arial"):
        raise EngineError(f"no font has the name {face}: give one that Windows has, or a .ttf file")
    return np.frombuffer(r.stdout, np.uint8).reshape(len(rows), H, W, 3)[..., 0].astype(np.float32) / 255, pen


def pieces(text):
    """[[(word, blank before it)]] for each paragraph. Japanese and Chinese may break after every sign, never before a full stop."""
    out = []
    for part in text.split("\n"):
        ws = []
        for w in part.split():
            ts = re.findall(r"[\u300c\u300e\uff08(]*(?:[^\u3040-\u30ff\u3400-\u9fff\u3000-\u303f\uff00-\uff60]+|.)[\u3001\u3002\uff01\uff1f\u300d\u300f\uff09\u2026\u30fc\u3063\u3083\u3085\u3087\u30c3\u30e3\u30e5\u30e7]*", w)
            ws += [(t, not i) for i, t in enumerate(ts)]
        out.append(ws)
    return out


def wrapped(parts, wide, room):
    """The words in lines no wider than the room, as even as they can be with that number of lines."""
    def lines(room):
        out = []
        for ws in parts:
            row, x = "", 0.0
            for w, blank in ws:
                n = wide[w] + (wide[" "] if blank and row else 0)
                if row and x + n > room:
                    out.append(row)
                    row, x, n = "", 0.0, wide[w]
                row += (" " if blank and row else "") + w
                x += n
            out.append(row)
        return out
    best = lines(room)
    lo, hi = max((wide[w] for ws in parts for w, _ in ws), default=0), room
    for _ in range(12):
        mid = (lo + hi) / 2
        if len(lines(mid)) > len(best):
            lo = mid
        else:
            hi = mid
    return lines(hi)


def fitted(text, room, size=None, font=None, bold=False, spacing=1.15, least=0):
    """(lines, size): the largest size at which the text fits the room, or the given one."""
    parts = pieces(text)
    ws = sorted({w for p in parts for w, _ in p})
    if not ws:
        raise EngineError("--text is empty")
    pics, pen = letters([*ws, "nn", "n n"], 60, font, bold)
    reach = [(np.nonzero(q.max(0) > 0.02)[0].max(initial=pen) + 2 - pen) / 60 for q in pics]
    wide = dict(zip(ws, reach))
    wide[" "] = reach[-1] - reach[-2]
    def fits(s):
        if max(wide.values()) * s > room[0]:
            return None
        r = wrapped(parts, wide, room[0] / s)
        return r if (len(r) - 1) * spacing * s + s <= room[1] else None
    if size:
        if not (r := fits(size)):
            raise EngineError(f"the text does not fit {room[0]:.0f}x{room[1]:.0f} at size {size:g}: leave --size out, or give it more room")
        return r, size
    lo, hi = 4.0, float(room[1])
    if not fits(lo):
        raise EngineError(f"the text is far too long for {room[0]:.0f}x{room[1]:.0f}")
    for _ in range(14):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if fits(mid) else (lo, mid)
    if lo < least:
        raise EngineError(f"the letters would be {lo:.0f} pixels high, nobody reads that (at least {least:.0f}): a larger box or fewer words")
    return fits(lo), lo


def stacked(rows, size, font=None, bold=False, slant=False, align="center", spacing=1.15):
    """All rows as one cover, cropped to the ink."""
    pics, pen = letters(rows, size, font, bold, slant)
    spans = [(xs.min(), xs.max() + 1) if len(xs := np.nonzero(q.max(0) > 0.004)[0]) else (pen, pen + 1) for q in pics]
    W, pitch = max(b - a for a, b in spans), size * spacing
    out = np.zeros((round(pitch * (len(rows) - 1)) + pics.shape[1], W), np.float32)
    for i, (q, (a, b)) in enumerate(zip(pics, spans)):
        x, y = {"left": 0, "center": (W - b + a) // 2, "right": W - b + a}[align], round(i * pitch)
        out[y:y + q.shape[0], x:x + b - a] = np.maximum(out[y:y + q.shape[0], x:x + b - a], q[:, a:b])
    return inked(out)


def inked(m):
    ys = np.nonzero(m.max(1) > 0.004)[0]
    xs = np.nonzero(m.max(0) > 0.004)[0]
    if not len(ys):
        raise EngineError("no letter could be drawn: does the font have these signs?")
    return m[ys.min():ys.max() + 1, xs.min():xs.max() + 1]


def upright(text, size, font=None, bold=False):
    """Japanese from top to bottom, columns from right to left; long signs and brackets turned, full stops in the upper right."""
    cols = [c for c in text.split("\n") if c.strip()]
    signs = sorted({s for c in cols for s in c if s.strip()})
    pics, pen = letters(signs, size, font, bold)
    n = round(size)
    y = round(1.8 * size) - n
    cell = {s: q[y:y + n, pen:pen + n] for s, q in zip(signs, pics)}
    out = np.zeros((max(map(len, cols)) * n, round(len(cols) * n * 1.4)), np.float32)
    for i, c in enumerate(cols):
        x = out.shape[1] - round((i + 1) * n * 1.4)
        for k, s in enumerate(c):
            if s.strip():
                q = cell[s]
                if s in "\u30fc\u301c\u2026\u2014\u300c\u300d\u300e\u300f\uff08\uff09\u3010\u3011":
                    q = np.rot90(q, -1)
                elif s in "\u3001\u3002":
                    q = np.roll(q, (-round(n * 0.5), round(n * 0.5)), (0, 1))
                out[k * n:(k + 1) * n, x:x + n] = q
    return inked(out)


def along(m, pts, base):
    """The strip m bent so that its row `base` runs along the curve through the points: (cover, x, y)."""
    d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(pts, axis=0).T))])
    s = np.arange(0, d[-1], 0.5)
    x, y = np.interp(s, d, pts[:, 0]), np.interp(s, d, pts[:, 1])
    k = max(3, round(m.shape[0] / 4))
    smooth = lambda v: np.convolve(np.pad(v, k, mode="edge"), np.ones(2 * k + 1) / (2 * k + 1), "valid")
    tx, ty = smooth(np.gradient(x)), smooth(np.gradient(y))
    n = np.hypot(tx, ty)
    tx, ty = tx / n, ty / n
    e = m.shape[0] + 2
    X, Y = math.floor(x.min()) - e, math.floor(y.min()) - e
    W, H = math.ceil(x.max()) + e - X, math.ceil(y.max()) + e - Y
    free = np.ones((H, W), np.uint8)
    iy, ix = np.rint(y - Y).astype(int), np.rint(x - X).astype(int)
    free[iy, ix] = 0
    dist, near = cv().distanceTransformWithLabels(free, cv().DIST_L2, 5, labelType=cv().DIST_LABEL_PIXEL)
    which = np.zeros(near.max() + 1, int)
    which[near[iy, ix]] = np.arange(len(s))
    i = which[near]
    gy, gx = np.mgrid[0:H, 0:W].astype(np.float32)
    px, py = gx + X - x[i], gy + Y - y[i]
    u = s[i] + px * tx[i] + py * ty[i]
    v = -px * ty[i] + py * tx[i] + base
    u[(u < -1) | (u > d[-1] + 1) | (dist > e)] = -9
    return cv().remap(m, u.astype(np.float32), v.astype(np.float32), cv().INTER_LINEAR), X, Y


def swelled(m, k, lean):
    """Letters that grow from the first to the last by the factor k, on one middle line, and lean."""
    h, w = m.shape
    if k != 1:
        a, b = (1.0, k) if k >= 1 else (1 / k, 1.0)
        W, H = round(w * (a + b) / 2), round(h * max(a, b))
        x = np.arange(W, dtype=np.float32)
        z = np.sqrt(a * a + (b * b - a * a) * x / W)   # size at this place: the way along the source is the sum of 1 / size
        src = np.concatenate([[0], np.cumsum(1 / z)[:-1]])
        src *= w / src[-1]
        v = (np.arange(H, dtype=np.float32)[:, None] - H / 2) / z[None] + h / 2
        m = cv().remap(m, np.broadcast_to(src.astype(np.float32), v.shape).copy(), v.astype(np.float32), cv().INTER_LINEAR)
        h, w = m.shape
    if lean:
        t = math.tan(math.radians(lean))
        e = math.ceil(abs(t) * h)
        m = cv().warpAffine(np.pad(m, ((0, 0), (e, e))), np.float32([[1, -t, t * h / 2], [0, 1, 0]]), (w + 2 * e, h))
    return inked(m)


FINE = 3   # letters are built this much larger and then made smaller: clean edges for every effect


def dressed(m, k, color="#ffffff", outline=0.0, outline_color="#000000", rim=0.0, rim_color="#ffffff", glow=0.0, glow_color="#ffffff", depth=0.0, depth_color=None, shadow=0.0, shadow_by=(3, 4), shadow_soft=3.0, fill=None):
    """Colour, edges, glow, depth and shadow around a cover that is k times too large: (colours, cover, room added on each side)."""
    e = math.ceil(max(outline + rim, 0) + max(glow * 3, 0) + depth + (max(map(abs, shadow_by)) + 3 * shadow_soft if shadow else 0)) + 2
    h, w = (math.ceil(v / k) * k for v in m.shape)
    M = np.zeros((h + 2 * e * k, w + 2 * e * k), np.float32)
    M[e * k:e * k + m.shape[0], e * k:e * k + m.shape[1]] = m
    far = cv().distanceTransform((M < 0.5).astype(np.uint8), cv().DIST_L2, 5) if outline or rim else None
    ring = lambda r: np.maximum(np.clip(r * k - far + 0.5, 0, 1), M)
    c, al = np.zeros((*M.shape, 3), np.float32), np.zeros_like(M)
    def over(colour, cover):
        nonlocal c, al
        c, al = colour * cover[..., None] + c * (1 - cover[..., None]), cover + al * (1 - cover)
    whole = ring(outline + rim) if outline + rim > 0 else M
    if shadow:
        s = np.roll(whole, (round(shadow_by[1] * k), round(shadow_by[0] * k)), (0, 1))
        over(np.zeros(3, np.float32), np.clip(soft(s, shadow_soft * k), 0, 1) * min(shadow, 1))
    if glow:
        over(hexa(glow_color), np.clip(soft(whole, glow * k) * 1.6, 0, 1))
    if depth:   # a body behind the letters, down to the right
        body = whole
        for i in range(1, round(depth * k) + 1):
            body = np.maximum(body, cv().warpAffine(whole, np.float32([[1, 0, i * 0.7], [0, 1, i * 0.7]]), M.shape[::-1]))
        over(hexa(depth_color) if depth_color else colours(color)[-1] * 0.4, body)
    if rim:
        over(hexa(rim_color), ring(outline + rim))
    if outline:
        over(hexa(outline_color), ring(outline))
    if fill is not None:
        z = max(w / fill.w, h / fill.h)
        q = scaled(fill.a, max(w, fill.w * z), max(h, fill.h * z))
        y, x = (q.shape[0] - h) // 2, (q.shape[1] - w) // 2
        face = np.zeros((*M.shape, 3), np.float32)
        face[e * k:e * k + h, e * k:e * k + w] = q[y:y + h, x:x + w]
    else:
        cs = colours(color)
        if not cs:
            raise EngineError("--color is written #ffcc00, or two for a gradient: #ffcc00,#ff3300")
        t = np.clip((np.arange(M.shape[0]) - e * k) / max(m.shape[0] - 1, 1), 0, 1)
        face = np.stack([np.interp(t, np.linspace(0, 1, len(cs)), [x[i] for x in cs]) for i in range(3)], -1).astype(np.float32)[:, None] if len(cs) > 1 else cs[0]
    over(face, M)
    z = cv().resize(np.dstack([c, al]), (M.shape[1] // k, M.shape[0] // k), interpolation=cv().INTER_AREA)
    return np.clip(z[..., :3] / np.maximum(z[..., 3:], 1e-4), 0, 1), np.clip(z[..., 3], 0, 1), e


def lettered(text, size, font=None, color="#ffffff", **more):
    """Plain words as colours and cover, for layers and cards."""
    c, m, _ = dressed(stacked(text.split("\n"), size * FINE, font), FINE, color, **more)
    return c, m


DRESS = {"--font": {}, "--bold": YES, "--italic": YES, "--color": {"default": "#ffffff"}, "--fill": {}, "--outline": NUM(0.0), "--outline-color": {"default": "#000000"}, "--rim": NUM(0.0), "--rim-color": {"default": "#ffffff"}, "--glow": NUM(0.0), "--glow-color": {"default": "#ffffff"},
         "--depth": NUM(0.0), "--depth-color": {}, "--shadow": NUM(0.0), "--shadow-by": {"default": "3,4"}, "--shadow-soft": NUM(3.0), "--align": {"choices": ["left", "center", "right"], "default": "center"}, "--spacing": NUM(1.15)}


def dress_of(o):
    if min(o.outline, o.rim, o.glow, o.depth, o.shadow, o.shadow_soft) < 0:
        raise EngineError("--outline, --rim, --glow, --depth and --shadow begin at 0")
    return dict(color=o.color, outline=o.outline, outline_color=o.outline_color, rim=o.rim, rim_color=o.rim_color, glow=o.glow, glow_color=o.glow_color, depth=o.depth, depth_color=o.depth_color, shadow=o.shadow, shadow_by=numbers(o.shadow_by, 2, "--shadow-by"), shadow_soft=o.shadow_soft, fill=take(o.fill) if o.fill else None)


@verb("write", "[F] --text \"...\" [--at x,y | --place low] [--box x,y,w,h] [--corners \"4 points\"] [--along \"points\" | --arc deg] [--size N] [--font F] [--color #fff[,#f00]] [--outline 3] [--shadow 0.6] ...", "words anywhere on a picture, any script; without a picture on clear ground; --style meme",
      {**DRESS, **WHERE, "--text": {}, "--size": NUM(), "--turn": NUM(0.0), "--box": {}, "--corners": {}, "--along": {}, "--arc": NUM(0.0), "--swell": NUM(1.0), "--lean": NUM(0.0), "--vertical": YES, "--mix": NUM(1.0), "--mode": {"default": "normal"}, "--worn": NUM(0.0), "--blur": NUM(0.0), "--style": {"choices": ["meme"]}, "--below": {}})
def write(o):
    if not (o.text or "").strip():
        raise EngineError("--text is missing")
    p = one(o) if o.files else None
    W, H = (p.w, p.h) if p else (1920, 1080)
    text, how = o.text.strip().replace("\\n", "\n"), dress_of(o)
    put = lambda p, c, m, x, y: lay(p, c, soft(m, o.blur) * min(max(o.mix, 0), 1), x, y, o.mode)
    if o.style == "meme":
        if not p:
            raise EngineError("--style meme needs a picture")
        for t, top in ((text, True), (o.below, False)):
            if t:
                rows, s = fitted(t.upper(), (W * 0.94, H * 0.18), None, o.font or "Impact", least=H * 0.025)
                s = min(s, H * 0.12)
                c, m, e = dressed(stacked(rows, s * FINE, o.font or "Impact"), FINE, "#ffffff", outline=max(1.5, s * 0.05))
                p = put(p, c, m, (W - m.shape[1]) // 2, H * 0.02 - e if top else H * 0.98 - m.shape[0] + e)
        return {"files": [give(o, p.a, p.alpha, p.deep)], "say": []}
    if o.corners:
        if not p:
            raise EngineError("--corners needs a picture to lie in")
        q = points(o.corners, 4, "--corners (top left, top right, low right, low left)")
        w, h = ((np.hypot(*(q[a] - q[b])) + np.hypot(*(q[c] - q[d]))) / 2 for a, b, c, d in ((0, 1, 3, 2), (0, 3, 1, 2)))
        e = how["outline"] + how["rim"] + 1
        rows, size = fitted(text, (w * 0.94 - 2 * e, h * 0.94 - 2 * e), o.size, o.font, o.bold, o.spacing)
        c, m, _ = dressed(stacked(rows, size * FINE, o.font, o.bold, o.italic, o.align, o.spacing), FINE, **how)
        k = 2   # laid in at twice the size, so that letters nearer to the eye stay sharp
        sheet = lay(Pic(np.zeros((math.ceil(h) * k, math.ceil(w) * k, 3), np.float32), np.zeros((math.ceil(h) * k, math.ceil(w) * k), np.float32)), *resized(c, m, m.shape[1] * k, m.shape[0] * k), (math.ceil(w) - m.shape[1]) * k / 2, (math.ceil(h) - m.shape[0]) * k / 2)
        c, m = onto(sheet, q, p.w, p.h)
        if o.worn:   # the ground's own light and grain go through the paint
            g = light(p.a)
            c = np.clip(c * (1 + o.worn * (np.clip(g / np.maximum(soft(g, max(8, h / 3)), 0.02), 0.4, 1.8) - 1))[..., None], 0, 1)
        p = put(p, c, m, 0, 0)
        return {"files": [give(o, p.a, p.alpha, p.deep)], "say": [f"size {size:.0f}, {len(rows)} lines"]}
    if o.box:
        x, y, w, h = boxed(o.box, W, H)
        e = how["outline"] + how["rim"]
        rows, size = fitted(text, (w - 2 * e, h - 2 * e), o.size, o.font, o.bold, o.spacing, least=0.025 * H)
    else:
        size = o.size or max(12, H * 0.08)
        rows = text.split("\n")
    m = upright(text, size * FINE, o.font, o.bold) if o.vertical else stacked(rows, size * FINE, o.font, o.bold, o.italic, o.align, o.spacing)
    if o.swell <= 0 or not -60 <= o.lean <= 60 or not -330 <= o.arc <= 330:
        raise EngineError("--swell above 0, --lean -60 to 60, --arc -330 to 330 degrees")
    if o.swell != 1 or o.lean:
        m = swelled(m, o.swell, o.lean)
    shift = None
    if o.arc or o.along:
        if len(rows) > 1:
            raise EngineError("along a curve goes one line at a time")
        full, pen = letters(rows, size * FINE, o.font, o.bold, o.italic)
        ref = letters(["n"], size * FINE, o.font, o.bold, o.italic)[0][0]
        base = np.nonzero(ref.max(1) > 0.5)[0].max()   # an n stands on the line
        xs = np.nonzero(full[0].max(0) > 0.004)[0]
        strip = full[0][:, xs.min():xs.max() + 1]
        n = strip.shape[1]
        if o.arc:
            a = math.radians(abs(o.arc))
            r, t = n / a, np.linspace(-a / 2, a / 2, 400)
            pts = np.stack([r * np.sin(t), -r * np.cos(t) * (1 if o.arc > 0 else -1)], 1)
        else:
            q = points(o.along, None, "--along")
            if len(q) < 2:
                raise EngineError("--along needs two points or more")
            pts = curved(q) * FINE
            long = np.hypot(*np.diff(pts, axis=0).T).sum()
            if n > long:
                raise EngineError(f"the words are {n / FINE:.0f} pixels long, the curve {long / FINE:.0f}: a smaller --size or a longer curve")
            strip = np.pad(strip, ((0, 0), ({"left": 0, "center": round((long - n) / 2), "right": round(long - n)}[o.align], 0)))
        m, X, Y = along(strip, pts, base)
        if o.along:
            shift = X / FINE, Y / FINE
        else:
            m = inked(m)
    c, m, e = dressed(m, FINE, **how)
    if shift:
        x, y = shift[0] - e, shift[1] - e
    else:
        c, m = turn(c, m, o.turn)
        inner = m.shape[1] - 2 * e, m.shape[0] - 2 * e
        if not p:   # as large as the words
            return {"files": [give(o, c, m)], "say": [f"{m.shape[1]}x{m.shape[0]}, clear ground: image place puts it on a picture"]}
        if o.box:
            bx, by, bw, bh = boxed(o.box, W, H)
            x, y = bx + {"left": 0, "center": (bw - inner[0]) / 2, "right": bw - inner[0]}[o.align] - e, by + (bh - inner[1]) / 2 - e
        else:
            x, y = (v - e for v in spot(o, W, H, *inner))
    if not p:
        raise EngineError("--along needs a picture")
    ys, xs = np.nonzero(m > 0.1)
    out = xs.min() + x < -1 or ys.min() + y < -1 or xs.max() + x > W or ys.max() + y > H
    p = put(p, c, m, x, y)
    say = [f"letters {xs.max() - xs.min() + 1}x{ys.max() - ys.min() + 1} at {xs.min() + round(x)},{ys.min() + round(y)}, size {size:.0f}"] + (["PART OF THE WORDS LIES OUTSIDE THE PICTURE"] if out else [])
    return {"files": [give(o, p.a, p.alpha, p.deep)], "say": say}


def curved(q):
    """A soft line through the points (Catmull-Rom)."""
    if len(q) == 2:
        return q.astype(float)
    z, out = np.vstack([2 * q[0] - q[1], q, 2 * q[-1] - q[-2]]).astype(float), []
    for i in range(1, len(z) - 2):
        t = np.linspace(0, 1, 60, endpoint=i == len(z) - 3)[:, None]
        a, b, c, d = z[i - 1:i + 3]
        out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.vstack(out)


@verb("card", "--size WxH [--text \"...\"] [--back #101820[,#2a4858]] [--color #fff] [--text-size N]", "a text card on one colour or a soft gradient", {**DRESS, "--size": {"required": True}, "--text": {}, "--back": {"default": "#14121c"}, "--text-size": NUM()})
def card(o):
    W, H = sized(o.size)
    p = Pic(ramp(W, H, colours(o.back), 90))
    say = []
    if (o.text or "").strip():
        rows, size = fitted(o.text.strip().replace("\\n", "\n"), (W * 0.84, H * 0.7), o.text_size, o.font, o.bold, o.spacing, least=0.025 * H)
        size = o.text_size or min(size, 0.12 * min(W, H))
        rows, size = fitted(o.text.strip().replace("\\n", "\n"), (W * 0.84, H * 0.7), size, o.font, o.bold, o.spacing)
        c, m, _ = dressed(stacked(rows, size * FINE, o.font, o.bold, o.italic, o.align, o.spacing), FINE, **dress_of(o))
        y, x = (H - m.shape[0]) // 2, (W - m.shape[1]) // 2
        k = min(ratio(q, b) for q in colours(o.color) for b in colours(o.back))
        p = lay(p, c, m, x, y)
        say = [f"size {size:.0f}, {len(rows)} lines, contrast {k:.1f}" + (": TOO WEAK, at least 4.5" if k < 4.5 else "")]
    return {"files": [give(o, dithered(p.a))], "say": say}


def ramp(w, h, cs, angle=90.0):
    """A gradient through the colours; angle 90 runs down, 0 to the right."""
    if not cs:
        raise EngineError("a gradient is written #101820,#2a4858")
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    ca, sa = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    t = x * ca + y * sa
    t = (t - t.min()) / max(float(t.max() - t.min()), 1e-6)
    return np.stack([np.interp(t, np.linspace(0, 1, len(cs)), [c[i] for c in cs]) if len(cs) > 1 else np.full((h, w), cs[0][i]) for i in range(3)], -1).astype(np.float32)


def dithered(a):
    """Fine noise of one step before 8 bit, so that a soft sky shows no bands; flat colours stay exact."""
    g = np.random.default_rng(7)
    n = (g.random(a.shape[:2], np.float32) - g.random(a.shape[:2], np.float32))[..., None] / 255
    part = np.abs(a * 255 - np.rint(a * 255)) > 0.02
    return np.clip(a + n * part * 0.99, 0, 1)


def onto(sheet, q, W, H):
    """A sheet with its corners at the four points q of a W x H picture: (colours, cover), edges soft by a pixel."""
    k, h, w = cv(), sheet.h, sheet.w
    if k.contourArea(q) < 4 or not k.isContourConvex(q.reshape(-1, 1, 2)):
        raise EngineError("the four corners: top left, top right, low right, low left, and no side crosses another")
    m = np.ones((h, w), np.float32) if sheet.alpha is None else sheet.alpha
    shrink = max(1.0, math.sqrt(w * h / k.contourArea(q)) / 1.5)   # made smaller first, or thin lines flicker
    c, m = resized(sheet.a, m, w / shrink, h / shrink) if shrink > 1.2 else (sheet.a, m)
    h, w = m.shape
    M = k.getPerspectiveTransform(np.float32([[-0.5, -0.5], [w - 0.5, -0.5], [w - 0.5, h - 0.5], [-0.5, h - 0.5]]), q)
    pre = np.dstack([c * m[..., None], m])
    z = np.clip(k.warpPerspective(np.pad(pre, ((2, 2), (2, 2), (0, 0))), M @ np.float64([[1, 0, -2], [0, 1, -2], [0, 0, 1]]), (W, H), flags=k.INTER_LINEAR), 0, 1)
    if sheet.alpha is None:   # the edge from the exact shape, not from the last row of pixels
        s = np.zeros((H, W), np.uint8)
        k.fillConvexPoly(s, np.rint(q * 16).astype(np.int32), 255, k.LINE_AA, 4)
        colour = np.clip(k.warpPerspective(np.pad(c, ((3, 3), (3, 3), (0, 0)), "edge"), M @ np.float64([[1, 0, -3], [0, 1, -3], [0, 0, 1]]), (W, H), flags=k.INTER_LINEAR), 0, 1)
        return colour, s.astype(np.float32) / 255
    return np.clip(z[..., :3] / np.maximum(z[..., 3:], 1e-4), 0, 1), z[..., 3]


@verb("qr", "--text \"...\" [--size 600] [--color #000000] [--back #ffffff]", "a QR code, read again before it is given out", {"--text": {"required": True}, "--size": WHOLE(600), "--color": {"default": "#000000"}, "--back": {"default": "#ffffff"}})
def qr(o):
    k = cv()
    if not o.text.strip():
        raise EngineError("--text is empty")
    pr = k.QRCodeEncoder_Params()
    pr.correction_level = k.QRCodeEncoder_CORRECT_LEVEL_M
    code = k.QRCodeEncoder.create(pr).encode(o.text)
    code = code[np.ix_(np.nonzero((code < 128).any(1))[0], np.nonzero((code < 128).any(0))[0])] if (code < 128).any() else code
    n = code.shape[0] + 8   # four cells of quiet edge on each side
    if o.size < n * 2:
        raise EngineError(f"--size at least {n * 2} for so many letters")
    m = np.pad((code < 128).astype(np.float32), 4)
    s = o.size // n
    m = np.kron(m, np.ones((s, s), np.float32))
    e = o.size - m.shape[0]
    m = np.pad(m, ((e // 2, e - e // 2),) * 2)[..., None]
    a = hexa(o.back) * (1 - m) + hexa(o.color) * m
    got, *_ = k.QRCodeDetector().detectAndDecode(np.ascontiguousarray(eight(a)[..., ::-1]))
    if got != o.text:
        raise EngineError("the code could not be read again: dark letters on a light ground, and a shorter text")
    return {"files": [give(o, a)], "say": [f"{n - 8} cells, {s} pixels each; read again: right"]}


# ---- shape: size, turn, room, corners, bends
@verb("fit", "F --size WxH [--way cover|bars|blur|mirror] [--center 0.5,0.5] [--color #000000]", "into an exact size: cut to fill, or whole with bars of a colour, a blurred copy or a mirror behind", {"--size": {"required": True}, "--way": {"choices": ["cover", "bars", "blur", "mirror"], "default": "cover"}, "--center": {"default": "0.5,0.5"}, "--color": {"default": "#000000"}})
def fit(o):
    p, (W, H) = one(o), sized(o.size)
    c, m = p.a, np.ones((p.h, p.w), np.float32) if p.alpha is None else p.alpha
    big, small = max(W / p.w, H / p.h), min(W / p.w, H / p.h)
    if o.way == "cover":
        x, y = numbers(o.center, 2, "--center")
        c, m = resized(c, m, max(W, p.w * big), max(H, p.h * big))
        y, x = (round(min(max(v * s - n / 2, 0), s - n)) for v, s, n in ((y, c.shape[0], H), (x, c.shape[1], W)))
        return {"files": [give(o, c[y:y + H, x:x + W], None if p.alpha is None else m[y:y + H, x:x + W], p.deep)]}
    c, m = resized(c, m, p.w * small, p.h * small)
    h, w = m.shape
    y, x = (H - h) // 2, (W - w) // 2
    if o.way == "mirror":
        c, m = (cv().copyMakeBorder(v, y, H - h - y, x, W - w - x, cv().BORDER_REFLECT) for v in (c, m))
        return {"files": [give(o, c, None if p.alpha is None else m, p.deep)]}
    back = np.broadcast_to(hexa(o.color), (H, W, 3)).astype(np.float32)
    if o.way == "blur":
        q = scaled(p.a, max(W, p.w * big), max(H, p.h * big))
        j, i = (q.shape[0] - H) // 2, (q.shape[1] - W) // 2
        back = dithered(soft(q[j:j + H, i:i + W], min(W, H) / 28) * 0.8)
    q = lay(Pic(back), c, m, x, y)
    return {"files": [give(o, q.a, None, p.deep)], "say": [f"picture {w}x{h} at {x},{y}"]}


def lean_of(p):
    """Degrees by which text lines or edges lean, clockwise: the turn at which the rows are most uneven."""
    k = cv()
    g = light(p.a)
    s = min(1.0, 900 / max(g.shape))
    g = scaled(g, p.w * s, p.h * s)
    e = np.abs(k.Sobel(g, k.CV_32F, 0, 1)) + np.abs(k.Sobel(g, k.CV_32F, 1, 0))
    e[e < np.quantile(e, 0.8)] = 0
    h, w = e.shape
    in_ = np.zeros((h, w), np.uint8)
    k.circle(in_, (w // 2, h // 2), min(w, h) // 2 - 2, 1, -1)   # a circle: every turn sees the same part
    def score(d):
        r = k.warpAffine(e * in_, k.getRotationMatrix2D((w / 2, h / 2), d, 1), (w, h))
        return sum(float((np.diff(r.sum(i)) ** 2).sum()) for i in (0, 1))
    best = max(np.arange(-15, 15.01, 0.5), key=score)
    best = max(np.arange(best - 0.5, best + 0.51, 0.05), key=score)
    return -float(best), score(best) / max(np.median([score(d) for d in np.arange(-15, 16, 3)]), 1e-9)


@verb("straighten", "F --by deg | --auto [--crop] [--color #ffffff]", "turns by any angle, clockwise; --auto finds the lean of a scan; --crop: no empty corners", {"--by": NUM(), "--auto": YES, "--crop": YES, "--color": {}})
def straighten(o):
    p = one(o)
    if (o.by is None) != o.auto:
        raise EngineError("--by <degrees, clockwise>, or --auto")
    deg, say = o.by, []
    if o.auto:
        deg, sure = lean_of(p)
        say = [f"leaned {-deg:+.2f} degrees" + (" (weak: hardly any straight line in it)" if sure < 1.3 else "")]
    c, m = turn(p.a, np.ones((p.h, p.w), np.float32) if p.alpha is None else p.alpha, deg)
    if o.crop:
        a = math.radians(abs((deg + 90) % 180 - 90))
        s, k, long, short = math.sin(a), math.cos(a), max(p.w, p.h), min(p.w, p.h)
        if short <= 2 * s * k * long or abs(s - k) < 1e-9:
            x = short / 2
            w, h = (x / s, x / k) if p.w >= p.h else (x / k, x / s)
        else:
            w, h = (p.w * k - p.h * s) / (k * k - s * s), (p.h * k - p.w * s) / (k * k - s * s)
        w, h = int(w) - 2, int(h) - 2
        y, x = (m.shape[0] - h) // 2, (m.shape[1] - w) // 2
        c, m = c[y:y + h, x:x + w], m[y:y + h, x:x + w]
        return {"files": [give(o, c, m if p.alpha is not None else None, p.deep)], "say": [*say, f"{w}x{h}"]}
    if o.color:
        c, m = hexa(o.color) * (1 - m[..., None]) + c * m[..., None], None
    return {"files": [give(o, c, m, p.deep)], "say": say}


@verb("room", "F [--left N] [--right N] [--top N] [--bottom N] [--way mirror|stretch]", "adds room by mirrored or stretched edges", {**{f"--{k}": WHOLE(0) for k in ("left", "right", "top", "bottom")}, "--way": {"choices": ["mirror", "stretch"], "default": "mirror"}})
def room(o):
    p, k = one(o), cv()
    s = o.top, o.bottom, o.left, o.right
    if min(s) < 0 or not any(s) or max(s[:2]) > p.h or max(s[2:]) > p.w:
        raise EngineError("--left, --right, --top, --bottom: from 0 up to the picture's own size")
    f = lambda v: None if v is None else k.copyMakeBorder(v, *s, k.BORDER_REFLECT if o.way == "mirror" else k.BORDER_REPLICATE)
    return {"files": [give(o, f(p.a), f(p.alpha), p.deep)]}


@verb("trim", "F [--limit 10] [--keep N]", "cuts empty borders away: clear ones, or those of the corner's colour", {"--limit": NUM(10.0), "--keep": WHOLE(0)})
def trim(o):
    p = one(o)
    if p.alpha is not None and p.alpha.min() < 0.004:
        on = p.alpha > 0.004
    else:
        on = np.abs(p.a - np.median(np.stack([p.a[0, 0], p.a[0, -1], p.a[-1, 0], p.a[-1, -1]]), 0)).max(-1) * 255 > o.limit
        on = cv().medianBlur(on.astype(np.uint8), 3) > 0   # one stray dot of a scan does not hold the border
    ys, xs = np.nonzero(on.any(1))[0], np.nonzero(on.any(0))[0]
    if not len(ys):
        raise EngineError("the picture is empty everywhere: nothing would be left")
    t, b, l, r = max(ys[0] - o.keep, 0), ys[-1] + 1 + o.keep, max(xs[0] - o.keep, 0), xs[-1] + 1 + o.keep
    a = p.a[t:b, l:r]
    return {"files": [give(o, a, None if p.alpha is None else p.alpha[t:b, l:r], p.deep)], "say": [f"{a.shape[1]}x{a.shape[0]}, it began at {l},{t}"]}


@verb("face-on", "F --corners \"x,y x,y x,y x,y\" [--size WxH]", "puts a leaning surface straight: page, sign, screen; corners from top left, clockwise", {"--corners": {"required": True}, "--size": {}})
def face_on(o):
    p, k, q = one(o), cv(), points(o.corners, 4, "--corners")
    if not k.isContourConvex(q.reshape(-1, 1, 2)):
        raise EngineError("--corners: top left, top right, low right, low left")
    side = lambda a, b: float(np.hypot(*(q[a] - q[b])))
    w, h = sized(o.size) if o.size else (round(max(side(0, 1), side(3, 2))), round(max(side(0, 3), side(1, 2))))
    M = k.getPerspectiveTransform(q, np.float32([[0, 0], [w - 1, 0], [w - 1, h - 1], [0, h - 1]]))
    f = lambda v: None if v is None else np.clip(k.warpPerspective(v, M, (w, h), flags=k.INTER_CUBIC, borderMode=k.BORDER_REPLICATE), 0, 1)
    return {"files": [give(o, f(p.a), f(p.alpha), p.deep)], "say": [f"{w}x{h}"]}


@verb("lay-on", "BACK PICTURE --corners \"x,y x,y x,y x,y\" [--mode normal] [--mix 1] [--mask M]", "lays a picture onto a leaning surface: poster on a wall, screen in a hand; mask: only there", {"--corners": {"required": True}, "--mode": {"default": "normal"}, "--mix": NUM(1.0), **MASK})
def lay_on(o):
    b, f = one(o, 2)
    c, m = onto(f, points(o.corners, 4, "--corners"), b.w, b.h)
    if o.mask:
        m = m * mask_of(o.mask, b, o.soft)
    p = lay(b, c, m * min(max(o.mix, 0), 1), 0, 0, o.mode)
    return {"files": [give(o, p.a, p.alpha, p.deep)]}


BENDS = ("shear", "push", "lens", "twirl", "wave", "ripple", "sphere", "polar", "planet")


@verb("bend", "F --what shear|push|lens|twirl|wave|ripple|sphere|polar|planet [--by N] [--at x,y] [--radius N] [--move \"dx,dy\"]", "bends a picture; push: the point --at moves by --move, softly; lens: below 0 takes the bulge out", {"--what": {"choices": BENDS, "required": True}, "--by": NUM(), "--at": {}, "--radius": NUM(), "--move": {}, "--length": NUM()})
def bend(o):
    p, k, v = one(o), cv(), o.what
    y, x = np.mgrid[0:p.h, 0:p.w].astype(np.float32)
    cx, cy = numbers(o.at, 2, "--at") if o.at else ((p.w - 1) / 2, (p.h - 1) / 2)
    R = o.radius or min(p.w, p.h) / 2
    dx, dy = x - cx, y - cy
    d = np.hypot(dx, dy)
    by = o.by if o.by is not None else {"shear": 10, "lens": 0.1, "twirl": 90, "wave": 8, "ripple": 6, "sphere": 0.5}.get(v, 0)
    if R <= 0:
        raise EngineError("--radius above 0")
    if v in ("polar", "planet"):
        n = min(p.w, p.h) if v == "planet" else 2 * p.h
        a = p.a[::-1] if v == "polar" else p.a
        gy, gx = np.mgrid[0:n, 0:n].astype(np.float32) - (n - 1) / 2
        r, t = np.hypot(gx, gy) / (n / 2) * (p.h - 1), (np.arctan2(gx, -gy) / (2 * np.pi) + 0.5) * p.w
        r = np.minimum(r if v == "polar" else p.h - 1 - r * 0.98, p.h - 1)
        out = k.remap(np.pad(a, ((0, 0), (1, 1), (0, 0)), "wrap"), (t + 0.5).astype(np.float32), (p.h - 1 - r if v == "polar" else np.maximum(r, 0)).astype(np.float32), k.INTER_LINEAR, borderMode=k.BORDER_REPLICATE)
        return {"files": [give(o, out)]}
    if v == "shear":
        if not -60 <= by <= 60:
            raise EngineError("--by -60 to 60 degrees")
        t = math.tan(math.radians(by))
        e = math.ceil(abs(t) * p.h)
        c, m = p.a, np.ones((p.h, p.w), np.float32) if p.alpha is None else p.alpha
        z = np.clip(k.warpAffine(np.dstack([c * m[..., None], m]), np.float32([[1, -t, e if t > 0 else 0], [0, 1, 0]]), (p.w + e, p.h), flags=k.INTER_CUBIC), 0, 1)
        return {"files": [give(o, np.clip(z[..., :3] / np.maximum(z[..., 3:], 1e-4), 0, 1), z[..., 3], p.deep)]}
    if v == "push":
        if not (o.at and o.move):
            raise EngineError("push: --at x,y (what moves), --move=dx,dy (how far), --radius N (how much goes along)")
        mx, my = numbers(o.move, 2, "--move")
        if math.hypot(mx, my) > R:
            raise EngineError(f"the move is longer than --radius {R:g}: the picture would fold over itself")
        w = np.clip(1 - (np.hypot(dx - mx, dy - my) / (2 * R)) ** 2, 0, 1) ** 2
        sx, sy = x - mx * w, y - my * w
    elif v == "lens":
        z = 1 + by * (d / math.hypot(p.w / 2, p.h / 2)) ** 2
        z = z / max(1.0, 1 + by)   # no empty edge
        sx, sy = cx + dx * z, cy + dy * z
    elif v == "twirl":
        t = np.radians(by) * np.clip(1 - d / R, 0, 1) ** 2
        sx, sy = cx + dx * np.cos(t) + dy * np.sin(t), cy - dx * np.sin(t) + dy * np.cos(t)
    elif v == "wave":
        sx, sy = x, y + by * np.sin(2 * np.pi * x / (o.length or p.w / 4))
    elif v == "ripple":
        s = by * np.sin(2 * np.pi * d / (o.length or R / 4)) * np.clip(1 - d / R, 0, 1) / np.maximum(d, 1e-3)
        sx, sy = x + dx * s, y + dy * s
    else:
        z = np.where(d < R, np.clip(d / R, 1e-4, 1) ** by if by >= 0 else np.clip(d / R, 1e-4, 1) ** (by / 2), 1)
        sx, sy = cx + dx * z, cy + dy * z
    f = lambda q: None if q is None else np.clip(k.remap(q, sx.astype(np.float32), sy.astype(np.float32), k.INTER_CUBIC, borderMode=k.BORDER_REFLECT), 0, 1)
    return {"files": [give(o, f(p.a), f(p.alpha), p.deep)]}


@verb("upright", "F", "a phone picture upright by its own mark, and the mark gone", {})
def upright_(o):
    way = opened(o.files[0]).getexif().get(274, 1) if o.files else 1
    p = one(o)
    return {"files": [give(o, p.a, p.alpha, p.deep)], "say": [f"{p.w}x{p.h}, " + ("it lay turned (mark %d)" % way if way != 1 else "it was upright already")]}


@verb("align", "F REF [--what shift|full]", "lays F exactly on REF: shift only, or turn, size and lean too", {"--what": {"choices": ["shift", "full"], "default": "shift"}})
def align(o):
    a, b = one(o, 2)
    k = cv()
    if o.what == "shift" and (a.w, a.h) != (b.w, b.h):
        raise EngineError("two pictures of one size, or --what full")
    ga, gb = (eight(light(x.a)) for x in (a, b))
    M = np.float32([[1, 0, 0], [0, 1, 0]])
    if o.what == "shift":
        fa, fb = (g.astype(np.float32) - soft(g.astype(np.float32), 20) for g in (ga, gb))
        (dx, dy), sure = k.phaseCorrelate(fa, fb, k.createHanningWindow((a.w, a.h), k.CV_32F))
        M[:, 2] = dx, dy
        if sure < 0.05:
            raise EngineError("the two pictures do not look alike: nothing to lay on each other")
        with contextlib.suppress(k.error):
            _, N = k.findTransformECC(gb, ga, k.invertAffineTransform(M).astype(np.float32), k.MOTION_TRANSLATION, (k.TERM_CRITERIA_EPS | k.TERM_CRITERIA_COUNT, 60, 1e-5), None, 5)
            M = k.invertAffineTransform(N)
        say = f"moved by {M[0, 2]:+.2f},{M[1, 2]:+.2f}"
        W = np.vstack([M, [0, 0, 1]])
    else:
        s = k.SIFT_create(4000)
        (ka, da), (kb, db) = s.detectAndCompute(ga, None), s.detectAndCompute(gb, None)
        good = [m for m, *n in (k.BFMatcher().knnMatch(da, db, k=2) if da is not None and db is not None else []) if n and m.distance < 0.75 * n[0].distance]
        W, on = k.findHomography(np.float32([ka[m.queryIdx].pt for m in good]), np.float32([kb[m.trainIdx].pt for m in good]), k.RANSAC, 3) if len(good) > 11 else (None, None)
        if W is None or on.sum() < 12:
            raise EngineError("too few places that both pictures share")
        say = f"{int(on.sum())} shared places, moved by {W[0, 2]:+.1f},{W[1, 2]:+.1f}"
    m = k.warpPerspective(np.ones((a.h, a.w), np.float32) if a.alpha is None else a.alpha, W, (b.w, b.h))
    c = np.clip(k.warpPerspective(a.a, W, (b.w, b.h), flags=k.INTER_CUBIC, borderMode=k.BORDER_REPLICATE), 0, 1)
    return {"files": [give(o, c, m if m.min() < 0.999 else None, a.deep)], "say": [say]}


@verb("panorama", "A B [C ...]", "joins overlapping photos to one wide picture", {})
def panorama(o):
    if len(o.files) < 2:
        raise EngineError("two pictures or more that overlap by a third")
    k = cv()
    ims, code, z = [eight(take(f).a)[..., ::-1].copy() for f in o.files], 1, None
    for way in (k.Stitcher_SCANS, k.Stitcher_PANORAMA):
        if code:
            with contextlib.suppress(k.error):   # it falls over when a picture shows nothing
                code, z = k.Stitcher_create(way).stitch(ims)
    if code:
        raise EngineError("they do not fit together: more overlap, about a third, and something to see in it")
    return {"files": [give(o, z[..., ::-1].astype(np.float32) / 255)], "say": [f"{z.shape[1]}x{z.shape[0]}"]}


@verb("pixels", "F --by 4", "larger with hard edges, for pixel art; no new colour", {"--by": WHOLE(4)})
def pixels(o):
    p = one(o)
    if not 2 <= o.by <= 32:
        raise EngineError("--by 2 to 32, whole steps")
    f = lambda a: None if a is None else a.repeat(o.by, 0).repeat(o.by, 1)
    return {"files": [give(o, f(p.a), f(p.alpha), p.deep)]}


@verb("tiles", "F --grid 3x2", "cuts into equal tiles: <out>-1-1.png, row and column", {"--grid": {"required": True}})
def tiles(o):
    p, (c, r) = one(o), sized(o.grid)
    if c > p.w or r > p.h or c * r > 400:
        raise EngineError("--grid 3x2 = columns x rows, 400 tiles at most")
    X, Y = [p.w * i // c for i in range(c + 1)], [p.h * i // r for i in range(r + 1)]
    return {"files": [give(o, p.a[Y[j]:Y[j + 1], X[i]:X[i + 1]], None if p.alpha is None else p.alpha[Y[j]:Y[j + 1], X[i]:X[i + 1]], p.deep, f"-{j + 1}-{i + 1}") for j in range(r) for i in range(c)]}


@verb("cells", "A B C ... [--columns N]", "equal cells on one sheet, for sprites and tiles; image tiles cuts it again", {"--columns": WHOLE(0)})
def cells(o):
    ps = [take(f) for f in o.files]
    if not ps:
        raise EngineError("which pictures?")
    w, h, n = max(p.w for p in ps), max(p.h for p in ps), o.columns or math.ceil(math.sqrt(len(ps)))
    r = math.ceil(len(ps) / n)
    s = Pic(np.zeros((r * h, n * w, 3), np.float32), np.zeros((r * h, n * w), np.float32))
    for i, p in enumerate(ps):
        s = lay(s, p.a, np.ones((p.h, p.w), np.float32) if p.alpha is None else p.alpha, i % n * w + (w - p.w) // 2, i // n * h + (h - p.h) // 2)
    return {"files": [give(o, s.a, None if s.alpha.min() > 0.999 else s.alpha)], "say": [f"{n}x{r} cells of {w}x{h}"]}


@verb("seamless", "F [--by 0.25]", "a pattern that repeats without a seam: both sides melt into each other", {"--by": NUM(0.25)})
def seamless(o):
    p = one(o)
    if not 0.02 <= o.by <= 0.5:
        raise EngineError("--by 0.02 to 0.5, the share of the side that melts")
    a = p.a
    for ax in (1, 0):   # the rolled copy fits at the edge, the picture itself in the middle
        n = a.shape[ax]
        t = np.clip(np.minimum(np.arange(n), n - 1 - np.arange(n)) / (n * o.by), 0, 1)
        w = np.sin(t * np.pi / 2) ** 2
        w = w[None, :, None] if ax else w[:, None, None]
        q = np.roll(a, n // 2, ax)
        mean = a.mean((0, 1))
        a = mean + ((a - mean) * w + (q - mean) * (1 - w)) / np.sqrt(w * w + (1 - w) ** 2)   # as much contrast in the melted part as elsewhere
    return {"files": [give(o, np.clip(a, 0, 1).astype(np.float32), None, p.deep)]}


# ---- grade: light and colour of a still
def through(xs, ys):
    """A curve through all points that never turns back (Fritsch and Carlson), as a table of 4096 steps."""
    d = np.diff(ys) / np.diff(xs)
    m = np.concatenate([[d[0]], np.where(d[:-1] * d[1:] > 0, 2 * d[:-1] * d[1:] / np.where(d[:-1] + d[1:] == 0, 1, d[:-1] + d[1:]), 0), [d[-1]]])
    x = np.linspace(0, 1, 4096)
    i = np.clip(np.searchsorted(xs, x, "right") - 1, 0, len(d) - 1)
    h = xs[i + 1] - xs[i]
    t = np.clip((x - xs[i]) / h, 0, 1)
    return (2 * t ** 3 - 3 * t ** 2 + 1) * ys[i] + (t ** 3 - 2 * t ** 2 + t) * h * m[i] + (3 * t ** 2 - 2 * t ** 3) * ys[i + 1] + (t ** 3 - t ** 2) * h * m[i + 1]


def curve(a, t, what):
    q = points(t, None, what) / 255
    xs, ys = q[:, 0].astype(float), q[:, 1].astype(float)
    if len(q) < 2 or (np.diff(xs) <= 0).any() or q.min() < 0 or q.max() > 1:
        raise EngineError(f"{what} \"0,0 64,50 255,255\": two points or more from 0 to 255, the first numbers rising")
    return np.interp(a, np.linspace(0, 1, 4096), through(xs, ys)).astype(np.float32)


HUES = {"red": 0, "orange": 30, "yellow": 60, "green": 120, "cyan": 180, "blue": 230, "purple": 280, "pink": 325}


def hue_mask(a, name):
    """How much a point has this colour, 0 to 1, with soft ends; greys have none."""
    h = cv().cvtColor(np.clip(a, 0, 1).astype(np.float32), cv().COLOR_RGB2HSV)
    c = HUES[name]
    near = sorted((min(abs(v - c), 360 - abs(v - c)) for v in HUES.values() if v != c))[0]
    far = np.abs((h[..., 0] - c + 180) % 360 - 180)
    wide = max(18.0, near * 0.55)
    return np.clip((wide * 1.6 - far) / (wide * 0.8), 0, 1) * np.clip((h[..., 1] - 0.08) / 0.12, 0, 1)


def saturate(a, s, vib=0.0):
    """More or less colour round the point's own brightness; never so much that a colour clips."""
    y = light(a)[..., None]
    x, n = a.max(-1, keepdims=True), a.min(-1, keepdims=True)
    k = s * (1 + vib * (1 - (x - n) / np.maximum(x, 1e-4)))
    top = np.minimum(np.where(x > y + 1e-5, (1 - y) / np.maximum(x - y, 1e-5), 99), np.where(n < y - 1e-5, y / np.maximum(y - n, 1e-5), 99))
    return y + (a - y) * np.clip(np.minimum(k, np.maximum(top, np.minimum(k, 1))), 0, None)


GRADE = {"--stops": NUM(0.0), "--levels": {}, "--curve": {}, "--red-curve": {}, "--green-curve": {}, "--blue-curve": {}, "--auto": YES, "--contrast": NUM(1.0), "--white": {}, "--warmth": NUM(0.0), "--shadows": NUM(0.0), "--highlights": NUM(0.0), "--clarity": NUM(0.0),
         "--dark-add": {}, "--light-add": {}, "--hue": NUM(0.0), "--saturation": NUM(1.0), "--vibrance": NUM(0.0), "--only": {"choices": list(HUES)}}


def graded(a, o, say):
    """All steps in the order of a dark room: light, white, tones, colours."""
    for k, lo, hi in (("stops", -8, 8), ("contrast", 0, 4), ("warmth", -1, 1), ("shadows", -1, 1), ("highlights", -1, 1), ("clarity", -1, 2), ("saturation", 0, 4), ("vibrance", -1, 1), ("hue", -360, 360)):
        if not lo <= getattr(o, k) <= hi:
            raise EngineError(f"--{k} from {lo} to {hi}")
    src = a
    if o.white or o.warmth:
        l, g = linear(a), np.ones(3)
        if o.white == "auto":   # the mean of what is neither black nor blown out, brighter parts count more
            q = l[(a.max(-1) < 0.98) & (a.max(-1) > 0.04)]
            m = (q ** 4).mean(0) ** 0.25 if len(q) else np.ones(3)
            g = m.mean() / np.maximum(m, 1e-4)
        elif o.white:
            x, y = (round(v) for v in numbers(o.white, 2, "--white"))
            if not (0 <= x < a.shape[1] and 0 <= y < a.shape[0]):
                raise EngineError("--white x,y: a point in the picture that should be grey")
            m = l[max(0, y - 2):y + 3, max(0, x - 2):x + 3].reshape(-1, 3).mean(0)
            if m.min() < 0.002 or m.max() > 0.98:
                raise EngineError("that point is black or blown out: take a grey one")
            g = m.mean() / m
        g = g * (1 + 0.3 * o.warmth, 1, 1 - 0.3 * o.warmth)
        g = g / (g @ (0.2126, 0.7152, 0.0722))
        say.append(f"red x{g[0]:.2f}, green x{g[1]:.2f}, blue x{g[2]:.2f}")
        a = np.clip(coded(l * g.astype(np.float32)), 0, 1)
    if o.stops:
        g, k = 2.0 ** o.stops, 0.7
        l = linear(a) * g
        if g > 1:   # above the knee the light bends towards white instead of clipping
            room = (g - k) / (1 - k)
            u = (l - k) / (1 - k)
            l = np.where(l > k, k + (1 - k) * (1 - np.exp(-np.maximum(u, 0))) / (1 - math.exp(-room)), l)
        a = np.clip(coded(l), 0, 1)
    if o.auto:
        lo, hi = np.quantile(light(a), (0.005, 0.995))
        if hi - lo < 0.02:
            raise EngineError("the picture has one tone only: nothing to stretch")
        a = np.clip((a - lo) / (hi - lo), 0, 1)   # one stretch for all three colours: a grey card stays grey
        say.append(f"levels {lo * 255:.0f}..{hi * 255:.0f}")
    if o.levels:
        v = numbers(o.levels, None, "--levels")
        if len(v) not in (2, 3) or not 0 <= v[0] < v[1] <= 255 or len(v) == 3 and not 0.1 <= v[2] <= 10:
            raise EngineError("--levels black,white[,middle] like 10,240,1.1; middle above 1 is brighter")
        a = np.clip((a * 255 - v[0]) / (v[1] - v[0]), 0, 1) ** (1 / (v[2] if len(v) == 3 else 1))
    if o.contrast != 1:   # round middle grey, as an S that keeps black and white
        t = np.clip(a, 0, 1)
        k = o.contrast
        a = np.where(t < 0.5, 0.5 * (2 * t) ** k, 1 - 0.5 * (2 * (1 - t)) ** k)
    for i, c in enumerate((o.curve, o.red_curve, o.green_curve, o.blue_curve)):
        if c:
            a = np.array(a, np.float32)
            if i:
                a[..., i - 1] = curve(a[..., i - 1], c, ("--curve", "--red-curve", "--green-curve", "--blue-curve")[i])
            else:
                a = curve(a, c, "--curve")
    a = np.asarray(a, np.float32)
    if o.shadows or o.highlights:
        y = light(a)
        r = max(2, min(y.shape) // 40)
        base = np.clip(even_out(y, y, r, 0.01), 0, 1)   # by areas, so the fine detail inside a shadow stays
        dark, top = np.clip(1 - base / 0.5, 0, 1), np.clip(base / 0.5 - 1, 0, 1)
        gain = 1 + o.shadows * 0.9 * dark ** 0.7 * np.where(o.shadows > 0, 1, 0.8) + o.highlights * 0.45 * top
        lifted = a * gain[..., None]
        x = lifted.max(-1, keepdims=True)
        a = np.where(x > 0.98, lifted * np.clip(1 / np.maximum(x, 1e-6), 0, 1), lifted)
    if o.clarity:
        y = light(a)
        base = even_out(y, y, max(4, min(y.shape) // 24), 0.02)
        a = np.clip(a + (o.clarity * (y - base) * (1 - (2 * np.clip(y, 0, 1) - 1) ** 4))[..., None], 0, 1)
    for t, w in ((o.dark_add, lambda y: np.clip(1 - y / 0.55, 0, 1)), (o.light_add, lambda y: np.clip((y - 0.45) / 0.55, 0, 1))):
        if t:
            add = np.array(numbers(t, 3, "--dark-add and --light-add")) / 255
            add = (add - add @ (0.2126, 0.7152, 0.0722)).astype(np.float32)   # colour only, the brightness stays
            a = np.clip(a + add * w(light(a))[..., None], 0, 1)
    if o.hue:
        h = cv().cvtColor(np.clip(a, 0, 1).astype(np.float32), cv().COLOR_RGB2HSV)
        h[..., 0] = (h[..., 0] + o.hue) % 360
        a = cv().cvtColor(h, cv().COLOR_HSV2RGB)
    if o.saturation != 1 or o.vibrance:
        a = saturate(a, o.saturation, o.vibrance)
    if o.only:
        a = src + (a - src) * hue_mask(src, o.only)[..., None]
    return np.clip(a, 0, 1).astype(np.float32)


@verb("grade", "F [--stops 1] [--levels 10,240,1] [--curve \"0,0 64,50 255,255\"] [--auto] [--white auto|x,y] [--warmth 0.2] [--shadows 0.5] [--highlights=-0.5] [--clarity 0.4] [--dark-add r,g,b] [--light-add r,g,b] [--hue 20] [--saturation 1.1] [--vibrance 0.3] [--only red]" + MASKED, "light and colour of a still; --only: one colour; also --contrast, --red-curve ...", {**GRADE, **MASK})
def grade(o):
    p, say = one(o), []
    new = graded(p.a, o, say)
    if np.array_equal(new, p.a):
        raise EngineError("nothing to do: give --levels, --curve, --stops, --white, --saturation or another step")
    clip = lambda a: float(((a >= 0.9999) | (a <= 0)).any(-1).mean())
    if (c := clip(new) - clip(p.a)) > 0.01:
        say.append(f"{c:.1%} of the picture is newly pure black or white in a colour")
    return changed(o, p, new, *say)


def looked(p, look):
    """The film's own filters (cutting.py) on a still."""
    import cutting
    with tempfile.TemporaryDirectory(prefix="look-", ignore_cleanup_errors=True) as t:
        a, b = Path(t) / "a.png", Path(t) / "b.png"
        image(p.a).save(a)
        ff("-i", a, "-filter_complex", f"[0:v]format=yuv444p,{cutting.finish(look, p.w, p.h, 'l')},format=rgb24", "-frames:v", 1, "-update", 1, b)
        a = take(b).a
    if look.get("color") == 0 and not look.get("warmth"):   # the vignette filter leaves a trace of colour: 3 steps, seen on a white wall
        a = np.repeat(light(a)[..., None], 3, 2)
    return a


def look_from(t):
    """A name, or light=-0.1,contrast=1.1,..., checked by the film's own rules."""
    import cutting
    if "=" not in (t or ""):
        return cutting.look_of(t or "")
    d = {}
    for x in t.split(","):
        k, _, v = x.partition("=")
        d[k.strip()] = numbers(v, 1, k)[0]
    return cutting.look_of(d)


@verb("look", "F --as warm|cool|night|faded|soft|noir | --as light=-0.1,contrast=1.1,warmth=0.2,grain=0.3,vignette=0.4,glow=0.3" + MASKED, "the film's looks on a still, the same filters as film.py cut", {"--as": {"dest": "look", "required": True}, **MASK})
def look_still(o):
    p = one(o)
    return changed(o, p, looked(p, look_from(o.look)))


def cube(f):
    """A .cube table as numbers [blue][green][red][3], with its range."""
    rows, n, lo, hi = [], 0, np.zeros(3), np.ones(3)
    for l in Path(f).read_text("utf-8", "replace").splitlines():
        w = l.split()
        if not w or w[0].startswith("#"):
            continue
        if w[0] == "LUT_3D_SIZE":
            n = int(w[1])
        elif w[0] in ("DOMAIN_MIN", "DOMAIN_MAX"):
            lo, hi = (np.array(w[1:4], float), hi) if w[0] == "DOMAIN_MIN" else (lo, np.array(w[1:4], float))
        elif re.match(r"[-\d.]", w[0]):
            rows.append(w[:3])
    if n < 2 or len(rows) != n ** 3:
        raise EngineError(f"{Path(f).name} is no 3D table (.cube)")
    return np.array(rows, np.float32).reshape(n, n, n, 3), lo.astype(np.float32), hi.astype(np.float32)


def looked_up(a, t, lo, hi):
    """Between the eight nearest entries, in strips so that a large photo fits the memory."""
    n, out = t.shape[0], np.empty_like(a)
    for y in range(0, len(a), 256):
        v = np.clip((a[y:y + 256] - lo) / (hi - lo), 0, 1) * (n - 1)
        i = np.minimum(v.astype(int), n - 2)
        f = v - i
        r = 0
        for c in range(8):
            d = [c >> k & 1 for k in range(3)]
            w = np.prod([f[..., k] if d[k] else 1 - f[..., k] for k in range(3)], 0)
            r = r + t[i[..., 2] + d[2], i[..., 1] + d[1], i[..., 0] + d[0]] * w[..., None]
        out[y:y + 256] = r
    return np.clip(out, 0, 1)


@verb("lut", "F --use TABLE.cube [--mix 1]" + MASKED, "a colour table (.cube) on a still, also in 16 bit", {"--use": {"required": True}, "--mix": NUM(1.0), **MASK})
def lut(o):
    p = one(o)
    if not Path(o.use).is_file():
        raise EngineError(f"no such table: {o.use}")
    return changed(o, p, p.a + (looked_up(p.a, *cube(o.use)) - p.a) * min(max(o.mix, 0), 1))


@verb("make-lut", "[--as warm|noir|...] [the options of image grade] [--steps 33]", "keeps a look or a grade as a .cube table, for image lut, video and other programs", {**GRADE, "--as": {"dest": "look"}, "--steps": WHOLE(33)})
def make_lut(o):
    n = o.steps
    if not 9 <= n <= 65:
        raise EngineError("--steps 9 to 65")
    if o.clarity or o.shadows or o.highlights or o.auto or o.white:
        raise EngineError("--clarity, --shadows, --highlights, --auto and --white depend on the picture: a table knows only colours")
    g = np.linspace(0, 1, n, dtype=np.float32)
    b, gr, r = np.meshgrid(g, g, g, indexing="ij")
    a = np.stack([r, gr, b], -1).reshape(n * n, n, 3)
    say = []
    a = graded(a, o, say)
    if o.look:
        l = look_from(o.look)
        say += [f"left out, no table can hold it: {', '.join(k)}"] if (k := sorted({"grain", "vignette", "glow"} & set(l))) else []
        a = looked(Pic(np.pad(a, ((0, a.shape[0] % 2), (0, n % 2), (0, 0)), "edge")), {k: v for k, v in l.items() if k not in ("grain", "vignette", "glow")})[:n * n, :n]
    out = Path(f"{o.out}.cube")
    out.write_text(f"TITLE \"{Path(o.out).name}\"\nLUT_3D_SIZE {n}\n" + "\n".join(f"{x[0]:.6f} {x[1]:.6f} {x[2]:.6f}" for x in a.reshape(-1, 3)) + "\n", "utf-8")
    return {"files": [out], "say": say}


@verb("colours", "F --to REF [--by 1]" + MASKED, "gives a whole picture the colours and tones of another; for one part: image match", {"--to": {"required": True}, "--by": NUM(1.0), **MASK})
def colours_(o):
    p, r = one(o), take(o.to)
    b = lab(r.a).reshape(-1, 3)
    a = p.a
    for _ in range(3):   # what clips shifts the mean a little: once more
        l = lab(a)
        f = l.reshape(-1, 3)
        a = np.clip(unlab(((l - f.mean(0)) * np.clip(b.std(0) / (f.std(0) + 1e-3), 0.2, 5) + b.mean(0)).astype(np.float32)), 0, 1)
    was, now = lab(p.a).reshape(-1, 3).mean(0), lab(a).reshape(-1, 3).mean(0)
    return changed(o, p, p.a + (a - p.a) * min(max(o.by, 0), 1), f"Lab mean {np.round(was).astype(int).tolist()} -> {np.round(now).astype(int).tolist()}, wanted {np.round(b.mean(0)).astype(int).tolist()}")


@verb("grey", "F [--mix 0.3,0.6,0.1]" + MASKED, "black and white; --mix: how much red, green and blue count (a red filter: 1,0,0)", {"--mix": {"default": "0.2126,0.7152,0.0722"}, **MASK})
def grey(o):
    p, m = one(o), np.array(numbers(o.mix, 3, "--mix"), np.float32)
    if abs(m.sum()) < 0.05:
        raise EngineError("--mix: three shares that add up to about 1")
    return changed(o, p, np.repeat(np.clip(p.a @ (m / m.sum()), 0, 1)[..., None], 3, 2))


@verb("duotone", "F --colors #1b1033,#ff7a59,#fff2d0 | --colors sepia" + MASKED, "greys become colours: from the first for black to the last for white, two or more", {"--colors": {"default": "sepia"}, **MASK})
def duotone(o):
    p = one(o)
    cs = colours("#1a0f08,#7d5a3c,#c9a67d,#fff6e6" if o.colors == "sepia" else o.colors)
    if len(cs) < 2:
        raise EngineError("--colors: two colours or more, from dark to light")
    y, x = light(p.a), np.linspace(0, 1, len(cs))
    return changed(o, p, np.stack([np.interp(y, x, [c[i] for c in cs]) for i in range(3)], -1).astype(np.float32))


@verb("invert", "F" + MASKED, "the negative", {**MASK})
def invert(o):
    p = one(o)
    return changed(o, p, 1 - p.a)


def kinds_of(a, n):
    """The n main colours of a picture, in Lab, with their shares: k-means that gives the same answer every time."""
    s = min(1.0, 300 / max(a.shape[:2]))
    q = cv().resize(a, (max(1, round(a.shape[1] * s)), max(1, round(a.shape[0] * s))), interpolation=cv().INTER_NEAREST) if s < 1 else a
    x = lab(q).reshape(-1, 3)
    c = [np.median(x, 0)]
    c[0] = x[((x - c[0]) ** 2).sum(1).argmin()]
    d = ((x - c[0]) ** 2).sum(1)
    for _ in range(n - 1):   # the next one where many points are badly served, not one stray pixel
        i = int(np.searchsorted(np.cumsum(d), d.sum() * 0.5)) if d.sum() > 0 else 0
        far = x[d >= np.quantile(d, 0.97)]
        c.append(far[len(far) // 2] if len(far) else x[i])
        d = np.minimum(d, ((x - c[-1]) ** 2).sum(1))
    c = np.array(c)
    for _ in range(40):
        w = nearest(x, c)
        new = np.array([np.median(x[w == i], 0) if (w == i).any() else c[i] for i in range(n)])
        if np.abs(new - c).max() < 0.05:
            break
        c = new
    share = np.bincount(nearest(x, c), minlength=n) / len(x)
    o = np.argsort(-share)
    return c[o].astype(np.float32), share[o]


def nearest(x, c):
    """The number of the nearest colour for each point, in strips."""
    x, out = x.reshape(-1, x.shape[-1]), []
    for i in range(0, len(x), 200000):
        out.append(((x[i:i + 200000, None] - c[None]) ** 2).sum(-1).argmin(1))
    return np.concatenate(out)


BAYER = np.array([[0, 32, 8, 40, 2, 34, 10, 42], [48, 16, 56, 24, 50, 18, 58, 26], [12, 44, 4, 36, 14, 46, 6, 38], [60, 28, 52, 20, 62, 30, 54, 22], [3, 35, 11, 43, 1, 33, 9, 41], [51, 19, 59, 27, 49, 17, 57, 25], [15, 47, 7, 39, 13, 45, 5, 37], [63, 31, 55, 23, 61, 29, 53, 21]], np.float32) / 64 - 0.5


@verb("few-colours", "F [--count 6] [--palette #aa0000,#00aa00,...] [--dither] [--by 1]" + MASKED, "only a few colours (posterize), or only those of the project's palette; --by 0.5: half way", {"--count": WHOLE(6), "--palette": {}, "--dither": YES, "--by": NUM(1.0), **MASK})
def few_colours(o):
    from PIL import Image
    p = one(o)
    if o.palette:
        c = np.array(colours(o.palette), np.float32)
    else:
        if not 2 <= o.count <= 64:
            raise EngineError("--count 2 to 64")
        c = np.clip(unlab(kinds_of(p.a, o.count)[0][None])[0], 0, 1)
    c = eight(c).astype(np.float32) / 255
    if o.dither:   # the error goes on to the neighbours
        pal = Image.new("P", (1, 1))
        pal.putpalette([int(v) for v in np.resize(eight(c), (256, 3)).ravel()])
        new = np.asarray(image(p.a).quantize(palette=pal, dither=Image.Dither.FLOYDSTEINBERG).convert("RGB"), np.float32) / 255
    else:
        a = p.a if o.palette else np.asarray(cv().medianBlur(eight(p.a), 3), np.float32) / 255
        new = c[nearest(lab(a), lab(c[None])[0])].reshape(p.a.shape)
    return changed(o, p, p.a + (new - p.a) * min(max(o.by, 0), 1), " ".join(hexed(x) for x in c))


@verb("black-white", "F [--limit 128 | --way auto|local] [--window 0.06]", "pure black and white; local: for uneven light, as on a photographed page", {"--limit": NUM(), "--way": {"choices": ["auto", "local"], "default": "auto"}, "--window": NUM(0.06)})
def black_white(o):
    p = one(o)
    g = light(p.a)
    if o.limit is None and o.way == "local":   # against the paper around it
        k = max(3, round(min(p.w, p.h) * o.window)) | 1
        paper = cv().morphologyEx(g, cv().MORPH_CLOSE, np.ones((k, k), np.uint8))
        paper = soft(paper, k / 3)
        g = g / np.maximum(paper, 0.02)
        lim = min(0.85, cv().threshold(eight(np.clip(g, 0, 1)), 0, 255, cv().THRESH_OTSU)[0] / 255)
    else:
        lim = o.limit / 255 if o.limit is not None else cv().threshold(eight(g), 0, 255, cv().THRESH_OTSU)[0] / 255
    new = np.repeat((g > lim)[..., None], 3, 2).astype(np.float32)
    return {"files": [give(o, new, p.alpha)], "say": [f"border {lim * 255:.0f}, {1 - new.mean():.1%} black"]}


@verb("solarize", "F [--limit 128]" + MASKED, "what is brighter than the border turns into its negative", {"--limit": NUM(128.0), **MASK})
def solarize(o):
    p = one(o)
    return changed(o, p, np.where(p.a * 255 >= o.limit, 1 - p.a, p.a))


@verb("recolour", "F --mask M --color #2060c0 [--soft 1]", "another colour for one thing; folds, light and texture stay", {"--mask": {"required": True}, "--soft": NUM(0.0), "--color": {"required": True}})
def recolour(o):
    p = one(o)
    m = mask_of(o.mask, p, o.soft)
    if (m > 0.5).sum() < 4:
        raise EngineError("the mask is empty")
    want, a = hexa(o.color), p.a
    l, w = lab(a), lab(want[None, None])[0, 0]
    on = m > 0.5
    y = l[..., 0]
    mid, k = float(y[on].mean()), 1.0
    top, low = np.quantile(y[on], (0.98, 0.02)) - mid
    k = min(1.0, (100 - w[0]) / max(top, 1e-3) if top > 1 else 1, w[0] / max(-low, 1e-3) if low < -1 else 1) if w[0] not in (0, 100) else 0.6
    new = l.copy()
    new[..., 0] = np.clip(w[0] + (y - mid) * max(k, 0.35), 0, 100)
    shade = np.clip(new[..., 0] / max(w[0], 1), 0.3, 1.3)[..., None]
    new[..., 1:] = w[1:] * np.minimum(shade, 1.05)
    out = np.clip(unlab(new), 0, 1)
    out = np.clip(out + (want - out[on].mean(0)), 0, 1)
    return changed(o, p, out, f"{hexed(p.a[on].mean(0))} -> {hexed(out[on].mean(0))}")


@verb("channels", "F | R G B --join [--order bgr]", "splits into three grey pictures, puts three together again, or swaps them (--order bgr)", {"--join": YES, "--order": {}})
def channels(o):
    if o.join:
        ps = one(o, 3)
        if len({(p.w, p.h) for p in ps}) > 1:
            raise EngineError("three pictures of one size")
        return {"files": [give(o, np.stack([light(p.a) if np.ptp(p.a, -1).max() else p.a[..., 0] for p in ps], -1), None, ps[0].deep)]}
    p = one(o)
    if o.order:
        if not re.fullmatch(r"[rgb]{3}", o.order):
            raise EngineError("--order: three letters of r, g, b, like bgr")
        return {"files": [give(o, p.a[..., ["rgb".index(c) for c in o.order]], p.alpha, p.deep)]}
    return {"files": [give(o, np.repeat(p.a[..., i:i + 1], 3, 2), None, p.deep, f"-{n}") for i, n in enumerate(("red", "green", "blue"))]}


@verb("tonemap", "F.hdr|F.exr [--stops 0]", "a picture with more light than a screen has comes into the normal range", {"--stops": NUM(0.0)})
def tonemap(o):
    import os
    os.environ.setdefault("OPENCV_IO_ENABLE_OPENEXR", "1")
    if len(o.files) != 1:
        raise EngineError("one .hdr, .exr or float .tif")
    b = cv().imdecode(np.fromfile(o.files[0], np.uint8), cv().IMREAD_UNCHANGED)
    if b is None or b.dtype != np.float32 or b.ndim != 3:
        raise EngineError("a picture with real light values is needed: .hdr, .exr or a float .tif; for others image grade --highlights")
    a = np.maximum(np.nan_to_num(b[..., 2::-1]), 0)
    y = light(a)
    key = math.exp(float(np.log(y + 1e-4).mean()))
    s = y * 0.18 * 2.0 ** o.stops / key
    white = max(1.0, float(np.quantile(s, 0.999)))
    d = s * (1 + s / white ** 2) / (1 + s)   # Reinhard, with a white point
    return {"files": [give(o, np.clip(coded(a * (d / np.maximum(y, 1e-6))[..., None]), 0, 1))], "say": [f"light from {y.min():.3g} to {y.max():.3g}"]}


@verb("fuse", "A B [C ...]", "several exposures of one view into one, without halos (Mertens)", {})
def fuse(o):
    ps = [take(f) for f in o.files]
    if len(ps) < 2 or len({(p.w, p.h) for p in ps}) > 1:
        raise EngineError("two exposures or more, of one size")
    k, im = cv(), [eight(p.a)[..., ::-1].copy() for p in ps]
    k.createAlignMTB().process(im, im)
    return {"files": [give(o, np.clip(k.createMergeMertens().process(im), 0, 1)[..., ::-1])]}


# ---- detail: sharp, clean, grain
@verb("sharpen", "F [--by 1] [--radius 1] [--halo 0.1]" + MASKED, "sharper, with a strength; --halo: how far an edge may shoot over", {"--by": NUM(1.0), "--radius": NUM(1.0), "--halo": NUM(0.1), **MASK})
def sharpen(o):
    p, k = one(o), cv()
    if not 0 <= o.by <= 5 or not 0.3 <= o.radius <= 60:
        raise EngineError("--by 0 to 5, --radius 0.3 to 60")
    n = 2 * max(1, math.ceil(o.radius)) + 1 if o.radius <= 1 else 0
    y = light(p.a)
    fine = (y - k.GaussianBlur(y, (n, n), o.radius)) * 6 * o.by / max(1, o.radius) ** 1.5   # brightness only: no coloured rims
    r = np.ones((2 * max(1, round(o.radius)) + 1,) * 2, np.uint8)
    new = np.clip(y + fine, k.erode(y, r) - o.halo, k.dilate(y, r) + o.halo)
    return changed(o, p, np.clip(p.a + (new - y)[..., None], 0, 1))


def noise_of(y):
    """The strength of the noise in steps of 255 (Immerkaer), from the flatter half of the picture."""
    q = np.abs(cv().filter2D(y * 255, -1, np.float32([[1, -2, 1], [-2, 4, -2], [1, -2, 1]])))
    s = cv().blur(q, (9, 9))
    return float(s[s <= np.quantile(s, 0.5)].mean() * math.sqrt(math.pi / 2) / 6)


@verb("clean", "F --what noise|jpeg|dust|bands [--by 1]" + MASKED, "takes out noise and grain, JPEG blocks, single dots, or the steps of a soft sky", {"--what": {"choices": ["noise", "jpeg", "dust", "bands"], "required": True}, "--by": NUM(1.0), **MASK})
def clean(o):
    p, k = one(o), cv()
    if not 0 < o.by <= 4:
        raise EngineError("--by above 0, up to 4")
    if o.what == "noise":
        s = noise_of(light(p.a))
        h = max(1.0, s * o.by)
        new = k.fastNlMeansDenoisingColored(eight(p.a), None, h * 0.95, h * 1.1, 5, 21).astype(np.float32) / 255
        return changed(o, p, new, f"noise was {s:.1f} steps, is {noise_of(light(new)):.1f}")
    if o.what == "jpeg":
        return changed(o, p, unblocked(o.files[0]), f"it was saved with quality {quality_of(o.files[0]):.0f}")
    if o.what == "dust":
        y = eight(light(p.a))
        n = max(3, round(5 * o.by)) | 1
        med = k.medianBlur(eight(p.a), 2 * n + 1).astype(np.float32) / 255
        d = np.abs(y - light(med) * 255)
        _, l, st, _ = k.connectedComponentsWithStats((d > 20).astype(np.uint8), connectivity=8)
        ok = np.maximum(st[:, 2], st[:, 3]) <= n
        ok[0] = False
        drawn = k.distanceTransform(((d <= 20) | ok[l]).astype(np.uint8), k.DIST_L2, 5)
        close = np.unique(l[(drawn < n * 0.8) & ok[l]])   # the dot of an i, a full stop: small, but it stands by its letter
        ok[close] = False
        m = k.dilate(ok[l].astype(np.uint8), np.ones((3, 3), np.uint8))
        return changed(o, p, np.where(m[..., None] > 0, med, p.a), f"{int(ok.sum())} dots")
    a = p.a
    r = max(8, min(p.w, p.h) // 24)
    flat = np.ones((p.h, p.w), np.float32)
    wide = soft(a, r / 2)
    lim = 0.022 * o.by
    near = np.clip(2 - np.abs(wide - a).max(-1) / lim, 0, 1)   # only where the smooth copy is within a few steps: no real edge
    flat = k.erode(near, np.ones((3, 3), np.uint8)) * flat
    new = a + (wide - a) * flat[..., None]
    if not p.deep:
        new = dithered(new)
    return changed(o, p, new, f"{(flat > 0.5).mean():.0%} of the picture smoothed" + (", 16 bit" if p.deep else ", fine noise of one step hides the rest"))


def unblocked(f):
    """A JPEG without its blocks. Small waves go out on grids that lie across the file's own one; then every value
    comes back into the range that the file's own table leaves open, so nothing is invented and nothing lost."""
    im = opened(f)
    if not getattr(im, "quantization", None) or im.mode not in ("RGB", "L"):
        raise EngineError("--what jpeg needs the .jpg itself: it holds the table by which the blocks were made")
    T = np.array([[math.sqrt((1 if j == 0 else 2) / 8) * math.cos((2 * n + 1) * j * math.pi / 16) for n in range(8)] for j in range(8)], np.float32)
    cut_ = lambda a: a.reshape(a.shape[0] // 8, 8, a.shape[1] // 8, 8).swapaxes(1, 2)
    whole = lambda b: b.swapaxes(1, 2).reshape(b.shape[0] * 8, b.shape[1] * 8)
    q = np.array(im.quantization[0], np.float32).reshape(8, 8)
    z = np.array(im.convert("YCbCr"), np.float32)
    h, w = z.shape[:2]
    y = np.pad(z[..., 0], ((8, 8 + -h % 8), (8, 8 + -w % 8)), "symmetric")
    total, weight = np.zeros_like(y), np.full_like(y, 1e-6)
    H, W = y.shape
    for j in range(0, 8, 2):
        for i in range(0, 8, 2):
            s = np.s_[j:H - 8 + j, i:W - 8 + i]
            b = T @ cut_(y[s]) @ T.T
            on = np.abs(b) > 0.6 * q
            on[..., 0, 0] = True
            g = 1 / (1 + on.sum((-1, -2), keepdims=True, dtype=np.float32))   # a quiet block knows more about its place than a full one
            total[s] += whole(T.T @ (b * on) @ T * g)
            weight[s] += whole(np.broadcast_to(g, b.shape))
    was, now = T @ cut_(y) @ T.T, T @ cut_(total / weight) @ T.T
    z[..., 0] = whole(T.T @ np.clip(now, was - 0.4 * q, was + 0.4 * q) @ T)[8:8 + h, 8:8 + w]
    for i in (1, 2):   # the colours were kept at half size: they follow the edges of the brightness again
        z[..., i] = even_out(z[..., 0] / 255, z[..., i] / 255, 2, 0.0002) * 255
    b, r = z[..., 1] - 128, z[..., 2] - 128
    out = image(np.stack([z[..., 0] + 1.402 * r, z[..., 0] - 0.344136 * b - 0.714136 * r, z[..., 0] + 1.772 * b], -1) / 255)
    out.info["icc_profile"] = im.info.get("icc_profile")
    a = np.asarray(in_srgb(out), np.float32) / 255
    return TURNED.get(im.getexif().get(274, 1), lambda a: a)(a)


def quality_of(f):
    """The JPEG quality a file was saved with, from its own table; 50 when it is no JPEG."""
    q = getattr(opened(f), "quantization", None)
    if not q:
        return 50
    k = sum(q[0]) / 3689 * 100   # the sum of the standard table
    return min(100, max(1, 5000 / k if k > 100 else 100 - k / 2))


@verb("grain", "F [--by 6] [--size 1]" + MASKED, "film grain, in steps of 255; less in black and white, as on film", {"--by": NUM(6.0), "--size": NUM(1.0), "--even": YES, **MASK})
def grain(o):
    p = one(o)
    n = np.random.default_rng(11).normal(0, 1, (p.h, p.w)).astype(np.float32)
    if o.size > 1:
        n = soft(n, o.size * 0.45)
        n /= n.std()
    y = light(p.a)
    w = 1 if o.even else 0.35 + 0.65 * np.sqrt(np.clip(4 * y * (1 - y), 0, 1))
    return changed(o, p, np.clip(p.a + (n * w * o.by / 255)[..., None], 0, 1))


@verb("smooth", "F [--what areas|stairs] [--by 1]" + MASKED, "areas: flat like paint, edges stay; stairs: stepped edges of ink become soft", {"--what": {"choices": ["areas", "stairs"], "default": "areas"}, "--by": NUM(1.0), **MASK})
def smooth(o):
    p, k = one(o), cv()
    if o.what == "stairs":
        n = 4
        y = k.resize(p.a, None, fx=n, fy=n, interpolation=k.INTER_CUBIC)
        y = np.clip(soft(y, n * 0.75 * o.by), 0, 1)
        y = np.clip((y - 0.5) * 4 + 0.5, 0, 1)
        return changed(o, p, k.resize(y, (p.w, p.h), interpolation=k.INTER_AREA))
    a = p.a
    s = max(3, min(p.w, p.h) / 150)
    for _ in range(3):
        a = k.bilateralFilter(a, 0, 0.09 * o.by, s)
    return changed(o, p, np.clip(a, 0, 1))


@verb("high-pass", "F [--radius 6]", "only the fine detail on middle grey, for sharpening by overlay", {"--radius": NUM(6.0)})
def high_pass(o):
    p = one(o)
    return {"files": [give(o, np.clip(p.a - soft(p.a, o.radius) + 128 / 255, 0, 1), p.alpha, p.deep)]}


@verb("deblur", "F [--radius 1.5] [--rounds 30]" + MASKED, "takes a small known blur back (Richardson-Lucy); a strong one: image upscale", {"--radius": NUM(1.5), "--rounds": WHOLE(30), **MASK})
def deblur(o):
    p = one(o)
    if not 0.4 <= o.radius <= 8 or not 1 <= o.rounds <= 80:
        raise EngineError("--radius 0.4 to 8 (the blur's sigma in pixels), --rounds 1 to 80")
    e = math.ceil(o.radius * 6)
    y = np.pad(np.clip(light(linear(p.a)), 1e-4, 1), e, "reflect")
    x = y.copy()
    quiet = noise_of(light(p.a)) / 255
    for _ in range(o.rounds):
        r = y / np.maximum(soft(x, o.radius), 1e-5)
        r = 1 + (r - 1) * np.clip(np.abs(r - 1) / (3 * quiet + 0.004), 0, 1)   # what may be noise is not driven up
        x = np.clip(x * soft(r, o.radius), 0, 1.2)
    k = (x / y)[e:-e, e:-e, None]
    return changed(o, p, np.clip(coded(linear(p.a) * k), 0, 1))


# ---- light: blur, glow, vignette, weather
def aperture(a, r, cover=None):
    """Blur as a lens makes it: a disc, in linear light, so lamps become round lights. cover: what may take part."""
    d = disc(r).astype(np.float32)
    d /= d.sum()
    l = linear(a)
    if cover is None:
        return np.clip(coded(np.maximum(cv().filter2D(l, -1, d, borderType=cv().BORDER_REFLECT), 0)), 0, 1)
    z = cv().filter2D(l * cover[..., None], -1, d, borderType=cv().BORDER_REFLECT)
    n = cv().filter2D(cover, -1, d, borderType=cv().BORDER_REFLECT)[..., None]
    far = soft(l * cover[..., None], r * 2) / np.maximum(soft(cover, r * 2), 1e-4)[..., None]   # deep behind the figure, never seen sharp
    t = np.clip(n * 8, 0, 1)
    return np.clip(coded(np.maximum(z / np.maximum(n, 1e-4) * t + far * (1 - t), 0)), 0, 1)


@verb("backdrop", "F --mask FIGURE [--radius 14] [--edge 1]", "the background out of focus, the figure sharp, no halo; the mask from image mask or a cut-out", {"--mask": {"required": True}, "--radius": NUM(14.0), "--edge": NUM(0.7)})
def backdrop(o):
    p = one(o)
    q = take(o.mask) if Path(o.mask).is_file() else None
    m = q.alpha if q and q.alpha is not None and (q.w, q.h) == (p.w, p.h) else mask_of(o.mask, p)
    if not 1 <= o.radius <= 200:
        raise EngineError("--radius 1 to 200")
    out = 1 - cv().dilate((m > 0.02).astype(np.float32), disc(3))   # the figure's own colour never enters the blur
    if out.mean() < 0.01:
        raise EngineError("the mask covers everything: white is the figure")
    b = aperture(p.a, o.radius, out)
    s = np.maximum(soft(m, o.edge) * (m < 0.999), (m >= 0.999))[..., None] if o.edge else m[..., None]
    return {"files": [give(o, p.a * s + b * (1 - s), p.alpha, p.deep)]}


@verb("hide", "F --mask M | --box x,y,w,h [--box ...] [--what blocks|blur|black] [--size N]", "makes a face, a name or a number plate unreadable", {"--mask": {}, "--box": {"action": "append"}, "--what": {"choices": ["blocks", "blur", "black"], "default": "blocks"}, "--size": NUM()})
def hide(o):
    p, k = one(o), cv()
    m = mask_of(o.mask, p) if o.mask else np.zeros((p.h, p.w), np.float32)
    for b in o.box or []:
        x, y, w, h = boxed(b, p.w, p.h)
        m[y:y + h, x:x + w] = 1
    on = (m > 0.02).astype(np.uint8)
    if not on.any():
        raise EngineError("--mask M or --box x,y,w,h: what shall be hidden?")
    a = p.a.copy()
    _, l, st, _ = k.connectedComponentsWithStats(on, connectivity=8)
    for i, (x, y, w, h, n) in enumerate(st):
        if not i:
            continue
        s = o.size or max(8, min(w, h) / 6)   # six blocks over the short side: nobody is known by that
        q = a[y:y + h, x:x + w]
        if o.what == "black":
            z = np.zeros_like(q)
        elif o.what == "blocks":
            z = k.resize(k.resize(q, (max(1, round(w / s)), max(1, round(h / s))), interpolation=k.INTER_AREA), (w, h), interpolation=k.INTER_NEAREST)
        else:   # blocks first: a plain blur can be computed back
            z = k.resize(k.resize(q, (max(2, round(w / s)), max(2, round(h / s))), interpolation=k.INTER_AREA), (w, h), interpolation=k.INTER_CUBIC)
            z = soft(z, s * 0.5)
        a[y:y + h, x:x + w] = np.where((l[y:y + h, x:x + w] == i)[..., None], np.clip(z, 0, 1), q)
    return {"files": [give(o, a, p.alpha, p.deep)], "say": [f"{len(st) - 1} places hidden"]}


@verb("motion", "F --what line|spin|zoom [--by 20] [--angle 0] [--at x,y]" + MASKED, "blur of movement: along a line, round a point, or towards it", {"--what": {"choices": ["line", "spin", "zoom"], "default": "line"}, "--by": NUM(20.0), "--angle": NUM(0.0), "--at": {}, **MASK})
def motion(o):
    p, k = one(o), cv()
    if not 1 <= o.by <= 400:
        raise EngineError("--by 1 to 400: pixels for line, degrees for spin, percent for zoom")
    l = linear(p.a)
    if o.what == "line":
        n = math.ceil(o.by) | 1
        s = np.zeros((n * 4, n * 4), np.uint8)
        c, r = n * 2, (o.by - 1) * 2
        d = np.array([math.cos(math.radians(o.angle)), math.sin(math.radians(o.angle))])
        k.line(s, tuple(int(round(v)) for v in c - d * r), tuple(int(round(v)) for v in c + d * r), 255, 4)
        s = k.resize(s.astype(np.float32), (n, n), interpolation=k.INTER_AREA)
        z = k.filter2D(l, -1, s / s.sum(), borderType=k.BORDER_REPLICATE)
    else:
        cx, cy = numbers(o.at, 2, "--at") if o.at else (p.w / 2, p.h / 2)
        far = math.hypot(max(cx, p.w - cx), max(cy, p.h - cy))
        long = math.radians(o.by) * far if o.what == "spin" else o.by / 100 * far
        n = int(min(180, max(8, long / 2)))
        z = np.zeros_like(l)
        for t in np.linspace(-0.5, 0.5, n):
            M = k.getRotationMatrix2D((cx, cy), o.by * t if o.what == "spin" else 0, 1 if o.what == "spin" else (1 + o.by / 100) ** t)
            z += k.warpAffine(l, M, (p.w, p.h), flags=k.INTER_LINEAR, borderMode=k.BORDER_REFLECT) / n
    return changed(o, p, np.clip(coded(z), 0, 1))


@verb("miniature", "F [--at 0.55] [--band 0.2] [--radius 10] [--angle 0]", "a band of sharpness, blur above and below: the world looks like a model", {"--at": NUM(0.55), "--band": NUM(0.2), "--radius": NUM(10.0), "--angle": NUM(0.0)})
def miniature(o):
    p = one(o)
    y, x = np.mgrid[0:p.h, 0:p.w].astype(np.float32)
    t = math.radians(o.angle)
    d = np.abs((y / p.h - o.at) * math.cos(t) - (x / p.w - 0.5) * math.sin(t))
    m = np.clip((d - o.band / 2) / 0.25, 0, 1)
    a = p.a
    for r, lo in ((o.radius * 0.35, 0.0), (o.radius, 0.35)):   # two depths, so the blur grows
        a = a + (aperture(p.a, max(1, r)) - a) * np.clip((m - lo) / 0.35, 0, 1)[..., None]
    return {"files": [give(o, saturate(a, 1.15), p.alpha, p.deep)]}


@verb("vignette", "F [--by 0.3] [--at 0.5,0.5] [--size 1]", "darker towards the corners; --by below 0: brighter", {"--by": NUM(0.3), "--at": {"default": "0.5,0.5"}, "--size": NUM(1.0)})
def vignette(o):
    p, (cx, cy) = one(o), numbers(o.at, 2, "--at")
    if not -1 <= o.by <= 1:
        raise EngineError("--by -1 to 1")
    y, x = np.mgrid[0:p.h, 0:p.w].astype(np.float32)
    d = np.hypot(x / max(p.w - 1, 1) - cx, y / max(p.h - 1, 1) - cy) / (0.7071 * o.size)
    f = 1 - o.by * np.clip((d - 0.25) / 0.75, 0, 1.2) ** 2 * (3 - 2 * np.clip((d - 0.25) / 0.75, 0, 1))
    a = np.clip(p.a * f[..., None], 0, 1)
    return {"files": [give(o, a if p.deep else np.where(np.abs(f - 1)[..., None] > 1e-6, dithered(a), a), p.alpha, p.deep)]}


@verb("glow", "F [--by 0.6] [--from 170] [--radius N]" + MASKED, "bright parts shine over their edges", {"--by": NUM(0.6), "--from": {"dest": "start", "type": float, "default": 170.0}, "--radius": NUM(), **MASK})
def glow(o):
    p = one(o)
    r = o.radius or min(p.w, p.h) / 30
    top = p.a * np.clip((p.a.max(-1) * 255 - o.start) / max(255 - o.start, 1), 0, 1)[..., None]
    b = np.clip((soft(top, r) + 0.6 * soft(top, r * 2.5)) * o.by, 0, 1)
    return changed(o, p, 1 - (1 - p.a) * (1 - b))


@verb("light", "F --what leak|rays|fog|flare [--from left|right|top|bottom | --at x,y] [--color #ffb060] [--by 0.6]", "drawn light over a picture; real light of the scene: image edit by words", {"--what": {"choices": ["leak", "rays", "fog", "flare"], "required": True}, "--from": {"dest": "side", "choices": ["left", "right", "top", "bottom"], "default": "left"}, "--at": {}, "--color": {}, "--by": NUM(0.6)})
def light_(o):
    p, g = one(o), np.random.default_rng(5)
    y, x = np.mgrid[0:p.h, 0:p.w].astype(np.float32)
    u = {"left": x / p.w, "right": 1 - x / p.w, "top": y / p.h, "bottom": 1 - y / p.h}[o.side]
    c = hexa(o.color or {"leak": "#ff7a30", "rays": "#fff0c8", "fog": "#d8dee4", "flare": "#ffe6b0"}[o.what])
    cloud = lambda n: cv().resize(g.random((n, n), np.float32), (p.w, p.h), interpolation=cv().INTER_CUBIC)
    if o.what == "leak":
        m = np.clip(1 - u / 0.55, 0, 1) ** 1.6 * (0.55 + 0.6 * cloud(4))
    elif o.what == "fog":
        m = np.clip(1 - u / 0.95, 0, 1) * np.clip(0.55 + 0.5 * cloud(5) + 0.25 * (cloud(13) - 0.5), 0, 1)
    else:
        cx, cy = numbers(o.at, 2, "--at") if o.at else {"left": (0, p.h * 0.1), "right": (p.w, p.h * 0.1), "top": (p.w / 2, 0), "bottom": (p.w / 2, p.h)}[o.side]
        d, t = np.hypot(x - cx, y - cy) / math.hypot(p.w, p.h), np.arctan2(y - cy, x - cx)
        if o.what == "rays":
            row = np.interp(np.linspace(0, 1, 2048), np.linspace(0, 1, 60), g.random(60)) ** 2.2
            m = row[((t + np.pi) / (2 * np.pi) * 2047).astype(int)] * np.clip(1 - d, 0, 1) ** 2
            m = soft(m.astype(np.float32), 2)
        else:
            m = np.clip(1 - d / 0.05, 0, 1) ** 0.5 + 0.35 * np.clip(1 - d / 0.4, 0, 1) ** 3 + 0.25 * np.exp(-np.abs(y - cy) / 2.5) * np.clip(1 - d * 1.6, 0, 1)
            for k, r in ((0.6, 0.03), (1.3, 0.05), (1.7, 0.02)):   # rings on the line through the middle
                q = np.hypot(x - (cx + (p.w / 2 - cx) * k), y - (cy + (p.h / 2 - cy) * k)) / math.hypot(p.w, p.h)
                m = m + 0.12 * np.clip((r - q) / 0.004, 0, 1)
    m = np.clip(m * o.by, 0, 1)[..., None].astype(np.float32)
    a = p.a * (1 - m) + c * m if o.what == "fog" else 1 - (1 - p.a) * (1 - c * m)
    return {"files": [give(o, np.where(m > 0.002, dithered(np.clip(a, 0, 1)), p.a), p.alpha, p.deep)]}


@verb("fringe", "F [--by 3] [--glitch]" + MASKED, "red and blue part from each other, as in a cheap lens; --glitch: torn lines", {"--by": NUM(3.0), "--glitch": YES, **MASK})
def fringe(o):
    p, k = one(o), cv()
    go = lambda c, d: k.warpAffine(c, np.float32([[1, 0, d], [0, 1, 0]]), (p.w, p.h), borderMode=k.BORDER_REPLICATE)
    a = np.dstack([go(p.a[..., 0], o.by / 2), p.a[..., 1], go(p.a[..., 2], -o.by / 2)])
    if o.glitch:
        g = np.random.default_rng(3)
        for _ in range(12):
            y, h = int(g.integers(0, p.h)), int(g.integers(2, max(3, p.h // 24)))
            a[y:y + h] = np.roll(a[y:y + h], int(g.normal(0, o.by * 6)), 1)
    return changed(o, p, a)


@verb("weather", "F --what rain|snow|dust|petals|bubbles|cracks|burst [--count N] [--seed 1] [--at x,y] [--color #ffffff] [--clear x,y,w,h]", "drawn over a picture or a panel; the same seed gives the same; --clear: nothing over this box", {"--what": {"choices": ["rain", "snow", "dust", "petals", "bubbles", "cracks", "burst"], "required": True}, "--count": WHOLE(0), "--seed": WHOLE(1), "--at": {}, "--color": {}, "--clear": {"action": "append"}, "--angle": NUM(100.0), "--mix": NUM(0.85)})
def weather(o):
    p, k, g, u = one(o), cv(), np.random.default_rng(o.seed), 1.0
    n = o.count or {"rain": 220, "snow": 260, "dust": 400, "petals": 40, "bubbles": 30, "cracks": 9, "burst": 60}[o.what]
    if not 0 < n <= 20000:
        raise EngineError("--count 1 to 20000")
    u = min(p.w, p.h) / 720
    z = 2 if p.w * p.h < 9e6 else 1   # drawn twice as large
    m = np.zeros((p.h * z, p.w * z), np.uint8)
    q = lambda x, y: (int(round(x * z * 16)), int(round(y * z * 16)))
    wide = lambda w: max(1, round(w * u * z))
    line = lambda a, b, v, w: k.line(m, q(*a), q(*b), int(v), wide(w), k.LINE_AA, 4)
    cx, cy = numbers(o.at, 2, "--at") if o.at else (p.w / 2, p.h / 2)
    xs, ys, d = g.random(n) * p.w * 1.1 - p.w * 0.05, g.random(n) * p.h, g.random(n)   # d: how near
    for x, y, f in zip(xs, ys, d):
        if o.what == "rain":
            t, l = math.radians(o.angle + g.normal(0, 1)), (18 + 50 * f) * u
            line((x, y), (x + l * math.cos(t), y + l * math.sin(t)), 90 + 150 * f, 0.6 + 1.2 * f)
        elif o.what in ("snow", "dust"):
            r = (1.2 + 5 * f ** 3 if o.what == "snow" else 0.5 + 1.6 * f ** 2) * u
            k.circle(m, q(x, y), max(8, int(r * z * 16)), int(110 + 145 * f), -1, k.LINE_AA, 4)
        elif o.what == "petals":
            s, a = (6 + 12 * f) * u, g.random() * 360
            k.ellipse(m, q(x, y), (int(s * z * 16), int(s * (0.35 + 0.35 * g.random()) * z * 16)), a, 0, 360, int(150 + 105 * f), -1, k.LINE_AA, 4)
        elif o.what == "bubbles":
            r = (5 + 26 * f ** 2) * u
            k.circle(m, q(x, y), int(r * z * 16), 200, wide(1.4), k.LINE_AA, 4)
            k.ellipse(m, q(x - r * 0.35, y - r * 0.35), (int(r * 0.28 * z * 16), int(r * 0.14 * z * 16)), -45, 0, 360, 255, -1, k.LINE_AA, 4)
        elif o.what == "burst":
            t, far = g.random() * 2 * math.pi, math.hypot(p.w, p.h)
            r = min(p.w, p.h) * (0.3 + 0.12 * f)
            w = (0.004 + 0.012 * f)
            pts = np.array([q(cx + r * math.cos(t), cy + r * math.sin(t)), q(cx + far * math.cos(t - w), cy + far * math.sin(t - w)), q(cx + far * math.cos(t + w), cy + far * math.sin(t + w))])
            k.fillPoly(m, [pts], 255, k.LINE_AA, 4)
        else:   # cracks run out from one point, bend and fork
            paths = [(cx, cy, 2 * math.pi * f, 5.0, min(p.w, p.h) * (0.25 + 0.3 * g.random()))]
            while paths:
                x0, y0, t, w, left = paths.pop()
                while left > 0 and w > 0.6:
                    l = (8 + 22 * g.random()) * u
                    t += g.normal(0, 0.35)
                    x1, y1 = x0 + l * math.cos(t), y0 + l * math.sin(t)
                    line((x0, y0), (x1, y1), 255, w)
                    if g.random() < 0.18 and len(paths) < 6:
                        paths.append((x1, y1, t + g.choice((-0.8, 0.8)), w * 0.6, left * 0.5))
                    x0, y0, left, w = x1, y1, left - l, w * 0.94
    m = k.resize(m, (p.w, p.h), interpolation=k.INTER_AREA).astype(np.float32) / 255 * o.mix
    for b in o.clear or []:
        x, y, w, h = boxed(b, p.w, p.h, "--clear")
        e = 1 - np.zeros_like(m)
        e[y:y + h, x:x + w] = 0
        m *= np.minimum(np.clip(soft(e, 6 * u) * 2 - 1, 0, 1), e)
    c = hexa(o.color or {"petals": "#ffc4d4", "cracks": "#101014", "burst": "#101014"}.get(o.what, "#ffffff"))
    q = lay(p, c, m, 0, 0)
    return {"files": [give(o, q.a, q.alpha, p.deep)], "say": [f"{n} drawn, {(m > 0.05).mean():.1%} of the picture"]}


# ---- repair: spots, copies, eyes, skin
@verb("heal", "F --mask M | --at \"x,y x,y\" [--radius 6]", "spots, scratches and wires away from what is around them; large things: image remove", {"--mask": {}, "--at": {}, "--radius": NUM(6.0)})
def heal(o):
    p, k = one(o), cv()
    m = (mask_of(o.mask, p) > 0.1).astype(np.uint8) if o.mask else np.zeros((p.h, p.w), np.uint8)
    for x, y in points(o.at, None, "--at") if o.at else []:
        k.circle(m, (round(float(x)), round(float(y))), max(1, round(o.radius)), 1, -1)
    if not m.any():
        raise EngineError("--mask M or --at x,y: where is the spot?")
    if m.mean() > 0.2:
        raise EngineError("more than a fifth of the picture: that is no spot, take image inpaint")
    m = k.dilate(m, disc(1))
    b = k.inpaint(eight(p.a)[..., ::-1].copy(), m, max(3, round(o.radius)), k.INPAINT_TELEA)[..., ::-1].astype(np.float32) / 255
    ring = (k.dilate(m, disc(8)) - m) > 0
    y = light(p.a)
    s = float((y - k.medianBlur(y, 3))[ring].std()) if ring.any() else 0
    b = b + np.random.default_rng(2).normal(0, s * 1.15, m.shape)[..., None].astype(np.float32)   # the grain of the ground, or the place looks licked
    return {"files": [give(o, np.where(m[..., None] > 0, np.clip(b, 0, 1), p.a), p.alpha, p.deep)], "say": [f"{int(m.sum())} pixels mended"]}


@verb("clone", "F --from x,y --to x,y [--radius 40] [--fit]", "copies a place over another with a soft edge; --fit: takes the light of the new place", {"--from": {"dest": "start", "required": True}, "--to": {"required": True}, "--radius": NUM(40.0), "--fit": YES})
def clone(o):
    p = one(o)
    (sx, sy), (tx, ty), r = numbers(o.start, 2, "--from"), numbers(o.to, 2, "--to"), o.radius
    for x, y in ((sx, sy), (tx, ty)):
        if not (r <= x < p.w - r and r <= y < p.h - r):
            raise EngineError(f"the circle of {r:g} round {x:g},{y:g} hangs over the edge")
    y, x = np.mgrid[0:p.h, 0:p.w].astype(np.float32)
    d = np.hypot(x - tx, y - ty)
    m = np.clip((r - d) / (r * 0.3), 0, 1)
    src = np.roll(p.a, (round(ty - sy), round(tx - sx)), (0, 1))
    if o.fit:   # the difference along the rim, carried softly inwards
        rim = ((d > r * 0.8) & (d < r)).astype(np.float32)
        diff = soft((p.a - src) * rim[..., None], r * 0.5) / np.maximum(soft(rim, r * 0.5), 1e-5)[..., None]
        src = np.clip(src + diff, 0, 1)
    return {"files": [give(o, p.a + (src - p.a) * m[..., None], p.alpha, p.deep)]}


@verb("red-eye", "F [--at \"x,y x,y\"] [--radius N]", "red pupils become dark; without --at the eyes of all faces are found", {"--at": {}, "--radius": NUM()})
def red_eye(o):
    p, eyes = one(o), []
    if o.at:
        eyes = [(x, y, o.radius or min(p.w, p.h) / 30) for x, y in points(o.at, None, "--at")]
    else:
        for f in found_faces(p):
            r = o.radius or math.hypot(f[6] - f[4], f[7] - f[5]) * 0.22
            eyes += [(f[4], f[5], r), (f[6], f[7], r)]
    if not eyes:
        raise EngineError("no face found: give the pupils with --at \"x,y x,y\"")
    a, n = p.a.copy(), 0
    y, x = np.mgrid[0:p.h, 0:p.w].astype(np.float32)
    for ex, ey, r in eyes:
        gb = a[..., 1:].mean(-1)
        m = np.clip((a[..., 0] - gb * 1.4 - 0.05) / 0.08, 0, 1) * np.clip((r - np.hypot(x - ex, y - ey)) / (r * 0.2), 0, 1)
        n += int((m > 0.5).sum())
        m = np.clip(soft(m.astype(np.float32), 0.6), 0, 1)
        a[..., 0] += (gb - a[..., 0]) * m
    return {"files": [give(o, a, p.alpha, p.deep)], "say": [f"{len(eyes)} eyes, {n} red pixels"]}


def found_faces(p):
    """YuNet's rows: x, y, w, h, then the points right eye, left eye, nose, corners of the mouth; the small model runs on the processor."""
    import engine
    f = engine.BASE / "models" / "faces" / "face_detection_yunet_2023mar.onnx"
    if not f.is_file():
        raise EngineError("the face model is missing: fetch.py")
    s = min(1.0, 1280 / max(p.w, p.h))
    im = eight(scaled(p.a, p.w * s, p.h * s))[..., ::-1].copy()
    _, got = cv().FaceDetectorYN.create(str(f), "", im.shape[1::-1], 0.8).detect(im)
    return [[float(v) / s for v in r[:14]] for r in (got if got is not None else [])]


@verb("skin", "F [--mask FACE] [--by 0.6]", "evens out skin, the pores stay; eyes, brows and mouth are left alone; without a mask the faces are found", {"--mask": {}, "--by": NUM(0.6)})
def skin(o):
    p = one(o)
    y, x = np.mgrid[0:p.h, 0:p.w].astype(np.float32)
    try:
        fs = found_faces(p)
    except EngineError:
        if not o.mask:
            raise
        fs = []
    if o.mask:
        m = mask_of(o.mask, p, 2)
    else:
        if not fs:
            raise EngineError("no face found: give --mask")
        m = np.zeros((p.h, p.w), np.float32)
        for f in fs:
            m = np.maximum(m, np.clip((1 - np.hypot((x - f[0] - f[2] / 2) / (f[2] * 0.52), (y - f[1] - f[3] / 2) / (f[3] * 0.52))) / 0.15, 0, 1))
        l = lab(p.a)
        on = m > 0.5
        mid = np.median(l[on], 0)
        m = m * np.clip(1.6 - np.hypot(l[..., 1] - mid[1], l[..., 2] - mid[2]) / 14, 0, 1)   # hair and cloth have another colour
    for f in fs:
        e = math.hypot(f[6] - f[4], f[7] - f[5])
        for ex, ey, rx, ry in ((f[4], f[5] - e * 0.08, 0.34, 0.27), (f[6], f[7] - e * 0.08, 0.34, 0.27), ((f[10] + f[12]) / 2, (f[11] + f[13]) / 2, 0.5, 0.26)):
            m = m * np.clip((np.hypot((x - ex) / (rx * e), (y - ey) / (ry * e)) - 1) / 0.25, 0, 1)
    s = max(3, (fs[0][2] if fs else math.sqrt(max(m.sum(), 1))) / 22)
    fine = p.a - soft(p.a, s / 3)   # pores and hairs
    base = np.dstack([even_out(light(p.a), p.a[..., i], round(s * 1.6), 0.0035) for i in range(3)])
    return {"files": [give(o, np.clip(p.a + (np.clip(soft(base, s / 3) + fine, 0, 1) - p.a) * (m * min(max(o.by, 0), 1))[..., None], 0, 1), p.alpha, p.deep)], "say": [f"{(m > 0.5).mean():.1%} of the picture is skin"]}


# ---- masks: white is chosen
def mask_out(o, m, what="covers"):
    m = np.clip(m, 0, 1).astype(np.float32)
    if m.max() <= 0:
        raise EngineError("nothing is chosen: the mask would be empty")
    return {"files": [give(o, np.repeat(m[..., None], 3, 2))], "say": [f"mask {what} {(m > 0.5).mean():.1%} of the picture"]}


@verb("mask-draw", "F|--size WxH --box x,y,w,h | --ellipse x,y,w,h | --points \"x,y ...\" | --fade top|bottom|left|right|out [--soft N]", "a mask by numbers: box, ellipse, any outline, or a soft run", {"--size": {}, "--box": {"action": "append"}, "--ellipse": {"action": "append"}, "--points": {"action": "append"}, "--fade": {"choices": ["top", "bottom", "left", "right", "out"]}, "--soft": NUM(0.0)})
def mask_draw(o):
    W, H = sized(o.size) if o.size else (lambda p: (p.w, p.h))(one(o))
    m, k = np.zeros((H, W), np.uint8), cv()
    for b in o.box or []:
        x, y, w, h = boxed(b, W, H)
        m[y:y + h, x:x + w] = 255
    gy, gx = np.mgrid[0:H, 0:W].astype(np.float32) + 0.5
    for b in o.ellipse or []:
        x, y, w, h = numbers(b, 4, "--ellipse")
        if min(w, h) <= 0:
            raise EngineError("--ellipse x,y,w,h with width and height above 0")
        dx, dy = (gx - x - w / 2) / (w / 2), (gy - y - h / 2) / (h / 2)
        f = np.hypot(dx, dy)
        m = np.maximum(m, eight(np.clip(0.5 - (f - 1) * f / np.maximum(np.hypot(dx / (w / 2), dy / (h / 2)), 1e-6), 0, 1)))
    for q in o.points or []:
        q = points(q, None, "--points")
        if len(q) < 3:
            raise EngineError("--points: three or more")
        z = np.zeros((H * 4, W * 4), np.uint8)
        k.fillPoly(z, [np.rint(q * 64 - 8).astype(np.int32)], 255, k.LINE_8, 4)
        m = np.maximum(m, k.resize(z, (W, H), interpolation=k.INTER_AREA))
    m = soft(m.astype(np.float32) / 255, o.soft)
    if o.fade:
        y, x = np.mgrid[0:H, 0:W].astype(np.float32)
        f = {"top": 1 - y / (H - 1), "bottom": y / (H - 1), "left": 1 - x / (W - 1), "right": x / (W - 1), "out": np.clip(np.hypot(x / (W - 1) - 0.5, y / (H - 1) - 0.5) / 0.7071, 0, 1)}[o.fade]
        m = m * f if m.any() else f
    return mask_out(o, m)


@verb("mask-colour", "F --color #c83232 | --at x,y [--limit 12] [--near] [--soft 0]", "chooses by colour, or the colour at a point; --near: only what hangs together with it (magic wand)", {"--color": {}, "--at": {}, "--limit": NUM(12.0), "--near": YES, "--soft": NUM(0.0)})
def mask_colour(o):
    p = one(o)
    l = lab(p.a)
    if o.at:
        x, y = (round(v) for v in numbers(o.at, 2, "--at"))
        if not (0 <= x < p.w and 0 <= y < p.h):
            raise EngineError("--at lies outside the picture")
        c = np.median(l[max(0, y - 1):y + 2, max(0, x - 1):x + 2].reshape(-1, 3), 0)
    elif o.color:
        c = lab(hexa(o.color)[None, None])[0, 0]
    else:
        raise EngineError("--color #c83232, or --at x,y")
    d = np.sqrt((((l - c) * (0.7, 1, 1)) ** 2).sum(-1))   # shade counts a little less than colour
    m = np.clip((o.limit - d) / max(o.limit * 0.12, 0.5) + 0.5, 0, 1)
    if o.near:
        if not o.at:
            raise EngineError("--near needs --at x,y")
        _, n = cv().connectedComponents((m > 0.3).astype(np.uint8), connectivity=4)
        m = m * (n == n[y, x])
    if p.alpha is not None:
        m = m * p.alpha
    return mask_out(o, soft(m.astype(np.float32), o.soft))


@verb("mask-tone", "F [--from 180] [--to 255] [--fade 20]", "chooses by brightness: lights, shadows, middle tones, with soft ends", {"--from": {"dest": "start", "type": float, "default": 180.0}, "--to": NUM(255.0), "--fade": NUM(20.0)})
def mask_tone(o):
    if not 0 <= o.start < o.to <= 255 or o.fade < 0:
        raise EngineError("--from below --to, both 0 to 255")
    y = light(one(o).a) * 255
    f = max(o.fade, 1e-3)
    return mask_out(o, np.minimum(np.clip((y - o.start) / f + 1, 0, 1) if o.start > 0 else 1, np.clip((o.to - y) / f + 1, 0, 1) if o.to < 255 else 1) * np.ones_like(y))


def far_in(on):
    """Distance to the border of a mask: above 0 inside, below 0 outside, 0 on the line between two pixels."""
    k, b = cv(), on.astype(np.uint8)
    return k.distanceTransform(b, k.DIST_L2, 5) - k.distanceTransform(1 - b, k.DIST_L2, 5) - np.where(on, 0.5, -0.5)


@verb("mask-edit", "M [--grow 10] [--shrink 3] [--fill-holes] [--least 200] [--soft 4] [--invert]", "grows, shrinks, fills holes, drops crumbs, softens, inverts a mask, in this order", {"--grow": NUM(0.0), "--shrink": NUM(0.0), "--fill-holes": YES, "--least": WHOLE(0), "--soft": NUM(0.0), "--invert": YES})
def mask_edit(o):
    p, k = one(o), cv()
    m = light(p.a)
    if min(o.grow, o.shrink, o.soft, o.least) < 0:
        raise EngineError("numbers from 0")
    if o.fill_holes or o.least:
        on = (m > 0.5).astype(np.uint8)
        if o.fill_holes:
            _, l, st, _ = k.connectedComponentsWithStats(np.pad(1 - on, 1, constant_values=1), connectivity=4)
            hole = (l != l[0, 0])[1:-1, 1:-1] & (on == 0)
            m, on = np.where(hole, 1, m), on | hole
        if o.least:
            _, l, st, _ = k.connectedComponentsWithStats(on.astype(np.uint8), connectivity=8)
            ok = st[:, 4] >= o.least
            ok[0] = True
            m = np.where(k.dilate((~ok[l]).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0, 0, m)
    if o.grow or o.shrink:
        e = math.ceil(o.grow + o.shrink) + 2
        d = far_in(np.pad(m, e, "edge") > 0.5) + o.grow - o.shrink
        m = np.clip(d + 0.5, 0, 1)[e:-e, e:-e]
    if o.soft:
        n = (2 * round(o.soft / 4) + 1,) * 2   # two passes: a ramp as wide as asked, without a kink
        m = cv().blur(cv().blur(np.asarray(m, np.float32), n), n)
    return mask_out(o, 1 - m if o.invert else m)


@verb("mask-join", "A B [--way add|subtract|cross|either]", "joins two masks, takes B out of A, keeps what both have, or what only one has", {"--way": {"choices": ["add", "subtract", "cross", "either"], "default": "add"}})
def mask_join(o):
    a, b = one(o, 2)
    if (a.w, a.h) != (b.w, b.h):
        raise EngineError(f"masks of one size: {a.w}x{a.h} and {b.w}x{b.h}")
    a, b = light(a.a), light(b.a)
    return mask_out(o, {"add": lambda: np.maximum(a, b), "subtract": lambda: np.minimum(a, 1 - b), "cross": lambda: np.minimum(a, b), "either": lambda: np.abs(a - b)}[o.way]())


def own_edge(a, m, r=2):
    """Colours of the soft edge taken from inside the figure, so nothing of the old background is left on the rim."""
    k = cv()
    core = (m > 0.98).astype(np.uint8)
    core = np.where(k.erode(core, disc(1)) > 0, 1, 0).astype(np.uint8) if core.any() else (m > 0.6).astype(np.uint8)
    if not core.any():
        return a
    _, near = k.distanceTransformWithLabels(1 - core, k.DIST_L2, 5, labelType=k.DIST_LABEL_PIXEL)
    ys, xs = np.nonzero(core)
    at = np.zeros(near.max() + 1, int)
    at[near[ys, xs]] = np.arange(len(ys))
    i = at[near]
    c = a[ys[i], xs[i]]
    c = soft(c, 1.0)
    return np.where(((core == 0) & (m > 0))[..., None], c, a)


@verb("cut-by", "F --mask M [--edge 0.5] [--trim]", "cuts one thing out by its mask, clear ground, no rim of the old one", {"--mask": {"required": True}, "--edge": NUM(0.5), "--trim": YES})
def cut_by(o):
    p = one(o)
    m = mask_of(o.mask, p, o.edge) * (1 if p.alpha is None else p.alpha)
    if (m > 0.5).sum() < 4:
        raise EngineError("the mask is empty")
    a = own_edge(p.a, m)
    if o.trim:
        ys, xs = np.nonzero(m.max(1) > 0.004)[0], np.nonzero(m.max(0) > 0.004)[0]
        s = slice(ys[0], ys[-1] + 1), slice(xs[0], xs[-1] + 1)
        a, m = a[s], m[s]
    return {"files": [give(o, a, m, p.deep)], "say": [f"figure covers {(m > 0.5).mean():.1%}"]}


@verb("key", "F [--color #00b140] [--limit 0.35] [--soft 0.25]", "a green or blue screen becomes clear, its glow on the figure goes too; without --color: the colour of the corners", {"--color": {}, "--limit": NUM(0.35), "--soft": NUM(0.25)})
def key(o):
    p = one(o)
    e = max(2, min(p.w, p.h) // 50)
    c = hexa(o.color) if o.color else np.median(np.concatenate([p.a[:e, :e], p.a[:e, -e:]]).reshape(-1, 3), 0)
    i = int(np.argmax(c))
    rest = [k for k in range(3) if k != i]
    much = lambda a: a[..., i] - a[..., rest].max(-1)   # how far the screen's colour stands above the other two
    full = float(much(c[None])[0])
    if full < 0.15 or i == 0:
        raise EngineError(f"{hexed(c)} is no green or blue screen: image mask-colour, or image cutout")
    d = much(p.a) / full
    m = np.clip((1 - o.limit - d) / max(o.soft, 0.02), 0, 1)
    m = np.where(d < 1 - o.limit - o.soft, 1, m).astype(np.float32)
    a = p.a - (c * (1 - m[..., None]))
    a = np.where(m[..., None] > 0.02, a / np.maximum(m, 0.02)[..., None], 0)
    a[..., i] = np.minimum(a[..., i], a[..., rest].mean(-1) * 0.5 + a[..., rest].max(-1) * 0.5) * (much(p.a) > 0) + a[..., i] * (much(p.a) <= 0)
    if m.min() > 0.5:
        raise EngineError(f"nothing in the picture has the colour {hexed(c)}")
    return {"files": [give(o, np.clip(a, 0, 1), m if p.alpha is None else m * p.alpha, p.deep)], "say": [f"screen {hexed(c)}, {(m < 0.02).mean():.1%} clear"]}


@verb("to-clear", "F [--color #ffffff] [--ink #101010]", "one colour becomes clear and half tones half clear: ink off white paper; --ink: all lines in one colour", {"--color": {"default": "#ffffff"}, "--ink": {}})
def to_clear(o):
    p, c = one(o), hexa(o.color)
    if o.ink:
        m = np.clip(1 - light(p.a) / max(float(light(c)), 0.05), 0, 1)
        a = np.broadcast_to(hexa(o.ink), p.a.shape)
    else:   # as little cover as gives the same picture on that colour
        d = p.a - c
        m = np.clip(np.where(d > 0, d / np.maximum(1 - c, 1e-6), -d / np.maximum(c, 1e-6)), 0, 1).max(-1)
        a = np.clip(np.where(m[..., None] > 0, c + d / np.maximum(m, 1e-6)[..., None], 0), 0, 1)
    if m.max() < 0.02:
        raise EngineError(f"the whole picture is {o.color}")
    return {"files": [give(o, a, m.astype(np.float32) if p.alpha is None else m * p.alpha, p.deep)], "say": [f"{(m < 0.01).mean():.1%} clear"]}


@verb("defringe", "F [--by 1]", "takes the rim of the old background off a cut-out; --by: pixels cut from the edge", {"--by": NUM(1.0)})
def defringe(o):
    p = one(o)
    if p.alpha is None or p.alpha.min() > 0.99:
        raise EngineError("a cut-out with clear ground is needed")
    m = p.alpha
    if o.by > 0:   # as much softness as before, only further in
        m = np.minimum(m, np.clip(far_in(np.pad(m > 0.5, 8))[8:-8, 8:-8] - o.by + 0.5, 0, 1))
    a = own_edge(p.a, np.where(far_in(np.pad(p.alpha > 0.5, 8))[8:-8, 8:-8] > 2.5 + o.by, m, np.minimum(m, 0.9)))
    return {"files": [give(o, a, m, p.deep)]}


# ---- lines: ink, weight, flats, tones
def ink_of(p):
    """How dark each point is, 0 to 1; clear ground is paper."""
    a = p.a if p.alpha is None else p.a * p.alpha[..., None] + 1 - p.alpha[..., None]
    return 1 - light(a)


def ink_out(o, m, *say, tail=""):
    return {"files": [give(o, np.repeat(np.clip(1 - m, 0, 1)[..., None], 3, 2), None, False, tail)], "say": list(say)}


def crest(a, s, least):
    """Where the change over all planes is greatest: lines one pixel wide, never two for one edge."""
    k = cv()
    a = soft(np.asarray(a, np.float32), s)
    gx = np.dstack([k.Sobel(a[..., i], k.CV_32F, 1, 0, scale=s / 8) for i in range(a.shape[2])])
    gy = np.dstack([k.Sobel(a[..., i], k.CV_32F, 0, 1, scale=s / 8) for i in range(a.shape[2])])
    e, f, g = (gx * gx).sum(-1), (gx * gy).sum(-1), (gy * gy).sum(-1)
    much = np.sqrt((e + g + np.sqrt((e - g) ** 2 + 4 * f * f)) / 2)
    way = 0.5 * np.arctan2(2 * f, e - g)
    y, x = np.mgrid[:a.shape[0], :a.shape[1]].astype(np.float32)
    dx, dy = np.cos(way).astype(np.float32), np.sin(way).astype(np.float32)
    side = [k.remap(much, x + n * dx, y + n * dy, k.INTER_LINEAR, borderMode=k.BORDER_REPLICATE) for n in (-1, 1)]
    return (much > least) & (much >= side[0]) & (much > side[1])


@verb("lines", "F [--from drawing|photo] [--by 1] [--weight 1] [--least 12] [--hard]", "clean black lines on white: ink out of a scan or drawing, outlines out of a photo or painting", {"--from": {"dest": "start", "choices": ["drawing", "photo"], "default": "drawing"}, "--by": NUM(1.0), "--weight": NUM(1.0), "--least": WHOLE(12), "--hard": YES})
def lines(o):
    p, k = one(o), cv()
    u = max(1.0, min(p.w, p.h) / 1000)
    if o.start == "drawing":   # the paper and its shadows go out by division, greys of a wash too
        g = np.asarray(1 - ink_of(p), np.float32)
        r = round(9 * u) | 1
        paper = soft(k.dilate(g, np.ones((r, r), np.uint8)), r / 3)
        d = 1 - np.clip(g / np.maximum(paper, 0.05), 0, 1)
        t = max(0.12, k.threshold(eight(d[d > 0.06]), 0, 255, k.THRESH_OTSU)[0] / 255 * 0.9 if (d > 0.06).sum() > 50 else 0.3) / o.by
        m = np.clip((d - t) / 0.12 + 0.5, 0, 1)
    else:   # the edge of every colour, as one line on its darker side
        l = lab(np.asarray(k.bilateralFilter(soft(p.a, 0.6 * u), 0, 0.12, 3 * u), np.float32)) / 100
        s = 1.1 * u * o.weight
        d = soft(l[..., 0], s * 1.6) - soft(l[..., 0], s)
        t = max(0.008, float(np.quantile(np.maximum(d, 0), 0.90)) * 0.6, 3.2 * float(np.median(np.abs(d)))) / o.by
        m = np.clip((d - t) / (t * 0.5) + 0.5, 0, 1).astype(np.float32)
        c = crest(l[..., 1:], s * 1.3, 0.02 / o.by)   # colour draws only where brightness shows no edge, or every line comes twice
        _, q, st, _ = k.connectedComponentsWithStats((m > 0.5).astype(np.uint8), connectivity=8)
        whole = np.maximum(st[:, 2], st[:, 3]) >= 25 * u   # crumbs of a weak edge do not hold the colour back
        whole[0] = False
        near = k.dilate(whole[q].astype(np.uint8), disc(2.5 * s)) > 0
        m = np.where((k.dilate(c.astype(np.uint8), disc(4 * s)) > 0) & ~near, 0, m)
        if (c & ~near).any():
            m = np.maximum(m, np.clip(s + 0.5 - k.distanceTransform((~(c & ~near)).astype(np.uint8), k.DIST_L2, 5), 0, 1))
    on = (m > 0.4).astype(np.uint8)
    _, q, st, _ = k.connectedComponentsWithStats(on, connectivity=8)
    ok = np.maximum(st[:, 2], st[:, 3]) >= o.least * u   # crumbs go, short strokes stay
    ok[0] = False
    m = m * k.dilate(ok[q].astype(np.uint8), np.ones((3, 3), np.uint8))
    if o.start == "drawing" and o.weight != 1:
        m = heavier(m, (o.weight - 1) * 2 * u)
    if o.hard:
        m = (m > 0.5).astype(np.float32)
    if m.max() < 0.5:
        raise EngineError("no line found: --by 2 finds weaker ones")
    return ink_out(o, m, f"{(m > 0.5).mean():.1%} ink")


def heavier(m, by):
    """Ink wider (or thinner) by so many pixels in all; a line never breaks, its middle stays."""
    k, n = cv(), 4
    e = math.ceil(abs(by)) + 2
    big = k.resize(np.pad(m, e, "edge"), None, fx=n, fy=n, interpolation=k.INTER_CUBIC) > 0.5
    d = far_in(big) / n
    out = np.clip((d + by / 2) * n + 0.5, 0, 1)
    if by < 0:   # the ridge: where no neighbour lies deeper
        ridge = big & (d >= k.dilate(d.astype(np.float32), np.ones((3, 3), np.uint8)) - 0.05)
        ridge = k.dilate(ridge.astype(np.float32), disc(1)) * (d <= abs(by) / 2 + 0.75)
        out = np.maximum(out, ridge * big)
    return k.resize(out.astype(np.float32), (m.shape[1] + 2 * e, m.shape[0] + 2 * e), interpolation=k.INTER_AREA)[e:-e, e:-e]


@verb("line-weight", "F --by 2", "ink lines thicker by so many pixels, or thinner (--by=-1); they never break", {"--by": {"type": float, "required": True}})
def line_weight(o):
    p = one(o)
    if not -20 <= o.by <= 40 or not o.by:
        raise EngineError("--by -20 to 40 pixels, not 0")
    m = heavier(np.asarray(ink_of(p), np.float32), o.by)
    if p.alpha is not None and p.alpha.min() < 0.5:
        return {"files": [give(o, np.zeros((p.h, p.w, 3), np.float32), m)]}
    return ink_out(o, m)


@verb("line-colour", "F [--by 0.5] [--color #6a3b2a] [--limit 90]", "black lines take a darker tone of the area beside them, or one colour", {"--by": NUM(0.5), "--color": {}, "--limit": NUM(90.0)})
def line_colour(o):
    p, k = one(o), cv()
    m = np.clip((o.limit / 255 - light(p.a)) / (o.limit / 255) * 1.4, 0, 1)
    sat = p.a.max(-1) - p.a.min(-1)
    m = m * np.clip(1.5 - sat / 0.25, 0, 1)
    if m.max() < 0.3:
        raise EngineError("no black line found: --limit higher")
    free = (k.dilate((m > 0.02).astype(np.uint8), disc(2)) == 0).astype(np.uint8)
    if not free.any():
        raise EngineError("nothing but ink in this picture")
    _, near = k.distanceTransformWithLabels(1 - free, k.DIST_L2, 5, labelType=k.DIST_LABEL_PIXEL)
    ys, xs = np.nonzero(free)
    at = np.zeros(near.max() + 1, int)
    at[near[ys, xs]] = np.arange(len(ys))
    side = p.a[ys[at[near]], xs[at[near]]]   # the flat colour beside the line
    tone = hexa(o.color) * np.ones_like(side) if o.color else saturate(soft(side, 1) * o.by, 1.2)
    w = k.dilate((m > 0.02).astype(np.float32), disc(1))[..., None]
    cover = np.clip(1 - light(p.a) / np.maximum(light(side), 0.05), 0, 1)
    cover = np.clip(cover / max(float(np.quantile(cover[m > 0.5], 0.7)), 0.3), 0, 1)[..., None]
    return {"files": [give(o, np.where(w > 0, side * (1 - cover) + tone * cover, p.a), p.alpha, p.deep)]}


def areas_of(ink, gap, least):
    """A number for every closed area of a drawing, also under the lines; gaps in the lines up to `gap` pixels count as closed. Large balls first, then smaller ones into the corners."""
    k = cv()
    wall = (ink > 0.35).astype(np.uint8)
    d = k.distanceTransform(1 - wall, k.DIST_L2, 5)
    n, out = 0, np.zeros(wall.shape, np.int32)
    r = gap / 2 + 1
    steps = [r]
    while steps[-1] > 1.2:
        steps.append(steps[-1] / 2)
    for i, r in enumerate(steps):
        free = ((d > r) & (out == 0)).astype(np.uint8)
        c, l, st, _ = k.connectedComponentsWithStats(free, connectivity=4)
        ok = st[:, 4] >= (least if i == 0 else max(least, 6 * gap))   # what opens only for a small ball must be a real area, not the seam of a large one
        ok[0] = False
        new = np.cumsum(ok) * ok
        out = np.where(ok[l] & (free > 0), new[l] + n, out)
        n += int(ok.sum())
        if n:
            out = grown(out, wall, r + 1.5)
    return (grown(out, None, 1e9) if n else out), n


def grown(l, wall, by):
    """Numbers grow into empty places up to `by` pixels, not over a wall."""
    k = cv()
    dist, near = k.distanceTransformWithLabels((l == 0).astype(np.uint8), k.DIST_L2, 5, labelType=k.DIST_LABEL_PIXEL)
    ys, xs = np.nonzero(l)
    at = np.zeros(near.max() + 1, np.int32)
    at[near[ys, xs]] = l[ys, xs]
    on = (l == 0) & (dist <= by)
    if wall is not None:
        on &= wall == 0
    return np.where(on, at[near], l)


@verb("flats", "F [--gap 6] [--least 60] [--colors #f2c9a0,#30507a,...]", "every closed area of a line drawing gets its own flat colour, small gaps are closed; also <out>-flats.png without lines", {"--gap": NUM(6.0), "--least": WHOLE(60), "--colors": {}})
def flats(o):
    p = one(o)
    if not 0 <= o.gap <= 60:
        raise EngineError("--gap 0 to 60 pixels")
    ink = np.asarray(ink_of(p), np.float32)
    l, n = areas_of(ink, o.gap, o.least)
    if not n:
        raise EngineError("no closed area: a line drawing on white is needed (image lines makes one)")
    given = colours(o.colors) if o.colors else []
    order = np.argsort(-np.bincount(l.ravel(), minlength=n + 1)[1:])
    c = np.ones((n + 1, 3), np.float32)
    for i, j in enumerate(order):   # the golden angle: neighbours in the list never look alike
        c[j + 1] = given[i % len(given)] if given else cv().cvtColor(np.float32([[[(i * 137.508) % 360, 0.28 + 0.12 * (i % 3), 0.96 - 0.07 * (i // 12 % 4)]]]), cv().COLOR_HSV2RGB)[0, 0]
    if not given and n < 200:   # no two the same after rounding
        c[1:] = np.clip(c[1:] - (np.arange(n) % 4)[:, None] / 255, 0, 1)
    f = c[l]
    return {"files": [give(o, f * (1 - ink[..., None])), give(o, f, tail="-flats")], "say": [f"{n} areas"]}


@verb("fill", "F --at x,y --color #30507a [--gap 4] [--limit 30]", "paint bucket: fills the area at a point up to the lines, also when they have small gaps", {"--at": {"required": True}, "--color": {"required": True}, "--gap": NUM(4.0), "--limit": NUM(30.0)})
def fill(o):
    p, k = one(o), cv()
    x, y = (round(v) for v in numbers(o.at, 2, "--at"))
    if not (0 <= x < p.w and 0 <= y < p.h):
        raise EngineError("--at lies outside the picture")
    was = np.median(p.a[max(0, y - 1):y + 2, max(0, x - 1):x + 2].reshape(-1, 3), 0)
    like = (np.abs(p.a - was).max(-1) * 255 <= o.limit).astype(np.uint8)
    r = o.gap / 2 + 0.6 if o.gap else 0
    d = k.distanceTransform(like, k.DIST_L2, 5)
    while r > 0.5 and d[y, x] <= r:   # a narrow place: a smaller ball
        r /= 2
    _, l = k.connectedComponents((d > r).astype(np.uint8), connectivity=4)
    if not l[y, x]:
        raise EngineError("that point lies on a line")
    on = (l == l[y, x]).astype(np.uint8)
    if r:   # back to the lines, but not through the gap
        seed = np.where(on > 0, 1, np.where((d > r) & (l != 0), 2, 0)).astype(np.int32)
        on = (grown(seed, 1 - like, r + 1.5) == 1).astype(np.uint8)
    rim = k.dilate(on, disc(2)) - on
    t = hexa(o.color)
    part = np.clip(light(p.a) / max(float(light(was)), 0.02), 0, 1)[..., None]   # half dark pixels of the line stay half dark, over the new colour
    out = np.where(on[..., None] > 0, t + (p.a - was), np.where((rim > 0)[..., None] & (part < 0.995), t * part, p.a))
    return {"files": [give(o, np.clip(out, 0, 1), p.alpha, p.deep)], "say": [f"{on.mean():.1%} filled"]}


@verb("cel", "F [--tones 3]" + MASKED, "light and shadow in hard steps, colours kept: cel shading without a model", {"--tones": WHOLE(3), **MASK})
def cel(o):
    p, k = one(o), cv()
    if not 2 <= o.tones <= 8:
        raise EngineError("--tones 2 to 8")
    a = p.a
    s = max(3, min(p.w, p.h) / 120)
    for _ in range(3):
        a = k.bilateralFilter(np.asarray(a, np.float32), 0, 0.1, s)
    l = lab(a)
    y = l[..., 0]
    c = np.sort(np.quantile(y, (np.arange(o.tones) + 0.5) / o.tones))
    for _ in range(20):
        w = np.abs(y[..., None] - c).argmin(-1)
        c = np.array([y[w == i].mean() if (w == i).any() else c[i] for i in range(o.tones)])
    w = k.medianBlur(w.astype(np.uint8), 5)
    l[..., 0] = c[w]
    return changed(o, p, np.clip(unlab(l), 0, 1), f"tones {', '.join(f'{v:.0f}' for v in c)} of 100")


@verb("trace", "F [--colors 2] [--detail 1]", "a picture as vector areas (.svg): ink, logos, flats", {"--colors": WHOLE(2), "--detail": NUM(1.0)})
def trace(o):
    p, k, n = one(o), cv(), 4
    if not 2 <= o.colors <= 32:
        raise EngineError("--colors 2 to 32")
    a = p.a if p.alpha is None else p.a * p.alpha[..., None] + 1 - p.alpha[..., None]
    if o.colors == 2:
        y = light(a)
        t = k.threshold(eight(y), 0, 255, k.THRESH_OTSU)[0] / 255
        if not ((y > t).any() and (y <= t).any()):
            raise EngineError("the picture has one tone only: nothing to trace")
        c = np.float32([np.median(a[y > t], 0), np.median(a[y <= t], 0)])
        cover = [None, np.clip(0.5 + (t - y) / max(float(light(c[0]) - light(c[1])), 0.05), 0, 1)]
    else:
        c = np.clip(unlab(kinds_of(a, o.colors)[0][None])[0], 0, 1)
        w = k.medianBlur(nearest(lab(a), lab(c[None])[0]).reshape(p.h, p.w).astype(np.uint8), 3)
        cover = [None] + [(w == i).astype(np.float32) for i in range(1, o.colors)]
    out, total = [f'<rect width="{p.w}" height="{p.h}" fill="{hexed(c[0])}"/>'], 0
    for i in range(1, len(c)):
        m = k.resize(np.pad(np.asarray(cover[i], np.float32), 1, "edge"), None, fx=n, fy=n, interpolation=k.INTER_CUBIC)
        m = np.pad((soft(m, 0.8) > 0.5).astype(np.uint8), 1)
        path = []
        for q in k.findContours(m, k.RETR_CCOMP, k.CHAIN_APPROX_NONE)[0]:
            if k.contourArea(q) < 2 * n * n:
                continue
            q = k.approxPolyDP(q, 0.9 / o.detail, True)[:, 0].astype(float)
            q = (q - 1 + 0.5) / n - 1
            total += len(q)
            path.append(rounded(q))
        if path:   # a hair of its own colour closes the seams between two areas
            out.append(f'<path fill="{hexed(c[i])}" fill-rule="evenodd"' + (f' stroke="{hexed(c[i])}" stroke-width="0.6"' if o.colors > 2 else "") + f' d="{" ".join(path)}"/>')
    f = Path(f"{o.out}.svg")
    f.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{p.w}" height="{p.h}" viewBox="0 0 {p.w} {p.h}">' + "\n".join(out) + "</svg>\n", "utf-8")
    return {"files": [f], "say": [f"{len(c)} colours, {total} points, {f.stat().st_size // 1024} KB"]}


def rounded(q):
    """A closed outline: corners stay corners, everything else runs as one curve through its points."""
    n = len(q)
    if n < 4:
        return "M" + " L".join(f"{x:.2f},{y:.2f}" for x, y in q) + "Z"
    before, after = q - np.roll(q, 1, 0), np.roll(q, -1, 0) - q
    la, lb = np.hypot(*before.T), np.hypot(*after.T)
    turn_ = (before * after).sum(1) / np.maximum(la * lb, 1e-9)
    tan = np.where((turn_ > 0.88)[:, None], (before + after) / (la + lb)[:, None], 0)   # the longer side leads: a straight line stays straight
    s = f"M{q[0][0]:.2f},{q[0][1]:.2f}"
    for i in range(n):
        j = (i + 1) % n
        if not tan[i].any() and not tan[j].any():
            s += f"L{q[j][0]:.2f},{q[j][1]:.2f}"
        else:
            a, b = q[i] + tan[i] * lb[i] / 3, q[j] - tan[j] * lb[i] / 3
            s += f"C{a[0]:.2f},{a[1]:.2f} {b[0]:.2f},{b[1]:.2f} {q[j][0]:.2f},{q[j][1]:.2f}"
    return s + "Z"


@verb("svg", "F.svg [--width N | --height N] [--color #ffffff]", "a vector file as a picture, clear ground", {"--width": WHOLE(), "--height": WHOLE(), "--color": {}})
def svg(o):
    if len(o.files) != 1 or Path(o.files[0]).suffix.lower() != ".svg":
        raise EngineError("one .svg file")
    import manga
    f = Path(o.files[0]).resolve()
    head = f.read_text("utf-8", "replace")[:4000]
    v = re.search(r'viewBox\s*=\s*["\']\s*[-\d.]+[\s,]+[-\d.]+[\s,]+([\d.]+)[\s,]+([\d.]+)', head)
    s = [re.search(rf'<svg[^>]*\s{k}\s*=\s*["\']([\d.]+)(?:px)?["\']', head) for k in ("width", "height")]
    w, h = (float(v[1]), float(v[2])) if v else (float(s[0][1]), float(s[1][1])) if all(s) else (None, None)
    if not w:
        raise EngineError("the file does not say its size (viewBox)")
    W, H = o.width or round(w * (o.height / h if o.height else 1)), o.height or round(h * (o.width / w if o.width else 1))
    if max(W, H) > 8000:
        raise EngineError("8000 pixels at most")
    back = hexed(hexa(o.color)) if o.color else "transparent"
    with tempfile.TemporaryDirectory(prefix="svg-", ignore_cleanup_errors=True) as t:
        page, png = Path(t) / "p.html", Path(t) / "p.png"
        page.write_text(f'<body style="margin:0;background:{back}"><img src="{f.as_uri()}" style="display:block;width:{W}px;height:{H}px">', "utf-8")
        manga.chrome("--default-background-color=00000000", f"--screenshot={png}", f"--window-size={max(W, 600)},{max(H, 400)}", page.as_uri())
        if not png.is_file():
            raise EngineError("the browser drew nothing")
        p = take(png)
    a = p.a[:H, :W], None if p.alpha is None or o.color else p.alpha[:H, :W]
    return {"files": [give(o, *a)], "say": [f"{W}x{H}"]}


TONES = ("dots", "lines", "cross", "sand", "checks", "waves")


# ---- tones: printed dots, waves, hatching
def screen(kind, h, w, dot, angle):
    """A printed pattern as numbers spread evenly from 0 to 1: a point is inked when its number lies below the darkness, so every tone comes out as dark as it should."""
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    t = math.radians(angle)
    u, v = (x * math.cos(t) + y * math.sin(t)) / dot, (y * math.cos(t) - x * math.sin(t)) / dot
    stripe = lambda u: np.abs(2 * (u - np.floor(u)) - 1)
    if kind == "lines":
        return 1 - stripe(u)
    if kind == "waves":
        return 1 - stripe(v + 0.35 * np.sin(2 * np.pi * u / 3))
    if kind == "sand":
        s = soft(np.random.default_rng(9).normal(0, 1, (h, w)).astype(np.float32), dot / 6)
    elif kind == "checks":
        s = np.maximum(np.abs(u - np.round(u)), np.abs(v - np.round(v))) - 1e-4 * u
        s = np.where((np.floor(u + 0.5) + np.floor(v + 0.5)) % 2 == 0, s - 1, -s)
    elif kind == "cross":
        s = -np.maximum(stripe(u), stripe(v))
    else:
        s = -(np.cos(2 * np.pi * u) + np.cos(2 * np.pi * v))
    some = np.sort(s[::max(1, h // 600), ::max(1, w // 600)].ravel())
    return (np.searchsorted(some, s) / len(some)).astype(np.float32)


@verb("tone", "F [--what dots|lines|cross|sand|checks|waves|PATTERN.png] [--dot 7] [--angle 45] [--steps 5] [--ink #000000] [--fade 0.1,0.8 --way down]" + MASKED, "greys become printed tone, lines and blacks stay solid; --fade: from light to dark instead of the greys",
      {"--what": {"default": "dots"}, "--dot": NUM(7.0), "--angle": NUM(45.0), "--steps": WHOLE(5), "--ink": {"default": "#000000"}, "--fade": {}, "--way": {"choices": ["down", "up", "right", "left"], "default": "down"}, **MASK})
def tone(o):
    p, k = one(o), cv()
    if not 2.5 <= o.dot <= 200 or not 0 <= o.steps <= 60:
        raise EngineError("--dot 2.5 to 200 pixels from dot to dot, --steps 0 (smooth) to 60")
    n = 2 if p.w * p.h < 3e7 else 1   # twice as fine, then halved
    if o.what in TONES:
        s = screen(o.what, p.h * n, p.w * n, o.dot * n, o.angle)
    elif Path(o.what).is_file():   # an own pattern, repeated
        q = light(take(o.what).a)
        q = scaled(q, max(2, round(o.dot * n)), max(2, round(o.dot * n * q.shape[0] / q.shape[1])))
        q = np.argsort(np.argsort(q.ravel(), kind="stable"), kind="stable").reshape(q.shape) / q.size
        s = np.tile(q, (p.h * n // q.shape[0] + 1, p.w * n // q.shape[1] + 1))[:p.h * n, :p.w * n].astype(np.float32)
    else:
        raise EngineError(f"--what: {', '.join(TONES)}, or a picture that repeats")
    g = np.asarray(1 - ink_of(p), np.float32)
    base = np.asarray(k.medianBlur(eight(g), int(max(3, o.dot)) // 2 * 2 + 1), np.float32) / 255
    if o.fade:
        a, b = numbers(o.fade, 2, "--fade")
        y, x = np.mgrid[0:p.h, 0:p.w].astype(np.float32)
        on = mask_of(o.mask, p) > 0.5 if o.mask else np.ones((p.h, p.w), bool)
        u = {"down": y, "up": -y, "right": x, "left": -x}[o.way]
        dark = a + (b - a) * np.clip((u - u[on].min()) / max(float(np.ptp(u[on])), 1), 0, 1) if on.any() else y
    else:
        dark = 1 - base
        dark = np.round(dark * o.steps) / o.steps if o.steps else dark
    white = 1 - k.resize((s < k.resize(np.asarray(dark, np.float32), (p.w * n, p.h * n), interpolation=k.INTER_NEAREST)).astype(np.float32), (p.w, p.h), interpolation=k.INTER_AREA)
    if not o.fade:
        white = np.where(base > 0.95, 1, np.where(base < 0.1, 0, white))
        light_ = np.clip((g - base - 0.12) / 0.18, 0, 1)
        white = np.maximum(white, light_)
    white = np.minimum(white, 1 - np.clip((base - g - 0.08) / 0.18, 0, 1))   # drawn lines stay whole
    new = np.asarray(hexa(o.ink) * (1 - white[..., None]) + white[..., None], np.float32)
    if o.mask:   # on the drawing as it is, only this area
        new = np.minimum(new, p.a) if o.fade else new
    r = changed(o, p, new, f"{1 - white.mean():.1%} ink")
    return r


def grid_of(g):
    """(pixels from dot to dot, strength) of a printed screen, from the strongest regular wave."""
    n = 256
    h, w = g.shape
    best = np.zeros((n, n))
    if min(h, w) < n:
        g = np.pad(g, ((0, max(0, n - h)), (0, max(0, n - w))), "reflect")
        h, w = g.shape
    win = np.outer(np.hanning(n), np.hanning(n))
    for y in np.linspace(0, h - n, min(6, 1 + (h - n) // 64 + 1)).astype(int):
        for x in np.linspace(0, w - n, min(6, 1 + (w - n) // 64 + 1)).astype(int):
            q = g[y:y + n, x:x + n]
            f = np.abs(np.fft.fft2((q - q.mean()) * win))
            best = np.maximum(best, f)
    fy, fx = np.meshgrid(np.fft.fftfreq(n), np.fft.fftfreq(n), indexing="ij")
    r = np.hypot(fx, fy)
    on = (r > 1 / 24) & (r < 0.42)
    med = np.median(best[on])
    i = int(np.argmax(np.where(on, best, 0)))
    if best.ravel()[i] < 1:   # an even area
        return 0.0, 0.0
    return 1 / r.ravel()[i], float(best.ravel()[i] / max(med, 1e-9))


@verb("untone", "F [--dot N]", "printed dots back into even greys, lines stay; for colouring and for making smaller", {"--dot": NUM()})
def untone(o):
    p, k = one(o), cv()
    g = np.asarray(1 - ink_of(p), np.float32)
    dot, sure = grid_of(g)
    if o.dot:
        dot = o.dot
    elif sure < 12:
        raise EngineError("no regular dots found: give their distance with --dot")
    ink = (g < 0.5).astype(np.uint8)
    _, l, st, _ = k.connectedComponentsWithStats(ink, connectivity=8)
    # a line is long, or thicker than a dot; what is left between dots that touch is neither
    line = np.zeros_like(g)
    big = np.maximum(st[:, 2], st[:, 3]) > dot * 2.5
    big[0] = False
    holes = soft((k.morphologyEx(ink, k.MORPH_CLOSE, disc(dot * 0.45)) - ink).astype(np.float32), dot * 0.8)
    solid = (big[l] & (ink > 0) & (holes < 0.10)).astype(np.uint8)
    line = k.dilate(solid, disc(1)).astype(np.float32) * (1 - g) * (soft(solid.astype(np.float32), 1) > 0.15)
    rest = 1 - np.clip(line, 0, 1)
    s = dot * 0.62
    grey_ = soft(g * rest, s) / np.maximum(soft(rest, s), 1e-3)
    out = np.where(line > 0.02, np.minimum(grey_, g), grey_)
    return {"files": [give(o, np.repeat(np.clip(out, 0, 1)[..., None], 3, 2), p.alpha, p.deep)], "say": [f"dots every {dot:.1f} pixels taken out"]}


@verb("moire", "F [--width 800]", "do printed tones make waves when the page is shown at this width? A check, no picture", {"--width": WHOLE(800)})
def moire(o):
    p = one(o)
    g = light(p.a).astype(np.float32)
    s = o.width / p.w
    if s >= 1:
        return {"files": [], "say": [f"OK: the picture is only {p.w} wide, nothing is made smaller"]}
    dot, sure = grid_of(g)
    if sure < 12:
        return {"files": [], "say": ["OK: no regular dots in it"]}
    view = lambda a: cv().resize(a, (o.width, max(1, round(p.h * s))), interpolation=cv().INTER_LINEAR)   # what a browser does in a hurry
    seen, even = view(g), view(soft(g, dot * 0.7))
    flat = np.abs(cv().Laplacian(soft(even, 2), cv().CV_32F)) < 0.01
    e = (soft(seen, 1.6) - soft(even, 1.6))[flat]
    wave = float(np.sqrt((e ** 2).mean()) * 255) if e.size else 0.0
    bad = wave > 4
    return {"files": [], "say": [("FLAG: waves will be seen" if bad else "OK") + f": {wave:.1f} steps at {o.width} wide (over 4 is seen), dots every {dot:.1f} pixels" + (f"; tones with a dot of {4 / s:.0f} or more, or image untone before making it smaller" if bad else "")]}


@verb("hatch", "F [--dot 6] [--angle 45] [--weight 1]" + MASKED, "shadows as hatching, darker ones crossed two and three times", {"--dot": NUM(6.0), "--angle": NUM(45.0), **MASK})
def hatch(o):
    p, k, n = one(o), cv(), 2
    if not 3 <= o.dot <= 100:
        raise EngineError("--dot 3 to 100 pixels from line to line")
    g = np.asarray(1 - ink_of(p), np.float32)
    dark = k.resize(soft(1 - g, o.dot / 3), (p.w * n, p.h * n), interpolation=k.INTER_LINEAR)
    left, free = np.clip(dark, 0, 1), np.ones_like(dark)
    for i, most in enumerate((0.35, 0.45, 1.0)):   # what one set of lines cannot hold goes to the next, crossed
        c = np.minimum(left, most)
        free = free * (screen("lines", p.h * n, p.w * n, o.dot * n, o.angle + (0, 90, 45)[i]) >= np.where(c > 0.03, c, 0))
        left = np.clip(1 - (1 - left) / np.maximum(1 - c, 1e-4), 0, 1)
    white = k.resize(free.astype(np.float32), (p.w, p.h), interpolation=k.INTER_AREA)
    base = np.asarray(k.medianBlur(eight(g), 7), np.float32) / 255
    white = np.minimum(white, 1 - np.clip((base - g - 0.1) / 0.18, 0, 1))
    return changed(o, p, np.repeat(white[..., None], 3, 2), f"{1 - white.mean():.1%} ink")


@verb("pencil", "F [--as pencil|charcoal|watercolour]", "a drawn look without a model", {"--as": {"dest": "look", "choices": ["pencil", "charcoal", "watercolour"], "default": "pencil"}})
def pencil(o):
    p, k = one(o), cv()
    s = max(3, min(p.w, p.h) / 70)
    if o.look == "watercolour":
        a = k.stylization(eight(p.a)[..., ::-1].copy(), sigma_s=60, sigma_r=0.45)[..., ::-1].astype(np.float32) / 255
        paper = soft(np.random.default_rng(4).normal(0, 1, (p.h, p.w)).astype(np.float32), 1.2)
        return {"files": [give(o, np.clip(1 - (1 - a) * 0.88 + (paper / paper.std() * 0.015)[..., None], 0, 1), p.alpha)]}
    y = k.bilateralFilter(light(p.a), 0, 0.08, 1.5)   # the grain of the photo would become strokes
    hard = o.look == "charcoal"
    d = np.clip(y / np.maximum(soft(y, s), 0.02), 0, 1) ** (4 if hard else 2.2)   # what is darker than around it: contours
    run = max(9, round(min(p.w, p.h) / 40)) | 1   # the tooth of the paper, drawn out along the hand's way
    way = k.warpAffine(np.float32([[r == run // 2] * run for r in range(run)]), k.getRotationMatrix2D((run // 2, run // 2), 50, 1), (run, run))
    n = np.random.default_rng(4).normal(0, 1, (p.h, p.w)).astype(np.float32)
    n = soft(k.filter2D(n, -1, way / way.sum(), borderType=k.BORDER_REFLECT), 1.0 if hard else 0.5)
    tooth = n / max(n.std(), 1e-6)
    shade = (1 - y) * (0.85 if hard else 0.6)
    a = np.clip(d * (1 - shade * np.clip(0.85 + (0.22 if hard else 0.18) * tooth, 0, 1.3)), 0, 1)
    return {"files": [give(o, np.repeat(a[..., None], 3, 2), p.alpha)]}


# ---- sheets: collages, frames, shapes, boards
@verb("collage", "A B C ... [--size 1920x1080] [--gap 16] [--round 0] [--color #ffffff] [--rows N]", "pictures of any shape in even rows, nothing cut off", {"--size": {}, "--gap": WHOLE(16), "--round": NUM(0.0), "--color": {"default": "#ffffff"}, "--rows": WHOLE(0)})
def collage(o):
    ps = [take(f) for f in o.files]
    if not ps:
        raise EngineError("which pictures?")
    W, H = sized(o.size) if o.size else (1920, 0)
    g, n = o.gap, len(ps)
    ratio_ = [p.w / p.h for p in ps]
    def parted(r):   # rows as equal in length as the order allows
        cost = [[0.0] + [1e18] * n]
        cut, mean = [], sum(ratio_) / r
        for _ in range(r):
            row, c = [1e18] * (n + 1), [0] * (n + 1)
            for j in range(1, n + 1):
                for i in range(j):
                    if (v := cost[-1][i] + (sum(ratio_[i:j]) - mean) ** 2) < row[j]:
                        row[j], c[j] = v, i
            cost.append(row), cut.append(c)
        out, j = [], n
        for c in reversed(cut):
            out.insert(0, (c[j], j))
            j = c[j]
        hs = [(W - g * (b - a + 1)) / sum(ratio_[a:b]) for a, b in out]
        return out, hs, sum(hs) + g * (r + 1)
    if o.rows and not 1 <= o.rows <= n:
        raise EngineError(f"--rows 1 to {n}")
    tries = [parted(r) for r in ([o.rows] if o.rows else range(1, min(n, 12) + 1))]
    if H:
        out, hs, high = min(tries, key=lambda t: abs(math.log(t[2] / H)))
    else:
        out, hs, high = min(tries, key=lambda t: abs(math.log(max(t[2], 1) / (W * 0.66))))
    s = min(1.0, (H - g * (len(out) + 1)) / sum(hs)) if H else 1.0
    if min(hs) * s < 4:
        raise EngineError("too little room: a larger --size or a smaller --gap")
    H = H or round(high)
    q = Pic(np.broadcast_to(hexa(o.color), (H, W, 3)).astype(np.float32).copy())
    y = (H - sum(hs) * s - g * (len(out) - 1)) / 2
    for (a, b), h in zip(out, hs):
        ws = [ratio_[i] * h * s for i in range(a, b)]
        x = (W - sum(ws) - g * (b - a - 1)) / 2
        for i, w in zip(range(a, b), ws):
            x0, y0, x1, y1 = round(x), round(y), round(x + w), round(y + h * s)
            c, m = resized(ps[i].a, np.ones((ps[i].h, ps[i].w), np.float32) if ps[i].alpha is None else ps[i].alpha, x1 - x0, y1 - y0)
            q = lay(q, c, m * corners(x1 - x0, y1 - y0, o.round), x0, y0)
            x += w + g
        y += h * s + g
    return {"files": [give(o, q.a)], "say": [f"{W}x{H}, {len(out)} rows"]}


def corners(w, h, r):
    """A box with round corners as cover."""
    r = min(r, w / 2, h / 2)
    if r <= 0:
        return np.ones((h, w), np.float32)
    y, x = np.mgrid[0:h, 0:w].astype(np.float32) + 0.5
    d = np.hypot(np.maximum(np.abs(x - w / 2) - (w / 2 - r), 0), np.maximum(np.abs(y - h / 2) - (h / 2 - r), 0))
    return np.clip(r - d + 0.5, 0, 1)


@verb("frame", "F --what round|circle|line|polaroid [--by N] [--color #ffffff] [--text \"...\"]", "round corners, a circle, a frame line, or a polaroid with words", {"--what": {"choices": ["round", "circle", "line", "polaroid"], "default": "round"}, "--by": NUM(), "--color": {"default": "#ffffff"}, "--text": {}})
def frame(o):
    p = one(o)
    s, al = min(p.w, p.h), np.ones((p.h, p.w), np.float32) if p.alpha is None else p.alpha
    if o.what == "round":
        return {"files": [give(o, p.a, al * corners(p.w, p.h, o.by if o.by is not None else s * 0.08), p.deep)]}
    if o.what == "circle":
        y, x = (p.h - s) // 2, (p.w - s) // 2
        return {"files": [give(o, p.a[y:y + s, x:x + s], al[y:y + s, x:x + s] * corners(s, s, s), p.deep)]}
    e = round(o.by if o.by is not None else s * (0.03 if o.what == "line" else 0.06))
    low = e if o.what == "line" else round(e * 3.6)
    q = Pic(np.broadcast_to(hexa(o.color), (p.h + e + low, p.w + 2 * e, 3)).astype(np.float32).copy())
    q = lay(q, p.a, al, e, e)
    if o.text and o.what == "polaroid":
        rows, size = fitted(o.text, (p.w * 0.9, low * 0.62), None, "Segoe Print" if not non_latin(o.text) else None)
        c, m = lettered("\n".join(rows), size, "Segoe Print" if not non_latin(o.text) else None, "#26262c")
        q = lay(q, c, m, (q.w - m.shape[1]) / 2, p.h + e + (low - m.shape[0]) / 2)
    return {"files": [give(o, q.a, None, p.deep)]}


def non_latin(t):
    return any(ord(c) > 0x24f and not 0x2000 <= ord(c) <= 0x206f for c in t)


@verb("split", "A B [--at 0.5] [--way right|down] [--line 4] [--color #ffffff]", "before and after in one picture, with a line between", {"--at": NUM(0.5), "--way": {"choices": ["right", "down"], "default": "right"}, "--line": WHOLE(4), "--color": {"default": "#ffffff"}})
def split(o):
    a, b = one(o, 2)
    if (a.w, a.h) != (b.w, b.h):
        raise EngineError(f"two pictures of one size: {a.w}x{a.h} and {b.w}x{b.h}; image fit makes them equal")
    n = a.w if o.way == "right" else a.h
    k = round(n * min(max(o.at, 0), 1))
    c, s = a.a.copy(), np.s_[:, k:] if o.way == "right" else np.s_[k:]
    c[s] = b.a[s]
    l = np.s_[max(0, k - o.line // 2):max(0, k + (o.line + 1) // 2)]
    if o.line:
        c[(slice(None), l) if o.way == "right" else l] = hexa(o.color)
    return {"files": [give(o, c)], "say": [f"parted at {k} of {n}"]}


@verb("mirror", "F [--what left|right|top|bottom|four|kaleidoscope] [--parts 8]", "one half mirrored over the other, or a kaleidoscope", {"--what": {"choices": ["left", "right", "top", "bottom", "four", "kaleidoscope"], "default": "left"}, "--parts": WHOLE(8)})
def mirror(o):
    p = one(o)
    def half(a, what):
        n = a.shape[1] if what in ("left", "right") else a.shape[0]
        i = np.arange(n)
        i = np.minimum(i, n - 1 - i) if what in ("left", "top") else np.maximum(i, n - 1 - i)
        return a[:, i] if what in ("left", "right") else a[i]
    if o.what == "kaleidoscope":
        if o.parts < 2:
            raise EngineError("--parts 2 or more")
        y, x = np.mgrid[0:p.h, 0:p.w].astype(np.float32)
        dx, dy = x - (p.w - 1) / 2, y - (p.h - 1) / 2
        w = np.pi / o.parts
        t = np.abs((np.arctan2(dy, dx) + np.pi) % (2 * w) - w)
        r = np.hypot(dx, dy)
        return {"files": [give(o, np.clip(cv().remap(p.a, (r * np.cos(t) + (p.w - 1) / 2).astype(np.float32), (r * np.sin(t) + (p.h - 1) / 2).astype(np.float32), cv().INTER_LINEAR, borderMode=cv().BORDER_REFLECT), 0, 1))]}
    f = (lambda a: half(half(a, "left"), "top")) if o.what == "four" else (lambda a: half(a, o.what))
    return {"files": [give(o, f(p.a), None if p.alpha is None else f(p.alpha), p.deep)]}


SHAPE = re.compile(r"(box|ellipse|line|arrow|area)\s+([-\d.,\s]+?)(?=\s+\w+=|$)((?:\s+\w+=\S+)*)\s*$")


@verb("draw", "F|--size WxH [--back #ffffff] --shape \"box 10,20,300,80 fill=#ff0000 line=#000000 width=4 round=8 mix=0.5\" [--shape \"arrow 10,10 200,90 line=#ff0000 width=6\"] ...", "boxes, ellipses, lines, arrows, areas; fill=#a-#b is a gradient; without --back on clear ground",
      {"--size": {}, "--back": {}, "--shape": {"action": "append"}})
def draw(o):
    k, n = cv(), 4
    if o.files:
        p = one(o)
    else:
        W, H = sized(o.size)
        p = Pic(np.zeros((H, W, 3), np.float32), np.zeros((H, W), np.float32)) if not o.back else Pic(dithered(ramp(W, H, [hexa(c) for c in o.back.split("-")])))
    if not o.shape and not (o.back and not o.files):
        raise EngineError("what shall be drawn? --shape \"box 10,20,300,80 fill=#ff0000\"")
    for t in o.shape or []:
        m = SHAPE.match(t.strip())
        d = dict(x.split("=", 1) for x in m[3].split()) if m else {}
        if not m or set(d) - {"fill", "line", "width", "round", "mix"}:
            raise EngineError(f"--shape \"{t}\": box|ellipse x,y,w,h or line|arrow|area x,y x,y ..., then fill= line= width= round= mix=")
        kind, wide, mix = m[1], float(d.get("width", 0 if kind_filled(m[1]) else 3)), float(d.get("mix", 1))
        q = points(m[2], None, "--shape")
        if kind in ("box", "ellipse"):
            x, y, w, h = numbers(m[2], 4, "--shape")
            l, t_, r, b = x, y, x + w, y + h
        else:
            if len(q) < (3 if kind == "area" else 2):
                raise EngineError(f"--shape {kind}: more points")
            l, t_, r, b = *q.min(0), *q.max(0)
        e = math.ceil(wide * 3) + 2
        X, Y = math.floor(l) - e, math.floor(t_) - e
        w_, h_ = math.ceil(r) + e - X, math.ceil(b) + e - Y
        if w_ * h_ > 1.2e8 or w_ < 1 or h_ < 1:
            raise EngineError("that shape is far larger than the picture")
        at = lambda v: tuple(np.rint((np.asarray(v, float) - (X, Y)) * n * 16 - 8).astype(int).tolist())
        cover = lambda z: k.resize(z, (w_, h_), interpolation=k.INTER_AREA).astype(np.float32) / 255 * mix
        blank = lambda: np.zeros((h_ * n, w_ * n), np.uint8)
        colour = lambda c: ramp(w_ - 2 * e, h_ - 2 * e, [hexa(x) for x in c.split("-")]) if "-" in c else hexa(c)
        def full(c):   # a gradient runs over the shape, not over the room around it
            c = colour(c)
            return c if c.ndim == 1 else np.pad(c, ((e, e), (e, e), (0, 0)), "edge")
        if kind in ("box", "ellipse"):
            y, x = (np.mgrid[0:h_ * n, 0:w_ * n].astype(np.float32) + 0.5) / n
            cx, cy, hw, hh = (l + r) / 2 - X, (t_ + b) / 2 - Y, (r - l) / 2, (b - t_) / 2
            if min(hw, hh) <= 0:
                raise EngineError(f"--shape {kind}: width and height above 0")
            if kind == "box":
                rr = min(float(d.get("round", 0)), hw, hh)
                ax, ay = np.abs(x - cx) - hw + rr, np.abs(y - cy) - hh + rr
                dist = np.hypot(np.maximum(ax, 0), np.maximum(ay, 0)) + np.minimum(np.maximum(ax, ay), 0) - rr   # below 0 inside
            else:
                f = np.hypot((x - cx) / hw, (y - cy) / hh)
                dist = (f - 1) * f / np.maximum(np.hypot((x - cx) / hw ** 2, (y - cy) / hh ** 2), 1e-6)
            if d.get("fill"):
                p = lay(p, full(d["fill"]), cover((dist < 0).astype(np.uint8) * 255), X, Y)
            if d.get("line"):
                p = lay(p, hexa(d["line"]), cover(((dist < 0) & (dist >= -(wide or 3))).astype(np.uint8) * 255), X, Y)   # the line lies inside the box
            continue
        if kind == "area" and d.get("fill"):
            z = blank()
            k.fillPoly(z, [np.array([at(v) for v in q])], 255, k.LINE_AA, 4)
            p = lay(p, full(d["fill"]), cover(z), X, Y)
        if kind != "area" or d.get("line"):
            z = blank()
            pts, w = q.astype(float), wide or 3
            if kind == "arrow":
                v = pts[-1] - pts[-2]
                v = v / max(np.hypot(*v), 1e-6)
                s, tip = np.array([-v[1], v[0]]), pts[-1].copy()
                back = tip - v * w * 3
                k.fillPoly(z, [np.array([at(tip), at(back + s * w * 1.5), at(back - s * w * 1.5)])], 255, k.LINE_AA, 4)
                pts[-1] = tip - v * w * 2
            k.polylines(z, [np.array([at(v) for v in pts])], kind == "area", 255, max(1, round(w * n) - 1), k.LINE_8, 4)
            p = lay(p, hexa(d.get("line", "#000000")), cover(z), X, Y)
    return {"files": [give(o, p.a, p.alpha, p.deep)]}


def kind_filled(k):
    return k in ("box", "ellipse", "area")


@verb("palette", "F [--count 5]", "the main colours as patches with their numbers and shares", {"--count": WHOLE(5)})
def palette(o):
    p = one(o)
    if not 2 <= o.count <= 24:
        raise EngineError("--count 2 to 24")
    c, share = kinds_of(p.a, o.count)
    c = [(x, s) for x, s in zip(np.clip(unlab(c[None])[0], 0, 1), share) if s > 0]
    return {"files": [patches(o, [(x, f"{hexed(x)}  {s:.0%}") for x, s in c])], "say": [f"{hexed(x)} {s:.1%}" for x, s in c]}


def patches(o, cs, w=220, h=260, tail=""):
    q = Pic(np.ones((h, w * len(cs), 3), np.float32))
    for i, (c, t) in enumerate(cs):
        q.a[:h - 50, i * w:(i + 1) * w] = c
        z, m = lettered(t, 26, None, "#202024")
        q = lay(q, z, m, i * w + (w - m.shape[1]) / 2, h - 25 - m.shape[0] / 2)
    return give(o, q.a, tail=tail)


@verb("asset-sheet", "A B C ... [--names \"front,side,back\"] [--title T] [--count 5] [--height 700]", "one sheet of a person or thing: all views on one ground line, names, colours with numbers", {"--names": {}, "--title": {}, "--count": WHOLE(5), "--height": WHOLE(700)})
def asset_sheet(o):
    ps = [take(f) for f in o.files]
    if not ps or not 100 <= o.height <= 4000:
        raise EngineError("which pictures? and --height 100 to 4000")
    names = [n.strip() for n in (o.names or ",".join(Path(f).stem for f in o.files)).split(",")]
    if len(names) != len(ps):
        raise EngineError(f"{len(ps)} pictures, {len(names)} names")
    g, H, cut_ = round(o.height * 0.06), o.height, []
    for p in ps:
        m = np.ones((p.h, p.w), np.float32) if p.alpha is None else p.alpha
        ys, xs = np.nonzero(m.max(1) > 0.02)[0], np.nonzero(m.max(0) > 0.02)[0]
        s = slice(ys[0], ys[-1] + 1), slice(xs[0], xs[-1] + 1)
        cut_.append((p.a[s], m[s]))
    x = [resized(c, m, m.shape[1] * H / m.shape[0], H) for c, m in cut_]
    seen_ = np.concatenate([c[m > 0.9][::max(1, (m > 0.9).sum() // 20000)] for c, m in cut_])
    cs, share = kinds_of(seen_[None], o.count)
    cs = np.clip(unlab(cs[None])[0], 0, 1)
    W, top, word, sw = sum(m.shape[1] for _, m in x) + g * (len(x) + 1), round(g * (3.2 if o.title else 1)), round(H * 0.035) + 6, round(H * 0.13)
    W = max(W, sw * len(cs) + 2 * g, 480)
    q = Pic(np.full((top + H + word * 2 + sw + word * 2 + g, W, 3), 0.975, np.float32))
    def say_(t, size, cx, y, room):
        nonlocal q
        z, m = lettered(t, fitted(t, (room, size))[1] if t else size, None, "#202024")
        q = lay(q, z, m, cx - m.shape[1] / 2, y)
    if o.title:
        say_(o.title, g * 1.6, W / 2, g * 0.8, W * 0.9)
    at = (W - sum(m.shape[1] for _, m in x) - g * (len(x) - 1)) / 2
    for (c, m), t in zip(x, names):
        q = lay(q, c, m, at, top)
        say_(t, word, at + m.shape[1] / 2, top + H + word * 0.3, m.shape[1] + g)
        at += m.shape[1] + g
    q.a[top + H:top + H + 2, g:W - g] = 0.6   # the ground they all stand on
    at, y = (W - sw * len(cs)) / 2, top + H + word * 2
    for c in cs:
        q.a[y:y + sw, round(at):round(at) + sw - 8] = c
        say_(hexed(c), word * 0.8, at + sw / 2 - 4, y + sw + word * 0.3, sw - 10)
        at += sw
    return {"files": [give(o, q.a)], "say": [" ".join(hexed(c) for c in cs)]}


# ---- formats: files, sizes, marks, many at once
KINDS = {"png": ".png", "jpg": ".jpg", "jpeg": ".jpg", "webp": ".webp", "avif": ".avif", "tiff": ".tif", "tif": ".tif", "jxl": ".jxl", "jp2": ".jp2", "bmp": ".bmp", "ico": ".ico", "hdr": ".hdr", "heic": ".heic"}


def packed(p, kind, q, on=None, dpi=None, icc=None, deep=False):
    """The bytes of a file of this kind."""
    a, alpha = p.a, p.alpha
    if on is not None and alpha is not None:
        a, alpha = a * alpha[..., None] + on * (1 - alpha[..., None]), None
    if alpha is not None and alpha.min() > 0.999:
        alpha = None
    if alpha is not None and kind in ("jpg", "jpeg", "bmp"):
        raise EngineError(f"{kind} has no clear parts: say what shall lie behind, --on #ffffff")
    if kind == "hdr":   # real light values, white is 1
        if alpha is not None:
            raise EngineError("hdr has no clear parts: --on #ffffff")
        return cv().imencode(".hdr", linear(a)[..., ::-1])[1].tobytes()
    if deep:
        if kind not in ("png", "tif", "tiff") or icc:
            raise EngineError("16 bit goes into png or tiff, in sRGB")
        b = np.dstack([a[..., ::-1]] + ([alpha] if alpha is not None else []))
        ok, z = cv().imencode(KINDS[kind], np.clip(np.rint(b.astype(np.float64) * 65535), 0, 65535).astype(np.uint16))
        return z.tobytes()
    im, more = image(a, alpha), {"dpi": (dpi, dpi)} if dpi else {}
    if icc:
        from PIL import ImageCms
        al = im.getchannel("A") if im.mode == "RGBA" else None
        im = ImageCms.profileToProfile(im.convert("RGB"), srgb(), ImageCms.ImageCmsProfile(io.BytesIO(icc)), outputMode="RGB")
        if al:
            im.putalpha(al)
        more["icc_profile"] = icc
    if kind == "heic":   # as phones write it; Windows has the coder
        if alpha is not None:
            raise EngineError("heic without clear parts here: --on #ffffff")
        if q != 90 or dpi or icc:
            raise EngineError("Windows itself sets the quality of heic: leave --quality, --dpi and --profile out")
        with tempfile.TemporaryDirectory() as t:
            im.save(Path(t) / "a.png")
            windows("""$b = Bitmap $env:KIT_IN; $s = Out-To $env:KIT_OUT
$e = Get ([Windows.Graphics.Imaging.BitmapEncoder]::CreateAsync([Windows.Graphics.Imaging.BitmapEncoder]::HeifEncoderId, $s)) ([Windows.Graphics.Imaging.BitmapEncoder]); $e.SetSoftwareBitmap($b); Do-It ($e.FlushAsync()); $s.Dispose()""", **{"in": Path(t) / "a.png", "out": Path(t) / "b.heic"})
            return (Path(t) / "b.heic").read_bytes()
    if kind == "jxl":
        with tempfile.TemporaryDirectory(prefix="jxl-", ignore_cleanup_errors=True) as t:
            im.save(Path(t) / "a.png")
            ff("-i", Path(t) / "a.png", "-c:v", "libjxl", "-distance", f"{0 if q >= 100 else max(0.1, (100 - q) * 0.1):.2f}", "-frames:v", 1, "-update", 1, Path(t) / "b.jxl")
            return (Path(t) / "b.jxl").read_bytes()
    b = io.BytesIO()
    name, opt = {"png": ("PNG", {"optimize": True}), "jpg": ("JPEG", {"quality": q, "optimize": True, "progressive": True, "subsampling": 0 if q >= 90 else 2}), "webp": ("WEBP", {"quality": q, "method": 6, "lossless": q >= 100}), "avif": ("AVIF", {"quality": q, "speed": 5}),
                 "tif": ("TIFF", {"compression": "tiff_lzw"}), "jp2": ("JPEG2000", {"quality_mode": "rates", "quality_layers": [max(1, (101 - q) / 2)]}), "bmp": ("BMP", {}), "ico": ("ICO", {"sizes": [(s, s) for s in (16, 24, 32, 48, 64, 128, 256)]})}[{"jpeg": "jpg", "tiff": "tif"}.get(kind, kind)]
    if kind == "jp2":
        more.pop("dpi", None)
    im.save(b, name, **opt, **more)
    return b.getvalue()


@verb("convert", "F --to png|jpg|webp|avif|tiff|jxl|jp2|hdr|heic [--quality 90] [--under 200k] [--on #ffffff] [--dpi 300] [--bits 16] [--profile F.icc]", "another kind of file; --under: as good as fits; --on: lays clear parts on a colour; reads HEIC and camera RAW",
      {"--to": {"default": "png", "choices": list(KINDS)}, "--quality": WHOLE(90), "--under": {}, "--on": {}, "--dpi": WHOLE(), "--bits": WHOLE(8), "--profile": {}})
def convert(o):
    p = one(o)
    if not 1 <= o.quality <= 100 or o.bits not in (8, 16) or o.dpi is not None and not 1 <= o.dpi <= 9999:
        raise EngineError("--quality 1 to 100, --bits 8 or 16, --dpi 1 to 9999")
    icc = None
    if o.profile:
        if not Path(o.profile).is_file():
            raise EngineError(f"no such profile: {o.profile}")
        icc = Path(o.profile).read_bytes()
    on = hexa(o.on) if o.on else None
    make = lambda q: packed(p, o.to, q, on, o.dpi, icc, o.bits == 16)
    if o.under:
        m = re.fullmatch(r"(\d+(?:\.\d+)?)\s*([kKmM]?)[bB]?", o.under)
        if not m or o.to not in ("jpg", "jpeg", "webp", "avif", "jxl"):
            raise EngineError("--under 200k or 2m, for jpg, webp, avif or jxl")
        most, lo, hi, best = float(m[1]) * {"": 1, "k": 1000, "m": 1e6}[m[2].lower()], 5, 99, None
        while lo <= hi:   # halving finds the best quality that fits
            q = (lo + hi) // 2
            b = make(q)
            if len(b) <= most:
                best, lo = (q, b), q + 1
            else:
                hi = q - 1
        if not best:
            raise EngineError(f"even at the lowest quality it is larger than {o.under}: make the picture smaller first, image resize")
        q, b = best
    else:
        q, b = o.quality, make(o.quality)
    out = Path(f"{o.out}{KINDS[o.to]}")
    out.write_bytes(b)
    return {"files": [out], "say": [f"{p.w}x{p.h}, {len(b) / 1000:.0f} kB" + (f", quality {q}" if o.to not in ("png", "tiff", "tif", "bmp", "ico", "hdr") else "")]}


EXIF = {"title": 0x010E, "author": 0x013B, "rights": 0x8298, "software": 0x0131, "date": 0x0132}


def cleaned(b, kind, add, by=0):
    """The file without words, place and camera; the pixels are not touched. Colour profiles stay. by: a turn in degrees, only as a mark."""
    from PIL import Image
    def way_of():
        now = Image.open(io.BytesIO(b)).getexif().get(274, 1)
        if by:
            ring = [1, 6, 3, 8] if now in (1, 6, 3, 8) else [2, 7, 4, 5]
            now = ring[(ring.index(now) + by // 90) % 4]
        return now
    def exif(turn=None):
        e = Image.Exif()
        for k, v in add.items():
            e[EXIF[k]] = v
        if turn and turn != 1:
            e[274] = turn
        return e.tobytes() if len(e) else b""
    if kind == "PNG":
        out, i = [b[:8]], 8
        way = way_of()
        while i < len(b):
            n, t = struct.unpack(">I", b[i:i + 4])[0], b[i + 4:i + 8]
            if i + 12 + n > len(b):
                raise ValueError("cut off")
            if t not in (b"tEXt", b"zTXt", b"iTXt", b"eXIf", b"tIME", b"caBX"):
                out.append(b[i:i + 12 + n])
            if t == b"IHDR":
                piece = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))
                out += [piece(b"iTXt", {"title": "Title", "author": "Author", "rights": "Copyright", "software": "Software", "date": "Creation Time"}[k].encode() + b"\0\0\0\0\0" + v.encode("utf-8")) for k, v in add.items()]
                if way and way != 1:
                    e = Image.Exif()
                    e[274] = way
                    out.append(piece(b"eXIf", e.tobytes()[6:]))
            i += 12 + n
        return b"".join(out)
    if kind == "JPEG":
        way = way_of()
        out, i = [b[:2]], 2
        first = True
        while b[i] == 0xFF and b[i + 1] != 0xDA:
            n = struct.unpack(">H", b[i + 2:i + 4])[0] + 2
            s = b[i:i + n]
            keep_ = not (0xE1 <= s[1] <= 0xEF or s[1] == 0xFE) or s[1] == 0xE2 and s[4:15] == b"ICC_PROFILE" or s[1] == 0xEE
            if first and s[1] != 0xE0:
                first = False
                if e := exif(way):   # the turn must stay, or the picture lies on its side
                    out.append(b"\xff\xe1" + struct.pack(">H", len(e) + 2) + e)
            out += [s] if keep_ else []
            i += n
        end = b.rfind(b"\xff\xd9") + 2   # phones hang a film or a second picture behind the end
        return b"".join(out) + b[i:end if end > i else len(b)]
    if kind == "WEBP":
        way = way_of()
        parts, i, e = [], 12, exif(way)
        while i + 8 <= len(b):
            t, n = b[i:i + 4], struct.unpack("<I", b[i + 4:i + 8])[0]
            if t not in (b"EXIF", b"XMP "):
                parts.append([t, b[i + 8:i + 8 + n]])
            i += 8 + n + n % 2
        if e and parts[0][0] != b"VP8X":
            im = Image.open(io.BytesIO(b))
            parts.insert(0, [b"VP8X", bytes([0x10 if im.mode == "RGBA" else 0, 0, 0, 0]) + struct.pack("<I", im.width - 1)[:3] + struct.pack("<I", im.height - 1)[:3]])
        if parts[0][0] == b"VP8X":
            f = bytearray(parts[0][1])
            f[0] = f[0] & ~0x0C | (0x08 if e else 0)
            parts[0][1] = bytes(f)
        if e:
            parts.append([b"EXIF", e[6:]])
        body = b"WEBP" + b"".join(t + struct.pack("<I", len(d)) + d + b"\0" * (len(d) % 2) for t, d in parts)
        return b"RIFF" + struct.pack("<I", len(body)) + body
    raise EngineError(f"{kind} files cannot be cleaned without saving them anew: image convert --to png or jpg leaves everything out")


@contextlib.contextmanager
def only_marks(f):
    """For work on the marks of a file: its pixels are not read, so any size is fine; a cut-off file is a plain word."""
    from PIL import Image
    most, Image.MAX_IMAGE_PIXELS = Image.MAX_IMAGE_PIXELS, None
    try:
        yield
    except (OSError, SyntaxError, ValueError, IndexError, struct.error):
        raise EngineError(f"{Path(f).name} is no picture that can be read here, or it is cut off") from None
    finally:
        Image.MAX_IMAGE_PIXELS = most


def said_in_file(f):
    """What a file tells about itself: {name: words}."""
    from PIL import ExifTags, Image
    out = {}
    with Image.open(f) as im:
        e = im.getexif()
        for t, d in ((None, dict(e)), ("place", dict(e.get_ifd(ExifTags.IFD.GPSInfo))), ("camera", dict(e.get_ifd(ExifTags.IFD.Exif)))):
            for k, v in d.items():
                n = (ExifTags.GPSTAGS if t == "place" else ExifTags.TAGS).get(k, str(k))
                if n not in ("ExifOffset", "GPSInfo", "MakerNote", "ComponentsConfiguration") and not isinstance(v, bytes):
                    out[f"{t} {n}" if t else n] = str(v)
        out |= {k: str(v if not isinstance(v, bytes) else v.decode("utf-8", "replace")) for k, v in im.info.items() if k not in ("exif", "icc_profile", "dpi", "jfif", "jfif_version", "jfif_unit", "jfif_density", "gamma", "transparency", "progressive", "progression", "loop", "background", "timestamp", "duration", "photoshop", "aspect", "srgb", "interlace", "chromaticity", "adobe", "adobe_transform", "mpoffset", "mp", "compression")}
        if im.info.get("icc_profile"):
            out["colour profile"] = f"{len(im.info['icc_profile'])} bytes"
        if im.info.get("dpi"):
            out["dpi"] = str(tuple(round(float(x)) for x in im.info["dpi"]))
    return out


@verb("metadata", "F [--clean] [--title T] [--author A] [--rights R] [--software S] [--turn 90]", "shows what a file tells (place, camera, prompt); --clean takes it out; --turn: only a mark, pixels untouched", {"--clean": YES, "--turn": {"type": int, "choices": [90, 180, 270], "default": 0}, "--title": {}, "--author": {}, "--rights": {}, "--software": {}})
def metadata(o):
    if len(o.files) != 1:
        raise EngineError("one picture")
    f, add = Path(o.files[0]), {k: getattr(o, k) for k in ("title", "author", "rights", "software") if getattr(o, k)}
    with only_marks(f):
        return changed_marks(o, f, add)


def changed_marks(o, f, add):
    was = said_in_file(f)
    if not o.clean and not add and not o.turn:
        risky = [k for k in was if k.startswith(("place", "camera")) or k.lower() in ("prompt", "workflow", "parameters", "make", "model")]
        return {"files": [], "say": [*(f"{k}: {v[:200]}" for k, v in was.items()), ("FLAG: before it leaves the house: --clean" if risky else "nothing about place, camera or prompt")]}
    from PIL import Image
    with Image.open(f) as im:
        kind = im.format
    if not o.clean:   # adding only: what was there and is known stays
        old = {k: was.get(n) for k, n in (("title", "ImageDescription"), ("author", "Artist"), ("rights", "Copyright"), ("software", "Software"))} | {k: was.get(n) for k, n in (("title", "Title"), ("author", "Author")) if was.get(n)}
        add = {k: v for k, v in old.items() if v} | add
        lost = [k for k in was if k.startswith(("place", "camera")) or k in ("prompt", "workflow")]
        note = [f"left out as well: {len(lost)} marks of place, camera or prompt"] if lost else []
    else:
        note = [f"{len([k for k in was if k not in ('colour profile', 'dpi')])} marks taken out"]
    out = Path(f"{o.out}{f.suffix.lower()}")
    out.write_bytes(cleaned(f.read_bytes(), kind, add, o.turn))
    return {"files": [out], "say": note}


@verb("animate", "A B C ... | CLIP --to gif|webp|png [--seconds 0.2] [--width N] [--rate 12] [--times 0]", "a moving picture from stills or a clip; --times 0: for ever", {"--to": {"choices": ["gif", "webp", "png"], "default": "gif"}, "--seconds": NUM(0.2), "--width": WHOLE(), "--rate": NUM(12.0), "--times": WHOLE(0)})
def animate(o):
    if not o.files:
        raise EngineError("which pictures, or which clip?")
    out = Path(f"{o.out}.{o.to}")
    wide = f"scale={o.width}:-1:flags=lanczos" if o.width else "null"
    if len(o.files) == 1 and Path(o.files[0]).suffix.lower() not in PICS:
        if o.to == "gif":
            ff("-i", o.files[0], "-filter_complex", f"fps={o.rate},{wide},split[a][b];[a]palettegen=stats_mode=diff[p];[b][p]paletteuse=dither=sierra2_4a:diff_mode=rectangle", "-loop", o.times, out)
        elif o.to == "webp":
            ff("-i", o.files[0], "-an", "-vf", f"fps={o.rate},{wide}", "-c:v", "libwebp", "-quality", 80, "-loop", o.times, out)   # libwebp_anim gives one empty picture here
        else:
            ff("-i", o.files[0], "-an", "-vf", f"fps={o.rate},{wide}", "-f", "apng", "-plays", o.times, out)
        return {"files": [out], "say": [f"{out.stat().st_size / 1000:.0f} kB"]}
    ps = [take(f) for f in o.files]
    if len(ps) < 2 or not 0.02 <= o.seconds <= 60:
        raise EngineError("two pictures or more, --seconds 0.02 to 60 for each")
    W, H = o.width or ps[0].w, round((o.width or ps[0].w) * ps[0].h / ps[0].w)
    ims = []
    for p in ps:
        if abs(p.w / p.h - W / H) > 0.02:
            raise EngineError("pictures of one shape: image fit makes them equal")
        ims.append(image(scaled(p.a, W, H), None if p.alpha is None else scaled(p.alpha, W, H)))
    if len({im.mode for im in ims}) > 1:
        ims = [im.convert("RGBA") for im in ims]
    more = {"disposal": 2} if ims[0].mode == "RGBA" and o.to != "webp" else {}
    if o.to == "gif" and ims[0].mode == "RGB":   # one palette for all, or the colours jump
        from PIL import Image
        strip = Image.new("RGB", (min(W, 320), min(H, 320) * len(ims)))
        for i, im in enumerate(ims):
            strip.paste(im.resize((min(W, 320), min(H, 320))), (0, i * min(H, 320)))
        pal = strip.quantize(256)
        ims = [im.quantize(palette=pal, dither=Image.Dither.FLOYDSTEINBERG) for im in ims]
    loop = {"loop": o.times} if o.to != "gif" or o.times != 1 else {}
    ims[0].save(out, save_all=True, append_images=ims[1:], duration=round(o.seconds * 1000), **loop, **more, **({"quality": 85, "method": 4} if o.to == "webp" else {}))
    return {"files": [out], "say": [f"{len(ims)} pictures, {out.stat().st_size / 1000:.0f} kB"]}


@verb("icons", "F [--sizes 16,32,48,64,128,180,192,256,512]", "icon and avatar sizes and one .ico; from the middle square", {"--sizes": {"default": "16,32,48,64,128,180,192,256,512"}})
def icons(o):
    p = one(o)
    s = min(p.w, p.h)
    y, x = (p.h - s) // 2, (p.w - s) // 2
    q = Pic(p.a[y:y + s, x:x + s], None if p.alpha is None else p.alpha[y:y + s, x:x + s])
    m = np.ones((s, s), np.float32) if q.alpha is None else q.alpha
    files = []
    for n in numbers(o.sizes, None, "--sizes"):
        c, z = resized(q.a, m, int(n), int(n))
        files.append(give(o, c, None if q.alpha is None else z, tail=f"-{int(n)}"))
    c, z = resized(q.a, m, 256, 256)
    ico = Path(f"{o.out}.ico")
    ico.write_bytes(packed(Pic(c, None if q.alpha is None else z), "ico", 100))
    return {"files": [ico, *files], "say": [f"made from {s}x{s}" + (": small, the large ones are soft" if s < max(numbers(o.sizes)) else "")]}


@verb("pdf", "A B C ... [--dpi 300]", "pictures as the pages of one PDF", {"--dpi": WHOLE(300)})
def pdf(o):
    if not o.files or not 10 <= o.dpi <= 2400:
        raise EngineError("which pictures? and --dpi 10 to 2400")
    ims = []
    for f in o.files:
        p = take(f)
        ims.append(image(p.a if p.alpha is None else p.a * p.alpha[..., None] + 1 - p.alpha[..., None]))
    out = Path(f"{o.out}.pdf")
    ims[0].save(out, save_all=True, append_images=ims[1:], resolution=o.dpi, quality=95)
    return {"files": [out], "say": [f"{len(ims)} pages"]}


@verb("print", "F ... [--dpi 600] [--bleed 3] [--what colour|grey|line] [--inches 7.17]", "print file: PDF with trim and bleed boxes and crop marks; line: pure black and white, 1 bit", {"--dpi": WHOLE(600), "--bleed": NUM(3.0), "--what": {"choices": ["colour", "grey", "line"], "default": "grey"}, "--inches": NUM(7.17)})
def print_(o):
    """The width --inches is the page after cutting; the picture is made larger by a mirrored edge for the bleed."""
    if not o.files or not 72 <= o.dpi <= 1200 or not 0 <= o.bleed <= 20 or not 1 <= o.inches <= 40:
        raise EngineError("--dpi 72 to 1200, --bleed 0 to 20 mm, --inches 1 to 40")
    objs, kids, room = [], [], 24.0   # points around the bleed, for the marks
    add = lambda b: objs.append(b) or len(objs)
    stream_ = lambda d, b: add(b"<< " + d + b" /Length " + str(len(b)).encode() + b" >>\nstream\n" + b + b"\nendstream")
    add(b""), add(b"")   # catalogue and list of pages, filled in last
    for f in o.files:
        p = take(f)
        W = round(o.inches * o.dpi)
        H = round(W * p.h / p.w)
        if W * H > 2.5e8:
            raise EngineError("too many dots: a lower --dpi")
        a = p.a if p.alpha is None else p.a * p.alpha[..., None] + 1 - p.alpha[..., None]
        e = round(o.bleed / 25.4 * o.dpi)
        s = 72 / o.dpi
        if o.what == "colour":
            g = eight(cv().copyMakeBorder(scaled(a, W, H), *(e,) * 4, cv().BORDER_REFLECT))
            how, data = b"/DeviceRGB /BitsPerComponent 8", g.tobytes()
        else:
            g = scaled(light(a), W, H)
            g = cv().copyMakeBorder(g, *(e,) * 4, cv().BORDER_REFLECT)
            how, data = (b"/DeviceGray /BitsPerComponent 8", eight(g).tobytes()) if o.what == "grey" else (b"/DeviceGray /BitsPerComponent 1", np.packbits(g > 0.5, axis=1).tobytes())
        h, w = g.shape[:2]
        im = stream_(f"/Type /XObject /Subtype /Image /Width {w} /Height {h} /Filter /FlateDecode /ColorSpace ".encode() + how, zlib.compress(data, 6))
        bw, bh, b = w * s, h * s, e * s
        tl, tb, tr, tt = room + b, room + b, room + bw - b, room + bh - b
        marks = "".join(f"{x1:.3f} {y1:.3f} m {x2:.3f} {y2:.3f} l S\n" for x in (tl, tr) for x1, y1, x2, y2 in ((x, 2, x, room - 4), (x, room + bh + 4, x, 2 * room + bh - 2))) + "".join(f"{x1:.3f} {y:.3f} m {x2:.3f} {y:.3f} l S\n" for y in (tb, tt) for x1, x2 in ((2, room - 4), (room + bw + 4, 2 * room + bw - 2)))
        c = stream_(b"", f"q {bw:.4f} 0 0 {bh:.4f} {room} {room} cm /I Do Q\n0 G 0.25 w\n{marks}".encode())
        kids.append(add(f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {bw + 2 * room:.3f} {bh + 2 * room:.3f}] /BleedBox [{room} {room} {room + bw:.3f} {room + bh:.3f}] /TrimBox [{tl:.3f} {tb:.3f} {tr:.3f} {tt:.3f}] /Resources << /XObject << /I {im} 0 R >> >> /Contents {c} 0 R >>".encode()))
    objs[0], objs[1] = b"<< /Type /Catalog /Pages 2 0 R >>", f"<< /Type /Pages /Count {len(kids)} /Kids [{' '.join(f'{k} 0 R' for k in kids)}] >>".encode()
    out, at = bytearray(b"%PDF-1.6\n%\xe2\xe3\xcf\xd3\n"), []
    for i, b in enumerate(objs, 1):
        at.append(len(out))
        out += f"{i} 0 obj\n".encode() + b + b"\nendobj\n"
    x = len(out)
    out += f"xref\n0 {len(objs) + 1}\n0000000000 65535 f \n".encode() + b"".join(f"{v:010d} 00000 n \n".encode() for v in at) + f"trailer\n<< /Size {len(objs) + 1} /Root 1 0 R >>\nstartxref\n{x}\n%%EOF\n".encode()
    f = Path(f"{o.out}.pdf")
    f.write_bytes(out)
    small = [Path(q).name for q in o.files if opened(q).width < o.inches * (600 if o.what == "line" else 300) * 0.95]
    return {"files": [f], "say": [f"{len(kids)} pages, {o.what}, {o.dpi} dpi, {o.bleed:g} mm bleed"] + ([f"FLAG: too few pixels for good print: {', '.join(small[:5])}"] if small else [])}


@verb("batch", "FOLDER_PICTURE ... | --from FOLDER --do \"grade --levels 10,240\" --out FOLDER", "the same step for many pictures; names stay, a bad file is named and the rest is done", {"--from": {"dest": "start"}, "--do": {"required": True}})
def batch(o):
    import shlex, media
    fs = [Path(f) for f in o.files]
    if o.start:
        if not Path(o.start).is_dir():
            raise EngineError(f"no such folder: {o.start}")
        fs += sorted(f for f in Path(o.start).iterdir() if f.suffix.lower() in PICS)
    if not fs:
        raise EngineError("no pictures: name them, or --from <folder>")
    lex = shlex.shlex(o.do, posix=True)
    lex.whitespace_split, lex.escape, lex.commenters = True, "", ""   # Windows paths keep their backslashes, colours their #
    a = list(lex)
    v = VERBS.get(("image", a[0])) if a else None
    if not v or a[0] == "batch" or "--out" in a:
        raise EngineError(f"--do \"<verb> <options>\" with a verb of this list, without --out: {', '.join(k[1] for k in VERBS if k[1] != 'batch')}")
    d = Path(o.out)
    if d.resolve() in {f.parent.resolve() for f in fs}:
        raise EngineError("--out must be another folder than the pictures lie in")
    if hit := [w for w in media.named(o) if Path(w).resolve().parent == d.resolve() and Path(w).stem.lower() in {f.stem.lower() for f in fs}]:
        raise EngineError(f"--out would write over {Path(hit[0]).name}, which --do uses: another folder")
    d.mkdir(parents=True, exist_ok=True)
    files, bad, seen_ = [], [], {}
    for f in fs:
        seen_[f.stem.lower()] = n = seen_.get(f.stem.lower(), 0) + 1
        try:
            x = media.own(v, ["image", a[0], str(f), *a[1:], "--out", str(d / (f.stem + (f"-{n}" if n > 1 else "")))])
            files += v[0](x)["files"]
        except (EngineError, OSError, ValueError, cv().error, SystemExit) as e:
            if isinstance(e, SystemExit):
                raise EngineError(f"--do {o.do}: media.py image {a[0]} {v[1]}") from None
            bad.append(f"NOT DONE {f.name}: {str(e)[:120]}")
    if not files:
        raise EngineError("; ".join(bad[:5]) or "nothing came out")
    return {"files": files, "say": [*bad, f"{len(fs) - len(bad)} of {len(fs)} done"]}


# ---- checks: numbers about a picture; they print, and write only what helps to look
def ratio(a, b):
    """The contrast of two colours after WCAG, 1 to 21."""
    x, y = sorted(float(np.where((c := np.asarray(v, float)) <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4) @ np.array([0.2126, 0.7152, 0.0722])) for v in (a, b))
    return (y + 0.05) / (x + 0.05)


@verb("contrast", "F --box x,y,w,h | --color #777777 --back #ffffff [--large]", "can the words be read? WCAG contrast of the letters in a box, or of two colours: 4.5, large letters 3", {"--box": {}, "--color": {}, "--back": {}, "--large": YES})
def contrast(o):
    need, small = 3.0 if o.large else 4.5, ""
    if o.color and o.back:
        t, b = hexa(o.color), hexa(o.back)
        k = ratio(t, b)
    else:
        p = one(o)
        x, y, w, h = boxed(o.box or f"0,0,{p.w},{p.h}", p.w, p.h)
        a = p.a[y:y + h, x:x + w]
        g = light(a)
        lim = cv().threshold(eight(g), 0, 255, cv().THRESH_OTSU)[0] / 255
        on = g > lim
        if on.mean() > 0.5:   # letters are the smaller part
            on = ~on
        if not on.any() or on.all():
            raise EngineError("no letters in this box: one tone only")
        core = far_in(np.pad(on, 1))[1:-1, 1:-1]
        t = np.median(a[on & (core >= np.quantile(core[on], 0.8))], 0)   # the middle of the strokes, not their soft edge
        ring = (cv().dilate(on.astype(np.uint8), disc(max(3, h // 12))) > 0) & (cv().dilate(on.astype(np.uint8), disc(1)) == 0)
        ring = ring if ring.any() else ~on
        near = a[ring]
        ks = np.sort([ratio(t, c) for c in near[:: max(1, len(near) // 2000)]])
        k, b = float(ks[int(len(ks) * 0.1)]), np.median(near, 0)   # the weakest tenth counts: one bright cloud behind a word is enough
        _, _, st, _ = cv().connectedComponentsWithStats(on.astype(np.uint8))
        tall = float(np.median(st[1:, 3])) * 360 / p.w
        small = f"; letters {tall:.0f} pixels high on a phone" + (": TOO SMALL" if tall < 7 else "")
    return {"files": [], "say": [f"contrast {k:.2f}, {hexed(t)} on {hexed(b)}: " + ("OK" if k >= need else f"FAULT, at least {need:g}: an outline, a shade behind the words or another colour") + small]}


def likeness(a, b):
    """SSIM of two grey pictures as a picture, Gaussian window 1.5."""
    s = lambda x: soft(np.asarray(x, np.float64), 1.5)
    ma, mb = s(a), s(b)
    va, vb, ab = s(a * a) - ma * ma, s(b * b) - mb * mb, s(a * b) - ma * mb
    return (2 * ma * mb + 0.0001) * (2 * ab + 0.0009) / ((ma * ma + mb * mb + 0.0001) * (va + vb + 0.0009))


@verb("compare", "A B [--limit 12]", "how different are two pictures and where: numbers, boxes, a heat picture", {"--limit": NUM(12.0)})
def compare(o):
    a, b = one(o, 2)
    if (a.w, a.h) != (b.w, b.h):
        raise EngineError(f"two pictures of one size: {a.w}x{a.h} and {b.w}x{b.h}; image align or image fit first")
    d = np.abs(a.a - b.a).max(-1)
    mse = float(((a.a - b.a).astype(np.float64) ** 2).mean())
    s = float(likeness(light(a.a), light(b.a)).mean())
    say = ["equal, every pixel" if not d.any() else f"PSNR {10 * math.log10(1 / max(mse, 1e-12)):.1f} dB, SSIM {s:.4f}, {(d * 255 > o.limit).mean():.2%} of the pixels differ by more than {o.limit:g} steps"]
    k = cv()
    on = k.dilate((d * 255 > o.limit).astype(np.uint8), np.ones((9, 9), np.uint8))
    _, l, st, _ = k.connectedComponentsWithStats(on)
    q = Pic(a.a * 0.35 + 0.1)
    heat = np.clip(d * 4, 0, 1)
    q.a = q.a + (np.stack([np.ones_like(d), 1 - heat, np.zeros_like(d)], -1) - q.a) * np.clip(d * 255 / max(o.limit, 1), 0, 1)[..., None]
    im = eight(q.a)
    for i in sorted(range(1, len(st)), key=lambda i: -st[i, 4])[:12]:
        in_ = (l == i) & (d * 255 > o.limit)
        ys, xs = np.nonzero(in_.any(1))[0], np.nonzero(in_.any(0))[0]
        x, y, w, h = int(xs[0]), int(ys[0]), int(xs[-1] - xs[0] + 1), int(ys[-1] - ys[0] + 1)
        say.append(f"differs at {x},{y},{w},{h}")
        k.rectangle(im, (max(0, x - 3), max(0, y - 3)), (x + w + 2, y + h + 2), (255, 40, 40), 2)
    return {"files": [give(o, im.astype(np.float32) / 255)], "say": say}


@verb("quality", "F", "blurred, noisy, blocky, too dark, clipped? Numbers and flags; an eye decides", {})
def quality(o):
    p, k = one(o), cv()
    y = light(p.a)
    s = min(1.0, 1600 / max(p.w, p.h))
    g = scaled(y, p.w * s, p.h * s) * 255
    n = noise_of(g / 255)
    # an edge is as wide as its step divided by its slope: that does not depend on how much there is to see
    gx = np.hypot(k.Sobel(g, k.CV_32F, 1, 0) / 8, k.Sobel(g, k.CV_32F, 0, 1) / 8)
    step = k.dilate(g, np.ones((9, 9), np.uint8)) - k.erode(g, np.ones((9, 9), np.uint8))
    on = (step > max(24, 8 * n)) & (gx >= k.dilate(gx, np.ones((5, 5), np.uint8)) - 1e-3)
    wide = float(np.quantile(step[on] / np.maximum(gx[on], 0.5), 0.25)) if on.sum() > 30 else float("nan")
    white_, black = float((p.a.min(-1) >= 0.998).mean()), float((p.a.max(-1) <= 0.002).mean())
    dh = np.abs(np.diff(y * 255, axis=1)).mean(0)
    block = 0.0
    if p.w >= 64:
        i = np.arange(len(dh))
        block = max(float(dh[i % 8 == j].mean() / max(np.median(dh), 0.15)) for j in range(8))
    m = float(y.mean() * 255)
    say = [f"{p.w}x{p.h}, edges {wide:.1f} pixels wide, noise {n:.1f} steps, blocks x{block:.2f}, mean {m:.0f}, pure white {white_:.2%}, pure black {black:.2%}"]
    say += [t for bad, t in ((wide > 4.2, "FLAG blurred: hardly a sharp edge"), (wide != wide, "FLAG no edge found: empty or completely soft"), (n > 7, "FLAG noisy: image clean --what noise"), (block > 1.6 and n < 12, "FLAG JPEG blocks: image clean --what jpeg"), (m < 40, "FLAG very dark"), (m > 225, "FLAG very bright"), (white_ > 0.03, "FLAG burnt out in places"), (black > 0.10, "FLAG black without detail"), (min(p.w, p.h) < 700, "FLAG small: under 700 pixels")) if bad]
    return {"files": [], "say": say + (["no fault found by numbers"] if len(say) == 1 else [])}


@verb("histogram", "F", "tones of the three colours, waveform, and the places without detail marked red and blue", {})
def histogram(o):
    p = one(o)
    H, W, a = 256, 512, eight(p.a)
    h = np.zeros((H, W, 3), np.float32) + 0.07
    n = [np.bincount(a[..., i].ravel(), minlength=256) for i in range(3)]
    top = max(np.quantile(np.concatenate([v[1:255] for v in n]), 0.995), 1)
    for i in range(3):
        for x in range(256):
            h[H - round(min(1, n[i][x] / top) * (H - 6)):, x * 2:x * 2 + 2, i] += 0.75
    s = scaled(light(p.a), W, max(1, round(p.h * W / p.w)))
    w = np.zeros((H, W), np.float32)
    np.add.at(w, (255 - eight(s), np.broadcast_to(np.arange(W), s.shape)), 1)
    w = np.clip(w / max(np.quantile(w[w > 0], 0.9), 1), 0, 1) ** 0.6
    lost, burnt = a.max(-1) <= 1, a.min(-1) >= 254
    v = p.a * 0.85
    v = np.where(burnt[..., None], np.float32([1, 0, 0]), np.where(lost[..., None], np.float32([0, 0.3, 1]), v))
    v = scaled(np.asarray(v, np.float32), W * 2, round(p.h * W * 2 / p.w))
    out = np.concatenate([np.concatenate([np.clip(h, 0, 1), np.repeat(w[..., None], 3, 2) * np.float32([0.5, 1, 0.6]) + 0.04], 1), v], 0)
    q = np.quantile(light(p.a) * 255, (0.01, 0.5, 0.99))
    return {"files": [give(o, np.clip(out, 0, 1))], "say": [f"{int(n[0].sum())} pixels; dark end {q[0]:.0f}, middle {q[1]:.0f}, bright end {q[2]:.0f}; without detail: {lost.mean():.2%} black (blue), {burnt.mean():.2%} white (red)"]}


def print_of(p):
    """64 yes-no answers about the coarse shape of a picture: equal pictures of any size give nearly the same."""
    d = cv().dct(cv().resize(light(p.a).astype(np.float32), (32, 32), interpolation=cv().INTER_AREA))[:8, :8].ravel()
    return d > np.median(d[1:])


@verb("twins", "A B C ... | --from FOLDER [--limit 8]", "finds equal and nearly equal pictures, also resized and saved anew", {"--from": {"dest": "start"}, "--limit": WHOLE(8)})
def twins(o):
    fs = [Path(f) for f in o.files] + (sorted(f for f in Path(o.start).rglob("*") if f.suffix.lower() in PICS) if o.start else [])
    if len(fs) < 2:
        raise EngineError("two pictures or more, or --from <folder>")
    h = []
    for f in fs:
        p = take(f)
        h.append((print_of(p), cv().resize(lab(p.a), (8, 8), interpolation=cv().INTER_AREA)))
    say = []
    for i in range(len(fs)):
        for j in range(i + 1, len(fs)):
            d, c = int((h[i][0] != h[j][0]).sum()), float(np.abs(h[i][1] - h[j][1]).mean())
            if d <= o.limit and c < 5:
                say.append(f"twins ({d} of 64 differ): {fs[i]} | {fs[j]}")
    return {"files": [], "say": say or [f"no twins among {len(fs)} pictures"]}


@verb("cutout-check", "F", "faults of a cut-out: holes, islands, a rim of another colour; shown on black, white and red", {})
def cutout_check(o):
    p, k = one(o), cv()
    if p.alpha is None:
        raise EngineError("no clear parts in this picture")
    on, say = (p.alpha > 0.5).astype(np.uint8), []
    if not on.any():
        raise EngineError("everything is clear")
    _, l, st, _ = k.connectedComponentsWithStats(on, connectivity=8)
    main_ = 1 + int(np.argmax(st[1:, 4]))
    for i in range(1, len(st)):
        if i != main_ and st[i, 4] >= 4 and st[i, 4] < 0.1 * st[main_, 4]:
            say.append(f"FLAG island at {st[i, 0]},{st[i, 1]},{st[i, 2]},{st[i, 3]}: {st[i, 4]} pixels")
    pad = np.pad(1 - on, 1, constant_values=1)
    _, l, st, _ = k.connectedComponentsWithStats(pad, connectivity=4)
    for i in range(1, len(st)):
        if i != l[0, 0] and 4 <= st[i, 4] < 0.05 * on.sum():
            say.append(f"FLAG hole at {st[i, 0] - 1},{st[i, 1] - 1},{st[i, 2]},{st[i, 3]}: {st[i, 4]} pixels")
    d = far_in(np.pad(on, 1))[1:-1, 1:-1]
    rim, in_ = (p.alpha > 0.15) & (d < 1.6), (d > 4) & (d < 9)
    if rim.any() and in_.any():
        r = float(light(p.a)[rim].mean() - light(p.a)[in_].mean()) * 255
        if abs(r) > 28:
            say.append(f"FLAG the rim is {abs(r):.0f} steps {'brighter' if r > 0 else 'darker'} than the figure: image defringe")
    say += [f"FLAG {q:.1%} of the picture is half clear: glass, or a bad mask?"] if (q := float(((p.alpha > 0.1) & (p.alpha < 0.9)).mean())) > 0.08 else []
    v = np.concatenate([p.a * p.alpha[..., None] + np.float32(c) * (1 - p.alpha[..., None]) for c in ((0, 0, 0), (1, 1, 1), (1, 0, 0))], 1)
    return {"files": [give(o, v)], "say": say or ["no holes, no islands, a clean rim"]}


@verb("colour-at", "F --at \"x,y x,y\" | --box x,y,w,h | --mask M", "reads the colour of a point, a box or a masked part", {"--at": {}, "--box": {"action": "append"}, "--mask": {}})
def colour_at(o):
    p, say = one(o), []
    def tell(n, q):
        m = q.mean(0)
        say.append(f"{n}: {hexed(m)}  {' '.join(str(v) for v in eight(m))}  spread {q.std(0).max() * 255:.0f}")
    for x, y in points(o.at, None, "--at") if o.at else []:
        if not (0 <= x < p.w and 0 <= y < p.h):
            raise EngineError(f"{x:g},{y:g} lies outside the {p.w}x{p.h} picture")
        tell(f"{x:g},{y:g}", p.a[int(y), int(x)][None])
    for b in o.box or []:
        x, y, w, h = boxed(b, p.w, p.h)
        tell(b, p.a[y:y + h, x:x + w].reshape(-1, 3))
    if o.mask:
        m = mask_of(o.mask, p) > 0.5
        if not m.any():
            raise EngineError("the mask is empty")
        tell("mask", p.a[m])
    if not say:
        raise EngineError("--at x,y, --box x,y,w,h or --mask M")
    return {"files": [], "say": say}


@verb("safe", "F [--box x,y,w,h ...]", "does something important lie under the buttons of a phone app? The faces, or the boxes you name", {"--box": {"action": "append"}})
def safe(o):
    import words
    p = one(o)
    l, r, t, b = words.safe(p.w, p.h)
    x0, y0, x1, y1 = l * p.w, t * p.h, (1 - r) * p.w, (1 - b) * p.h
    bs = [("box", *boxed(v, p.w, p.h)) for v in o.box or []] or [("face", *f[:4]) for f in found_faces(p)]
    im, say = eight(p.a), []
    cv().rectangle(im, (round(x0), round(y0)), (round(x1), round(y1)), (60, 220, 90), 2)
    for n, x, y, w, h in bs:
        out = 1 - max(0, min(x + w, x1) - max(x, x0)) * max(0, min(y + h, y1) - max(y, y0)) / (w * h)
        bad = out > 0.15
        say.append(f"{'FLAG' if bad else 'OK'} {n} {x:.0f},{y:.0f},{w:.0f},{h:.0f}: {out:.0%} outside the safe part {x0:.0f},{y0:.0f} to {x1:.0f},{y1:.0f}")
        cv().rectangle(im, (round(x), round(y)), (round(x + w), round(y + h)), (255, 50, 50) if bad else (255, 255, 255), 2)
    return {"files": [give(o, im.astype(np.float32) / 255)], "say": say or ["no face found: name what matters with --box"]}


@verb("phone", "F [--width 360]", "as a phone shows it: a thumbnail 200 wide, and a long page in screens of 360x800", {"--width": WHOLE(360)})
def phone(o):
    p, W = one(o), o.width
    files = [give(o, scaled(p.a, 200, p.h * 200 / p.w), tail="-thumb")]
    if p.h / p.w > 2.3:
        a = scaled(p.a, W, p.h * W / p.w)
        H = round(W * 800 / 360)
        files += [give(o, a[y:y + H], tail=f"-screen{i + 1:02d}") for i, y in enumerate(range(0, a.shape[0], H))]
    else:
        q = Pic(np.zeros((round(W * 800 / 360), W, 3), np.float32) + 0.05)
        s = min(W / p.w, q.h / p.h)
        a = scaled(p.a, p.w * s, p.h * s)
        files.append(give(o, lay(q, a, np.ones(a.shape[:2], np.float32), (W - a.shape[1]) // 2, (q.h - a.shape[0]) // 2).a, tail="-screen01"))
    return {"files": files}


@verb("panels", "PAGE [--least 0.01] [--right-to-left]", "takes a finished page apart: panels and bubbles as boxes, each panel as a picture", {"--least": NUM(0.01), "--right-to-left": YES})
def panels(o):
    p, k = one(o), cv()
    g = np.pad(eight(light(p.a)), 1, constant_values=int(np.median(eight(light(p.a))[[0, -1]])))
    paper = int(g[0, 0])
    like = (np.abs(g.astype(int) - paper) < 14).astype(np.uint8)
    _, l = k.connectedComponents(like, connectivity=4)
    not_ = (l != l[0, 0]).astype(np.uint8)[1:-1, 1:-1]   # what the paper from the edge does not reach
    not_ = k.morphologyEx(not_, k.MORPH_OPEN, np.ones((max(3, min(p.w, p.h) // 150 | 1),) * 2, np.uint8))
    _, _, st, _ = k.connectedComponentsWithStats(not_)
    bs = [tuple(int(v) for v in s[:4]) for s in st[1:] if s[2] * s[3] >= o.least * p.w * p.h and s[4] > 0.4 * s[2] * s[3]]
    if not bs:
        raise EngineError("no panels: they need paper of one colour between them")
    rows = []
    for b in sorted(bs, key=lambda b: b[1]):   # the same row when they overlap by half of the lower one
        r = next((r for r in rows if min(b[1] + b[3], r[0][1] + r[0][3]) - max(b[1], r[0][1]) > 0.5 * min(b[3], r[0][3])), None)
        (r.append(b) if r else rows.append([b]))
    bs = [b for r in rows for b in sorted(r, key=lambda b: -b[0] if o.right_to_left else b[0])]
    say, files = [], []
    y = eight(light(p.a))
    for i, (x, t, w, h) in enumerate(bs, 1):
        files.append(give(o, p.a[t:t + h, x:x + w], tail=f"-{i:02d}"))
        q = (y[t:t + h, x:x + w] > 235).astype(np.uint8)
        _, l, s, _ = k.connectedComponentsWithStats(q, connectivity=4)
        found = []
        for j, (bx, by, bw, bh, n) in enumerate(s):   # a closed white shape, round and with ink inside
            if not j or n < 0.006 * w * h or n > 0.5 * w * h or min(bx, by) <= 1 or bx + bw >= w - 1 or by + bh >= h - 1:
                continue
            c = k.findContours((l[by:by + bh, bx:bx + bw] == j).astype(np.uint8), k.RETR_EXTERNAL, k.CHAIN_APPROX_SIMPLE)[0]
            c = max(c, key=k.contourArea)
            full, hull = k.contourArea(c), k.contourArea(k.convexHull(c))
            if full > 0.85 * hull and 0.03 < 1 - n / max(full, 1) < 0.6:
                found.append(f"{x + bx},{t + by},{bw},{bh}")
        say.append(f"panel {i}: {x},{t},{w},{h}" + (f"; bubbles {' | '.join(found)}" if found else ""))
    return {"files": files, "say": say}


SEED = {"--seed": WHOLE(0)}
DEPTH = "Depth map of Picture 1 as a smooth grey picture: near things are white, far things are black, no textures, no outlines."   # held the figure and the room in our try


# ---- windows: readers that are part of the system: words, PDF pages, HEIC and camera RAW; nothing leaves the PC
PS = r"""
$ErrorActionPreference = 'Stop'; $ProgressPreference = 'SilentlyContinue'; [Console]::OutputEncoding = [Text.Encoding]::UTF8
Add-Type -AssemblyName System.Runtime.WindowsRuntime
foreach ($t in 'Windows.Storage.StorageFile,Windows.Storage', 'Windows.Media.Ocr.OcrEngine,Windows.Foundation', 'Windows.Data.Pdf.PdfDocument,Windows.Data.Pdf', 'Windows.Data.Pdf.PdfPageRenderOptions,Windows.Data.Pdf', 'Windows.Graphics.Imaging.BitmapDecoder,Windows.Graphics', 'Windows.Graphics.Imaging.BitmapEncoder,Windows.Graphics', 'Windows.Graphics.Imaging.SoftwareBitmap,Windows.Graphics', 'Windows.Globalization.Language,Windows.Globalization') { [void][Type]::GetType("$t,ContentType=WindowsRuntime") }
$all = [System.WindowsRuntimeSystemExtensions].GetMethods() | ? { $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 }
$ask = ($all | ? { $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1' })[0]; $act = ($all | ? { $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncAction' })[0]
function Get($op, $t) { $x = $ask.MakeGenericMethod($t).Invoke($null, @($op)); try { $x.Wait() } catch { throw $_.Exception.GetBaseException() }; $x.Result }
function Do-It($op) { $act.Invoke($null, @($op)).Wait() }
function Out-To($f) { [System.IO.WindowsRuntimeStreamExtensions]::AsRandomAccessStream([IO.File]::Open($f, 'Create', 'ReadWrite')) }
function Bitmap($f) {
  $file = Get ([Windows.Storage.StorageFile]::GetFileFromPathAsync($f)) ([Windows.Storage.StorageFile]); $s = Get ($file.OpenAsync(0)) ([Windows.Storage.Streams.IRandomAccessStream])
  $d = Get ([Windows.Graphics.Imaging.BitmapDecoder]::CreateAsync($s)) ([Windows.Graphics.Imaging.BitmapDecoder])
  Get ($d.GetSoftwareBitmapAsync(87, 0, (New-Object Windows.Graphics.Imaging.BitmapTransform), 1, 1)) ([Windows.Graphics.Imaging.SoftwareBitmap])   # BGRA, upright, in sRGB
}
"""


def windows(script, **more):
    """Runs a few lines with Windows' own readers; the values come as $env:KIT_<NAME>, so a file name is never read as a command."""
    import base64, os
    if sys.platform != "win32":
        raise EngineError("this reader is a part of Windows")
    code = base64.b64encode((PS + script).encode("utf-16-le")).decode()
    r = subprocess.run(["powershell.exe", "-NoProfile", "-NonInteractive", "-EncodedCommand", code], capture_output=True, env={**os.environ, **{f"KIT_{k.upper()}": str(v) for k, v in more.items()}})
    if r.returncode:
        said = " ".join(re.sub(r"_x000D__x000A_|<[^>]+>|#< CLIXML", " ", r.stderr.decode("utf-8", "replace")).split()).split(" At line")[0]
        raise EngineError("Windows could not read it: " + said.split('argument(s): ')[-1].strip(' "')[:200])
    return r.stdout.decode("utf-8", "replace").strip()


CAMERA = {".heic", ".heif", ".hif", ".dng", ".cr2", ".cr3", ".nef", ".nrw", ".arw", ".raf", ".orf", ".rw2", ".pef", ".srw"}


def from_camera(f):
    """HEIC of a phone, RAW of a camera: a Pillow picture, upright, in sRGB, 8 bit."""
    from PIL import Image
    with tempfile.TemporaryDirectory() as t:
        out = Path(t, "a.png")
        try:
            windows("""$b = Bitmap $env:KIT_IN; $s = Out-To $env:KIT_OUT
$e = Get ([Windows.Graphics.Imaging.BitmapEncoder]::CreateAsync([Windows.Graphics.Imaging.BitmapEncoder]::PngEncoderId, $s)) ([Windows.Graphics.Imaging.BitmapEncoder]); $e.SetSoftwareBitmap($b); Do-It ($e.FlushAsync()); $s.Dispose()""", **{"in": Path(f).resolve(), "out": out})
        except EngineError as e:
            raise EngineError(f"{Path(f).name}: {e}. HEIC needs \"HEIF Image Extensions\" and \"HEVC Video Extensions\", RAW \"Raw Image Extension\" of the Microsoft Store (the owner's step), or save it as JPG on the phone") from None
        im = Image.open(out)
        im.load()
        return im.convert("RGB")


def spelled(a, b):
    """How many letters differ, spaces and the kind of quote marks aside."""
    a, b = (re.sub(r"\s+", "", x).translate(str.maketrans("‘’“”–—", "''\"\"--")) for x in (a, b))
    row = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        last, row[0] = row[0], i
        for j, y in enumerate(b, 1):
            last, row[j] = row[j], min(row[j] + 1, row[j - 1] + 1, last + (x != y))
    return row[-1], len(a)


@verb("read", "F [--language en] [--box x,y,w,h] [--expect \"WORDS\"]", "the words in a picture and where they stand, by Windows' own reader; --expect: counts wrong letters", {"--language": {"default": "en"}, "--box": {}, "--expect": {}})
def read(o):
    p = one(o)
    a, x0, y0 = p.a if p.alpha is None else p.a * p.alpha[..., None] + 1 - p.alpha[..., None], 0, 0
    if o.box:
        x0, y0, w, h = (int(v) for v in numbers(o.box, 4, "--box"))
        a = a[max(y0, 0):y0 + h, max(x0, 0):x0 + w]
        if min(a.shape[:2]) < 4:
            raise EngineError("--box lies outside the picture")
    have = json.loads(windows("ConvertTo-Json @([Windows.Media.Ocr.OcrEngine]::AvailableRecognizerLanguages | % { $_.LanguageTag })"))
    have = [have] if isinstance(have, str) else have
    tag = next((x for x in have if x.lower() == o.language.lower()), None) or next((x for x in have if x.lower().split("-")[0] == o.language.lower().split("-")[0]), None)
    if not tag:
        raise EngineError(f"Windows on this PC reads {', '.join(have) or 'no language'}, not {o.language}: it has no reader for Hindi and Bengali at all, one for Japanese comes with its language pack (the owner's step)")
    best = None
    with tempfile.TemporaryDirectory() as t:
        for n, k in enumerate((max(1.0, min(4.0, 1600 / max(a.shape[:2]))), 1.0, 2.5)):   # small letters are read only when enlarged, very large ones only when not
            if k * max(a.shape[:2]) > 9000 or n and best and best[0] >= 0.5:
                continue
            q = cv().resize(a, None, fx=k, fy=k, interpolation=cv().INTER_CUBIC) if k != 1 else a
            q = np.pad(q, ((40, 40), (40, 40), (0, 0)), "edge")   # words at the very edge are left out otherwise
            f = Path(t, f"{n}.png")
            image(np.clip(q, 0, 1)).save(f)
            got = json.loads(windows("""$e = [Windows.Media.Ocr.OcrEngine]::TryCreateFromLanguage((New-Object Windows.Globalization.Language $env:KIT_TAG))
$r = Get ($e.RecognizeAsync((Bitmap $env:KIT_IN))) ([Windows.Media.Ocr.OcrResult])
ConvertTo-Json -Depth 5 -Compress @{ lines = @($r.Lines | % { @{ text = $_.Text; words = @($_.Words | % { $b = $_.BoundingRect; ,@($b.X, $b.Y, $b.Width, $b.Height) }) } }) }""", **{"in": f, "tag": tag}))["lines"]
            lines = []
            for i in got:
                w = np.array(i["words"], float).reshape(-1, 4)
                l, u, r_, d = w[:, 0].min(), w[:, 1].min(), (w[:, 0] + w[:, 2]).max(), (w[:, 1] + w[:, 3]).max()
                lines.append((i["text"], [round((v - 40) / k + s) for v, s in ((l, max(x0, 0)), (u, max(y0, 0)))] + [round(v / k) for v in (r_ - l, d - u)]))
            text = "\n".join(x for x, _ in lines)
            good = 1 - spelled(o.expect, text)[0] / max(spelled(o.expect, text)[1], 1) if o.expect else min(len(re.sub(r"\W", "", text)) / 12, 1)
            if best is None or good > best[0]:
                best = good, text, lines
    say = [f"{','.join(map(str, b))}  {t}" for t, b in best[2]] or ["no words found"]
    if o.expect:
        n, m = spelled(o.expect, best[1])
        say.append(f"{'OK' if not n else 'WRONG'}: {n} of {m} letters differ" + ("" if not n else f": '{o.expect}' is asked, '{' '.join(best[1].split())}' stands there"))
    out = Path(f"{o.out}.json")
    out.write_text(json.dumps([{"text": t, "box": b} for t, b in best[2]], ensure_ascii=False, indent=1), "utf-8")
    return {"files": [out], "say": say}


@verb("pages", "DOC.pdf [--dpi 150] [--only 1-3,7]", "the pages of a PDF as pictures, numbered; pictures to a PDF: image pdf", {"--dpi": WHOLE(150), "--only": {}})
def pdf_pages(o):
    if len(o.files) != 1 or not Path(o.files[0]).is_file() or Path(o.files[0]).open("rb").read(1024).find(b"%PDF") < 0:
        raise EngineError("give one PDF file")
    if not 20 <= o.dpi <= 1200:
        raise EngineError("--dpi 20 to 1200")
    load = "$f = Get ([Windows.Storage.StorageFile]::GetFileFromPathAsync($env:KIT_IN)) ([Windows.Storage.StorageFile]); $d = Get ([Windows.Data.Pdf.PdfDocument]::LoadFromFileAsync($f)) ([Windows.Data.Pdf.PdfDocument]);\n"
    f = Path(o.files[0]).resolve()
    try:
        n = int(windows(load + "$d.PageCount", **{"in": f}))
    except EngineError as e:
        raise EngineError(f"{f.name}: {e} (a damaged file, or one with a password)") from None
    want = list(range(1, n + 1))
    if o.only:
        if not re.fullmatch(r"\d+(-\d+)?(,\d+(-\d+)?)*", o.only):
            raise EngineError("--only 1-3,7")
        want = sorted({i for x in o.only.split(",") for i in range(int(x.split("-")[0]), int(x.split("-")[-1]) + 1)})
        if want[0] < 1 or want[-1] > n:
            raise EngineError(f"the file has {n} pages")
    Path(o.out).parent.mkdir(parents=True, exist_ok=True)
    windows(load + """foreach ($i in $env:KIT_WANT.Split(',')) {
  $p = $d.GetPage([uint32]$i - 1); $q = New-Object Windows.Data.Pdf.PdfPageRenderOptions
  $w = [Math]::Round($p.Size.Width * $env:KIT_DPI / 96); $h = [Math]::Round($p.Size.Height * $env:KIT_DPI / 96); $q.DestinationWidth = [uint32]$w; $q.DestinationHeight = [uint32]$h
  foreach ($try in 1, 2) {   # with a screen set to 150 % Windows draws half as many points again
    $s = Out-To ('{0}-{1:d3}.png' -f $env:KIT_OUT, [int]$i); Do-It ($p.RenderToStreamAsync($s, $q))
    $got = (Get ([Windows.Graphics.Imaging.BitmapDecoder]::CreateAsync($s)) ([Windows.Graphics.Imaging.BitmapDecoder])).PixelWidth; $s.Dispose()
    if ([Math]::Abs($got - $w) -le 1) { break }
    $q.DestinationWidth = [uint32][Math]::Round($w * $w / $got); $q.DestinationHeight = [uint32][Math]::Round($h * $w / $got) }
  $p.Dispose() }""", **{"in": f, "want": ",".join(map(str, want)), "dpi": o.dpi, "out": Path(o.out).resolve()})
    files = [Path(f"{o.out}-{i:03d}.png") for i in want]
    for x in files:   # paper is white: no clear parts
        q = take(x)
        image(q.a if q.alpha is None else q.a * q.alpha[..., None] + 1 - q.alpha[..., None]).save(x)
    return {"files": files, "say": [f"{len(want)} of {n} pages at {o.dpi} dpi, {take(files[0]).w}x{take(files[0]).h}"]}


# ---- shape and depth: seams, distance, hair, HDR
def seams(e, n, keep):
    """The n paths from top to bottom that nobody misses, for each point its turn (0: stays)."""
    h, w = e.shape[:2]
    at, turn = np.tile(np.arange(w), (h, 1)), np.zeros((h, w), int)
    g, m = e.copy(), keep.copy()
    rows = np.arange(h)
    for t in range(1, n + 1):
        W = g.shape[1]
        l, r = np.roll(g, 1, 1), np.roll(g, -1, 1)
        l[:, 0], r[:, -1] = g[:, 0], g[:, -1]
        u = np.vstack([g[:1], g[:-1]])
        across = np.abs(l - r).sum(-1)   # what the neighbours cost that meet after the cut
        left, right = across + np.abs(u - l).sum(-1), across + np.abs(u - r).sum(-1)
        cost, way = across + m, np.zeros((h, W), np.int8)
        inf = np.full(1, 1e9)
        for y in range(1, h):
            c = cost[y - 1]
            three = np.stack([np.concatenate([inf, c[:-1]]) + left[y], c + across[y], np.concatenate([c[1:], inf]) + right[y]])
            way[y] = three.argmin(0) - 1
            cost[y] = three.min(0) + m[y]
        x = int(cost[-1].argmin())
        path = np.empty(h, int)
        for y in range(h - 1, -1, -1):
            path[y] = x
            x += int(way[y, x])
        turn[rows, at[rows, path]] = t
        on = np.ones((h, W), bool)
        on[rows, path] = False
        g, m, at = g[on].reshape(h, W - 1, -1), m[on].reshape(h, W - 1), at[on].reshape(h, W - 1)
    return turn


@verb("reshape", "F --size WxH [--mask KEEP]", "another shape without squashing or cropping: empty parts are taken out or doubled, the masked thing stays", {"--size": {"required": True}, "--mask": {}})
def reshape(o):
    p, k = one(o), cv()
    W, H = (int(v) for v in numbers(o.size, 2, "--size"))
    if not (W >= 8 and H >= 8) or p.w < 16 or p.h < 16:
        raise EngineError("at least 8 pixels each way, from a picture of 16 or more")
    s = H / p.h if abs(math.log(H / p.h)) <= abs(math.log(W / p.w)) else W / p.w   # one side by scaling, the other by seams
    a = np.dstack([p.a] + ([p.alpha] if p.alpha is not None else []))
    a = np.asarray(k.resize(a, (max(1, round(p.w * s)), max(1, round(p.h * s))), interpolation=k.INTER_AREA if s < 1 else k.INTER_CUBIC), np.float32)
    m = np.asarray(k.resize(mask_of(o.mask, p), a.shape[1::-1], interpolation=k.INTER_AREA), np.float32) if o.mask else np.zeros(a.shape[:2], np.float32)
    tall = a.shape[1] == W
    if tall:
        a, m, W, H = a.transpose(1, 0, 2), m.T, H, W
    now = a.shape[1]
    if not 0.5 <= W / now <= 1.6:
        raise EngineError(f"{now} to {W} is too far: nothing would be left of the room between things. image fit --way blur, or image outpaint")
    if W != now:
        z = min(1.0, 420 / min(a.shape[:2]), 800 / max(a.shape[:2]))   # the paths are searched small and followed at full size
        w, h = round(now * z), max(2, round(a.shape[0] * z))
        g = np.dstack([k.resize(lab(np.ascontiguousarray(a[..., :3])), (w, h), interpolation=k.INTER_AREA) / 100])
        keep = k.resize(np.ascontiguousarray(m), (w, h), interpolation=k.INTER_AREA) * 50
        n = abs(round(w * W / now) - w)
        if n:
            turn = seams(g.astype(np.float32), n, keep)
            if o.mask and (keep[turn > 0] > 25).sum() > 0.02 * turn.astype(bool).sum():
                raise EngineError("beside the masked thing is not enough room for this shape: image outpaint")
            x = np.tile(np.arange(w), (h, 1))
            if W < now:
                at = x[turn == 0].reshape(h, w - n).astype(np.float32)
            else:   # the same paths, each a second time
                at = np.sort(np.concatenate([np.where(turn == 0, x, x - 0.25).ravel(), (x + 0.25)[turn > 0]]).reshape(1, -1), 1) if h == 1 else np.stack([np.sort(np.concatenate([np.where(t > 0, x[0] - 0.25, x[0]), (x[0] + 0.25)[t > 0]])) for t in turn]).astype(np.float32)
            gone = soft(np.asarray(at - np.linspace(0, w - 1, at.shape[1], dtype=np.float32), np.float32), 0.8)
            gone = k.resize(gone, (W, a.shape[0]), interpolation=k.INTER_LINEAR) / z
            mx = np.linspace(0, now - 1, W, dtype=np.float32)[None] + gone
        else:
            mx = np.tile(np.linspace(0, now - 1, W, dtype=np.float32), (a.shape[0], 1))
        my = np.tile(np.arange(a.shape[0], dtype=np.float32)[:, None], (1, W))
        a = k.remap(np.ascontiguousarray(a), mx.astype(np.float32), my, k.INTER_CUBIC, borderMode=k.BORDER_REPLICATE)
    if tall:
        a = a.transpose(1, 0, 2)
    a = np.clip(a, 0, 1)
    return {"files": [give(o, a[..., :3], a[..., 3] if p.alpha is not None else None, p.deep)], "say": [f"{p.w}x{p.h} -> {a.shape[1]}x{a.shape[0]}"]}


def by_depth(a, d, focus, radius, layers=14):
    """Blur that grows with the distance from the sharp plane; from far to near, so a sharp edge in front stays sharp and a soft one spreads."""
    l, k = linear(a), cv()
    edge = np.linspace(0, 1, layers + 1)
    out = np.zeros_like(l)
    for i in range(layers):   # 0 is far
        lo, hi = edge[i], edge[i + 1]
        step = 1 / layers
        m = np.clip(np.minimum(d - lo, hi - d) / (step * 0.5) + 1, 0, 1).astype(np.float32) if 0 < i < layers - 1 else np.clip(((hi - d) if i == 0 else (d - lo)) / (step * 0.5) + 1, 0, 1).astype(np.float32)
        far = abs((lo + hi) / 2 - focus)
        r = radius * max(0.0, far - step * 0.5) / max(focus, 1 - focus)
        if not m.any():
            continue
        if r < 0.4:
            c, w = l * m[..., None], m
        else:   # a disc of any size: the two whole ones around it, mixed
            n, t = int(r), r - int(r)
            size = 2 * n + 3
            z = np.zeros((size, size), np.float32)
            z[1:-1, 1:-1] = disc(n) / disc(n).sum() * (1 - t)
            z += disc(n + 1) / disc(n + 1).sum() * t
            c, w = k.filter2D(l * m[..., None], -1, z, borderType=k.BORDER_REFLECT), k.filter2D(m, -1, z, borderType=k.BORDER_REFLECT)
        full = np.clip(w, 0, 1)[..., None]
        out = c / np.maximum(w, 1e-4)[..., None] * full + out * (1 - full) if i else c / np.maximum(w, 1e-4)[..., None]
    return np.clip(coded(out), 0, 1)


@verb("depth-blur", "F [--depth D.png] [--focus x,y] [--radius 14]", "blur that grows with distance, sharp where --focus points; --depth: white is near, else the model draws it (GPU)", {"--depth": {}, "--focus": {}, "--radius": NUM(14.0), **SEED})
def depth_blur(o):
    p = one(o)
    if not 1 <= o.radius <= 120:
        raise EngineError("--radius 1 to 120")
    at = points(o.focus, 1, "--focus")[0] if o.focus else None
    if at is not None and not (0 <= at[0] < p.w and 0 <= at[1] < p.h):
        raise EngineError("--focus lies outside the picture")
    if o.depth:
        d = mask_of(o.depth, p)
    else:
        f = step(o, "depth", "edit", o.files[0], "--mp", "1", "--seed", o.seed, "--text", DEPTH)
        d = np.asarray(cv().resize(light(take(f).a), (p.w, p.h), interpolation=cv().INTER_CUBIC), np.float32)
        r = max(2, min(p.w, p.h) // 80)
        d = even_out(light(p.a), d, r, 1e-3)   # drawn shading goes, the edges of the picture stay
    lo, hi = np.percentile(d, (0.5, 99.5))
    if hi - lo < 0.04:
        raise EngineError("the depth picture is one tone: white near, black far")
    d = np.clip((d - lo) / (hi - lo), 0, 1).astype(np.float32)
    x, y = (int(v) for v in at) if at is not None else (0, 0)
    e = max(1, min(p.w, p.h) // 100)
    focus = float(np.median(d[max(0, y - e):y + e + 1, max(0, x - e):x + e + 1])) if at is not None else 1.0
    return {"files": [give(o, by_depth(p.a, d, focus, o.radius), p.alpha, p.deep), give(o, np.repeat(d[..., None], 3, 2), tail="-depth")], "say": [f"sharp at depth {focus:.2f} (0 far, 1 near)"]}


def guess(a, sure, no, reach):
    """(cover, trust): what a point is when figure and ground beside it are smooth; trust falls where their mix does not give the colour that is there."""
    def spread(on):
        c, w = np.zeros_like(a), np.zeros(a.shape[:2], np.float32)
        for s in (reach / 4, reach, reach * 3):   # near colours first, far ones only where no near one is
            n = soft(on.astype(np.float32), s)
            q = soft(a * on[..., None], s) / np.maximum(n, 1e-5)[..., None]
            t = np.clip(n * 50, 0, 1) * (1 - w)
            c, w = c + q * t[..., None], w + t
        return c / np.maximum(w, 1e-4)[..., None]
    f, b = spread(sure), spread(no)
    d = f - b
    x = np.clip(((a - b) * d).sum(-1) / np.maximum((d * d).sum(-1), 1e-4), 0, 1)
    off = np.sqrt(((a - b - x[..., None] * d) ** 2).sum(-1))
    return x.astype(np.float32), (np.exp(-(off / 0.06) ** 2) * np.clip((d * d).sum(-1) / 0.04, 0, 1)).astype(np.float32)


def matting(a, known, m, r=1, eps=1e-6, turns=250):
    """Closed form matting (Levin 2008): the colours of a small window lie on one line between figure and ground. Solved by conjugate gradients, the large matrix is never built."""
    k = cv()
    n = (2 * r + 1) ** 2
    b = lambda x: k.boxFilter(x, -1, (2 * r + 1,) * 2, normalize=False, borderType=k.BORDER_CONSTANT)
    I = a.astype(np.float64)
    inside = np.zeros(a.shape[:2])   # only whole windows count
    inside[r:-r, r:-r] = 1
    mu = np.dstack([b(I[..., c]) for c in range(3)]) / n
    cov = np.empty((*a.shape[:2], 3, 3))
    for i in range(3):
        for j in range(3):
            cov[..., i, j] = b(I[..., i] * I[..., j]) / n - mu[..., i] * mu[..., j] + (eps / n) * (i == j)
    inv = np.linalg.inv(cov)
    count = b(inside)
    lam = known.astype(np.float64)

    def L(x):
        mean = b(x) / n
        c = np.dstack([b(I[..., i] * x) / n - mu[..., i] * mean for i in range(3)])
        g = np.einsum("...ij,...j->...i", inv, c)
        h = mean - (g * mu).sum(-1)
        return count * x - sum(b(g[..., i] * inside) * I[..., i] for i in range(3)) - b(h * inside)
    x = m.astype(np.float64)
    res = lam * m - (L(x) + lam * x)
    pre = 1 / (count + lam + 1e-6)
    z = pre * res
    d, old = z.copy(), float((res * z).sum())
    first = old
    for _ in range(turns):
        q = L(d) + lam * d
        t = old / max(float((d * q).sum()), 1e-30)
        x += t * d
        res -= t * q
        z = pre * res
        new = float((res * z).sum())
        if new < first * 1e-7:
            break
        d, old = z + new / old * d, new
    return np.clip(x, 0, 1).astype(np.float32)


def own_colours(a, m):
    """The figure's colour under every half clear point: from coarse to fine, so that figure and ground together give the picture (Germer 2020)."""
    k, (h, w) = cv(), m.shape
    F = B = None
    size = 1
    while True:
        W, H = min(w, size), min(h, size)
        i, x = (k.resize(q, (W, H), interpolation=k.INTER_AREA).astype(np.float32).reshape(H, W, -1) for q in (a, m))
        if F is None:
            F, B = i.copy(), i.copy()
        else:
            F, B = (k.resize(q, (W, H), interpolation=k.INTER_NEAREST).reshape(H, W, 3) for q in (F, B))
        for _ in range(12 if max(W, H) <= 32 else 3):
            sf, sb, sw = np.zeros_like(F), np.zeros_like(B), np.zeros_like(x)
            for ax, by in ((0, 1), (0, -1), (1, 1), (1, -1)):   # the neighbours, nearer ones in tone count more
                near = lambda q: np.roll(q, by, ax)
                t = 1e-3 + 1e-1 * np.abs(x - near(x))
                sf, sb, sw = sf + t * near(F), sb + t * near(B), sw + t
            f, g = sf / sw, sb / sw
            off = (i - x * f - (1 - x) * g) / (x * x + (1 - x) ** 2 + sw)
            F, B = np.clip(f + x * off, 0, 1), np.clip(g + (1 - x) * off, 0, 1)
        if W == w and H == h:
            return F.astype(np.float32)
        size *= 2


@verb("hair", "F --mask M [--reach 14]", "a cut-out with fine edges: hair, fur, smoke; rough mask from image mask or a cut-out; --reach: length of strands", {"--mask": {"required": True}, "--reach": NUM(14.0)})
def hair(o):
    p = one(o)
    q = take(o.mask) if Path(o.mask).is_file() else None
    m = q.alpha if q and q.alpha is not None and (q.w, q.h) == (p.w, p.h) else mask_of(o.mask, p)
    if not 2 <= o.reach <= 200:
        raise EngineError("--reach 2 to 200 pixels")
    d = far_in(np.pad(m > 0.5, 1, "edge"))[1:-1, 1:-1]
    sure, no = d > min(max(o.reach * 0.35, 3), max(float(d.max()) * 0.5, 1)), d < -o.reach   # strands go out of a figure, far less into it
    if not sure.any() or not no.any():
        raise EngineError("the mask leaves no sure figure or no sure ground: less --reach, or another mask")
    ys, xs = np.nonzero(~sure & ~no)
    e = 24
    y0, y1, x0, x1 = max(ys.min() - e, 0), ys.max() + e, max(xs.min() - e, 0), xs.max() + e
    s = np.s_[y0:y1, x0:x1]
    known = (sure | no)[s]
    x = np.where(sure, 1, 0).astype(np.float32)
    g, t = guess(p.a, sure, no, o.reach)
    part = matting(p.a[s], np.where(known, 100, 0.3 * t[s]), np.where(known, x[s], g[s]).astype(np.float32))
    x[s] = np.where(known, x[s], np.clip((part - 0.02) / 0.96, 0, 1))
    x = x if p.alpha is None else x * p.alpha
    a = np.where((x > 0)[..., None], own_colours(p.a, x), p.a)
    return {"files": [give(o, np.where((x >= 0.999)[..., None], p.a, a), x, p.deep), give(o, np.repeat(x[..., None], 3, 2), tail="-mask")], "say": [f"{((x > 0.02) & (x < 0.98)).mean():.1%} half clear"]}


@verb("hdr", "F [--peak 1000] [--from 0.75]", "a still for HDR screens (.avif and .png, HLG): white stays paper white, lights shine; --from: where light begins", {"--peak": NUM(1000.0), "--from": {"dest": "start", "type": float, "default": 0.75}})
def hdr(o):
    p = one(o)
    if not 300 <= o.peak <= 1000 or not 0.3 <= o.start <= 0.98:
        raise EngineError("--peak 300 to 1000 nits, --from 0.3 to 0.98")
    l = linear(p.a) @ np.array([[0.6274, 0.0691, 0.0164], [0.3293, 0.9195, 0.0880], [0.0433, 0.0114, 0.8956]], np.float32)   # Rec.709 light in Rec.2020
    top = l.max(-1, keepdims=True)
    t = np.clip((top - linear(np.float32(o.start))) / (1 - linear(np.float32(o.start))), 0, 1)
    nits = 203 * l * (1 + (o.peak / 203 - 1) * t ** 2.2)   # 203 nits: the white of a page (ITU BT.2408)
    y = np.maximum(nits @ np.array([0.2627, 0.6780, 0.0593], np.float32), 1e-6)[..., None] / 1000
    e = np.clip(nits / 1000 * y ** (1 / 1.2 - 1), 0, 1)   # what the screen's own curve will undo
    v = np.where(e <= 1 / 12, np.sqrt(3 * e), 0.17883277 * np.log(np.maximum(12 * e - 0.28466892, 1e-9)) + 0.55991073)
    png = give(o, np.clip(v, 0, 1).astype(np.float32), None, True)
    b = png.read_bytes()
    mark = b"cICP" + bytes([9, 18, 0, 1])   # Rec.2020, HLG, RGB, full range
    b = b[:33] + struct.pack(">I", 4) + mark + struct.pack(">I", zlib.crc32(mark)) + b[33:]
    png.write_bytes(b)
    out = Path(f"{o.out}.avif")
    ff("-i", png, "-vf", "scale=out_color_matrix=bt2020:out_range=tv,format=yuv420p10le" if p.w % 2 == 0 and p.h % 2 == 0 else "scale=out_color_matrix=bt2020:out_range=tv,format=yuv444p10le", "-c:v", "libaom-av1", "-still-picture", "1", "-crf", "14", "-cpu-used", "5", "-color_primaries", "bt2020", "-color_trc", "arib-std-b67", "-colorspace", "bt2020nc", "-color_range", "tv", "-frames:v", "1", out)
    return {"files": [out, png], "say": [f"HLG, Rec.2020, lights to {float(nits.max()):.0f} nits, {float((t > 0).mean()):.1%} of the picture above {o.start}" + (", clear parts are lost" if p.alpha is not None else "")]}


# ---- with the models: several steps as one order; needs ComfyUI and the graphics card
def step(o, name, *a):
    """One verb of media.py inside another; its file. It keeps the GPU queue and its rules."""
    import media
    out = f"{o.out}-{name}"
    if media.main(["image", *map(str, a), "--out", out, "--wait", str(o.wait)]):
        raise EngineError(f"the step {name} failed")
    return Path(out + ".png")


@verb("remove", "F --what \"cup\" | --mask M [--text \"the empty table goes on\"] [--grow 12]", "takes a thing, a person or writing out of a picture and looks whether it is gone (GPU)", {"--what": {}, "--mask": {}, "--text": {}, "--grow": WHOLE(12), **SEED})
def remove(o):
    one(o)
    if bool(o.what) == bool(o.mask):
        raise EngineError("--what \"cup\", or --mask M")
    m = Path(o.mask) if o.mask else step(o, "mask", "mask", o.files[0], "--what", o.what, "--grow", o.grow)
    r = step(o, "raw", "inpaint", o.files[0], "--mask", m, "--fill", "--seed", o.seed, "--text", o.text or "only the empty background goes on here, the same surface, light and grain as around it; no object, no person, no letters")
    out = Path(f"{o.out}.png")
    patient(lambda: r.replace(out))
    say = []
    if o.what:
        try:   # the same question again: silence is what we want to hear
            z = light(take(step(o, "again", "mask", out, "--what", o.what)).a) > 0.5
            b = cv().dilate((light(take(m).a) > 0.5).astype(np.uint8), disc(8)) > 0
            say = [f"FLAG: '{o.what}' is still found in that place: another --seed, or more --grow" if (z & b).sum() > 0.1 * b.sum() else f"gone from its place; '{o.what}' stands elsewhere too" if z.any() else "gone"]
        except EngineError as e:
            if "nothing found" not in str(e):
                raise
            say = [f"'{o.what}' is no longer found"]
    return {"files": [out], "say": say}


@verb("replace", "F --what \"cup\" | --mask M --text \"a red glass\" [--grow 8]", "swaps a thing, clothes or the sky for another by words; the rest stays (GPU)", {"--what": {}, "--mask": {}, "--text": {"required": True}, "--grow": WHOLE(8), "--fill": YES, **SEED})
def replace(o):
    one(o)
    if bool(o.what) == bool(o.mask):
        raise EngineError("--what \"cup\", or --mask M")
    m = Path(o.mask) if o.mask else step(o, "mask", "mask", o.files[0], "--what", o.what, "--grow", o.grow)
    r, out = step(o, "raw", "inpaint", o.files[0], "--mask", m, "--seed", o.seed, "--text", o.text, *(["--fill"] if o.fill or "sky" in (o.what or "").lower() else [])), Path(f"{o.out}.png")
    patient(lambda: r.replace(out))
    return {"files": [out], "say": ["a new sky does not change the light on the ground: look"] if "sky" in (o.what or "").lower() else []}


@verb("restore", "F [--by 2]", "an old or damaged photo: scratches and stains away, then sharper; the face is compared (GPU)", {"--by": NUM(2.0), **SEED})
def restore(o):
    one(o)
    a = step(o, "mended", "edit", o.files[0], "--hold", "--seed", o.seed, "--text", "Repair this old photo: scratches, dust, folds and stains are gone. The same people, faces, clothes, light and framing")
    out = Path(f"{o.out}.png")
    if o.by > 1:
        big = step(o, "large", "upscale", a, "--by", o.by)
        patient(lambda: big.replace(out))
    else:
        out.write_bytes(a.read_bytes())
    import look
    f = [look.faces(eight(take(x).a)[..., ::-1].copy()) for x in (o.files[0], out)]
    if not f[0] or not f[1]:
        return {"files": [out, a], "say": ["no face to compare: look yourself"]}
    s = float((f[0][0][2] @ f[1][0][2].T).item() / np.linalg.norm(f[0][0][2]) / np.linalg.norm(f[1][0][2]))
    return {"files": [out, a], "say": [f"likeness of the largest face {s:.2f}" + (": FLAG, another person (0.363 or more is the same)" if s < 0.363 else "")]}


@verb("keep-light", "NEW SOURCE", "colours of NEW, every line and tone of SOURCE: after colouring or a new style", {})
def keep_light(o):
    a, b = one(o, 2)
    c = scaled(a.a, b.w, b.h) if (a.w, a.h) != (b.w, b.h) else a.a
    if abs(a.w / a.h - b.w / b.h) > 0.03:
        raise EngineError("both pictures need the same shape")
    l, s = lab(c), lab(b.a)
    l[..., 0] = s[..., 0]
    e = even_out(s[..., 0] / 100, l[..., 1] / 100, max(2, min(b.w, b.h) // 300), 1e-4) * 100, even_out(s[..., 0] / 100, l[..., 2] / 100, max(2, min(b.w, b.h) // 300), 1e-4) * 100   # colours follow the source's edges
    l[..., 1], l[..., 2] = e
    return {"files": [give(o, np.clip(unlab(l), 0, 1), b.alpha, b.deep)]}


@verb("colour-in", "F [REF] [--text \"red scarf, green door\"] [--lines]", "colours a black and white photo or line art, by words or a reference; every line stays the source's (GPU)", {"--text": {}, "--lines": YES, **SEED})
def colour_in(o):
    if len(o.files) not in (1, 2):
        raise EngineError("one picture, and a second one as the reference for colours")
    t = ("Colour <Picture 1> with the colours of <Picture 2>. " if len(o.files) == 2 else "Colour this black and white picture in natural colours. ") + "Keep every line, person, face and the framing exactly where it is. " + (o.text or "")
    r = step(o, "raw", "edit", *o.files, "--seed", o.seed, "--text", t)
    p, c, out = take(o.files[0]), take(r), Path(f"{o.out}.png")
    a = scaled(c.a, p.w, p.h)
    if o.lines:   # line art: the lines multiplied over the colours, paper lets them through
        g = light(p.a)
        image(np.clip(a * np.clip(g / max(float(np.quantile(g, 0.9)), 0.1), 0, 1)[..., None], 0, 1)).save(out)
    else:
        o.files = [str(r), o.files[0]]
        return keep_light(o)
    return {"files": [out]}


@verb("tries", "[REF ...] --text \"...\" [--count 4] [--aspect 16:9] [--mp 2] [--seed 1]", "several pictures from the same words with different seeds, and a board to choose from (GPU)", {"--text": {"required": True}, "--count": WHOLE(4), "--aspect": {"default": "16:9"}, "--mp": NUM(2.0), "--seed": WHOLE(1)})
def tries(o):
    import look
    if not 2 <= o.count <= 16:
        raise EngineError("--count 2 to 16")
    fs = [step(o, f"seed{o.seed + i}", "make", *o.files, "--text", o.text, "--aspect", o.aspect, "--mp", o.mp, "--seed", o.seed + i) for i in range(o.count)]
    look.board(fs, f"{o.out}-board.png")
    return {"files": [Path(f"{o.out}-board.png"), *fs], "say": ["look at the board; the seed stands in each name"]}


@verb("ink", "SKETCH|PHOTO [--what sketch|photo] [--weight 1]", "a rough sketch or a photo becomes clean ink: drawn by the model, then cleaned to pure lines (GPU)", {"--what": {"choices": ["sketch", "photo"], "default": "sketch"}, "--weight": NUM(1.0), **SEED})
def ink(o):
    one(o)
    t = {"sketch": "Redraw this rough sketch as finished clean black ink lines on white paper. One even line for each contour, construction lines gone, no grey, no shading. Same pose, faces, proportions and framing",
         "photo": "Redraw this as clean black line art on white, thin even lines, no grey, no shading. Same person, pose, clothes and framing"}[o.what]
    r = step(o, "raw", "edit", o.files[0], "--seed", o.seed, "--text", t)
    import media
    return VERBS[("image", "lines")][0](media.own(VERBS[("image", "lines")], ["image", "lines", str(r), "--weight", str(o.weight), "--out", o.out]))


@verb("mask-point", "F --at \"x,y x,y\" [--not \"x,y\"] [--grow 0]", "chooses the thing under a point; --not: a point that does not belong to it (GPU)", {"--at": {"required": True}, "--not": {"dest": "off"}, "--grow": WHOLE(0)})
def mask_point(o):
    import engine, media
    p = one(o)
    src = beside_nothing(p.a)   # upright, as the points were read
    dots = lambda t: json.dumps([{"x": int(x), "y": int(y)} for x, y in points(t)])
    if any(not (0 <= x < p.w and 0 <= y < p.h) for x, y in points(o.at)):
        raise EngineError("--at lies outside the picture")
    g = media.Graph()
    c = g.add("CheckpointLoaderSimple", ckpt_name="sam3.1_multiplex_fp16.safetensors")
    text = lambda t: g.add("PrimitiveString", value=t)
    more = {"negative_coords": text(dots(o.off))} if o.off else {}
    m = g.add("SAM3_Detect", model=c, image=g.add("LoadImage", image=engine.put(src)), positive_coords=text(dots(o.at)), threshold=0.5, refine_iterations=2, individual_masks=False, **more)
    g.add("SaveImage", images=g.add("MaskToImage", mask=g.add("GrowMask", mask=m, expand=o.grow) if o.grow else m), filename_prefix="kit/i")
    try:
        r = engine.run(g, out=o.out, tag="image.mask-point", size=f"{p.w}x{p.h}")
    finally:
        shutil.rmtree(src.parent, ignore_errors=True)
    n = float((light(take(r["files"][0]).a) > 0.5).mean())
    if not n:
        raise EngineError("nothing found at that point")
    return {**r, "say": [f"mask covers {n:.1%} of the picture"]}


@verb("count", "F --what \"cup\" [--most 20]", "counts things and gives their boxes (GPU)", {"--what": {"required": True}, "--most": WHOLE(20), "--sure": NUM(0.5)})
def count(o):
    import engine, media
    p = one(o)
    src = beside_nothing(p.a)
    g = media.Graph()
    c = g.add("CheckpointLoaderSimple", ckpt_name="sam3.1_multiplex_fp16.safetensors")
    m = g.add("SAM3_Detect", model=c, image=g.add("LoadImage", image=engine.put(src)), conditioning=g.add("CLIPTextEncode", clip=media.Graph.out(c, 1), text=media.sam3_words(o.what, o.most)), threshold=o.sure, individual_masks=True)
    g.add("SaveImage", images=g.add("MaskToImage", mask=m), filename_prefix="kit/i")
    try:
        r = engine.run(g, out=f"{o.out}-part", tag="image.count", size=f"{p.w}x{p.h}")
    finally:
        shutil.rmtree(src.parent, ignore_errors=True)
    im, n, say = eight(p.a), 0, []
    for f in r["files"]:   # one mask for each thing
        z = light(take(f).a) > 0.5
        if z.any():
            ys, xs = np.nonzero(z.any(1))[0], np.nonzero(z.any(0))[0]
            n += 1
            b = int(xs[0]), int(ys[0]), int(xs[-1] - xs[0] + 1), int(ys[-1] - ys[0] + 1)
            say.append(f"{n}: {','.join(map(str, b))}")
            cv().rectangle(im, b[:2], (b[0] + b[2], b[1] + b[3]), (255, 40, 40), 3)
            cv().putText(im, str(n), (b[0] + 6, b[1] + 28), cv().FONT_HERSHEY_SIMPLEX, 1, (255, 40, 40), 3)
    return {**r, "files": [give(o, im.astype(np.float32) / 255)], "say": [f"{n} x {o.what}", *say]}


@verb("continuity", "A B --what \"shirt,cup,hair\"", "what differs between two stills of one scene: for each thing its colour, size and whether it is there (GPU)", {"--what": {"required": True}})
def continuity(o):
    a, b = one(o, 2)
    say = []
    for i, w in enumerate(x.strip() for x in o.what.split(",") if x.strip()):
        got = []
        for f, p, n in ((o.files[0], a, "a"), (o.files[1], b, "b")):
            try:
                m = light(take(step(o, f"{n}{i}", "mask", f, "--what", w)).a) > 0.5
                got.append((lab(p.a)[m].mean(0), m.mean()))
            except EngineError as e:
                if "nothing found" not in str(e):
                    raise
                got.append(None)
        if None in got:
            say.append(f"FLAG {w}: " + ("in neither picture" if got == [None, None] else f"only in the {'second' if got[0] is None else 'first'} picture"))
            continue
        d = got[1][0] - got[0][0]
        e, s = float(np.hypot(d[1], d[2])), got[1][1] / got[0][1]
        say.append(f"{'FLAG' if e > 10 or abs(d[0]) > 18 else 'OK'} {w}: colour {e:.0f} apart, brightness {d[0]:+.0f}, size x{s:.2f}")
    return {"files": [], "say": say}


@verb("reword", "F --box x,y,w,h --text \"NEW WORDS\" [--font F]", "other words in a sign or a title: the old ones painted out, the new ones set in their colour and size (GPU)", {"--box": {"required": True}, "--text": {"required": True}, "--font": {}, **SEED})
def reword(o):
    p = one(o)
    x, y, w, h = boxed(o.box, p.w, p.h)
    a = p.a[y:y + h, x:x + w]
    g = light(a)
    on = g > cv().threshold(eight(g), 0, 255, cv().THRESH_OTSU)[0] / 255
    on = ~on if on.mean() > 0.5 else on
    if not on.any() or on.all():
        raise EngineError("no letters in this box")
    c = np.median(a[on & (far_in(np.pad(on, 1))[1:-1, 1:-1] >= 1)] if (far_in(np.pad(on, 1))[1:-1, 1:-1] >= 1).any() else a[on], 0)
    ys, xs = np.nonzero(on.any(1))[0], np.nonzero(on.any(0))[0]
    m = np.zeros((p.h, p.w), np.uint8)
    m[y:y + h, x:x + w] = cv().dilate(on.astype(np.uint8), disc(max(3, h // 14)))
    f = Path(f"{o.out}-mask.png")
    image(np.repeat(m[..., None].astype(np.float32), 3, 2)).save(f)
    r = step(o, "raw", "inpaint", o.files[0], "--mask", f, "--fill", "--seed", o.seed, "--text", "the empty surface goes on, same material, light and grain, no letters")
    q = take(r)
    room_ = xs[-1] - xs[0] + 1, ys[-1] - ys[0] + 1
    rows, size = fitted(o.text, (room_[0] * 1.03, room_[1] * 1.35), None, o.font)
    z, k = lettered("\n".join(rows), size, o.font, hexed(c))
    q = lay(q, z, k, x + xs[0] + (room_[0] - k.shape[1]) / 2, y + ys[0] + (room_[1] - k.shape[0]) / 2)
    return {"files": [give(o, q.a)], "say": [f"letters {hexed(c)}, size {size:.0f}"]}


# ---- eyes: bodies, hands, faces, things in a picture, and new pictures that follow them; ComfyUI and the graphics card
class Eyes:
    """One order to ComfyUI that looks at pictures: masks by word (SAM 3.1), bodies, hands and faces as points (SDPose). Everything comes back under its name."""
    def __init__(self, o, tag):
        import media
        self.o, self.tag, self.g, self.sam, self.sd, self.tmp, self.size = o, tag, media.Graph(), None, None, [], ""
        self.out = media.Graph.out

    def picture(self, p):
        import engine
        f = beside_nothing(p.a, p.alpha)   # upright and in sRGB, as the numbers were read
        self.tmp.append(f)
        self.size = self.size or f"{p.w}x{p.h}"
        return self.g.add("LoadImage", image=engine.put(f))

    def find(self, im, words, each=False, sure=0.5, most=12):
        import media
        self.sam = self.sam or self.g.add("CheckpointLoaderSimple", ckpt_name="sam3.1_multiplex_fp16.safetensors")
        return self.g.add("SAM3_Detect", model=self.sam, image=im, conditioning=self.g.add("CLIPTextEncode", clip=self.out(self.sam, 1), text=media.sam3_words(words, most)), threshold=sure, refine_iterations=2, individual_masks=each)

    def mask(self, name, im, words, **k):
        self.g.add("SaveImage", images=self.g.add("MaskToImage", mask=self.find(im, words, **k)), filename_prefix=f"kit/e.{name}.")

    def pose(self, name, im, what="person", draw=False):
        """Each person is found first and read by itself: on the whole picture the points were worthless in our try."""
        self.sd = self.sd or self.g.add("CheckpointLoaderSimple", ckpt_name="sdpose_wholebody_fp16.safetensors")
        k = self.g.add("SDPoseKeypointExtractor", model=self.sd, vae=self.out(self.sd, 2), image=im, batch_size=1, bboxes=self.out(self.find(im, what, each=True), 1))
        self.g.add("PreviewAny", source=self.g.add("StringConcatenate", string_a=self.g.add("PrimitiveString", value=f"KIT {name}"), string_b=self.g.add("PreviewAny", source=k), delimiter="|"))
        if draw:
            self.g.add("SaveImage", images=self.g.add("SDPoseDrawKeypoints", keypoints=k, draw_body=True, draw_hands=True, draw_face=True, draw_feet=False, stick_width=4, face_point_size=2, score_threshold=0.3, draw_head=True), filename_prefix=f"kit/e.{name}.")

    def run(self):
        """{name: [mask, ...]} as numbers 0 to 1, {name: [person, ...]}; a person is {"body", "face", "left", "right"}: rows of x, y, trust."""
        import engine
        try:
            r = engine.run(self.g, tag=f"image.{self.tag}", size=self.size, wait=self.o.wait)
        finally:
            for f in self.tmp:
                shutil.rmtree(f.parent, ignore_errors=True)
        masks, people = {}, {}
        for f in r["files"]:
            m = take(f).a
            masks.setdefault(Path(f).name.split(".")[1], []).append(m)
            Path(f).unlink(missing_ok=True)
        for t in r["texts"]:
            if t.startswith("KIT ") and "|" in t:
                n, q = t[4:].split("|", 1)
                of = lambda b, w: np.array(b.get(w) or [], np.float32).reshape(-1, 3)
                people[n] = [{"body": of(b, "pose_keypoints_2d"), "face": of(b, "face_keypoints_2d"), "left": of(b, "hand_left_keypoints_2d"), "right": of(b, "hand_right_keypoints_2d")} for b in json.loads(q)[0]["people"]]
        return masks, people


def pose_apart(a, b, wh_a, wh_b):
    """(mean, worst) distance of the same joints of two bodies, as a share of the picture's height; None when too few are seen in both."""
    a, b = a["body"], b["body"]
    n = min(len(a), len(b), 14)   # without the points of the head
    ok = (a[:n, 2] > 0.3) & (b[:n, 2] > 0.3)
    if ok.sum() < 6:
        return None
    d = (a[:n, :2] / np.float32(wh_a) - b[:n, :2] / np.float32(wh_b)) * np.float32([wh_b[0] / wh_b[1], 1])
    d = np.hypot(*d[ok].T)
    return float(d.mean()), float(d.max())


@verb("pose", "F [--to OTHER]", "the bodies, hands and faces of a picture as points and as a drawing; --to: how far apart two poses are (GPU)", {"--to": {}})
def pose(o):
    p = one(o)
    e = Eyes(o, "pose")
    e.pose("a", e.picture(p), draw=True)
    q = take(o.to) if o.to else None
    if q:
        e.pose("b", e.picture(q))
    got, people = e.run()
    out = Path(f"{o.out}.json")
    out.write_text(json.dumps({"size": [p.w, p.h], "people": [{k: np.round(v, 2).tolist() for k, v in b.items()} for b in people["a"]]}), "utf-8")
    seen = [b for b in people["a"] if (b["body"][:, 2] > 0.3).sum() >= 4]
    say = [f"{len(seen)} people"] + [f"person {i}: {int((b['body'][:, 2] > 0.3).sum())} of {len(b['body'])} joints seen, hands {'left ' if (b['left'][:, 2] > 0.3).sum() > 10 else ''}{'right' if (b['right'][:, 2] > 0.3).sum() > 10 else ''}" for i, b in enumerate(seen, 1)]
    if q:
        d = pose_apart(seen[0], people["b"][0], (p.w, p.h), (q.w, q.h)) if seen and people["b"] else None
        say.append("too few joints are seen in both to compare" if d is None else f"{'SAME POSE' if d[0] < 0.05 else 'ANOTHER POSE'}: {d[0]:.1%} of the height apart on average, {d[1]:.1%} at worst")
    return {"files": [give(o, got["a"][0]), out], "say": say}


def line_hold(guide, made):
    """Which share of the guide's lines has an edge of the result beside it; what chance alone would give is taken off."""
    k = cv()
    ink = k.resize((light(guide) < 0.5).astype(np.float32), (made.shape[1], made.shape[0]), interpolation=k.INTER_AREA) > 0.25
    e = k.Canny(eight(soft(made, 1.0)), 40, 110) > 0
    near = k.dilate(e.astype(np.uint8), disc(max(2, min(made.shape[:2]) / 200))) > 0
    chance = float(near.mean())
    return max(0.0, (float(near[ink].mean()) - chance) / max(1 - chance, 1e-3)) if ink.any() else 0.0


@verb("follow", "GUIDE [WHO.png ...] --as pose|line|depth --text \"...\" [--tries 2] [--mp 1]", "a new picture in the pose of another, along a sketch, or in the depth of a room; measures how it held (GPU)",
      {"--as": {"dest": "way", "choices": ["pose", "line", "depth"], "required": True}, "--text": {"required": True}, "--tries": WHOLE(2), "--mp": NUM(1.0), **SEED})
def follow(o):
    if not o.files or not 1 <= o.tries <= 4:
        raise EngineError("which picture shall it follow? and --tries 1 to 4")
    p, g = take(o.files[0]), Path(f"{o.out}-guide.png")
    a = p.a if p.alpha is None else p.a * p.alpha[..., None] + 1 - p.alpha[..., None]
    y = light(a)
    if o.way == "line":
        if y.mean() < 0.15:   # white lines on black
            a = 1 - a
        elif not ((y > 0.8).mean() > 0.75 and np.ptp(a, -1).mean() < 0.05):   # no drawing yet
            import types
            a = take(lines(types.SimpleNamespace(verb="lines", files=[o.files[0]], out=f"{o.out}-guide", start="photo", by=1.0, weight=1.0, least=12, hard=False))["files"][0]).a
    elif o.way == "depth" and np.ptp(a, -1).mean() > 0.03:
        a = take(step(o, "guide", "edit", o.files[0], "--mp", o.mp, "--text", DEPTH, "--seed", o.seed)).a
    image(a).save(g)
    asked = {"pose": f"{o.text}\nExactly the pose of the person in Picture 1: the same arms, hands, legs, head and lean, at the same place and size in the frame. Only the pose comes from Picture 1, not the person, the clothes, the style or the room.",
             "line": f"Finish the line drawing in Picture 1 as this picture: {o.text}\nEvery line stays exactly where it is, nothing is moved, added or left out.",
             "depth": f"{o.text}\nPicture 1 is the depth map of this picture: white is near, black is far. Everything stands exactly where it stands there, in the same size and shape."}[o.way]
    if len(o.files) > 1:
        asked += " The look of the people comes from " + " and ".join(f"Picture {i}" for i in range(2, len(o.files) + 1)) + "."
    best, say = None, []
    for i in range(o.tries):
        f = step(o, f"try{i + 1}", "make", g, *o.files[1:], "--text", asked, "--aspect", f"{p.w}:{p.h}", "--mp", o.mp, "--seed", o.seed + i)
        q = take(f)
        if o.way == "pose":
            e = Eyes(o, "pose")
            e.pose("a", e.picture(p)), e.pose("b", e.picture(q))
            _, people = e.run()
            d = pose_apart(people["a"][0], people["b"][0], (p.w, p.h), (q.w, q.h)) if people["a"] and people["b"] else None
            good, word = (-1, "no body to compare") if d is None else (1 - d[0], f"joints {d[0]:.1%} of the height apart")
            ok = d is not None and d[0] < 0.05
        elif o.way == "line":
            good = line_hold(a, q.a)
            word, ok = f"{good:.0%} of the lines held", good > 0.6
        else:
            small = lambda x: cv().resize(light(x), (64, 64), interpolation=cv().INTER_AREA)
            f2 = take(step(o, f"depth{i + 1}", "edit", f, "--mp", 1, "--text", DEPTH)).a
            good = float(np.corrcoef(small(a).ravel(), small(f2).ravel())[0, 1])
            word, ok = f"depth agrees by {good:.2f} of 1", good > 0.8
        say.append(f"try {i + 1}: {word}")
        if best is None or good > best[0]:
            best = good, q, ok
        if ok:
            break
    if not best[2]:
        say.append("NOT HELD well enough: look at it, or give a clearer guide")
    return {"files": [give(o, best[1].a)], "say": say}


def dummy(d, box, tone):
    """A person as a plain grey dummy that fills the box."""
    x, y, w, h = box
    s = min(w / 0.42, h)   # a body is about 0.42 as wide as high
    cx, top = x + w / 2, y + (h - s) / 2 if s < h * 0.7 else y
    s = min(s, h)
    P = lambda a, b: (cx + a * s, top + b * s)
    d.ellipse([*P(-0.065, 0), *P(0.065, 0.14)], fill=tone)
    d.rounded_rectangle([*P(-0.13, 0.155), *P(0.13, 0.5)], radius=0.05 * s, fill=tone)
    for k in (-1, 1):
        d.line([P(k * 0.13, 0.19), P(k * 0.18, 0.34), P(k * 0.17, 0.5)], fill=tone, width=max(2, int(0.05 * s)), joint="curve")
        d.line([P(k * 0.065, 0.48), P(k * 0.07, 0.98)], fill=tone, width=max(2, int(0.085 * s)))


@verb("layout", "--size WxH --box \"a tall woman in yellow=40,300,290,700\" [--box ...] --text SCENE [--tries 2]", "who stands where: each one is put into its box, then looked for there (GPU)",
      {"--size": {"required": True}, "--box": {"action": "append", "required": True}, "--text": {"required": True}, "--tries": WHOLE(2), "--mp": NUM(1.0), **SEED})
def layout(o):
    from PIL import Image, ImageDraw
    W, H = (int(v) for v in numbers(o.size, 2, "--size"))
    if o.files or not 1 <= len(o.box) <= 5 or not 1 <= o.tries <= 4 or min(W, H) < 64:
        raise EngineError("no file; one to five --box \"words=x,y,w,h\", --tries 1 to 4")
    who = []
    for b in o.box:
        words, _, at = b.rpartition("=")
        x, y, w, h = numbers(at, 4, "--box \"words=x,y,w,h\"")
        if not words.strip() or w < 0.05 * W or h < 0.05 * H or x < 0 or y < 0 or x + w > W or y + h > H:
            raise EngineError(f"--box \"{b}\": words=x,y,w,h inside {W}x{H}, not smaller than a twentieth of it")
        who.append((words.strip(), (x, y, w, h)))
    plan = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(plan)
    tones = ["#8a8a8a", "#b4b4b4", "#6a6a6a", "#9f9f9f", "#c4c4c4"]
    human = r"\b(man|woman|boy|girl|child|person|lady|soldier|samurai|king|queen|dancer|doctor|teacher|mother|father|nurse|farmer|guard|monk|player|singer|driver|waiter|grandmother|grandfather|he|she)\b"
    for (words, b), t in zip(who, tones):
        if re.search(human, words, re.I) and b[3] > b[2]:
            dummy(d, b, t)
        else:
            d.rounded_rectangle([b[0], b[1], b[0] + b[2], b[1] + b[3]], radius=min(b[2:]) * 0.2, fill=t)
    g = Path(f"{o.out}-plan.png")
    g.parent.mkdir(parents=True, exist_ok=True)
    plan.save(g)
    order = sorted(who, key=lambda q: q[1][0])
    side = lambda i: "on the left" if i == 0 and len(order) > 1 else "on the right" if i == len(order) - 1 and len(order) > 1 else "in the middle"
    asked = f"{o.text}\nPicture 1 is only a plan: each grey dummy or grey shape in it is the place of one figure. " + " ".join(f"The one {side(i)} becomes {w}, at exactly this place and height." for i, (w, _) in enumerate(order)) + f" Exactly {len(order)} in all. The white ground of the plan becomes the full scene; no grey dummies are left."
    best, say = None, []
    for i in range(o.tries):
        q = take(step(o, f"try{i + 1}", "make", g, "--text", asked, "--aspect", f"{W}:{H}", "--mp", o.mp, "--seed", o.seed + i))
        e = Eyes(o, "layout")
        im = e.picture(q)
        for n, (w, _) in enumerate(who):
            e.mask(str(n), im, w)
        got, _ = e.run()
        ok, words = 0, []
        for n, (w, (x, y, bw, bh)) in enumerate(who):
            m = light(got[str(n)][0]) > 0.5 if str(n) in got else np.zeros((q.h, q.w), bool)
            if m.sum() < 20:
                words.append(f"{w}: not found")
                continue
            ys, xs = np.nonzero(m)
            cx, cy = np.median(xs) / q.w * W, np.median(ys) / q.h * H
            into = x <= cx <= x + bw and y <= cy <= y + bh
            ok += into
            words.append(f"{w}: middle at {cx:.0f},{cy:.0f}, {'in its box' if into else 'OUTSIDE its box'}")
        say.append(f"try {i + 1}: " + "; ".join(words))
        if best is None or ok > best[0]:
            best = ok, q
        if ok == len(who):
            break
    if best[0] < len(who):
        say.append("NOT ALL in their boxes: other words, or a larger box")
    return {"files": [give(o, best[1].a)], "say": say}


THINGS = ("person, man, woman, child, face, hand, dog, cat, bird, horse, cow, fish, insect, tree, flower, grass, mountain, sky, cloud, sun, moon, sea, river, beach, snow, fire, smoke, road, street, bridge, house, building, temple, window, door, wall, floor, stairs, roof, "
          "table, chair, bed, sofa, lamp, shelf, curtain, carpet, mirror, clock, picture frame, cup, plate, bowl, glass, bottle, pot, knife, spoon, food, fruit, bread, book, paper, pen, phone, computer, screen, keyboard, camera, bag, box, basket, umbrella, hat, glasses, "
          "shirt, dress, jacket, trousers, shoes, scarf, necklace, car, bus, truck, bicycle, motorcycle, train, boat, airplane, sign, flag, ball, toy, guitar, sword, candle, rope, stone, ball, square, circle").replace("\n", "")


# ---- parts: which things, faces, hands are in a picture, and their masks; needs ComfyUI
@verb("describe", "F [--words \"cup,table,lamp\"] [--sure 0.7]", "which things are in a picture, how large and where: from a list of 100 words or your own; no sentences (GPU)", {"--words": {"default": THINGS}, "--sure": NUM(0.7)})
def describe(o):
    p = one(o)
    k = min(1.0, 1008 / max(p.w, p.h))
    small = Pic(np.asarray(cv().resize(p.a if p.alpha is None else p.a * p.alpha[..., None] + 1 - p.alpha[..., None], None, fx=k, fy=k, interpolation=cv().INTER_AREA), np.float32), None, False)
    words = list(dict.fromkeys(w.strip().lower() for w in o.words.split(",") if w.strip()))
    if not 1 <= len(words) <= 200:
        raise EngineError("--words: 1 to 200 names with commas between")
    e = Eyes(o, "describe")
    im = e.picture(small)
    for i, w in enumerate(words):
        e.mask(str(i), im, w, sure=o.sure)
    got, _ = e.run()
    seen = []
    for i, w in enumerate(words):
        m = light(got[str(i)][0]) > 0.5 if str(i) in got else None
        if m is not None and m.mean() > 0.0003:
            ys, xs = np.nonzero(m)
            x, y = np.median(xs) / m.shape[1], np.median(ys) / m.shape[0]
            seen.append({"word": w, "share": round(float(m.mean()), 4), "middle": [round(float(x), 3), round(float(y), 3)]})
    seen.sort(key=lambda s: -s["share"])
    out = Path(f"{o.out}.json")
    out.write_text(json.dumps(seen, indent=1), "utf-8")
    where = lambda m: f"{'top' if m[1] < 0.33 else 'bottom' if m[1] > 0.67 else 'middle'} {'left' if m[0] < 0.33 else 'right' if m[0] > 0.67 else 'centre'}"
    return {"files": [out], "say": [", ".join(s["word"] for s in seen) or "none of the words is in the picture"] + [f"{s['word']}: {where(s['middle'])}, {s['share']:.1%} of the picture" for s in seen]}


PARTS = {"lips": range(48, 60), "mouth": range(60, 68), "face": range(0, 17), "brows": (range(17, 22), range(22, 27)), "eyes": (range(36, 42), range(42, 48))}


@verb("part-mask", "F --what lips|mouth|eyes|brows|face|skin|hair|clothes [--grow 2] [--soft 1]", "a mask of one part of the people in a picture: features from points, skin, hair and clothes by sight (GPU)",
      {"--what": {"choices": [*PARTS, "skin", "hair", "clothes"], "required": True}, "--grow": NUM(0.0), "--soft": NUM(0.7)})
def part_mask(o):
    p, k = one(o), cv()
    e = Eyes(o, "part-mask")
    im = e.picture(p)
    if o.what in PARTS:
        e.pose("a", im)
    else:
        for w in {"hair": ["hair"], "clothes": ["clothes"], "skin": ["person", "hair", "clothes", "shoes"]}[o.what]:
            e.mask(w, im, w)
    got, people = e.run()
    m = np.zeros((p.h, p.w), np.float32)
    if o.what in PARTS:
        sets = PARTS[o.what] if isinstance(PARTS[o.what], tuple) else (PARTS[o.what],)
        big = np.zeros((p.h * 4, p.w * 4), np.uint8) if p.w * p.h < 4e6 else np.zeros((p.h, p.w), np.uint8)
        z = big.shape[0] / p.h
        for b in people["a"]:
            for s in sets:
                q = b["face"][list(s)] if len(b["face"]) > max(s) else np.zeros((0, 3))
                if len(q) and q[:, 2].mean() > 0.3:
                    pts = q[:, :2]
                    if o.what == "face":   # the points go round the chin only: the forehead is the same bow, turned and flatter
                        a, c = pts[0], pts[16]
                        mid, up = (a + c) / 2, np.array([(c - a)[1], -(c - a)[0]])
                        up = up if up @ (pts[8] - mid) < 0 else -up
                        t = np.linspace(0, np.pi, 24)[1:-1, None]
                        pts = np.vstack([pts, mid + np.cos(t) * (c - a) / 2 + np.sin(t) * up * 0.62])
                    if o.what == "brows":
                        pts = np.vstack([pts, pts[::-1] + [0, 0.12 * np.ptp(pts[:, 0])]])
                    k.fillPoly(big, [np.round((pts + 0.5) * z * 16).astype(np.int32)], 255, k.LINE_AA, 4)
        m = np.asarray(k.resize(big, (p.w, p.h), interpolation=k.INTER_AREA), np.float32) / 255
    else:
        of = lambda w: light(got[w][0]) if w in got else m
        m = of(o.what) if o.what != "skin" else np.clip(of("person") - np.maximum.reduce([k.dilate(np.asarray(of(w), np.float32), disc(2)) for w in ("hair", "clothes", "shoes")]), 0, 1)
        if o.what == "skin":   # eyes, lips and buttons are small islands of another colour: only what is far from the usual tone goes
            on = m > 0.5
            if on.any():
                c = np.median(lab(p.a)[on], 0)
                m = m * (np.hypot(*(lab(p.a)[..., 1:] - c[1:]).transpose(2, 0, 1)) < 28)
    if (m > 0.5).sum() < 4:
        raise EngineError(f"no {o.what} found: the face must be seen, larger than about 60 pixels" if o.what in PARTS else f"no {o.what} found")
    if o.grow:
        m = np.clip(far_in(np.pad(m, 9, "edge") > 0.5)[9:-9, 9:-9] + o.grow + 0.5, 0, 1)
    return {**mask_out(o, np.clip(soft(np.asarray(m, np.float32), o.soft), 0, 1)), "say": [f"{(m > 0.5).mean():.2%} of the picture"]}


def fingers(m):
    """(how many fingers stand out of a hand's outline, is there a hole in their row): circles round the palm are crossed by each once."""
    k = cv()
    on = np.pad(m > 0.5, 4).astype(np.uint8)
    d = k.distanceTransform(on, k.DIST_L2, 5)
    y, x = np.unravel_index(d.argmax(), d.shape)
    R = float(d.max())
    if R < 5:
        return 0, False
    seen, at = [], []
    for r in np.arange(1.3, 3.4, 0.06) * R:
        n = max(64, int(2 * math.pi * r))
        t = np.arange(n) * 2 * math.pi / n
        X, Y = np.round(x + r * np.cos(t)).astype(int), np.round(y + r * np.sin(t)).astype(int)
        ok = (X >= 0) & (Y >= 0) & (X < on.shape[1]) & (Y < on.shape[0])
        v = np.zeros(n, bool)
        v[ok] = on[Y[ok], X[ok]] > 0
        if v.all() or not v.any():
            seen.append(0), at.append(None)
            continue
        first = int(np.argmin(v))
        v = np.roll(v, -first)
        ends = np.flatnonzero(np.diff(np.concatenate([[0], v.astype(int), [0]])))
        runs = (ends[1::2] - ends[::2]) * 2 * math.pi * r / n
        thin = (runs < 0.85 * R) & (runs > 0.12 * R)   # wider: the wrist
        seen.append(int(thin.sum()))
        at.append(np.sort(((ends[::2] + ends[1::2]) / 2 + first)[thin] * 360 / n % 360))
    s = np.array(seen)
    most = max((int(v) for v in set(seen) if (s[:-1] == v)[s[1:] == v].sum() >= 2), default=0)   # on three circles in a row at least
    if most != 4:
        return most, False
    a = at[int(np.flatnonzero(s == 4)[0])]
    steps = np.diff(np.append(a, a[0] + 360))
    steps = np.sort(np.delete(steps, steps.argmax()))   # without the side of the wrist; the thumb stands far from the rest, no other finger does
    return 4, bool(steps[1] > 1.6 * steps[0] and steps[1] > 28)


@verb("hands", "F", "counts hands and fingers and names what looks wrong; a flag for the eye, no verdict (GPU)", {})
def hands(o):
    p = one(o)
    e = Eyes(o, "hands")
    im = e.picture(p)
    e.mask("hand", im, "hand", each=True, most=20), e.mask("person", im, "person", each=True)
    got, _ = e.run()
    H = [light(m) for m in got.get("hand", []) if (light(m) > 0.5).sum() > 60]
    P_ = [light(m) > 0.5 for m in got.get("person", []) if (light(m) > 0.5).mean() > 0.002]
    say, flags, view = [], [], eight(p.a).copy()
    owner = [int(np.argmax([(cv().dilate(b.astype(np.uint8), disc(6)) > 0)[h > 0.5].mean() for b in P_])) if P_ else -1 for h in H]
    for i, h in enumerate(H, 1):
        ys, xs = np.nonzero(h > 0.5)
        box = xs.min(), ys.min(), np.ptp(xs) + 1, np.ptp(ys) + 1
        n, hole = fingers(h[box[1]:box[1] + box[3], box[0]:box[0] + box[2]])
        word = f"hand {i} at {','.join(str(int(v)) for v in box)}: {n} fingers stand out" + (", with a hole in the row: one is missing or folded" if hole else "")
        bad = n > 5 or hole
        flags += [word] if bad else []
        say.append(("FLAG " if bad else "OK ") + word)
        cv().rectangle(view, (int(box[0]), int(box[1])), (int(box[0] + box[2]), int(box[1] + box[3])), (255, 40, 40) if bad else (40, 200, 60), max(2, p.w // 400))
    for i in range(len(P_)):
        n = owner.count(i)
        if n > 2:
            flags.append("")
            say.append(f"FLAG person {i + 1} has {n} hands")
    head = "no hands found" if not H else f"{len(H)} hands, {len(P_)} people, " + (f"{len(flags)} to look at" if flags else "nothing strange")
    return {"files": [give(o, view.astype(np.float32) / 255)], "say": [head, *say]}


@verb("marked", "F --text \"a blue door\" [--color #ff0000] [--grow 4]", "changes what is ringed in the picture with a pen: finds the ring, paints the change inside, takes the ring away (GPU)", {"--text": {"required": True}, "--color": {"default": "#ff0000"}, "--grow": NUM(4.0), **SEED})
def marked(o):
    p, k = one(o), cv()
    c = lab(hexa(o.color)[None, None])[0, 0]
    l = lab(p.a)
    d = np.sqrt(((l - c) ** 2 * np.float32([0.4, 1, 1])).sum(-1))
    pen = k.morphologyEx((d < 32).astype(np.uint8), k.MORPH_CLOSE, disc(max(2, min(p.w, p.h) / 150)))
    n, q, st, _ = k.connectedComponentsWithStats(pen, connectivity=8)
    best = None
    for i in range(1, n):   # a ring is thin and holds much more than its own ink
        x, y, w, h, area = st[i]
        if max(w, h) < min(p.w, p.h) * 0.04:
            continue
        one_ = (q[y:y + h, x:x + w] == i).astype(np.uint8)
        full = np.zeros_like(one_)
        k.drawContours(full, k.findContours(one_, k.RETR_EXTERNAL, k.CHAIN_APPROX_NONE)[0], -1, 1, -1)
        if full.sum() < 1.8 * area:   # an open bow counts too: its hull
            pts = np.argwhere(one_)[:, ::-1].astype(np.int32)
            hull = k.convexHull(pts)
            if k.contourArea(hull) < 3 * area or 4 * area > w * h * 1.6:
                continue
            k.fillConvexPoly(full, hull, 1)
        if best is None or full.sum() > best[0]:
            m = np.zeros((p.h, p.w), np.uint8)
            m[y:y + h, x:x + w] = full
            best = full.sum(), m, q == i
    if not best:
        raise EngineError(f"no ring in {o.color} found: draw one round the place, or give the pen's colour with --color")
    ring = k.dilate(best[2].astype(np.uint8), disc(3)) > 0
    clean = np.asarray(k.inpaint(eight(p.a)[..., ::-1].copy(), ring.astype(np.uint8), 5, k.INPAINT_TELEA)[..., ::-1], np.float32) / 255
    src, m = Path(f"{o.out}-clean.png"), Path(f"{o.out}-mask.png")
    image(clean).save(src)
    area = np.clip(far_in(np.pad((best[1] > 0) | ring, 20))[20:-20, 20:-20] + o.grow + 0.5, 0, 1)
    image(np.repeat(area[..., None], 3, 2).astype(np.float32)).save(m)
    r = take(step(o, "new", "inpaint", src, "--mask", m, "--text", o.text, "--seed", o.seed))
    left = float((np.sqrt(((lab(r.a) - c) ** 2 * np.float32([0.4, 1, 1])).sum(-1)) < 25)[ring if r.a.shape == p.a.shape else ...].mean())
    s = soft(area.astype(np.float32), 1.5)[..., None]
    faint = r.a.shape == clean.shape and np.abs(r.a - clean)[area > 0.5].mean() < 0.08   # 0.06 where the model painted nothing new, 0.12 where it did
    return {"files": [give(o, r.a * s + p.a * (1 - s) if r.a.shape == p.a.shape else r.a, p.alpha)], "say": [f"changed inside {area.mean():.1%} of the picture"] + (["FLAG little has changed inside the ring: look, then other words, a larger ring or another --seed"] if faint else []) + ([f"FLAG {left:.0%} of the ring's place still has the pen's colour: look"] if left > 0.15 else [])}


def drawn_face(a, b):
    """The fingerprint of a face from its points: eyes, nose and mouth found by SDPose, which sees drawn faces too; the usual finder does not."""
    import engine
    k, f = cv(), b["face"]
    if len(f) < 68 or f[:68, 2].mean() < 0.3:
        return None
    x = engine.BASE / "models" / "faces" / "face_recognition_sface_2021dec.onnx"
    if not x.is_file():
        raise EngineError("the face model is missing: fetch.py")
    p = f[:68, :2]
    five = [p[36:42].mean(0), p[42:48].mean(0), p[30], p[48], p[54]]
    row = np.float32([[*p.min(0), *np.ptp(p, 0), *np.ravel(five), 0.9]])
    rec = k.FaceRecognizerSF.create(str(x), "")
    v = rec.feature(rec.alignCrop(eight(a)[..., ::-1].copy(), row)).ravel().astype(np.float32)
    return v / max(float(np.linalg.norm(v)), 1e-6)


@verb("same-drawn", "A B", "is it the same person in two drawings? A likeness of the faces, and how far hair and clothes are apart (GPU)", {})
def same_drawn(o):
    ps = one(o, 2)
    e, small = Eyes(o, "same-drawn"), []
    for n, p in zip("ab", ps):
        k = min(1.0, 1024 / max(p.w, p.h))
        a = p.a if p.alpha is None else p.a * p.alpha[..., None] + 1 - p.alpha[..., None]
        q = Pic(np.asarray(cv().resize(a, None, fx=k, fy=k, interpolation=cv().INTER_AREA), np.float32) if k < 1 else a)
        small.append(q)
        im = e.picture(q)
        e.pose(n, im), e.mask(n + "hair", im, "hair"), e.mask(n + "clothes", im, "clothes")
    got, people = e.run()
    v = []
    for n, q in zip("ab", small):
        b = max(people.get(n) or [], key=lambda b: float(np.ptp(b["face"][:, 0])) if len(b["face"]) and b["face"][:, 2].mean() > 0.3 else 0, default=None)
        v.append(drawn_face(q.a, b) if b else None)
    say = []
    for w in ("hair", "clothes"):
        c = [np.median(lab(q.a)[light(got[n + w][0]) > 0.5], 0) if n + w in got and (light(got[n + w][0]) > 0.5).sum() > 100 else None for n, q in zip("ab", small)]
        say.append(f"{w}: " + ("not seen in both" if any(x is None for x in c) else f"{float(np.linalg.norm(c[0] - c[1])):.0f} steps of colour apart"))
    if any(x is None for x in v):
        return {"files": [], "say": [f"NOT JUDGED: no face can be read in {' and '.join(Path(f).name for f, x in zip(o.files, v) if x is None)}: from the front or half turned is needed", *say]}
    s = float(v[0] @ v[1])   # 16 of 17 pairs of one person lay above 0.40, 87 of 88 pairs of two below it (five drawn people, 28 Dec 2026)
    return {"files": [], "say": [f"{'SAME' if s >= 0.4 else 'UNSURE' if s >= 0.34 else 'ANOTHER'}: likeness {s:.2f} (0.40 and more is the same person)", *say]}


# ---- command line
if __name__ == "__main__":
    print(__doc__)
    sys.exit(2)
