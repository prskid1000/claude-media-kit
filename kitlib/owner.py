"""owner: whose work an operation is, and who may write to whom. Each operation has one owner; nobody else runs it inside a production, bossy neither.
Usage: python -X utf8 owner.py list [<role>]     every command that makes or changes something, by its owner
       python -X utf8 owner.py of "<command>"     who does this one, for instance: owner.py of "media.py image remove"
       python -X utf8 owner.py talk [<role>]     to whom each one hands its work, with what, and whom it may ask
       python -X utf8 owner.py lint     operations without an owner, steps of a production whose people cannot reach each other
A making command names who runs it: --as <role>. The hook compares it with the agent that really calls; a wrong or missing name is refused.
Three kinds: looking is free for all; a craft has a fixed owner; plain work (make, crop, join) belongs to whoever owns the THING it makes: a panel to panely, a poster to posty.
Outside productions and the library everything is free: one operation on one loose file.
Messages (mail.py asks here): owner -> bossy -> the one who directs this kind of work (DIRECTS) -> the makers. Orders, wishes, faults and finished work go through the director; files to the next hand (HANDS) and questions go straight; whoever was asked may answer; picky sends one list to the director and never talks to matchy; to `crew` only bossy.
Files: none of its own; the operations are in operations/*.json, the things in place.py.
Exit codes: 0 ok, 1 no owner, 2 usage.
line
Sections: L21-73 operations · L74-197 messages · L198-437 the door"""
import os, re, sys, tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib import about, LIB, PROJECTS, No, load, owned, who   # noqa: E402


# ---- operations: who does what
CREW = ("arty", "camy", "cutty", "echoy", "fxy", "inky", "kitty", "matchy", "panely", "picky", "posty", "rechy", "reversy", "revy", "righty", "scripty", "soundy", "toony", "tuney", "bossy")
LOOK = {   # says something, changes nothing: free for all
    "image": "colour-at compare continuity contrast count cutout-check describe hands histogram phone pose quality read safe same-drawn twins",
    "audio": "alike clear compare noise-floor peak-at phase small-speaker speech drift",
    "voice": "language same who read",
    "song": "ended follows resembles score-check sections key",
    "film.py": "lint board covered prompt", "manga.py": "lint order", "anime.py": "", "words.py": "times try", "beats.py": "find", "cutting.py": "check", "series.py": "facts board check",
    "lib.py": "facts show list check where impact", "gate.py": "open stale changes steps", "grade.py": "ask open table",
    "video": "bad-frames best-frame describe drift flashes footage in-step loss repeats scopes spec speakers subs-check transcribe versus words-safe",
}
CRAFT = {   # role: what only this role does, whatever it is done to
    "fxy": {"image": "adjust backdrop blend blur channels clean clone colours cut-by cutout deblur defringe depth-blur duotone fringe fuse glow grade grain grey hair hdr heal hide high-pass inpaint invert keep-light key lay-on light marked mask mask-colour mask-draw mask-edit mask-join mask-point mask-tone match "
                     "miniature motion outpaint part-mask pixels place red-eye remove replace restore sharpen skin smooth solarize split to-clear tonemap vignette weather bend reshape face-on",
            "video": "calm apart behind cut-out deband deblock deflicker deinterlace denoise depth dust edit effect extend eyes face-repair focus fringe hide inpaint key lens lips mask mask-change mask-shape outpaint overlay pin remove-logo restyle sharpen upscale"},
    "inky": {"image": "black-white cel colour-in few-colours fill flats hatch ink line-colour line-weight lines moire pencil print recolour tone trace untone", "manga.py": "colour"},
    "arty": {"image": "asset-sheet cells palette panorama seamless tiles"},
    "posty": {"image": "card collage frame icons layers mirror qr reword svg write", "video": "bubble stickers title", "words.py": "cover"},
    "panely": {"image": "pages panels", "manga.py": "plan draw page heads book slices reel words"},
    "cutty": {"image": "animate look lut make-lut pdf metadata",
              "video": "balance bars boomerang bridge cameras captions captions-heard change chapters colourise container crop crop-box crop-follow cube cut-words drop-doubles export fit-length fit-size flip frame freeze from-pictures gif grid highlights hdr join languages look loop no-bars one-colour pictures ramp rate resize "
                       "reverse seamless shake slower speed steady split subs subs-convert subs-notes subs-out subs-shift subs-two tags tight timeline trim turn",
              "film.py": "animatic cut cues start shape subs dub deliver", "words.py": "lyrics", "beats.py": "snap", "cutting.py": "follow", "series.py": "recap teaser join"},
    "toony": {"video": "draw fit-ends puppet", "anime.py": "talk blink cycle"},
    "soundy": {"voice": "clone design drop-fillers feel fix-word srt talk turn", "sfx": "change choices longer make",
               "video": "camera-sound clean-voice dub fix-word foley loudness music mute no-voices ride sound surround sync voice-only volume wave"},
    "tuney": {"song": "add band chords clean-word click cover dj drone drop end harmony hits loop lrc make mashup master match melody midi-score mixdown rebalance release remix renew score score-edit score-midi score-play sheet splice steady sting sung-by takes visualizer voice-in-it", "beats.py": "fit"},
    "scripty": {"series.py": "add arc fact manner new thread"},
    "bossy": {"gate.py": "release step unstep phone did"},
    "picky": {"film.py": "pick verdict", "manga.py": "pick", "gate.py": "verdict", "grade.py": "give", "lib.py": "approve"},
    "righty": {"lib.py": "rights"},
}
PLAIN = {   # belongs to whoever owns the thing that is made; without a thing: to the first
    "image": (("fxy", "arty", "panely", "inky", "posty"), "align batch convert crop draw edit fit flip follow layout make pad resize room rotate set stitch straighten trim tries upright upscale"),
    "audio": (("soundy", "tuney"), "align bands bass batch binaural chapters compress convert creature crossfade curve cut de-breath de-click de-clip de-ess de-hum de-noise-like de-pop de-room de-wind denoise duck echo eq erase export fade fill-gap filter fix-sides foley gain gate insert join level limit lofi loop loudness "
              "match-tone mix mono move multiband mute pad pan pitch place punch reverse room-tone shine sides space speed split stems stutter surround sweep swell swirl tags tape tape-stop through tight to-length tone tremble trim trim-ends tune warm warp width"),
    "video": (("camy", "toony"), "make long before"),
    "film.py": (("camy", "toony"), "plan go shoot trial"),
    "lib.py": (("arty", "soundy", "tuney", "posty", "scripty"), "new put set drop"),
}
THING = {"design": "arty", "still": "arty", "plate": "arty", "take": "camy", "panel": "panely", "book": "panely", "line": "soundy", "effect": "soundy", "room": "soundy", "radio": "soundy", "mix": "soundy", "stem": "soundy", "music": "tuney", "song": "tuney", "score": "tuney", "master": "tuney",
         "mask": "fxy", "cutout": "fxy", "guide": "fxy", "title": "posty", "poster": "posty", "picture": "arty", "cover": "posty", "look": "cutty", "cut": "cutty", "sub": "cutty", "text": "scripty"}
ASSET = {"voice": "soundy", "music": "tuney", "sound": "soundy", "logo": "posty"}   # all others: arty
JUDGE = {("film.py", "pick"), ("film.py", "verdict"), ("manga.py", "pick"), ("grade.py", "give"), ("gate.py", "verdict"), ("lib.py", "approve")}   # matchy judges too; both sign with --by, which is their --as
DOOR = {("image", "make", "panel"): "a panel is drawn from its page file, whose order somebody else has read: manga.py draw", ("image", "edit", "panel"): "a drawn panel is changed from its page file (\"mend\"): manga.py draw",
        **{("video", v, "take"): "a take comes from its shot file, whose order somebody else has read: film.py go or shoot" for v in ("make", "long", "before")}}
TOOLS = ("kitty", "reversy", "revy")   # build and try the tools: free outside productions, like everybody

FIXED = {(k, v): r for r, x in CRAFT.items() for k, s in x.items() for v in s.split()}
FREE = {(k, v) for k, s in LOOK.items() for v in s.split()}
SHARED = {(k, v): rs for k, (rs, s) in PLAIN.items() for v in s.split()}


# ---- messages: who leads, who hands what to whom (research/teams.md: 316 sources on how real crews do it)
MAKERS = ("scripty", "arty", "posty", "inky", "panely", "camy", "toony", "echoy", "soundy", "tuney", "fxy", "cutty")
CHECKS = ("picky", "matchy", "righty")
TEAM = {"bossy": "producer", "scripty": "story", "rechy": "facts", "arty": "design", "posty": "titles and print", "inky": "ink and colour", "panely": "pages", "camy": "camera", "toony": "drawn movement", "echoy": "voices", "soundy": "sound", "tuney": "music",
        "fxy": "effects", "cutty": "cut", "picky": "quality", "matchy": "continuity", "righty": "rights", "kitty": "tools", "reversy": "tools", "revy": "tools"}
DIRECTS = {   # who directs a work of this kind; all makers take orders from that one, and that one from bossy. A kind without a row: bossy
    "camy": "film documentary series episode short ad trailer music-video", "toony": "anime", "panely": "manga webtoon strip comic", "arty": "picture-book pictures", "posty": "motion lyric-video poster title-sequence topical",
    "tuney": "album song score", "echoy": "podcast audiobook radio-play podcast-series radio-serial talk-series", "soundy": "sounds", "cutty": "edit", "bossy": "campaign collection other",
}
_D = {k: r for r, x in DIRECTS.items() for k in x.split()}
HANDS = {   # finished work to the next hand, without a detour. Orders, changes and faults: only through the director
    "scripty": {"arty": "who and what is in the story", "posty": "titles, the text of the pack", "echoy": "who speaks, to cast the voices; how it is played comes from the director", "cutty": "texts for captions, recap, cards", "rechy": "a claim to prove", "righty": "the script: names, claims, borrowed words", "matchy": "the script, its facts and days"},
    "rechy": {"scripty": "facts with their sources", "arty": "how a thing, place or time really looked", "posty": "how signs and print of the time looked", "echoy": "how people there speak", "soundy": "what was heard there", "tuney": "music of the place and time", "cutty": "archive with its dates", "righty": "source and licence", "matchy": "facts for the fact file"},
    "arty": {"inky": "a drawing to clean or colour", "posty": "faces and look for poster and signs", "fxy": "a sheet with a fault", "cutty": "the look of the film", "tuney": "look and colours of the world, for its theme", "righty": "each new design", "matchy": "the valid sheets"},
    "posty": {"arty": "the list of things, scene by scene; a rough of the cover", "inky": "a cover to ink or colour", "fxy": "signs and papers to lay into a shot", "cutty": "titles, cards, end credits", "echoy": "what is said on each board", "soundy": "the boards in time", "righty": "logo, title, poster"},
    "inky": {"arty": "colour list, line rules of a sheet", "posty": "the coloured cover", "fxy": "what a pen cannot mend", "cutty": "the graded pictures", "matchy": "colours that now count"},
    "panely": {"inky": "panels to ink, tone, colour", "fxy": "a panel with one fault", "posty": "what the cover must show", "cutty": "panels for a reel", "arty": "where a sheet is used, and how"},
    "camy": {"arty": "which still a shot begins with", "fxy": "a take with one fault, a mask", "cutty": "passed takes, in order", "soundy": "seconds at which something is heard", "inky": "stills to colour"},
    "toony": {"inky": "key drawings to clean and colour", "fxy": "clips to put together", "cutty": "passed clips, in order", "soundy": "seconds of steps, hits, mouths", "arty": "key drawings, for likeness"},
    "echoy": {"soundy": "the takes that are kept", "cutty": "the kept lines with their seconds", "tuney": "the music list, early", "righty": "a voice and its consent"},
    "soundy": {"echoy": "takes to hear", "tuney": "sketches early: who takes which moment", "cutty": "stems and the mix", "posty": "the recorded speech with its seconds", "fxy": "seconds of a hit to be seen", "righty": "a recording from outside"},
    "tuney": {"soundy": "cues and stems for the mix", "cutty": "music with tempo and bars", "echoy": "how a line is sung", "righty": "each song and what it is close to"},
    "fxy": {"arty": "the mended sheet", "inky": "the mended drawing; colours are asked first", "posty": "the mended print", "cutty": "the mended clip for the cut", "soundy": "an effect that must be heard"},
    "cutty": {**{r: "the locked cut; after a change old and new seconds" for r in ("soundy", "tuney", "echoy", "fxy", "inky", "posty")}, "righty": "the finished cut", "scripty": "the place for a line or card", "matchy": "the cut, seam by seam"},
    "matchy": {"cutty": "notes on the takes: what fits what", "scripty": "lines that changed on the way", "righty": "something that looks known"},
    "picky": {"righty": "something that looks known"},
    "righty": {"rechy": "a source to be found", "picky": "the answer for a design that waits for its yes"},
    "kitty": {"reversy": "something foreign to look into"},
    "reversy": {"kitty": "the plan of what to build", "righty": "a licence"},
    "revy": {"kitty": "what is wrong in a change"},
    "bossy": {},
}
for _r in (*MAKERS, *CHECKS, "rechy"):
    HANDS[_r]["kitty"] = "a kit command that fails, with its output"
KNOWS = {r: sorted({*t, *(s for s, x in HANDS.items() if r in x)} - {r, "picky"}) for r, t in HANDS.items()}   # may ask each other
ADVISE = ("rechy", "matchy", "righty")   # everybody may ask these


def directs(d):
    """Who directs the work of this project.json; an episode follows its series."""
    import place   # late
    top = PROJECTS / str(d.get("series") or "") / "project.json"
    up = load(top) if d.get("series") and top.is_file() else {}
    for x in (d, up) if place.form(d)["base"] in ("episode", "series") else (d,):
        n = x.get("form") or x.get("kind") or ""
        if n in place.DRAWN_LOOK or place.form(x)["base"] == "anime":
            return "toony"
        if "".join(place.TYPES.get(n, ("",))[:1]) == "series" and re.search(r"manga|webtoon|comic", n):
            return "panely"
    r = next((_D[k] for x in (d, up) for k in (x.get("form"), x.get("kind"), place.form(x)["base"] if x else "") if k in _D), "bossy")
    return "toony" if r == "camy" and re.search(r"anime|cartoon|drawn", str(d.get("look", "")), re.I) else r


def director(h):
    """The names that may direct: one when the production is known, else any of the three that lead most works."""
    try:
        return (directs(load(h / "project.json")),) if h else ("camy", "toony", "panely")
    except (OSError, ValueError):
        return ("camy", "toony", "panely")


def letter(me, to, kind, asked=False, h=None):
    """Why `me` may not write this to `to`, or "". asked: it answers a question it was asked. Orders and faults go through the one who directs, files and questions go straight."""
    if me not in CREW or me == "bossy" or asked:   # the kit's own events, the owner's notes, the producer, an answer
        return ""
    if to == "crew":
        return "only bossy writes to the whole crew: tell bossy what all must know"
    ds = ("bossy",) if me in TOOLS else director(h)   # the kit's own people belong to no production
    if to == "bossy" or to in ds and me != to:
        return ""
    if me == to:
        return "that is you: write it into the claim or the project's notes"
    if kind == "blocked":
        return "what blocks you goes to " + " or ".join(dict.fromkeys(("bossy", *ds)))
    if {me, to} == {"picky", "matchy"}:
        return "two judges do not talk before both have judged: give your grade; bossy opens studio.py split if you differ"
    if me in ds and to in (*MAKERS, *CHECKS, "rechy"):
        return ""
    way = f"through {' or '.join(d for d in ds if d != me) or 'bossy'}"
    if kind == "order":
        return f"only the one who directs this work gives orders: {way}"
    if to == "picky" and me != "righty":
        return f"finished work reaches picky {way}, who looks first"
    if me == "picky" and to in MAKERS:
        return f"a judge sends ONE list, {way}, who says what is changed"
    if to in HANDS[me] or kind == "question" and me != "picky" and to in (*KNOWS[me], *ADVISE):
        return ""
    return f"{me} has nothing to hand to {to}: {way}" + (" (it may be asked: --kind question)" if to in (*KNOWS[me], *ADVISE) else "")


def talks(me, h=None):
    """What a new agent needs to know: whom it may write to."""
    if me not in HANDS or me == "bossy":
        return ""
    d = ("bossy",) if me in TOOLS or not h else director(h)
    lead = "Orders come from the one who directs your work: studio.py claim says who, as soon as you claim a piece of it." if not h and me not in TOOLS else "You direct this work: all makers take their orders from you (--kind order), you from bossy. Finished work comes to you, you look first, then a fresh picky." if d == (me,) else f"Orders come from {' or '.join(x for x in d if x != me) or 'bossy'}; finished work, wishes and faults go there."
    return f"You are {me} ({TEAM[me]}). Making commands need --as {me}. {lead} Straight from hand to hand: {', '.join(HANDS[me])}. Ask also: {', '.join(r for r in dict.fromkeys((*KNOWS[me], *ADVISE)) if r not in HANDS[me] and r != me)}. Blocked: bossy. A question to you: mail.py answer <number>."


def gaps():
    """Steps one after the other in the flows whose people cannot reach each other, and operations of the list without an owner."""
    import ops, place   # late
    import ready   # late
    bad = ready.gaps() + [f"{r['id']}: nobody owns: {c}" for r in ops.rows() if r["status"] in ("have", "part") for c in r["command"].split(" ; ") if c.split() and owners(c.split()) is None]
    import media   # late
    for kind in media.MORE:   # what media.py really has, not only what the list of operations names
        for l in media.verbs(kind).splitlines():
            for v in re.split(r"\s{3,}", l.removeprefix(kind).strip())[:9]:
                if (m := re.match(r"([a-z][a-z-]+)(?= (?:[A-Z]\b(?!')|--))", v)) and m[1] not in ("an", "a", "lays") and owners(["media.py", kind, m[1]]) is None:
                    bad.append(f"nobody owns: media.py {kind} {m[1]}")
    for s, (_, who_, t) in place.STEPS.items():   # who has a step may also run what proves it
        for k in place.THINGS:
            if k in THING and k not in ("stem", "text", "cut", "title") and re.fullmatch(rf"(sound|parts|stills|takes|panels)/{k}-\.\*(-master.*)?|{k}", t) and THING[k] not in who_:
                bad.append(f"step {s}: {THING[k]} makes a {k}, but the step names {who_}")
    of = lambda s: {x.strip() for x in place.STEPS[s][1].split(",")}
    flows = [(directs({"kind": place.TYPES[k][0] if k in place.TYPES else k, "form": k}), x["steps"]) for k, x in place.KINDS.items()] + [(directs({"kind": "episode", "form": k}), x) for k, x in place.EPISODES.items()]
    for d, ss in flows:
        for a, b in zip(ss, ss[1:]):
            x, y = ({("toony" if d == "toony" and r == "camy" else r) for r in of(s)} for s in (a, b))
            if not (x & y or (x | y) & {"bossy", d, *CHECKS} or any(q in KNOWS[p] for p in x for q in y)):
                bad.append(f"{a} -> {b} ({d} directs): {', '.join(sorted(x))} cannot reach {', '.join(sorted(y))}")
    return sorted(set(bad))


# ---- the door: which production, which thing, whose
def drawn(h):
    """Is this production animated or drawn? Then toony stands where camy stands."""
    return director(h) == ("toony",)


def verb(a):
    """(kind or script, verb) of a command given as words, script first; None: it is none of ours."""
    s = Path(str(a[0])).name
    if s == "media.py":
        return (a[1], a[2]) if len(a) > 2 else None
    return (s, a[1]) if len(a) > 1 else None


def thing(a):
    """(folder of the production, what the result is) from the words of a command; (None, "") outside productions."""
    import place   # late
    val = lambda k: a[a.index(k) + 1] if k in a[:-1] else ""
    if (g := val("--goes")) and g != "again" and g.count("/") >= 2:
        n, t = g.split("/")[:2]
        return PROJECTS / n, t
    if Path(a[0]).name == "media.py" and not val("--out") and val("--goes") != "again":   # the result is a try, wherever its source lies
        return next(((x[0], "trial") for f in a[3:] if isinstance(f, str) and len(f) < 400 and re.search(r"[\\/.]", f) and "\n" not in f and (x := owned(f))), (None, ""))
    files = [x for x in a[3 if Path(a[0]).name == "media.py" else 2:] if isinstance(x, str) and len(x) < 400 and re.search(r"[\\/.]", x) and "\n" not in x]
    for f in [val("--out"), *([] if val("--out") else files)]:
        if f and (LIB.resolve() in Path(f).resolve().parents):
            return LIB, "design"
        if f and (x := owned(f)):
            rel = x[1]
            for t, (pat, _) in sorted(place.THINGS.items(), key=lambda y: -len(y[1][0])):
                head = pat.replace("{p}", re.escape("")).split("{i}")[0]
                if "{p}" in pat:
                    head = "out/"
                    if not re.search(rf"-{t}\b", rel):
                        continue
                if rel.startswith(head):
                    return x[0], t
            return x[0], "cut" if rel.startswith("out/") else "trial"
    if Path(a[0]).name == "lib.py":
        return LIB, "design"
    if Path(a[0]).name == "series.py" and a[1:2] == ["new"] and len(a) > 2:
        return PROJECTS / a[2], ""
    if Path(a[0]).name != "media.py":   # the first word that is a production, whatever options stand before it
        return next(((PROJECTS / x, "") for x in a[2:] if isinstance(x, str) and re.fullmatch(r"[a-z0-9][a-z0-9-]*", x) and (PROJECTS / x).is_dir()), (None, ""))
    return None, ""


def owners(a, h=None, t=""):
    """The roles whose work this command is; () = free for all; None = unknown to the list."""
    k = verb(a)
    if not k or k in FREE:
        return ()
    if k in FIXED:
        return ("bossy",) if k in JUDGE and signed(a) == "bossy" else (FIXED[k], "matchy") if k in JUDGE else (FIXED[k],)
    if k not in SHARED:
        return None if k[0] in LOOK or k[0] in ("image", "audio", "voice", "sfx", "song", "video") else ()   # look.py, ops.py and the like only look
    rs = SHARED[k]
    if k[0] == "lib.py":
        kind = next((x.split("/")[0] for x in a[2:] if "/" in x), "")
        return (ASSET.get(kind, "arty"),)
    if set(rs) == {"camy", "toony"}:
        return ("toony" if h and drawn(h) else "camy",)
    if t in ("", "trial", "check", "note"):
        return rs   # a try of one's own
    if t == "picture":   # whoever of the two made this one
        return tuple(r for r in rs if r in ("arty", "posty")) or (rs[0],)
    r = THING.get(t)
    if t in ("master", "song", "music") and r not in director(h) and (t == "master" or t == "song" and director(h)[0] in ("echoy", "soundy")):   # tuney's only where a song is the work: a film, a chapter, an episode is finished by soundy
        r = "soundy"
    return (r,) if r in rs else ("toony" if drawn(h) else "camy",) if r == "camy" else (r or rs[0],)


def say(a, me, h, t):
    """The reason why `me` may not run this, or ""."""
    if len(a) < (5 if Path(str(a[0])).name == "media.py" else 4) and a[-1] in ("--help", "-h"):   # only the bare question; with more words the command would still run
        return ""
    rs = owners(a, h, t)
    k = verb(a)
    if rs is None:
        return f"nobody owns {' '.join(k)} yet: kitlib/owner.py names an owner for every operation"
    if not rs or me in rs:
        return ""
    what = f"{' '.join(k)}{f' for a {t}' if t and t != 'trial' else ''}"
    if not me:
        return f"{what} is the work of {' or '.join(rs)}: say who runs it, --as {rs[0]}, and only if you are {rs[0]}"
    return f"{what} is the work of {' or '.join(rs)}, not of {me}. " + (f"Start {rs[0]} with a brief" if me == "bossy" else f"Hand it over: mail.py send {next((r for r in rs if not letter(me, r, 'handoff', h=h)), director(h)[0])} \"<what and why>\" --from {me} --kind handoff")


def flat(a):
    """--out=x and --out x are the same."""
    return [y for x in a for y in (x.split("=", 1) if isinstance(x, str) and re.match(r"--[a-z][a-z-]*=", x) else [x])]


def signed(a):
    """A judge signs with --by; bossy alone brings the owner's own words, and lib.py checks that they were said."""
    if verb(a) in JUDGE and "--owner-said" in a and ("--by" not in a[:-1] or a[a.index("--by") + 1] == "owner"):
        return "bossy"
    return who(re.sub(r"-\d+$", "", a[a.index("--by") + 1])) if verb(a) in JUDGE and "--by" in a[:-1] else ""


def door(a, h, t):
    """Pictures and takes that would come in past their order."""
    k = verb(a)
    if w := DOOR.get((*k, t)) if k else "":
        return w
    if k in (("image", "make"), ("image", "edit")) and t == "still":
        import grade   # late
        name = re.split(r"[\\/]", (a[a.index("--out") + 1] if "--out" in a[:-1] else a[a.index("--goes") + 1] if "--goes" in a[:-1] else ""))[-1]
        f = next((f for f in sorted((h / "shots").glob("*.json"), key=lambda f: -len(f.stem)) if re.match(re.escape(f.stem) + r"(-|$)", name, re.I)), None)
        if f:
            grade.before_shot(h, load(f))
    return ""


def asleep(h):
    """Productions in the folder for temporary files are the tests of other features."""
    return os.environ.get("MEDIA_OWNERS") != "1" and Path(tempfile.gettempdir()).resolve() in Path(h).resolve().parents


def enter(script, a):
    """At the door of each making script: takes --as out of the words and refuses what is not this role's work. A job of the queue was asked when it was added; a person at a terminal is free."""
    a, me = list(a), ""
    cut = a.index("--") if "--" in a else len(a)
    if "--as" in a[:cut]:
        i = a.index("--as")
        me = who(a[i + 1]) if i + 1 < len(a) else ""
        if me not in CREW:
            raise No(f"--as is one of {', '.join(CREW)}")
        del a[i:i + 2]
    if script != "media.py" and Path(sys.argv[0]).name == script and len(a) < 3 and a[-1:] in (["--help"], ["-h"]):   # answered here for all of them; nothing runs
        doc = sys.modules["__main__"].__doc__ or ""
        print(about(doc, a[0]) or doc)
        sys.exit(0)
    if os.environ.get("MEDIA_JOB") or not (me or os.environ.get("CLAUDECODE")):
        return a
    c = flat([script, *a])
    h, t = thing(c)
    if me == "" and (me := signed(c)) == "owner":
        return a
    if h and not asleep(h) and (w := say(c, me, h, t) or door(c, h, t)):
        raise No(w)
    if h and not asleep(h):
        import ready   # late
        if w := ready.lacks(c, h, t):
            raise No("not yet, this must be there first: " + " · ".join(w) + ". Ask for it, go on with other work; ready.py \"<command>\" shows it all")
    return a


def calls(line):
    """[(words of a kit command, its --as)] in a shell line; a queued job counts as the command it carries."""
    import guard   # late
    out = []
    for ws, _ in guard.statements(line):
        i = next((k for k, w in enumerate(ws) if re.search(r"(^|[\\/])(media|film|manga|anime|words|beats|cutting|series|lib|gate|grade|render)\.py$", w)), None)
        if i is None:
            continue
        a = flat(ws[i:])
        me = who(a[a.index("--as") + 1]) if "--as" in a[:-1] else ""
        if Path(a[0]).name == "render.py":
            if "--" not in a:
                continue
            a = a[a.index("--") + 1:]
        elif me:
            k = a.index("--as")
            a = a[:k] + a[k + 2:]
        if a:
            out.append((a, me or signed(a)))
    return out


def posts(line):
    """The names under the messages of a shell line."""
    import guard   # late
    for ws, _ in guard.statements(line):
        if any(re.search(r"(^|[\\/])mail\.py$", w) for w in ws) and "--from" in ws[:-1]:
            yield who(re.sub(r"-\d+$", "", ws[ws.index("--from") + 1]))


def held(line, role, cwd=""):
    """For the hook, which knows who really calls: a borrowed name, or another one's work."""
    if role not in CREW:
        return ""
    for me in posts(line):
        if me != role:
            return f"you are {role}, not {me}: --from names yourself"
    for a, me in calls(line):
        if me == "owner":
            continue
        if me and me != role:
            return f"you are {role}, not {me}: --as names yourself. This work goes to {me}"
        h, t = thing(a)
        if h and not asleep(h) and (w := say(a, role, h, t)):
            return w
    return ""


# ---- command line
def main(a):
    if a[:1] == ["list"] and len(a) < 3:
        rows = {}
        for k, r in FIXED.items():
            rows.setdefault(r, []).append(" ".join(k))
        for k, rs in SHARED.items():
            for r in rs:
                rows.setdefault(r, []).append(" ".join(k) + "*")
        for r in sorted(rows):
            if len(a) == 1 or r == who(a[1]):
                print(f"{r}: " + ", ".join(sorted(rows[r])))
        print("* for the things of this role: " + ", ".join(f"{t} {r}" for t, r in THING.items()) + "; take: toony in drawn works")
        return 0
    if a[:1] == ["talk"] and len(a) < 3:
        if len(a) == 1:
            print("Directs: " + " · ".join(f"{r}: {x}" for r, x in DIRECTS.items()) + "; all else: bossy")
        for r in [who(a[1])] if len(a) == 2 else HANDS:
            if r not in HANDS:
                raise No(f"talk [{'|'.join(HANDS)}]")
            print(f"{r} ({TEAM[r]}): " + ("to everybody, and everybody to bossy" if r == "bossy" else f"finished work and wishes to the director; asks {', '.join(dict.fromkeys(x for x in (*KNOWS[r], *ADVISE) if x != r)) if r != 'picky' else 'the director'}; hands on\n" + "\n".join(f"  {t}: {w}" for t, w in HANDS[r].items())))
        return 0
    if a == ["lint"]:
        bad = gaps()
        print("\n".join(bad) or "every operation has its owner, every step reaches the next")
        return int(bool(bad))
    if a[:1] == ["of"] and len(a) == 2:
        c = a[1].split()
        c = c[1:] if c and c[0].startswith("python") else c
        c = c if c and c[0].endswith(".py") else ["media.py", *c]
        h, t = thing(c)
        rs = owners(c, h, t)
        print("no owner" if rs is None else "free: it only looks or plans" if not rs else " or ".join(rs))
        return int(rs is None)
    print(__doc__)
    return 2


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except No as e:
        print(f"NO: {e}", file=sys.stderr)
        sys.exit(1)
