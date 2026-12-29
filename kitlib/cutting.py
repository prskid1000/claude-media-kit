"""cutting: everything edit.json can say. film.py cut builds it; this file knows how. Times are seconds, sounds and titles in film time.
Usage: python -X utf8 cutting.py check <project> [<name>]     faults in edit.json (or <name>.json) and the times where each clip starts, before anything is built
       python -X utf8 cutting.py follow <take> --what "woman in green" [--shape 9:16] [--every 1]     where the person stands, second by second, as a "center" for a narrower cut. Uses the GPU for some seconds a picture
edit.json: {"size":"1344x768","clips":[...],"sounds":[...],"titles":[...],"captions":"file","look":{...}}
clip: {"shot","file","from","to"}  a take; or {"file":"stills/x.png","seconds":3,"move":"push"}  a picture; or {"card":"#000000","seconds":2}  a plain card for a title
   center 0 left to 1 right, or [[second in the take, center], ...] that moves along; middle 0 top to 1 bottom: what stays when the shape differs; or "fit": "blur" | "black": the whole picture, the rest filled
   move: push, pull, left, right, up, down, still; or {"from":[x,y,zoom],"to":[x,y,zoom],"ease":true}, x and y the middle of what is seen, 0 to 1, zoom from 1. For takes too
   layers: [{"file":"back.png","move":"left"},{"file":"figure.png","move":"still"}] in place of file: cut-outs over a background, each with its own move and "seconds" for all (depth in a drawn scene; near things move more)
   every 2 or 3: a new picture only every second or third frame, as drawn animation does
   speed 0.25 to 4 (0.5 = slow motion, twice as long in the film)
   db: loudness of the take's own sound; early, late: its sound starts before its picture or goes on after it (J and L cut)
   into: how the next clip comes: dissolve, dip (through black), white, wipe, slide, zoom; into_s 0.5. The film gets no shorter: half of it is taken from beyond each cut, so the takes need that much more
   look: as below, only this clip; match false: keeps its own colours
sound: {"file","at","db","text","from","seconds","in","out","loop_to","duck","beat","part"}  part: voice, music or effects, for the separate tracks of film.py deliver (else: text is voice, duck or beat is music, the rest effects); beat true: beats.py snap cuts to this music; text: words spoken in it, for captions; in, out: fades; duck -10: that much quieter while someone speaks
title: {"kind":"title|top|lower|credits","text","small","at","to","how":"fade|none|roll","color","scale","font"}  credits: "lines":[["Story","Name"],...]
overlay: {"file","at","to","box":[x,y,w],"from":0,"h":0.5,"clear":1,"round":0,"how":"fade|none"}  in "overlays":[...]: a picture or clip on top of the film: a logo, picture in picture, half of a split screen. x, y (left top) and w (width) as shares of the frame, h too when it is cropped to a shape; its sound is off (lay it in "sounds"); clear 0 to 1; round: corners as a share of its height
captions: file (beside the film), burn or plain (whole sentences), pop, one, sing (words light up when spoken), none. caption_up share of the height, caption_color, caption_scale, caption_font
silent: true: this film is meant to have no sound.   open, close: seconds of fade from and to black.   match_to: "s01": every clip gets the colours of this one
look: a name (film, warm, cool, night, faded, soft, noir) or {"light","contrast","color","warmth","black","grain","vignette","glow"}  film: colour, black and grain between our raw takes and real films; black: how far the deepest black is lifted, 0 to 0.1; light, warmth -1 to 1; contrast, color around 1; grain, vignette, glow 0 to 1
Exit codes: 0 ok, 1 refused, 2 usage.
Sections: L45-98 basics · L99-243 faults · L244-297 picture · L298-337 shape · L338-543 build · L544-620 joins · L621-650 command line"""
import re, subprocess, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import conf, media, words   # noqa: E402
from lib import No, load, talk, views   # noqa: E402

R = 24   # pictures a second, as the video model makes them
STILL = (".png", ".jpg", ".jpeg", ".webp")
INTO = {"dissolve": "fade", "dip": "fadeblack", "white": "fadewhite", "wipe": "wipeleft", "slide": "slideleft", "zoom": "zoomin"}
MOVES = {"push": ((.5, .5, 1), (.5, .5, 1.12)), "pull": ((.5, .5, 1.12), (.5, .5, 1)), "left": ((1, .5, 1.12), (0, .5, 1.12)), "right": ((0, .5, 1.12), (1, .5, 1.12)),
         "up": ((.5, 1, 1.12), (.5, 0, 1.12)), "down": ((.5, 0, 1.12), (.5, 1, 1.12)), "still": None}
LOOKS = {"film": {"color": 0.7, "contrast": 0.95, "light": -0.06, "black": 0.022, "grain": 0.12, "vignette": 0.12}, "warm": {"warmth": 0.35, "color": 1.05, "contrast": 1.04}, "cool": {"warmth": -0.35, "color": 0.95, "contrast": 1.04}, "night": {"warmth": -0.45, "light": -0.25, "color": 0.8, "contrast": 1.08, "vignette": 0.4},
         "faded": {"contrast": 0.88, "color": 0.8, "light": 0.08, "grain": 0.3}, "soft": {"glow": 0.5, "contrast": 0.95, "warmth": 0.12}, "noir": {"color": 0, "contrast": 1.25, "grain": 0.4, "vignette": 0.5}}
RANGE = {"black": (0, 0.1), "light": (-1, 1), "contrast": (0.3, 2), "color": (0, 2.5), "warmth": (-1, 1), "grain": (0, 1), "vignette": (0, 1), "glow": (0, 1)}
CLIP = {"layers", "every", "shot", "file", "from", "to", "card", "seconds", "center", "middle", "fit", "move", "speed", "db", "early", "late", "into", "into_s", "look", "match", "note"}
SOUND = {"file", "at", "db", "beat", "text", "from", "seconds", "in", "out", "loop_to", "duck", "part", "note"}
PARTS = ("voice", "music", "effects")
TITLE = {"kind", "text", "small", "at", "to", "how", "color", "scale", "font", "lines", "note"}
TOP = {"size", "clips", "sounds", "titles", "captions", "caption_up", "caption_color", "caption_scale", "caption_font", "open", "close", "match_to", "look", "joined", "silent", "overlays", "note"}
OVER = {"file", "at", "to", "box", "from", "h", "clear", "round", "how", "note"}


# ---- basics: boxes, layers, lengths
def boxes(m):
    return isinstance(m, dict) and all(isinstance(m.get(k), list) and len(m[k]) == 3 and m[k][2] >= 1 and 0 <= m[k][0] <= 1 and 0 <= m[k][1] <= 1 for k in ("from", "to"))


def layer(h, l):
    """What is wrong with one layer, or None."""
    if not isinstance(l, dict):
        return "written {\"file\": ..., \"move\": ...}"
    m = l.get("move", "still")
    if not l.get("file") or not (h / l["file"]).is_file():
        return f"no file {l.get('file')}"
    if Path(l["file"]).suffix.lower() not in STILL:
        return f"{l['file']} is no picture: a layer is a still"
    if not (boxes(m) if isinstance(m, dict) else m in MOVES):
        return "move: " + ", ".join(MOVES) + ", or from and to as [x, y, zoom], zoom from 1"


def is_still(c):
    return bool(c.get("layers")) or bool(c.get("file")) and Path(c["file"]).suffix.lower() in STILL


def length(c):
    """How long the clip is in the film."""
    if c.get("card") or is_still(c):
        return round(float(c.get("seconds", 0)) * R) / R
    return round((c["to"] - c["from"]) / c.get("speed", 1) * R) / R


def starts(e):
    out, t = [], 0.0
    for c in e["clips"]:
        out.append(round(t, 3))
        t += length(c)
    return out, round(t, 3)


def over(c):
    """Half of the change into the next clip, in whole pictures."""
    return max(1, round(float(c.get("into_s", 0.5)) * R / 2)) / R if c.get("into") else 0.0


def look_of(x):
    if isinstance(x, str):
        if x not in LOOKS:
            raise No(f"no look {x}: {', '.join(LOOKS)}")
        return LOOKS[x]
    x = x or {}
    for k, v in x.items():
        if k not in RANGE or not isinstance(v, (int, float)) or not RANGE[k][0] <= v <= RANGE[k][1]:
            raise No(f"look: {k} {v}: " + ", ".join(f"{n} {a} to {b}" for n, (a, b) in RANGE.items()))
    return x


# ---- faults: what is wrong in edit.json
def faults(h, e):
    """Everything that would stop the cut or spoil it, before the slow part."""
    out, cl = [], e.get("clips") or []
    if not cl:
        return ["no clips"]
    if not re.fullmatch(r"\d+x\d+", str(e.get("size"))) or any(int(x) % 2 for x in e["size"].split("x")):
        return ["size like 1344x768, both even"]
    w, hh = (int(x) for x in e["size"].split("x"))
    out += [f"unknown word {k}" for k in sorted(set(e) - TOP)]
    if e.get("captions", "file") not in ("file", "burn", "none", *words.STYLES):
        out.append(f"captions {e['captions']}: file, burn, none, {', '.join(words.STYLES)}")
    if e.get("match_to") and e["match_to"] not in [c.get("shot") for c in cl if c.get("file")]:
        out.append(f"match_to {e['match_to']}: no take or picture with that shot name")
    good = []
    for i, c in enumerate(cl):
        n = f"clip {i + 1} {c.get('shot') or c.get('file') or 'card'}"
        out += [f"{n}: unknown word {k}" for k in sorted(set(c) - CLIP)]
        still = is_still(c) or bool(c.get("card"))
        if still and not (isinstance(c.get("seconds"), (int, float)) and 0.1 <= c["seconds"] <= 900):
            out.append(f"{n}: \"seconds\" is missing, or not between 0.1 and 900")
            continue
        if not still and not (isinstance(c.get("from"), (int, float)) and isinstance(c.get("to"), (int, float)) and 0 <= c["from"] < c["to"]):
            out.append(f"{n}: from before to")
            continue
        if not 0.25 <= c.get("speed", 1) <= 4:
            out.append(f"{n}: speed 0.25 to 4")
            continue
        if c.get("into") and c["into"] not in INTO:
            out.append(f"{n}: into {c['into']}: {', '.join(INTO)}")
        if c.get("into") and i == len(cl) - 1:
            out.append(f"{n}: nothing comes after it: use \"close\"")
        if c.get("fit") not in (None, "blur", "black"):
            out.append(f"{n}: fit blur or black")
        if isinstance(m := c.get("move"), str) and m not in MOVES:
            out.append(f"{n}: move {m}: {', '.join(MOVES)}")
        elif isinstance(m, dict) and not boxes(m):
            out.append(f"{n}: move from and to are [x, y, zoom], zoom from 1")
        if c.get("card"):
            if not re.fullmatch(r"#[0-9a-fA-F]{6}", c["card"]):
                out.append(f"{n}: card is a colour like #000000")
        elif c.get("layers"):
            if bad := [f"{n}: layer {k + 1}: {x}" for k, l in enumerate(c["layers"]) if (x := layer(h, l))]:
                out += bad
                continue
            if c.get("file") or c.get("move"):
                out.append(f"{n}: layers have their own file and move")
        elif not (h / c.get("file", "-")).is_file():
            out.append(f"{n}: no file {c.get('file')}")
            continue
        if c.get("every", 1) not in (1, 2, 3, 4):
            out.append(f"{n}: every 1 to 4")
        if isinstance(z := c.get("center"), list) and not (z and all(isinstance(p, list) and len(p) == 2 and 0 <= p[1] <= 1 for p in z) and all(p[0] < q[0] for p, q in zip(z, z[1:]))):
            out.append(f"{n}: center is a number 0 to 1, or [[second, 0 to 1], ...] in order")
        try:
            look_of(c.get("look"))
        except No as x:
            out.append(f"{n}: {x}")
        good.append(i)
    try:
        look_of(e.get("look"))
    except No as x:
        out.append(str(x))
    if len(good) < len(cl):
        return out
    total_ = starts(e)[1]
    for k, o in enumerate(e.get("overlays") or []):
        n = f"overlay {k + 1}"
        if not isinstance(o, dict):
            out.append(f"{n}: written {{\"file\", \"at\", \"to\", \"box\": [x, y, w]}}")
            continue
        n += f" {o.get('file')}"
        out += [f"{n}: unknown word {x}" for x in sorted(set(o) - OVER)]
        num = lambda v: isinstance(v, (int, float)) and not isinstance(v, bool)
        if not isinstance(o.get("file"), str) or not (h / o["file"]).is_file():
            out.append(f"{n}: no such file")
        elif not (num(o.get("at")) and num(o.get("to")) and 0 <= o["at"] < o["to"] <= total_ + 0.05):
            out.append(f"{n}: at before to, both inside the film ({total_:g} s)")
        elif not (isinstance(o.get("box"), list) and len(o["box"]) == 3 and all(num(v) for v in o["box"]) and 0.01 <= o["box"][2] <= 1):
            out.append(f"{n}: box is [x, y, w], shares of the frame")
        elif any(not (num(o.get(x, a)) and lo <= o.get(x, a) <= hi) for x, a, lo, hi in (("h", 0.5, 0.01, 1), ("clear", 1, 0, 1), ("round", 0, 0, 0.5), ("from", 0, 0, 1e6))) or o.get("how", "fade") not in ("fade", "none"):
            out.append(f"{n}: h and clear 0 to 1, round 0 to 0.5, how fade or none")
        else:
            v = media.probe(h / o["file"])
            if not v["video"]:
                out.append(f"{n}: has no picture")
                continue
            if Path(o["file"]).suffix.lower() not in STILL and media.seen(v) + 0.05 < o.get("from", 0) + o["to"] - o["at"]:
                out.append(f"{n}: the clip ends after {media.seen(v):.1f} s, too short for its time")
            x, y, ww = o["box"]
            a, b = media.square(v["video"])
            hh_ = o.get("h") or ww * w * b / a / hh
            if x < -0.001 or y < -0.001 or x + ww > 1.001 or y + hh_ > 1.001:
                out.append(f"{n}: stands over the edge of the frame")
    total = starts(e)[1]
    for i, c in enumerate(cl):
        n, before, after = f"clip {i + 1} {c.get('shot') or c.get('file') or 'card'}", over(cl[i - 1]) if i else 0.0, over(c)
        if before + after > length(c) + 1e-6:
            out.append(f"{n}: {length(c):g} s is too short for its changes: smaller into_s")
        if c.get("card") or c.get("layers"):
            continue
        q = media.probe(h / c["file"])
        v = q["video"]
        if not v:
            out.append(f"{n}: has no picture")
            continue
        if not is_still(c):
            s = c.get("speed", 1)
            if q["seconds"] + 0.05 < c["to"]:
                out.append(f"{c['file']} is {q['seconds']:.2f} s, the cut wants {c['to']}")
            elif q["seconds"] + 0.05 < c["to"] + after * s:
                out.append(f"{n}: the change after it needs {after * s:.2f} s beyond {c['to']:g}, the take ends at {q['seconds']:.2f}: earlier \"to\" or smaller into_s")
            if c["from"] < before * s - 1e-6:
                out.append(f"{n}: the change before it needs {before * s:.2f} s before {c['from']:g}: later \"from\" or smaller into_s")
        if not {"center", "fit"} & set(c) and not isinstance(c.get("move"), dict) and v["width"] / v["height"] > w / hh * 1.1:
            out.append(f"{c.get('shot') or n}: this cut is narrower than the take, a hand or face may fall off: give the clip \"center\" (0 left to 1 right) after a look at its sheet")
    for j, s in enumerate(e.get("sounds") or []):
        n = f"sound {j + 1} {s.get('file')}"
        out += [f"{n}: unknown word {k}" for k in sorted(set(s) - SOUND)]
        if s.get("part") and s["part"] not in PARTS:
            out.append(f"{n}: part {s['part']}: {', '.join(PARTS)}")
        if not (h / s.get("file", "-")).is_file():
            out.append(f"{n}: no such file")
        elif not isinstance(s.get("at"), (int, float)) or not 0 <= s["at"] < total:
            out.append(f"{n}: starts at {s.get('at')}, the film is {total:g} s")
        elif not media.probe(h / s["file"])["audio"] or s.get("from", 0) + 0.05 > media.probe(h / s["file"])["seconds"]:
            out.append(f"{n}: nothing to hear from {s.get('from', 0)} on")
        elif s.get("loop_to") and s["loop_to"] <= s["at"]:
            out.append(f"{n}: loop_to before at")
    if e.get("open", 0) + e.get("close", 0) > total or min(e.get("open", 0), e.get("close", 0)) < 0:
        out.append(f"open and close are longer than the film, {total:g} s")
    for j, t in enumerate(e.get("titles") or []):
        out += [f"title {j + 1}: unknown word {k}" for k in sorted(set(t) - TITLE)]
        if not isinstance(t.get("at"), (int, float)) or not isinstance(t.get("to"), (int, float)):
            out.append(f"title {j + 1}: \"at\" and \"to\" are missing")
            continue
        try:
            words.sheet(w, hh, [], [t])
        except No as x:
            out.append(str(x).replace("title 1", f"title {j + 1}"))
        if t["to"] > total + 0.01:
            out.append(f"title {j + 1}: ends at {t['to']}, the film at {total:g} s")
    return out


# ---- picture: movement, colour, light
def moving(m, n):
    """The seen part as four moving corners: finer than a pixel, so a slow push does not shake."""
    a, b = (m["from"], m["to"]) if isinstance(m, dict) else MOVES[m]
    p = f"min(on/{max(n - 1, 1)},1)"
    if isinstance(m, dict) and m.get("ease"):
        p = f"({p}*{p}*(3-2*{p}))"
    def box(x, y, z):   # inside the picture, whatever was asked
        s = 1 / max(z, 1)
        return min(max(x - s / 2, 0), 1 - s), min(max(y - s / 2, 0), 1 - s), s
    (x0, y0, s0), (x1, y1, s1) = box(*a), box(*b)
    x, y, s = (f"({u:.5f}+{v - u:.5f}*{p})" for u, v in ((x0, x1), (y0, y1), (s0, s1)))
    c = lambda q, d, side: f"{side}*({q}{'+' + s if d else ''})"
    return ("perspective=" + ":".join(f"{k}='{v}'" for k, v in (("x0", c(x, 0, "W")), ("y0", c(y, 0, "H")), ("x1", c(x, 1, "W")), ("y1", c(y, 0, "H")), ("x2", c(x, 0, "W")), ("y2", c(y, 1, "H")), ("x3", c(x, 1, "W")), ("y3", c(y, 1, "H"))))
            + ":sense=source:eval=frame:interpolation=cubic")


def grade(l):
    """The filters of one look; glow needs two copies of the picture, so it comes as its own piece."""
    f = []
    if {"light", "contrast", "color"} & set(l):
        f.append(f"eq=gamma={2 ** (l.get('light', 0)):.4f}:contrast={l.get('contrast', 1)}:saturation={l.get('color', 1)}")
    if w := l.get("warmth"):
        f.append(f"colorbalance=rm={0.25 * w:.3f}:bm={-0.25 * w:.3f}:rh={0.12 * w:.3f}:bh={-0.12 * w:.3f}")   # never pl=1: it turned an orange shirt grey in patches
    if b := l.get("black"):
        f.append(f"curves=all='0/{b} 1/1'")
    if v := l.get("vignette"):
        f.append(f"vignette=a={0.25 + 0.55 * v:.3f}")
    if l.get("color") == 0 and len(f) > 1:   # the vignette leaves a trace of colour in black and white
        f.append("hue=s=0")
    return f


def finish(l, w, h, tag):
    """Look for the whole film, laid over the finished picture: glow, then colours, grain last."""
    g = ""
    if k := l.get("glow"):
        g += f"split[{tag}g1][{tag}g2];[{tag}g2]gblur=sigma={min(w, h) / 40:.1f},lutyuv=y=(val-minval)*1.16[{tag}g3];[{tag}g1][{tag}g3]blend=c0_mode=screen:c0_opacity={0.45 * k:.3f},"   # brightness only: on the colour axes it adds purple
    f = grade(l)
    if n := l.get("grain"):
        f.append(f"noise=c0s={round(2 + 16 * n)}:c0f=t+u")
    return g + ",".join(f or ["null"])


def tone(f, a, b, still=False):
    """Middle and spread of brightness, middle of the two colour axes, over a few pictures of the clip."""
    import numpy as np
    r = subprocess.run(["ffmpeg", "-v", "error", *([] if still else ["-ss", f"{a:.3f}", "-t", f"{max(b - a, 0.1):.3f}"]), "-i", str(f), "-vf", ("" if still else f"fps={min(24, 6 / max(b - a, 0.1)):.3f},") + "scale=96:96,format=yuv444p", "-f", "rawvideo", "-"], capture_output=True).stdout
    x = np.frombuffer(r[:len(r) // 27648 * 27648], np.uint8).astype("float32").reshape(-1, 3, 9216)
    if not len(x):
        raise No(f"no picture to measure in {Path(f).name}")
    return float(x[:, 0].mean()), float(x[:, 0].std()), float(x[:, 1].mean()), float(x[:, 2].mean())


# ---- shape: speed, form, speech
def matched(mine, want):
    """One change for the whole clip, never per picture (that flickers), and never far: a night shot must stay one."""
    k = min(max(want[1] / max(mine[1], 1), 0.85), 1.18)
    lim = lambda v, m: min(max(v, -m), m)
    y, u, v = lim(want[0] - mine[0], 18), lim(want[2] - mine[2], 9), lim(want[3] - mine[3], 9)
    return f"lutyuv=y='clip((val-{mine[0]:.2f})*{k:.3f}+{mine[0] + y:.2f},16,235)':u='val{u:+.2f}':v='val{v:+.2f}'", (round(y), round(k, 2), round(u), round(v))


def along(z, start, speed):
    """A center that moves: straight lines between its points, in the clip's own time."""
    if not isinstance(z, list):
        return f"{z}"
    p = [((t - start) / speed, x) for t, x in z]
    e = f"{p[-1][1]}"
    for (a, x), (b, y) in reversed(list(zip(p, p[1:]))):
        e = f"if(lt(t,{b:.3f}),{x}+({y - x:.4f})*clip((t-{a:.3f})/{b - a:.3f},0,1),{e})"
    return e


def shaped(c, n, w, h, start=0.0):
    """The clip in the film's shape."""
    big = f"scale={w}:{h}:force_original_aspect_ratio="
    if c.get("fit"):
        back = "gblur=sigma=30,eq=brightness=-0.12" if c["fit"] == "blur" else "drawbox=c=black:t=fill"
        return f"split[{n}A][{n}B];[{n}A]{big}increase,crop={w}:{h},{back}[{n}C];[{n}B]{big}decrease:flags=lanczos[{n}D];[{n}C][{n}D]overlay=(W-w)/2:(H-h)/2"
    return f"{big}increase:flags=lanczos,crop={w}:{h}:'(iw-ow)*({along(c.get('center', 0.5), start, c.get('speed', 1))})':(ih-oh)*{c.get('middle', 0.5)}"


def speech(e, said):
    """Where someone speaks, near ones joined: the music stays down between two sentences."""
    out = []
    for a, b, *_ in sorted(said):
        if out and a - out[-1][1] < 1.0:
            out[-1][1] = max(b, out[-1][1])
        else:
            out.append([a, b])
    return out


# ---- build: the cut in parts and tracks
def build(h, e, said, texts=None):
    """(ffmpeg inputs, filter graph, notes). The picture ends in [v], the sound in [a]."""
    w, hh = (int(x) for x in e["size"].split("x"))
    cl, (at, total) = e["clips"], starts(e)
    inp, g, notes, wide, snd = [], [], [], 0, []
    want = None
    if e.get("match_to"):
        m = next(c for c in cl if c.get("shot") == e["match_to"])
        want = tone(h / m["file"], m.get("from", 0), m.get("to", 1), is_still(m))   # a clip of layers keeps its own colours
    for i, c in enumerate(cl):
        pre, post, n = over(cl[i - 1]) if i else 0.0, over(c), length(c)
        frames, s = round((pre + n + post) * R), c.get("speed", 1)
        end = f"fps={R},tpad=stop_mode=clone:stop_duration=1,trim=end_frame={frames},setpts=PTS-STARTPTS,settb=1/{R},setsar=1"
        f = []
        if c.get("card"):
            g.append(f"color={c['card']}:s={w}x{hh}:r={R}:d={frames / R + 0.1:.3f},{end},format=yuv420p[v{i}]")
            continue
        if c.get("layers"):   # each picture moves by itself, then they are laid over each other
            W, H = round(w * 0.75) * 2, round(hh * 0.75) * 2
            for k, l in enumerate(c["layers"]):
                inp += ["-loop", 1, "-framerate", R, "-t", f"{frames / R + 0.2:.3f}", "-i", h / l["file"]]
                m = l.get("move", "still")
                g.append(f"[{wide}:v]format=yuva444p,{shaped({**c, **l}, f'q{i}_{k}', W, H)},{end}" + ("" if m == "still" else "," + moving(m, frames)) + f",scale={w}:{hh}:flags=lanczos[y{i}_{k}]")
                wide += 1
            g += [f"[{f'z{i}_{k - 1}' if k > 1 else f'y{i}_0'}][y{i}_{k}]overlay=format=auto[z{i}_{k}]" for k in range(1, len(c["layers"]))]
            k = len(c["layers"]) - 1
            g.append(f"[{f'z{i}_{k}' if k else f'y{i}_0'}]" + (f"fps={R}/{c['every']}:round=down,fps={R}," if c.get("every", 1) > 1 else "") + (finish(look_of(c["look"]), w, hh, f"l{i}") + "," if c.get("look") else "") + f"format=yuv420p,setsar=1,trim=end_frame={frames},settb=1/{R}[v{i}]")
            continue
        src = h / c["file"]
        if is_still(c):
            k = 1 if c.get("move", "push") == "still" else 1.5   # room for a smooth move
            m = "push" if "move" not in c else c["move"]
            inp += ["-loop", 1, "-framerate", R, "-t", f"{frames / R + 0.2:.3f}", "-i", src]
            W, H = round(w * k / 2) * 2, round(hh * k / 2) * 2
            f.append(shaped(c, f"p{i}", W, H))
        else:
            m, W, H = c.get("move", "still"), w, hh
            inp += ["-i", src]
            a = max(c["from"] - pre * s, 0)
            f.append(f"trim={a:.4f}:{c['to'] + post * s + 0.2:.4f},setpts=(PTS-STARTPTS)/{s}")
            if s < 1:
                f.append(f"minterpolate=fps={R}:mi_mode=mci:mc_mode=aobmc:vsbmc=1:scd=fdiff")
            f.append(shaped(c, f"p{i}", W, H, a))
        if c.get("every", 1) > 1:
            f.append(f"fps={R}/{c['every']}:round=down,fps={R}")
        f += [end, "format=yuv420p"]
        if m != "still":
            f.append(moving(m, frames))
        if (W, H) != (w, hh):
            f.append(f"scale={w}:{hh}:flags=lanczos")
        if want and c.get("match", True) and c.get("shot") != e["match_to"]:
            t, d = matched(tone(src, c.get("from", 0), c.get("to", 1), is_still(c)), want)
            f.append(t)
            notes.append(f"{c.get('shot') or c['file']}: colours moved to {e['match_to']}: light {d[0]:+d}, contrast x{d[1]}, blue {d[2]:+d}, red {d[3]:+d}")
        if c.get("look"):
            f.append(finish(look_of(c["look"]), w, hh, f"l{i}"))
        g.append(f"[{wide}:v]" + ",".join(f) + f",format=yuv420p,setsar=1,settb=1/{R}[v{i}]")
        if not is_still(c) and c.get("db", 0) > -60 and media.probe(src)["audio"]:
            early, late = max(float(c.get("early", 0)), pre), max(float(c.get("late", 0)), post)
            early, late = min(early, c["from"] / s, at[i]), min(late, max(media.probe(src)["seconds"] - c["to"], 0) / s, max(total - at[i] - n, 0))
            span, soft = early + n + late, lambda d: max(d, 0.04)
            snd.append(f"[{wide}:a]atrim={c['from'] - early * s:.4f}:{c['to'] + late * s:.4f},asetpts=PTS-STARTPTS," + (media.tempo(s) + "," if s != 1 else "") + "aresample=48000,aformat=channel_layouts=stereo,"
                       f"volume={c.get('db', 0)}dB,afade=t=in:d={soft(2 * pre):.3f},afade=t=out:st={max(span - soft(2 * post), 0):.3f}:d={soft(2 * post):.3f},adelay={round((at[i] - early) * 48000)}S:all=1[c{i}]")
        wide += 1
    # one after the other; a change lies over the cut, so nothing moves in time
    cur, have = "v0", at[1] if len(cl) > 1 else total
    for i in range(1, len(cl)):
        d = over(cl[i - 1])
        g.append(f"[{cur}][v{i}]" + (f"xfade=transition={INTO[cl[i - 1]['into']]}:duration={2 * d:.5f}:offset={at[i] - d:.5f}" if d else "concat=n=2:v=1:a=0") + f",settb=1/{R},setpts=N,fps={R}[j{i}]")
        cur = f"j{i}"
    last = [finish(look_of(e.get("look")), w, hh, "all")]
    if e.get("open"):
        last.append(f"fade=t=in:d={e['open']}")
    if e.get("close"):
        last.append(f"fade=t=out:st={total - e['close']:.3f}:d={e['close']}")
    if texts:
        last.append(words.burn(texts))
    for k, o in enumerate(e.get("overlays") or []):
        x, y, ww = o["box"]
        W, a, b, f = max(2, round(ww * w / 2) * 2), float(o["at"]), float(o["to"]), h / o["file"]
        pic = f.suffix.lower() in STILL
        if pic:
            inp += ["-loop", 1, "-framerate", R, "-t", f"{b - a:.3f}", "-i", f]
        else:
            inp += ["-i", f]
        H = max(2, round(o["h"] * hh / 2) * 2) if o.get("h") else None
        c = [] if pic else [f"trim={o.get('from', 0)}:{o.get('from', 0) + b - a:.4f}", "setpts=PTS-STARTPTS"]
        v = media.probe(f)["video"]
        if media.square(v)[0] != v["width"] // 2 * 2:   # pixels that are not square
            c.append("scale={}:{},setsar=1".format(*media.square(v)))
        c += [f"fps={R}", f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H}" if H else f"scale={W}:-2:flags=lanczos", "format=yuva420p"]
        if o.get("round"):
            r = f"({min(o['round'], 0.5)}*min(W,H))"
            c.append(f"geq=lum='p(X,Y)':cb='p(X,Y)':cr='p(X,Y)':a='alpha(X,Y)*lte(hypot(max(max({r}-X,X-W+1+{r}),0),max(max({r}-Y,Y-H+1+{r}),0)),{r})'")
        if o.get("clear", 1) < 1:
            c.append(f"colorchannelmixer=aa={o['clear']}")
        if o.get("how", "fade") == "fade":
            d = min(0.4, (b - a) / 4)
            c.append(f"fade=t=in:d={d:.3f}:alpha=1,fade=t=out:st={b - a - d:.3f}:d={d:.3f}:alpha=1")
        g.append(f"[{wide}:v]" + ",".join(c) + f",setpts=PTS+{a:.4f}/TB[o{k}]")
        base = f"[{cur}]{last[0]}[u{k}];" if k == 0 else ""
        g.append(f"{base}[u{k}][o{k}]overlay=x={round(x * w)}:y={round(y * hh)}:eof_action=pass:enable='between(t,{a:.4f},{b - 0.5 / R:.4f})'[u{k + 1}]")
        wide += 1
    if e.get("overlays"):
        cur, last = f"u{len(e['overlays'])}", last[1:] or ["null"]
    g.append(f"[{cur}]" + ",".join(last) + ",format=yuv420p[v]")
    talk = speech(e, said)
    for j, s in enumerate(e.get("sounds") or []):
        a, loop = float(s["at"]), s.get("loop_to")
        inp += (["-stream_loop", -1] if loop else []) + ["-i", h / s["file"]]
        dur = loop - a if loop else min(s.get("seconds") or 1e6, media.probe(h / s["file"])["seconds"] - s.get("from", 0))
        dur = min(dur, total - a)
        out = s.get("out", 1.0 if loop else 0)
        f = [f"atrim={s.get('from', 0)}:{s.get('from', 0) + dur:.4f}", "asetpts=PTS-STARTPTS", "aresample=48000", "aformat=channel_layouts=stereo", f"volume={s.get('db', 0)}dB"]
        if s.get("in"):
            f.append(f"afade=t=in:d={s['in']}")
        if out:
            f.append(f"afade=t=out:st={max(dur - out, 0):.3f}:d={out}")
        if s.get("duck") and talk:
            near = [f"min(clip((t-{x - a - 0.35:.2f})/0.35,0,1),clip(({y - a + 0.6:.2f}-t)/0.6,0,1))" for x, y in talk if y > a - 0.6 and x < a + dur + 0.35]
            if near:
                f.append(f"volume='pow(10,{-abs(s['duck'])}/20*({'+'.join(near)}))':eval=frame")   # a sum is enough: speech() leaves a second between two parts, the ramps need 0.95
        snd.append(f"[{wide}:a]" + ",".join(f) + f",adelay={round(a * 48000)}S:all=1[s{j}]")
        wide += 1
    g += snd
    names = "".join(re.search(r"\[\w+\]$", x)[0] for x in snd)
    ends = (f",afade=t=in:d={e['open']}" if e.get("open") else "") + (f",afade=t=out:st={total - e['close']:.3f}:d={e['close']}" if e.get("close") else "")
    g.append(f"anullsrc=r=48000:cl=stereo,atrim=0:{total},asetpts=PTS-STARTPTS[z];[z]{names}amix=inputs={len(snd) + 1}:duration=first:normalize=0{ends}[a]")
    return inp, ";".join(g), notes


def part(s):
    """Which separate track a sound belongs to."""
    return s.get("part") or ("voice" if s.get("text") else "music" if s.get("duck") or s.get("beat") else "effects")


def tracks(h, e, said):
    """(ffmpeg inputs, filter graph, {track: what is in it}): the sound of the film as three tracks [voice], [music], [effects] that give the film's sound when played together."""
    inp, g, _ = build(h, e, said)
    keep = [x for x in g.split(";") if re.search(r"\[[cs]\d+\]$", x)]
    whole = next(x for x in g.split(";") if x.endswith("[a]"))
    ends = whole[whole.index("normalize=0") + 11:-3]
    group, what = {k: [] for k in PARTS}, {k: [] for k in PARTS}
    for x in keep:
        kind, n = re.search(r"\[([cs])(\d+)\]$", x).groups()
        if kind == "s":
            s = e["sounds"][int(n)]
            k, name = part(s), s["file"]
        else:
            c = e["clips"][int(n)]
            f = h / "shots" / f"{c.get('shot')}.json"
            talks = f.is_file() and talk(load(f)) and c.get("db", 0) > -40
            k, name = "voice" if talks else "effects", f"{c.get('shot') or c['file']} (own sound{', with its room in it' if talks else ''})"
        group[k].append(f"[{kind}{n}]")
        what[k].append(name)
    total = starts(e)[1]
    for k, l in group.items():
        keep.append(f"anullsrc=r=48000:cl=stereo,atrim=0:{total},asetpts=PTS-STARTPTS[z{k}];[z{k}]{''.join(l)}amix=inputs={len(l) + 1}:duration=first:normalize=0{ends}[{k}]")
    return inp, ";".join(keep), what


def spoken(h, e):
    """[(from, to, words, recording or None, its offset)] in film time: from the sounds with text, and from takes whose own line is heard."""
    at, total = starts(e)
    end = lambda s: min(s.get("loop_to") or 1e9, s["at"] + min(s.get("seconds") or 1e9, media.probe(h / s["file"])["said"] - s.get("from", 0)))
    out = [(s["at"], end(s), s["text"], h / s["file"], s["at"] - s.get("from", 0), 1, s["text"]) for s in e.get("sounds") or [] if s.get("text") and s.get("db", 0) > -40]
    laid = [(x[0], x[1], x[2]) for x in out]
    before = {}   # take: (number of its last clip, its last second there, its last second heard, the words it said)
    for k, (c, a) in enumerate(zip(e["clips"], at)):
        f = h / "shots" / f"{c.get('shot')}.json"
        ls = talk(load(f)) if f.is_file() and c.get("file") and not is_still(c) and c.get("db", 0) > -40 else []
        ls = [(l, h / l["file"]) for l in ls if l.get("text") and not any(t == l["text"] and y > a and x < a + length(c) and (len(ls) == 1 or abs(x - a - (l.get("at", 0.6) - c["from"]) / c.get("speed", 1)) < 1) for x, y, t in laid) and l.get("file") and (h / l["file"]).is_file()]
        if not ls:
            continue
        s = c.get("speed", 1)
        early = min(max(float(c.get("early", 0)), over(e["clips"][k - 1]) if k else 0), c["from"] / s, a)   # its sound under the picture before or after it, as in build()
        late = min(max(float(c.get("late", 0)), over(c)), max(media.probe(h / c["file"])["seconds"] - c["to"], 0) / s, max(total - a - length(c), 0))
        x, y, take = c["from"] - early * s, c["to"] + late * s, c["file"]
        prev = before.get(take)
        done = dict(prev[3]) if prev and c["from"] >= (prev[1] if prev[0] == k - 1 else prev[2]) - 0.3 else {}   # line: its words so far; shown from further back it is said again
        if done:   # the same take goes on, at once or after a cutaway: what it let sound before is not said again
            x = min(max(x, prev[2]), y)
        before[take] = (k, c["to"], y, done)
        a += (x - c["from"]) / s
        c = {"from": x, "to": y}
        for l, r in ls:
            key = (l["text"], l.get("at", 0.6))   # the same words may be said twice
            on, t0 = done.get(key, ""), l.get("at", 0.6)
            t1 = t0 + media.probe(r)["said"]
            if t1 > c["from"] and t0 < c["to"] and on != l["text"]:
                part = l["text"]
                if t0 < c["from"] - (0 if on else 0.15) or t1 > c["to"] + 0.15:   # one sentence over two clips: each gets the words it says
                    part = " ".join(w for x, y, w in words.spread(part, t0, t1) if c["from"] <= (x + y) / 2 < c["to"])
                    if not part:
                        continue
                done[key] = part if part == l["text"] else f"{on} {part}".strip()
                out.append((round(a + max(t0 - c["from"], 0) / s, 3), round(a + (min(t1, c["to"]) - c["from"]) / s, 3), part, r, a + (t0 - c["from"]) / s, s, l["text"]))
    return sorted(out, key=lambda x: x[:2])


def timed(said):
    """The same with the time of every word, for captions that move."""
    return [(a, b, t, [[round(max(o + x / s, a), 3), round(min(o + y / s, b), 3), w] for x, y, w in words.times(r, full) if o + y / s > a + 0.02 and o + x / s < b - 0.02] if r else None) for a, b, t, r, o, s, full in said]


# ---- joins: seams between shots
def follow(f, what, shape="9:16", every=1.0):
    """[[second, center]]: where the middle of a person or thing is. Small moves are left out: a frame that trembles is worse than one that stands."""
    import argparse
    import tempfile
    import numpy as np
    from PIL import Image
    v, sec = media.probe(f)["video"], media.probe(f)["seconds"]
    a, b = (float(x) for x in shape.split(":"))
    if not v or not a or not b or not 0.2 <= every <= 60:
        raise No("a clip with a picture, --shape like 9:16, --every 0.2 to 60 seconds")
    ow = v["height"] * a / b
    if ow >= v["width"]:
        raise No(f"{shape} is not narrower than the take")
    got = []
    with tempfile.TemporaryDirectory() as t:
        times = [k * every for k in range(int((sec - 0.05) / every) + 1)]
        if sec - 0.1 - times[-1] > every / 2:   # where they end up
            times.append(round(sec - 0.1, 2))
        for k, s in enumerate(times):
            p = Path(t) / f"{k}.png"
            media.ff("-ss", s, "-i", f, "-frames:v", 1, "-update", 1, p)
            try:
                media.image(media.parser().parse_intermixed_args(["image", "mask", str(p), "--what", what, "--count", "1", "--out", str(p.with_suffix("")) + "-m"]))
                m = np.asarray(Image.open(str(p.with_suffix("")) + "-m.png").convert("L")) > 127
            except media.EngineError as x:
                if "nothing found" not in str(x):
                    raise
                continue
            x = float(np.median(np.nonzero(m)[1]))
            got.append([round(s, 2), min(max((x - ow / 2) / (v["width"] - ow), 0), 1)])
    if not got:
        raise No(f"'{what}' is in none of the pictures")
    keep = [got[0]]
    for (before, _), (t, x) in zip(got, got[1:]):   # it goes along only when the person really walks
        if abs(x - keep[-1][1]) > 0.12:
            if before > keep[-1][0]:
                keep.append([before, keep[-1][1]])
            keep.append([t, x])
    return [[t, round(x, 3)] for t, x in keep] if len(keep) > 1 else round(float(np.median([x for _, x in got])), 3)


def joins(h, e):
    """Every second where the picture changes: between clips, and at the "cuts" inside a take."""
    at, total = starts(e)
    out = set(at[1:])
    for c, a in zip(e["clips"], at):
        f = h / "shots" / f"{c.get('shot')}.json"
        if c.get("file") and not is_still(c) and f.is_file():
            out |= {round(a + (t - c["from"]) / c.get("speed", 1), 3) for t, _ in views(load(f))[1:] if c["from"] < t < c["to"]}
    keep = []
    for t in sorted(out):   # a cut less than a picture from the edge of its clip is not seen as one of its own
        if 1 / R < t < total - 1 / R:
            if keep and t - keep[-1] < 1.5 / R:
                if t in at:
                    keep[-1] = t
            else:
                keep.append(t)
    return keep


def quiet_cuts(e):
    """(hard cuts, soft or dark parts that were planned): what the machine check may expect."""
    at, total = starts(e)
    hard = [a for a, c in zip(at[1:], e["clips"]) if not c.get("into")]
    dark = ([(0, e["open"])] if e.get("open") else []) + ([(total - e["close"], total)] if e.get("close") else [])
    dark += [(a - over(c), a + over(c)) for a, c in zip(at[1:], e["clips"]) if c.get("into")]
    dark += [(a, a + length(c)) for a, c in zip(at, e["clips"]) if c.get("card") and sum(int(c["card"][i:i + 2], 16) for i in (1, 3, 5)) < 90]
    soft = []
    for a, b in sorted(dark):   # a dip into a black card is one dark part
        if soft and a <= soft[-1][1] + 0.05:
            soft[-1][1] = max(b, soft[-1][1])
        else:
            soft.append([a, b])
    return hard, [tuple(x) for x in soft]


# ---- command line: verbs
def main(a):
    from lib import PROJECTS
    if len(a) in (2, 3) and a[0] == "check":
        f = PROJECTS / a[1] / f"{a[2] if len(a) == 3 else 'edit'}.json"
        if not f.is_file():
            raise No(f"no {f}")
        e = load(f)
        if bad := faults(f.parent, e):
            print(*bad, sep="\n")
            return 1
        at, total = starts(e)
        print(*(f"{t:7.2f} s  {c.get('shot') or c.get('file') or 'card'}  {length(c):g} s" + (f"  {c['into']}" if c.get("into") else "") for t, c in zip(at, e["clips"])), f"{total:7.2f} s  end", sep="\n")
        return 0
    val = lambda k, d: a[a.index(k) + 1] if k in a[:-1] else d
    if len(a) >= 2 and a[0] == "follow" and Path(a[1]).is_file() and "--what" in a[:-1] and re.fullmatch(r"\d+:\d+", val("--shape", "9:16")) and re.fullmatch(r"\d+(\.\d+)?", val("--every", "1")):
        print('"center":', follow(a[1], val("--what", ""), val("--shape", "9:16"), float(val("--every", "1"))))
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    try:
        import owner
        sys.exit(main(owner.enter("cutting.py", sys.argv[1:])))
    except (No, media.EngineError) as e:
        import learn
        learn.refused(e)
        sys.exit(1)
