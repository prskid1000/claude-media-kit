"""words: every letter that stands on a moving picture: captions, captions word by word, sung lines, titles, names, credits. Set by the kit, never drawn by a model, so they are always spelled right.
Usage: python -X utf8 words.py times <recording> "<its words>" [--language hi]     when each word is spoken: <recording>.words.json, used again by itself
       python -X utf8 words.py try <WxH> <style> "<words>" [--out F.png]           one picture that shows a style, no GPU
       python -X utf8 words.py cover <picture> "<title>" [--small "<line below>"] [--size 1280x720] [--place middle|top|low] [--color #ffffff] [--font F] [--out F.png]     cover or thumbnail; beside it a small view, as a phone shows it
Styles for captions: plain (whole sentence), pop (a few words, the spoken one coloured), one (one big word at a time), sing (the line fills with colour as it is sung)
film.py cut uses this for "captions" and "titles" in edit.json: python -X utf8 cutting.py. Exit codes: 0 ok, 1 refused, 2 usage."""
import difflib, json, os, re, sys, tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib import No   # noqa: E402

STYLES = ("plain", "pop", "one", "sing")
KINDS = ("title", "top", "lower", "credits")
FONTS = {"hi": "Nirmala UI", "ja": "Yu Gothic UI", "ko": "Malgun Gothic"}   # what Windows brings; every Indian script is in Nirmala UI
SAFE = {"tall": (0.111, 0.178, 0.15, 0.35), "wide": (0.05, 0.05, 0.05, 0.08)}   # left, right, top, bottom: beyond it lie the app's buttons, x 120-888 and y 288-1248 of 1080x1920


def safe(w, h):
    return SAFE["tall" if h > w else "wide"]


def font(text, wish=None):
    import media
    l = media.language(text)
    return wish or (FONTS.get(l, FONTS["hi"]) if l else "Segoe UI Semibold")


def color(c):
    """#rrggbb as the caption file writes it."""
    if not re.fullmatch(r"#[0-9a-fA-F]{6}", c or ""):
        raise No(f"a colour is written like #ffcc00, not {c}")
    return f"&H00{c[5:7]}{c[3:5]}{c[1:3]}&".upper().replace("&H", "&H")


def clean(t):
    return re.sub(r"[{}\\]", "", str(t)).strip().replace("\n", r"\N")


def clock(t):
    c = max(0, round(t * 100))
    return f"{c // 360000}:{c // 6000 % 60:02d}:{c // 100 % 60:02d}.{c % 100:02d}"


def spread(text, a, b):
    """Times without listening: each word gets its share by letters."""
    ws = text.split()
    n, t, out = sum(len(w) + 1 for w in ws) or 1, a, []
    for w in ws:
        e = t + (b - a) * (len(w) + 1) / n
        out.append([round(t, 3), round(e, 3), w])
        t = e
    return out


def align(text, heard, a, b):
    """The script's words with the heard times. A word the listener wrote otherwise gets its place between its neighbours."""
    import look
    ws = text.split()
    key = lambda w: "".join(look.words(w))
    x, y = [key(w) for w in ws], [key(w[2]) for w in heard]
    got = [None] * len(ws)
    for op, i, j, k, m in difflib.SequenceMatcher(None, x, y, autojunk=False).get_opcodes():
        if op == "equal" or op == "replace" and j - i == m - k:
            for n in range(j - i):
                got[i + n] = [heard[k + n][0], heard[k + n][1]]
    i = 0
    while i < len(ws):
        if got[i]:
            i += 1
            continue
        j = i
        while j < len(ws) and not got[j]:
            j += 1
        lo = got[i - 1][1] if i else a
        hi = max(got[j][0] if j < len(ws) else b, lo + 0.05 * (j - i))
        got[i:j] = [s[:2] for s in spread(" ".join(ws[i:j]), lo, hi)]
        i = j
    out, last = [], 0.0
    for w, (s, e) in zip(ws, got):   # never backwards, never of no length
        s = max(s, last)
        e = max(e, s + 0.05)
        out.append([round(s, 3), round(e, 3), w])
        last = e
    return out


def times(f, text, language=None):
    """[[from, to, word]] in seconds of the recording. Heard once by the local Whisper model, then kept beside the file."""
    import media
    f = Path(f)
    k, c = {"size": f.stat().st_size, "text": " ".join(text.split())}, f.with_name(f.name + ".words.json")
    if c.is_file() and (o := json.loads(c.read_text("utf-8"))) and all(o.get(x) == v for x, v in k.items()):
        return o["words"]
    h = media.hear(f, language or media.language(text))
    w = align(text, h["words"], 0.0, media.probe(f)["seconds"])
    c.write_text(json.dumps({**k, "words": w}, ensure_ascii=False), "utf-8")
    return w


def groups(ws, most, letters):
    """A few words that are read at one glance; a new group after a pause or a full stop."""
    out = []
    for w in ws:
        g = out[-1] if out else None
        if not g or len(g) >= most or sum(len(x[2]) + 1 for x in g) + len(w[2]) > letters or w[0] - g[-1][1] > 0.5 or re.search(r"[.!?\u0964…]$", g[-1][2]):
            out.append([w])
        else:
            g.append(w)
    for a, b in zip(out, out[1:]):   # one word left alone on the screen reads badly
        if most > 1 and len(b) == 1 and len(a) > 2 and b[0][0] - a[-1][1] <= 0.5 and not re.search(r"[.!?\u0964…]$", a[-1][2]):
            b.insert(0, a.pop())
    return out


def fit(text, size, width, latin="arialbd.ttf"):
    """A word is never cut in two: the size at which the longest one fits the width."""
    from PIL import ImageFont
    import media
    try:
        f = ImageFont.truetype("C:/Windows/Fonts/" + ("Nirmala.ttc" if media.language(text) else latin), 100)
        k = max(f.getlength(w) for w in re.split(r"\s+|\\N", text) if w) / 100
    except (OSError, ValueError):
        return size
    return min(size, int(width / k * 0.95)) if k else size


def high(text, size, width):
    """How high a text is once it is wrapped at this width."""
    from PIL import ImageFont
    import media
    f, out = ImageFont.truetype("C:/Windows/Fonts/" + ("Nirmala.ttc" if media.language(text) else "ariblk.ttf"), 100), 0
    for part in text.split(r"\N"):
        x = 0.0
        out += 1
        for t in part.split():
            n = f.getlength(t + " ") * size / 100
            if x and x + n > width * 0.95:
                x, out = 0.0, out + 1
            x += n
    return out * size * 1.35


def sheet(w, h, said, titles=(), captions="plain", up=None, hue="#ffd400", face=None, scale=1.0):
    """The whole caption file. said: [(from, to, text, [[from, to, word]] or None)] in film time."""
    if captions not in (*STYLES, None):
        raise No(f"caption style {captions}: one of {', '.join(STYLES)}")
    tall, base, (l, r, t, b) = h > w, min(w, h), safe(w, h)
    up = up if up is not None else b if tall else 0.1
    L, R, room, ev, st = round(l * w), round(r * w), w * (1 - l - r), [], []
    on, hue = color(hue), color(hue)

    def style(n, f, size, align, v, bold=1, line=None):
        line = line if line is not None else max(1, size * 0.09)
        st.append(f"Style: {n},{f},{size},&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,{bold},0,0,0,100,100,0,0,1,{line:.1f},{size * 0.03:.1f},{align},{L},{R},{v},1")

    def say(a, e, n, text):
        if e > a:
            ev.append(f"Dialogue: 0,{clock(a)},{clock(e)},{n},,0,0,0,,{text}")
    all_ = " ".join(x[2] for x in said)
    if captions and said:
        f = font(all_, face)
        big = {"plain": 0.08 if tall else 0.069, "pop": 0.105 if tall else 0.085, "one": 0.15 if tall else 0.12, "sing": 0.085 if tall else 0.075}[captions] * base * scale
        big = fit(all_, round(big), room)
        style("cap", f, big, 2, round(up * h))
        for a, e, text, ws in said:
            if captions == "plain":
                say(a, max(e, a + 1.0), "cap", clean(text))
                continue
            gs = groups(ws or spread(text, a, e), 1 if captions == "one" else 4 if captions == "pop" else 99, 99 if captions == "one" else 18 if tall else 28 if captions == "pop" else 42)
            for i, g in enumerate(gs):
                end = min(g[-1][1] + 0.25, gs[i + 1][0][0]) if i + 1 < len(gs) else max(g[-1][1] + 0.25, e)
                if captions == "sing":   # \kf fills from the left, in hundredths of a second
                    out, at = "", g[0][0]
                    for s, z, x in g:
                        out += (f"{{\\k{round((s - at) * 100)}}}" if s > at + 0.005 else "") + f"{{\\kf{max(1, round((z - s) * 100))}}}{clean(x)} "
                        at = z
                    say(g[0][0], end, "cap", f"{{\\1c{hue}\\2c&HFFFFFF&}}" + out.strip())
                    continue
                for j, (s, z, x) in enumerate(g):   # one event per word: the letters of a word are never parted, joined Indian letters stay whole
                    z = g[j + 1][0] if j + 1 < len(g) else end
                    say(s if j else g[0][0], z, "cap", " ".join(f"{{\\1c{on}\\fscx108\\fscy108}}{clean(y[2])}{{\\r}}" if n == j else clean(y[2]) for n, y in enumerate(g)))
    for n, q in enumerate(titles):
        k, text = q.get("kind", "title"), q.get("text", "")
        if k not in KINDS or not text and k != "credits" or q.get("to", 0) <= q.get("at", 0):
            raise No(f"title {n + 1}: kind {', '.join(KINDS)}; text; at before to")
        f, c = font(str(text) + str(q.get("lines", "")), q.get("font")), f"\\1c{color(q.get('color', '#ffffff'))}"
        fade = "" if q.get("how") == "none" else f"\\fad({min(500, round((q['to'] - q['at']) * 250))},{min(500, round((q['to'] - q['at']) * 250))})"
        if k == "credits":
            rows = q.get("lines") or []
            if not rows:
                raise No(f"title {n + 1}: credits need \"lines\": [[\"what\", \"who\"], ...]")
            size = round(0.06 * base * q.get("scale", 1))
            style(f"t{n}", f, size, 8, 0, 0, 0)
            body = r"\N\N".join(rf"{{\fs{round(size * 0.72)}\1a&H40&}}{clean(x[0])}\N{{\fs{size}\1a&H00&}}{clean(x[1])}" if len(x) > 1 and x[0] else clean(x[-1]) for x in ([x] if isinstance(x, str) else x for x in rows))
            high = round(size * 1.35 * sum(3 if len(x) > 1 and not isinstance(x, str) else 2 for x in rows))
            if q.get("how") == "roll":
                say(q["at"], q["to"], f"t{n}", rf"{{\an8\move({w // 2},{h},{w // 2},{-high}){c}}}{body}")
            elif high > h * (1 - t - b):
                raise No(f"title {n + 1}: {len(rows)} credit lines do not fit one picture: \"how\": \"roll\", or two titles")
            else:
                say(q["at"], q["to"], f"t{n}", rf"{{\an5\pos({w // 2},{h // 2}){fade}{c}}}{body}")
            continue
        size = fit(clean(text), round({"title": 0.13, "top": 0.075, "lower": 0.07}[k] * base * q.get("scale", 1)), room)
        style(f"t{n}", f, size, {"title": 5, "top": 8, "lower": 1}[k], round({"title": 0, "top": t * h, "lower": (b if tall else 0.12) * h}[k]), 1, None if k != "title" else size * 0.03)
        more = rf"\N{{\fs{round(size * (0.45 if k == 'title' else 0.72))}\b0}}{clean(q['small'])}" if q.get("small") else ""
        say(q["at"], q["to"], f"t{n}", f"{{{fade}{c}}}{clean(text)}{more}")
    return ("[Script Info]\nScriptType: v4.00+\nWrapStyle: 0\nScaledBorderAndShadow: yes\n" + f"PlayResX: {w}\nPlayResY: {h}\n\n[V4+ Styles]\n"
            "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
            + "\n".join(st) + "\n\n[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n" + "\n".join(ev) + "\n")


def cover(pic, title, out, size, small=None, place="low", hue="#ffffff", face=None):
    """A picture with a large title and a soft shade under it. Returns the cover and a view 200 pixels wide."""
    import cutting
    import media
    w, h = size
    l, r, t, b = safe(w, h)
    if not clean(title):
        raise No("a cover needs a title")
    if face and not re.fullmatch(r"[\w .\-]+", face):
        raise No(f"no font has the name {face}")
    title, most, room = clean(title), round((0.17 if h > w else 0.2) * min(w, h)), w * (1 - l - r)
    solid = lambda t: re.search(r"[\u3040-\u30ff\u3400-\u9fff]", t) and " " not in t and r"\N" not in t   # no spaces: nothing else breaks the lines
    if solid(title):
        n = max(range(1, 7), key=lambda n: min(most, room * 0.95 / -(-len(title) // n), h * 0.36 / n / 1.35) - n * 0.01)
        per = -(-len(title) // n)
        q, title = round(min(most, room * 0.95 / per, h * 0.36 / n / 1.35)), r"\N".join(title[i:i + per] for i in range(0, len(title), per))
    else:
        q = fit(title, most, room)
    while q > 20 and high(title, q, w * (1 - l - r)) + (high(clean(small), q * 0.42, w * (1 - l - r)) if small else 0) > h * 0.42:   # all of it stays in its half
        q = round(q * 0.93)
    small = clean(small or "")
    if solid(small):
        k = max(1, int(room * 0.95 / (q * 0.42)))
        small = r"\N".join(small[i:i + k] for i in range(0, len(small), k))
    al, v = {"middle": (5, 0), "top": (8, round(max(t, 0.05) * h)), "low": (2, round((b if h > w else 0.09) * h))}[place]
    f = font(title, face or "Arial Black")
    more = rf"\N{{\fs{round(q * 0.42)}\b0}}{small}" if small else ""
    s = Path(tempfile.gettempdir()) / f"cover-{os.getpid()}.ass"   # a name FFmpeg can read, whatever --out is called
    s.write_text(sheet(w, h, []).replace("\n\n[Events]", f"\nStyle: big,{f},{q},{color(hue)},{color(hue)},&H00000000,&H90000000,1,0,0,0,100,100,0,0,1,{q * 0.06:.1f},{q * 0.04:.1f},{al},{round(l * w)},{round(r * w)},{v},1\n\n[Events]") + f"Dialogue: 0,0:00:00.00,0:00:09.00,big,,0,0,0,,{title}{more}\n", "utf-8")
    a, z = {"middle": (0.25, 0.75), "top": (0, 0.5), "low": (0.45, 1)}[place]
    shade = f"geq=lum='lum(X,Y)*(1-0.45*clip(min((Y/H-{a})/0.15,({z}-Y/H)/0.15+{1 if z == 1 else 0}+{0}),0,1))':cb='cb(X,Y)':cr='cr(X,Y)'" if place != "top" else "geq=lum='lum(X,Y)*(1-0.45*clip((0.5-Y/H)/0.2,0,1))':cb='cb(X,Y)':cr='cr(X,Y)'"
    o, tiny = Path(f"{out}.png"), Path(f"{out}-small.png")
    try:
        media.ff("-i", pic, "-vf", f"{cutting.shaped({}, 'c', w, h)},format=yuv444p,{shade},{burn(s)}", "-frames:v", 1, "-update", 1, o)
    finally:
        s.unlink(missing_ok=True)
    media.ff("-i", o, "-vf", "scale=200:-2:flags=area", "-frames:v", 1, "-update", 1, tiny)
    return o, tiny


def burn(f):
    """The filter for this caption file. Complex shaping: the plain one breaks joined Hindi letters."""
    n = str(Path(f).resolve()).replace("\\", "/").replace(":", "\\:").replace("'", r"\'")
    return f"ass='{n}':shaping=complex"


def main(a):
    import media
    val = lambda k: a[a.index(k) + 1] if k in a[:-1] else None
    if len(a) >= 3 and a[0] == "times" and Path(a[1]).is_file():
        print(*(f"{s:7.2f} {e:7.2f} {w}" for s, e, w in times(a[1], a[2], val("--language"))), sep="\n")
    elif len(a) >= 4 and a[0] == "try" and re.fullmatch(r"\d+x\d+", a[1]):
        w, h = (int(x) for x in a[1].split("x"))
        out = Path(val("--out") or media.WORK / "boards" / f"words-{a[2]}-{a[1]}.png")
        out.parent.mkdir(parents=True, exist_ok=True)
        s = out.with_suffix(".ass")
        s.write_text(sheet(w, h, [(0, 2, a[3], None)], captions=a[2]) if a[2] in STYLES else sheet(w, h, [], [{"kind": a[2], "text": a[3], "at": 0, "to": 2, "how": "none"}]), "utf-8")
        l, r, t, b = safe(w, h)
        media.ff("-f", "lavfi", "-i", f"color=#5a6b7c:s={w}x{h}:d=2:r=24", "-vf", f"drawbox=x=iw*{l}:y=ih*{t}:w=iw*{1 - l - r}:h=ih*{1 - t - b}:c=white@0.3:t=2,{burn(s)}", "-ss", 0.8, "-frames:v", 1, "-update", 1, out)
        s.unlink()
        print(out)
    elif len(a) >= 3 and a[0] == "cover" and Path(a[1]).is_file() and re.fullmatch(r"\d+x\d+", val("--size") or "1280x720") and (val("--place") or "low") in ("middle", "top", "low"):
        out = val("--out") or str(media.WORK / "boards" / f"cover-{Path(a[1]).stem}")
        out = out[:-4] if out.lower().endswith(".png") else out
        if Path(out + ".png").resolve() == Path(a[1]).resolve():
            raise No("--out would overwrite the picture")
        Path(out).parent.mkdir(parents=True, exist_ok=True)
        print(*cover(a[1], a[2], out, [int(x) for x in (val("--size") or "1280x720").split("x")], val("--small"), val("--place") or "low", val("--color") or "#ffffff", val("--font")), "look: can the title be read in the small one, and does it leave every face free?", sep="\n")
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    import engine
    try:
        sys.exit(main(sys.argv[1:]))
    except engine.Busy as e:
        print("BUSY:", e)
        sys.exit(3)
    except (No, engine.EngineError) as e:
        import learn
        learn.refused(e)
        sys.exit(1)
