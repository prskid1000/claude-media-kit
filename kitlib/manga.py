"""manga: from page files to finished manga, comic or webtoon pages. The picture model draws panels without words; borders, bubbles and words are set by code, so text can change without a new picture.
Usage: python -X utf8 manga.py lint <project>                    faults in the page files before any GPU time
       python -X utf8 manga.py draw <project> <page> [<panel>] [--rest] [--seed N] [--extra] [--why "<wrong -> different now>"]    puts panels into the queue: panels/<page>-<panel>-vN.png
       python -X utf8 manga.py pick <project> <page> <panel> <n> "<yes; no what; ...>" --by <who looked>    one answer per question (panel "questions", else the four usual ones); all yes = this drawing goes into the page
       python -X utf8 manga.py page <project> [<page>]           pages/<page>.json -> out/<page>.png and .html, with the lettering faults. Panels without art are drawn as boxes: that is the name (storyboard)
       python -X utf8 manga.py book <project>                    all pages -> out/<project>.pdf and .cbz
       python -X utf8 manga.py slices <project>                  a scroll in pictures 800 wide for upload by the owner, cut between panels, never through a bubble: out/scroll/
       python -X utf8 manga.py reel <project>                    every panel with its words as a moving vertical reel: writes reel.json, then film.py cut <project> reel
book.json: {"title","direction":"ltr"|"rtl","format":"page"|"scroll","language":"hi","width":1600,"height":2263,"colour":false,"style":"...","font":"Nirmala UI","fonts":{"shout":"Impact"},
   "scale": 2 for print (twice the pixels, same page), "inches": 7.17 (page width in the pdf), "paper":"#ffffff", "tone": {"dot":7,"angle":45,"steps":5} greys become printed dots,"drawn":{"character/x":["refs/x.png"]},"describe":{"character/x":"the look without colour words"}}
   drawn: ink versions of the assets, made once with image edit. Without them photo references leave photo backgrounds in the panels. describe: colour words in an asset's text make a black and white panel coloured.
   A place in "assets" pulls every panel into its wide view: give it to wide shots only, and put the background of a close-up into "picture".
pages/001.json: {"rows":[{"h":3,"panels":[{"id":"p1","w":2,"assets":["character/x"],"clothes":{},"picture":"what is seen, {x} for a person","shot":"close-up","art":null,"focus":[0.5,0.5],
   "heads":{"character/x":[0.4,0.1,0.6,0.35]},
   "words":[{"who":"character/x","text":"...","kind":"speech"|"shout"|"whisper"|"thought"|"narration"|"sfx","at":[0.3,0.2],"size":34,"turn":0}]}]}]}
   assets are pinned in the project; clothes: {"x": "..."} by short name; describe: {"character/x": "other text"}, pictures: {"character/x": ["face"]} as in film.py. Say what is there: lint refuses no, not, without.
   row: "slant": 0.2 the walls between its panels lean; "tilt": 0.05 its lower edge leans; "bleed": true to the edge of the paper. scroll: "tall": 1.2 height as a share of the width, "gap": 0.25 white after it (long = time passes); no "h".
   page: "insets":[{panel, "box":[x,y,w,h] in shares of the page}] lies on top. panel: "border": false; "front": the art's cut-out (media.py image cutout), its figure stands out over the frame.
   panel "effects":[{"kind":"focus","at":[0.5,0.4],"clear":0.42,"amount":0.5},{"kind":"speed","angle":20,"clear":0.5},{"kind":"dark"|"light","from":"top"},{"kind":"sweat"|"anger"|"spark"|"heart"|"shock"|"gloom"|"sigh","at":[0.6,0.2],"size":0.12}], "white": true for white lines
   words also: "join": true = one shape with the bubble before it (same speaker); "off": true = speaks outside the picture, no tail; "behind": true = a sound word behind the figure of "front"; "white", "dark"; kind "title" for a cover; {漢字/かんじ} sets the small reading above.
   h and w are shares. heads: left, top, right, bottom as shares of the art file, measured after drawing. at: middle of the bubble as a share of the panel; leave it out and a free place is searched. art: null takes the newest.
Exit codes: 0 ok, 1 refused or a fault, 2 usage."""
import json, re, shutil, subprocess, sys, tempfile, zipfile
from html import unescape
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import film, render   # noqa: E402
from lib import No, load, save, version   # noqa: E402

KINDS = ("speech", "shout", "whisper", "thought", "narration", "sfx", "title")
EFFECTS = ("focus", "speed", "dark", "light", "sweat", "anger", "spark", "heart", "shock", "gloom", "sigh")
PANEL = {"id", "w", "assets", "clothes", "describe", "pictures", "picture", "shot", "art", "focus", "heads", "words", "questions", "seen", "seen_by", "effects", "border", "front", "box", "faces", "note"}
WORDS = {"who", "text", "kind", "at", "size", "turn", "join", "off", "behind", "white", "dark"}
TALLEST = 16000   # pixels: more the browser cannot draw in one picture
MARGIN, ROW_GAP, GAP, SMALLEST = 60, 34, 18, 26   # at 1600 wide; below 26 it is unreadable on a phone
BROWSERS = ("C:/Program Files/Google/Chrome/Application/chrome.exe", "C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe")
def book(p):
    f = film.home(p) / "book.json"
    if not f.exists():
        raise No("no book.json")
    b = {"direction": "ltr", "width": 1600, "height": 2263, "colour": False, "style": "", "font": "Nirmala UI", "title": p, "format": "page", "scale": 1, "paper": "#ffffff", **load(f)}
    if bad := [k for k in ("width", "height", "scale", "inches") if k in b and (not isinstance(b[k], (int, float)) or isinstance(b[k], bool) or b[k] <= 0)]:
        raise No(f"book.json: {bad[0]} is a number above 0")
    return b


def pages(p):
    return sorted((film.home(p) / "pages").glob("*.json"))


def page(p, n):
    f = film.home(p) / "pages" / f"{n}.json"
    if not f.exists():
        raise No(f"no page {n}")
    return load(f)


def tall(b, d):
    """The height of a page: fixed, or for a scroll what its rows need."""
    if b["format"] != "scroll":
        return b["height"]
    return round(sum(b["width"] * (r.get("tall", 1.0) + r.get("gap", 0.25)) for r in d["rows"])) + 2 * MARGIN


def cross(v, h):
    """Where a leaning wall x = a + k (y - m) meets a leaning floor y = c + t (x - n)."""
    (a, k, m), (c, t, n) = v, h
    y = (c + t * (a - k * m - n)) / (1 - t * k)
    return [round(a + k * (y - m), 1), round(y, 1)]


def shapes(b, d):
    """[(panel, box, four corners)] in reading order, insets last. The box holds all of a leaning panel."""
    out, rows, W, H, scroll = [], d["rows"], b["width"], tall(b, d), b["format"] == "scroll"
    free, y = H - 2 * MARGIN - ROW_GAP * (len(rows) - 1), MARGIN
    lean = 0.0
    if not rows or any(not r.get("panels") or not all(isinstance(z.get(k, 1), (int, float)) and z.get(k, 1) > 0 for k, zs in (("h", [r]), ("w", r["panels"])) for z in zs) for r in rows):
        raise No("every row needs panels, and h and w above 0")
    for i, r in enumerate(rows):
        h, ps = W * r.get("tall", 1.0) if scroll else free * r.get("h", 1) / sum(q.get("h", 1) for q in rows), r["panels"]
        bleed, t = bool(r.get("bleed")), r.get("tilt", 0.0) if i < len(rows) - 1 or scroll else 0.0
        side = 0 if bleed else MARGIN
        top = 0 if bleed and i == 0 and not scroll else y
        low = H if bleed and i == len(rows) - 1 and not scroll else y + h
        wide, x = W - 2 * side - GAP * (len(ps) - 1), side
        up, down = (top, 0.0 if scroll else lean, W / 2), (low, t, W / 2)
        for k, q in enumerate(ps):
            w = wide * q.get("w", 1) / sum(z.get("w", 1) for z in ps)
            a = W - x - w if b["direction"] == "rtl" else x
            wall = lambda x0, edge: (x0, 0.0 if edge else -r.get("slant", 0.0), (top + low) / 2)
            first, last = (k == len(ps) - 1, k == 0) if b["direction"] == "rtl" else (k == 0, k == len(ps) - 1)
            le, ri = wall(a, first), wall(a + w, last)
            poly = [cross(le, up), cross(ri, up), cross(ri, down), cross(le, down)]
            xs, ys = [c[0] for c in poly], [c[1] for c in poly]
            out.append((q, [round(min(xs)), round(min(ys)), round(max(xs) - min(xs)), round(max(ys) - min(ys))], poly))
            x += w + GAP
        y += h + (W * r.get("gap", 0.25) if scroll else ROW_GAP)
        lean = t
    for q in d.get("insets", []):
        x, y, w, h = (round(v * k) for v, k in zip(q["box"], (W, H, W, H)))
        out.append((q, [x, y, w, h], [[x, y], [x + w, y], [x + w, y + h], [x, y + h]]))
    return out


def boxes(b, d):
    """[(panel, [x, y, w, h])] in reading order."""
    return [(q, x) for q, x, _ in shapes(b, d)]


def panels(d):
    return [q for r in d["rows"] for q in r["panels"]] + d.get("insets", [])


def arts(p, n, q):
    return sorted((film.home(p) / "panels").glob(f"{n}-{q}-v*.png"), key=lambda f: int(re.search(r"-v(\d+)", f.name)[1]))


def art(p, n, q):
    if q.get("art"):
        f = film.home(p) / q["art"]
        if not f.is_file():
            raise No(f"{n} {q['id']}: no art {q['art']}")
        return f
    return next(reversed(arts(p, n, q["id"])), None)


def refs(p, n, q):
    """A panel's "words" are its bubbles; a shot's "words" are other texts for an asset, here called "describe"."""
    out, drawn = film.pictures(p, {**q, "id": f"{n} {q.get('id')}", "words": {**(book(p).get("describe") or {}), **(q.get("describe") or {})}}), book(p).get("drawn") or {}
    if gone := [f for a, _, _ in out for f in drawn.get(a, []) if not (film.home(p) / f).is_file()]:
        raise No(f"{n} {q.get('id')}: no drawn picture {', '.join(gone)}")
    return [(a, t, [film.home(p) / f for f in drawn[a]] if drawn.get(a) else fs) for a, t, fs in out]


def lint(p):
    out, b, fs = [], book(p), pages(p)
    if b["direction"] not in ("ltr", "rtl") or b["format"] not in ("page", "scroll"):
        return ["book.json: direction is ltr or rtl, format page or scroll"]
    if not 1 <= b["scale"] <= 4 or not re.fullmatch(r"#[0-9a-fA-F]{6}", b["paper"]):
        return ["book.json: scale 1 to 4, paper like #ffffff"]
    if (t := b.get("tone")) and (b["colour"] or not isinstance(t, dict) or not 3 <= t.get("dot", 7) <= 30 or not 2 <= t.get("steps", 5) <= 12):
        out.append("book.json: tone is for black and white, dot 3 to 30, steps 2 to 12")
    if not fs:
        return out + ["no pages/*.json"]
    for f in fs:
        n, d = f.stem, load(f)
        if bad := [f"{n}: row {k + 1} {v} {r[v]}: {a} to {z}" for k, r in enumerate(d.get("rows") or []) for v, a, z in (("slant", -0.6, 0.6), ("tilt", -0.15, 0.15), ("tall", 0.2, 6), ("gap", 0, 6)) if v in r and not a <= r[v] <= z] + \
                [f"{n} {q.get('id')}: box is [x, y, w, h] in shares of the page" for q in d.get("insets", []) if len(q.get("box") or []) != 4 or min(q["box"]) < 0 or q["box"][0] + q["box"][2] > 1 or q["box"][1] + q["box"][3] > 1]:
            out += bad
            continue
        try:
            sh = shapes(b, d)
        except No as x:
            out.append(f"{n}: {x}")
            continue
        bx = [(q, x) for q, x, _ in sh]
        for q, _, c in sh:   # leaning walls must not meet inside the page
            if min(c[1][0] - c[0][0], c[2][0] - c[3][0], c[3][1] - c[0][1], c[2][1] - c[1][1]) < 40 or min(z[0] for z in c) < -1 or max(z[0] for z in c) > b["width"] + 1:
                out.append(f"{n} {q.get('id')}: the leaning borders cut this panel to nothing or push it off the page: less slant or tilt, or a wider panel")
        if bx and tall(b, d) * b["scale"] > TALLEST:
            out.append(f"{n}: {tall(b, d) * b['scale']} pixels high, more than {TALLEST}: split it into two files, they follow each other without a gap")
        ids, words = [q.get("id") for q, _ in bx], [w for q, _ in bx for w in q.get("words", [])]
        most = 7 if b["format"] == "page" else 24
        if not 1 <= len(bx) <= most:
            out.append(f"{n}: {len(bx)} panels, wanted 1 to {most}")
        if len(set(ids)) < len(ids) or None in ids:
            out.append(f"{n}: every panel needs its own id")
        if len(words) > 8 and b["format"] == "page":
            out.append(f"{n}: {len(words)} texts, more than 8 is hard to read")
        for q, (_, _, w, h) in bx:
            i = f"{n} {q.get('id')}"
            out += [f"{i}: unknown word {k}" for k in sorted(set(q) - PANEL)] + [f"{i}: unknown word {k} in words" for t in q.get("words", []) for k in sorted(set(t) - WORDS)]
            out += [f"{i}: effect {e.get('kind')}: {', '.join(EFFECTS)}" for e in q.get("effects", []) if e.get("kind") not in EFFECTS]
            out += [f"{i}: effect {e['kind']}: from is top, bottom, left or right" for e in q.get("effects", []) if e.get("from", "top") not in ("top", "bottom", "left", "right")]
            if q.get("front") and not (film.home(p) / q["front"]).is_file():
                out.append(f"{i}: no cut-out {q['front']}: media.py image cutout <the art>")
            for a, t in zip([{}, *q.get("words", [])], q.get("words", [])):
                if t.get("join") and (not a.get("who") or a.get("who") != t.get("who") or {a.get("kind", "speech"), t.get("kind", "speech")} & {"sfx", "title", "narration"}):
                    out.append(f"{i}: 'join' needs a bubble of the same speaker before it")
                if t.get("behind") and not q.get("front"):
                    out.append(f"{i}: 'behind' needs \"front\", the cut-out figure")
            if not q.get("picture"):
                out.append(f"{i}: no picture text")
            elif m := film.WORD.search(q["picture"]):
                out.append(f"{i}: '{m[0]}' in picture: the model draws what it reads, say what is there")
            if not 1 / 3 <= w / h <= 3:
                out.append(f"{i}: shape {w}x{h} is too long for one drawing")
            if sum(a.startswith("character/") for a in q.get("assets", [])) > 3:
                out.append(f"{i}: more than 3 people, the model mixes them up")
            for t in q.get("words", []):
                if t.get("kind") not in ("sfx", "title") and not film.script_has(p, plain(t.get("text", ""))):
                    out.append(f"{i}: '{t.get('text', '')}' is not in script.md word for word: change the one that is wrong")
                if t.get("kind", "speech") not in KINDS:
                    out.append(f"{i}: kind {t['kind']} is not one of {', '.join(KINDS)}")
                if len(t.get("text", "").split()) > 25 or not t.get("text"):
                    out.append(f"{i}: a bubble needs 1 to 25 words")
                if t.get("size", 34) < SMALLEST:
                    out.append(f"{i}: size {t['size']} is unreadable on a phone, {SMALLEST} is the smallest")
                if t.get("kind", "speech") not in ("sfx", "narration", "title") and not t.get("who"):
                    out.append(f"{i}: who says '{t.get('text', '')[:20]}'?")
        try:
            for q, _ in bx:
                for a, text, _ in refs(p, n, q):
                    if not b["colour"] and (m := COLOUR.search(text)):
                        out.append(f"{n} {q['id']}: '{m[0]}' in the words of {a} makes a black and white panel coloured: give \"describe\" without colours")
                    if not (b.get("drawn") or {}).get(a):
                        out.append(f"{n} {q['id']}: {a} has only its library pictures, their look gets into the panel: make an ink version (image edit) and name it in book.json \"drawn\"")
                    if a.startswith("character/") and film.bare(f"{q.get('shot') or ''} {q.get('picture') or ''}", f"{text} {(q.get('clothes') or {}).get(a.split('/')[1], '')}"):
                        out.append(f"{n} {q['id']}: {a} is seen below the waist, but no words say what is worn there: add it to \"clothes\"")
                    if a.startswith("place/") and re.search(r"close|detail|insert", q.get("shot") or "", re.I):
                        out.append(f"{n} {q['id']}: {a} pulls a close shot into its wide view: leave it out, put the background into \"picture\"")
                if not b["colour"] and (m := COLOUR.search(" ".join([q.get("picture") or "", *(q.get("clothes") or {}).values()]))):
                    out.append(f"{n} {q['id']}: '{m[0]}' in picture or clothes makes a black and white panel coloured")
        except No as e:
            out.append(str(e))
    return out


def plain(t):
    """Without the small readings above the letters."""
    return re.sub(r"\{([^{}/]+)/[^{}]+\}", r"\1", t)


COLOUR = re.compile(r"\b(red|green|blue|yellow|orange|purple|pink|brown|golden|teal|turquoise|maroon|navy|plum|saffron|beige)\b", re.I)


def prompt(p, n, q):
    b, defs, files, names, k = book(p), [], [], {}, 0
    for a, text, fs in refs(p, n, q):
        tags = []
        for f in fs:
            k += 1
            files.append(f)
            tags.append(f"<Picture {k}>")
        nick = a.split("/")[1]
        names[nick] = names[a] = f"the {a.split('/')[0]} from {' and '.join(tags)}"
        wear = (q.get("clothes") or {}).get(nick)
        defs.append(f"{' and '.join(tags)}: {text.rstrip('.')}." + (f" Wears {wear}." if wear else ""))
    look = b["style"] or ("Full-colour comic drawing, clean ink outlines, flat cel colours with one shadow tone." if b["colour"] else "Black and white manga drawing, crisp black ink lines, solid blacks, flat grey tones, white paper.")
    seen = re.sub(r"\{([^}]+)\}", lambda m: names.get(m[1], m[1]), q["picture"]).rstrip(".")
    return f"{look.rstrip('. ')}. One single full-frame drawing, {q.get('shot') or 'medium shot'}. {seen}. {'Redraw the people, things and place of the reference pictures in this drawn style, with the same faces, hair and clothes. ' if files else ''}The upper part of the background is calm and simple. All surfaces are plain and unmarked.\n" + "\n".join(defs), files


ASKED = ["Are these the right people or things, with the face, hair and clothes of their pictures?", "Does it show what the panel's picture text says, hands included?",
         "Is it one drawing in the book's style, without photo parts, foreign colours, letters or inner frames?", "Is there calm room for the bubbles?"]


def pick(p, n, i, v, seen, by=""):
    d = page(p, n)
    q = next((q for q in panels(d) if q["id"] == i), None)
    f = film.home(p) / "panels" / f"{n}-{i}-v{int(v)}.png"
    if not q or not f.is_file():
        raise No(f"no drawing {f.name}")
    def drop():
        if q.get("art") == f"panels/{f.name}":
            for k in ("seen", "seen_by"):
                q.pop(k, None)
            q["art"] = None
            save(film.home(p) / "pages" / f"{n}.json", d)
    film.judge(p, f"{n}-{i}", f, q.get("questions") or ASKED, seen, by, when=False, drop=drop)
    q.update(art=f"panels/{f.name}", seen=seen, seen_by=by)
    save(film.home(p) / "pages" / f"{n}.json", d)
    film.tune.judged(f, True)
    return f


def draw(p, n, only=None, seed=None, extra=False, rest=False, why=""):
    if bad := [x for x in lint(p) if x.startswith(f"{n}")]:
        raise No("; ".join(bad))
    d, out = film.home(p) / "panels", []
    d.mkdir(exist_ok=True)
    todo = [(q, bx) for q, bx in boxes(book(p), page(p, n)) if only in (None, q["id"])]
    if not todo:
        raise No(f"page {n} has no panel {only}")
    if rest:
        todo = [(q, bx) for q, bx in todo if not arts(p, n, q["id"])]
    elif not only and len(todo) > 1:   # one wrong reference once spoiled eight panels
        todo = todo[:1]
        print(f"only {todo[0][0]['id']} first: look at it, then manga.py draw {p} {n} --rest")
    for q, (_, _, w, h) in todo:
        name = f"{n}-{q['id']}"
        film.asked(p, name)
        text, files = prompt(p, n, q)
        used = [int(m[1]) for j in render.jobs() if j["project"] == p for c in j["cmd"] if (m := re.search(rf"[\\/]{re.escape(name)}-v(\d+)$", str(c)))]
        v = max([0, *used, *(int(re.search(r"-v(\d+)", f.name)[1]) for f in arts(p, n, q["id"]))]) + 1
        t = d / f"{name}-v{v}.txt"
        t.write_text(text, "utf-8")
        out.append((name, v, render.add(["media.py", "image", "make", *map(str, files), "--text", f"@{t}", "--aspect", f"{w}:{h}", "--mp", "2", "--seed", str(v if seed is None else seed), "--out", str(d / f"{name}-v{v}"), "--wait", "1800"], p, name, extra=extra, why=why)))
    return out


def chrome(*a, scale=1):
    exe = next((b for b in BROWSERS if Path(b).exists()), None) or shutil.which("chrome") or shutil.which("msedge")
    if not exe:
        raise No("no Chrome or Edge found: it sets the words")
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
        r = subprocess.run([exe, "--headless=new", "--disable-gpu", "--no-first-run", "--hide-scrollbars", f"--force-device-scale-factor={scale}", "--allow-file-access-from-files", "--virtual-time-budget=8000", f"--user-data-dir={t}", *a], capture_output=True, timeout=90)
    return r.stdout.decode("utf-8", "replace")


def screened(src, out, w, h, focus, t, scale):
    """Greys become printed dots at the page's own pixels: a tone that is scaled afterwards makes patterns nobody drew. Lines and blacks stay solid."""
    import cv2
    import numpy as np
    from PIL import Image
    im = Image.open(src)
    clear = im.convert("RGBA").getchannel("A") if "A" in im.getbands() or "transparency" in im.info else None   # a cut-out keeps its edge
    if clear:   # what lies hidden under the clear part must not darken the edge
        im = Image.alpha_composite(Image.new("RGBA", im.size, "white"), im.convert("RGBA"))
    im = im.convert("L")
    k = max(w / im.width, h / im.height)
    size = (w * scale, max(h * scale, round(im.height * k * scale))) if w / im.width >= h / im.height else (max(w * scale, round(im.width * k * scale)), h * scale)
    g = np.asarray(im.resize([int(x) for x in size], Image.LANCZOS), np.uint8)
    dot, steps, o = t.get("dot", 7) * scale, t.get("steps", 5), np.radians(t.get("angle", 45))
    base = cv2.medianBlur(g, int(max(3, dot)) // 2 * 2 + 1).astype(np.float32) / 255
    fine = g.astype(np.float32) / 255
    Y, X = np.mgrid[0:g.shape[0] * 2, 0:g.shape[1] * 2].astype(np.float32) / 2   # twice as fine, then halved: round dots with soft edges
    s = (np.cos(2 * np.pi * (X * np.cos(o) + Y * np.sin(o)) / dot) + np.cos(2 * np.pi * (Y * np.cos(o) - X * np.sin(o)) / dot)) / 4 + 0.5
    level = np.sort(s[:400, :400].ravel())
    dark = np.round((1 - base) * steps) / steps
    cut = np.interp(1 - dark, np.linspace(0, 1, len(level)), level)   # so many dots that the area is as dark as the grey was
    ink = s > cv2.resize(cut.astype(np.float32), (g.shape[1] * 2, g.shape[0] * 2), interpolation=cv2.INTER_NEAREST)
    white = cv2.resize(ink.astype(np.float32), (g.shape[1], g.shape[0]), interpolation=cv2.INTER_AREA)
    white = 1 - white
    white[base > 0.93] = 1
    line = np.clip((base - fine - 0.08) / 0.18, 0, 1)   # darker than what is around it: a drawn line
    white = np.minimum(white, 1 - line)
    white[base < 0.12] = 0
    light = np.clip((fine - base - 0.12) / 0.18, 0, 1)   # rain and shine on black
    done = Image.fromarray((np.maximum(white, light) * 255).astype(np.uint8))
    if clear:
        done.putalpha(clear.resize(done.size, Image.LANCZOS))
    done.save(out)
    return out


def build(p, n):
    b, d, h = book(p), page(p, n), film.home(p)
    (h / "out").mkdir(exist_ok=True)
    data, faults, W, H = [], [], b["width"], tall(b, d)
    if H * b["scale"] > TALLEST:
        raise No(f"{n}: {H * b['scale']} pixels high, more than {TALLEST}: split it into two files")
    for q, bx, poly in shapes(b, d):
        if any(not isinstance(w.get("text"), str) or not w["text"].strip() for w in q.get("words", [])):
            raise No(f"{n} {q.get('id')}: a bubble without text")
        f = art(p, n, q)
        if not f:
            faults.append(f"{q['id']}: no art yet, drawn as a box")
        elif b.get("tone") and not b["colour"]:
            (h / "out" / "tone").mkdir(exist_ok=True)
            f = screened(f, h / "out" / "tone" / f"{n}-{q['id']}.png", bx[2], bx[3], q.get("focus", [0.5, 0.5]), b["tone"], b["scale"])
        front = h / q["front"] if q.get("front") else None
        if front and front.is_file() and b.get("tone") and not b["colour"]:
            (h / "out" / "tone").mkdir(exist_ok=True)
            front = screened(front, h / "out" / "tone" / f"{n}-{q['id']}-front.png", bx[2], bx[3], q.get("focus", [0.5, 0.5]), b["tone"], b["scale"])
        data.append({"id": q["id"], "box": bx, "poly": poly, "src": f.as_uri() if f else None, "front": front.as_uri() if front and front.is_file() else None, "inset": "box" in q, "border": q.get("border", True), "effects": q.get("effects", []),
                     "focus": q.get("focus", [0.5, 0.5]), "heads": q.get("heads"), "shot": q.get("shot"), "picture": q.get("picture", ""),
                     "words": [{"kind": "speech", "size": {"sfx": 90, "title": 150}.get(w.get("kind"), 34), **w} for w in q.get("words", [])]})
    face = lambda x: re.sub(r"[^\w \-]", "", x)
    page_html, png = h / "out" / f"{n}.html", h / "out" / f"{n}.png"
    t = Path(__file__).with_name("page.html").read_text("utf-8")
    for k, v in {"W": W, "H": H, "PAPER": b["paper"], "FONT": f"'{face(b['font'])}'", "GREY": "" if b["colour"] or b.get("tone") else "filter:grayscale(1) contrast(1.08)",
                 "DATA": json.dumps({"rtl": b["direction"] == "rtl", "fonts": {k: face(v) for k, v in (b.get("fonts") or {}).items()}, "panels": data}, ensure_ascii=False).replace("<", "\\u003c")}.items():   # the words come last: an @ in them stays theirs
        t = t.replace(f"@{k}@", str(v))
    page_html.write_text(t, "utf-8")
    m = re.search(r'id="report">(.*?)</script>', chrome("--dump-dom", page_html.as_uri()), re.S)
    if not m:
        raise No(f"{n}: the page did not finish in the browser")
    png.unlink(missing_ok=True)
    chrome(f"--screenshot={png}", f"--window-size={W},{H}", page_html.as_uri(), scale=b["scale"])
    if not png.exists():
        raise No(f"{n}: no picture came out")
    said = json.loads(unescape(m[1]))
    faults += said["faults"]
    save(h / "out" / f"{n}.faults.json", faults)
    save(h / "out" / f"{n}.place.json", {"width": W, "height": H, "words": said["words"], "panels": [[q["id"], bx] for q, bx, _ in shapes(b, d)]})
    return png, faults


def ready(p):
    """The finished pages, or why they are not."""
    b, h, fs = book(p), film.home(p), pages(p)
    pics = [h / "out" / f"{f.stem}.png" for f in fs]
    if gone := [f.stem for f, x in zip(fs, pics) if not x.exists() or x.stat().st_mtime < max(f.stat().st_mtime, (h / "book.json").stat().st_mtime)]:
        raise No(f"pages not built, or older than their file or book.json (manga.py page): {', '.join(gone)}")
    if not pics:
        raise No("no pages")
    if open_ := [f"{f.stem} {q['id']}" for f in pages(p) for q in panels(load(f)) if not q.get("art")]:
        raise No(f"panels nobody picked: {', '.join(open_)}. manga.py pick")
    if bad := [f"{f.stem}: {x}" for f in fs if (y := h / "out" / f"{f.stem}.faults.json").exists() for x in load(y)]:
        raise No("faults on the pages: " + "; ".join(bad[:6]))
    return b, h, fs, pics


def slices(p, wide=800, most=1280):
    """WEBTOON's limits: 800 wide, 1280 high, 2 MB a picture, 100 pictures and 20 MB an episode."""
    import numpy as np
    from PIL import Image
    b, h, fs, pics = ready(p)
    if b["format"] != "scroll":
        raise No("book.json has \"format\": \"page\": slices are for a scroll")
    d = h / "out" / "scroll"
    d.mkdir(exist_ok=True)
    for f in d.glob("*.jpg"):
        f.unlink()
    out, notes = [], []
    for f, x in zip(fs, pics):
        im = Image.open(x).convert("RGB")
        k = wide / im.width
        im = im.resize((wide, round(im.height * k)), Image.LANCZOS)
        a, place = np.asarray(im, np.int16), load(h / "out" / f"{f.stem}.place.json")
        z = wide / place["width"]
        blank = (a.max(1) - a.min(1)).max(1) < 12   # rows of one colour: the white between two panels
        word = np.zeros(im.height, bool)
        for r in place["words"]:
            word[max(0, int(r[1] * z) - 4):int(r[3] * z) + 5] = True
        y, n = 0, 0
        while y < im.height:
            e = min(y + most, im.height)
            if e < im.height:
                back = range(e, y + most // 3, -1)
                c = next((i for i in back if blank[i - 1] and blank[i]), None)
                if c is None:
                    c = next((i for i in back if not word[i]), None)
                    if c is None:
                        raise No(f"{f.stem}: words from {y / z:.0f} to {e / z:.0f}, no place to cut")
                    notes.append(f"{f.stem}: cut through a picture at {c / z:.0f}, it joins again on the phone")
                e = c
            n += 1
            o = d / f"{f.stem}-{n:02d}.jpg"
            for q in (92, 85, 75):
                im.crop((0, y, wide, e)).save(o, quality=q)
                if o.stat().st_size < 2e6:
                    break
            out.append(o)
            y = e
    if len(out) > 100 or sum(o.stat().st_size for o in out) > 20e6:
        notes.append(f"{len(out)} pictures, {sum(o.stat().st_size for o in out) / 1e6:.0f} MB: more than one episode may have (100, 20 MB): split it")
    return out, notes


def reel(p):
    """The finished pages as a moving vertical reel: panel by panel, as long as its words need."""
    from PIL import Image
    b, h, fs, pics = ready(p)
    if (h / "reel.json").exists():
        raise No("reel.json exists: change it by hand, or give it another name first")
    (h / "out" / "reel").mkdir(exist_ok=True)
    clips = []
    for f, x in zip(fs, pics):
        im, place, d = Image.open(x).convert("RGB"), load(h / "out" / f"{f.stem}.place.json"), load(f)
        k, said = im.width / place["width"], {q["id"]: " ".join(plain(w["text"]) for w in q.get("words", []) if w.get("kind") != "sfx") for q in panels(d)}
        for i, (px, py, w, hh) in place["panels"]:
            o = h / "out" / "reel" / f"{f.stem}-{i}.png"
            im.crop([max(0, round(v * k)) for v in (px, py, px + w, py + hh)]).save(o)
            clips.append({"shot": f"{f.stem}-{i}", "file": f"out/reel/{o.name}", "seconds": round(min(9.0, 1.6 + 0.38 * len(said[i].split())), 2), "fit": "blur", "move": {"from": [0.5, 0.5, 1], "to": [0.5, 0.5, 1.05]}})
    save(h / "reel.json", {"size": "768x1344", "clips": clips, "sounds": [], "captions": "none", "open": 0.3, "close": 0.5})
    return h / "reel.json", sum(c["seconds"] for c in clips)


def bind(p):
    from PIL import Image
    b, h, fs, pics = ready(p)
    ims = [Image.open(x).convert("RGB") for x in pics]
    pdf, cbz = h / "out" / f"{p}.pdf", h / "out" / f"{p}.cbz"
    ims[0].save(pdf, save_all=True, append_images=ims[1:], resolution=b["width"] * b["scale"] / b.get("inches", 7.17))   # B5 is 7.17 inches wide
    from xml.sax.saxutils import escape
    with zipfile.ZipFile(cbz, "w") as z:
        for i, x in enumerate(pics, 1):
            z.write(x, f"{i:03d}.png")
        z.writestr("ComicInfo.xml", f'<?xml version="1.0" encoding="utf-8"?><ComicInfo><Title>{escape(b["title"])}</Title><PageCount>{len(pics)}</PageCount><Manga>{"YesAndRightToLeft" if b["direction"] == "rtl" else "No"}</Manga></ComicInfo>')
    return pdf, cbz


def main(a):
    seed = int(a[a.index("--seed") + 1]) if "--seed" in a[:-1] else None
    why = a[a.index("--why") + 1] if "--why" in a[:-1] else ""
    r = [x for i, x in enumerate(a) if not x.startswith("--") and (i == 0 or a[i - 1] not in ("--seed", "--why", "--by", "--owner-said"))]
    if "--extra" in a and "--owner-said" not in a[:-1]:
        raise No("--extra needs --owner-said \"<their words>\"")
    if len(r) == 2 and r[0] == "lint":
        bad = lint(r[1])
        print("\n".join(bad) or f"{len(pages(r[1]))} pages OK")
        return 1 if bad else 0
    if len(r) in (3, 4) and r[0] == "draw":
        for name, v, j in draw(r[1], r[2], r[3] if len(r) == 4 else None, seed, "--extra" in a, "--rest" in a, why):
            print(f"job {j}: {name} version {v}")
        print("render.py start")
    elif len(r) == 6 and r[0] == "pick":
        print(pick(*r[1:], by=a[a.index("--by") + 1] if "--by" in a[:-1] else ""))
    elif len(r) in (2, 3) and r[0] == "page":
        code = 0
        for n in [r[2]] if len(r) == 3 else [f.stem for f in pages(r[1])]:
            f, bad = build(r[1], n)
            print(f, *(f" FAULT {x}" for x in bad), sep="\n")
            code = code or int(bool(bad))
        return code
    elif len(r) == 2 and r[0] == "slices":
        out, notes = slices(r[1])
        print(f"{len(out)} pictures: {out[0]} ...", *notes, sep="\n")
    elif len(r) == 2 and r[0] == "reel":
        f, sec = reel(r[1])
        print(f"{f}: {sec:.0f} s. Add music to \"sounds\", then film.py cut {r[1]} reel")
    elif len(r) == 2 and r[0] == "book":
        print(*bind(r[1]), sep="\n")
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except No as e:
        import learn
        learn.refused(e)
        sys.exit(1)
