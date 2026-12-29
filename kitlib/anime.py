"""anime: drawn animation from a few pictures, no video model: the still part is exactly still, as in real series. The clip goes into edit.json like any take.
Usage: python -X utf8 anime.py talk <face> --open <mouth open> [--half <half open>] [--blink <eyes closed>] --say <voice> [--at 0.4] [--seconds N] [--out F]     the mouth follows the voice, the eyes blink now and then
       python -X utf8 anime.py blink <face> --blink <eyes closed> --seconds N [--out F]            someone who listens
       python -X utf8 anime.py cycle <A> <B> ... [--hold 3] --seconds N [--back] [--out F]         pictures in a loop, each for so many frames: a walk, a flame, hair in the wind. --back: there and back again
Make the other mouths from the face itself: media.py image mask F --what mouth --grow 12 (a mouth that is one thin line: --size WxH --at x,y, the nose stays outside), then image inpaint F --mask M --text "the same mouth, wide open". Everything beside the mask stays the same to the pixel; a skin tone that came back a little different is put right here; and this script refuses pictures that differ elsewhere.
Files: writes <out>.mp4 with <out>.txt (how it was made).
Exit codes: 0 ok, 1 refused, 2 usage."""
import random, sys, tempfile, time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import media   # noqa: E402
from lib import No   # noqa: E402

R = 24


def flat(f):
    """A picture on white, whatever its kind: with one mouth on white and one on black the background flashes with the voice."""
    from PIL import Image
    try:
        im = Image.open(f)
        if "A" in im.getbands() or "transparency" in im.info:
            im = Image.alpha_composite(Image.new("RGBA", im.size, "white"), im.convert("RGBA"))
        return im.convert("RGB")
    except OSError:
        raise No(f"{Path(f).name} is no picture") from None


def same(files, most=0.12):
    """Only a small part may differ: a mouth or eyes. Else the whole face jumps at every change."""
    import numpy as np
    ims = [flat(f) for f in files]
    if len({i.size for i in ims}) > 1:
        raise No("the pictures have different sizes: " + ", ".join(f"{Path(f).name} {i.size[0]}x{i.size[1]}" for f, i in zip(files, ims)))
    if any(x % 2 for x in ims[0].size):
        raise No("width and height must be even")
    a = np.asarray(ims[0], np.int16)
    for f, i in zip(files[1:], ims[1:]):
        d = (np.abs(np.asarray(i, np.int16) - a).max(2) > 24).mean()
        if not d:
            raise No(f"{Path(f).name} is the same as {Path(files[0]).name}")
        if d > most:
            raise No(f"{Path(f).name}: {d:.0%} of the picture differs, only the mouth or the eyes may: inpaint with a small mask")


def settle(face, files, d):
    """An inpainted patch comes back with skin a little lighter or darker, and it would flicker with every word. Only what is really drawn anew is kept, in the tone of the face."""
    import numpy as np
    from PIL import Image, ImageFilter
    base = flat(face)
    a, k, out = np.asarray(base, np.float32), max(1, round(min(base.size) / 250)), {None: None}
    grow = lambda m, r: m.filter(ImageFilter.MaxFilter(2 * r + 1))
    for i, f in enumerate(files):
        if f is None:
            continue
        b = np.asarray(flat(f), np.float32)
        new = Image.fromarray(((np.abs(b - a).max(2) > 40) * 255).astype("uint8")).filter(ImageFilter.MedianFilter(3))
        if not new.getbbox():   # a soft drawing without strong lines: as it is
            out[f] = f
            continue
        ring = (np.asarray(grow(new, 3 * k)) > 0) & (np.asarray(grow(new, k)) == 0)
        tone = np.median((b - a)[ring], 0) if ring.any() else 0
        fixed = Image.fromarray(np.clip(np.round(b - tone), 0, 255).astype("uint8"))
        out[f] = Path(d) / f"{i}.png"
        Image.composite(fixed, base, grow(new, 2 * k).filter(ImageFilter.GaussianBlur(k / 2))).save(out[f])
    return [out[f] for f in files]


def loudness(f, n, at):
    """How loud the voice is in each pair of frames, 0 to 1."""
    import numpy as np
    import beats
    x = beats.wave(f, 48000) if media.probe(f)["seconds"] > 3 else None
    if x is None:
        import subprocess
        x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-vn", "-ac", "1", "-ar", "48000", "-f", "f32le", "-"], capture_output=True).stdout, np.float32)
    x = np.concatenate([np.zeros(int(at * 48000), np.float32), x])
    k = 2 * 48000 // R
    e = np.array([np.sqrt((x[i * k:(i + 1) * k] ** 2).mean()) if i * k < len(x) else 0.0 for i in range((n + 1) // 2)])
    top = np.percentile(e[e > 0], 90) if (e > 0).any() else 0
    if top < 1e-3:
        raise No(f"{Path(f).name}: nobody speaks in it")
    return np.clip(e / top, 0, 1)


def blinks(n, seed):
    """Frames with closed eyes: 3 frames long, 2 to 5 seconds apart, never in the first half second."""
    r, t, out = random.Random(seed), 0, set()
    t = round(R * r.uniform(0.8, 2.5))
    while t < n - 6:
        out |= {t, t + 1, t + 2}
        t += round(R * r.uniform(2, 5))
    return out


def film(order, out, sound=None, at=0.0):
    """order: one picture file per frame."""
    n = len(order)
    if not n:
        raise No("no whole picture fits into so short a time")
    lst, box = Path(f"{out}.txt"), tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
    alike = {}   # one kind of file in one list: with jpg beside png, or grey beside colour, FFmpeg shows only some of them
    for f in dict.fromkeys(order):
        alike[f] = Path(box.name) / f"{len(alike)}.png"
        flat(f).save(alike[f])
    order = [alike[f] for f in order]
    runs = []
    for f in order:
        if runs and runs[-1][0] == f:
            runs[-1][1] += 1
        else:
            runs.append([f, 1])
    esc = lambda f: str(Path(f).resolve()).replace("\\", "/").replace("'", r"'\''")
    lst.write_text("ffconcat version 1.0\n" + "".join(f"file '{esc(f)}'\nduration {k / R:.6f}\n" for f, k in runs) + f"file '{esc(runs[-1][0])}'\n", "utf-8")
    o = Path(f"{out}.mp4")
    try:
        media.ff("-f", "concat", "-safe", 0, "-i", lst, *(["-i", sound] if sound else ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo"]), "-filter_complex",
                 f"[0:v]fps={R},trim=end_frame={n},format=yuv420p[v];[1:a]aresample=48000,aformat=channel_layouts=stereo,adelay={round(at * 1000)}:all=1,apad,atrim=0:{n / R:.4f}[a]", "-map", "[v]", "-map", "[a]", *media.X264, o)
    finally:
        lst.unlink(missing_ok=True)
        box.cleanup()
    return o


def talk(face, wide, half, shut, voice, at, sec, out):
    same([f for f in (face, wide, half, shut) if f])
    n = round((sec or at + media.probe(voice)["seconds"] + 0.4) * R)
    if n < at * R + media.probe(voice)["seconds"] * R - 2:
        raise No(f"the voice ends after the clip: --seconds {at + media.probe(voice)['seconds'] + 0.3:.1f}")
    e, eyes = loudness(voice, n, at), blinks(n, Path(voice).stat().st_size) if shut else set()
    order, last = [], face
    for i in range(n):
        if i % 2 == 0:   # a mouth stays at least two frames, as it is drawn
            v = e[i // 2]
            new = wide if v > 0.55 else (half or wide) if v > (0.16 if half else 0.3) else face
            last = new if new != last or v < 0.16 or not half else half   # a held vowel moves a little
        order.append(shut if i in eyes and last == face else last)
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
        new = dict(zip((wide, half, shut), settle(face, (wide, half, shut), d)))
        return film([new.get(f, f) for f in order], out, voice, at)


def main(a):
    keys = ("--open", "--half", "--blink", "--say", "--at", "--seconds", "--hold", "--out")
    val = lambda k: a[a.index(k) + 1] if k in a[:-1] else None
    r = [x for i, x in enumerate(a) if x not in (*keys, "--back") and (not i or a[i - 1] not in keys)]
    fs = r[1:]
    if gone := [f for f in [*fs, *filter(None, map(val, ("--open", "--half", "--blink", "--say")))] if not Path(f).is_file()]:
        raise No(f"no file {gone[0]}")
    try:
        sec, at, hold = float(val("--seconds") or 0), float(val("--at") or 0.4), int(val("--hold") or 3)
    except ValueError:
        raise No("--seconds, --at and --hold are numbers")
    if not 0 <= sec <= 120 or not 0 <= at <= 120 or not 1 <= hold <= 48:
        raise No("--seconds up to 120, --at from 0, --hold 1 to 48 frames")
    out = val("--out") or str(media.bench("video", *fs) / f"{Path(fs[0]).stem if fs else 'x'}-{r[0] if r else ''}-{time.strftime('%H%M%S')}")
    out = out[:-4] if out.lower().endswith(".mp4") else out
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    if r[:1] == ["talk"] and len(fs) == 1 and val("--open") and val("--say"):
        print(talk(fs[0], val("--open"), val("--half"), val("--blink"), val("--say"), at, sec, out))
    elif r[:1] == ["blink"] and len(fs) == 1 and val("--blink") and sec:
        same([fs[0], val("--blink")])
        n = round(sec * R)
        e = blinks(n, Path(fs[0]).stat().st_size)
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
            shut, = settle(fs[0], [val("--blink")], d)
            print(film([shut if i in e else fs[0] for i in range(n)], out))
    elif r[:1] == ["cycle"] and len(fs) > 1 and sec:
        same(fs, 0.9)
        c = fs + fs[-2:0:-1] if "--back" in a else fs
        print(film([c[i // hold % len(c)] for i in range(round(sec * R))], out))
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    try:
        import owner
        sys.exit(main(owner.enter("anime.py", sys.argv[1:])))
    except (No, media.EngineError) as e:
        import learn
        learn.refused(e)
        sys.exit(1)
