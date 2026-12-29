"""look: judge a result without watching or hearing it. Prints only what is wrong; numbers go to <file>.look.json, pictures beside the file.
Usage: python -X utf8 look.py check F [--script "words that must be said"] [--size WxH] [--seconds N] [--silent] [--holds] [--cuts 2.5,4.0] [--dark 0-0.5] [--words 0.7-0.95] [--joined] [--kind music|speech|film|raw]
           --joined: made of finished parts that were checked before: black, still and cut places are not judged again
       python -X utf8 look.py sheet F [--from s --to s] [--every fps]    16 frames with times (or one sound picture)
       python -X utf8 look.py board A.png B.png ... [--out F.png]        up to 16 pictures side by side with names, no GPU needed
       python -X utf8 look.py close F --at s                             8 frames a second around a doubtful moment
       python -X utf8 look.py same CLIP|PICTURE --to FACE.png [--to OTHER.png ...] [--every 0.5]    is it the same person? the likeness of every face found to each given person, 0 to 1. No GPU needed
       python -X utf8 look.py seams F [--cuts 2.5,4.0]                   every cut as a row: half a second before, last picture, first picture, half a second after, with the loudness on both sides. The cuts of a finished film are known. No GPU needed
       python -X utf8 look.py zoom PICTURE|CLIP --part x,y,w,h [--at s]  one part enlarged, in shares of the picture: 0.4,0.1,0.3,0.3. No GPU needed
       python -X utf8 look.py face CLIP [--from s --to s] [--near x,y] [--voice]    eyes and mouth of the largest face, or of the one nearest to that place (shares of the picture), enlarged, up to 40 moments with times: before any close shot of a speaking person passes. --voice: every frame, up to 1.6 s, the mouth over a bar with the loudness of that frame: do lips and voice fit? No GPU needed
       python -X utf8 look.py motion CLIP [--from s --to s]              does it move like something alive? speed of the people and of the camera as a curve, stretches where nobody moves, and the largest moves as rows of pictures, 12 a second. No GPU needed
       python -X utf8 look.py strokes PAGE.png [...] [--share 0.5]       black and white drawing: how thin and how thick its lines are beside a real printed manga; --share: how much of the page's width this panel takes. Raw drawing, finished page, real page: all three
       python -X utf8 look.py mark PICTURE|CLIP --box x,y,w,h "what is wrong" [--box ...] [--at s] [--out F.png]    red numbered boxes on the faults
Lines: HARD = reject or repair, FLAG = look there. Every check that did not run is listed: silence is no pass.
Files: writes beside the file it looks at: <file>.look.json, sheets and marked pictures.
Exit codes: 0 no HARD fault, 1 HARD fault, 2 usage.
Sections: L28-104 basics · L105-268 checks · L269-391 sheets · L392-585 compare · L586-732 answers · L733-792 command line"""
import argparse, difflib, itertools, json, os, re, subprocess, sys, unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import conf, engine, media   # noqa: E402

TARGET = {"music": (conf.get("loud.music"), 1.5), "speech": (conf.get("loud.speech"), 1.5), "film": (conf.get("loud.film"), 2.0)}   # LUFS and how far off is fine
FONT = "C\\:/Windows/Fonts/arial.ttf"


# ---- basics: ffmpeg, words, frames
def ff(*a, binary=False):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostdin", *map(str, a)], capture_output=True)
    return r.stdout if binary else r.stderr.decode("utf-8", "replace")


def words(t):
    """Words of any script. Vowel signs belong to their letter; Hindi spellings that sound the same count as the same."""
    t = unicodedata.normalize("NFKD", t).lower().replace("’", "'").replace("\u093c", "").replace("\u0901", "\u0902")
    t = "".join(c if unicodedata.category(c)[0] in "LNM" or c == "'" else " " for c in unicodedata.normalize("NFC", t))
    t = re.sub(r"(.)\1{3,}", r"\1", t)   # the transcriber stutters on hummed or empty parts
    return [w for w in (x.strip("'") for x in t.split()) if w]


def unstuck(a, b):
    """A phrase heard four times or more in a row: over silence and hum the transcriber loops (once 60 times). It counts once, or not at all when the script never says it, and is always shown."""
    out, k, said = [], 0, []
    while k < len(b):
        for n in (2, 3, 4):
            p, r = b[k:k + n], 1
            while len(p) == n and b[k + r * n:k + (r + 1) * n] == p:
                r += 1
            if r >= 4:
                m = max((next(c for c in range(len(a)) if a[i + c * n:i + (c + 1) * n] != p) for i in range(len(a))), default=0)   # as often as the script itself repeats it: a chorus
                if r <= m:
                    out += p * r
                    k += r * n
                    break
                said.append(f"heard '{' '.join(p)}' {r} times in a row: the listener is stuck, or the voice is: listen")
                out += p * m
                k += r * n
                break
        else:
            out.append(b[k])
            k += 1
    return out, said


def parted(ws):
    """Japanese and Chinese write no spaces: there each sign counts as a word."""
    return [x for w in ws for x in (re.findall(r"[\u3040-\u30ff\u3400-\u9fff]|[^\u3040-\u30ff\u3400-\u9fff]+", w) if re.search(r"[\u3040-\u30ff\u3400-\u9fff]", w) else [w])]


def turned(script, heard):
    """Japanese says no with an ending, Chinese with one sign: as many of them must be heard as are written."""
    cjk = lambda t: re.search(r"[\u3040-\u30ff\u3400-\u9fff]", t or "")
    kana = re.search(r"[\u3040-\u30ff]", script or "")
    no = r"ません|ない|なかった|(?<=[らかさたまわばじく])なく|じゃな|[らかさたまわがば]ん(?=[。！？!?、」\s]|$)|(?<=[らかさたまわがばせ])[ずぬ](?=[に、。！？\s]|$)|(?<=[うくぐすつぬぶむる])な(?=[。！？!?、」\s]|よ|$)" if kana else r"[不没沒别別未无無]"
    return bool(cjk(script)) and len(re.findall(no, script)) != len(re.findall(no, heard or ""))


def compare(script, heard):
    """(share of wrong words, [differences])"""
    a, b = parted(words(script)), []
    for w, g in itertools.groupby(parted(words(heard))):   # stuck on one word: the transcriber, not the voice
        g = list(g)
        b += g if len(g) < 6 else [w]
    b, stuck = unstuck(a, b)
    if " ".join(a).replace(" ", "") == " ".join(b).replace(" ", ""):
        return 0.0, stuck
    out, n = stuck, 0
    for op, i, j, k, m in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        # an Indian script has several spellings for one sound: a near word is shown, not counted
        if op == "replace" and j - i == m - k and all(media.language(x) and difflib.SequenceMatcher(None, x, y).ratio() >= 0.7 for x, y in zip(a[i:j], b[k:m])):
            out.append(f"spelled '{' '.join(a[i:j])}' -> '{' '.join(b[k:m])}'")
        elif op != "equal":
            n += max(j - i, m - k)
            out.append(f"'{' '.join(a[i:j])}' -> '{' '.join(b[k:m])}'")
    return n / max(len(a), 1), out


def frames(f, w=64, h=36):
    import numpy as np
    b = ff("-v", "error", "-i", f, "-vf", f"scale={w}:{h}:flags=area,format=gray", "-f", "rawvideo", "-", binary=True)
    return np.frombuffer(b, np.uint8).reshape(-1, h, w).astype("float32")


# ---- checks: picture, sound, words
def pops(f):
    """[(from, to, x, y)]: something jumps in within one frame and out again within half a second, x and y from 0 to 1. Mouths, steam and hands move gradually."""
    import numpy as np
    b = ff("-v", "error", "-i", f, "-vf", "scale=64:36:flags=area,fps=24", "-f", "rawvideo", "-pix_fmt", "rgb24", "-", binary=True)
    v = np.frombuffer(b, np.uint8).reshape(-1, 36, 64, 3).astype("float32")
    d = lambda x, y: np.abs(x - y).max(-1)
    jump = np.array([d(x, y) for x, y in zip(v[1:], v)])   # jump[i]: from frame i to i + 1
    out = []
    for i in range(len(jump)):
        came = jump[i] > POP
        if not 4 <= came.sum() <= 460:   # more than a fifth of the picture: a cut or a flash, checked elsewhere
            continue
        for u in range(i + 1, min(i + 13, len(jump))):
            back = came & (jump[u] > POP) & (d(v[u + 1], v[i]) < POP / 2)
            if back.sum() >= 4:
                y, x = np.nonzero(back)
                if not out or i + 1 > out[-1][1] + 2:
                    out.append((i + 1, u, x.mean() / 64, y.mean() / 36))
                break
    return [(a / 24, (b + 1) / 24, x, y) for a, b, x, y in out]


POP = 45   # colour steps of 255


def picture_checks(f, p, o, say, num):
    import numpy as np
    v = p["video"]
    fps = eval_rate(v["avg_frame_rate"])
    log = ff("-i", f, "-an", "-vf", "blackdetect=d=0.1:pix_th=0.08,freezedetect=n=-60dB:d=0.25,scdet=t=10", "-f", "null", "-")
    dark = [tuple(float(x) for x in s.split("-")) for s in (o.dark or "").split(",") if s]   # planned: a fade, a soft change, a black card
    for a, b in re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", log):
        if o.joined or any(x - 0.1 <= float(a) and float(b) <= y + 0.1 for x, y in dark):
            continue
        say("HARD", f"black picture {float(a):.2f}-{float(b):.2f}s")
    for a, d in zip(re.findall(r"freeze_start: ([\d.]+)", log), re.findall(r"freeze_duration: ([\d.]+)", log) + ["to the end"] * 9) if not o.joined else []:
        say("FLAG" if o.holds else "HARD", f"frozen picture from {float(a):.2f}s for {d if d[0] == 't' else f'{float(d):.2f}s'}")
    plan = [float(x) for x in o.cuts.split(",")] if o.cuts else []
    cuts = [float(t) for s, t in re.findall(r"lavfi\.scd\.score: ([\d.]+), lavfi\.scd\.time: ([\d.]+)", log)]
    pic = frames(f)
    num["frames"] = len(pic)
    flash = []
    for t in cuts[:]:   # one odd frame and then the old picture again is a flash, not a cut
        i = round(t * fps)
        if 0 < i < len(pic) - 1 and np.abs(pic[i + 1] - pic[i - 1]).mean() < 0.3 * np.abs(pic[i] - pic[i - 1]).mean():
            flash.append(i)
        if i in flash or i - 1 in flash:
            cuts.remove(t)
    num["cuts"] = cuts
    for t in cuts if not o.joined else []:
        if not any(abs(t - x) < 0.15 for x in plan) and not any(x - 0.1 <= t <= y + 0.1 for x, y in dark):
            say("FLAG", f"cut at {t:.2f}s that was not planned")
    for x in plan:
        if x > 0 and not any(abs(t - x) < 0.15 for t in cuts):
            say("FLAG", f"no visible cut at the planned {x:.2f}s")
    if len(pic) > 8:
        m = pic.mean((1, 2))
        jump = np.abs(m[1:-1] - (m[:-2] + m[2:]) / 2)
        lim = max(6 * float(np.median(jump)), 2.0)
        hit = [i + 1 for i in np.flatnonzero(jump > lim) if not any(abs((i + 1) / fps - c) < 0.1 for c in cuts)]
        hit = [i for i in sorted({*hit, *flash}) if not any(x - 0.1 <= i / fps <= y + 0.1 for x, y in dark)]
        hit = [i for i in hit if jump[i - 1] == max(jump[k - 1] for k in hit if abs(k - i) < 3)]   # one flash also moves its neighbours' numbers
        if hit:
            say("FLAG", f"flash or flicker at {', '.join(f'{i / fps:.2f}s' for i in hit[:4])}" + (f" and {len(hit) - 4} more" if len(hit) > 4 else ""))
        found = pops(f)
        num["pops"] = len(found)
        for a, b, x, y in found if len(found) <= 4 else []:   # more: small fast things all the time, no single fault
            lo, hi = (float(v) for v in (o.words or "2-2").split("-"))   # where the captions stand, words come and go
            if not lo <= y <= hi and not any(a - 0.1 < c < b + 0.1 for c in cuts):
                say("FLAG", f"something is there only from {a:.2f} to {b:.2f}s, at {x:.0%} from the left, {y:.0%} from the top: look close --at {a:.2f}")
        move = float(np.abs(np.diff(pic, axis=0)).mean())
        num["motion"] = round(move, 3)
        if move < 0.15 and not o.holds:
            say("FLAG", "almost nothing moves")


def eval_rate(t):
    a, b = (t.split("/") + ["1"])[:2]
    return float(a) / float(b or 1) if float(b or 1) else 0.0


def sound_checks(f, p, o, say, num, skipped):
    import numpy as np
    l = media.levels(f)
    num["sound"] = l
    if l["lufs"] < -60:
        say("FLAG" if o.silent else "HARD", "the sound is silent") if not o.silent else None
        return
    if l["peak"] > (0.0 if o.kind == "raw" else -0.9):
        say("HARD", f"peak {l['peak']:.1f} dB, limit -1: lower it")
    if o.kind in TARGET and abs(l["lufs"] - TARGET[o.kind][0]) > TARGET[o.kind][1]:
        say("HARD", f"loudness {l['lufs']:.1f}, target {TARGET[o.kind][0]}: media.py audio loudness")
    log = ff("-i", f, "-vn", "-af", "silencedetect=n=-50dB:d=0.8", "-f", "null", "-")
    end = p["seconds"]
    for a, b in zip(re.findall(r"silence_start: (-?[\d.]+)", log), re.findall(r"silence_end: ([\d.]+)", log) + [str(end)]):
        if float(b) - float(a) > 0.8:
            say("FLAG", f"silence {max(float(a), 0):.2f}-{float(b):.2f}s")
    x = np.frombuffer(ff("-v", "error", "-i", f, "-vn", "-f", "f32le", "-", binary=True), np.float32)
    x = x.reshape(-1, int(p["audio"]["channels"]))   # each channel alone: a sum of both would look clipped
    top = np.abs(x) >= 0.999
    run = top[2:] & top[1:-1] & top[:-2]
    if run.any():
        say("HARD", f"clipping at {np.flatnonzero(run.any(1))[0] / int(p['audio']['sample_rate']):.2f}s")
    if o.script is not None or o.silent:
        heard = media.hear(f, media.language(o.script))
        if o.script and p["seconds"] > 25 and ((c := compare(o.script, heard["text"]))[0] > 0.2 or any("in a row" in d for d in c[1])):   # a long intro or music can catch the listener: once more in short parts, the better one counts
            again = media.hear(f, media.language(o.script), True)
            heard = min(heard, again, key=lambda h: (compare(o.script, h["text"])[0], sum("in a row" in d for d in compare(o.script, h["text"])[1])))
        num["heard"] = heard["text"]
        if o.silent and len(words(heard["text"])) > 2:
            say("HARD", f"someone speaks in a silent shot: '{heard['text'][:80]}'")
        if o.script is not None:
            wer, diff = compare(o.script, heard["text"])
            lost = any(re.search(r"\d|\b(not|no|never)\b|n't|नहीं|मत\b", d) for d in diff if not d.startswith(("spelled", "heard"))) or turned(o.script, heard["text"])
            if wer > 0.05 or lost or diff:
                say("HARD" if wer > 0.2 or lost else "FLAG", f"words {wer:.0%} off: {'; '.join(diff[:4])}")
    else:
        skipped.append("words (no --script)")


def check(o):
    f, p = Path(o.file), media.probe(o.file)
    found, num, skipped = [], {}, []
    say = lambda level, text: found.append((level, text))
    still = p["video"] and (p["video"]["codec_name"] in ("png", "mjpeg", "webp", "bmp")) and p["seconds"] < 0.1
    if p["video"]:
        size = f"{p['video']['width']}x{p['video']['height']}"
        num["size"] = size
        if o.size and o.size != size:
            say("HARD", f"size {size}, wanted {o.size}")
    if not still:
        num["seconds"] = round(p["seconds"], 2)
        if o.seconds and abs(p["seconds"] - o.seconds) > 0.1:
            say("HARD", f"length {p['seconds']:.2f}s, wanted {o.seconds:.2f}s")
        if p["video"]:
            picture_checks(f, p, o, say, num)
        if o.joined:
            skipped.append("black, still and cut places inside the parts: judged when each part was cut")
        if num.get("pops", 0) > 4:
            skipped.append("things that flash in (too much fast movement): step through it")
        d = [float(p[k].get("duration", 0) or 0) for k in ("video", "audio") if p[k]]
        if len(d) == 2 and min(d) and abs(d[0] - d[1]) > 0.1:
            say("FLAG", f"picture {d[0]:.2f}s and sound {d[1]:.2f}s differ")
        m = f.with_name(f.name + ".match.json")
        for k, v in json.loads(m.read_text("utf-8")).items() if m.exists() else []:
            num[f"match_{k}"] = v
            if v < 23:
                say("FLAG", f"the {k} frame differs from its given picture ({v:g} dB, wanted 23): compare them side by side")
        if p["audio"]:
            sound_checks(f, p, o, say, num, skipped)
        elif not o.silent:
            say("FLAG", "no sound track")
    skipped += ["who is in it (look.py same)", "hands, text, action: open the sheet"] if p["video"] else ["how it sounds: the owner listens"]
    found.sort(key=lambda x: x[0] != "HARD")
    bad = any(x == "HARD" for x, _ in found)
    f.with_name(f.name + ".look.json").write_text(json.dumps({"found": found, **num}, ensure_ascii=False, indent=1), "utf-8")
    print(f"{f.name}: {'FIX' if bad else 'LOOK' if found else 'OK'} | " + " ".join(f"{k}={v}" for k, v in num.items() if k in ("size", "seconds", "motion")))
    for a, t in found[:8]:
        print(f" {a} {t}")
    print(" not checked: " + "; ".join(skipped))
    return 1 if bad else 0


# ---- sheets: contact sheets, seams, boards
def sheet(o, fps=None, a=None, b=None, name="sheet"):
    f, p = Path(o.file), media.probe(o.file)
    out = f.with_name(f"{f.stem}.{name}.png")
    if not p["video"]:
        media.ff("-i", f, "-lavfi", "showspectrumpic=s=1000x360:legend=1:scale=log", "-frames:v", 1, "-update", 1, out)
        print(out)
        return 0
    a = a if a is not None else o.start or 0.0
    b = min(b if b is not None else o.end or p["seconds"], p["seconds"])
    w, h = p["video"]["width"], p["video"]["height"]
    cols, tile = (4, 476) if w >= h else (8, 236)
    fps = fps or o.every or 16 / max(b - a, 0.1)
    stamp = f"drawtext=fontfile='{FONT}':text='%{{pts\\:flt\\:{a}}}':x=6:y=6:fontsize={max(12, round(22 * w / tile))}:fontcolor=white:box=1:boxcolor=black"   # stamped before frames are picked: the true time
    media.ff("-ss", a, "-t", b - a, "-i", f, "-vf", f"{stamp},fps={fps:.4f}:start_time=0,scale={tile}:-2,tile={cols}x{16 // cols}:padding=4", "-frames:v", 1, "-update", 1, out)
    print(out)
    return 0


STEP = 12   # dB from one side of a cut to the other, above which the ear should judge it


def seams(f, at=None):
    """Rows of 4 pictures for each cut, 8 cuts a sheet. Where two takes do not join shows here, not in the takes."""
    import numpy as np
    from concurrent.futures import ThreadPoolExecutor
    f = Path(f)
    p, known = media.probe(f), f.with_name(f.name + ".cut.json")
    if not p["video"]:
        raise engine.EngineError(f"{f.name} has no picture")
    if at is None:
        at = json.loads(known.read_text("utf-8")).get("joins") if known.is_file() else None
        if at is None:
            raise engine.EngineError(f"nobody noted the cuts of {f.name}: --cuts 2.5,4.0")
    rate = eval_rate(p["video"]["r_frame_rate"])
    if bad := [t for t in at if not 1 / rate <= t <= p["seconds"] - 1 / rate]:
        raise engine.EngineError(f"no cut at {bad[0]:g} s: {f.name} is {p['seconds']:.2f} s long")
    if not at:
        print("no cut in it")
        return 0
    a = np.frombuffer(ff("-v", "error", "-i", f, "-ac", 1, "-ar", 8000, "-f", "f32le", "-", binary=True), "<f4") if p["audio"] else None
    level = lambda x, y: round(max(-70.0, 20 * float(np.log10(np.sqrt(np.mean(np.square(s))) + 1e-9))), 1) if (s := a[max(0, int(x * 8000)):int(y * 8000)]).size else -70.0
    wide = p["video"]["width"] >= p["video"]["height"]
    tile, note = 476 if wide else 236, []
    old = [x for x in f.parent.glob(f"{f.stem}.seams-*.png")]
    for x in old:   # pictures of an earlier look at the same file
        x.unlink()

    def row(k):
        t, n = at[k], round(at[k] * rate)   # n: the first picture after the cut
        back = min(round(rate / 2), n)
        want = [0, back - 1, back, back + round(rate / 2)]
        text = f"{k + 1}   {int(t // 60)}\\:{t % 60:05.2f}"
        if a is not None:
            x, y = level(t - 0.4, t), level(t, t + 0.4)
            jump = abs(x - y) > STEP and max(x, y) > -45   # below that nobody hears a step
            text += f"   sound {x:.0f} to {y:.0f} dB" + ("   JUMP" if jump else "")
            if jump:
                note.append((t, f"LISTEN at {t:.2f} s: the sound goes from {x:.0f} to {y:.0f} dB at the cut"))
        o = f.with_name(f"{f.stem}.seam{k}.part.png")
        media.ff("-ss", max(0, (n - back - 0.5) / rate), "-i", f, "-an", "-vf", f"select='{'+'.join(f'eq(n,{w})' for w in dict.fromkeys(want))}',scale={tile}:-2,tile=4x1:padding=4,pad=iw:ih+28:0:28:white,drawtext=fontfile='{FONT}':text='{text}':x=6:y=5:fontsize=18:fontcolor=black", "-frames:v", 1, "-update", 1, o)
        return o

    try:
        with ThreadPoolExecutor(4) as pool:
            rows = list(pool.map(row, range(len(at))))
        for i in range(0, len(rows), 8):
            part, out = rows[i:i + 8], f.with_name(f"{f.stem}.seams-{i // 8 + 1}.png")
            media.ff(*(x for r in part for x in ("-i", r)), "-filter_complex", "".join(f"[{j}:v]" for j in range(len(part))) + f"vstack=inputs={len(part)}" if len(part) > 1 else "null", "-frames:v", 1, "-update", 1, out)
            print(out)
    finally:
        for k in range(len(at)):
            f.with_name(f"{f.stem}.seam{k}.part.png").unlink(missing_ok=True)
    print(*(x for _, x in sorted(note)), f"{len(at)} cuts. Each row: does place, light, side, clothes, hand and movement go on? Only a picture strip: watch and hear each doubtful one", sep="\n")
    return 0


def board(files, out=None):
    """Pictures side by side with their names. Runs on the processor, so it never waits for the GPU."""
    fs = [Path(f) for f in files]
    if gone := [str(f) for f in fs if not f.is_file()]:
        print("NO: no file", ", ".join(gone))
        return 1
    if not out:   # never into the library or a draft
        d = media.bench("boards", *fs)
        d.mkdir(parents=True, exist_ok=True)
        out = d / f"{fs[0].parent.name}-{fs[0].stem}-{len(fs)}.png"
    out = Path(out)
    if out.resolve() in [f.resolve() for f in fs]:
        print("NO: the board would overwrite a picture")
        return 1
    cols = min(len(fs), 4)
    tile = 1920 // cols
    g = ""
    for i, f in enumerate(fs):
        name = re.sub(r"[^\w.\- ]", "_", f"{i + 1} {f.parent.name if f.parent.name != 'draft' else f.parent.parent.name} {f.stem}")
        g += f"[{i}:v]scale={tile}:{tile}:force_original_aspect_ratio=decrease,pad={tile}:{tile + 30}:(ow-iw)/2:30:white,setsar=1,format=rgb24,drawtext=fontfile='{FONT}':text='{name}':x=6:y=5:fontsize=18:fontcolor=black[p{i}];"
    spots = "|".join(f"{i % cols * tile}_{i // cols * (tile + 30)}" for i in range(len(fs)))
    g += "".join(f"[p{i}]" for i in range(len(fs))) + (f"xstack=inputs={len(fs)}:layout={spots}:fill=white" if len(fs) > 1 else "null")
    media.ff(*(x for f in fs for x in ("-i", f)), "-filter_complex", g, "-frames:v", 1, "-update", 1, out)
    print(out)
    return 0


LIKE = 0.363   # the makers' own border for "the same person" (OpenCV Zoo, SFace, cosine)


def faces(im):
    """[(share of the height, box, fingerprint)] of every face in a picture (BGR), largest first."""
    os.environ.setdefault("OPENCV_LOG_LEVEL", "ERROR")   # it warns twice a picture about its own insides
    import cv2
    d = engine.BASE / "models" / "faces"
    fs = d / "face_detection_yunet_2023mar.onnx", d / "face_recognition_sface_2021dec.onnx"
    if not all(f.is_file() for f in fs):
        raise engine.EngineError("the face models are missing: fetch.py")
    k = min(1.0, 1280 / max(im.shape[:2]))
    im = cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_AREA) if k < 1 else im
    h, w = im.shape[:2]
    _, got = cv2.FaceDetectorYN.create(str(fs[0]), "", (w, h), 0.85).detect(im)   # at 0.7 a fist was a face
    rec = cv2.FaceRecognizerSF.create(str(fs[1]), "")
    return sorted(((float(f[3]) / h, [round(float(v), 3) for v in (f[0] / w, f[1] / h, f[2] / w, f[3] / h)], rec.feature(rec.alignCrop(im, f)).copy()) for f in (got if got is not None else [])), key=lambda x: -x[0])


# ---- compare: same, zoom, face
def cut_short(f, p):
    """How far the data of a clip really goes, when that is clearly less than the file says, else None. Read, not decoded: quick."""
    d = media.ask(f, "-show_entries", "packet=stream_index,pts_time,duration_time") or {}
    ends = {}
    for x in d.get("packets", []):
        if x.get("pts_time"):
            ends[x["stream_index"]] = max(ends.get(x["stream_index"], -1e9), float(x["pts_time"]) + float(x.get("duration_time") or 0))
    v, num = p["video"], lambda x: float(x or 0)
    got = ends.get(v["index"], 0)
    if v.get("duration") and got < num(v.get("start_time")) + num(v["duration"]) - 0.5:
        return got
    return got if max(ends.values(), default=0) < p["seconds"] - 0.5 else None


def same(a):
    """Every face of a clip or picture against the given persons. A turned or very small face says little: those are counted, not judged."""
    os.environ.setdefault("OPENCV_LOG_LEVEL", "ERROR")
    import cv2
    import numpy as np
    to = [a[i + 1] for i, x in enumerate(a[:-1]) if x == "--to"]
    try:
        every = float(a[a.index("--every") + 1]) if "--every" in a else 0.5
    except (ValueError, IndexError):
        every = 0
    if len(a) < 2 or a[1].startswith("--") or not to or not 0.04 <= every <= 60:
        print("NO: same CLIP|PICTURE --to FACE.png [--to OTHER.png] [--every 0.5]")
        return 2
    if gone := [f for f in (a[1], *to) if not Path(f).is_file()]:
        raise engine.EngineError(f"no such file: {gone[0]}")
    read = lambda f: cv2.imdecode(np.fromfile(f, np.uint8), cv2.IMREAD_COLOR)   # imread cannot open a Hindi file name
    who = {}
    for f in to:
        im = read(f)
        got = faces(im) if im is not None else []
        if not got:
            raise engine.EngineError(f"no face found in {f}: give a picture from the front, of a real person or a lifelike one: drawn faces are often not seen")
        n = Path(f).stem if not re.fullmatch(r"v\d+", Path(f).parent.name) else Path(f).parent.parent.name   # library/characters/<name>/v001/face.png
        who[n if n not in who else f"{n}-{len(who) + 1}"] = got[0][2]
    still, rows = Path(a[1]).suffix.lower() in (".png", ".jpg", ".jpeg", ".webp"), []
    if still:
        pics = [(0.0, read(a[1]))]
    else:
        p = media.probe(a[1])
        v = p["video"]
        if not v:
            raise engine.EngineError(f"{a[1]} has no picture")
        if (end := cut_short(a[1], p)) is not None:
            raise engine.EngineError(f"{a[1]} is damaged or half copied: its picture ends at {end:.1f} s, before the file says")
        begin = [float(s.get("start_time") or 0) for s in (v, p["audio"]) if s]   # the picture may start after the sound, and a file's clock need not start at 0
        late = begin[0] - min(begin)
        w, h = media.square(v)
        raw = ff("-v", "error", "-i", a[1], "-vf", f"setpts=PTS-STARTPTS,fps={1 / every:.5f}:round=up,scale={w}:{h}", "-f", "rawvideo", "-pix_fmt", "bgr24", "-", binary=True)
        pics = [(late + k * every, x) for k, x in enumerate(np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3))]
    if not pics or pics[0][1] is None:
        raise engine.EngineError(f"{a[1]} cannot be read: damaged or half copied")
    small = 0
    for t, im in pics:
        for tall, box, x in faces(im):
            if tall < 0.08:
                small += 1
                continue
            score = {n: float((x @ y.T).item() / (np.linalg.norm(x) * np.linalg.norm(y))) for n, y in who.items()}
            rows.append((t, box, max(score, key=score.get), score))
    if not rows:
        print(f"no face large enough to compare in {len(pics)} pictures" + (f", {small} too small" if small else ""))
        return 0
    for n in who:
        s = sorted((r[3][n], r[0], r[1]) for r in rows if r[2] == n)
        if s:
            print(f"{n}: {len(s)} faces, likeness {s[len(s) // 2][0]:.2f} in the middle, lowest {s[0][0]:.2f} at {s[0][1]:.1f} s {s[0][2]}")
        else:
            print(f"{n}: no face is closest to this one")
    low = [r for r in rows if r[3][r[2]] < LIKE]
    if low:
        print(f"FLAG {len(low)} of {len(rows)} faces are below {LIKE}, the border for the same person: look at {', '.join(f'{r[0]:.1f} s' for r in low[:6])}. A turned head also scores low")
    if small:
        print(f"not compared: {small} faces lower than 8% of the picture")
    return 0


def zoom(a):
    """One part of a picture or of one frame, 1400 wide, beside nothing else: for hands, eyes, seams, letters."""
    val = lambda k, d="": a[a.index(k) + 1] if k in a[:-1] else d
    f = Path(a[1])
    try:
        x, y, w, h = (float(v) for v in val("--part").split(","))
        at = float(val("--at", "0"))
    except ValueError:
        x = y = w = h = at = -1
    if not f.is_file() or not (0 <= x < 1 and 0 <= y < 1 and 0 < w <= 1 - x + 1e-6 and 0 < h <= 1 - y + 1e-6 and at >= 0):
        print("NO: zoom <picture or clip> --part x,y,w,h in shares from 0 to 1, x+w and y+h at most 1")
        return 1
    d = media.bench("boards", f)
    d.mkdir(parents=True, exist_ok=True)
    out = d / f"{f.parent.name}-{f.stem}-zoom-{'-'.join(f'{round(v * 100)}' for v in (x, y, w, h))}{f'-{at:g}s' if at else ''}.png"
    out.unlink(missing_ok=True)
    media.ff(*(["-ss", at] if at else []), "-i", f, "-vf", f"crop=iw*{w}:ih*{h}:iw*{x}:ih*{y},scale=1400:-2:flags=lanczos", "-frames:v", 1, "-update", 1, out)
    print(made(out, f, at))
    return 0


def face(a):
    """Eyes and mouth of the largest face, enlarged and level, over the whole part: iris colour, pupils, lids, teeth. A contact sheet is too small for them: on 29 Dec 2026 a judge passed grey-green eyes that way."""
    os.environ.setdefault("OPENCV_LOG_LEVEL", "ERROR")
    import cv2
    import numpy as np
    val = lambda k: float(a[a.index(k) + 1]) if k in a[:-1] else None
    f = Path(a[1])
    try:
        t0, t1 = val("--from") or 0.0, val("--to")
        near = [float(v) for v in a[a.index("--near") + 1].split(",")] if "--near" in a[:-1] else None
        if near and not (len(near) == 2 and all(0 <= v <= 1 for v in near)):
            raise ValueError
    except ValueError:
        raise engine.EngineError("--from and --to take seconds, --near x,y two shares of the picture: 0.7,0.4") from None
    if not f.is_file():
        raise engine.EngineError(f"no such file: {f}")
    p = media.probe(f)
    if not p["video"]:
        raise engine.EngineError(f"{f.name} has no picture")
    t1 = min(p["seconds"], p["seconds"] if t1 is None else t1)
    if not 0 <= t0 < t1:
        raise engine.EngineError(f"--from must lie before --to, inside {p['seconds']:.2f} s")
    net = engine.BASE / "models" / "faces" / "face_detection_yunet_2023mar.onnx"
    if not net.is_file():
        raise engine.EngineError("the face models are missing: fetch.py")
    (w, h), rate = media.square(p["video"]), eval_rate(p["video"]["r_frame_rate"]) or 24
    voice = "--voice" in a
    if voice:
        t0 = round(t0 * rate) / rate   # between two frames the bar would be half a frame off
    if voice and not p["audio"]:
        raise engine.EngineError(f"{f.name} has no sound")
    if voice and (t1 - t0) * rate > 40.5:
        raise engine.EngineError(f"--voice shows every frame: at most {40 / rate:.1f} s at once, best around a word that begins with a vowel, or an m, b or p")
    step = 1 if voice else max(1, round((t1 - t0) * rate / 40 + 0.49))   # whole frames, so each time is true
    if voice:
        s = np.frombuffer(ff("-v", "error", "-ss", t0, "-t", t1 - t0 + 1, "-i", f, "-vn", "-af", "aresample=async=1:first_pts=0,highpass=f=100,lowpass=f=5000", "-ac", 1, "-ar", 24000, "-f", "f32le", "-", binary=True), np.float32)
        lot = [s[round(n / rate * 24000):round((n + 1) / rate * 24000)] for n in range(41)]
        level = [20 * float(np.log10(np.sqrt((x ** 2).mean()) + 1e-6)) if len(x) else -120.0 for x in lot]
        top = max(max(level[:max(1, round((t1 - t0) * rate))]), -60.0)   # only what is shown
    def pics():   # one at a time: 40 pictures of 4K are 1 GB
        run = subprocess.Popen([str(x) for x in ("ffmpeg", "-v", "error", "-nostdin", "-ss", t0, "-t", t1 - t0, "-i", f, "-vf", f"fps={rate:.6f}:start_time=0,scale={w}:{h},select=not(mod(n\\,{step}))", "-fps_mode", "passthrough", "-frames:v", 40, "-f", "rawvideo", "-pix_fmt", "bgr24", "-")], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        with run:
            while len(b := run.stdout.read(w * h * 3)) == w * h * 3:
                yield np.frombuffer(b, np.uint8).reshape(h, w, 3)
    k = min(1.0, 1280 / max(w, h))
    find, tiles, lost, wide = cv2.FaceDetectorYN.create(str(net), "", (round(w * k), round(h * k)), 0.7), [], [], []
    many = n = 0
    for n, im in enumerate(pics()):
        t = t0 + n * step / rate
        _, got = find.detect(cv2.resize(im, (round(w * k), round(h * k)), interpolation=cv2.INTER_AREA))
        if got is None:
            lost.append(t)
            continue
        many = max(many, len(got))
        q = (min(got, key=lambda v: np.hypot(v[0] + v[2] / 2 - near[0] * w * k, v[1] + v[3] / 2 - near[1] * h * k)) if near else max(got, key=lambda v: v[3]))[4:14].reshape(5, 2) / k   # eye, eye, nose, corner, corner of the mouth
        e = float(np.linalg.norm(q[0] - q[1]))
        wide.append(e)
        turn = float(np.degrees(np.arctan2(q[1][1] - q[0][1], q[1][0] - q[0][0])))
        size_ = max(e, float(np.linalg.norm((q[0] + q[1] - q[3] - q[4]) / 2)) * 0.8)   # from the side the eyes lie close together
        def cut(c, share, tall):
            m = cv2.getRotationMatrix2D((float(c[0]), float(c[1])), turn, 380 / (size_ * share))
            m[:, 2] += (190 - c[0], tall / 2 - c[1])
            return cv2.warpAffine(im, m, (380, tall), flags=cv2.INTER_CUBIC)
        if voice:
            x = np.vstack([cut((q[3] + q[4]) / 2, 1.3, 190), np.full((40, 380, 3), 40, np.uint8)])
            cv2.rectangle(x, (0, 194), (int(380 * min(1, max(0, (level[n] - top + 40) / 40))), 226), (90, 200, 90), -1)
            cv2.putText(x, f"{level[n]:.0f} dB", (290, 217), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1, cv2.LINE_AA)
        else:
            x = np.vstack([cut((q[0] + q[1]) / 2, 1.9, 120), cut((q[3] + q[4]) / 2, 1.3, 190), np.full((6, 380, 3), 255, np.uint8)])
        cv2.rectangle(x, (0, 0), (74, 22), (0, 0, 0), -1)
        cv2.putText(x, f"{t:.2f}", (5, 17), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1, cv2.LINE_AA)
        tiles.append(x)
    if not tiles:
        print(f"no face found in {n + 1} pictures from {t0:g} to {t1:g} s: nothing is checked")
        return 0
    cols = min(5, len(tiles))
    tiles += [np.zeros_like(tiles[0])] * (-len(tiles) % cols)
    d = media.bench("boards", f)
    d.mkdir(parents=True, exist_ok=True)
    out = d / f"{f.parent.name}-{f.stem}-face-{t0:g}-{t1:g}s{'-near-' + '-'.join(f'{v:g}' for v in near) if near else ''}{'-voice' if voice else ''}.png"
    cv2.imencode(".png", np.vstack([np.hstack(tiles[i:i + cols]) for i in range(0, len(tiles), cols)]))[1].tofile(out)   # imwrite cannot write a Hindi file name
    print(out)
    print("look: mouth open where the bar is long, shut on m, b, p (a dip); up to 1 frame early or 2 late is fine, more: move the picture against the voice in the cut" if voice else "look: iris the same colour all the time, pupil round, both eyes to one point; teeth one light shape, the same teeth each time")
    if sorted(wide)[len(wide) // 2] < 40:
        print(f"FLAG the eyes are only {sorted(wide)[len(wide) // 2]:.0f} pixels apart: too small to judge here, look again at final size")
    if many > 1 and not near:
        print(f"up to {many} faces in the picture, only the largest is on the board: the others with --near x,y")
    if lost:
        print(f"not seen: no face at {', '.join(f'{t:.2f}' for t in lost[:8])} s" + (f" and {len(lost) - 8} more" if len(lost) > 8 else ""))
    return 0


# ---- answers: what was made, marks
def made(out, f, at):
    """ffmpeg says nothing when the second lies after the end: no picture is a refusal, never a path to nothing."""
    if not out.is_file():
        raise engine.EngineError(f"no picture: {Path(f).name} has nothing at {at:g} s")
    return out


def mark(f, boxes, at=0.0, out=None):
    """Red numbered boxes with their faults written under the picture. boxes: [((x, y, w, h), text)] in shares of the picture."""
    f = Path(f)
    if not f.is_file() or not boxes or not all(0 <= x < 1 and 0 <= y < 1 and 0 < w <= 1 - x + 1e-6 and 0 < h <= 1 - y + 1e-6 for (x, y, w, h), _ in boxes):
        raise engine.EngineError("mark <picture or clip> --box x,y,w,h \"what is wrong\", in shares from 0 to 1, x+w and y+h at most 1")
    out = Path(out) if out else media.bench("boards", f) / f"{f.parent.name}-{f.stem}-marked{f'-{at:g}s' if at else ''}.png"
    if out.resolve() == f.resolve():
        raise engine.EngineError("the marked picture would overwrite the original")
    out.parent.mkdir(parents=True, exist_ok=True)
    at = 0 if f.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp") else at
    out.unlink(missing_ok=True)   # an older one must not pass for the new one
    g = "scale=1400:-2"
    for i, ((x, y, w, h), _) in enumerate(boxes, 1):
        g += f",drawbox=x=iw*{x}:y=ih*{y}:w=iw*{w}:h=ih*{h}:c=red:t=5,drawtext=fontfile='{FONT}':text='{i}':x=w*{x}+9:y=h*{y}+8:fontsize=34:fontcolor=white:box=1:boxcolor=red:boxborderw=5"
    g += f",pad=iw:ih+{len(boxes) * 34 + 8}:0:0:white"
    for i, (_, t) in enumerate(boxes, 1):
        t = re.sub(r"[^\w.,\- ]", " ", t)[:110]
        g += f",drawtext=fontfile='{FONT}':expansion=none:text='{i}  {t}':x=10:y=h-{(len(boxes) - i + 1) * 34}:fontsize=24:fontcolor=red"
    media.ff(*(["-ss", at] if at else []), "-i", f, "-vf", g, "-frames:v", 1, "-update", 1, out)
    return made(out, f, at)


def strokes(a):
    """Widths in pixels at a page 1414 wide. Real: 100 pages of Give My Regards to Black Jack 1: thin 1.0, middle 2.0, thick 3.2.
    On 29 Dec 2026 a finishing script had made every fine line 3 px wide: the raw drawings were good, the pages looked filtered."""
    import cv2
    import numpy as np
    share = float(a[a.index("--share") + 1]) if "--share" in a[:-1] else 1.0
    if not 0.05 <= share <= 1:
        raise engine.EngineError("--share: the panel's part of the page's width, 0.05 to 1")
    bad = 0
    for f in [x for i, x in enumerate(a) if i and x != "--share" and a[i - 1] != "--share"]:
        g = cv2.imdecode(np.fromfile(f, np.uint8), cv2.IMREAD_GRAYSCALE) if Path(f).is_file() else None
        if g is None:
            raise engine.EngineError(f"no picture: {f}")
        k = 1414 * share / g.shape[1]
        g = cv2.resize(g, None, fx=2 * k, fy=2 * k, interpolation=cv2.INTER_AREA if 2 * k < 1 else cv2.INTER_CUBIC)
        ink = (g < 128).astype(np.uint8)
        n, l, s, _ = cv2.connectedComponentsWithStats(ink, connectivity=8)
        keep = np.zeros(n, np.uint8)
        keep[1:] = np.maximum(s[1:, 2], s[1:, 3]) >= 30   # dots are no lines
        d = cv2.distanceTransform(keep[l], cv2.DIST_L2, 5)
        w = d[(d >= cv2.dilate(d, np.ones((3, 3)))) & (keep[l] > 0)]
        w = w[w < 9]
        if len(w) < 200:
            print(f"{Path(f).name}: too few lines to measure")
            continue
        lo, mid, hi = np.percentile(w, [10, 50, 90])
        print(f"{Path(f).name}: thin {lo:.1f}, middle {mid:.1f}, thick {hi:.1f} px, thick is {hi / lo:.1f} times thin (real page: 1.0, 2.0, 3.2, 3.2 times)")
        if hi / lo < 2.5 or lo > 1.6:
            bad += 1
            print("FLAG the fine lines are gone: look at the raw drawing beside it; no script may thicken lines or lay dots over them")
    return 1 if bad else 0


def speeds(f, t0, t1):
    """(pictures 12 a second, speed of the people, speed of the camera), in percent of the width for 1/12 s."""
    import cv2
    import numpy as np
    p = media.probe(f)
    w, h = media.square(p["video"])
    w, h = 480, round(480 * h / w / 2) * 2
    x = np.frombuffer(ff("-v", "error", "-ss", t0, "-t", t1 - t0, "-i", f, "-vf", f"fps=12,scale={w}:{h}", "-f", "rawvideo", "-pix_fmt", "bgr24", "-", binary=True), np.uint8).reshape(-1, h, w, 3)
    g, flow = [cv2.cvtColor(i, cv2.COLOR_BGR2GRAY) for i in x], cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_FAST)
    Y, X = np.mgrid[0:h, 0:w].astype(np.float32)
    cam, body = [0.0], [0.0]
    for u, v in zip(g, g[1:]):
        d, q, m = flow.calc(u, v, None), cv2.goodFeaturesToTrack(u, 200, 0.01, 8), None
        if q is not None and len(q) > 12:
            m, _ = cv2.estimateAffinePartial2D(q[:, 0], np.float32([k + d[int(k[1]), int(k[0])] for k in q[:, 0]]), ransacReprojThreshold=1.0)
        m = np.float32([[1, 0, 0], [0, 1, 0]]) if m is None else m
        c = np.dstack([m[0, 0] * X + m[0, 1] * Y + m[0, 2] - X, m[1, 0] * X + m[1, 1] * Y + m[1, 2] - Y])
        cam.append(float(np.hypot(c[..., 0], c[..., 1]).mean()) / w * 100)
        r = np.hypot(*(d - c).transpose(2, 0, 1)).ravel()
        body.append(float(np.partition(r, -h * w // 20)[-h * w // 20:].mean()) / w * 100)   # the twentieth of the picture that moves most
    body[0], cam[0] = body[min(1, len(body) - 1)], cam[min(1, len(cam) - 1)]
    return x, body, cam


def motion(a):
    """Speeds in percent of the picture's width for 1/12 s; the camera's own movement is taken out of that of the people.
    Measured on 24 shots of two real films: the middle speed of the people 0.14 to 1.3 for most, the longest rest 0.7 s."""
    import cv2
    import numpy as np
    f = Path(a[1])
    if not f.is_file():
        raise engine.EngineError(f"no such file: {f}")
    p, val = media.probe(f), lambda k: float(a[a.index(k) + 1]) if k in a[:-1] else None
    try:
        t0, t1 = val("--from") or 0.0, val("--to")
    except ValueError:
        raise engine.EngineError("--from and --to take seconds") from None
    if not p["video"]:
        raise engine.EngineError(f"{f.name} has no picture")
    t1 = min(p["seconds"], t1 or p["seconds"])
    if not 0 <= t0 < t1 or not 0.5 <= t1 - t0 <= 30:
        raise engine.EngineError(f"half a second to 30 s at once, inside {p['seconds']:.2f} s: --from s --to s, shot by shot")
    x, body, cam = speeds(f, t0, t1)
    h, w = x.shape[1:3]
    at, rest, s = lambda i: t0 + i / 12, [], None
    for i, v in enumerate([*body, 9.0]):
        if v < 0.06 and s is None:
            s = i
        elif v >= 0.06 and s is not None:
            rest += [(at(s), at(i))] if i - s >= 12 else []
            s = None
    left, peaks = list(np.argsort(body)[::-1]), []   # the largest moves, a second apart
    while left and len(peaks) < 3:
        i = int(left.pop(0))
        if all(abs(i - k) >= 12 for k in peaks):
            peaks.append(i)
    tw, th = 176, round(176 * h / w)
    top = np.full((150, 9 * tw, 3), 24, np.uint8)
    hi = max(1.0, *body, *cam)
    for vs, col in ((cam, (200, 150, 90)), (body, (120, 220, 120))):
        cv2.polylines(top, [np.int32([[k * (9 * tw - 1) / max(1, len(vs) - 1), 128 - 105 * v / hi] for k, v in enumerate(vs)])], False, col, 2, cv2.LINE_AA)
    for k in range(int(t1 - t0) + 1):
        cv2.putText(top, f"{t0 + k:g}s", (int(k * 12 * (9 * tw - 1) / max(1, len(body) - 1)) + 2, 145), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (170, 170, 170), 1, cv2.LINE_AA)
    cv2.putText(top, f"green: people   blue: camera   top = {hi:.1f}", (6, 14), cv2.FONT_HERSHEY_SIMPLEX, 0.42, (220, 220, 220), 1, cv2.LINE_AA)
    rows = [top]
    for i in sorted(peaks):
        s, row = max(0, min(i - 4, len(x) - 9)), []
        for k in range(s, s + 9):
            t = cv2.resize(x[min(k, len(x) - 1)], (tw, th), interpolation=cv2.INTER_AREA)
            cv2.putText(t, f"{at(k):.2f}", (3, 13), cv2.FONT_HERSHEY_SIMPLEX, 0.42, (255, 255, 255), 1, cv2.LINE_AA)
            row.append(t)
        rows.append(np.hstack(row))
    d = media.bench("boards", f)
    d.mkdir(parents=True, exist_ok=True)
    out = d / f"{f.parent.name}-{f.stem}-motion-{t0:g}-{t1:g}s.png"
    cv2.imencode(".png", np.vstack(rows))[1].tofile(out)
    print(out)
    print(f"people: middle speed {np.median(body):.2f}, largest {max(body):.2f} at {at(int(np.argmax(body))):.2f} s; camera: middle {np.median(cam):.2f}, largest {max(cam):.2f}. Real film shots: people 0.14 to 1.3")
    for u, v in rest:
        print(f"FLAG nobody moves from {u:.2f} to {v:.2f} s: somebody alive breathes, blinks, shifts; real shots rested 0.7 s at most")
    print("look at each row: eyes or breath first, then head, then body? weight, a reason, an end? hair and cloth a little later? no glide at one speed, no floating, no loop")
    return 0


# ---- command line: verbs
def main(a):
    if a[:1] == ["mark"] and len(a) > 1:
        val = lambda k: a[a.index(k) + 1] if k in a[:-1] else None
        try:
            b = [(tuple(float(v) for v in a[i + 1].split(",")), a[i + 2]) for i, x in enumerate(a[:-2]) if x == "--box"]
            print(mark(a[1], [x for x in b if len(x[0]) == 4], float(val("--at") or 0), val("--out")))
        except ValueError:
            raise engine.EngineError("--box x,y,w,h needs four numbers, --at a second")
        return 0
    if a[:1] == ["same"]:
        return same(a)
    if a[:1] == ["seams"] and len(a) > 1:
        try:
            return seams(a[1], sorted({float(x) for x in a[a.index("--cuts") + 1].split(",")}) if "--cuts" in a[:-1] else None)
        except ValueError:
            raise engine.EngineError("--cuts takes seconds: 2.5,4.0") from None
    if a[:1] == ["zoom"] and len(a) > 1:
        return zoom(a)
    if a[:1] == ["face"] and len(a) > 1:
        return face(a)
    if a[:1] == ["strokes"] and len(a) > 1:
        return strokes(a)
    if a[:1] == ["motion"] and len(a) > 1:
        return motion(a)
    if a[:1] == ["board"] and len(a) > 1:
        out = a[a.index("--out") + 1] if "--out" in a[:-1] else None
        return board([x for i, x in enumerate(a) if i and x != "--out" and a[i - 1] != "--out"][:16], out)
    p = argparse.ArgumentParser(add_help=False, usage=__doc__)
    p.add_argument("verb", choices=["check", "sheet", "close"])
    p.add_argument("file")
    for n in ("--script", "--size", "--cuts", "--dark", "--words"):
        p.add_argument(n)
    p.add_argument("--kind", default="raw", choices=["raw", *TARGET])
    for n, d in (("--seconds", "seconds"), ("--from", "start"), ("--to", "end"), ("--every", "every"), ("--at", "at")):
        p.add_argument(n, dest=d, type=float)
    p.add_argument("--silent", action="store_true")
    p.add_argument("--holds", action="store_true")
    p.add_argument("--joined", action="store_true")
    if not a:
        print(__doc__)
        return 2
    o = p.parse_args(a)
    if o.verb == "check":
        return check(o)
    if o.verb == "close":
        return sheet(o, 8, max((o.at or 0) - 1, 0), max((o.at or 0) - 1, 0) + 2, f"close-{o.at or 0:g}")
    return sheet(o)


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except engine.Busy as e:
        print("BUSY:", e)
        sys.exit(3)
    except engine.EngineError as e:
        import learn
        learn.refused(e, "FAILED")
        sys.exit(1)
