"""beats: where the music beats, cuts that fall on it, and music of an exact length. No model, no GPU.
Usage: python -X utf8 beats.py find <music> [--bpm 92]                 tempo, beats and first beat of each bar -> <music>.beats.json. --bpm: the tempo of the score when it is known
       python -X utf8 beats.py snap <project> <name> [--most 0.35]     every hard cut of <name>.json moves to the nearest beat of its first sound with "beat": true, else its longest; the old file stays as <name>.before-beat.json
       python -X utf8 beats.py fit <music> --seconds N [--out F.flac]  that length exactly: whole bars are taken out or repeated where the music sounds alike, start and end stay
Files: reads music, <name>.json of a cut; writes <music>.beats.json, the changed cut (the old one stays as <name>.before-beat.json), music of a new length.
Exit codes: 0 ok, 1 refused, 2 usage.
Sections: L18-93 listen · L94-249 use · L250-281 command line"""
import json, re, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import media   # noqa: E402
from lib import No, PROJECTS, load, save   # noqa: E402

SR, HOP = 22050, 256   # one step is 11.6 ms


# ---- listen: tempo, beats, bars
def wave(f, sr=SR, ch=1):
    import subprocess
    import numpy as np
    import media
    own = ["-af", media.both(p)] if ch == 2 and (p := media.probe(f)).get("audio") else []   # one channel at its own level, not 3 dB softer
    r = subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-i", str(f), "-vn", *own, "-ac", str(ch), "-ar", str(sr), "-f", "f32le", "-"], capture_output=True).stdout
    x = np.frombuffer(r, np.float32)
    if len(x) < sr * ch * 3:
        raise No(f"{Path(f).name}: at least 3 seconds of music")
    return x if ch == 1 else x.reshape(-1, ch)


def spectrum(x):
    """Loudness in 40 bands from low to high, one row per step."""
    import numpy as np
    n = 1024
    x = np.pad(x, (n // 2, n))
    k = (len(x) - n) // HOP
    mags = np.concatenate([np.abs(np.fft.rfft(np.lib.stride_tricks.sliding_window_view(x[i * HOP:(min(i + 2000, k) - 1) * HOP + n], n)[::HOP] * np.hanning(n))) for i in range(0, k, 2000)])
    edges = np.unique(np.round(np.geomspace(2, n // 2, 41)).astype(int))
    return np.log1p(100 * np.stack([mags[:, a:b].mean(1) for a, b in zip(edges, edges[1:])], 1))


def find(f, bpm=None):
    """{"tempo", "beats": [s], "bars": [s], "steady": 0 to 1}"""
    import numpy as np
    s = spectrum(wave(f))
    rise = np.maximum(s - np.concatenate([np.zeros_like(s[:1]), s[:-1]]), 0)   # from silence: a song that begins on its first beat has it at 0
    rise[0] *= min(1.0, np.percentile(rise[1:].mean(1), 99) / max(rise[0].mean(), 1e-9))   # one cut out of the middle: no louder than other beats
    o = rise.mean(1)
    o = np.maximum(o - np.convolve(o, np.ones(43) / 43, "same"), 0)   # what stands out from the half second around it
    if o.max() < 1e-4:
        raise No(f"{Path(f).name}: no beats in it")
    o /= o.std() + 1e-9
    per = SR / HOP * 60
    ac = np.correlate(o, o, "full")[len(o) - 1:] if len(o) < 20000 else np.fft.irfft(np.abs(np.fft.rfft(o, 2 * len(o))) ** 2)[:len(o)]
    lags = np.arange(int(per / 210), int(per / 45) + 1)
    lags = lags[lags * 2 + 1 < len(ac)]
    score = (ac[lags] + 0.5 * np.maximum(np.maximum(ac[2 * lags], ac[2 * lags - 1]), ac[2 * lags + 1])) * np.exp(-0.5 * (np.log2(per / lags / 110) / 0.9) ** 2)
    if bpm:
        score = score * (np.abs(per / lags / bpm - 1) < 0.06)
    if not score.max() > 0:
        raise No(f"{Path(f).name}: no steady beat" + (f" near {bpm:g}" if bpm else ""))
    lag = float(lags[score.argmax()])
    # the best chain of beats: strong moments, evenly spaced
    d = np.arange(int(lag / 2), int(lag * 2) + 1)
    cost = -100 * np.log(d / lag) ** 2
    w = np.exp(-0.5 * (np.arange(-int(lag), int(lag) + 1) * 32 / lag) ** 2)
    loc = np.convolve(o, w, "same")
    best, back = loc.copy(), np.full(len(o), -1)
    for i in range(d[0], len(o)):
        j = i - d[d <= i]
        v = best[j] + cost[:len(j)]
        k = v.argmax()
        if v[k] > 0:
            best[i], back[i] = loc[i] + v[k], j[k]
    i = len(o) - int(lag) + best[-int(lag):].argmax()
    b = []
    while i >= 0:
        b.append(i)
        i = back[i]
    b = np.array(b[::-1])
    strong = loc[b] > 0.3 * np.median(loc[b])   # silence before the music and after it has no beats
    b = b[strong.argmax():len(b) - strong[::-1].argmax()]
    if len(b) < 4:
        raise No(f"{Path(f).name}: no steady beat")
    t = b * HOP / SR
    gap = np.diff(t)
    low = rise[:, :8].mean(1)
    first = max(range(4), key=lambda k: np.mean([low[max(x - 2, 0):x + 3].max() for x in b[k::4]] or [0]))   # the bass and the drum fall on one: right for songs in four, a guess else
    r = {"tempo": round(60 / float(gap[np.abs(gap - np.median(gap)) < 0.08 * np.median(gap)].mean()), 1), "beats": [round(float(x), 3) for x in t], "bars": [round(float(x), 3) for x in t[first::4]], "steady": round(float(np.mean(np.abs(gap - np.median(gap)) < 0.08 * np.median(gap))), 2)}
    Path(f"{f}.beats.json").write_text(json.dumps(r), "utf-8")
    return r


# ---- use: cuts on beats, music to length
def beats_of(f):
    c = Path(f"{f}.beats.json")
    return load(c) if c.is_file() and c.stat().st_mtime >= Path(f).stat().st_mtime else find(f, score(f))


def score(f):
    """The tempo song make wrote into the score beside the song."""
    s = Path(f).with_suffix(".abc")
    m = re.search(r"(?m)^Q:\s*1/4\s*=\s*(\d+)", s.read_text("utf-8")) if s.is_file() else None
    return float(m[1]) if m else None


def snap(p, name, most=0.35):
    """Clip ends move, clip starts stay, so what each take shows first is kept. Sounds and titles that belong to a later clip move with it, the music stays."""
    import cutting
    h = PROJECTS / p
    f = h / f"{name}.json"
    if not f.is_file():
        raise No(f"no {f}")
    e = load(f)
    if bad := cutting.faults(h, e):
        raise No("; ".join(bad))
    ss = e.get("sounds") or []
    m = next((s for s in ss if s.get("beat")), None) or max((s for s in ss if not s.get("text")), key=lambda s: s.get("loop_to", 0) - s["at"] if s.get("loop_to") else media.probe(h / s["file"])["seconds"], default=None)
    if not m:
        raise No("no music in it: add it to \"sounds\" first")
    q = beats_of(h / m["file"])
    if q["steady"] < 0.7:
        raise No(f"the beat of {m['file']} is not steady ({q['steady']:.0%}): cut by ear")
    long, off = media.probe(h / m["file"])["seconds"], m["at"] - m.get("from", 0)
    grid = [t + off + k * long for k in range(1 + int((m.get("loop_to") or 0) // long)) for t in q["beats"]]
    old, total = cutting.starts(e)
    said = cutting.spoken(h, e)
    out, shift = [], 0.0
    before = json.loads(json.dumps(e))
    for i, c in enumerate(e["clips"][:-1]):
        t = old[i + 1] + shift
        near = min(grid, key=lambda g: abs(g - t), default=t)
        d = round((near - t) * cutting.R) / cutting.R
        n, k, s = c.get("shot") or c.get("file") or "card", old[i + 1], c.get("speed", 1)
        still = c.get("card") or cutting.is_still(c)
        why = ""
        if abs(d) > most:
            why = f"nearest beat is {d:+.2f} s away"
        elif c.get("into"):
            why = "a soft change needs no beat"
        elif any(a < k and b > k + min(d, 0) - 0.1 and old[i] <= a for a, b, *_ in said):
            why = "someone still speaks"
        elif not still and media.probe(h / c["file"])["seconds"] < c["to"] + d * s + 0.02:
            why = "the take is not longer"
        elif cutting.length(c) + d < 0.4:
            why = "too short"
        if why:
            out.append(f"{n}: cut at {t:.2f} stays, {why}")
            d = 0.0
        elif still:
            c["seconds"] = round(c["seconds"] + d, 4)
        else:
            c["to"] = round(c["to"] + d * s, 4)
        if d:
            out.append(f"{n}: cut at {t:.2f} -> {t + d:.2f}")
        for x in (*ss, *(e.get("titles") or [])):   # what starts in the next clip goes with it
            if x is not m and old[i + 1] - 1e-3 <= x.get("_at", x["at"]) < (old[i + 2] if i + 2 < len(old) else 1e9):
                x["_at"] = x.get("_at", x["at"])
                for w in ("at", "to", "loop_to"):
                    if w in x:
                        x[w] = round(x[w] + shift + d, 3)
        shift += d
    for x in (*ss, *(e.get("titles") or [])):
        x.pop("_at", None)
    new, end = cutting.starts(e)
    for o in e.get("overlays") or []:   # each end goes with the clip it lies in: a logo over the whole film stays over the whole film
        moved = lambda t: end if t >= total - 0.02 else t + next(n - a for a, n in zip(reversed(old), reversed(new)) if a <= t + 1e-3)
        a, b = moved(o["at"]), moved(o["to"])
        long = o["to"] - o["at"]
        if b - a < 0.1 or Path(o["file"]).suffix.lower() not in cutting.STILL and media.seen(media.probe(h / o["file"])) + 0.05 < o.get("from", 0) + b - a:   # turned round, or a clip that has no more pictures
            b = a + long
        if o["to"] >= total - 0.02 and b < end - 0.02:
            out.append(f"LOOK {o['file']}: it went to the end of the film and has no more pictures, the last {end - b:.2f} s are without it")
        o.update(at=round(a, 3), to=round(min(b, end), 3))
    if e.get("sounds") and m.get("loop_to"):
        m["loop_to"] = round(m["loop_to"] + shift, 3)
    if bad := cutting.faults(h, e):
        raise No("nothing changed: " + "; ".join(bad))
    save(h / f"{name}.before-beat.json", before)
    save(f, e)
    return "\n".join([f"{m['file']}: {q['tempo']:g} beats a minute, {q['steady']:.0%} steady", *out, f"python -X utf8 film.py cut {p}{'' if name == 'edit' else ' ' + name}"])


def fit(f, seconds, out=None):
    """Bars out or in: the place where the music before and after sounds most alike, joined on the beat with a short cross fade."""
    import numpy as np
    x, sr = wave(f, 48000, 2), 48000
    long, want = len(x) / sr, float(seconds)
    if not 3 <= want <= 3600:
        raise No("--seconds 3 to 3600")
    out = Path(out) if out else Path(f).with_name(f"{Path(f).stem}-{want:g}s.flac")
    if out.resolve() == Path(f).resolve():
        raise No("--out would overwrite the source")
    q = beats_of(f)
    b, s = np.array(q["beats"]), spectrum(wave(f))
    s = (s - s.mean(0)) / (s.std(0) + 1e-6)
    step = lambda t: int(t * SR / HOP)
    beat = 60 / q["tempo"]
    parts, note, rest = [(0.0, long)], [], long - want
    near, over = step(beat), max(beat * 0.6, 0.045 * want)   # the last bit is made up by the speed, 4 percent at most

    def alike(a, c):
        i, j = step(a) - near, step(c) - near
        return -float(np.mean(np.abs(s[i:i + 3 * near] - s[j:j + 3 * near]))) if min(i, j) >= 0 and max(i, j) + 3 * near <= len(s) else -9.0
    tries, used = 0, []
    way = rest > 0
    while abs(rest) > beat * 0.6 and (rest > 0) == way and tries < 60:   # in one direction only, else it goes to and fro for ever
        tries += 1
        best = None
        for m, a in enumerate(b):
            for n, c in enumerate(b[m + 2::2]):   # whole bars, half a bar only when it must be
                g = c - a
                i = next((i for i, (u, w) in enumerate(parts) if u < (a if rest > 0 else c) < w and (rest < 0 or c < w)), None)   # a place that is still in it
                if i is None or a < 1.5 * beat or c > long - 3 * beat or g > abs(rest) + over:
                    continue
                v = alike(a, c) + 0.8 * min(g / abs(rest), 1) - 0.25 * (n % 2 == 0) - 0.3 * sum(o < c and a < z for o, z in used)   # one long jump rather than many, never the same bars again and again
                if best is None or v > best[0]:
                    best = (v, a, c, i)
        if not best:
            break
        _, a, c, i = best
        used.append((a, c))
        # out: jump from a to c; in: play up to c, then again from a
        u, w = parts[i]
        parts[i:i + 1] = [(u, a), (c, w)] if rest > 0 else [(u, c), (a, w)]
        note.append(f"{'left out' if rest > 0 else 'again'} {a:.1f} to {c:.1f} s")
        rest += (a - c) if rest > 0 else (c - a)
    fade = int(0.03 * sr)
    y = np.zeros((0, 2), np.float32)
    for u, w in parts:
        i, j = int(u * sr), min(int(w * sr) + (fade if w < long else 0), len(x))
        z = x[i:j].copy()
        if len(y):
            r = np.linspace(0, 1, fade, dtype=np.float32)[:, None]
            y[-fade:] = y[-fade:] * np.cos(r * np.pi / 2) + z[:fade] * np.sin(r * np.pi / 2)
            z = z[fade:]
        y = np.concatenate([y, z])
    # what is left is less than a beat: play it that much faster or slower
    left = len(y) / sr / want
    tmp = out.with_suffix(".tmp.f32")
    tmp.write_bytes(y.tobytes())
    media.ff("-f", "f32le", "-ar", sr, "-ac", 2, "-i", tmp, "-af", f"{media.tempo(left)},apad,atrim=0:{want},afade=t=out:st={max(want - 0.15, 0)}:d=0.15", out)
    tmp.unlink()
    if not 0.94 < left < 1.06:
        out.unlink()
        raise No(f"{long:.1f} s cannot become {want:g} s without being heard ({'; '.join(note) or 'no bars that sound alike'}): make the music nearer to that length, or fade it out")
    return out, note + [f"speed x{left:.3f}"]


# ---- command line: verbs
def main(a):
    val = lambda k: a[a.index(k) + 1] if k in a[:-1] else None
    r = [x for i, x in enumerate(a) if not x.startswith("--") and (not i or a[i - 1] not in ("--bpm", "--most", "--seconds", "--out"))]
    try:
        n = {k: float(val(k)) for k in ("--bpm", "--most", "--seconds") if val(k)}
    except ValueError:
        raise No("--bpm, --most and --seconds are numbers")
    if len(r) == 2 and r[0] in ("find", "fit") and not Path(r[1]).is_file():
        raise No(f"no file {r[1]}")
    if len(r) == 2 and r[0] == "find":
        q = find(r[1], n.get("--bpm") or score(r[1]))
        print(f"{q['tempo']:g} beats a minute, {q['steady']:.0%} steady, {len(q['beats'])} beats, bars at {', '.join(f'{x:g}' for x in q['bars'][:12])}" + (" ..." if len(q["bars"]) > 12 else ""), f"{r[1]}.beats.json", sep="\n")
    elif len(r) == 3 and r[0] == "snap":
        print(snap(r[1], r[2], n.get("--most", 0.35)))
    elif len(r) == 2 and r[0] == "fit" and "--seconds" in n:
        f, note = fit(r[1], n["--seconds"], val("--out"))
        print(f, "; ".join(note), "listen at the joins", sep="\n")
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    try:
        import owner
        sys.exit(main(owner.enter("beats.py", sys.argv[1:])))
    except (No, media.EngineError) as e:
        import learn
        learn.refused(e)
        sys.exit(1)
