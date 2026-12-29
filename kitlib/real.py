"""real: our piece beside a real work, or several of ours beside each other: one board for the eye, the same measures. Grades are given over the first (grade.py --beside).
Usage: python -X utf8 real.py <ours> <real> [--at s] [--real-at s] [--seconds 10] [--blind] [--out board.png]
       pictures and pages: both at the same height. Clips: ten pictures of each, movement, cuts, colour, sound. Sounds: loudness as a strip, room under the voice, waits
       --blind: two boards, .1 and .2, called A and B only, once in each order, by chance; the key lies in <board>.key.txt. For a judge who must not know which is ours
       python -X utf8 real.py among <a> <b> [<c> ...] [--from s --to s] [--out board.png]     to choose: takes, stills or designs of one job as rows A, B, C in an order by chance, clips at the same seconds (only those the cut uses); the key lies beside it.
       Read the job first. Strike out what fails a must, then compare two and two; the last two between their neighbours in the cut. Best is not yet good: all fail the same must, or it falls off beside the real one: none
Lines: TWINS = practically one file: any reason for one of them is imagined. FLAG = ours lies clearly outside the real one there: look, listen, say why or mend it. Two real scenes beside each other also give a FLAG in 2 to 3 of 10 lines, and of seven planted sound faults it saw one. No flag is no pass: the figures do not see whether somebody lives.
Files: writes the board, default <ours>.beside.png.
Exit codes: 0 ok, 1 refused, 2 usage."""
import random, re, subprocess, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib import No   # noqa: E402

PICS = (".png", ".jpg", ".jpeg", ".webp")
# measure: (how it reads, what counts as clearly outside, given ours and the real one)
RULES = {
    "colour": ("strength of colour 0-255", lambda o, r: o > 1.4 * r + 5 or o < 0.5 * r - 5), "black": ("darkest hundredth 0-255", lambda o, r: abs(o - r) > 12), "contrast": ("dark to bright 0-255", lambda o, r: abs(o - r) > 60),
    "grain": ("grain", lambda o, r: o < 0.5 * r or o > 2 * r + 0.3), "still": ("% of the time nobody moves", lambda o, r: o > r + 15), "camera": ("% of the time the camera moves", lambda o, r: abs(o - r) > 40),
    "shot": ("middle length of a shot, s", lambda o, r: o < 0.5 * r), "room": ("dB from voice down to room", lambda o, r: o > r + 8), "waits": ("% of the time silent", lambda o, r: o > r + 15), "pause": ("middle wait, s", lambda o, r: o > 2.5 * r + 0.2),
}


def tones(x):
    """Colour, black and contrast over pictures (n, h, w, 3) in BGR."""
    import cv2
    import numpy as np
    s, b, c = [], [], []
    for i in x:
        h, g = cv2.cvtColor(i, cv2.COLOR_BGR2HSV), cv2.cvtColor(i, cv2.COLOR_BGR2GRAY)
        lit = h[..., 2] > 30
        s.append(h[..., 1][lit].mean() if lit.any() else 0)
        p = np.percentile(g, (1, 5, 95))
        b.append(p[0])
        c.append(p[2] - p[1])
    return {"colour": float(np.mean(s)), "black": float(np.mean(b)), "contrast": float(np.mean(c))}


def noise(x):
    """What changes from picture to picture where nothing moves."""
    import cv2
    import numpy as np
    out = []
    for u, v in zip(x[::6], x[1::6]):
        u, v = (cv2.cvtColor(i, cv2.COLOR_BGR2GRAY).astype(np.float32) for i in (u, v))
        t = cv2.blur(np.abs(cv2.blur(u, (5, 5)) - cv2.blur(v, (5, 5))), (15, 15))
        out.append(np.abs(u - v)[t <= np.percentile(t, 50)].mean())
    return {"grain": float(np.mean(out))} if out else {}


def jumps(x):
    """Where a new shot begins: the small picture changes at once, far more than around it. Only the seconds asked for are read, never the whole film."""
    import cv2
    import numpy as np
    t = np.float32([cv2.resize(cv2.cvtColor(i, cv2.COLOR_BGR2GRAY), (32, 18), interpolation=cv2.INTER_AREA) for i in x])
    d = np.abs(np.diff(t, axis=0)).mean((1, 2))
    return [k + 1 for k, v in enumerate(d) if v > 12 and v > 3 * np.median(np.r_[d[max(0, k - 5):k], d[k + 1:k + 6], 1])]


def heard(f, a, n):
    """Loudness every 10 ms of one part, and what it says about room and waits."""
    import numpy as np
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(a), "-t", str(n), "-i", str(f), "-vn", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True)
    x = np.frombuffer(r.stdout, np.float32)
    x = x[:len(x) // 160 * 160].reshape(-1, 160)
    if len(x) < 50:
        return {}, None
    l = 20 * np.log10(np.sqrt((x ** 2).mean(1)) + 1e-6)
    top, low = np.percentile(l, 95), np.convolve(l, np.ones(5) / 5, "same") < np.percentile(l, 95) - 22
    e = np.flatnonzero(np.diff(np.r_[0, low.astype(int), 0]))
    gaps = [(b - a_) / 100 for a_, b in zip(e[::2], e[1::2]) if b - a_ >= 25]
    return {"room": float(top - np.percentile(l, 5)), "waits": 100 * sum(gaps) / (len(l) / 100), "pause": float(np.median(gaps)) if gaps else 0.0}, l - top


def strip(l, w, h=120):
    import numpy as np
    a = np.full((h, w, 3), 24, np.uint8)
    for x in range(w):
        v = l[int(x * len(l) / w):max(int(x * len(l) / w) + 1, int((x + 1) * len(l) / w))].max()
        a[h - int(np.clip((v + 60) / 60, 0, 1) * (h - 6)) - 1:, x] = (200, 190, 120)
    return a


def study(f, at, n, wide):
    """(measures, picture for the board)"""
    import cv2
    import numpy as np
    import look, media   # late: a picture needs neither
    if f.suffix.lower() in PICS:
        i = cv2.imdecode(np.fromfile(f, np.uint8), cv2.IMREAD_COLOR)
        if i is None:
            raise No(f"cannot read {f}")
        s = cv2.resize(i, (max(1, round(i.shape[1] * 1100 / i.shape[0])), 1100), interpolation=cv2.INTER_AREA)
        return tones([s]), s
    p = media.probe(f)
    n = min(n, p["seconds"] - at)
    if not 0 <= at < p["seconds"] or n < 0.5:
        raise No(f"{f.name} has {p['seconds']:.1f} s: --at, --real-at and --seconds inside it")
    m, l = heard(f, at, n)
    rows = []
    if p["video"]:
        x, body, cam = look.speeds(f, at, at + n)
        cs = [at + k / 12 for k in jumps(x)]
        m = {**tones(x[::6]), **noise(fine(f, at, n)), "still": 100 * float(np.mean(np.convolve(body, np.ones(3) / 3, "same") < 0.06)), "camera": 100 * float(np.mean(np.array(cam) > 0.08)),
             "shot": float(np.median(np.diff([at, *cs, at + n]))), **m}
        ks = [x[round(k)] for k in np.linspace(0, len(x) - 1, 10)]
        rows = [np.hstack([cv2.resize(k, (wide // 5, round(wide // 5 * k.shape[0] / k.shape[1]))) for k in ks[j:j + 5]]) for j in (0, 5)]
    return m, np.vstack([*rows, *([strip(l, rows[0].shape[1] if rows else wide)] if l is not None else [])])


def fine(f, at, n):
    """24 pictures a second, 624 wide: grain dies in smaller ones."""
    import cv2
    c, out = cv2.VideoCapture(str(f)), []
    c.set(cv2.CAP_PROP_POS_MSEC, at * 1000)
    while len(out) < min(n, 8) * 24 and (r := c.read())[0]:
        out.append(cv2.resize(r[1], (624, round(624 * r[1].shape[0] / r[1].shape[1])), interpolation=cv2.INTER_AREA))
    return out


def beside(ours, real, at=0.0, real_at=0.0, n=10.0, blind=0, out=None):
    """blind: 0 no, 1 ours is A, 2 ours is B."""
    import cv2
    import numpy as np
    for f in (ours, real):
        if not f.is_file():
            raise No(f"no such file: {f}")
    if (ours.suffix.lower() in PICS) != (real.suffix.lower() in PICS):
        raise No("a picture beside a picture, a clip beside a clip, a sound beside a sound")
    (a, x), (b, y) = study(ours, at, n, 1600), study(real, real_at, n, 1600)
    names, swap = ["OURS", "REAL"], blind == 2
    pair = [y, x] if swap else [x, y]
    if blind:
        names = ["A", "B"]
    pic = ours.suffix.lower() in PICS
    side = 0 if pic else 1
    size = max(i.shape[side] for i in pair)
    done = []
    for name, i in zip(names, pair):
        i = cv2.copyMakeBorder(i, 44, 8, 8, 8 + (0 if pic else size - i.shape[1]), cv2.BORDER_CONSTANT, value=(255, 255, 255))
        cv2.putText(i, name, (12, 32), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 0), 2, cv2.LINE_AA)
        done.append(i)
    out = Path(out) if out else ours.with_name(ours.name + ".beside.png")
    out.write_bytes(cv2.imencode(".png", np.hstack(done) if pic else np.vstack(done))[1].tobytes())
    if blind:
        Path(f"{out}.key.txt").write_text(f"ours is {'B' if swap else 'A'}\n", "utf-8")
    return out, [(k, v[0], a[k], b[k], v[1](a[k], b[k])) for k, v in RULES.items() if k in a and k in b]


def among(fs, a=0.0, b=None, out=None):
    """(board, twins). Rows by chance, so the newest or the first is not liked for its place."""
    import cv2
    import numpy as np
    import media
    if not 2 <= len(fs) <= 8:
        raise No("2 to 8 of one job: more at once and nobody compares, strike out first")
    if gone := [f for f in fs if not f.is_file()]:
        raise No(f"no such file: {gone[0]}")
    clip, rows = fs[0].suffix.lower() not in PICS, {}
    for f in fs:
        if (f.suffix.lower() not in PICS) != clip:
            raise No("clips beside clips, pictures beside pictures")
        if clip:
            end, c = min(b or 1e9, media.probe(f)["seconds"] - 0.1), cv2.VideoCapture(str(f))
            if end - a < 0.2:
                raise No(f"{f.name} ends before {a:g} s")
            pics = []
            for t in np.linspace(a, end, 6):
                c.set(cv2.CAP_PROP_POS_MSEC, t * 1000)
                pics.append(c.read()[1])
        else:
            pics = [cv2.imdecode(np.fromfile(f, np.uint8), cv2.IMREAD_COLOR)]
        if any(p is None for p in pics):
            raise No(f"cannot read {f.name}")
        rows[f] = pics
    twins = []
    for i, f in enumerate(fs):
        for g in fs[i + 1:]:
            u, v = (np.float32([cv2.resize(p, (320, 180)) for p in rows[x]]) for x in (f, g))
            if ((u - v) ** 2).mean() < 2:   # over 45 dB
                twins.append((f, g))
    order = random.sample(fs, len(fs))
    name, tall_ = {f: "ABCDEFGH"[k] for k, f in enumerate(order)}, 200 if clip else 700
    done = []
    for f in order:
        r = np.hstack([cv2.resize(p, (max(1, round(p.shape[1] * tall_ / p.shape[0])), tall_), interpolation=cv2.INTER_AREA) for p in rows[f]])
        r = cv2.copyMakeBorder(r, 36, 6, 6, 6, cv2.BORDER_CONSTANT, value=(255, 255, 255))
        cv2.putText(r, name[f], (10, 28), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 0, 0), 2, cv2.LINE_AA)
        done.append(r)
    if clip:
        w = max(r.shape[1] for r in done)
        pic = np.vstack([cv2.copyMakeBorder(r, 0, 0, 0, w - r.shape[1], cv2.BORDER_CONSTANT, value=(255, 255, 255)) for r in done])
    else:
        pic = np.hstack(done)
    out = Path(out) if out else fs[0].with_name(fs[0].stem + ".among.png")
    out.write_bytes(cv2.imencode(".png", pic)[1].tobytes())
    Path(f"{out}.key.txt").write_text("".join(f"{name[f]} {f}\n" for f in order), "utf-8")
    return out, [f"{name[f]} and {name[g]}" for f, g in twins]


def main(a):
    o = {}
    for k in ("--at", "--real-at", "--seconds", "--out", "--from", "--to"):
        if k in a[:-1]:
            i = a.index(k)
            o[k] = a[i + 1]
            del a[i:i + 2]
    blind = "--blind" in a
    a = [x for x in a if x != "--blind"]
    if len(a) > 2 and a[0] == "among" and not blind and all(re.fullmatch(r"\d+(\.\d+)?", o.get(k, "0")) for k in ("--from", "--to")):
        f, twins = among([Path(x) for x in a[1:]], float(o.get("--from", 0)), float(o["--to"]) if "--to" in o else None, o.get("--out"))
        print(f, *(f"TWINS {t}: practically one file, choose either" for t in twins), sep="\n")
        return 0
    if len(a) != 2 or a[0].startswith("-") or any(not re.fullmatch(r"\d+(\.\d+)?", o.get(k, "0")) for k in ("--at", "--real-at", "--seconds")):
        print(__doc__)
        return 2
    go = lambda b, out: beside(Path(a[0]), Path(a[1]), float(o.get("--at", 0)), float(o.get("--real-at", 0)), float(o.get("--seconds", 10)), b, out)
    if blind:
        out = Path(o.get("--out") or a[0] + ".blind.png")
        for n, b in enumerate(random.sample((1, 2), 2), 1):
            print(go(b, out.with_suffix(f".{n}.png"))[0])
        return 0
    f, rows = go(0, o.get("--out"))
    print(f)
    print("\n".join(f"{'FLAG' if bad else 'ok  '} {what}: ours {x:.1f}, real {y:.1f}" for _, what, x, y, bad in rows))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except No as e:
        import learn
        learn.refused(e)
        sys.exit(1)
