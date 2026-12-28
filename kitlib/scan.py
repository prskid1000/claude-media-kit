"""scan: a long film, course or recording as a table that costs little to read: every shot with its time, words and one key picture. For learning from real works and for checking our own long cuts.
Usage: python -X utf8 scan.py make <film> [--language hi] [--silent]     cuts, one picture for each shot, the words heard (GPU for a short time; --silent: no words). Once for each file; again = at once
       python -X utf8 scan.py read <film> [10:00-12:00]                   one line for each shot: time, length, words. Without a range: rhythm of the whole, and the longest and shortest shots
       python -X utf8 scan.py find <film> "<words>"                       where it is said, with the times
       python -X utf8 scan.py sheet <film> 10:00-12:00                    the key pictures of that part on one sheet with their times, 24 at most; what is left out is said
       python -X utf8 scan.py get <address> --for "<what to learn>" --rights "<why we may, or: study only>"     a public video into the desk of the researcher. Study only: no picture, voice or music of it goes into a production
Files: writes .runtime/work/kit/scan/<name>-<sum>/: scan.json, one jpg for each shot; .runtime/work/kit/researcher-films/ for what was fetched, each with origin.json.
Exit codes: 0 ok, 1 refused or not found, 2 usage, 3 GPU busy.
Sections: L151-186 command line"""
import hashlib, json, re, statistics, subprocess, sys, time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib import No, load, save   # noqa: E402
import care, media   # noqa: E402


def desk(f):
    f = Path(f)
    if not f.is_file():
        raise No(f"no film {f}")
    with f.open("rb") as b:   # a film of 2 GB: both ends and the size tell it apart
        h = hashlib.sha256(b.read(1 << 20))
        b.seek(max(0, f.stat().st_size - (1 << 20)))
        h.update(b.read())
    h.update(str(f.stat().st_size).encode())
    return care.WORK / "kit" / "scan" / f"{re.sub(r'[^A-Za-z0-9]+', '-', f.stem)[:40].strip('-') or 'film'}-{h.hexdigest()[:8]}"


def clock(s):
    return f"{int(s // 60)}:{s % 60:04.1f}"


def span(t):
    m = re.fullmatch(r"(?:(\d+):)?(?:(\d+):)?(\d+(?:\.\d+)?)-(?:(\d+):)?(?:(\d+):)?(\d+(?:\.\d+)?)", t)
    if not m:
        raise No(f"{t}: write a part as 10:00-12:00")
    def sec(a, b, c):
        return (int(a) * 3600 + int(b) * 60 if b else int(a or 0) * 60) + float(c)
    a, b = sec(*m.groups()[:3]), sec(*m.groups()[3:])
    if b <= a:
        raise No(f"{t}: the end lies before the beginning")
    return a, b


def make(f, language=None, silent=False):
    d = desk(f)
    if (d / "scan.json").is_file() and (load(d / "scan.json")["heard"] or silent):
        return d, load(d / "scan.json")
    p = media.probe(f)
    if not p["video"]:
        raise No(f"{f}: no picture in it; words of a sound file: media.py audio words")
    d.mkdir(parents=True, exist_ok=True)
    end = media.seen(p)
    if (d / "scan.json").is_file():
        shots = load(d / "scan.json")["shots"]
    else:
        r = subprocess.run(["ffmpeg", "-hide_banner", "-nostdin", "-i", str(f), "-an", "-vf", "scale=320:-2,scdet=t=10", "-f", "null", "-"], capture_output=True, text=True, encoding="utf-8", errors="replace")
        if r.returncode:
            raise No(f"cannot read {f}: {r.stderr.strip()[-300:]}")
        cuts = [float(x) for x in re.findall(r"lavfi\.scd\.time: ?([\d.]+)", r.stderr)]
        ts = [0.0]
        for c in cuts:
            if c - ts[-1] >= 0.2 and end - c >= 0.1:   # a flash is no shot
                ts.append(c)
        parts = []
        for a, b in zip(ts, [*ts[1:], end]):   # a slide or a long take changes inside: one picture for each 30 seconds of it
            n = max(1, round((b - a) / 30))
            parts += [(a + (b - a) * k / n, a + (b - a) * (k + 1) / n, k > 0) for k in range(n)]
        shots = [{"from": round(a, 2), "to": round(b, 2), **({"same": True} if s else {})} for a, b, s in parts]
        for i, s in enumerate(shots):
            media.ff("-ss", f"{(s['from'] + s['to']) / 2:.2f}", "-i", f, "-frames:v", 1, "-vf", "scale=480:-2", "-q:v", 4, d / f"{i:05d}.jpg")
    words = []
    if p["audio"] and not silent:
        words = media.hear(f, language)["words"]
    for s in shots:
        s["words"] = " ".join(w[2].strip() for w in words if s["from"] <= (w[0] + w[1]) / 2 < s["to"])
    out = {"film": str(Path(f).resolve()), "seconds": round(end, 2), "heard": bool(words) or not p["audio"], "shots": shots}
    save(d / "scan.json", out)
    return d, out


def have(f):
    d = desk(f)
    if not (d / "scan.json").is_file():
        raise No(f"not scanned yet: scan.py make {f}")
    return d, load(d / "scan.json")


def read(f, part=None):
    _, x = have(f)
    if part:
        a, b = span(part)
        return [f"{clock(s['from'])}  {s['to'] - s['from']:.1f} s  {s['words']}".rstrip() for s in x["shots"] if s["to"] > a and s["from"] < b]
    whole = []
    for s in x["shots"]:
        if s.get("same"):
            whole[-1][1] = s["to"]
        else:
            whole.append([s["from"], s["to"]])
    n = sorted(b - a for a, b in whole)
    talk = sum(s["to"] - s["from"] for s in x["shots"] if s["words"])
    k = max(1, len(whole) // 4)
    return [f"{clock(x['seconds'])}, {len(whole)} shots, middle length {statistics.median(n):.1f} s, shortest {n[0]:.1f}, longest {n[-1]:.1f}" + (f"; words in {talk / x['seconds']:.0%} of the time" if x["heard"] else "; words were not listened to"),
            "middle length of each quarter: " + ", ".join(f"{statistics.median([b - a for a, b in whole[i:i + k]]):.1f} s" for i in range(0, min(len(whole), 4 * k), k)),
            "longest shots at: " + ", ".join(f"{clock(a)} ({b - a:.0f} s)" for a, b in sorted(whole, key=lambda z: z[0] - z[1])[:5])]


def find(f, words):
    _, x = have(f)
    w = " ".join(re.findall(r"\w+", words.lower()))
    return [f"{clock(s['from'])}  {s['words'][:200]}" for s in x["shots"] if w and w in " ".join(re.findall(r"\w+", s["words"].lower()))]


def sheet(f, part):
    from PIL import Image, ImageDraw, ImageFont
    d, x = have(f)
    a, b = span(part)
    hits = [(i, s) for i, s in enumerate(x["shots"]) if s["to"] > a and s["from"] < b]
    if not hits:
        raise No(f"nothing between {part}: the film has {clock(x['seconds'])}")
    show = hits if len(hits) <= 24 else [hits[round(k * (len(hits) - 1) / 23)] for k in range(24)]
    ims = [Image.open(d / f"{i:05d}.jpg").convert("RGB") for i, _ in show]
    w, cols = 320, min(4, len(ims))
    h = max(round(im.height * w / im.width) for im in ims)
    out = Image.new("RGB", (cols * w, -(-len(ims) // cols) * (h + 22)), "white")
    pen, font = ImageDraw.Draw(out), ImageFont.load_default(14)
    for k, (im, (_, s)) in enumerate(zip(ims, show)):
        at = (k % cols * w, k // cols * (h + 22))
        out.paste(im.resize((w, round(im.height * w / im.width))), (at[0], at[1] + 22))
        pen.text((at[0] + 4, at[1] + 3), f"{clock(s['from'])}  {s['to'] - s['from']:.1f} s", fill="black", font=font)
    o = d / f"sheet-{a:.0f}-{b:.0f}.png"
    out.save(o)
    gone = [clock(s["from"]) for h_, s in hits if (h_, s) not in show]
    return o, gone


def get(link, for_, rights):
    if not re.match(r"https?://", link) or len(for_.split()) < 3 or not rights.strip():
        raise No('get <address> --for "<what to learn, three words or more>" --rights "<why we may, or: study only>"')
    d = care.WORK / "kit" / "researcher-films" / (time.strftime("%m%d-%H%M%S-") + "-".join(re.findall(r"[a-z0-9]+", for_.lower())[:4]))
    d.mkdir(parents=True)
    r = subprocess.run([sys.executable, "-m", "yt_dlp", "--no-playlist", "--no-exec", "--ignore-config", "-f", "bv*[height<=1080]+ba/b[height<=1080]/b", "--merge-output-format", "mp4", "--write-info-json", "-o", str(d / "film.%(ext)s"), "--", link], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=3600)
    fs = [f for f in d.glob("film.*") if f.suffix in (".mp4", ".mkv", ".webm")]
    if r.returncode or not fs:
        raise No(f"not fetched: {(r.stderr or r.stdout).strip()[-300:]}" + (" (python -m pip install yt-dlp)" if "No module named" in r.stderr else ""))
    save(d / "origin.json", {"link": link, "for": for_, "rights": rights, "on": time.strftime("%Y-%m-%d"), "use": "study only: nothing of it goes into a production"})
    return fs[0]


# ---- command line: verbs
def main(a):
    val = lambda k: a[a.index(k) + 1] if k in a[:-1] else ""
    r = [x for i, x in enumerate(a) if not x.startswith("--") and (not i or a[i - 1] not in ("--language", "--for", "--rights"))]
    v = r[0] if r else ""
    if v == "make" and len(r) == 2:
        d, x = make(r[1], val("--language") or None, "--silent" in a)
        print(*read(r[1]), f"in {d}", sep="\n")
    elif v == "read" and len(r) in (2, 3):
        print("\n".join(read(*r[1:])) or "nothing there")
    elif v == "find" and len(r) == 3:
        out = find(*r[1:])
        print("\n".join(out) or "never said in one shot")
        return 0 if out else 1
    elif v == "sheet" and len(r) == 3:
        o, gone = sheet(*r[1:])
        print(o, *([f"left out, look at a shorter part: {', '.join(gone[:20])}" + (f" and {len(gone) - 20} more" if len(gone) > 20 else "")] if gone else []), sep="\n")
    elif v == "get" and len(r) == 2:
        f = get(r[1], val("--for"), val("--rights"))
        print(f"{f}\nthen: scan.py make {f}")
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
    except media.engine.Busy as e:
        print(f"BUSY: {e}", file=sys.stderr)
        sys.exit(3)
