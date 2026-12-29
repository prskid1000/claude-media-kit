"""film: from shot files to a finished film, episode, reel or anime. Every prompt and cut is built from files, so it can be made again.
Usage: python -X utf8 film.py lint <project>                  faults in the shot files before any GPU time
       python -X utf8 film.py covered <project> [<name>]      script against shots, and against the cut when there is one: lines nobody speaks, shots of the plan that do not exist, people and things without an asset. script.md: tables "| Line | Shot | Speaker | ... |" and "| Shot | Seconds | ... |", "(id: x)" behind each name. The last line says what was compared
       python -X utf8 film.py prompt <project> <shot>         the exact H3 text
       python -X utf8 film.py shoot <project> <shot> [--final] [--seed N] [--extra] [--why "<wrong -> different now>"]    puts one take into the queue: takes/<shot>-vN.mp4; a final needs a picked draft and keeps its seed
       python -X utf8 film.py pick <project> <shot> <n> "<yes @1.2; no @3 two puffs; ...>" --by <who looked>    one answer per question: yes, no or unsure, with the second where it is seen. Every "must" yes = this take goes into the film. A question that starts with "nice:" is noted and never costs a new take. Not by its maker
       python -X utf8 film.py plan <project>                  what is left, and how long it takes with the tries this PC really needs
       python -X utf8 film.py go <project> [<shot>]           everything a shot still lacks, in order, into the queue: spoken line, first picture, last picture, draft
                                                              a new first or last picture must pass before its clip is queued: film.py pick <project> <shot> first|last "yes; no <what>; ..." --by picky, then go again
       python -X utf8 film.py start <project>                 writes edit.json from the shots and their picked takes (never overwrites one)
       python -X utf8 film.py cut <project> [<name>]          edit.json (or <name>.json, such as a reel) -> out/<project>-vN.mp4, checked; captions beside it
       python -X utf8 film.py shape <project> 9:16|1:1|4:5 [<name>] [--what s03="red cup"]...     the same film in another shape: writes <name>-9x16.json, the frame follows who speaks (else who is in the shot); it says so when two people look alike to the finder. Some seconds of GPU a clip. Then film.py cut <project> <name>-9x16
       python -X utf8 film.py animatic <project>              the film before its clips exist: pictures or grey cards for each shot's real length, with the spoken lines. No GPU. Judge the story and the lengths here
       python -X utf8 film.py board <project>                 the storyboard to read or print: every shot with picture, action, camera, line and seconds, above it the colours of the film from first to last shot: out/<project>-board.pdf, and .png with the first 16 pages
       python -X utf8 film.py subs <project> <language> [<name>]     captions in another language at the same times: <film>.<language>.srt. First write lines/<language>.json: {"L1":"...", ...}, one text for each line id
       python -X utf8 film.py dub <project> <language> [<name>]      the same lines spoken in that language by the same voices: puts missing recordings into the queue; when all are there it writes <name>-<language>.json for film.py cut
       python -X utf8 film.py cues <project> [<name>]         the music of a cut as a table to fill in for the rights: which file from when to when. out/<cut>-cues.csv
       python -X utf8 film.py verdict <project> [<name>] [--rules "R1 yes @0:12 what shows it; ..."] "concept +1 @0:04 why; emotion +1 @0:31 why; craft 0 why; new 0 why; stays 0 why" --strong "@0:04 what; @0:31 what; @1:02 what" --unseen "<what could not be judged>" --by picky
                                                              the newest cut as a whole, -1, 0 or +1 each; +2 without a -1 passes. deliver asks for it. The owner's own word instead: --owner-said "<their words>"
       python -X utf8 film.py deliver <project> [<name>]      refused while a point is open (gate.py open); what leaves the house, from the newest cut: out/<film>-vN/ with web.mp4, phone.mp4, master.mkv (no letters in the picture), voice, music and effects as separate files, the captions
       python -X utf8 film.py trial <project> <shot> [3]       before a batch: the hardest shot with several seeds at once. One good of three: change the method first, not the seed
shots/s01.json: {"id","scene":"2" (orders, radio cut and grades go scene by scene),"seconds","assets":["character/x","place/y"],"clothes":{},"action","camera","sound","look",
   "line":{"id":"L1","who":"character/x","text","language","how","file":"sound/L1.flac","at":1.0},"still":"stills/s01.png","from":0.4,"questions":[],"before":{},"after":{},"take":null,"proves":["S1"],
   "words":{"place/y":"..."},"pictures":{"character/x":["front"]},"faces":false}
   a line with "heard": phone, radio, off, door or thought: its speaker is not in the picture and needs no place in "assets"
   rests: true, a clip that ends in stillness (a drawn hold, paper on a wall): the sentence about breath and blinks is left out
   alive: what hands and body do meanwhile and the one reaction that comes a moment late: "she rolls the pen; the word reaches her only when he has looked away". Needed wherever a person is seen
   sides: {"x":"left","y":"right"} where each person stands in the picture: lint finds a jump over the line inside one place; "cross" says why it is right
   cuts: a scene goes on inside one take, 4 to 14 s: [{"at": 4.0, "camera", "action", "line", "sides", "over": "what goes on across this cut: a movement, a look, a sound; for the plan, so write it into both actions too"}], at and line.at in seconds of the take; sound stays in one room, but faces, clothes, light and room of the later pictures often do not hold; "still": its picture in the animatic. For drafts: in the finished film each shot is its own take from its own still
   move_why: a camera that moves while somebody speaks needs a reason a viewer feels; the rule is a camera that stands
   thread, spoiler: for a series (series.py)
   act, sequence: the larger parts a scene belongs to, for order and the work page
   words: other text for an asset in this shot, and then all of it: no facts of its sheet are added; pictures: which of its files the model gets; faces false: a close-up of a hand or thing
   guessed: ["the old porter"], who and what is seen and has no sheet; [] when all have one. The same one in two shots: no order passes until arty has drawn its sheet
   assets: pinned in the project; "still" is the first frame; "end": a picture of the last frame, for a shot whose point is how it ends (a hand that closes, a door that shuts), or false when the end does not matter; "at" and "from" are seconds in the take.
For go: "first": what the first frame shows, in full; with "first_from": a finished picture, only what changes in it (steadier). "then": what is different in the last frame. "line": {..., "voice": "sound/x-sample.flac", "voice_text": "its words", "say": "[sigh] the same words"}: "say" adds a sigh or a laugh where the voice makes it (media.py voice), captions keep "text".
A project of kind short is made vertical.
edit.json: clips, pictures with a slow move, cards, changes between clips, titles, credits, music that goes down under speech, colours: python -X utf8 cutting.py prints all of it
   caption_up: how high burned words stand, share of the height (vertical 0.35, wide 0.1); they must not cover a face or the thing the shot is about
Files: projects/<name>/: reads script.md, shots/*.json, edit.json; writes shots, stills, takes, out/<cut>.mp4 with .cut.json and .verdict.json, release/.
Exit codes: 0 ok, 1 refused or a fault, 2 usage.
Sections: L58-168 shots · L169-262 prompt · L263-567 first pictures · L568-697 lint · L698-888 takes · L889-929 shoot · L930-1039 cut · L1040-1109 subtitles ·
L1110-1287 verdict · L1288-1478 cards · L1479-1563 command line"""
import difflib, hashlib, json, re, shutil, subprocess, sys, unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gate, grade, conf, cutting, media, place, render, story, tune, words   # noqa: E402
from engine import EngineError   # noqa: E402
from lib import No, PROJECTS, heard, load, patient, save, talk, trial, version, views, yes, who as called, crew_args   # noqa: E402

DRAFT, FINAL = "864x480", "1344x768"
ROLES = {"character": ("face", "front"), "place": ("wide",)}   # the pictures the model gets for each kind
ENDS = re.compile(r"\b(closes?|shuts?|opens?|hides?|vanish(es)?|disappears?|becomes?|turns? into|lands?|breaks?|extinguish(es)?|goes out)\b", re.I)   # the draft may do it and the final not
WORD = re.compile(r"\b(no|not|without|never|don't|avoid)\b", re.I)


# ---- shots: files, sizes, letters
def home(p):
    d = PROJECTS / p
    if not (d / "project.json").exists():
        raise No(f"no project {p}")
    return d


def size(p, final):
    """Shorts are vertical; project.json "vertical": true or false says otherwise."""
    d, s = load(home(p) / "project.json"), FINAL if final else DRAFT
    return "x".join(reversed(s.split("x"))) if d.get("vertical", d.get("kind") == "short") else s


def shots(p):
    return [load(f) for f in sorted((home(p) / "shots").glob("*.json"))]


def shot(p, s):
    f = home(p) / "shots" / f"{s}.json"
    if not f.exists():
        raise No(f"no shot {s}")
    return load(f)


SENT = {"character": ("build", "hair", "skin", "height", "wears"), "costume": ("pieces", "materials", "state"), "place": ("light", "materials", "things", "when"), "prop": ("size", "materials", "parts", "held"),
        "style": ("line", "colours", "light"), "graphic": ("font", "colours")}   # of a sheet's facts: what a picture model can use


def told(k, x, words, skip=(), ink=None):
    """The facts of a sheet that its words do not say yet: what stays unsaid comes out different in every shot. ink: a pattern; parts of a fact that match it are left out (colours in a black and white book)."""
    have, out = set(re.findall(r"\w{4,}", words.lower())), []
    for f in SENT.get(k, ()):
        v = "" if f in skip else "; ".join(t.strip() for t in re.split(r"[;\n]", str(x.get(f) or "")) if t.strip() and not WORD.search(t))
        if ink:
            v = ", ".join(t.strip() for t in re.split(r"[;,]", v) if not ink.search(t) and t.strip())
        new = set(re.findall(r"\w{4,}", v.lower())) or {v} - {""}
        if new and len(new - have) > 0.3 * len(new):
            out.append(f"{f}: {v.rstrip('.')}")
    return "; ".join([*out, *(t.rstrip(".") for t in x.get("never_change") or [] if isinstance(t, str) and not WORD.search(t) and not (ink and ink.search(t)))])


def shows(f):
    """What one picture of a sheet is: read from its name in the library; "" when it says nothing more."""
    f = Path(f)
    if not re.fullmatch(r"v\d{3}", f.parent.name) or f.stem in ("main", "wide"):
        return ""
    k, _, more = f.stem.partition("_")
    return {"face": "the face", "front": "from the front", "side": "from the side", "back": "from behind", "hands": "the hands"}.get(k, k) + (f", {more.replace('_', ' ')}" if more else "")


def tagged(n, fs):
    """<Picture 1> (the face) and <Picture 2> (from the front): each with what it shows."""
    return " and ".join(f"<Picture {n + k}>" + (f" ({w})" if (w := shows(f)) else "") for k, f in enumerate(fs, 1))


def wearer(s, a):
    """The person of this shot whose costume it is: named {in braces} in "clothes", or the first part of the costume's name."""
    n, who = a.split("/")[1], [x for x in s.get("assets", []) if x.startswith("character/")]
    return next((c for c in who if "{" + n + "}" in str((s.get("clothes") or {}).get(c.split("/")[1], "")) or "{" + a + "}" in str((s.get("clothes") or {}).get(c.split("/")[1], ""))), "") \
        or next((c for c in who if set(c.split("/")[1].split("-")) & set(n.split("-"))), "") or (who[0] if len(who) == 1 else "")


def styled(p, s=None):
    """(words, [picture]) of the work's own style sheet: it goes along as the last picture, for the look alone."""
    d = load(home(p) / "project.json").get("assets") or {}
    a = next((a for a in [*((s or {}).get("assets") or []), *d] if a.startswith("style/") and a in d), "")
    if not a:
        return "", []
    _, h, x = version(f"{a}@{d[a]}")
    f = x["files"].get("plate") or next(iter(x["files"].values()), None)
    return "; ".join(t for t in (x["text"].rstrip("."), told("style", x, x["text"])) if t), [h / f] if f and Path(f).suffix.lower() in (".png", ".jpg", ".jpeg", ".webp") else []


def changed(text, sheets, base):
    """An order that changes a finished picture: who is named {in braces} gets the sheet sent along, for the looks alone. Returns (text, files)."""
    by, files, say, seen = {x[0].split("/")[1]: x for x in sheets}, [base], [], {}

    def one(m):
        k = m[1].split("/")[-1]
        if k not in by:
            return m[0]   # stays in braces: lint and media.py refuse it
        if k not in seen:
            a, t, fs = by[k]
            tags = tagged(len(files), fs)
            seen[k] = f"the {a.split('/')[0]} from {' and '.join(f'<Picture {len(files) + i}>' for i in range(1, len(fs) + 1))}"
            say.append(f"{tags}: only what the {a.split('/')[0]} looks like, not the pose or the background. {t.rstrip('.')}.")
            files.extend(fs)
        return seen[k]
    out = re.sub(r"\{([^}]+)\}", one, text)
    return (out + "\n<Picture 1> is the picture to change.\n" + "\n".join(say) if say else out), files


def pictures(p, s, ink=None):
    """[(asset id, words, [files])] from the versions this project has pinned; the words with the facts of the sheet they leave out."""
    pins, out = load(home(p) / "project.json")["assets"], []
    for a in s.get("assets", []):
        if a not in pins:
            raise No(f"{s['id']}: {a} is not pinned (studio.py pin)")
        _, d, x = version(f"{a}@{pins[a]}")
        want = (s.get("pictures") or {}).get(a)
        if want and (gone := [r for r in want if r not in x["files"]]):
            raise No(f"{s['id']}: {a} has no picture {', '.join(gone)}")
        fs = [d / x["files"][r] for r in want or ROLES.get(a.split("/")[0], ("main", "front")) if r in x["files"]]
        k, n = a.split("/")
        t = (s.get("words") or {}).get(a, x["text"])
        more = "" if a in s.get("whole", s.get("words") or {}) else told(k, x, f"{t} {(s.get('clothes') or {}).get(n, '')}", ("wears",) if (s.get("clothes") or {}).get(n) or any(c.startswith("costume/") for c in s.get("assets", [])) else (), ink)
        out.append((a, f"{t.rstrip('.')}. {more}" if more else t, fs or [d / next(iter(x["files"].values()))]))
    return out


# ---- prompt: a shot in words for the model
HEARD_AS = {"phone": "through the phone", "radio": "from a radio", "off": "from outside the picture", "door": "through the closed door", "thought": "as a thought, close and dry"}   # "heard" of a line: its speaker is not to be seen


TONGUE = {"hi": "Hindi", "bn": "Bengali", "pa": "Punjabi", "gu": "Gujarati", "ta": "Tamil", "te": "Telugu", "kn": "Kannada", "ml": "Malayalam", "ja": "Japanese", "ko": "Korean"}


def spoken(l):
    """The language of a line: what its file says, else what its letters show."""
    return l.get("language") or TONGUE.get(media.language(l["text"]), "English")


PEOPLE = re.compile(r"\b(faces?|eyes?|eyelash\w*|hair|figures?|people|persons?|bodies|body|skin|noses?|mouths?|characters?|attractive|handsome|pretty)\b", re.I)
SOMEBODY = re.compile(r"\b(man|woman|men|women|girls?|boys?|child|children|people|person|figures?|crowd|face|hands?|she|he|they|her|his)\b", re.I)


def style_for(s, style, words=""):
    """The style without its sentences about people, when nobody is to be seen: "beautiful faces" drew two girls into an empty plain."""
    if not style or any(a.startswith("character/") for a in s.get("assets", [])) or SOMEBODY.search(words):
        return style
    return " ".join(x for x in re.split(r"(?<=[.;])\s+", style) if not PEOPLE.search(x)) or style


def at_home(s, a):
    """The still shows the place already: its own picture and words beside it opened the take wider (28 dB without, 14 with)."""
    return bool(s.get("still")) and a.startswith("place/") and not (s.get("pictures") or {}).get(a)


def early(p, s):
    """Lips closed up to the word: for new drafts; a final keeps the words its passed draft was made with."""
    f = home(p) / s["take"] if s.get("take") else None
    return not f or f.with_suffix(".txt").is_file() and "mouth is shut until second" in f.with_suffix(".txt").read_text("utf-8")


def manner(p, s):
    """How the series sees, for an episode's new drafts; a final keeps the words its passed draft was made with."""
    w = next((d["manner"] for f in sorted(PROJECTS.glob("*/series.json")) if (d := load(f)).get("manner") and any(e["project"] == p for e in d["episodes"])), "")
    old = (home(p) / s["take"]).with_suffix(".txt") if s.get("take") else None
    return f"\n{w}." if w and not (old and old.is_file() and w not in old.read_text("utf-8")) else ""


def prompt(p, s):
    """The six sections in the maker's order; the same words for the same person in every take."""
    subj, keep, names, files, n = [], [], {}, [], 0
    sheets = [x for x in pictures(p, s) if not at_home(s, x[0]) and not x[0].startswith("style/")]
    names.update({a: f"<Subject {i}>" for i, (a, *_) in enumerate(sheets, 1)})
    named = lambda t: re.sub(r"\{([^}]+)\}", lambda m: next((v for k, v in names.items() if k.split("/")[1] == m[1] or k == m[1]), m[1]), t)
    for i, (a, text, fs) in enumerate(sheets, 1):
        tags = tagged(n, fs)
        n += len(fs)
        files += fs
        wear = (s.get("clothes") or {}).get(a.split("/")[1])
        subj.append(f"<Subject {i}> is the {a.split('/')[0]} in {tags}: {text.rstrip('.')}." + (f" Wears {named(wear)}." if wear else "") + (f" Worn by {names[w]}." if a.startswith("costume/") and (w := wearer(s, a)) in names else ""))
        keep.append(f"<Subject {i}> (appears in {', '.join(f'[Shot {k + 1}]' for k in range(len(views(s))))}): fully_preserved - " + ("the clothes and skin are retained." if a.startswith("character/") and s.get("faces") is False else "face, hair, body and clothes are retained." if a.startswith("character/") else "shape, colours and layout are retained."))
    hold = []   # as references too: --first and --last alone lost a cloud, rain and a wet floor (22.0 -> 24.5 dB)
    for k, edge in (("still", "first"), ("end", "last")):
        if s.get(k):
            n += 1
            files.append(home(p) / s[k])
            subj.append(f"<Picture {n}> is the exact {edge} frame of the video.")
            hold.append(f"{'starts' if k == 'still' else 'ends'} exactly on <Picture {n}>")
    if not s.get("still") and (look := styled(p, s))[1]:   # with a first picture the look is already in it
        n += 1
        files += look[1]
        subj.append(f"<Picture {n}> shows only the style of the whole film, its light, colours and grain: {look[0]}. Nothing that is seen on it appears.")
    names.update({a: "the place" for a in s.get("assets", []) if at_home(s, a)})
    shut = early(p, s)
    held = f"The video {' and '.join(hold)}: the same things, light, poses and framing.\n" if hold else ""
    who = list(dict.fromkeys(l["who"] for l in talk(s)))
    far = lambda l: f" A voice comes {HEARD_AS.get(l['heard'], l['heard'])}, <S{who.index(l['who']) + 1}> {l.get('how', 'calmly')}: <d>[{spoken(l)}] {l['text']}</d> Whoever speaks is not in the picture; all lips in the picture stay closed."
    say = lambda l: far(l) if l and l.get("heard") else (f" The mouth is shut until second {l.get('at', 0.6):g}." if l and shut and l.get("at", 0.6) >= 0.3 else "") + f" {names.get(l['who'], 'The person')} speaks <S{who.index(l['who']) + 1}> {l.get('how', 'calmly')}: <d>[{spoken(l)}] {l['text']}</d> The lips close when the sentence ends." if l else "" if s.get("faces") is False or who else " Everyone's lips stay closed."
    act = named(s["action"]).rstrip(".")
    body = "\n".join(f"[Shot {k}] " + (f"At {int(at // 60):02d}:{at % 60:06.3f}, " if k > 1 else "") + f"{named(v['camera']).rstrip('.')}. {named(v['action']).rstrip('.')}." + (f" {named(v['look']).rstrip('.')}." if k > 1 and v.get("look") else "") + (f" Heard here: {named(v['sound']).rstrip('.')}." if k > 1 and v.get("sound") else "") + say(v.get("line")) for k, (at, v) in enumerate(views(s), 1))
    kind = f"one continuous scene of {len(views(s))} shots, {s['seconds']:g} seconds, joined by matching cuts: every movement and look goes on across each cut, in the same moment, place and light" if s.get("cuts") else f"one continuous shot of {s['seconds']:g} seconds"
    return "\n\n".join((
        "subject_definitions:\n" + "\n".join(subj),
        f"summary:\n[reference generation] The target video is {kind}. {act}." + (f" {named(s['alive']).rstrip('.')}. " + ("After that everyone holds still." if s.get("rests") else "Breath, blinks and small shifts of weight go on all the time.") if s.get("alive") else ""),
        "retention_analysis:\n" + "\n".join(keep),
        f"detailed_description:\n{held}{style_for(s, s.get('look'), s['action']) or 'A natural live-action film scene.'}{manner(p, s)}\n{body}",
        f"overall_soundscape:\n{s.get('sound') or 'Quiet room sound.'}",
        "non_diegetic_music:\nN/A")) + "\n", files


def speech(h, l, text, out):
    """The command that speaks a line: its voice, its feeling or its pace."""
    said = [w for w in media.VOICE if re.search(rf"\b{w}\b", str(l.get("how") or ""), re.I)]   # the few words the voice model knows: whisper, low pitch
    how = ["feel", str(h / l["voice"]), "--what", l["feel"]] if l.get("feel") else ["clone", "--ref", str(h / l["voice"]), *(["--speed", str(l["speed"])] if l.get("speed") else []), *(["--voice", ", ".join(sorted(said))] if said else [])]
    return ["media.py", "voice", *how, *(["--ref-text", l["voice_text"]] if l.get("voice_text") else []), "--text", text, "--out", str(out), "--wait", "1800"]


def soon(f):
    return str(Path(f).resolve().with_suffix("")).lower() in render.coming()


# ---- first pictures: made, asked, picked
def first(p, s):
    """The text and pictures for the first frame: built from the shot file, as the clip's own text is."""
    named = lambda t, w: re.sub(r"\{([^}]+)\}", lambda m: w.get(m[1], m[1]), t)
    if s.get("first_from"):
        return "edit", *changed(f"{s['first'].rstrip('.')}. Everything else stays exactly the same: the people, their faces and clothes, the place, the light, the drawing or film style and the camera.", pictures(p, s), home(p) / s["first_from"])
    w, defs, files = {}, [], []
    for a, t, fs in sorted(pictures(p, s), key=lambda x: x[0].startswith("costume/")):   # a costume after its wearer
        if a.startswith("style/"):
            continue
        if a.startswith("place/") and not (s.get("pictures") or {}).get(a):   # its picture pulls every view into its own framing
            defs.append(f"The place: {t.rstrip('.')}.")
            w[a] = w[a.split("/")[1]] = "the place"
            continue
        tags = [f"<Picture {len(files) + i}>" for i in range(1, len(fs) + 1)]
        files += fs
        w[a] = w[a.split("/")[1]] = f"the {a.split('/')[0]} from {' and '.join(tags)}"
        wear = (s.get("clothes") or {}).get(a.split("/")[1])
        defs.append(f"{tagged(len(files) - len(fs), fs)}: {t.rstrip('.')}." + (f" Wears {named(wear, w)}." if wear else "") + (f" Worn by {w[c]}." if a.startswith("costume/") and (c := wearer(s, a)) in w else ""))
    if (look := styled(p, s))[1]:
        files += look[1]
        defs.append(f"<Picture {len(files)}>: only the style, its light, colours, line and grain: {look[0]}. Nothing that is seen on it appears.")
    return "make", f"{style_for(s, s.get('look'), s['first']) or 'A natural live-action film scene.'} One single full-frame picture, the first frame of a film shot. {named(s['camera'], w).rstrip('.')}. {named(s['first'], w).rstrip('.')}.{manner(p, s)} {' '.join(defs)}", files


def last_order(p, s, still):
    """The order for the last frame, made from the first one."""
    return changed(f"{s['then'].rstrip('.')}. Everything else stays exactly the same: the people, their faces and clothes, the place, the light, the drawing or film style and the camera.", pictures(p, s), still)


def owed(p):
    """Pictures made for a clip that nobody has passed yet. 3 of 3 cartoon clips failed on faults their pictures already had."""
    return {s[k]: f"{s['id']} {n}" for s in shots(p) for k, w, n in (("still", "first", "first"), ("end", "then", "last")) if s.get(k) and s.get(w) and s[k] not in s.get("passed", {})}


def asks(s, n):
    """What a first or last picture must answer before a clip is made from it."""
    return [f"Does it show this, all of it: {s['first' if n == 'first' else 'then']}?",
            "Are the people, clothes, place, light and drawing or film style unchanged, clean and without spots or noise?",
            "Is everything drawn right and in its place, hands included, with nothing stray, double, lettered or left over?",
            f"Would the clip's questions about its {'start' if n == 'first' else 'end'} get a yes from this picture: {' '.join(s.get('questions', []))}"]


def pick_picture(p, s, n, seen, by):
    x, k = shot(p, s), "still" if n == "first" else "end"
    if not x.get(k) or not (home(p) / x[k]).is_file():
        raise No(f"{s} has no finished {n} picture")
    f = home(p) / x[k]
    def drop():   # the last picture is made from the first one and goes with it; the files stay
        gone = {k, "end"} if k == "still" and x.get("then") else {k}
        save(home(p) / "shots" / f"{s}.json", {a: b for a, b in x.items() if a not in gone})
    others = [o["id"] for o in shots(p) if o["id"] != s and x[k] in (o.get("still"), o.get("end"))]
    try:
        judge(p, s, f, asks(x, n), seen, by, when=False, drop=drop)
    except No as e:
        raise No(f"{e}" + (f" Also used by {', '.join(others)}: give them the new picture." if others and "fails:" in str(e) else ""))
    x["passed"] = {**x.get("passed", {}), x[k]: by}
    x["of_pictures"] = {**x.get("of_pictures", {}), x[k]: gate.shown(p, x, gate.STILL if k == "still" else (*gate.STILL, "then"))}
    save(home(p) / "shots" / f"{s}.json", x)
    tune.judged(f, True, by)
    return f


def fresh(p, stem):
    """A new name for every try: pictures are kept."""
    n = 1
    while (home(p) / "stills" / f"{stem}{'' if n == 1 else f'-v{n}'}.png").exists():
        n += 1
    return stem + ("" if n == 1 else f"-v{n}")


BELOW = re.compile(r"trousers|pants|jeans|skirt|dhoti|lungi|sari|saree|shorts|salwar|dress|leggings|robe|gown|coat|poncho|uniform|suit|boots", re.I)
LEGS = re.compile(r"\b(trousers|pants|jeans|skirt|shorts|shoes?|sandals|boots|slippers|barefoot)\b", re.I)
CLOSE = re.compile(r"\bclose[- ]?up\b", re.I)
WHOLE = re.compile(r"\b(full[- ]body|whole body|head to (knees?|feet|toes?)|wide shot|full shot)\b", re.I)


def bare(view, words):
    """A figure seen below the waist whose words end at the shirt: the model invents the rest, another one each time."""
    return bool(WHOLE.search(view)) and not BELOW.search(words)


def go(p, only=None, extra=False, why=""):
    """One go: what each shot lacks, each job may use the pictures of the ones before it. Nothing is queued when one shot has a fault."""
    h, out = home(p), []
    todo = [s for s in shots(p) if only in (None, s["id"]) and not s.get("take")]
    for s in list(todo):   # its clip is in the queue already
        if any(re.search(rf"[\\/]takes[\\/]{re.escape(s['id'].lower())}-v\d+$", c) and str(h.resolve()).lower() in c for c in render.coming()):
            todo.remove(s)
            out.append(f"{s['id']}: its clip is in the queue")
        elif not why and takes(p, s["id"]):
            todo.remove(s)
            out.append(f"{s['id']}: its clip is made, picky answers (film.py pick); a new one needs --why")
    if not only and len(todo) > 1 and grade.on(h) and grade.lacks(p, "pilot"):
        raise No(f"one shot first, finished with sound and graded beside a real scene: film.py go {p} <shot>")
    for s in todo:
        grade.before_shot(h, s)
    plan_ = []
    for s in todo:
        i, new = s["id"], dict(s)
        for k, l in enumerate(talk(s)):
            if not l.get("voice") or (h / l["file"]).is_file() or soon(h / l["file"]):
                continue
            plan_.append((i, f"line {l.get('id')}" if k else "line", speech(h, l, l.get("say") or l["text"], (h / l["file"]).with_suffix("")), None))
        for k, w in (("still", "first"), ("end", "then")):   # a name for a picture nobody made yet: go names and makes it itself
            if s.get(k) and s.get(w) and not (h / s[k]).is_file() and not soon(h / s[k]):
                s.pop(k)
                new.pop(k)
        if s.get("first") and not s.get("still"):
            v, t, fs = first(p, s)
            (h / "stills").mkdir(exist_ok=True)
            o = fresh(p, i)
            (h / "stills" / f"{o}.txt").write_text(t, "utf-8")
            new["still"] = f"stills/{o}.png"
            plan_.append((i, "first", ["media.py", "image", v, *map(str, fs), "--text", f"@{h / 'stills' / f'{o}.txt'}", "--mp", "2", *(["--aspect", ":".join(size(p, True).split("x"))] if v == "make" else ["--hold"]), "--out", str(h / "stills" / o), "--wait", "1800"], new))
        if s.get("then") and not s.get("end"):
            if not new.get("still"):
                raise No(f"{i}: \"then\" needs a first picture")
            t, fs = last_order(p, s, h / new["still"])
            (h / "stills").mkdir(exist_ok=True)
            o = fresh(p, f"{i}-end")
            (h / "stills" / f"{o}.txt").write_text(t, "utf-8")
            new["end"] = f"stills/{o}.png"
            plan_.append((i, "last", ["media.py", "image", "edit", *map(str, fs), "--text", f"@{h / 'stills' / f'{o}.txt'}", "--mp", "2", "--hold", "--out", str(h / "stills" / o), "--wait", "1800"], new))
    lacks = tuple(f"no {k} " for k in ("recording", "still", "end"))
    if bad := [b for b in lint(p) if any(b.startswith((s["id"] + ":", s["id"] + " ")) for s in todo) and not any(x in b for x in lacks) and not ("is an end state" in b and next(s for s in todo if b.startswith(s["id"])).get("then"))]:
        raise No("; ".join(bad))
    for i, step, c, new in plan_:
        out.append(f"job {render.add(c, p, i, extra=extra, why=why, step=step)}: {i} {step}")
        if new:
            save(h / "shots" / f"{i}.json", new)
    left = owed(p)
    for s in todo:
        x = shot(p, s["id"])
        if w := [left[x[k]] for k in ("still", "end") if x.get(k) in left]:
            out.append(f"{s['id']}: no clip yet, picky must pass first: {', '.join(w)} (film.py pick), then go again")
            continue
        j, n = shoot(p, s["id"], why=why, extra=extra)
        out.append(f"job {j}: {s['id']} draft {n}")
    return out


def letters(t):
    """The words alone, small, one space between them. Vowel signs belong to the word: for \\w they are no letters, in any Indian script."""
    t = unicodedata.normalize("NFC", re.sub("[\u200b-\u200d\u2060\ufeff]", "", t.lower()))
    return " ".join("".join(c if unicodedata.category(c)[0] in "LMN" else " " for c in t).split())


def script_has(p, text):
    """A spoken or lettered line must stand in script.md word for word; True without a script."""
    f = home(p) / "script.md"
    if not f.is_file():
        return True
    t = f.read_text("utf-8")
    return f" {letters(text)} " in f" {letters(t)} " if letters(text) else bool(text.strip()) and text.strip().replace("\u2026", "...") in t.replace("\u2026", "...")   # "..." and "?!" have no letters


def tables(text):
    """[(names of the columns, rows)] of every table in a Markdown text."""
    out = []
    for block in re.findall(r"(?:^[ \t]*\|.*(?:\n|$))+", text, re.M):
        rs = [[c.strip().strip("*`").strip() for c in re.split(r"(?<!\\)\|", l.strip().strip("|"))] for l in block.strip().splitlines()]
        if len(rs) > 2 and all(re.fullmatch(r":?-+:?", c) for c in rs[1]):
            out.append(([c.lower() for c in rs[0]], rs[2:]))
    return out


def shot_key(t):
    """What a shot is called, however it is written: s01, 1, "Shot 1" are one; A1 and B1, street-1 and kitchen-1, s01-wide and s01-close are two; 1b is not 1."""
    ks = re.findall(r"\d+|[^\d\s]+", letters(t))
    return tuple(int(k) if k.isdecimal() else k for i, k in enumerate(ks) if not (k in ("s", "sh", "shot", "\u0936\u0949\u091f") and ks[i + 1:] and ks[i + 1].isdecimal()))


def first_sound(f):
    """The second in which a recording begins to sound."""
    log = subprocess.run(["ffmpeg", "-hide_banner", "-nostdin", "-i", str(f), "-vn", "-af", "silencedetect=noise=-45dB:d=0.05", "-f", "null", "-"], capture_output=True, text=True, errors="replace").stderr
    m = re.search(r"silence_start: (-?[\d.]+)[\s\S]*?silence_end: ([\d.]+)", log)
    return float(m[2]) if m and float(m[1]) < 0.05 else 0.0


def covered(p, name=None):
    """(what is missing, what is only worth a look, what was compared)"""
    f, h = home(p) / "script.md", home(p)
    if not f.is_file():
        raise No("no script.md")
    if name and not (h / f"{name}.json").is_file():
        raise No(f"no {name}.json")
    text, ss, name = f.read_text("utf-8"), shots(p), name or "edit"
    same = lambda a, b: letters(media.unsaid(a)) == letters(media.unsaid(b))
    short = lambda x: letters(x).replace(" ", "")
    who_of = lambda l: (l.get("who") or "?").split("/")[-1]
    out, note, have, done = [], [], {shot_key(s["id"]): s for s in ss}, []
    def found(cell):
        """The shots a cell of the plan means, None for one that is not there."""
        k = shot_key(cell)
        if k in have:
            return [(cell, have[k])]
        if m := re.fullmatch(r"\s*(?:shots?\s+)?([^\W\d_]*)(\d+)([a-z]?)\s*(?:-|\u2013|\u2014|to)\s*(?:shots?\s+)?([^\W\d_]*)(\d+)([a-z]?)\s*", cell, re.I):   # 1-3, B1-B3, s01-s03, 2a-2c
            pre, a, x, pre2, b, y = m.groups()
            if pre2.lower() in ("", pre.lower()):
                if not x and not y and 0 < int(b) - int(a) < 100:
                    return [z for n in range(int(a), int(b) + 1) for z in found(f"{pre}{n}")]
                if x and y and int(a) == int(b) and x.lower() < y.lower():
                    return [z for n in range(ord(x.lower()), ord(y.lower()) + 1) for z in found(f"{pre}{a}{chr(n)}")]
        if (bare := re.sub(r"\s*\([^)]*\)\s*$", "", cell)) not in ("", cell):   # 1 (2 takes)
            return found(bare)
        if len(ps := [x for x in re.split(r"\s*(?:[,/+&]|\band\b)\s*", cell) if x]) > 1:
            return [x for y in ps for x in found(y)]
        ends = [s for q, s in have.items() if len(q) == len(k) + 2 and q[2:] == k]   # sc1-s01 for 1, when only one shot ends so
        return [(cell, ends[0] if len(ends) == 1 else None)]
    lines = {l["id"]: (s, l) for s in ss for l in talk(s) if l.get("id")}
    named = [(x, l[:l.index("(id:")].strip(" *#-:") if k == 0 else "") for l in text.splitlines() for k, x in enumerate(re.findall(r"\(id: *([\w-]+)\)", l))]
    n_lines = n_shots = 0
    for head, rows in tables(text):
        if head[0] == "line":
            for r in rows:
                i, row = r[0], dict(zip(head, r))
                n_lines += 1
                if i not in lines:
                    out.append(f"line {i} ({row.get('speaker', '?')}) is in no shot: {next((c for c in r[1:] if len(c.split()) > 2), '')}")
                    continue
                s, l = lines[i]
                if not any(same(c, l.get("text", "")) for c in r[1:]):
                    out.append(f"line {i}: {s['id']} says '{l.get('text', '')}', the script has other words")
                a, b = short(row.get("speaker") or ""), short(who_of(l))
                if a and a not in b and b not in a and not any(short(x) == b and a in short(t) for x, t in named):
                    if a.isascii():
                        out.append(f"line {i}: {row['speaker']} in the script, {l.get('who')} in {s['id']}")
                    elif (t := f"{row['speaker']} in the script, {l.get('who')} in the shots: the same person?") not in note:
                        note.append(t)
                if row.get("shot") and s["id"] not in [x["id"] for _, x in found(row["shot"]) if x]:
                    note.append(f"line {i}: shot {row['shot']} in the script, {s['id']} in the film")
        elif head[0] == "shot":
            for r in rows:
                row = dict(zip(head, r))
                for cell, s in found(r[0]) if letters(r[0]) else []:   # "-": the shot of the row above
                    n_shots += 1
                    if not s:
                        out.append(f"shot {cell} of the plan does not exist: {next((c for c in r[1:] if len(c.split()) > 2), '')[:90]}")
                    elif cell == r[0] and re.fullmatch(r"[\d.]*\d", sec := row.get("seconds", "")) and abs(float(sec) - s["seconds"]) > 0.3 * float(sec):
                        note.append(f"{s['id']}: {sec} s in the plan, {s['seconds']:g} s now")
    if n_lines:
        done.append(f"{n_lines} lines")
    elif re.search(r"\bno (spoken )?(lines|words|dialogue)\b|silent film", text, re.I) and not lines:
        done.append("no lines, as the script says")
    else:
        note.append("the script has no table of lines (| Line | Shot | Speaker | words |): spoken words were NOT compared")
    if n_shots:
        done.append(f"{n_shots} shots")
    else:
        note.append("the script has no table of shots (| Shot | Seconds | ... |): the plan was NOT compared")
    pins = load(h / "project.json").get("assets", {})
    parts = lambda x: set(letters(x.split("/")[-1]).split())
    ids = list(dict.fromkeys(x for x, _ in named))
    for x in ids:
        if any(short(x) == short(a.split("/")[1]) for a in pins):
            continue
        near = [a for a in pins if parts(x) <= parts(a) or parts(a) <= parts(x)]
        (note if near else out).append(f"{x}: named in the script, " + (f"no asset of that name; is it {' or '.join(near)}?" if near else "no asset pinned"))
    if ids:
        done.append(f"{len(ids)} names")
    used = {a for s in ss for a in s.get("assets", [])}
    note += [f"{a}: pinned, in no shot" for a in pins if a not in used and a.split("/")[0] in ("character", "place", "prop")]
    if (h / f"{name}.json").is_file():
        e, words_ = load(h / f"{name}.json"), {i: l.get("text", "") for i, (s, l) in lines.items()}
        if (m := re.search(r"-([a-z]{2,3})(?:-\d+x\d+)?$", name)) and (t := h / "lines" / f"{m[1]}.json").is_file():   # a dubbed cut speaks the other language
            words_ |= {i: x for i, x in load(t).items() if i in words_}
        cut_ = {c.get("shot") for c in e.get("clips", [])}
        out += [f"{f}: in {name}.json, but there is no such file" for f in dict.fromkeys(c["file"] for c in e.get("clips", []) if c.get("file")) if not (h / f).is_file()]
        out += [f"{s['id']}: not in {name}.json" for s in ss if s["id"] not in cut_]
        said, total = cutting.spoken(h, e), cutting.starts(e)[1]
        for i, t in words_.items():
            mine = [x for x in said if same(t, x[6])]
            if not mine:
                out.append(f"line {i}: nobody says it in {name}.json")
            elif not any(same(t, x[2]) for x in mine) and not same(t, got := " ".join(x[2] for x in mine)):
                out.append(f"line {i}: cut off in {name}.json, only '{got}' is heard")
            else:
                laid = [o for o in e.get("sounds") or [] if o.get("text") and o.get("db", 0) > -40 and same(o["text"], t) and not o.get("loop_to")]
                if laid and len(laid) == len(mine):   # nobody but these says it: do they reach from its first word to its last?
                    heard = sorted((o.get("from", 0), o.get("from", 0) + min(o.get("seconds") or 1e9, total - o["at"])) for o in laid)
                    at, end = heard[0]
                    for x, y in heard[1:]:
                        if x > end + 0.15:
                            out.append(f"line {i}: {laid[0]['file']} from {end:.1f} to {x:.1f} s is not heard in {name}.json")
                        end = max(end, y)
                    f = h / laid[0]["file"]
                    if at > first_sound(f) + 0.15:
                        out.append(f"line {i}: {laid[0]['file']} starts at {at:.1f} s in {name}.json, after its first word")
                    if end < media.probe(f)["said"] - 0.15:
                        out.append(f"line {i}: {laid[0]['file']} is stopped after {end:.1f} s in {name}.json, before its last word")
        done.append(f"the cut {name}.json")
    return out, note, done if n_lines or n_shots else []


def same_place(a, b):
    at = lambda s: {x for x in s.get("assets") or [] if x.startswith("place/")} or {s.get("scene")}
    return bool(at(a) & at(b) - {None})


STILLED = re.compile(r"\b(restrained|motionless|unmoving|barely moves?|(?:stays?|keeps?|holds?|remains?|quite|very|completely|perfectly) still|frozen|slowly|calm(?:ly)?|subtle|subtly|steady|steadily)\b", re.I)
PRETTY = re.compile(r"\b(strikingly?|beautiful(?:ly)?|gorgeous|stunning|perfect(?:ly)?|flawless|pretty|handsome|attractive|glamorous|model-like)\b", re.I)
MOVES = re.compile(r"\b(push(?:es|ing)?[ -]?in|pull(?:s|ing)?[ -]?(?:out|back)|dolly (?:in|out)|zoom(?:s|ing)? (?:in|out))\b", re.I)


# ---- lint: faults before GPU time
SHOT = {"id", "act", "sequence", "guessed", "alive", "rests", "scene", "seconds", "from", "assets", "clothes", "action", "camera", "sound", "look", "line", "cuts", "questions", "before", "after", "sides", "cross", "move_why", "words", "pictures", "faces", "first", "first_from", "still", "then", "end",
        "take", "seen", "seen_by", "seed", "of", "of_pictures", "passed", "proves", "thread", "spoiler", "layer", "size"}
CUT = {"at", "camera", "action", "line", "sides", "over", "cross", "look", "sound", "move_why", "still"}
LINE = {"id", "who", "text", "say", "language", "how", "file", "at", "voice", "voice_text", "feel", "speed", "heard"}


def lint(p):
    out, ss = gate.stale(p), shots(p)
    ps, by = story.promises(p)
    out += [f"script.md promises {k}, no shot has \"proves\": [\"{k}\"]: {t[:90]}" for k, t in ps.items() if not by[k]] + [f"{', '.join(v)}: proves {k}, but script.md has no line {k}:" for k, v in by.items() if k not in ps]
    if len(ss) > 12 and not any(s.get("scene") for s in ss):
        out.append(f"{len(ss)} shots and none says its \"scene\": orders, radio cuts and grades go scene by scene")
    if not ss:
        return ["no shots/*.json"]
    ids = [s.get("id") for s in ss]
    for f, s in zip(sorted((home(p) / "shots").glob("*.json")), ss):
        i = f.stem
        bad = [k for k in ("id", "seconds", "assets", "action", "camera", "questions") if not s.get(k)]
        if bad:
            out.append(f"{i}: missing {', '.join(bad)}")
            continue
        for where, x, known_ in [("", s, SHOT), *(("cut ", c, CUT) for c in s.get("cuts") or []), *(("line ", l, LINE) for l in talk(s))]:
            out += [f"{i}: {where}field \"{k}\" is not known" + (f", you mean \"{near[0]}\"?" if (near := difflib.get_close_matches(k, known_, 1)) else "") for k in x if k not in known_ and not k.endswith("note")]
        for l in talk(s):
            import sounds   # late: heavy
            if l.get("feel") and l["feel"] not in sounds.FEELING:
                out.append(f"{i}: feel \"{l['feel']}\": one of {', '.join(sounds.FEELING)}")
            if l.get("feel") and l.get("speed"):
                out.append(f"{i}: a line has feel or speed, not both: the feeling sets its own pace")
            if l.get("language") and (seen := TONGUE.get(media.language(l["text"]))) and l["language"] != seen and not (seen == "Hindi" and l["language"] in ("Marathi", "Nepali", "Sanskrit")):
                out.append(f"{i}: language {l['language']}, but its letters are {seen}")
        for a in s.get("assets", []):
            if a.split("/")[0] in ("voice", "music", "sound"):
                out.append(f"{i}: {a} is heard, not seen: a voice belongs to its line (\"voice\"), music and sound to the cut")
            if a.startswith("costume/") and any(x.startswith("character/") for x in s["assets"]) and not wearer(s, a):
                out.append(f"{i}: who wears {a}? \"clothes\": {{\"<name>\": \"{{{a.split('/')[1]}}}\"}}")
        try:
            if len(fs_ := prompt(p, s)[1]) > 9:
                out.append(f"{i}: {len(fs_)} pictures go into the clip, the model takes 9: name fewer views in \"pictures\", or put what is small into the first picture")
        except (No, KeyError, TypeError, AttributeError, OSError):
            pass   # said by another line
        if s["id"] != i or ids.count(i) > 1:
            out.append(f"{i}: id {s['id']} does not fit the file name")
        for k in ("action", "camera", "look", "sound"):
            for _, v in views(s):
                if m := WORD.search(v.get(k) or ""):
                    out.append(f"{i}: '{m[0]}' in {k}: the model draws what it reads, say what is there")
        text_ = " ".join(str(v.get(k) or "") for _, v in views(s) for k in ("action", "camera")) + f" {s.get('look') or ''} {s.get('first') or ''}"
        if len(m := [x[0].lower() for x in STILLED.finditer(text_)]) > 1:   # 27 of 27 shots said so, and everybody stood like a statue
            out.append(f"{i}: {len(m)} words that hold people still ({', '.join(sorted(set(m)))}): one at most. Say what moves")
        if m := PRETTY.search(text_):
            out.append(f"{i}: '{m[0]}' gives the average advertising face: say WHAT is attractive (a dimple, strong brows, a crooked smile)")
        if any(a.startswith("character/") for a in s["assets"]) and s.get("faces") is not False and not s.get("alive"):
            out.append(f"{i}: \"alive\" is missing: what the hands and the body do meanwhile, and the one reaction that comes a moment late")
        most = 12 if s.get("cuts") else 8
        if not 3 <= len(s["questions"]) <= most:
            out.append(f"{i}: {len(s['questions'])} questions, wanted 3 to {most}")
        for k, (_, v) in enumerate(views(s), 1):   # the owner: a camera that creeps to a face while somebody speaks looks like AI
            if v.get("line") and not v.get("move_why") and (not re.search(r"\bstatic\b", v.get("camera") or "", re.I) or MOVES.search(v["camera"])):
                out.append(f"{i}: picture {k}: the camera may move while somebody speaks: begin with \"Static Shot\", or \"move_why\": \"<who moves, what it reveals, or the turn of the scene>\"")
        last = s.get("from", 0)
        for n, c in enumerate(s.get("cuts") or [], 2):
            if lost := [k for k in ("at", "camera", "action", "over") if not c.get(k)]:
                out.append(f"{i}: cut {n} is missing {', '.join(lost)}" + (": say what goes on across it, a movement, a look or a sound" if "over" in lost else ""))
            elif c["at"] < last + 1 or c["at"] > s.get("from", 0) + s["seconds"] - 1:
                out.append(f"{i}: cut {n} at {c['at']:g} s: each picture of a take needs a second at least, in order, inside it")
            last = c.get("at", last)
        vs = views(s)
        for k, (at, v) in enumerate(vs):   # a line belongs to the picture it is written under
            to = vs[k + 1][0] if k + 1 < len(vs) else 1e9
            if v.get("line") and s.get("cuts") and not at <= v["line"].get("at", 0.6) < to:
                out.append(f"{i}: the line at {v['line'].get('at', 0.6):g} s is written under the picture from {at:g} s on: move it or its \"at\"")
        if "end" not in s and (m := ENDS.search(views(s)[-1][1].get("action") or "")):
            out.append(f"{i}: '{m[0]}' is an end state: give \"end\" a picture of the last frame, or \"end\": false when it does not matter")
        if s["seconds"] > 14:
            out.append(f"{i}: longer than one take can be")
        ends_ = 0.0
        for l in talk(s):
            if s.get("cuts") and not l.get("id"):
                out.append(f"{i}: the line '{l.get('text', '')}' has no \"id\"")
            if l.get("at", 0) < ends_:
                out.append(f"{i}: the line at {l.get('at', 0):g} s starts before the one ahead of it ends ({ends_:.1f} s)")
            if (home(p) / l.get("file", "-")).is_file():
                ends_ = l.get("at", 0) + media.probe(home(p) / l["file"])["seconds"]
            if not script_has(p, l.get("text", "")):
                out.append(f"{i}: the line '{l.get('text', '')}' is not in script.md word for word: change the one that is wrong")
            if media.unsaid(l.get("text", "")) != " ".join(l.get("text", "").split()):
                out.append(f"{i}: a sigh or laugh stands in \"text\": put it into \"say\", captions show \"text\"")
            elif l.get("say") and (bad := media.strange(l["say"])):
                out.append(f"{i}: the voice reads [{bad[0]}] aloud: it knows [" + "], [".join(media.FEEL) + "]")
            elif l.get("say") and media.unsaid(l["say"]) != " ".join(l.get("text", "").split()):
                out.append(f"{i}: \"say\" has other words than \"text\"")
            a = home(p) / l.get("file", "-")
            if l["who"] not in s["assets"] and not l.get("heard"):
                out.append(f"{i}: the speaker {l['who']} is not in assets")
            if soon(a):
                pass
            elif not a.is_file():
                out.append(f"{i}: no recording {l.get('file')}")
            elif (e := l.get("at", 0) + media.probe(a)["said"]) > s.get("from", 0) + s["seconds"]:
                out.append(f"{i}: the line ends at {e:.1f} s, after the cut")
        try:
            pins = load(home(p) / "project.json")["assets"]
            for a, text, _ in pictures(p, s):
                if a.startswith("character/") and s.get("faces") is not False and bare(" ".join(v.get("camera") or "" for _, v in views(s)), f"{text} {(s.get('clothes') or {}).get(a.split('/')[1], '')}"):
                    out.append(f"{i}: {a} is seen below the waist, but no words say what is worn there: add it to \"clothes\"")
                if s.get("still") and a.startswith("character/") and all(CLOSE.search(v.get("camera") or "") and not WHOLE.search(v["camera"]) for _, v in views(s)) and (m := LEGS.search(f"{text} {(s.get('clothes') or {}).get(a.split('/')[1], '')}")):
                    out.append(f"{i}: a close-up, and the words of {a} name '{m[0]}': the take would open wider than its still. Name only what the still shows: \"words\" or \"clothes\"")
                far = [c for c in pins if c.startswith("character/") and c not in s["assets"] and re.search(rf"\b{re.escape(c.split('/')[1])}\b", text, re.I)]
                if far:
                    out.append(f"{i}: the words of {a} name {', '.join(far)}, not in this shot: the model would draw them. Give \"words\" for it")
        except No as e:
            out.append(str(e))
        for k, w in (("still", "first"), ("end", "then")):
            if s.get(k) and not (home(p) / s[k]).is_file() and not soon(home(p) / s[k]):
                out.append(f"{i}: no {k} {s[k]}" + ("" if s.get(w) else f": give \"{w}\" (what it shows) and go makes it"))
    stood = {}   # who was last seen on which side, as long as the film stays in one place; a detail between two shots does not make the viewer forget
    seen_ = [{"assets": s.get("assets"), "scene": s.get("scene"), **v, "id": s.get("id"), "before": s.get("before") if v is s else {}, "after": s.get("after") if k == len(views(s)) - 1 else {}} for s in ss for k, (_, v) in enumerate(views(s))]
    for a, b in zip(seen_, seen_[1:]):
        stood = {**stood, **{who: (side, a.get("id")) for who, side in (a.get("sides") or {}).items()}} if same_place(a, b) else {}
        for who, side in (b.get("sides") or {}).items():
            if who in stood and stood[who][0] != side and not b.get("cross"):
                out.append(f"{stood[who][1]} -> {b.get('id')}: {who} jumps from {stood[who][0]} to {side} of the picture: turn the camera's place, or \"cross\": \"<why it is right>\"")
        for k, v in (a.get("after") or {}).items():
            if k in (b.get("before") or {}) and b["before"][k] != v and k not in str(b["before"].get("handover", "")).lower():
                out.append(f"{a.get('id')} -> {b.get('id')}: {k} is '{v}', then '{b['before'][k]}'")
    return out


# ---- takes: judge, pick, plan
def takes(p, s):
    return sorted((f for f in (home(p) / "takes").glob(f"{s}-v*.mp4") if not f.stem.endswith("-guide")), key=lambda f: int(re.search(r"-v(\d+)", f.name)[1]))


def boxed(p, f, bad):
    """An answer may end with the place, [x,y,w,h] in shares of the picture: the one who repairs it gets a picture with red boxes."""
    g = {}
    for t in bad:
        if m := re.search(r"\[([\d., ]+)\]\W*$", t):
            v = [float(x) for x in re.findall(r"\d*\.?\d+", m[1])]
            at = re.search(r"@ ?(\d+(?:\.\d+)?)", t)
            g.setdefault(float(at[1]) if at else 0.0, []).append((tuple(v), re.sub(r"\s*\[[\d., ]+\]\W*$", "", t)))
    out = []
    import look
    for at, b in g.items():
        try:
            out.append(str(look.mark(f, [x for x in b if len(x[0]) == 4], at, home(p) / "faults" / f"{f.stem}{f'-{at:g}s' if at else ''}.png")))
        except Exception as e:   # the verdict counts, with or without its picture
            out.append(f"(no marked picture: {str(e)[:120]})")
    return f" Marked: {', '.join(out)}" if out else ""


def judge(p, item, f, q, seen, by, when=True, drop=None):
    """One answer per question by someone who did not make it. A no is recorded and refused; drop() takes the rejected file out of the film or page."""
    disputed(p, item)
    r = [t.strip() for t in seen.split(";") if t.strip()]
    if len(r) != len(q) or not all(re.match(r"(yes|no|unsure)\b" + (r".*@ ?\d" if when else ""), t, re.I) for t in r):
        raise No(f"{item}: {len(q)} answers wanted, split by ';', each " + ("'yes @<second>', 'no @<second> <what is seen>' or 'unsure @<second> <what to look at>'" if when else "'yes', 'no <what is seen>' or 'unsure <what to look at>'") + ": " + " | ".join(q))
    if by not in ("picky", "matchy") and not by.startswith("owner: "):   # bossy once passed 8 panels, picky found 3 real faults in them
        raise No("--by picky, matchy or owner: nobody else passes a take")
    if by == called(((load(home(p) / "project.json").get("working") or {}).get(item) or {}).get("by")):
        raise No(f"{by} made this: another one judges it (picky)")
    must = [(a, t) for a, t in zip(q, r) if not a.lower().startswith(("nice:", "ear:"))]   # ear: only the owner's ear can judge it: story.py brief
    if odd := [t for _, t in must if t.lower().startswith("yes") and gate.doubt(t)]:   # "yes, but her hand has six fingers" once passed
        raise No(f"{item}: nothing recorded. A yes with a doubt in it is a no or an unsure: {'; '.join(odd)}")
    old = tune.refusal(f)   # a discussion counts for the take that was refused before it, not for the next one
    pj = load(home(p) / "project.json")
    v, again = gate.word(pj, item, f), f"studio.py split {p} {item} \"<the question>\" --file {f.parent.name}/{f.name}"
    if not by.startswith("owner") and v and v[0] == "no":
        raise No(f"{f.name}: the discussion about it ended with no: a new take, or {again} with something the judges did not know")
    settled = old and v and v[0] == "yes" and v[1] >= old.get("at", "")
    if not by.startswith("owner") and not settled and not any(t.lower().startswith("no") for _, t in must) and old:   # one clean look never clears a failure
        raise No(f"{f.name} was refused by {called(old.get('by')) or 'a judge'}: {old['why']}. A second look does not undo that: a new take, or {again}")
    if bad := [f"{a} -> {t}" for a, t in must if t.lower().startswith("no")]:
        tune.judged(f, False, by, "; ".join(bad))
        if drop:
            drop()
        raise No(f"{f.name} fails: {'; '.join(bad)}. {render.LADDER}" + boxed(p, f, [t for _, t in must if t.lower().startswith("no")]))
    if open_ := [f"{a} -> {t}" for a, t in must if t.lower().startswith("unsure")]:
        raise No(f"{f.name}: nothing recorded, look closer or show the owner: {'; '.join(open_)}")


def disputed(p, item):
    """Nothing is made or passed while judges discuss it, or while such a discussion waits for the owner. A page stops its panels."""
    d = load(home(p) / "project.json")
    here = lambda i: item == i or item.startswith(i + "-")
    if [x for x in d.get("splits", []) if here(x["item"]) and not x.get("end")]:
        raise No(f"{item}: two judges disagree and it is not settled yet: studio.py splits {p}")
    if [a for a in d.get("asks", []) if a.get("split") and not a.get("answer") and any(here(b) for b in a["blocks"])]:
        raise No(f"{item}: the judges' question waits for the owner")


def asked(p, item):
    if q := [a for a in load(home(p) / "project.json").get("asks", []) if not a.get("answer") and item in a["blocks"]]:
        raise No(f"{item} waits for the owner: {q[0]['q']}")
    disputed(p, item)


def seed_of(p, f):
    o = str(f)[:-4]
    return next((int(j["cmd"][j["cmd"].index("--seed") + 1]) for j in render.jobs() if o in j["cmd"] and "--seed" in j["cmd"]), int(re.search(r"-v(\d+)", f.name)[1]))


def agreed(words):
    try:
        return bool(yes(words, "it"))
    except No:
        return False


def owners(a, seen):
    """--by owner counts only with the owner's own words beside it."""
    said = a[a.index("--owner-said") + 1] if "--owner-said" in a[:-1] else ""
    if not said:
        raise No("--by owner needs --owner-said \"<their words>\"")
    if not re.search(r"(^|;)\s*(no|unsure)\b", seen, re.I):
        yes(said, "this take")
    return said if heard(said) else f"{said} (unconfirmed: these words are in no message of the owner here)"


def signed(a, seen):
    """Who passes it, from --by. The owner's name is built here from their own words, never typed: --by "owner: great" once passed a refused take."""
    by = a[a.index("--by") + 1] if "--by" in a[:-1] else ""
    if by == "owner":
        return f"owner: {owners(a, seen)}"
    if by.lower().startswith("owner"):
        raise No("--by owner --owner-said \"<their words>\"")
    return by


def pick(p, s, n, seen, by=""):
    f = home(p) / "takes" / f"{s}-v{int(n)}.mp4"
    x = shot(p, s)
    if not f.is_file():
        raise No(f"no take {f.name}")
    def drop():
        if x.get("take") == f"takes/{f.name}":
            save(home(p) / "shots" / f"{s}.json", {k: v for k, v in x.items() if k not in ("take", "seen", "seen_by", "seed", "of")})
    m = f.with_name(f.name + ".match.json")
    if x.get("still") and m.is_file() and (db := load(m).get("first", 99)) < 20:
        raise No(f"{f.name} does not open on its still ({db:g} dB, wanted 20): the model made a picture of its own. Take out words the still does not show, or give a later \"from\" and a new still")
    judge(p, s, f, x.get("questions", []), seen, by, drop=drop)
    x.update(take=f"takes/{f.name}", seen=seen, seen_by=by, seed=seed_of(p, f), of=gate.shown(p, x))
    save(home(p) / "shots" / f"{s}.json", x)
    tune.judged(f, True, by)
    return f


def loudness(f):
    """Level in dB of every 50 ms, only the range of voices."""
    import numpy as np
    b = subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-i", str(f), "-vn", "-af", "highpass=f=150,lowpass=f=4000", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True).stdout
    x = np.frombuffer(b[:len(b) // 3200 * 3200], np.float32).reshape(-1, 800)
    return 20 * np.log10(np.sqrt((x ** 2).mean(1)) + 1e-6)


def unasked(p, s, f):
    """The model likes to add a word of its own, and the mouth moves with it: sound about as loud as the line, in the used part, where no line is spoken.
    Measured 29 Dec 2026 on 22 takes of one film: both bad ones were named, and one old take whose line had moved since. A door or a loud hum may be named too: it says look, it refuses nothing."""
    try:
        import numpy as np
        x = shot(p, s)
        said = [l for l in talk(x) if l.get("file") and (home(p) / l["file"]).is_file()]
        if not said or len(said) < len(talk(x)):
            return "not checked for sound nobody asked for: " + ("a line has no recording" if talk(x) else "no line to compare with, so listen whether somebody speaks")
        e, top = loudness(f), -99.0
        if not len(e):
            return "not checked for sound nobody asked for: the take has none"
        line = np.zeros(len(e), bool)
        for l in said:
            v = loudness(home(p) / l["file"])
            k = int(l.get("at", 0.6) * 20) + np.where(v > v.max() - 35)[0]
            k = np.unique(np.concatenate([k + n for n in range(-4, 6)]))   # lips and echo reach a little further than the word
            k = k[(k >= 0) & (k < len(e))]
            if len(k):
                line[k], top = True, max(top, float(np.percentile(e[k], 85)))
        a = x.get("from", 0)
        t = np.arange(len(e)) / 20
        loud = [*(~line & (e > top - 12) & (t >= a - 0.01) & (t < a + x["seconds"])), False]
        out, b = [], None
        for n, on in enumerate(loud):
            b = n if on and b is None else b
            if not on and b is not None:
                out, b = out + ([f"{b / 20:.2f} to {n / 20:.2f} s"] if n - b >= 3 else []), None
        return f"LOOK: sound about as loud as the line where no line is spoken, {', '.join(out[:5])}: does a mouth move there? Then cut it off with \"from\" or \"seconds\", or shoot again" if out and top > -60 else ""
    except Exception as x:   # the verdict is written already
        return f"not checked for sound nobody asked for: {type(x).__name__}: {x}"


def plan(p):
    """Minutes left as a range: everything right at once, or as many tries as this PC needed so far."""
    pr, js = load(home(p) / "project.json"), render.jobs()
    done = [r for r in tune.rows("jobs.jsonl") if r["tag"] == "video.make" and r["ok"]]
    def mins(size):
        px = lambda t: [int(v) for v in t.split("x")]
        a = px(size)
        same = [r["seconds"] / px(r["size"])[2] for r in done if sorted(px(r["size"])[:2]) == sorted(a)][-20:]
        return sorted(same)[len(same) // 2] if same else None
    g = {}
    for j in js:
        if j["cmd"][:3] == ["media.py", "video", "make"] and j["shot"]:
            g[(j["project"], j["shot"], j.get("step", ""))] = g.get((j["project"], j["shot"], j.get("step", "")), 0) + 1
    out, low, high = [], 0.0, 0.0
    for st, sz in (("", size(p, False)), ("final", size(p, True))):
        n = [v for (_, _, t), v in g.items() if t == st]
        tries, m = max(1.0, sum(n) / len(n)) if n else 1.5, mins(sz)
        todo = [s for s in shots(p) if (not s.get("take") if st == "" else not is_final(p, s))]
        if todo and m is None:
            out.append(f"{len(todo)} {st or 'draft'} takes at {sz}: never measured")
            continue
        sec = sum((s["seconds"] + s.get("from", 0) + 0.3) * 24 * (m or 0) for s in todo)
        low, high = low + sec / 60, high + sec * tries / 60
        out.append(f"{len(todo)} {st or 'draft'} takes at {sz}" + (f", {tries:.1f} tries each so far" if todo else ""))
    if not pr.get("planned") and high:   # kept, so that the next plan can learn how far off this one was: render.py tries
        save(home(p) / "project.json", {**pr, "planned": [round(low), round(high)]})
    if q := [a for a in pr.get("asks", []) if not a.get("answer")]:
        out.append(f"{len(q)} questions wait for the owner")
    return "\n".join(out + [f"GPU time left: {low:.0f} to {high:.0f} min, without pictures, sounds and upscale"])


# ---- shoot: queue the takes
def is_final(p, s):
    """The picked take was made as a final."""
    return bool(s.get("take")) and any(j.get("step") == "final" and str(home(p) / s["take"])[:-4] in j["cmd"] for j in render.jobs())


def shoot(p, s, final=False, seed=None, extra=False, why=""):
    x = shot(p, s)
    old = [] if final else [o for o in gate.stale(p) if x.get("take") and o.startswith(f"{s}: {x['take']} was passed")]   # the shot asks for something new: that is what a new draft is for
    if bad := [b for b in lint(p) if b.startswith((s + ":", s + " ")) and b not in old]:
        raise No("; ".join(bad))
    if final:
        if not x.get("take"):
            raise No(f"{s}: no picked draft. look.py sheet, then film.py pick {p} {s} <n> \"<answers>\": a final of an unseen draft was made twice")
        if seed is None:
            seed = x.get("seed") or seed_of(p, home(p) / x["take"])
    asked(p, s)
    grade.before_shot(home(p), x)
    if w := [owed(p)[x[k]] for k in ("still", "end") if x.get(k) in owed(p)]:   # also beside an older take: a new first picture is judged first
        raise No(f"{s}: picky must pass the picture first: {', '.join(w)}. film.py pick {p} {w[0]} \"yes; no <what>; ...\" --by picky: " + " | ".join(asks(shot(p, w[0].split()[0]), w[0].split()[1])))
    if final and round((x["seconds"] + x.get("from", 0) + 0.3) * 24) > 243 and size(p, True) in ("1344x768", "768x1344"):
        raise No(f"{s}: {x['seconds'] + x.get('from', 0):g} s at full size: over 10 s a step takes 4 times as long (9 min for 243 pictures, 37 for 328). Split the shot at a cut")
    text, files = prompt(p, x)
    d = home(p) / "takes"
    d.mkdir(exist_ok=True)
    waiting = [int(m[1]) for j in render.jobs() if j["project"] == p for c in j["cmd"] if (m := re.search(rf"[\\/]{re.escape(s)}-v(\d+)$", str(c)))]
    n = max([0, *waiting, *(int(re.search(r"-v(\d+)", f.name)[1]) for f in takes(p, s))]) + 1
    t = d / f"{s}-v{n}.txt"
    t.write_text(text, "utf-8")
    c = ["media.py", "video", "make", *map(str, files), "--text", f"@{t}", "--seconds", str(x["seconds"] + x.get("from", 0) + 0.3), "--size", size(p, final),
         "--seed", str(n if seed is None else seed), "--out", str(d / f"{s}-v{n}"), "--wait", "1800"]
    if x.get("still"):
        c += ["--first", str(home(p) / x["still"])]
    if x.get("end"):
        c += ["--last", str(home(p) / x["end"])]
    for k, l in enumerate(talk(x)):
        at, f = str(l.get("at", 0.6)), str(home(p) / l["file"])
        c += ["--also", f"{at}={f}"] if k else ["--say", f, "--say-at", at]
    return render.add(c, p, s, extra=extra, why=why, step="final" if final else ""), n


# ---- cut: titles, marks, the film
def begin(p):
    f = home(p) / "edit.json"
    if f.exists():
        raise No("edit.json exists: change it by hand")
    clips, sounds, t = [], [], 0.0
    for s in shots(p):
        if not s.get("take"):
            raise No(f"{s['id']} has no picked take: film.py pick")
        c = home(p) / s["take"]
        a = s.get("from", 0.0)
        clips.append({"shot": s["id"], "file": str(c.relative_to(home(p))).replace("\\", "/"), "from": a, "to": a + s["seconds"], "db": -99 if talk(s) else -6})
        for l in talk(s):   # the clean recording lies over the picture, the take's own voice is off
            sounds.append({"file": l["file"], "at": round(t + l.get("at", 0.6) - a, 3), "db": 0, "text": l["text"]})
        t += cutting.length(clips[-1])   # whole pictures, as the cut lays them: 40 raw lengths drift by most of a second
    save(f, {"size": size(p, True), "clips": clips, "sounds": sounds, "captions": "file"})
    return f


def stamp(t):
    m = round(t * 1000)
    return f"{m // 3600000:02d}:{m // 60000 % 60:02d}:{m // 1000 % 60:02d},{m % 1000:03d}"


def rows(parts, total):
    """Captions in reading pieces, none over the next: [(from, to, text)]. parts: [(from, to, text, [[from, to, word]] or None)]"""
    raw, out = sorted((x for a, b, t, ws in parts for x in words.phrases(ws or words.spread(t, a, b))), key=lambda x: x[0]), []
    while raw:   # two who speak at once stand under each other; when that is too much, they share the time
        g = [raw.pop(0)]
        while raw and raw[0][0] < max(x[1] for x in g) - 0.15 and raw[0][0] - g[0][0] < max(0.8, min(1.2, sum(words.need(x[2]) for x in g))):
            g.append(raw.pop(0))
        a, b = g[0][0], max(x[1] for x in g)
        if len(g) == 2 and all("\n" not in x[2] and len(x[2]) <= words.LINE - 2 for x in g):
            g = [(a, b, f"- {g[0][2]}\n- {g[1][2]}")]
        elif len(g) > 1:
            t, all_ = a, sum(max(words.need(x[2]), 1.2) for x in g)
            for k, x in enumerate(g):
                g[k] = (t, t + (b - a) * max(words.need(x[2]), 1.2) / all_, x[2])
                t = g[k][1]
        out += g
    for k, (a, b, t) in enumerate(out):
        a = max(a, out[k - 1][1]) if k else a
        room = out[k + 1][0] - 0.04 if k + 1 < len(out) else total
        out[k] = (a, max(min(max(b, a + 1.0, a + words.need(t)), room), a + 0.1), t)
    return out


def srt(f, rs):
    f.write_text("\n".join(f"{i}\n{stamp(a)} --> {stamp(b)}\n{t}\n" for i, (a, b, t) in enumerate(rs, 1)), "utf-8")


def mark(h, name):
    return hashlib.sha256((h / f"{name}.json").read_bytes()).hexdigest()[:16]


def cut(p, name="edit"):
    h = home(p)
    if not (h / f"{name}.json").is_file():
        raise No(f"no {name}.json")
    was = mark(h, name)   # before the work: who changes the file meanwhile has to cut again
    e = load(h / f"{name}.json")
    if bad := cutting.faults(h, e):
        raise No("; ".join(bad))
    (h / "out").mkdir(exist_ok=True)
    if not e.get("look"):
        print('FLAG no finish: raw takes have twice the colour of a real film, dead black and no grain. "look": "film" in edit.json, then beside a real scene')
    tag = p if name == "edit" else f"{p}-{name}"
    n = max([0, *(int(m[1]) for f in (h / "out").glob(f"{tag}-v*.mp4") if (m := re.search(r"-v(\d+)\.mp4$", f.name)))]) + 1
    out, raw = h / "out" / f"{tag}-v{n}.mp4", h / "out" / f"{tag}-v{n}.raw.mkv"
    graph = raw.with_suffix(".graph")
    (_, total), said, mode, ass = cutting.starts(e), cutting.spoken(h, e), e.get("captions", "file"), None
    mode = "plain" if mode == "burn" else mode
    by_word = cutting.timed(said) if mode in words.STYLES and mode != "plain" else [(*x[:3], None) for x in said]
    if mode in words.STYLES and said or e.get("titles"):
        ass = raw.with_suffix(".ass")
        w, hh = (int(x) for x in e["size"].split("x"))
        ass.write_text(words.sheet(w, hh, ([(a, b, t if t.startswith("- ") and "\n- " in t else t.replace("\n", " "), None) for a, b, t in rows(by_word, total)] if mode == "plain" else by_word) if mode in words.STYLES else [], e.get("titles") or [], mode if mode in words.STYLES else None,
                                   e.get("caption_up"), e.get("caption_color", "#ffd400"), e.get("caption_font"), e.get("caption_scale", 1.0)), "utf-8")
    try:
        inp, g, notes = cutting.build(h, e, said, ass)
        graph.write_text(g, "utf-8")   # from a file: with 36 pictures the command line was too long for Windows
        media.ff(*inp, "-/filter_complex", graph, "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-crf", "14", "-preset", "medium", "-c:a", "pcm_f32le", raw)
        still = media.levels(raw)["lufs"] < -69   # the meter says -70 for silence
        if still:   # an animatic without a line yet
            media.ff("-i", raw, "-c:v", "copy", "-c:a", "aac", out)
        else:
            media.loud(raw, out, conf.get("loud.film"), video=True)
    finally:
        for f in (raw, ass, graph):
            if f:
                patient(lambda: f.unlink(missing_ok=True))
    if said and mode != "none":
        srt(out.with_suffix(".srt"), rows(by_word, total))
    hard, dark = cutting.quiet_cuts(e)
    zone = 1 - (e.get("caption_up") or (0.35 if (lambda a, b: int(b) > int(a))(*e["size"].split("x")) else 0.1))
    held = any(c.get("card") or cutting.is_still(c) for c in e["clips"])
    r = subprocess.run([sys.executable, "-X", "utf8", str(Path(__file__).with_name("look.py")), "check", str(out), "--kind", "film", "--seconds", f"{total:g}", "--cuts", ",".join(f"{c:g}" for c in hard) or "0",
                        *(["--dark", ",".join(f"{a:g}-{b:g}" for a, b in dark)] if dark else []), *(["--holds"] if held else []), *(["--joined"] if e.get("joined") else []), *(["--silent"] if still and not said and (name == "animatic" or e.get("silent")) else []), *(["--words", f"{max(0.0, zone - 0.2):.2f}-{min(1.0, zone + 0.04):.2f}"] if mode in words.STYLES and said else []), *(["--script", " ".join(x[2] for x in said)] if said and name != "animatic" and mode != "sing" else [])], capture_output=True, text=True, encoding="utf-8")
    if mode == "sing" and said:
        notes.append("sung words: no machine judges them, listen, and watch whether the colour runs with the voice")
    x = out.with_name(out.name + ".look.json")
    save(out.with_name(out.name + ".cut.json"), {"found": load(x).get("found", []) if x.is_file() else [["HARD", "the check did not finish"]], "bytes": out.stat().st_size, "edit": was, "joins": cutting.joins(h, e), "plan": e, "sources": gate.sources(h, e)})   # what this check knew: a later plain check does not know which black was planned
    at = cutting.starts(e)[0][1:] + [total]
    if name != "animatic":
        notes += [f"NOT PASSED {x}" for x in gate.loose(p, name) + gate.stale(p)]
    if name != "animatic" and len(e["clips"]) > 1:
        notes.append(f"JOINS: look.py seams {out}")
    return out, "".join(x + "\n" for x in notes) + r.stdout + r.stderr + looks(h, e, [x[:3] for x in said], at)


# ---- subtitles: languages, lines
def tongue(p, lang, name):
    """(edit file, {line id: (its shot's line, new words)}) for another language."""
    h, f = home(p), home(p) / "lines" / f"{lang}.json"
    if not re.fullmatch(r"[a-z]{2,3}", lang):
        raise No("the language as two or three letters: en, hi, bn, ja")
    if not (h / f"{name}.json").is_file():
        raise No(f"no {name}.json: film.py start")
    if bad := [s.get("id") for s in shots(p) for l in talk(s) if not (l.get("id") and l.get("file"))]:
        raise No(f"{bad[0]}: its line has no \"id\" or no \"file\"")
    ls = {l["id"]: l for s in shots(p) for l in talk(s)}
    if not ls:
        raise No("nobody speaks in this film")
    if not f.is_file():
        raise No(f"write lines/{lang}.json first: " + json.dumps({i: l["text"] for i, l in ls.items()}, ensure_ascii=False))
    new = load(f)
    if not isinstance(new, dict):
        raise No(f"lines/{lang}.json is written {{\"L1\": \"words\", ...}}")
    if gone := [i for i in ls if not isinstance(new.get(i), str) or not new[i].strip()]:
        raise No(f"lines/{lang}.json has no text for {', '.join(gone)}")
    if odd := [i for i in new if i not in ls]:
        raise No(f"lines/{lang}.json: no line {', '.join(odd)} in the shots")
    if bad := [(i, m[0]) for i in ls if (m := media.strange(new[i]))]:
        raise No(f"lines/{lang}.json {bad[0][0]}: the voice reads [{bad[0][1]}] aloud: it knows [" + "], [".join(media.FEEL) + "]")
    return load(h / f"{name}.json"), {i: (l, new[i].strip()) for i, l in ls.items()}


def whose(ls, h, x):
    """The line id of one spoken part: by its recording, else by its words."""
    return next((i for i, (l, _) in ls.items() if x[3] and Path(x[3]).resolve() == (h / l["file"]).resolve()), None) or next((i for i, (l, _) in ls.items() if x[6] == l["text"]), None)


def sentences(ls, h, e):
    """[(spoken part, line id)], a sentence that runs on over a cut as one part."""
    out, heard = [], {}
    for x in cutting.spoken(h, e):
        a, b = ((t - x[4]) * x[5] for t in x[:2])   # which seconds of the recording this part plays
        i = whose(ls, h, x)
        if not i:
            raise No(f"'{x[2]}' belongs to no line of a shot")
        old = next((k for k in range(len(out) - 1, -1, -1) if out[k][1] == i), None)
        if old is not None and x[2] != x[6] and out[old][0][2] != x[6] and x[0] - out[old][0][1] < 3 and a > heard[i] - 0.2:   # the next part of the same line, not the same part again
            y = out[old][0]
            out[old] = ((y[0], max(x[1], y[1]), f"{y[2]} {x[2]}", *y[3:]), i)
        else:
            out.append((x, i))
        heard[i] = b
    if not out:
        raise No("nobody is heard in this cut: every take and recording with words is muted or missing")
    return out


def subs(p, lang, name="edit"):
    e, ls = tongue(p, lang, name)
    h, out = home(p), []
    for x, i in sentences(ls, h, e):
        t = media.unsaid(ls[i][1])
        out.append((x[0], x[1], t, None))
    notes = []
    out = rows(out, cutting.starts(e)[1])
    for a, b, t in out:
        if b - a < words.need(t) * 0.85:
            notes.append(f"'{t}' needs {words.need(t):.1f} s to read and has {b - a:.1f}: shorter words".replace("\n", " "))
    tag = p if name == "edit" else f"{p}-{name}"
    (h / "out").mkdir(exist_ok=True)
    f = h / "out" / f"{tag}.{lang}.srt"
    srt(f, out)
    return f, notes


# ---- verdict: judge and deliver a cut
def newest(p, name="edit"):
    """The newest cut, and what was known when it was made. Refused when the edit file has changed since."""
    h, tag = home(p), p if name == "edit" else f"{p}-{name}"
    films = sorted(((int(m[1]), f) for f in (h / "out").glob(f"{tag}-v*.mp4") if (m := re.fullmatch(re.escape(tag) + r"-v(\d+)\.mp4", f.name))), key=lambda x: x[0])
    if not films or not (h / f"{name}.json").is_file():
        raise No(f"no film yet: film.py cut {p}" + ("" if name == "edit" else f" {name}"))
    film = films[-1][1]
    known = load(c) if (c := film.with_name(film.name + ".cut.json")).is_file() else {}
    if known.get("edit") != mark(h, name) or known.get("bytes") != film.stat().st_size:
        raise No(f"{film.name} was not cut from {name}.json as it is now: film.py cut first")
    return h, tag, film, known


def verdict(p, name, marks, strong, unseen, by, owner=None, rules=""):
    """What one viewer who did not make it says about the whole work. Good everywhere is zero and does not pass (craft picky/verdict)."""
    _, _, film, known = newest(p, name)
    out, most = film.with_name(film.name + ".verdict.json"), media.probe(film)["seconds"]
    was = load(out) if out.is_file() else {}
    base = {"bytes": film.stat().st_size, "edit": known["edit"], "before": was.pop("before", []) + ([was] if was else [])}   # an earlier refusal of this cut stays on record
    again = f" Judged before: {', '.join('pass' if x['pass'] else 'refused' for x in base['before'])}." if base["before"] else ""
    if owner is not None:
        if by or marks or strong or unseen:
            raise No("--owner-said stands alone: never together with marks or --by")
        said = yes(owner, film.name) + ("" if heard(owner) else " (unconfirmed: these words are in no message of the owner here)")
        save(out, {**base, "pass": True, "by": "owner", "said": said})
        return True, f"passed by the owner: {said}.{again}"
    v, total = gate.weigh(p, marks, strong, unseen, by, rules, most)
    save(out, {**base, **v})
    return v["pass"], ("; ".join(v["why"]) or f"passed by {by}, {total:+d}. Not judged: {unseen}") + (again and "." + again)


def handed(p, film, d):
    """The delivered files once more in release/, under names for people."""
    r = home(p) / "release"
    r.mkdir(exist_ok=True)
    base = place.given(p, film.name, [x.name for x in r.glob("*")])[:-len(film.suffix)]
    out = {}
    for f in sorted(d.iterdir()):
        if f.stem in ("web", "phone", "master"):
            n = base + {"web": "", "phone": " (phone)", "master": " (master)"}[f.stem] + f.suffix
        elif f.name.startswith("captions"):   # a player finds them by the film's own name
            n = base + f.name[len("captions"):]
        else:
            continue
        if (r / n).exists():
            continue
        shutil.copy2(f, r / n)   # no link: a command that writes over out/ would change what was given out
        out[n] = film.name
    gate.note(p, out)
    return [f"release/{n}" for n in out]


def deliver(p, name="edit"):
    """The newest checked cut as the files other people need."""
    h, tag, film, known = newest(p, name)
    if out := gate.points(p, name):
        raise No(f"{len(out)} points are open:\n" + "\n".join(out))
    if known.get("sources") and (new := [k for k, v in gate.sources(h, load(h / f"{name}.json")).items() if known["sources"].get(k) != v]):
        raise No(f"changed after the film was cut and judged: {', '.join(new[:8])}. Cut again, and a new verdict")
    if hard := [x for x in known.get("found", []) if x[0] == "HARD"]:
        raise No(f"{film.name} has a fault: {hard[0][1]}")
    v = load(x) if (x := film.with_name(film.name + ".verdict.json")).is_file() else {}
    if (v.get("edit"), v.get("bytes")) != (known["edit"], known["bytes"]):
        raise No(f"nobody has judged {film.name} as a whole: picky watches it, then film.py verdict {p}" + ("" if name == "edit" else f" {name}"))
    if bad := gate.unasked(p, v):
        raise No(bad[0])
    if "test" in v and not trial():
        raise No(f"the verdict of {film.name} comes from a test, nobody has judged it")
    if not v.get("pass"):
        raise No(f"{film.name} was refused by {called(v.get('by'))}: " + "; ".join(v.get("why", [])))
    e = load(h / f"{name}.json")
    if bad := cutting.faults(h, e):
        raise No("; ".join(bad))
    d, said, notes = film.with_suffix(""), cutting.spoken(h, e), []
    if d.exists():
        raise No(f"{d} is there already")
    tmp = d.with_name(d.name + ".part")
    shutil.rmtree(tmp, ignore_errors=True)   # what a stopped run left
    tmp.mkdir()
    graph = tmp / "graph.txt"
    # sound: the tracks get the very gain the film got
    inp, g, what = cutting.tracks(h, e, said)
    graph.write_text(g + ";[voice]asplit[voice1][voice2];[music]asplit[music1][music2];[effects]asplit[effects1][effects2];[voice2][music2][effects2]amix=inputs=3:normalize=0[all]", "utf-8")
    media.ff(*inp, "-/filter_complex", graph, *(y for k in cutting.PARTS for y in ("-map", f"[{k}1]", "-c:a", "pcm_f32le", tmp / f"{k}.wav")), "-map", "[all]", "-c:a", "pcm_f32le", tmp / "all.wav")
    lv = media.levels(tmp / "all.wav")
    gain = conf.get("loud.film") - lv["lufs"] if lv["lufs"] > -69 else 0.0
    tops = [media.levels(tmp / f"{k}.wav")["peak"] + gain for k in cutting.PARTS if what[k]]
    down = max(0.0, *(t + 0.5 for t in tops)) if tops else 0.0   # a track alone may be louder than the mix: all three go down together
    for k in cutting.PARTS:
        if what[k]:
            media.ff("-i", tmp / f"{k}.wav", "-af", f"volume={gain - down:.2f}dB", "-c:a", "flac", "-sample_fmt", "s32", tmp / f"{k}.flac")
            notes.append(f"{k}: " + ", ".join(dict.fromkeys(what[k])))
        else:
            notes.append(f"{k}: nothing, no file")
    if down:
        notes.append(f"the separate tracks are {down:.1f} dB lower than the film, all alike, so that none is cut off at the top")
    # picture without letters
    inp, g, _ = cutting.build(h, e, said)
    graph.write_text(g + ";[a]anullsink", "utf-8")
    media.ff(*inp, "-/filter_complex", graph, "-map", "[v]", "-c:v", "libx264", "-crf", "8", "-preset", "medium", "-map_metadata", -1, tmp / "picture.mkv")
    media.ff("-i", tmp / "picture.mkv", "-i", film, "-map", "0:v", "-map", "1:a", "-map_metadata", -1, "-metadata", f"comment={gate.NOTE}", "-c", "copy", tmp / "master.mkv")   # a take holds its whole prompt as a tag: it stays in the house
    # captions of every language, unless the letters are in the picture
    caps, old = [], []
    if e.get("captions", "file") == "file" and film.with_suffix(".srt").is_file():
        caps.append(("", film.with_suffix(".srt")))
    for f in sorted((h / "out").glob(f"{tag}.*.srt")):
        if m := re.fullmatch(re.escape(tag) + r"\.([a-z]{2,3})\.srt", f.name):
            (caps if f.stat().st_mtime >= (h / f"{name}.json").stat().st_mtime else old).append((m[1], f))
    for l, f in caps:
        shutil.copyfile(f, tmp / f"captions{'.' + l if l else ''}.srt")
    notes += [f"{f.name} is older than {name}.json and stays out: film.py subs {p} {l}" + ("" if name == "edit" else f" {name}") for l, f in old]
    three = dict(x.split(":") for x in "en:eng hi:hin bn:ben gu:guj pa:pan kn:kan ml:mal ta:tam te:tel mr:mar ur:urd or:ori as:asm ne:nep si:sin sa:san sd:snd ks:kas ja:jpn zh:zho ko:kor fr:fra de:deu es:spa pt:por it:ita ru:rus uk:ukr pl:pol nl:nld ar:ara fa:fas he:heb tr:tur vi:vie th:tha id:ind ms:msa sw:swa sv:swe".split())   # MP4 keeps three letters only
    subs_ = [y for l, f in caps for y in ("-i", f)]
    maps = ["-map", "0:v", "-map", "0:a", *(y for k in range(len(caps)) for y in ("-map", f"{k + 1}:s"))]
    tags = [y for k, (l, _) in enumerate(caps) for y in (f"-metadata:s:s:{k}", f"language={three.get(l, l) or 'und'}", f"-metadata:s:s:{k}", f"handler_name={l or 'original'}")]
    for n, crf, vf, rate, sound in (("web", 18, "format=yuv420p", [], "256k"),
                                    ("phone", 23, "scale='if(gt(iw,ih),-2,min(iw,720))':'if(gt(iw,ih),min(ih,720),-2)':flags=lanczos,format=yuv420p", ["-maxrate", "3M", "-bufsize", "6M"], "128k")):
        media.ff("-i", film, *subs_, *maps, "-vf", vf, "-c:v", "libx264", "-profile:v", "high", "-crf", crf, "-preset", "slow", *rate, "-c:a", "aac", "-b:a", sound, *(["-c:s", "mov_text", *tags] if caps else []), "-metadata", f"comment={gate.NOTE}", "-movflags", "+faststart", tmp / f"{n}.mp4")
    want = cutting.starts(e)[1]
    for f in ("web.mp4", "phone.mp4", "master.mkv"):
        x = media.probe(tmp / f)
        if not x["video"] or not x["audio"] or abs(media.seen(x) - want) > 0.1:
            raise No(f"{f} came out wrong ({x['seconds']:.2f} s, not {want:.2f}): nothing was delivered, see {tmp}")
    for f in ("web.mp4", "phone.mp4", "master.mkv", *(f"{k}.flac" for k in cutting.PARTS if what[k])):
        if gate.LEAK.search(media.told(tmp / f)):
            raise No(f"{f} still holds our prompt or workflow: nothing was delivered, see {tmp}")
    for f in (graph, tmp / "picture.mkv", tmp / "all.wav", *(tmp / f"{k}.wav" for k in cutting.PARTS)):
        patient(lambda: f.unlink(missing_ok=True))
    patient(lambda: tmp.rename(d))
    gate.listed(p, sorted(d.iterdir()))
    notes += handed(p, film, d)
    return d, [f"{f.name}  {f.stat().st_size / 1e6:.1f} MB" for f in sorted(d.iterdir())] + notes


def dub(p, lang, name="edit", extra=False, why=""):
    e, ls = tongue(p, lang, name)
    h, jobs = home(p), []
    parts = sentences(ls, h, e)
    to = {i: h / "sound" / f"{i}.{lang}.flac" for _, i in parts}
    todo = [i for i, f in to.items() if not f.is_file() and not soon(f)]
    if bare_ := [i for i in todo if not ls[i][0].get("voice")]:
        raise No(f"{', '.join(bare_)}: the line has no \"voice\" sample to speak with")
    for i in todo:
        l, t = ls[i]
        jobs.append(render.add(speech(h, l, t, to[i].with_suffix("")), p, f"{i}.{lang}", extra=extra, why=why, step="line"))
    if any(not f.is_file() for f in to.values()):
        return None, [f"{len(jobs)} recordings in the queue: render.py start, then film.py dub {p} {lang}" + ("" if name == "edit" else f" {name}") + " again"]
    notes, sounds = [], [s for s in e.get("sounds") or [] if not s.get("text")]
    ends = [x[0] for x, _ in parts][1:] + [cutting.starts(e)[1]]
    for (x, i), nxt in zip(parts, ends):
        sec, room = media.probe(to[i])["said"], nxt - x[0] - 0.1
        f = to[i]
        if sec > room:
            k = sec / max(room, 0.1)
            if k > 1.15:
                raise No(f"{i}: the {lang} line takes {sec:.1f} s and has {room:.1f}: shorter words in lines/{lang}.json, remove {f.name} from sound/ and call this again")
            f = to[i].with_name(f"{i}.{lang}-fit.flac")
            media.ff("-i", to[i], "-af", media.tempo(k), "-metadata", f"comment=said={media.probe(to[i])['said'] / k:.3f}", f)
            notes.append(f"{i}: spoken {k - 1:.0%} faster to fit")
        old = next((s for s in e.get("sounds") or [] if s.get("text") == x[6] and s.get("db", 0) > -40), {})
        sounds.append({"file": f.relative_to(h).as_posix(), "at": round(x[0], 3), "db": old.get("db", 0), "text": media.unsaid(ls[i][1])})
    new = json.loads(json.dumps(e))
    for c in new["clips"]:
        s = h / "shots" / f"{c.get('shot')}.json"
        if c.get("db", 0) > -40 and c.get("file") and s.is_file() and talk(load(s)):
            c["db"] = -99
            notes.append(f"{c['shot']}: its own sound is off, the old voice is in it: lay room and hand sounds under it (sfx)")
    new["sounds"] = sounds
    save(h / f"{name}-{lang}.json", new)   # made new every time from <name>.json
    notes.append(f"the lips still speak the first language: film.py cut {p} {name}-{lang}, and look at the close shots. New lips for one of them: media.py video edit <take> --say <the new recording>")
    return h / f"{name}-{lang}.json", notes


SHAPES = {"9:16": "768x1344", "1:1": "1024x1024", "4:5": "896x1120", "16:9": "1344x768"}
BEING = re.compile(r"\b(old man|old woman|woman|man|girl|boy|child|baby|horse|dog|cat|bird|robot)\b", re.I)


# ---- cards: looks, boards, animatic
def subject(p, s):
    """(the word a finder knows for the one the shot is about: who speaks, else the only person; whether that word means only them). None when the shot has nobody."""
    who = [a for a in s.get("assets", []) if a.startswith("character/")]
    a = (talk(s) or [{}])[0].get("who") or (who[0] if who else None)
    if not a or s.get("faces") is False:
        return None, True
    if len(who) == 1:   # the middle of a body that turns is not where the face is
        return "head", True
    word = {x: m[1].lower() if (m := BEING.search(t)) else "person" for x, t, _ in pictures(p, s) if x in who}
    n = word.get(a, "person")
    last = lambda w: w.split()[-1]   # an "old man" is a "man" too
    return n, n != "person" and not any(last(w) in (last(n), "person") for x, w in word.items() if x != a)


def shape(p, to, name="edit", what=None):
    h, what = home(p), what or {}
    if to not in SHAPES:
        raise No(f"shape {', '.join(SHAPES)}")
    if not (h / f"{name}.json").is_file():
        raise No(f"no {name}.json: film.py start")
    e, out = load(h / f"{name}.json"), h / f"{name}-{to.replace(':', 'x')}.json"
    if out.exists():
        raise No(f"{out.name} exists: change it by hand, or give it another name first")
    if e["size"] == SHAPES[to]:
        raise No(f"{name}.json has this shape already")
    if odd := [k for k in what if k not in [c.get("shot") for c in e["clips"]]]:
        raise No(f"--what {odd[0]}: no clip with that shot name")
    w, hh = (int(x) for x in SHAPES[to].split("x"))
    notes, known = [], {}
    for c in e["clips"]:
        i = c.get("shot") or c.get("file")
        if not c.get("file"):
            if c.get("layers"):
                notes.append(f"{i}: layers, look whether the figure is still in the frame")
            continue
        v = media.probe(h / c["file"])["video"]
        a, b = media.square(v)
        if a / b <= w / hh * 1.01:   # nothing falls off at the sides
            continue
        f = h / "shots" / f"{c.get('shot')}.json"
        s = load(f) if f.is_file() else {}
        if len({l["who"] for l in talk(s)}) > 1:
            notes.append(f"{i}: two speak in this one take, the frame follows the first: look, or split the clip at its cuts and name each with \"center\"")
        n, sure = (what[c["shot"]], True) if what.get(c.get("shot")) else subject(p, s)
        if isinstance(c.get("move"), dict):
            del c["move"]
            notes.append(f"{i}: its own camera move was made for the old shape and is off")
        if not n:
            c.setdefault("center", 0.5)
            notes.append(f"{i}: nobody in it, the middle is kept: look, or --what {i}=\"<the thing>\"")
            continue
        try:
            key = (c["file"], n)
            if key not in known:
                known[key] = cutting.follow(h / c["file"], n, to)
            c["center"] = known[key]
        except (No, EngineError) as x:
            if "nothing found" not in str(x) and "in none of the pictures" not in str(x):
                raise
            c.setdefault("center", 0.5)
            notes.append(f"{i}: no '{n}' found, the middle is kept: --what {i}=\"...\"")
            continue
        if sum(x.startswith("character/") for x in s.get("assets", [])) > 1:
            notes.append(f"{i}: more than one person, the frame holds the {n}: look whether the other is missed" if sure else f"{i}: LOOK, '{n}' fits more than one of them: the frame may hold the wrong one. Say what only the speaker has: --what {i}=\"man in the red sweater\"")
    if e.get("overlays"):
        notes.append(f"{len(e['overlays'])} overlays keep their shares of the frame: look at their place and size, one with \"h\" gets another shape")
    e["size"] = SHAPES[to]
    e.pop("caption_up", None)   # its place belongs to the old shape
    save(out, e)
    return out, notes


def board(p):
    from html import escape
    from PIL import Image
    import manga
    h, ss, cells, tones, t = home(p), shots(p), [], [], 0.0
    if not ss:
        raise No("no shots")
    d = h / "out" / "board"
    d.mkdir(parents=True, exist_ok=True)
    for f in d.glob("*.jpg"):
        patient(lambda: f.unlink(missing_ok=True))
    each = []   # a picture for every shot, those inside one take too: (name, shot file, view, second in the take, seconds)
    for s in ss:
        vs, a = views(s), s.get("from", 0.0)
        at = [a, *(x for x, _ in vs[1:]), a + float(s["seconds"])]
        each += [(s["id"] + (f".{k + 1}" if k else ""), s, v, at[k], at[k + 1] - at[k]) for k, (_, v) in enumerate(vs)]
    for i, s, v, a, sec in each:
        pic, l = d / f"{i}.jpg", v.get("line")
        if s.get("take") and (h / s["take"]).is_file():   # the middle of what the film shows
            media.ff("-ss", min(a + sec / 2, max(media.probe(h / s["take"])["seconds"] - 0.1, 0)), "-i", h / s["take"], "-frames:v", 1, "-vf", "scale=640:-2", "-update", 1, pic)
        elif v is s and s.get("still") and (h / s["still"]).is_file():
            media.ff("-i", h / s["still"], "-frames:v", 1, "-vf", "scale=640:-2", "-update", 1, pic)
        img = '<div class="no">no picture yet</div>'
        if pic.is_file():
            im = Image.open(pic).convert("RGB")
            strong = sorted(im.quantize(5).convert("RGB").getcolors(), reverse=True)   # the five colours it is made of, each as wide as its share
            tones.append((sec, [(n / sum(k for k, _ in strong), "#%02x%02x%02x" % c) for n, c in strong]))
            img = f'<img src="{pic.as_uri()}">'
        else:
            tones.append((sec, [(1, "#ddd")]))
        who = l["who"].split("/")[-1] if l and l.get("who") else ""
        cells.append(f'<div class="c">{img}<b>{escape(i)}</b><i>{t:.1f} to {t + sec:.1f} s ({sec:g} s)</i><p>{escape(re.sub(r"[{}]", "", v.get("action", "")))}</p><p class="cam">{escape(re.sub(r"[{}]", "", v.get("camera", "")))}</p>' + (f'<p class="say">{escape(who)}: {escape(l["text"])}</p>' if l and l.get("text") else "") + "</div>")
        t += sec
    tall_ = size(p, False).split("x")
    tall_ = int(tall_[1]) > int(tall_[0])
    strip = "".join(f'<div style="flex:{sec}">' + "".join(f'<u style="flex:{n:.3f};background:{c}"></u>' for n, c in cs) + "</div>" for sec, cs in tones)
    most, title = 8 if tall_ else 6, load(h / "project.json").get("title") or p
    css = f"""@page{{size:1400px 990px;margin:0}}body{{margin:0;font:15px 'Segoe UI','Nirmala UI',sans-serif;color:#111}}.pg{{width:1400px;height:990px;box-sizing:border-box;padding:28px 36px;overflow:hidden;page-break-after:always}}
h1{{font-size:20px;margin:0 0 8px;display:flex;justify-content:space-between}}.s{{display:flex;height:34px;margin-bottom:14px}}.s div{{display:flex;flex-direction:column;border-right:1px solid #fff}}u{{display:block}}
.g{{display:grid;grid-template-columns:repeat({4 if tall_ else 3},1fr);gap:16px 20px}}.c{{height:416px;overflow:hidden;font-size:13px}}.c img,.no{{width:100%;height:220px;object-fit:contain;background:#eee;display:block}}.no{{line-height:220px;text-align:center;color:#777}}
i{{float:right;font-style:normal;color:#555}}p{{margin:3px 0;line-height:17px;display:-webkit-box;-webkit-box-orient:vertical;-webkit-line-clamp:3;overflow:hidden}}.cam{{color:#666;-webkit-line-clamp:2}}.say{{font-weight:600;-webkit-line-clamp:4}}"""
    pages = [cells[i:i + most] for i in range(0, len(cells), most)]
    html = f'<!doctype html><meta charset="utf-8"><style>{css}</style>' + "".join(f'<div class="pg"><h1><span>{escape(title)}</span><span>{len(each)} shots, {t:.1f} s, page {i} of {len(pages)}</span></h1><div class="s">{strip}</div><div class="g">{"".join(c)}</div></div>' for i, c in enumerate(pages, 1))
    f = h / "out" / f"{p}-board.html"
    f.write_text(html, "utf-8")
    pdf, png = f.with_suffix(".pdf"), f.with_suffix(".png")
    for x in (pdf, png):
        try:
            x.unlink(missing_ok=True)
        except PermissionError:
            raise No(f"{x.name} is open in another program: close it there") from None
    manga.chrome(f"--print-to-pdf={pdf}", "--no-pdf-header-footer", f.as_uri())
    manga.chrome(f"--screenshot={png}", f"--window-size=1400,{990 * min(len(pages), 16)}", f.as_uri())
    if not pdf.is_file() or not png.is_file():
        raise No("the browser made no page")
    return pdf, png


def animatic(p):
    """The whole film before any clip is made: each shot as its picture, or a grey card with its words, for its real length, with the lines already spoken."""
    h, cl, sounds, titles, t = home(p), [], [], [], 0.0
    parts = []
    for s in shots(p):   # a scene of several shots in one take: each with its own "still" in the plan
        ats = [0.0, *(float(c["at"]) for c in s.get("cuts") or [])]
        if s.get("take") or len(ats) == 1 or not any(c.get("still") for c in s["cuts"]):
            parts.append((s, float(s["seconds"]), talk(s)))
            continue
        for k, (a, v) in enumerate(zip(ats, [s, *s["cuts"]])):
            b = ats[k + 1] if k + 1 < len(ats) else float(s["seconds"])
            parts.append(({**s, "id": f"{s['id']}.{k + 1}", "still": v.get("still"), "action": v.get("action", ""), "from": 0}, b - a, [{**l, "at": l.get("at", 0.6) - a} for l in talk(s) if a <= l.get("at", 0.6) < b]))
    for s, sec, ls in parts:
        c = {"shot": s["id"], "seconds": sec}
        if s.get("take") and (h / s["take"]).is_file():
            c = {"shot": s["id"], "file": s["take"], "from": s.get("from", 0.0), "to": s.get("from", 0.0) + sec, "db": -99 if ls else -6, "center": 0.5}
        elif s.get("still") and (h / s["still"]).is_file():
            c |= {"file": s["still"], "move": "push", "center": 0.5}
        else:
            c["card"] = "#3a3f46"
            titles.append({"kind": "credits", "lines": [[f"{s['id']}, {sec:g} s", re.sub(r"[{}]", "", s.get("action", ""))[:160]]], "at": t, "to": t + cutting.length(c), "how": "none"})
        for l in [l for l in ls if (h / l.get("file", "-")).is_file()]:
            sounds.append({"file": l["file"], "at": round(t + max(l.get("at", 0.6) - s.get("from", 0), 0), 3), "db": 0, "text": l["text"]})
        cl.append(c)
        if not c.get("card"):
            titles.append({"kind": "top", "text": s["id"], "at": t, "to": t + cutting.length(c), "how": "none", "scale": 0.6})
        t += cutting.length(c)
    save(h / "animatic.json", {"size": size(p, False), "clips": cl, "sounds": sounds, "titles": titles, "captions": "burn"})   # made new every time
    return cut(p, "animatic")


def cues(p, name="edit"):
    """The cue sheet of a cut: times and files are known; who wrote it and on what terms is for a person to fill in."""
    import csv
    h, e = home(p), load(home(p) / f"{name}.json")
    end = sum(map(cutting.length, e["clips"]))
    rows = []
    for s in sorted((s for s in e.get("sounds") or [] if cutting.part(s) == "music"), key=lambda s: s["at"]):
        n = s.get("loop_to") or s.get("seconds")
        out = s["loop_to"] if s.get("loop_to") else s["at"] + (n if n else media.probe(h / s["file"])["seconds"] - s.get("from", 0))
        rows.append([len(rows) + 1, f"{s['at']:.1f}", f"{min(out, end):.1f}", f"{min(out, end) - s['at']:.1f}", s["file"], s.get("note", ""), *[""] * 5])
    f = h / "out" / f"{name}-cues.csv"
    f.parent.mkdir(exist_ok=True)
    with f.open("w", encoding="utf-8-sig", newline="") as o:
        csv.writer(o).writerows([["no", "in", "out", "seconds", "file", "note", "title", "words", "tune", "sung or played by", "licence and credit"], *rows])
    return f, rows


def looks(h, e, said, cuts):
    """What no machine check sees: mouths that go on after the line, and sounds nobody will hear."""
    t = [round(b + 0.2, 1) for _, b, _ in said if b + 0.2 < cuts[-1] and all(abs(b - c) > 0.25 for c in cuts)]
    out = [f"LOOK at the mouth after each line: look.py close <film> --at {x:g}" for x in t]
    for s in e.get("sounds", []):
        r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(h / s["file"]), "-af", "volumedetect", "-f", "null", "-"], capture_output=True, text=True, encoding="utf-8", errors="replace")
        m = re.search(r"max_volume: (-?[\d.]+)", r.stderr)
        if m and (v := float(m[1]) + s.get("db", 0)) < -30:
            out.append(f"QUIET {s['file']}: peak {v:.0f} dB, hardly heard; raise its db")
    return "".join(x + "\n" for x in out)


# ---- command line: verbs
def main(a):
    o = {k: k in a for k in ("--final", "--extra")}
    seed = int(a[a.index("--seed") + 1]) if "--seed" in a[:-1] else None
    why = a[a.index("--why") + 1] if "--why" in a[:-1] else ""
    r = [x for i, x in enumerate(a) if not x.startswith("--") and (i == 0 or a[i - 1] not in ("--seed", "--why", "--by", "--owner-said", "--what", "--strong", "--unseen", "--rules"))]
    if o["--extra"] and "--owner-said" not in a[:-1]:
        raise No("--extra needs --owner-said \"<their words>\"")
    if len(r) == 2 and r[0] == "lint":
        bad = lint(r[1])
        print("\n".join(bad) or f"{len(shots(r[1]))} shots OK, {sum(s['seconds'] for s in shots(r[1])):g} s")
        return 1 if bad else 0
    if len(r) in (3, 4) and r[0] == "shape":
        ws = [a[i + 1] for i, x in enumerate(a[:-1]) if x == "--what"]
        if bad := [w for w in ws if not re.fullmatch(r"[^=]+=.+", w)]:
            raise No(f"--what is written s03=\"red cup\", not {bad[0]}")
        f, notes = shape(*r[1:], what=dict(w.split("=", 1) for w in ws))
        print(f, *notes, f"film.py cut {r[1]} {f.stem}", sep="\n")
        return 0
    if len(r) == 2 and r[0] == "board":
        print(*board(r[1]), sep="\n")
        return 0
    if len(r) in (2, 3) and r[0] == "cues":
        f, rows = cues(*r[1:])
        print(f, *(f"{n}  {a} to {b} s  {x}" for n, a, b, _, x, *_ in rows) if rows else ["no music in this cut"], "Fill in title, words, tune, player, licence: righty/music", sep="\n")
        return 0
    if len(r) in (2, 3) and r[0] == "covered":
        out, note, done = covered(*r[1:])
        print(*(f"MISSING {x}" for x in out), *(f"look: {x}" for x in note), "compared: " + ", ".join(done) + ("" if out else ": nothing is missing") if done else "NOTHING COMPARED: the script has neither a table of lines nor one of shots", sep="\n")
        return 1 if out or not done else 0
    if len(r) == 3 and r[0] == "prompt":
        t, f = prompt(r[1], shot(r[1], r[2]))
        print(t, *f, sep="\n")
    elif len(r) in (3, 4) and r[0] == "trial":
        n = int(r[3]) if len(r) == 4 else 3
        if not 2 <= n <= conf.get("limits.video"):
            raise No(f"2 to {conf.get('limits.video')} seeds")
        js = [shoot(r[1], r[2], seed=101 + 37 * k, why="trial of the pass rate: only the seed differs") for k in range(n)]
        print("jobs " + ", ".join(f"{j} (v{v})" for j, v in js) + f". Picky judges all {n}: {n} good = the batch may go; else the fault that comes back shows what must change")
    elif len(r) == 3 and r[0] == "shoot":
        j, n = shoot(r[1], r[2], o["--final"], seed, o["--extra"], why)
        print(f"job {j}: {r[2]} take {n}. render.py start")
    elif len(r) == 5 and r[0] == "pick":
        by = signed(a, r[4])
        f = (pick_picture if r[3] in ("first", "last") else pick)(*r[1:], by=by)
        print(f, *filter(None, [r[3] not in ("first", "last") and unasked(r[1], r[2], f)]), sep="\n")
    elif len(r) in (2, 3) and r[0] == "go":
        print(*go(r[1], r[2] if len(r) == 3 else None, o["--extra"], why), "render.py start", sep="\n")
    elif len(r) == 2 and r[0] == "plan":
        print(plan(r[1]))
    elif len(r) == 2 and r[0] == "start":
        print(begin(r[1]))
    elif len(r) in (2, 3) and r[0] == "cut" or len(r) == 2 and r[0] == "animatic":
        f, t = cut(*r[1:]) if r[0] == "cut" else animatic(r[1])
        print(f, t, sep="\n")
        return 1 if "HARD" in t else 0
    elif r[:1] == ["verdict"] and len(r) in (2, 3, 4):
        val = lambda k: a[a.index(k) + 1] if k in a[:-1] else ""
        own = val("--owner-said") if "--owner-said" in a else None
        if len(r) == 2 and own is None:
            raise No("the five marks are missing: film.py without arguments shows them")
        name, marks = (r[2] if len(r) > 2 else "edit", r[3] if len(r) > 3 else "") if own is not None else (r[2] if len(r) == 4 else "edit", r[-1])
        ok, t = verdict(r[1], name, marks, val("--strong"), val("--unseen"), val("--by"), own, val("--rules"))
        print("PASS" if ok else "REFUSED", t)
        return 0 if ok else 1
    elif len(r) in (2, 3) and r[0] == "deliver":
        d, notes = deliver(*r[1:])
        print(d, *notes, sep="\n")
    elif len(r) in (3, 4) and r[0] in ("subs", "dub"):
        f, notes = subs(*r[1:]) if r[0] == "subs" else dub(*r[1:], extra=o["--extra"], why=why)
        print(*([f] if f else []), *notes, sep="\n")
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    try:
        import owner
        sys.exit(main(crew_args(owner.enter("film.py", sys.argv[1:]))))
    except (No, EngineError) as e:
        import learn
        learn.refused(e)
        sys.exit(1)
