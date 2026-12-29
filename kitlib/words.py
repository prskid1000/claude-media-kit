"""words: every letter that stands on a moving picture: captions, captions word by word, sung lines, titles, names, credits. Set by the kit, never drawn by a model, so they are always spelled right.
Usage: python -X utf8 words.py times <recording> "<its words>" [--language hi]     when each word is spoken: <recording>.words.json, used again by itself
       python -X utf8 words.py try <WxH> <style> "<words>" [--out F.png]           one picture that shows a style, no GPU
       python -X utf8 words.py cover <picture> "<title>" [--small "<line below>"] [--size 1280x720] [--place middle|top|low] [--color #ffffff] [--font F] [--out F.png]     cover or thumbnail; beside it a small view, as a phone shows it
       python -X utf8 words.py lyrics <project> <song> "<its words>"|@file [--pictures a.png,b.png] [--size 1344x768] [--title "<name>"]     lyric video: writes lyrics.json, the pictures change where a line begins; then film.py cut <project> lyrics
Styles for captions: plain (whole sentence), pop (a few words, the spoken one coloured), one (one big word at a time), sing (the line fills with colour as it is sung)
film.py cut uses this for "captions" and "titles" in edit.json: python -X utf8 cutting.py.
Files: writes <recording>.words.json, pictures and .srt under the given name.
Exit codes: 0 ok, 1 refused, 2 usage.
Sections: L23-77 basics · L78-251 times · L252-367 set · L368-414 cover · L415-461 command line"""
import difflib, json, os, re, sys, tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib import No   # noqa: E402

STYLES = ("plain", "pop", "one", "sing")
KINDS = ("title", "top", "lower", "credits")
FONTS = {"hi": "Nirmala UI", "ja": "Yu Gothic UI", "ko": "Malgun Gothic"}   # what Windows brings; every Indian script is in Nirmala UI
SAFE = {"tall": (0.111, 0.178, 0.15, 0.35), "wide": (0.05, 0.05, 0.05, 0.08)}   # left, right, top, bottom: beyond it lie the app's buttons, x 120-888 and y 288-1248 of 1080x1920


# ---- basics: colours, clock, lengths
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


CJK = re.compile(r"[\u3040-\u30ff\u3400-\u9fff]")


def clean(t):
    return re.sub(r"[{}\\\u200b]", "", str(t)).strip().replace("\n", r"\N")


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


LINE = 42   # letters in one line under a film; two lines at most


def two(text, wide=LINE):
    """The text as one or two lines, or None when it needs more."""
    if len(text) <= wide:
        return text
    cut = [(abs(2 * m.start() - len(text)) - (12 if text[m.start() - 1] in ",;:.!?\u2014\u0964" else 0), m.start()) for m in re.finditer(" ", text) if m.start() <= wide and len(text) - m.start() - 1 <= wide]
    if cut:
        k = min(cut)[1]
        return text[:k] + "\n" + text[k + 1:]
    return None if " " in text or len(text) > 2 * wide else text[:wide] + "\n" + text[wide:]


# ---- times: words on a recording
def signs(ws, wide=16):
    """The same for Japanese and Chinese: no spaces, a sign as wide as two Latin letters. A Latin word stays whole, and no line begins with a full stop or a closing bracket."""
    size, out, part = lambda ts: sum(1 if ord(c) > 0x2e7f else 0.5 for t in ts for c in t[2]), [], []

    def lines(ts):
        if size(ts) <= wide:
            return "".join(t[2] for t in ts).strip()
        cut = [(abs(2 * size(ts[:k]) - size(ts)) - (6 if ts[k - 1][2][-1] in "\u3001\u3002\uff01\uff1f" else 0), k) for k in range(1, len(ts)) if size(ts[:k]) <= wide and size(ts[k:]) <= wide]
        return "\n".join("".join(t[2] for t in x).strip() for x in (ts[:min(cut)[1]], ts[min(cut)[1]:])) if cut else None

    def lay(ts):
        if (t := lines(ts)) or len(ts) == 1:
            out.append((ts[0][0], ts[-1][1], t or ts[0][2]))
            return
        k = min(range(1, len(ts)), key=lambda k: abs(2 * size(ts[:k]) - size(ts)) / size(ts) + (0 if ts[k - 1][2][-1] in "\u3002\uff01\uff1f" else 0.35 if ts[k - 1][2][-1] == "\u3001" else 0.8))
        lay(ts[:k])
        lay(ts[k:])
    for a, b, w in ws:
        bare = w.replace("\u200b", "").strip()
        ts = re.findall(r"[\u300c\u300e\uff08(]*(?:[A-Za-z0-9\u00c0-\u024f'&.-]+|.)[\u3001\u3002\uff01\uff1f\u300d\u300f\uff09\u2026\u30fc\u3063\u3083\u3085\u3087\u30c3\u30e3\u30e5\u30e7,.!?)]*", bare)
        if ts and part and not (CJK.search(part[-1][2][-1]) or ord(part[-1][2][-1]) > 0x2e7f) and not ord(ts[0][0]) > 0x2e7f:
            ts[0] = " " + ts[0]
        n = 0
        for t in ts:
            part.append([a + (b - a) * n / len(bare), a + (b - a) * min(n + len(t.strip()), len(bare)) / len(bare), t])
            n += len(t.strip())
        if "\u200b" in w and part:
            lay(part)
            part = []
    if part:
        lay(part)
    return out


def need(t):
    """Seconds an eye needs to read this: 17 letters, or 7 Japanese or Chinese signs a second."""
    n = len(CJK.findall(t))
    return n / 7 + (len(t) - n) / 17


def phrases(ws, wide=LINE):
    """[(from, to, text in one or two lines)] out of [[from, to, word]]: parted where the sense parts, not where the room ends. U+200B after a word ends a line of a song."""
    if sum(len(CJK.findall(w[2])) for w in ws) > 0.3 * sum(len(w[2]) for w in ws):
        return signs(ws)
    ws = [[a + (b - a) * k / len(w), a + (b - a) * min(k + wide, len(w)) / len(w), w[k:k + wide]] for a, b, w in ws for k in range(0, len(w), wide)]   # nothing is longer than a line
    out, part = [], []

    def lay(p):
        text = " ".join(w[2] for w in p)
        if (t := two(text, wide)) or len(p) == 1:
            out.append((p[0][0], p[-1][1], t or text))
            return
        n, at, best = len(text), 0, None
        for k in range(1, len(p)):
            at += len(p[k - 1][2]) + 1
            end = p[k - 1][2].rstrip("\"')\u201d\u2019")[-1:]
            cost = abs(2 * at - n) / n + (0 if end in ".!?\u0964\u3002" else 0.35 if end in ",;:\u2014\u3001" else 0.8)
            if best is None or cost < best[0]:
                best = cost, k
        lay(p[:best[1]])
        lay(p[best[1]:])
    for a, b, w in ws:
        bare = w.replace("\u200b", "").strip()
        if bare:
            part.append([a, b, bare])
        if "\u200b" in w and part:
            lay(part)
            part = []
    if part:
        lay(part)
    return out


SLOW = 0.9   # seconds a word may take when nobody heard it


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
        if hi - lo > (j - i) * SLOW:   # not over a whole intro: close to the neighbour that was heard
            lo, hi = (hi - (j - i) * SLOW, hi) if j < len(ws) and not i else (lo, lo + (j - i) * SLOW)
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
    sec = media.probe(f)["seconds"]
    h = media.hear(f, language or media.language(text), sec > 25)
    w = align(text, h["words"], 0.0, sec)
    share = known(text, h["words"])
    if share < 0.6:   # shown, because evenly spread words look like real times
        print(f"NOTE {f.name}: only {share:.0%} of its words were heard, the others stand at guessed times: look at the captions, or put the times right in {c.name}")
    c.write_text(json.dumps({**k, "words": w, "heard": round(share, 2)}, ensure_ascii=False), "utf-8")
    return w


def known(text, heard):
    """The share of the words that the listener heard, near enough: another spelling counts."""
    import look
    x, y = " ".join(look.words(text)), " ".join(look.words(" ".join(w[2] for w in heard)))
    return sum(m.size for m in difflib.SequenceMatcher(None, x, y, autojunk=False).get_matching_blocks() if m.size > 1) / max(len(x), 1)


def lyrics(p, song, text, pics=(), size="1344x768", title=None):
    """A whole song with its words filling as they are sung, over slowly moving pictures or a dark card."""
    import media
    from lib import PROJECTS, save
    h = PROJECTS / p
    if not (h / "project.json").is_file():
        raise No(f"no project {p}")
    if (h / "lyrics.json").exists():
        raise No("lyrics.json exists: change it by hand, or give it another name first")
    rows = [clean(r) for r in re.sub(r"\[[^\]]*\]", "\n", text).splitlines()]   # [Verse], [Chorus] are for the model
    rows = [r for r in rows if r]
    inside = lambda f: Path(f).resolve().relative_to(h.resolve()).as_posix() if Path(f).resolve().is_relative_to(h.resolve()) else Path(f).resolve().as_posix()
    if gone := [f for f in (song, *pics) if not Path(f).is_file()]:
        raise No(f"no file {gone[0]}")
    if not rows:
        raise No("the song has no words")
    sec = int(media.probe(song)["seconds"] * 24) / 24
    sung = " ".join(r + "\u200b" for r in rows)   # a mark nobody sees: here a line ends
    ws, starts, n = times(song, sung), [], 0
    for r in rows:   # when each line begins
        if n < len(ws):
            starts.append(ws[n][0])
        n += len(r.split())
    turns = [6.0 * i for i in range(1, 99) if 6.0 * i < (starts[0] if starts else 0) - 3] + [t - 0.25 for t in starts]   # nobody sings in the intro: the pictures may change there too
    cuts, k = [0.0], max(1, len(pics))
    for i in range(1, k):   # near even parts, but only where a line begins, a little before it
        near = [t for t in turns if cuts[-1] + 2 < t < sec - 2 * (k - i)]
        if not near:
            break
        cuts.append(round(min(near, key=lambda t: abs(t - (cuts[-1] + (sec - cuts[-1]) / (k - i + 1)))) * 24) / 24)
    if len(cuts) < k:
        print(f"{k - len(cuts)} pictures more than the song has room for: left out")
    ends, moves = [*cuts[1:], sec], ("push", "left", "pull", "right")
    clips = [{"file": inside(f), "seconds": round(b - a, 4), "center": 0.5, "move": moves[i % 4], "look": {"light": -0.12}, **({"into": "dissolve"} if b < sec else {})} for i, (f, a, b) in enumerate(zip(pics, cuts, ends))] or [{"card": "#14121c", "seconds": round(sec, 4)}]
    e = {"size": size, "clips": clips, "sounds": [{"file": inside(song), "at": 0, "text": sung}], "titles": [{"kind": "title", "text": title, "at": 0.3, "to": round(min(starts[0] - 0.3, 6), 2)}] if title and starts and starts[0] > 1.8 else [], "captions": "sing", "open": 0.5, "close": 1.0}
    save(h / "lyrics.json", e)
    return h / "lyrics.json", sec, "" if e["titles"] or not title else "no title: the singing starts too early"


# ---- set: captions, titles, credits
def groups(ws, most, letters):
    """A few words that are read at one glance; a new group after a pause or a full stop."""
    if sum(len(CJK.findall(w[2])) for w in ws) > 0.3 * sum(len(w[2]) for w in ws) and not any("\u200b" in w[2] for w in ws):   # no spaces: parted as subtitles are, into short pieces
        return [[[a, b, t.replace("\n", "")]] for a, b, t in signs(ws, 3 if most == 1 else 5)]
    out, sung = [], any("\u200b" in w[2] for w in ws)   # a song's own lines stay whole, over a held breath too
    for w in ws:
        g = out[-1] if out else None
        if not g or len(g) >= most and not sung or sum(len(x[2]) + 1 for x in g) + len(w[2]) > letters or w[0] - g[-1][1] > 0.5 and not sung or re.search(r"[.!?\u0964…\u200b]$", g[-1][2]):   # \u200b: the end of a sung line
            out.append([w])
        else:
            g.append(w)
    for a, b in zip(out, out[1:]):   # one word left alone on the screen reads badly
        if most > 1 and len(b) == 1 and len(a) > 2 and b[0][0] - a[-1][1] <= 0.5 and not re.search(r"[.!?\u0964…\u200b]$", a[-1][2]):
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
        for k, (a, e, text, ws) in enumerate(said):
            if captions == "plain":
                nxt = next((x[0] for x in said[k + 1:] if x[0] > a), 1e9)
                say(a, max(e, min(a + 1.0, nxt)), "cap", clean(text))
                continue
            gs = groups(ws or spread(text, a, e), 1 if captions == "one" else 4 if captions == "pop" else 99, 99 if captions == "one" else 18 if tall else 28 if captions == "pop" else 42)
            for i, g in enumerate(gs):
                end = min(g[-1][1] + 0.25, gs[i + 1][0][0]) if i + 1 < len(gs) else max(g[-1][1] + 0.25, min(e, g[-1][1] + 1.0) if captions == "sing" else e)   # a song goes on after its last word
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


# ---- cover: posters and burning in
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


# ---- command line: verbs
def main(a):
    import media
    val = lambda k: a[a.index(k) + 1] if k in a[:-1] else None
    if len(a) >= 3 and a[0] == "times" and Path(a[1]).is_file():
        print(*(f"{s:7.2f} {e:7.2f} {w}" for s, e, w in times(a[1], a[2], val("--language"))), sep="\n")
    elif len(a) >= 4 and a[0] == "lyrics" and re.fullmatch(r"\d*[02468]x\d*[02468]", val("--size") or "1344x768"):
        if a[3].startswith("@") and not Path(a[3][1:]).is_file():
            raise No(f"no text file {a[3][1:]}")
        t = Path(a[3][1:]).read_text("utf-8") if a[3].startswith("@") else a[3]
        f, sec, note = lyrics(a[1], a[2], t, [x for x in (val("--pictures") or "").split(",") if x], val("--size") or "1344x768", val("--title"))
        print(f"{f}: {sec:.0f} s", *([note] if note else []), f"film.py cut {a[1]} lyrics; then watch whether the colour runs with the voice", sep="\n")
    elif len(a) >= 4 and a[0] == "try" and re.fullmatch(r"\d+x\d+", a[1]):
        w, h = (int(x) for x in a[1].split("x"))
        out = Path(val("--out") or media.bench("boards") / f"words-{a[2]}-{a[1]}.png")
        out.parent.mkdir(parents=True, exist_ok=True)
        s = out.with_suffix(".ass")
        s.write_text(sheet(w, h, [(0, 2, a[3], None)], captions=a[2]) if a[2] in STYLES else sheet(w, h, [], [{"kind": a[2], "text": a[3], "at": 0, "to": 2, "how": "none"}]), "utf-8")
        l, r, t, b = safe(w, h)
        media.ff("-f", "lavfi", "-i", f"color=#5a6b7c:s={w}x{h}:d=2:r=24", "-vf", f"drawbox=x=iw*{l}:y=ih*{t}:w=iw*{1 - l - r}:h=ih*{1 - t - b}:c=white@0.3:t=2,{burn(s)}", "-ss", 0.8, "-frames:v", 1, "-update", 1, out)
        s.unlink()
        print(out)
    elif len(a) >= 3 and a[0] == "cover" and Path(a[1]).is_file() and re.fullmatch(r"\d+x\d+", val("--size") or "1280x720") and (val("--place") or "low") in ("middle", "top", "low"):
        out = val("--out") or str(media.bench("boards", a[1]) / f"cover-{Path(a[1]).stem}")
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
        import owner
        sys.exit(main(owner.enter("words.py", sys.argv[1:])))
    except engine.Busy as e:
        print("BUSY:", e)
        sys.exit(3)
    except (No, engine.EngineError) as e:
        import learn
        learn.refused(e)
        sys.exit(1)
