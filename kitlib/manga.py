"""manga: from page files to finished manga, comic or webtoon pages. The picture model draws panels without words; borders, bubbles and words are set by code, so text can change without a new picture.
Usage: python -X utf8 manga.py lint <project>                    faults in the page files before any GPU time
       python -X utf8 manga.py plan [<project> <page> <layout>]    a new page file from a ready layout, panels to be filled in; without a project: all layouts with their use
       python -X utf8 manga.py draw <project> <page> [<panel>] [--rest] [--seed N] [--extra] [--why "<wrong -> different now>"]    puts panels into the queue: panels/<page>-<panel>-vN.png
       python -X utf8 manga.py order <project> <page> [<panel>]    what will be sent for each panel, words and pictures: read by a fresh matchy (grade.py give <project> order:<page>) before anything is drawn
       python -X utf8 manga.py pick <project> <page> <panel> <n> "<yes; no what; ...>" --by <who looked>    (<panel>-colour for a colour drawing) one answer per question (panel "questions", else the four usual ones); all yes = this drawing goes into the page
       python -X utf8 manga.py heads <project> <page> [<panel>] [--order bhairav,nalini] [--again]    finds the heads in the drawings and writes them into the page file; with several people say who stands where, left to right. Seconds of GPU a panel; look at the page after it
       python -X utf8 manga.py page <project> [<page>]           pages/<page>.json -> out/<page>.png and .html, with the lettering faults. Panels without art are drawn as boxes: that is the name (storyboard)
       python -X utf8 manga.py book <project>                    all pages -> out/<project>.pdf and .cbz
       python -X utf8 manga.py colour <project> <page> [<panel>] [--rest]    the colour version: colour under the picked ink, panels/<page>-<panel>-colour-vN.png; then page and book with --colour. The black and white book stays as it is
       python -X utf8 manga.py words <project> <language>        the book in another language, same drawings: writes lines/book-<language>.json with every text; fill in "to" (a bubble may get its own "size" and "at"); again after a change in the pages, nothing filled in is lost ("was", "unused"). Then page, book and slices with --lang <language>
       python -X utf8 manga.py slices <project>                  a scroll in pictures 800 wide for upload by the owner, cut between panels, never through a bubble: out/scroll/
       python -X utf8 manga.py reel <project>                    every panel with its words as a moving vertical reel: writes reel.json, then film.py cut <project> reel
book.json: {"margins":{"top":60,"side":60,"bottom":60,"row":34,"gap":18} white of the page and between panels, also for one page,"title","direction":"ltr"|"rtl","format":"page"|"scroll","language":"hi","width":1600,"height":2263,"colour":false,"style":"...","font":"Nirmala UI","fonts":{"shout":"Impact"},
   "look": {"hand": true, "border": 2.5, "bubble": 2.5, "weight": 400, "lead": 1.0, "slant": false}: hand = bubbles close to the words, uneven as from a pen, cut off by the frame they touch ("over": true in the words: this one lies over it); widths of the lines in pixels of the page; weight of the letters, lead = height of a line, slant = leaning letters. Fonts lying in the project's fonts/ are known by their name,
   "scale": 3 for print (three times the pixels, same page; 2 at least), "inches": 7.17 (page width in the pdf), "paper":"#ffffff", "numbers": true for page numbers (or the first number), "tone": {"dot":3.7,"angle":45,"steps":10} greys become printed dots (steps: only for art without flat greys),"drawn":{"character/x":["refs/x.png"]},"describe":{"character/x":"the look without colour words"}}
   drawn: ink versions of the assets, made once with image edit. Without them photo references leave photo backgrounds in the panels. describe: colour words in an asset's text make a black and white panel coloured.
   "manner": "refs/pen.png" = a drawing whose pen the book follows, goes with every panel. "style" empty = the kit's fine pen, the best found.
   "colours": {"all": "...", "character/x": "hair ..., eyes ..., shirt ..."} for manga.py colour; "colours" of a page = its place, of a panel = its background. A person not drawn in a panel is never named in its order.
   A place in "assets" pulls every panel into its wide view: give it to wide shots only, and put the background of a close-up into "picture".
pages/001.json: {"rows":[{"h":3,"panels":[{"id":"p1","w":2,"assets":["character/x"],"clothes":{},"picture":"what is seen, {x} for a person","shot":"close-up","art":null,"focus":[0.5,0.5],
   "heads":{"character/x":[0.4,0.1,0.6,0.35]},
   "words":[{"who":"character/x","text":"...","kind":"speech"|"shout"|"whisper"|"thought"|"narration"|"sfx","at":[0.3,0.2],"size":34,"turn":0}]}]}]}
   assets are pinned in the project; clothes: {"x": "..."} by short name; describe: {"character/x": "other text"}, pictures: {"character/x": ["face"]} as in film.py. Say what is there: lint refuses no, not, without.
   panel "guessed": ["the old porter"] = who and what is seen here and has no sheet; [] when all have one. The same one in two panels: no order passes until arty has drawn its sheet.
   panel "with": {"refs/telephone.png": "the telephone on the desk"} = more pictures for this panel, each with what it is there for. "mend": {"of": "panels/001-p1-v2.png", "text": "Change only the necktie: ..."} = the next version is that drawing with one thing changed, the rest stays.
   row: "slant": 0.2 the walls between its panels lean; "tilt": 0.05 its lower edge leans; "bleed": true to the edge of the paper, or only there: "right", "left top". scroll: "tall": 1.2 height as a share of the width, "gap": 0.25 white after it (long = time passes); no "h".
   panel: "under": true = stands below the panel before it in the same column, "h" its share of the height there: one tall panel beside two or three. Read down the column, then the next.
   page: "insets":[{panel, "box":[x,y,w,h] in shares of the page}] lies on top. panel: "border": false; "front": the art's cut-out (media.py image cutout), its figure stands out over the frame.
   panel "effects":[{"kind":"focus","at":[0.5,0.4],"clear":0.42,"amount":0.5},{"kind":"speed","angle":20,"clear":0.5},{"kind":"dark"|"light","from":"top"},{"kind":"sweat"|"anger"|"spark"|"heart"|"shock"|"gloom"|"sigh","at":[0.6,0.2],"size":0.12}], "white": true for white lines
   panel "shape": "ellipse" | "cloud" | [[0,0.2],[1,0],[1,1],[0,0.8]] corners in shares of its box: memories, dreams, a splinter of glass.
   page "light": "from the window on the left, low and hard" = one light for all its panels, also in the colour version.
   page "spread": true = one picture over two pages of an open book, drawn at double width and cut in the middle by manga.py book; faces and words keep off the fold.
   narration "open": true = printed on the picture with a white edge, no box: leave that corner of the picture light.
   words "shape": "jagged" (phone, radio) | "wavy" (fear, ghosts) | "double" (power, monsters) | "square" (robots); "tail": {"bend": 0.4} bends the tail, minus to the other side.
   words also: "join": true = one shape with the bubble before it (same speaker); "off": true = speaks outside the picture, no tail; "behind": true = a sound word behind the figure of "front"; "white", "dark"; kind "title" for a cover; {漢字/かんじ} sets the small reading above.
   h and w are shares. heads: left, top, right, bottom as shares of the art file, measured after drawing by manga.py heads. at: middle of the bubble as a share of the panel; leave it out and a free place is searched. art: null takes the newest.
Files: projects/<name>/: reads book.json, pages/*.json; writes panels, out/ (png, html, pdf, cbz, faults.json).
Exit codes: 0 ok, 1 refused or a fault, 2 usage.
Sections: L85-232 pages · L233-288 heads · L289-315 panels · L316-441 lint · L442-634 draw · L635-728 words · L729-921 page · L922-1043 out · L1044-1120 command
line"""
import base64, json, math, re, shutil, subprocess, sys, tempfile, zipfile
from html import unescape
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import film, gate, grade, render, words   # noqa: E402
from engine import EngineError   # noqa: E402
from lib import No, load, patient, save, crew_args   # noqa: E402

LAYOUTS = {   # name: (use, rows as [height, [widths], more]); in the order they are read
    "steady-3": ("three even rows: a quiet page, a walk, time that passes", [[1, [1]], [1, [1]], [1, [1]]]),
    "steady-4": ("four even panels: talk at one pace, a small joke", [[1, [1, 1]], [1, [1, 1]]]),
    "open": ("a wide view first, then two close, then the answer: a scene begins", [[1.35, [1]], [1, [1, 1]], [0.9, [1]]]),
    "talk-5": ("two people talk, the last wide panel makes the reader turn", [[1, [3, 2]], [1, [2, 3]], [1.1, [1]]]),
    "talk-6": ("a longer talk, six panels, no two walls in one line", [[1, [3, 2]], [1, [2, 3]], [1, [3, 2]]]),
    "build-up": ("small, small, small, then the big one: something is coming", [[0.7, [1, 1, 1]], [2, [1]]]),
    "impact": ("one big panel to the edge of the paper, two small ones after it: a blow, an entrance", [[2, [1], {"bleed": True}], [0.85, [1, 1]]]),
    "action": ("leaning walls, fast: a chase, a fight", [[1, [3, 2], {"slant": 0.22, "tilt": 0.05}], [1.2, [1], {"tilt": -0.04}], [1, [2, 3], {"slant": -0.22}]]),
    "breath": ("a strip, a big still panel, a strip: grief, a look, silence", [[0.8, [1]], [1.6, [1]], [0.8, [1]]]),
    "detail-7": ("many small looks and one wide panel: a search, a kitchen, hands at work", [[1, [1, 1, 1]], [1.1, [1]], [1, [1, 1, 1]]]),
    "tall": ("one tall panel beside two in a column: a whole figure and what it sees, a fall, a tower", [[2, [2, [3, 1, 1.2]]], [0.8, [1]]]),
    "splash": ("one picture is the page: at most once in a chapter", [[1, [1], {"bleed": True}]]),
    "scroll-talk": ("webtoon: panels with white between them, a long wait before the last", [[0, [1], {"tall": 1.0, "gap": 0.25}], [0, [1], {"tall": 0.8, "gap": 0.25}], [0, [1], {"tall": 0.8, "gap": 0.7}], [0, [1], {"tall": 1.3, "gap": 0.3}]])}
KINDS = ("speech", "shout", "whisper", "thought", "narration", "sfx", "title")
BUBBLES = ("jagged", "wavy", "double", "square")   # other outlines than the kind's own
SHAPES = ("ellipse", "cloud")
FOLD = 40   # pixels beside the middle of a spread that the binding eats
EFFECT = {"kind", "at", "clear", "amount", "angle", "from", "size", "white"}
EFFECTS = ("focus", "speed", "dark", "light", "sweat", "anger", "spark", "heart", "shock", "gloom", "sigh")
NO_HEAD = re.compile(r"(?:^|[,.:;]|\bof|\bpanel|\bshot) *(?:only|just|nothing but) (?:one |his |her |their |the |a |two |both )*(?:\w+ )?(?:hands?|feet|foot|arms?|legs?|fingers?|shoes?)\b|\bno (?:head|face|hair|person)\b", re.I)
A_HEAD = re.compile(r"\b(?<!no )(?:face|head|eyes?|hair|smiles?|looks? up)\b", re.I)
_SIDE = r"(?:(?:slightly|half|a little|three[ -]quarters?|far) )*(?:to (?:the|his|her|their) )?(?:left|right)(?= *(?:[,.;:]|$|and\b))"
TURNED = re.compile(rf"\b(?:head|face)(?: is)? turned {_SIDE}|\bturns? (?:his|her|their|the) (?:head|face) {_SIDE}|\bthree[ -]quarter view,? (?:facing|turned) {_SIDE}", re.I)
SEEN_SIDE = re.compile(r"\bnose (?:points|to)\b|\b(?:his|her|their|one|near|far|visible|left|right) (?:visible )?(?:ear|cheek)\b|\bprofile\b|\bfrom behind\b|\bback of (?:his|her|their|the) head\b", re.I)
BOOK = {"title", "direction", "format", "language", "width", "height", "colour", "style", "font", "fonts", "look", "scale", "inches", "paper", "numbers", "tone", "drawn", "describe", "manner", "colours", "volume", "chapter", "margins", "note"}
PAGE = {"margins", "rows", "insets", "light", "spread", "colours", "number", "volume", "chapter", "note", "title", "proves"}
ROW = {"panels", "h", "slant", "tilt", "bleed", "tall", "gap", "note"}
PANEL = {"proves", "id", "w", "h", "under", "assets", "clothes", "describe", "pictures", "picture", "shot", "art", "focus", "heads", "heads_art", "words", "questions", "seen", "seen_by", "of", "effects", "border", "front", "box", "faces", "note", "shape", "colours", "guessed", "with", "mend", "coloured", "coloured_by", "coloured_seen"}
WORDS = {"who", "text", "kind", "at", "size", "turn", "join", "off", "behind", "white", "dark", "shape", "tail", "open", "over"}
QUOTED = r"[\"\u201c\u300c].+?[\"\u201d\u300d]"   # letters that are to be drawn: a sign, a book
TALLEST = 16000   # pixels: more the browser cannot draw in one picture
MARGIN, ROW_GAP, GAP, SMALLEST = 60, 34, 18, 26   # at 1600 wide; below 26 it is unreadable on a phone
BROWSERS = ("C:/Program Files/Google/Chrome/Application/chrome.exe", "C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe")
# ---- pages: files, shapes, boxes
def book(p):
    f = film.home(p) / "book.json"
    if not f.exists():
        raise No("no book.json")
    b = {"direction": "ltr", "width": 1600, "height": 2263, "colour": False, "style": "", "font": "Nirmala UI", "title": p, "format": "page", "scale": 1, "paper": "#ffffff", **load(f)}
    if bad := [k for k in ("width", "height", "scale", "inches") if k in b and (not isinstance(b[k], (int, float)) or isinstance(b[k], bool) or b[k] <= 0)]:
        raise No(f"book.json: {bad[0]} is a number above 0")
    if not isinstance(b.get("numbers") or 0, int) or (b.get("numbers") or 0) < 0:
        raise No("book.json: numbers is true, false or the first number")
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


def across(b, d):
    """The width of a page; a spread is two pages wide."""
    return b["width"] * (2 if d.get("spread") else 1)


def outline(s, box):
    """The corners of a panel that is no rectangle: an ellipse, a cloud, or points in shares of its box."""
    x, y, w, h = box
    if s == "ellipse":
        pts = [(0.5 + 0.5 * math.cos(a), 0.5 + 0.5 * math.sin(a)) for a in (2 * math.pi * i / 120 for i in range(120))]
    elif s == "cloud":   # bumps of even length along an ellipse, sharp notches between them
        n = max(9, round((w + h) / 130))
        ring = lambda a, k: (0.5 + 0.44 * k * math.cos(a), 0.5 + 0.44 * k * math.sin(a))
        pts = [ring(2 * math.pi * (i + j / 12) / n, 1 + 0.13 * math.sin(math.pi * j / 12) ** 0.7) for i in range(n) for j in range(12)]
    else:
        pts = s
    return [[round(x + a * w, 1), round(y + c * h, 1)] for a, c in pts]


def shape_fault(s):
    """What is wrong with the word "shape" of a panel, or None."""
    if s in (None, *SHAPES):
        return None
    if isinstance(s, list) and len(s) >= 3 and all(isinstance(q, list) and len(q) == 2 and all(isinstance(v, (int, float)) and 0 <= v <= 1 for v in q) for q in s):
        area = abs(sum(a[0] * c[1] - c[0] * a[1] for a, c in zip(s, s[1:] + s[:1]))) / 2
        return None if area > 0.1 else "its corners leave almost nothing of the panel"
    return f"shape is {', '.join(SHAPES)} or three and more corners [across, down], each 0 to 1"


def cross(v, h):
    """Where a leaning wall x = a + k (y - m) meets a leaning floor y = c + t (x - n)."""
    (a, k, m), (c, t, n) = v, h
    y = (c + t * (a - k * m - n)) / (1 - t * k)
    return [round(a + k * (y - m), 1), round(y, 1)]


def shapes(b, d):
    """[(panel, box, four corners)] in reading order, insets last. The box holds all of a leaning panel."""
    out, rows, W, H, scroll = [], d["rows"], across(b, d), tall(b, d), b["format"] == "scroll"
    m = {"top": MARGIN, "side": MARGIN, "bottom": MARGIN, "row": ROW_GAP, "gap": GAP, **b.get("margins", {}), **d.get("margins", {})}
    if set(m) != {"top", "side", "bottom", "row", "gap"} or not all(isinstance(v, (int, float)) and 0 <= v < W / 3 for v in m.values()):
        raise No('margins: {"top", "side", "bottom", "row", "gap"} in pixels of the page')
    free, y = H - m["top"] - m["bottom"] - m["row"] * (len(rows) - 1), m["top"]
    lean = 0.0
    if not rows or any(not r.get("panels") or not all(isinstance(z.get(k, 1), (int, float)) and z.get(k, 1) > 0 for k, zs in (("h", [r, *r["panels"]]), ("w", r["panels"])) for z in zs) for r in rows):
        raise No("every row needs panels, and h and w above 0")
    if any(r["panels"][0].get("under") for r in rows):
        raise No("the first panel of a row stands under nothing: \"under\" is for a later one")
    for i, r in enumerate(rows):
        h, ps = W * r.get("tall", 1.0) if scroll else free * r.get("h", 1) / sum(q.get("h", 1) for q in rows), []
        for q in r["panels"]:   # columns: a panel, and those under it
            ps[-1].append(q) if q.get("under") else ps.append([q])
        bleed, t = bool(r.get("bleed")), r.get("tilt", 0.0) if i < len(rows) - 1 or scroll else 0.0
        off = set(str(r["bleed"]).split()) if isinstance(r.get("bleed"), str) else {"left", "right", "top", "bottom"} if bleed else set()
        if not off <= {"left", "right", "top", "bottom"}:
            raise No('bleed: true, or some of "left right top bottom"')
        near, far = (0 if s in off else m["side"] for s in (("right", "left") if b["direction"] == "rtl" else ("left", "right")))   # near: where the row begins to be read
        top = 0 if "top" in off and i == 0 and not scroll else y
        low = H if "bottom" in off and i == len(rows) - 1 and not scroll else y + h
        wide, x = W - near - far - m["gap"] * (len(ps) - 1), near
        up, down = (top, 0.0 if scroll else lean, W / 2), (low, t, W / 2)
        for k, col in enumerate(ps):
            w = wide * col[0].get("w", 1) / sum(z[0].get("w", 1) for z in ps)
            a = W - x - w if b["direction"] == "rtl" else x
            wall = lambda x0, edge: (x0, 0.0 if edge else -r.get("slant", 0.0), (top + low) / 2)
            first, last = (k == len(ps) - 1, k == 0) if b["direction"] == "rtl" else (k == 0, k == len(ps) - 1)
            le, ri = wall(a, first), wall(a + w, last)
            space, at = low - top - m["row"] * (len(col) - 1), top
            for j, q in enumerate(col):
                end = at + space * q.get("h", 1) / sum(z.get("h", 1) for z in col)
                hi, lo = up if j == 0 else (at, 0.0, W / 2), down if j == len(col) - 1 else (end, 0.0, W / 2)
                poly = [cross(le, hi), cross(ri, hi), cross(ri, lo), cross(le, lo)]
                xs, ys = [c[0] for c in poly], [c[1] for c in poly]
                out.append((q, [round(min(xs)), round(min(ys)), round(max(xs) - min(xs)), round(max(ys) - min(ys))], poly))
                at = end + m["row"]
            x += w + m["gap"]
        y += h + (W * r.get("gap", 0.25) if scroll else m["row"])
        lean = t
    for q in d.get("insets", []):
        x, y, w, h = (round(v * k) for v, k in zip(q["box"], (W, H, W, H)))
        out.append((q, [x, y, w, h], [[x, y], [x + w, y], [x + w, y + h], [x, y + h]]))
    if bad := next((f"{q.get('id')}: {m}" for q, _, _ in out if (m := shape_fault(q.get("shape")))), None):
        raise No(bad)
    return [(q, bx, outline(q["shape"], bx) if q.get("shape") else poly) for q, bx, poly in out]


def boxes(b, d):
    """[(panel, [x, y, w, h])] in reading order."""
    return [(q, x) for q, x, _ in shapes(b, d)]


def blobs(m, least=0.0008):
    """[(size, [left, top, right, bottom] in shares)] of the separate parts of a mask, without crumbs."""
    import numpy as np
    from PIL import Image
    im = Image.open(m).convert("L")
    w = 240
    h = max(1, round(w * im.height / im.width))
    a, out = np.asarray(im.resize((w, h), Image.BOX)) > 100, []
    left = a.copy()
    while left.any():
        y, x = (int(v[0]) for v in np.nonzero(left))
        todo, part = [(y, x)], []
        left[y, x] = False
        while todo:
            y, x = todo.pop()
            part.append((y, x))
            for b, c in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)):
                if 0 <= b < h and 0 <= c < w and left[b, c]:
                    left[b, c] = False
                    todo.append((b, c))
        ys, xs = [p[0] for p in part], [p[1] for p in part]
        if len(part) >= max(least * w * h, 4):
            out.append((len(part), [round(min(xs) / w, 3), round(min(ys) / h, 3), round((max(xs) + 1) / w, 3), round((max(ys) + 1) / h, 3)]))
    return out


# ---- heads: faces and places for balloons
def heads(p, n, only=None, order=(), again=False):
    """[what was found in each panel]; the page file gets the places."""
    import media
    f = film.home(p) / "pages" / f"{n}.json"
    if not f.is_file():
        raise No(f"no page {n}")
    d, out, bad = load(f), [], 0
    if only and only not in [q.get("id") for q in panels(d)]:
        raise No(f"{n} has no panel {only}")
    if order and not only:
        raise No("--order is for one panel: name it")
    for q in panels(d):
        i, who = f"{n} {q.get('id')}", [a for a in q.get("assets", []) if a.startswith("character/")]
        if only and q.get("id") != only or not who:
            continue
        a = art(p, n, q)
        if q.get("faces") is False or not a:
            out.append(f"{i}: " + ("no face in it" if a else "no drawing yet"))
            continue
        here = a.relative_to(film.home(p)).as_posix() if a.is_relative_to(film.home(p)) else a.as_posix()
        if q.get("heads") and not again and not order and q.get("heads_art", here) == here:
            out.append(f"{i}: has its heads (--again finds them anew)")
            continue
        names = [w for x in order for w in who if x in (w, w.split("/")[1])]
        if order and sorted(names) != sorted(who):
            raise No(f"{i}: --order names {', '.join(w.split('/')[1] for w in who)}, each once, left to right")
        if len(who) > 1 and not order:
            out.append(f"{i}: {len(who)} people: who stands where? manga.py heads {p} {n} {q['id']} --order {','.join(w.split('/')[1] for w in who)} (left to right)")
            bad += 1
            continue
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
            try:   # sure 0.8: at 0.5 a glass and a fist were heads, true heads are found at 0.9 too (measured on 9 drawings)
                found = blobs(media.image(media.parser().parse_intermixed_args(["image", "mask", str(a), "--what", "head", "--count", str(len(who) + 1), "--sure", "0.8", "--wait", "1800", "--out", str(Path(t) / "m")]))["files"][0])
            except media.EngineError as x:
                if "nothing found" not in str(x):
                    raise
                found = []
        spots = len(found)
        found = sorted((b for _, b in sorted(found, reverse=True)[:len(who)]), key=lambda b: b[0] + b[2])
        if len(found) < len(who):
            out.append(f"{i}: {len(found)} of {len(who)} heads found. \"faces\": false when none is seen; else measure them: \"heads\", and with them \"heads_art\": \"{here}\"")
            bad += 1
            continue
        got = dict(zip(names or who, found))
        d = load(f)   # someone may have written into the page meanwhile: only the heads are new
        mine = next((x for x in panels(d) if x.get("id") == q["id"]), None)
        if mine is None:
            out.append(f"{i}: the panel is gone from the page file")
            continue
        mine.update({"heads": got, "heads_art": here})
        save(f, d)
        out.append(f"{i}: " + ", ".join(f"{w.split('/')[1]} {b}" for w, b in got.items()) + (f" ({spots} spots looked like a head: check who is who)" if spots > len(who) else ""))
    return out or [f"{n}: nobody is drawn in it"], bad


# ---- panels: pictures of a page
def panels(d):
    return [q for r in d["rows"] for q in r["panels"]] + d.get("insets", [])


def arts(p, n, q):
    return sorted((f for f in (film.home(p) / "panels").glob(f"{n}-{q}-v*.png") if not f.name.endswith(".raw.png")),   # .raw: the whole edit before it was laid into its panel
                  key=lambda f: int(re.search(r"-v(\d+)", f.name)[1]))


def art(p, n, q):
    if q.get("art"):
        f = film.home(p) / q["art"]
        if not f.is_file():
            raise No(f"{n} {q['id']}: no art {q['art']}")
        return f
    return next(reversed(arts(p, n, q["id"])), None)


def refs(p, n, q):
    """A panel's "words" are its bubbles; a shot's "words" are other texts for an asset, here called "describe"."""
    out, drawn = film.pictures(p, {**q, "id": f"{n} {q.get('id')}", "words": {**(book(p).get("describe") or {}), **(q.get("describe") or {})}, "whole": q.get("describe") or {}}, None if book(p)["colour"] else COLOUR), book(p).get("drawn") or {}
    if gone := [f for a, _, _ in out for f in drawn.get(a, []) if not (film.home(p) / f).is_file()]:
        raise No(f"{n} {q.get('id')}: no drawn picture {', '.join(gone)}")
    return [(a, t, [film.home(p) / f for f in drawn[a]] if drawn.get(a) else fs) for a, t, fs in out]


# ---- lint: faults before drawing
def lint(p):
    out, b, fs = [], book(p), pages(p)
    source = load(film.home(p) / "project.json").get("study_of")
    if b["direction"] not in ("ltr", "rtl") or b["format"] not in ("page", "scroll"):
        return ["book.json: direction is ltr or rtl, format page or scroll"]
    if not 1 <= b["scale"] <= 4 or not re.fullmatch(r"#[0-9a-fA-F]{6}", b["paper"]):
        return ["book.json: scale 1 to 4, paper like #ffffff"]
    if (k := b.get("look")) is not None and (not isinstance(k, dict) or set(k) - {"hand", "border", "bubble", "weight", "lead", "slant"} or not all(isinstance(k.get(x, False), bool) for x in ("hand", "slant")) or not isinstance(k.get("lead", 1), (int, float)) or isinstance(k.get("lead", 1), bool) or not 0.8 <= k.get("lead", 1) <= 2 or not all(isinstance(k.get(x, 5), (int, float)) and not isinstance(k.get(x, 5), bool) and 0.5 <= k.get(x, 5) <= 20 for x in ("border", "bubble")) or k.get("weight", 400) not in range(100, 1000, 100)):
        out.append("book.json: look is hand true or false, border and bubble 0.5 to 20, weight 100 to 900, lead 0.8 to 2, slant true or false")
    if (m := b.get("manner")) and (not isinstance(m, str) or not (film.home(p) / m).is_file()):
        out.append(f'book.json: "manner" is one picture in the production, {m} is none')
    if (k := b.get("colours")) is not None and (not isinstance(k, dict) or not all(isinstance(x, str) and x.strip() for x in k.values())):
        out.append('book.json: "colours" is {"all": "...", "character/x": "hair ..., eyes ..., shirt ..."}')
    if (t := b.get("tone")) and (b["colour"] or not isinstance(t, dict) or not 2 <= t.get("dot", 4) <= 30 or not 2 <= t.get("steps", 5) <= 12):
        out.append("book.json: tone is for black and white, dot 2 to 30, steps 2 to 12")
    if not fs:
        return out + ["no pages/*.json"]
    out += [f"book.json: unknown word {k}" for k in sorted(set(b) - BOOK)]
    for f in fs:
        n, d = f.stem, load(f)
        out += [f"{n}: unknown word {k}" for k in sorted(set(d) - PAGE)] + [f"{n}: row {k + 1} unknown word {x}" for k, r in enumerate(d.get("rows") or []) for x in sorted(set(r) - ROW)]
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
        for r in d["rows"]:
            ps = r["panels"]
            out += [f"{n} {q.get('id')}: h of a panel counts only in a column (\"under\"); the height of a row stands at the row" for k, q in enumerate(ps) if "h" in q and not q.get("under") and not (k + 1 < len(ps) and ps[k + 1].get("under"))]
        if d.get("spread", True) is not True:
            out.append(f"{n}: spread is true, or not there")
        if d.get("spread"):
            before = sum(2 if load(x).get("spread") else 1 for x in fs[:fs.index(f)])
            if b["format"] == "scroll":
                out.append(f"{n}: a scroll has no open book: \"spread\" is for pages")
            elif before % 2 == 0:
                out.append(f"{n}: {before} pages stand before this spread: its halves would lie on two sides of one leaf. An odd number must stand before it: move it or add a page")
        for q, _, c in sh:   # leaning walls must not meet inside the page
            if not q.get("shape") and min(c[1][0] - c[0][0], c[2][0] - c[3][0], c[3][1] - c[0][1], c[2][1] - c[1][1]) < 40 or min(z[0] for z in c) < -1 or max(z[0] for z in c) > across(b, d) + 1:
                out.append(f"{n} {q.get('id')}: the leaning borders cut this panel to nothing or push it off the page: less slant or tilt, or a wider panel")
        if bx and tall(b, d) * b["scale"] > TALLEST:
            out.append(f"{n}: {tall(b, d) * b['scale']} pixels high, more than {TALLEST}: split it into two files, they follow each other without a gap")
        ids, words = [q.get("id") for q, _ in bx], [w for q, _ in bx for w in q.get("words", [])]
        most = 7 if b["format"] == "page" else 24
        if not 1 <= len(bx) <= most:
            out.append(f"{n}: {len(bx)} panels, wanted 1 to {most}")
        if len(set(ids)) < len(ids) or None in ids:
            out.append(f"{n}: every panel needs its own id")
        said = [w for w in words if w.get("kind") not in ("sfx", "title")]   # a drawn sound is seen, not read
        if len(said) > 8 and b["format"] == "page" and not source:   # a page of a work that exists has as many as it has
            out.append(f"{n}: {len(said)} texts to read, more than 8 is hard to read")
        for q, (_, _, w, h) in bx:
            i = f"{n} {q.get('id')}"
            out += [f"{i}: unknown word {k}" for k in sorted(set(q) - PANEL)] + [f"{i}: unknown word {k} in words" for t in q.get("words", []) for k in sorted(set(t) - WORDS)]
            out += [f"{i}: effect {e.get('kind')}: {', '.join(EFFECTS)}" for e in q.get("effects", []) if e.get("kind") not in EFFECTS]
            out += [f"{i}: unknown word {k} in effects" for e in q.get("effects", []) for k in sorted(set(e) - EFFECT)]
            out += [f"{i}: effect {e['kind']}: from is top, bottom, left or right" for e in q.get("effects", []) if e.get("from", "top") not in ("top", "bottom", "left", "right")]
            if q.get("front") and not (film.home(p) / q["front"]).is_file():
                out.append(f"{i}: no cut-out {q['front']}: media.py image cutout <the art>")
            for a, t in zip([{}, *q.get("words", [])], q.get("words", [])):
                if t.get("join") and (not a.get("who") or a.get("who") != t.get("who") or {a.get("kind", "speech"), t.get("kind", "speech")} & {"sfx", "title", "narration"}):
                    out.append(f"{i}: 'join' needs a bubble of the same speaker before it")
                if t.get("behind") and not q.get("front"):
                    out.append(f"{i}: 'behind' needs \"front\", the cut-out figure")
            if gone := [f for f in [*(q.get("with") or {}), *([(q.get("mend") or {}).get("of", "?")] if q.get("mend") else [])] if not (film.home(p) / f).is_file() and not film.soon(film.home(p) / f)]:
                out.append(f"{i}: no picture {', '.join(gone)}")
            out += [f"{i}: what is {f} there for? \"with\" says it in three words or more" for f, w in (q.get("with") or {}).items() if len(str(w).split()) < 3]
            if not isinstance(q.get("guessed", []), list):
                out.append(f'{i}: guessed is a list: ["the old porter"], or []')
            if q.get("mend") and not q.get("art") and not str(q["mend"].get("text", "")).startswith("Change only"):
                out.append(f"{i}: mend is {{\"of\": a drawing, \"text\": \"Change only ...\"}}")
            if q.get("under", True) is not True:
                out.append(f"{i}: under is true, or not there")
            if not q.get("picture"):
                out.append(f"{i}: no picture text")
            elif m := film.WORD.search(q["picture"]):
                out.append(f"{i}: '{m[0]}' in picture: the model draws what it reads, say what is there")
            if not q.get("art") and TURNED.search(q.get("picture") or "") and not SEEN_SIDE.search(q["picture"]):
                out.append(f"{i}: 'turned to the left' can come out mirrored: say what is seen (his nose points to the left edge, his one ear is at the right)")
            if not 1 / 5 <= w / h <= 5:   # 1414 x 304 was drawn and passed
                out.append(f"{i}: shape {w}x{h} is too long for one drawing")
            if heard_ := [a for a in q.get("assets", []) if a.split("/")[0] in ("voice", "music", "sound")]:
                out.append(f"{i}: {', '.join(heard_)}: heard, not seen, no sheet for a panel")
            if sum(a.startswith("character/") for a in q.get("assets", [])) > 3:
                out.append(f"{i}: more than 3 people, the model mixes them up")
            for t in q.get("words", []):
                if t.get("kind") not in ("sfx", "title") and not film.script_has(p, plain(t.get("text", ""))):
                    out.append(f"{i}: '{t.get('text', '')}' is not in script.md word for word: change the one that is wrong")
                if t.get("shape") not in (None, *BUBBLES) or t.get("shape") and t.get("kind", "speech") not in ("speech", "whisper", "shout"):
                    out.append(f"{i}: shape of a bubble: {', '.join(BUBBLES)}, for speech, whisper and shout")
                if "tail" in t and not (isinstance(t["tail"], dict) and set(t["tail"]) == {"bend"} and isinstance(t["tail"]["bend"], (int, float)) and -1 <= t["tail"]["bend"] <= 1):
                    out.append(f"{i}: tail is {{\"bend\": -1 to 1}}")
                if t.get("kind", "speech") not in KINDS:
                    out.append(f"{i}: kind {t['kind']} is not one of {', '.join(KINDS)}")
                if "open" in t and (t["open"] is not True or t.get("kind") != "narration"):
                    out.append(f"{i}: open is true, for narration")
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


# ---- draw: prompts, picks, queue
def plain(t):
    """Without the small readings above the letters."""
    return re.sub(r"\{([^{}/]+)/[^{}]+\}", r"\1", t)


COLOUR = re.compile(r"\b(red|green|blue|yellow|orange|purple|pink|brown|golden|teal|turquoise|maroon|navy|plum|saffron|beige)\b", re.I)


PEN = ("Black and white manga panel drawn in ink with a very fine steel nib: contour lines that breathe, hair-thin on the side of the light and heavier on the side of the shadow and where forms meet, every line ending in a fine taper; skin and large areas are bare white paper; grey only as screentone would lie: a middle grey on dark cloth, a light grey for cast shadows, and one soft grey that fades out to white where a form turns to the light; one light, all shadows fall to the same side; "
       "fine hand-drawn hatching of uneven length that thins out at its ends, only in the shadows named here.")   # four panels right at one try each (29 Dec 2026)
HAIR = " Dark hair is solid black at the crown and the neck, breaking into many fine tapered strands at the shines and the tips."   # only where a head is seen: in an order for a hand alone it put hair into the corner


def prompt(p, n, q):
    b, defs, files, names, k = book(p), [], [], {}, 0
    lit = False
    for a, text, fs in refs(p, n, q):
        if a.startswith("style/"):
            continue
        if page(p, n).get("light") and a.startswith("place/"):   # the page says where its light comes from: not two answers
            text = re.sub(r"light: [^;]*(; |$)", "", text)
        lit = lit or a.startswith("place/") and "light: " in text
        tags = []
        for f in fs:
            k += 1
            files.append(f)
            tags.append(f"<Picture {k}>")
        nick = a.split("/")[1]
        names[nick] = names[a] = f"the {a.split('/')[0]} from {' and '.join(tags)}"
        wear = (q.get("clothes") or {}).get(nick)
        defs.append(f"{film.tagged(k - len(fs), fs)}: {text.rstrip('.')}." + (f" Wears {re.sub(r'[{}]', '', wear)}." if wear else "") + (f" Worn by the {c.split('/')[0]} {c.split('/')[1].replace('-', ' ')}." if a.startswith("costume/") and (c := film.wearer(q, a)) else ""))
    for f, what in (q.get("with") or {}).items():
        k += 1
        files.append(film.home(p) / f)
        defs.append(f"<Picture {k}>: only {what.rstrip('.')}.")
    style = film.style_for(q, b["style"], q["picture"])
    light = page(p, n).get("light") or ("" if lit or re.search(r"\b(light|lit|lamp|sun|moon|window|candle|fire|shadow|dark|night)", q["picture"], re.I) else "from the upper left")   # one side for a whole page
    if m := manner(b):   # a picture for the hand, not for what is seen: last, so that the sheets keep their numbers
        k += 1
        files.append(film.home(p) / m)
        if not files[-1].is_file():
            raise No(f"book.json: no picture {m} for the manner")
        defs.append(f"<Picture {k}>: only the manner of drawing, its pen and its strokes; the drawing is done exactly in this manner.")
    elif (own := film.styled(p, q))[1]:
        k += 1
        files += own[1]
        defs.append(f"<Picture {k}>: only the style, its line, tones and light: {own[0]}. Nothing that is seen on it appears.")
    look = style or ("Full-colour comic drawing, clean ink outlines, flat cel colours with one shadow tone." if b["colour"] else PEN + (HAIR if any(a.startswith("character/") for a in q.get("assets") or []) and headed(q) else ""))
    seen = re.sub(r"\{([^}]+)\}", lambda m: names.get(m[1], m[1]), q["picture"]).rstrip(".")
    return f"{look.rstrip('. ')}. One single full-frame drawing, {q.get('shot') or 'medium shot'}. {seen}.{film.manner(p, {})} {f'The light comes {light}; every shadow falls to the other side. ' if light else ''}{'Redraw the people, things and place of the reference pictures in this drawn style, with the same faces, hair and clothes. ' if names else ''}The upper part of the background is calm and simple.{'' if re.search(QUOTED, q["picture"]) else ' All surfaces are plain and unmarked.'}\n" + "\n".join(defs), files


PAINT = ("<Picture 1> is a finished ink drawing. Colour it as a page of a printed colour manga: keep every line, every hatching stroke, every shape and every position of <Picture 1> exactly, the same people and things and nobody else, add only colour under the lines. "
         "Clean flat colours with one crisp shadow tone each and a few soft highlights, natural skin with a little pink on cheeks, ears and finger tips, muted harmonious colours.")


def sent(p, n, q):
    """(text, files) as the model gets them: a new drawing, or a change of a drawn one, with the sheet of everything the change names {in braces}."""
    return film.changed(q["mend"]["text"], refs(p, n, q), film.home(p) / q["mend"]["of"]) if q.get("mend") else prompt(p, n, q)


def headed(q):
    """Is a head seen in this panel?"""
    t = f"{q.get('shot') or ''} {q['picture']}"
    return not NO_HEAD.search(t) or bool(A_HEAD.search(t))


def manner(b):
    if not isinstance(m := b.get("manner") or "", str):
        raise No('book.json: "manner" is one picture, like "refs/pen.png"')
    return m


def paint(p, n, only=None, rest=False, extra=False, why=""):
    """Colour under the picked ink. The order names only who is in the panel: a man named in it who is not drawn was added by the model."""
    b, d, out = book(p), page(p, n), []
    if b["colour"]:
        raise No("this book is drawn in colour: draw is enough")
    if bad := [x for x in lint(p) if x.startswith((f"{n} ", f"{n}:")) or '"colours"' in x]:
        raise No("; ".join(bad))
    c, todo = b.get("colours") or {}, [q for q in panels(d) if only in (None, q["id"])]
    if not todo:
        raise No(f"page {n} has no panel {only}")
    if raw := [q["id"] for q in todo if not q.get("art")]:
        raise No(f"{n}: no picked ink drawing for {', '.join(raw)}: colour comes last")
    if gone := sorted({a for q in todo for a in q.get("assets") or [] if a.startswith("character/") and not c.get(a)}):
        raise No(f"book.json \"colours\" says nothing about {', '.join(gone)}: hair, eyes, each garment, once for the whole book")
    if rest:
        todo = [q for q in todo if not coloured(p, n, q)]
    elif not only and len(todo) > 1:
        todo = todo[:1]
        print(f"only {todo[0]['id']} first: look at it, then manga.py colour {p} {n} --rest")
    for q in todo:
        ink, who = art(p, n, q), [a for a in q.get("assets") or [] if c.get(a)]
        name, side = f"{n}-{q['id']}-colour", "from " + (d.get("light") or "the upper left").removeprefix("from ")
        text = " ".join([PAINT, f"The light comes {side}.", *([c["all"].rstrip(".") + "."] if c.get("all") else []), *(f"{a.split('/')[1].capitalize() if len(who) > 1 else 'The person'}: {c[a].rstrip('.')}." for a in who), *(x.rstrip(".") + "." for x in (d.get("colours"), q.get("colours")) if x)])
        v = max([0, *(int(re.search(r"-v(\d+)", f.name)[1]) for f in (film.home(p) / "panels").glob(f"{name}-v*.*")), *(int(m[1]) for j in render.jobs() if j["project"] == p for x in j["cmd"] if (m := re.search(rf"[\\/]{re.escape(name)}-v(\d+)$", str(x))))]) + 1
        to = film.home(p) / "panels" / f"{name}-v{v}"
        to.parent.mkdir(exist_ok=True)
        to.with_suffix(".txt").write_text(text, "utf-8")
        save(to.with_suffix(".json"), {"of": ink.name})
        w, h = measure(ink)
        out.append((name, v, render.add(["media.py", "image", "make", str(ink), "--text", f"@{to}.txt", "--aspect", f"{w}:{h}", "--mp", "4", "--seed", str(v), "--out", str(to), "--wait", "1800"], p, name, extra=extra, why=why)))
    return out


def measure(f):
    from PIL import Image
    with Image.open(f) as im:
        return im.size


def coloured(p, n, q):
    """The coloured version of the ink that is in the page now: the picked one, else the newest."""
    ink = art(p, n, q)
    if (x := q.get("coloured")) and x.get("of") == (ink.name if ink else "") and (film.home(p) / x["art"]).is_file():
        return film.home(p) / x["art"]
    fs = sorted((film.home(p) / "panels").glob(f"{n}-{q['id']}-colour-v*.png"), key=lambda f: int(re.search(r"-v(\d+)", f.name)[1]), reverse=True)
    return next((f for f in fs if ink and f.with_suffix(".json").is_file() and load(f.with_suffix(".json")).get("of") == ink.name and not film.tune.refusal(f)), None)


ASKED = ["Are these the right people or things, with the face, hair and clothes of their pictures?", "Does it show what the panel's picture text says, hands included?",
         "Is it one drawing in the book's style, without photo parts, foreign colours, letters or inner frames?", "Is there calm room for the bubbles?"]


ASKED_COLOUR = ["Is every line and shape of the ink drawing still there, and nobody and nothing added?", "Has each person and thing the colours of book.json?", "Does it sit with the coloured panels beside it: one light, one palette?"]


def pick_colour(p, n, i, v, seen, by):
    d = page(p, n)
    q, f = next((q for q in panels(d) if f"{q['id']}-colour" == i), None), film.home(p) / "panels" / f"{n}-{i}-v{int(v)}.png"
    if not q or not f.is_file() or not f.with_suffix(".json").is_file():
        raise No(f"no colour drawing {f.name}")
    of = load(f.with_suffix(".json"))["of"]
    if not q.get("art") or Path(q["art"]).name != of:
        raise No(f"{f.name} colours {of}, that is not the ink in the page")
    def drop():   # only what was refused leaves the page
        if (q.get("coloured") or {}).get("art") == f"panels/{f.name}":
            for k in ("coloured", "coloured_seen", "coloured_by"):
                q.pop(k, None)
            save(film.home(p) / "pages" / f"{n}.json", d)
    film.judge(p, f"{n}-{i}", f, ASKED_COLOUR, seen, by, when=False, drop=drop)
    q.update(coloured={"art": f"panels/{f.name}", "of": of}, coloured_seen=seen, coloured_by=by)
    save(film.home(p) / "pages" / f"{n}.json", d)
    film.tune.judged(f, True, by)
    return f


def pick(p, n, i, v, seen, by=""):
    if i.endswith("-colour"):
        return pick_colour(p, n, i, v, seen, by)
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
    q.update(art=f"panels/{f.name}", seen=seen, seen_by=by, of=gate.shown(p, q, gate.PANEL))
    save(film.home(p) / "pages" / f"{n}.json", d)
    film.tune.judged(f, True, by)
    return f


def plan(p, n, name):
    b, f = book(p), film.home(p) / "pages" / f"{n}.json"
    if name not in LAYOUTS:
        raise No(f"no layout {name}: {', '.join(LAYOUTS)}")
    if not re.fullmatch(r"[\w-]+", n):
        raise No("a page name has letters, numbers and - only: 001")
    if f.exists():
        raise No(f"{f.name} exists: change it by hand, or give another page name")
    if (b["format"] == "scroll") != name.startswith("scroll"):
        raise No(f"book.json has format {b['format']}: take a layout " + ("that begins with scroll" if b["format"] == "scroll" else "that does not begin with scroll"))
    rows, k = [], 0
    for h, ws, *more in LAYOUTS[name][1]:
        ps = []
        for w in ws:   # a list: a column with those heights
            for j, hh in enumerate(w[1:] if isinstance(w, list) else [0]):
                k += 1
                ps.append({"id": f"p{k}", **({"under": True} if j else {"w": w[0] if hh else w} if len(ws) > 1 else {}), **({"h": hh} if hh else {}), "shot": "", "assets": [], "picture": "", "words": []})
        rows.append({**({"h": h} if h else {}), **(more[0] if more else {}), "panels": ps})
    f.parent.mkdir(exist_ok=True)
    save(f, {"rows": rows})
    return f, k


# ---- words: balloons, languages
def worded(w, f, q):
    if not isinstance(w, dict) or not isinstance(w.get("text"), str):
        raise No(f"page {f.stem}, panel {q.get('id')}: a bubble has no \"text\"")
    return w


def texts(p):
    """{"001 a 1": the bubble}: every text of the book with its place."""
    return {f"{f.stem} {q.get('id')} {k}": worded(w, f, q) for f in pages(p) for q in panels(load(f)) for k, w in enumerate(q.get("words", []), 1)}


def tongue(p, lang):
    if not re.fullmatch(r"[a-z]{2,3}", lang):
        raise No("the language as two or three letters: en, hi, bn, ja")
    return film.home(p) / "lines" / f"book-{lang}.json"   # lines/<language>.json belongs to film.py


def entry(x, what="it"):
    """One text of the language file: {"from", "to", ...}."""
    if not isinstance(x, dict) or not isinstance(x.get("from"), str) or not isinstance(x.get("to", ""), str):
        raise No(f"the language file: {what} is written {{\"from\": \"...\", \"to\": \"...\"}}")
    return x


def other(p, lang):
    """The list for a translator, kept up to date: (file, texts still open). What was filled in once is never dropped: it follows its bubble, stands beside the new text as "was", or waits under "unused"."""
    import difflib
    spare = []
    def changed(x, text):
        """The entry for a text that is new here; the newest filled-in words beside it, older ones to "unused"."""
        had = [y for y in ({k: v for k, v in x.items() if k != "was"}, x.get("was")) if y and y.get("to")]
        spare.extend(had[1:])
        return {"from": text, "to": "", **({"was": had[0]} if had else {})}
    f = tongue(p, lang)
    old = load(f) if f.is_file() else {}
    unused = old.pop("unused", [])
    old = {i: entry(x, i) for i, x in old.items()}
    now, title = {i: w["text"] for i, w in texts(p).items()}, old.pop("title", {"from": book(p)["title"], "to": ""})
    a, b, new, left = list(old), list(now), {}, {**old, **{f"unused {k}": entry(x, "unused") for k, x in enumerate(unused)}}
    for i, j, n in difflib.SequenceMatcher(None, [old[i]["from"] for i in a], [now[i] for i in b], autojunk=False).get_matching_blocks():   # in the order of the book, so that a text that stands twice keeps each its own words
        for k in range(n):
            new[b[j + k]] = left.pop(a[i + k])
    for i in sorted(b, key=lambda i: now[i] not in [x["from"] for x in left.values()]):   # moved texts first, so that nobody takes their words as "was"
        if i not in new:
            same = [k for k, x in left.items() if x["from"] == now[i]]
            if same and len({left[k].get("to") for k in same}) == 1:   # moved to another place
                new[i] = left.pop(same[0])
            else:
                new[i] = changed(left.pop(i, {}), now[i])
    if title["from"] != book(p)["title"]:
        title = changed(title, book(p)["title"])
    unused = [x for x in [*left.values(), *spare] if x.get("to") or x.get("was")]
    f.parent.mkdir(exist_ok=True)
    save(f, {"title": title, **{i: new[i] for i in b}, **({"unused": unused} if unused else {})})
    kinds = {i: w.get("kind") for i, w in texts(p).items()}
    return f, [i for i, x in (("title", title), *((i, new[i]) for i in b)) if not x.get("to") and kinds.get(i) != "sfx"]


def said_in(p, n, d, lang):
    """The page with the words of another language. A sound word without a translation stays."""
    f = tongue(p, lang)
    if not f.is_file():
        raise No(f"no lines/{f.name}: manga.py words {p} {lang}")
    t = load(f)
    for q in panels(d):
        for k, w in enumerate(q.get("words", []), 1):
            x = t.get(f"{n} {q.get('id')} {k}")
            if x is None or entry(x, f"{n} {q.get('id')} {k}")["from"] != w.get("text"):
                raise No(f"lines/{f.name} does not know '{w.get('text')}' on page {n}: manga.py words {p} {lang}")
            if not str(x.get("to") or "").strip():
                if w.get("kind") == "sfx":
                    continue
                raise No(f"lines/{f.name}: '{w['text']}' on page {n} has no \"to\"")
            if not isinstance(x.get("size", 34), (int, float)) or x.get("size", 34) < SMALLEST:
                raise No(f"lines/{f.name}: '{x['to'][:20]}': size {x['size']}, {SMALLEST} is the smallest that is readable on a phone")
            if "at" in x and not (isinstance(x["at"], list) and len(x["at"]) == 2 and all(isinstance(v, (int, float)) and 0 <= v <= 1 for v in x["at"])):
                raise No(f"lines/{f.name}: '{x['to'][:20]}': at is [across, down], each 0 to 1")
            if len(x["to"].split()) > 25:
                raise No(f"lines/{f.name}: '{x['to'][:20]}...' has more than 25 words, too many for a bubble")
            w.update({"text": x["to"], **{a: x[a] for a in ("size", "at") if a in x}})
    return d


def number(p, n, d):
    """The page number, or None: off, a scroll, a page that says "number": false, or one whose last row fills the paper's edge."""
    b = book(p)
    if b.get("numbers") in (None, "") or b["numbers"] is False or b["format"] == "scroll" or d.get("number") is False or d["rows"][-1].get("bleed") is True or "bottom" in str(d["rows"][-1].get("bleed")):
        return None
    first = 1 if b["numbers"] is True else int(b["numbers"])
    before = pages(p)
    return first + sum(2 if load(f).get("spread") else 1 for f in before[:[f.stem for f in before].index(n)])


# ---- page: set, screened, built
def draw(p, n, only=None, seed=None, extra=False, rest=False, why=""):
    if bad := [x for x in lint(p) if x.startswith(f"{n}")]:
        raise No("; ".join(bad))
    grade.before_panel(film.home(p), n, sorted({a for q in panels(page(p, n)) for a in q.get("assets") or []}))
    d, out = film.home(p) / "panels", []
    todo = [(q, bx) for q, bx in boxes(book(p), page(p, n)) if only in (None, q["id"])]
    if not todo:
        raise No(f"page {n} has no panel {only}")
    if rest:
        todo = [(q, bx) for q, bx in todo if not arts(p, n, q["id"])]
    elif not only and len(todo) > 1:   # one wrong reference once spoiled eight panels
        todo = todo[:1]
        print(f"only {todo[0][0]['id']} first: look at it, then manga.py draw {p} {n} --rest")
    if grade.on(film.home(p)):
        grade.ordered(p, n, [q["id"] for q, _ in todo])
    d.mkdir(exist_ok=True)
    for q, (_, _, w, h) in todo:
        name = f"{n}-{q['id']}"
        film.asked(p, name)
        text, files = sent(p, n, q)
        used = [int(m[1]) for j in render.jobs() if j["project"] == p for c in j["cmd"] if (m := re.search(rf"[\\/]{re.escape(name)}-v(\d+)$", str(c)))]
        v = max([0, *used, *(int(re.search(r"-v(\d+)", f.name)[1]) for f in arts(p, n, q["id"]))]) + 1
        t = d / f"{name}-v{v}.txt"
        t.write_text(text, "utf-8")
        out.append((name, v, render.add(["media.py", "image", *(["edit", *map(str, files), "--text", f"@{t}", "--hold"] if q.get("mend") else ["make", *map(str, files), "--text", f"@{t}", "--aspect", f"{w}:{h}", "--mp", "4"]), "--seed", str(v if seed is None else seed), "--out", str(d / f"{name}-v{v}"), "--wait", "1800"], p, name, extra=extra, why=why)))
    return out


def chrome(*a, scale=1):
    exe = next((b for b in BROWSERS if Path(b).exists()), None) or shutil.which("chrome") or shutil.which("msedge")
    if not exe:
        raise No("no Chrome or Edge found: it sets the words")
    for wait in (40, 90, 240):   # with ten browsers at once one hung for ever; on a full PC a healthy one takes minutes
        try:
            return browse(exe, a, scale, wait)
        except subprocess.TimeoutExpired:
            if wait == 240:
                raise No("the browser did not answer three times: is the PC very busy? Try again") from None


def browse(exe, a, scale, wait):
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
        r = subprocess.run([exe, "--headless=new", "--disable-gpu", "--no-first-run", "--hide-scrollbars", f"--force-device-scale-factor={scale}", "--allow-file-access-from-files", "--virtual-time-budget=8000", f"--user-data-dir={t}", *a], capture_output=True, timeout=wait)
    return r.stdout.decode("utf-8", "replace")


def loose(ink, under, paper, scale):
    """The loose dots at the end of a fading line: tiny, pale, and close to the pale end of a long line. Stipple, hatching, small print and all that is dark on its own ground stay."""
    import cv2
    import numpy as np
    n, label, stats, _ = cv2.connectedComponentsWithStats((ink > 0.02).astype(np.uint8), connectivity=8)
    box = lambda k: np.ones((int(k) | 1,) * 2, np.uint8)
    pale = (label > 0) & (cv2.dilate(under, box(4 * scale)) < 0.5 * 255 * paper)
    deep = np.zeros(n, bool)
    deep[np.unique(label[(label > 0) & ~pale])] = True
    tiny = (stats[:, cv2.CC_STAT_AREA] < 24 * scale * scale) & ~deep
    long = np.maximum(stats[:, cv2.CC_STAT_WIDTH], stats[:, cv2.CC_STAT_HEIGHT]) > 30 * scale
    tiny[0] = long[0] = False
    m, group = cv2.connectedComponents(cv2.dilate(((tiny | long)[label] & pale).astype(np.uint8), box(8 * scale)))
    ends = np.zeros(m, bool)
    ends[np.unique(group[long[label] & pale])] = True   # the chain hangs on the pale end of a line
    ends[0] = False
    return tiny[label] & ends[group]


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
    dot, steps, o = t.get("dot", 4) * scale, t.get("steps", 5), np.radians(t.get("angle", 45))
    box = lambda n: np.ones((int(n), int(n)), np.uint8)
    fine = g.astype(np.float32) / 255
    # two layers as in print: the ink, sharp and whole, and under it the grey, which never sees the ink
    paper = cv2.dilate(cv2.morphologyEx(g, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (int(8 * scale) + 1,) * 2)), box(3 * scale + 1)).astype(np.float32) / 255
    ink = np.maximum(np.clip((0.45 * paper + 0.08 - fine) / 0.16, 0, 1), np.clip((0.16 - fine) / 0.08, 0, 1))
    under = cv2.subtract(cv2.morphologyEx(g, cv2.MORPH_CLOSE, box(2 * scale + 3)), g)   # what is thin
    beside = cv2.dilate((ink > 0.5).astype(np.uint8), box(6 * scale + 1)) > 0
    thin = cv2.dilate((under > np.where(beside, 70, 36)).astype(np.uint8), box(3)) > 0   # a pale thin line is ink too, a pale sliver beside a dark line is tone
    depth = np.maximum(cv2.dilate(under, box(2 * scale + 3)), 36).astype(np.float32)
    ink = np.maximum(ink, np.where(thin, np.clip((under / depth - 0.35) / 0.3, 0, 1), 0))
    ink = np.where(loose(ink, under, paper, scale), 0, ink)
    clean = cv2.erode((ink < 0.02).astype(np.uint8), box(2 * scale + 1)).astype(np.float32)   # grey is measured only where no pen was near
    size_ = (int(5 * scale) * 2 + 1,) * 2
    much = cv2.blur(clean, size_)
    base = np.where((clean > 0) | (paper < 0.6), cv2.medianBlur(g, 5).astype(np.float32) / 255, np.where(much > 0.004, cv2.blur(fine * clean, size_) / np.maximum(much, 0.004), 1))
    Y, X = np.mgrid[0:g.shape[0] * 2, 0:g.shape[1] * 2].astype(np.float32) / 2   # twice as fine, then halved: round dots with soft edges
    s = (np.cos(2 * np.pi * (X * np.cos(o) + Y * np.sin(o)) / dot) + np.cos(2 * np.pi * (Y * np.cos(o) - X * np.sin(o)) / dot)) / 4 + 0.5
    level = np.sort(s[:400, :400].ravel())
    count = np.convolve(np.bincount((base[clean > 0] * 255).astype(np.uint8), minlength=256), np.array([1, 2, 3, 2, 1]) / 9, "same") if clean.any() else np.zeros(256)
    peaks = [v for v in range(12, 238) if count[v] > 0.003 * clean.sum() and count[v] == count[v - 5:v + 6].max() and count[v] > 2 * count[v - 12:v + 13].min()]
    peaks = [v for v in peaks if not any(abs(v - w) < 10 and (count[w], w) > (count[v], v) for w in peaks)]   # one grain of noise has several tips
    if peaks:   # a flat grey stays one grey: what lies round a peak goes with it, or it falls into patches between two steps
        near = np.array(peaks, np.float32)[np.abs(np.arange(256)[:, None] - np.array(peaks)[None]).argmin(1)][(base * 255).astype(np.uint8)] / 255
        off = (base - near) * 255
        base = np.where(np.abs(off) < 14, near, np.where(np.abs(off) < 28, near + (off - 14 * np.sign(off)) * 2 / 255, base)).astype(np.float32)   # without a jump at its rim
    calm = cv2.blur(base, (int(12 * scale) | 1,) * 2)
    even = (np.abs(base - calm) < 0.05) & (clean > 0)
    dark = 1 - np.where(even, calm, base) if peaks else np.round((1 - base) * steps) / steps   # flat greys were made one above; a glow or a rounded form runs on without steps, or rings appear
    cut = np.interp(1 - dark, np.linspace(0, 1, len(level)), level)   # so many dots that the area is as dark as the grey was
    dots = s > cv2.resize(cut.astype(np.float32), (g.shape[1] * 2, g.shape[0] * 2), interpolation=cv2.INTER_NEAREST)
    white = 1 - cv2.resize(dots.astype(np.float32), (g.shape[1], g.shape[0]), interpolation=cv2.INTER_AREA)
    white[base > 0.96] = 1
    over = cv2.subtract(g, cv2.morphologyEx(g, cv2.MORPH_OPEN, box(2 * scale + 3))) > 30   # rain, shine and speed lines on grey
    white = np.maximum(white, np.where(over, np.clip((fine - base - 0.12) / 0.18, 0, 1), 0))
    done = Image.fromarray((np.minimum(white, 1 - ink) * 255).astype(np.uint8))
    if clear:
        done.putalpha(clear.resize(done.size, Image.LANCZOS))
    done.save(out)
    return out


def own_fonts(h):
    """The fonts of the production, inside the page itself: nothing has to be installed."""
    from PIL import ImageFont
    out = []
    for f in sorted(x for x in (h / "fonts").glob("*") if x.suffix.lower() in (".ttf", ".otf")):
        try:
            family, style = ImageFont.truetype(str(f), 20).getname()
        except OSError:
            raise No(f"fonts/{f.name} is no font that can be read") from None
        out.append(f"@font-face{{font-family:'{re.sub(r'[^\w -]', '', family)}';font-style:{'italic' if 'italic' in (style or '').lower() else 'normal'};font-weight:{'700' if 'bold' in (style or '').lower() else '400'};src:url(data:font/{f.suffix[1:].lower()};base64,{base64.b64encode(f.read_bytes()).decode()})}}")
    return "".join(out)


def build(p, n, lang=None, colour=False):
    b, d, h = book(p), page(p, n), film.home(p)
    if colour:
        if b["colour"]:
            raise No("this book is in colour already: page without --colour")
        b = {**b, "colour": True}
    if lang:
        d = said_in(p, n, d, lang)
    name = (f"{n}.{lang}" if lang else n) + (".colour" if colour else "")
    (h / "out").mkdir(exist_ok=True)
    data, faults, W, H = [], [], across(b, d), tall(b, d)
    if H * b["scale"] > TALLEST:
        raise No(f"{n}: {H * b['scale']} pixels high, more than {TALLEST}: split it into two files")
    for q, bx, poly in shapes(b, d):
        if any(not isinstance(w.get("text"), str) or not w["text"].strip() for w in q.get("words", [])):
            raise No(f"{n} {q.get('id')}: a bubble without text")
        f = art(p, n, q)
        if not f:
            faults.append(f"{q['id']}: no art yet, drawn as a box")
        elif q.get("heads_art") and (h / q["heads_art"]).resolve() != f.resolve():
            faults.append(f"{q['id']}: its heads were measured in another drawing: manga.py heads {p} {n} {q['id']}, or measure them and put the drawing's name into \"heads_art\"")
        elif b.get("tone") and not b["colour"]:
            (h / "out" / "tone").mkdir(exist_ok=True)
            f = screened(f, h / "out" / "tone" / f"{n}-{q['id']}.png", bx[2], bx[3], q.get("focus", [0.5, 0.5]), b["tone"], b["scale"])
        if colour and f:
            f = coloured(p, n, q) or f
            if "-colour-v" not in f.name:
                faults.append(f"{q['id']}: no colour for this ink drawing yet: manga.py colour {p} {n} {q['id']}")
            if q.get("front"):
                faults.append(f"{q['id']}: \"front\" is cut from the ink: cut it anew from {f.name} for the colour page")
        front = h / q["front"] if q.get("front") else None
        if front and front.is_file() and b.get("tone") and not b["colour"]:
            (h / "out" / "tone").mkdir(exist_ok=True)
            front = screened(front, h / "out" / "tone" / f"{n}-{q['id']}-front.png", bx[2], bx[3], q.get("focus", [0.5, 0.5]), b["tone"], b["scale"])
        data.append({"id": q["id"], "box": bx, "poly": poly, "src": f.as_uri() if f else None, "front": front.as_uri() if front and front.is_file() else None, "inset": "box" in q, "border": q.get("border", True), "effects": q.get("effects", []),
                     "focus": q.get("focus", [0.5, 0.5]), "heads": q.get("heads"), "shot": q.get("shot"), "picture": q.get("picture", ""),
                     "words": [{"kind": "speech", "size": {"sfx": 90, "title": 150}.get(w.get("kind"), 34), **w} for w in q.get("words", [])]})
    face = lambda x: re.sub(r"[^\w \-]", "", x)
    look = {"hand": False, "border": 5, "bubble": 4, "weight": 600, "lead": 1.28, "slant": False, **(b.get("look") or {})}
    page_html, png = h / "out" / f"{name}.html", h / "out" / f"{name}.png"
    t = Path(__file__).with_name("manga_page.html").read_text("utf-8")
    for k, v in {"FACES": own_fonts(h), "WEIGHT": look["weight"], "LEAD": look["lead"], "SLANT": "italic" if look["slant"] else "normal", "W": W, "H": H, "PAPER": b["paper"], "FONT": f"'{face(b['font'])}'", "GREY": "" if b["colour"] or b.get("tone") else "filter:grayscale(1) contrast(1.08)",
                 "DATA": json.dumps({"look": look, "rtl": b["direction"] == "rtl", "fonts": {k: face(v) for k, v in (b.get("fonts") or {}).items()}, "number": (no := number(p, n, d)), "fold": FOLD if d.get("spread") else 0, "panels": data}, ensure_ascii=False).replace("<", "\\u003c")}.items():   # the words come last: an @ in them stays theirs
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
    save(h / "out" / f"{name}.faults.json", faults)
    save(h / "out" / f"{name}.place.json", {"width": W, "height": H, "number": no, "words": said["words"], "panels": [[q["id"], bx] for q, bx, _ in shapes(b, d)]})
    return png, faults


# ---- out: slices, reel, book
def ready(p, lang=None, colour=False):
    """The finished pages, or why they are not."""
    b, h, fs = book(p), film.home(p), pages(p)
    end = (f".{lang}" if lang else "") + (".colour" if colour else "")
    pics = [h / "out" / f"{f.stem}{end}.png" for f in fs]
    if lang and not tongue(p, lang).is_file():
        raise No(f"no lines/{tongue(p, lang).name}: manga.py words {p} {lang}")
    newest = max(x.stat().st_mtime for x in (h / "book.json", *([tongue(p, lang)] if lang else [])))
    if gone := [f.stem for f, x in zip(fs, pics) if not x.exists() or x.stat().st_mtime < max(f.stat().st_mtime, newest) or load(h / "out" / f"{f.stem}{end}.place.json").get("number") != number(p, f.stem, load(f))]:
        raise No(f"pages not built, or older than their file, their words, their number or book.json (manga.py page{' --lang ' + lang if lang else ''}{' --colour' if colour else ''}): {', '.join(gone)}")
    if not pics:
        raise No("no pages")
    if open_ := [f"{f.stem} {q['id']}" for f in pages(p) for q in panels(load(f)) if not q.get("art")]:
        raise No(f"panels nobody picked: {', '.join(open_)}. manga.py pick")
    if colour:
        for f, x in zip(fs, pics):
            for q in panels(load(f)):
                if not q.get("coloured"):
                    raise No(f"{f.stem} {q['id']}: nobody picked its colour: manga.py pick {p} {f.stem} {q['id']}-colour <n>")
                if not (c := coloured(p, f.stem, q)) or q["coloured"]["art"] != f"panels/{c.name}" or c.stat().st_mtime > x.stat().st_mtime:
                    raise No(f"{f.stem} {q['id']}: its colour is newer than the page, or of another ink drawing: manga.py page {p} {f.stem} --colour")
    if bad := [f"{f.stem}: {x}" for f in fs if (y := h / "out" / f"{f.stem}{end}.faults.json").exists() for x in load(y)]:
        raise No("faults on the pages: " + "; ".join(bad[:6]))
    return b, h, fs, pics


def slices(p, wide=800, most=1280, lang=None):
    """WEBTOON's limits: 800 wide, 1280 high, 2 MB a picture, 100 pictures and 20 MB an episode."""
    import numpy as np
    from PIL import Image
    b, h, fs, pics = ready(p, lang)
    end = f".{lang}" if lang else ""
    if b["format"] != "scroll":
        raise No("book.json has \"format\": \"page\": slices are for a scroll")
    d = h / "out" / f"scroll{end}"
    d.mkdir(exist_ok=True)
    for f in d.glob("*.jpg"):
        patient(lambda: f.unlink(missing_ok=True))
    out, notes = [], []
    for f, x in zip(fs, pics):
        im = Image.open(x).convert("RGB")
        k = wide / im.width
        im = im.resize((wide, round(im.height * k)), Image.LANCZOS)
        a, place = np.asarray(im, np.int16), load(h / "out" / f"{f.stem}{end}.place.json")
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
            clips.append({"shot": f"{f.stem}-{i}", "file": f"out/reel/{o.name}", "seconds": round(max(min(9.0, 1.6 + 0.38 * len(said[i].split())), min(14.0, 1.0 + words.need(said[i]))), 2), "fit": "blur", "move": {"from": [0.5, 0.5, 1], "to": [0.5, 0.5, 1.05]}})
    save(h / "reel.json", {"size": "768x1344", "clips": clips, "sounds": [], "captions": "none", "open": 0.3, "close": 0.5})
    return h / "reel.json", sum(c["seconds"] for c in clips)


def bind(p, lang=None, colour=False):
    from PIL import Image
    b, h, fs, pics = ready(p, lang, colour)
    title, tag = b["title"], (f"{p}.{lang}" if lang else p) + (".colour" if colour else "")
    if lang:
        x = entry(load(tongue(p, lang)).get("title"), "title")
        if x["from"] != title:
            raise No(f"the title has changed: manga.py words {p} {lang}")
        title = x.get("to") or title
    ims = []
    for f, x in zip(fs, pics):
        im = Image.open(x).convert("RGB")
        if load(f).get("spread"):   # two pages, the one that is read first comes first
            m = im.width // 2
            ims += [im.crop((0, 0, m, im.height)), im.crop((m, 0, im.width, im.height))][::-1 if b["direction"] == "rtl" else 1]
        else:
            ims.append(im)
    pdf, cbz = h / "out" / f"{tag}.pdf", h / "out" / f"{tag}.cbz"
    ims[0].save(pdf, save_all=True, append_images=ims[1:], quality=95, subsampling=0, resolution=b["width"] * b["scale"] / b.get("inches", 7.17))   # B5 is 7.17 inches wide
    from xml.sax.saxutils import escape
    with zipfile.ZipFile(cbz, "w") as z:
        for i, im in enumerate(ims, 1):
            with z.open(f"{i:03d}.png", "w") as x:
                im.save(x, "PNG")
        z.writestr("ComicInfo.xml", f'<?xml version="1.0" encoding="utf-8"?><ComicInfo><Title>{escape(title)}</Title><LanguageISO>{escape(str(lang or b.get("language") or ""))}</LanguageISO><PageCount>{len(ims)}</PageCount><Manga>{"YesAndRightToLeft" if b["direction"] == "rtl" else "No"}</Manga></ComicInfo>')
    return pdf, cbz


# ---- command line: verbs
def main(a):
    seed = int(a[a.index("--seed") + 1]) if "--seed" in a[:-1] else None
    why = a[a.index("--why") + 1] if "--why" in a[:-1] else ""
    r = [x for i, x in enumerate(a) if not x.startswith("--") and (i == 0 or a[i - 1] not in ("--seed", "--why", "--by", "--owner-said", "--order", "--lang"))]
    lang = a[a.index("--lang") + 1] if "--lang" in a[:-1] else None
    if "--lang" in a and (not lang or r[:1] not in (["page"], ["book"], ["slices"])):
        raise No("--lang <language> goes with page, book and slices")
    colour = "--colour" in a
    if colour and r[:1] not in (["page"], ["book"]):
        raise No("--colour goes with page and book; the colours are made by: manga.py colour <project> <page>")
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
    elif len(r) in (3, 4) and r[0] == "order":
        for q, (_, _, w, h) in boxes(book(r[1]), page(r[1], r[2])):
            if len(r) == 3 or q["id"] == r[3]:
                try:
                    t, fs = sent(r[1], r[2], q)
                except No as e:   # the others can be read all the same
                    print(f"== {q['id']}: NOT COMPLETE: {e}")
                    continue
                print(f"== {q['id']}, {w} x {h}, " + (grade.unread(r[1], r[2], q["id"]) or "passed"), t, *(f"<Picture {k}> {f}" for k, f in enumerate(fs, 1)), "words on it: " + (" | ".join(x["text"] for x in q.get("words", [])) or "none"), sep="\n")
    elif len(r) in (3, 4) and r[0] == "colour":
        for name, v, j in paint(r[1], r[2], r[3] if len(r) == 4 else None, "--rest" in a, "--extra" in a, why):
            print(f"job {j}: {name} version {v}")
        print(f"render.py start, then manga.py page {r[1]} {r[2]} --colour")
    elif len(r) == 6 and r[0] == "pick":
        print(pick(*r[1:], by=film.signed(a, r[5])))
    elif len(r) in (2, 3) and r[0] == "page":
        code = 0
        for n in [r[2]] if len(r) == 3 else [f.stem for f in pages(r[1])]:
            f, bad = build(r[1], n, lang, colour)
            print(f, *(f" FAULT {x}" for x in bad), sep="\n")
            code = code or int(bool(bad))
        return code
    elif len(r) in (3, 4) and r[0] == "heads":
        out, bad = heads(r[1], r[2], r[3] if len(r) == 4 else None, [x.strip() for x in a[a.index("--order") + 1].split(",")] if "--order" in a[:-1] else (), "--again" in a)
        print(*out, sep="\n")
        return int(bool(bad))
    elif len(r) == 2 and r[0] == "slices":
        out, notes = slices(r[1], lang=lang)
        print(f"{len(out)} pictures: {out[0]} ...", *notes, sep="\n")
    elif len(r) == 2 and r[0] == "reel":
        f, sec = reel(r[1])
        print(f"{f}: {sec:.0f} s. Add music to \"sounds\", then film.py cut {r[1]} reel")
    elif len(r) == 2 and r[0] == "book":
        print(*bind(r[1], lang, colour), *(f"OPEN {x}" for x in gate.points(r[1])), f"Then: picky reads all of it, gate.py verdict {r[1]} {r[1]}{chr(46) + lang if lang else str()}{chr(46) + "colour" if colour else str()}.pdf, gate.py release", sep="\n")
    elif r == ["plan"]:
        print(*(f"{k:12} {u}: " + " / ".join(" ".join(f"{w[0]:g}(" + " over ".join(f"{z:g}" for z in w[1:]) + ")" if isinstance(w, list) else f"{w:g}" for w in x[1]) for x in v) for k, (u, v) in LAYOUTS.items()), sep="\n")
    elif len(r) == 4 and r[0] == "plan":
        f, k = plan(*r[1:])
        print(f"{f}: {k} panels. Fill in shot, assets, picture and words, then manga.py lint {r[1]}")
    elif len(r) == 3 and r[0] == "words":
        f, left = other(r[1], r[2])
        print(f"{f}: " + (f"{len(left)} texts have no \"to\": {', '.join(left[:12])}{' ...' if len(left) > 12 else ''}" if left else f"complete: manga.py page {r[1]} --lang {r[2]}"))
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    try:
        import owner
        sys.exit(main(crew_args(owner.enter("manga.py", sys.argv[1:]))))
    except (No, EngineError) as e:
        import learn
        learn.refused(e)
        sys.exit(1)
