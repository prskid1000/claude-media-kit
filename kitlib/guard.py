"""guard: what a command would delete, overwrite, open or end, and whether that is allowed. The hooks ask it before every call.
Usage: python -X utf8 guard.py "<command>" [folder it runs in]     says BLOCKED and why, or fine
It helps against slips; it is no wall against someone who wants around it.
Files: reads .state/*.pid and worker.json, writes nothing. In code: why(hook call).
Exit codes: 0 fine, 1 blocked, 2 usage.
Sections: L37-143 reading · L144-195 places · L196-289 python · L290-483 shell · L484-526 answer · L527-538 command line"""
import ast, fnmatch, os, re, sys
from pathlib import Path

DELETE = {"rm", "del", "rmdir", "rd", "ri", "erase", "unlink", "shred", "remove-item", "rename-item", "ren", "rni", "mv", "move", "move-item", "mi"}
WRITE = {"truncate", "tee", "set-content", "add-content", "clear-content", "out-file", "sc", "ac", "clc", "tee-object"}
COPY = {"cp", "copy", "copy-item", "cpi", "install", "rsync"}
SHELLS = {"bash", "sh", "zsh", "dash", "powershell", "pwsh", "cmd", "eval", "iex", "invoke-expression"}
LEAD = {"sudo", "command", "then", "do", "else", "nohup", "time", "exec", "env", "if", "while", "until", "!", "start", "winpty"}
OPENS = {"cat", "head", "tail", "less", "more", "type", "gc", "get-content", "grep", "egrep", "rg", "findstr", "select-string", "sls", "awk", "sed", "cut", "sort", "strings", "xxd", "od", "base64", "jq", "tac", "nl", "diff"}
RECORDS = ("owner.jsonl", "reviews.jsonl", "settings.jsonl", "photos.json", "steps.json", "sets.json", "verdicts.jsonl", "made.jsonl", "plugins.json")   # the owner's words and yes, the judges' answers, what passed a test: only the kit writes them
LOGIN = re.compile(r"(^|[\\/\s\"'=])((client_secrets?|token(?!iz)|credentials)[\w.-]*\.json|\.env|id_(rsa|ed25519|ecdsa))(?![\w.-])", re.I)
KEPT = r"takes|lines|stills|panels|shots|pages|sound|refs|out|release"
ROOM = KEPT + r"|design|characters|places|props|scores|parts|footage|notes|fonts|faults|measure|work|tools|tmp|cast|songs"   # lib.INSIDE: a production's own folders. All others inside projects/ are productions, seasons, volumes
NEST = rf"/+(?!(?:{ROOM})(?:/|$))[^/]+"
TAKE = re.compile(r"(^|/)(takes|stills|panels|lines)/[^/]+(/.*)?\.(mp4|mkv|mov|webm|png|jpe?g|webp|wav|flac|mp3)$", re.I)
SAY = {"record": "a record of what the owner or revy said: nobody writes it by hand.",
       "library": "approved assets are never deleted or moved.",
       "production": "productions and takes are kept: the best one is often not the last. Ask the owner before clearing anything there.",
       "private": "a picture, film or voice from outside D:/Media may show a real person, and opening it sends it to Anthropic. The owner says yes for exactly this file: studio.py photo <file> --owner-said \"<their words>\".",
       "engine": "ComfyUI with its models and patches: leftovers go with care.py clean, a model nobody uses with fetch.py remove, setup/setup.py repairs the rest.",
       "kit": "a whole folder of the kit. Single files may go, git keeps them; a plugin leaves ComfyUI with setup/plugin.py remove.",
       "take": "that take exists already, and every take is kept: write under the next number.",
       "login": "a login file: its content never goes into the chat.",
       "name": "ending programs by name can hit the owner's own work: engine.py stop, render.py stop, or the exact process number.",
       "ours": "that process is the kit's own engine, queue or dashboard: engine.py stop, render.py stop, serve.py.",
       "upload": "made files are not uploaded anywhere without the owner's yes for that exact place.",
       "stray": "that is not a place for files. Temporary: the folder that `care.py desk <production|kit> <role> \"<what for>\"` prints. Of a production: its own takes, stills, sound, design ... Nothing new lies directly in D:/Media.",
       "git": "git clean deletes files it does not know, and the kit's records with them: delete the exact files."}


# ---- reading: a shell line as commands
TWIN, INTO = re.compile(r"[<>]&(?:\d+|-)(?=[\s;&|)<>]|$)"), re.compile(r">>?[|&]?|<<?<?-?&?")


def heres(c):
    """The line without its << texts, and [(command before it, the rest of that line, text)]. Line by line: one long line must not cost the hook its ten seconds."""
    if "<<" not in c:
        return c, []
    ls, out, bodies, k = c.split("\n"), [], [], 0
    while k < len(ls):
        l, k = ls[k], k + 1
        out.append(l)
        for m in re.finditer(r"(?<!<)<<-?\s*(['\"]?)(\w+)\1", l) if "<<" in l else ():
            e = next((i for i in range(k, len(ls)) if ls[i].strip() == m[2]), None)
            if e is None:
                break
            bodies.append((l[:m.start()], l[m.end():], "\n".join(ls[k:e])))
            k = e + 1
    return "\n".join(out), bodies


def statements(c):
    """(words, fed by a pipe) for each command of a shell line. Quotes keep together what belongs together; notes behind # are left out."""
    out, now, word, q, some, pipe, k = [], [], "", "", False, False, 0
    win = bool(re.search(r"\w:\\", c))   # D:\a: there the backslash is no escape
    def end():
        nonlocal word, some
        if word or some:
            now.append(word)
        word, some = "", False
    while k < len(c):
        x, n = c[k], c[k + 1:k + 2]
        if x == "\\" and q != "'" and n and (n in "\"'\\$` \n;&|#()" if not win else n in "\"' \n" and not (n in "\"'" and q == n and c[k + 2:k + 3] in ("", " ", ";", "\n", ")"))):
            word += "" if n == "\n" else n
            k += 2
            continue
        if q:
            if x == q:
                q = ""
            else:
                word += x
        elif x in "\"'":
            q, some = x, True
        elif x == "#" and not word and not some:
            k = z if (z := c.find("\n", k)) >= 0 else len(c)
            continue
        elif x == "{" and n == "}":   # find -exec, xargs -I{}
            word += "{}"
            k += 2
            continue
        elif x == "{" and (m := re.compile(r"\{[^\s'\"()$;|&]*,[^\s'\"()$;|&]*\}").match(c, k)):   # {a,b}: one word, braces() reads it
            word += m[0]
            k = m.end()
            continue
        elif x in "<>" and (m := TWIN.match(c, k)):   # 2>&1: no file
            if re.fullmatch(r"\d", word):
                word = ""
            end()
            k = m.end()
            continue
        elif x in "<>":   # a redirection is a word of its own
            if re.fullmatch(r"\d|&", word):
                word = ""
            end()
            m = INTO.match(c, k)
            now.append(m[0])
            k += len(m[0])
            continue
        elif x == "$" and n == "{":
            z = c.find("}", k)
            word += c[k:z + 1] if z > 0 else x
            k = z + 1 if z > 0 else k + 1
            continue
        elif x in ";&|\n(){}`":
            end()
            out.append((now, pipe))
            pipe = x == "|" and n != "|" and c[k - 1:k] != "|"
            now = []
        elif x.isspace():
            end()
        else:
            word += x
        k += 1
    end()
    return [([y for x in w for y in braces(x)], p) for w, p in (*out, (now, pipe)) if w]


def braces(w, deep=0):
    """work/{a,../takes} as the shell reads it: work/a and work/../takes."""
    m = re.fullmatch(r"([^\s'\"()$]*)\{([^\s'\"(){}$]*,[^\s'\"(){}$]*)\}([^\s'\"()$]*)", w) if deep < 6 and len(w) < 500 else None
    return [z for y in m[2].split(",") for z in braces(m[1] + y + m[3], deep + 1)] if m else [w]


def place(w, cwd=""):
    """One way to write a path: D:/a/b, from the folder the command stands in; without a folder it stays as written."""
    w = re.sub(r"^/(?:mnt/|cygdrive/)?([a-zA-Z])(?=/|$)", lambda m: m[1].upper() + ":", w.strip().replace("\\", "/"))
    if cwd and not re.match(r"[A-Za-z]:|/|~|\$", w):
        w = cwd.rstrip("/") + "/" + w
    out = []
    for p in w.split("/"):
        if p == ".." and out and out[-1] not in ("", ".."):
            out.pop()
        elif p not in (".", "") or not out:
            out.append(p)
    return ("/" if w.startswith("//") else "") + "/".join(out)   # //server/share


# ---- places: what is protected, what is free
def free(p):
    """Throwaway places: the work/ folder inside a production, the kit's .runtime and the temp folders. Copies of the kit there may be cleared."""
    return bool(re.search(r"^[A-Za-z]:/Media/(\.claude/\.runtime/.|projects/+[^/*]+(NEST){0,7}/+work(/|$))|^/tmp/|/Temp/|/tmp/".replace("NEST", NEST), p, re.I)) and ".." not in p


def stray(p):
    """A new file or folder where nothing belongs: D:/Media itself, an unknown folder there, or loose among the desks."""
    m = re.match(r"[A-Za-z]:/Media/(.+)$", p, re.I)
    if not m or m[1].lower() in ("nul", "null") or Path(p).exists():
        return False
    first, _, rest = m[1].partition("/")
    return first.lower() not in (".claude", ".comfyui", "library", "projects", "reference") or bool(re.fullmatch(r"\.claude/\.runtime/work/[^/]+\.\w+", m[1], re.I)) and not m[1].endswith("INDEX.md")


def harm(kind, p):
    """Why this path must not be deleted (kind "delete") or written (kind "write"), or None."""
    if kind == "write" and stray(p):
        return "stray"
    if free(p):
        return None
    m = re.search(r"(?:^|/)\.state(?:/(.*))?$", p, re.I)
    if m and (any(fnmatch.fnmatch(r, (m[1] or "").lower()) for r in RECORDS) or kind == "delete" and (m[1] or "").split("/")[0] in ("", "*", "**", "wip", "queue", "lessons.json", "jobs.jsonl", "signals.jsonl", "mail.jsonl")):
        return "record"
    if m and kind == "write" and re.fullmatch(r"queue/.*|(lessons|issues)\.json|(jobs|signals|mail)\.jsonl", (m[1] or "").lower()):
        return "record"
    if re.search(r"(^|/)(projects/.+|library)/grades\.jsonl$", p, re.I):
        return "record"
    if re.search(r"\.verdict\.json$", p, re.I):
        return "record"
    if kind == "delete":
        if re.search(r"(^|/)media(/\.claude)?(/[*.]*)?$|(^|/)\.claude(/[*.]*)?$|^[A-Za-z]:(/[*.]*)?$", p, re.I):
            return "record"
        if re.search(r"(^|/)\.comfyui(/(models|ComfyUI|\.?venv|python|custom_nodes)?(/[\w-]*)?(/?[*.]*)?)?$", p, re.I):
            return "engine"
        if re.search(r"\.(bak|tmp|part)$", p, re.I):
            return None
        if re.search(r"(^|/)\.claude/(kitlib|craft|agents|skills|comfy_nodes|operations|setup|research)(/\w+)?/?[*.]*$", p, re.I) and not re.search(r"/\w[\w-]*\.\w+$", p):
            return "kit"
        if re.search(r"(^|/)\.comfyui/models/.", p, re.I):
            return "engine"
        if re.search(r"library/+[a-z]+s/+[a-z0-9-]+/+(v\d{3}|asset\.json)|library(/+[a-z]+s(/+[\w*-]+)?)?/*$", p, re.I):
            return "library"
        if re.search(rf"projects(/+[^/]+(/+\*+)?)?/*$|projects/+[^/]+({NEST}){{1,7}}/*$(?<!\.png)(?<!\.jpg)(?<!\.mp4)(?<!\.wav)(?<!\.flac)(?<!\.txt)(?<!\.tmp)(?<!\.log)(?<!\.srt)(?<!\.json)|projects/+[^/]+/+(.+/+)?(project|edit|book|script|series)\.(json|md)$|projects/.*\b({KEPT})\b|(^|/)(takes|stills|panels|shots|pages)(/|$)", p, re.I):
            return "production"
    elif re.search(r"library/+[a-z]+s/+[a-z0-9-]+/+(v\d{3}/|asset\.json)", p, re.I):
        return "library"
    elif TAKE.search(p) and re.match(r"[A-Za-z]:/", p) and Path(p).is_file():
        return "take"
    return None


# ---- python: what a piece of code touches
def python(code, cwd):
    if re.search(r":8210\b", code) and re.search(r"\bdata\s*=|\.post\(|\bmethod\s*=|urlopen\([^()]*,(?!\s*timeout)|HTTPConnection|\.request\(", code):
        return "record"   # the page's buttons are the owner's
    return code_(code, cwd)


def code_(code, cwd):
    """The harm in a piece of Python: every open for writing, delete, move and copy, with the paths as far as they can be read."""
    try:
        tree = ast.parse(code)
    except (SyntaxError, ValueError):   # not Python as we know it: any write beside a protected name counts
        return next((h for l in re.split(r"[;\n]", code) if re.search(r"write_|unlink|remove|rmtree|rename|open\([^)]*[\"'][wax]", l) for w in re.findall(r"[\"']([^\"']+)[\"']", l) if (h := harm("delete", place(w, cwd)))), None)
    held, found = {}, []
    libs, alone = {x: x for x in ("os", "shutil", "io", "subprocess")}, {}   # import shutil as s; from shutil import rmtree as r
    for n in ast.walk(tree):
        if isinstance(n, ast.Import):
            libs.update({x.asname: x.name for x in n.names if x.asname and x.name in ("os", "shutil", "io", "subprocess")})
        elif isinstance(n, ast.ImportFrom) and n.module in ("os", "shutil", "subprocess"):
            alone.update({x.asname or x.name: (n.module, x.name) for x in n.names})
    def val(n):
        """What a path expression says; * where only the program knows."""
        if isinstance(n, ast.Constant):
            return n.value if isinstance(n.value, str) else "*"
        if isinstance(n, ast.Name):
            return held.get(n.id, "*")
        if isinstance(n, ast.JoinedStr):
            return "".join(v.value if isinstance(v, ast.Constant) else val(v.value) for v in n.values)
        if isinstance(n, ast.BinOp):
            return val(n.left) + ("/" if isinstance(n.op, ast.Div) else "") + val(n.right)
        if isinstance(n, ast.Attribute):
            return val(n.value).rpartition("/")[0] or "*" if n.attr == "parent" else "*"
        if isinstance(n, ast.Call):
            f = n.func.attr if isinstance(n.func, ast.Attribute) else getattr(n.func, "id", "")
            on = n.func.value if isinstance(n.func, ast.Attribute) else None
            if f in ("glob", "rglob", "iterdir", "listdir", "scandir", "walk") and on is not None:
                of = isinstance(on, ast.Name) and on.id in ("glob", "os")
                return val(n.args[0]) + ("/*" if f in ("listdir", "scandir", "walk") else "") if of and n.args else val(on) + "/" + (val(n.args[0]) if n.args else "*")
            if f in ("Path", "PurePath", "WindowsPath", "str", "fspath", "sorted", "list", "join", "abspath", "realpath", "reversed", "expanduser"):
                return "/".join(map(val, n.args)) if n.args else "."
            if f in ("resolve", "absolute", "as_posix"):
                return val(on)
            if f in ("joinpath", "with_name"):
                b = val(on)
                return "/".join([b if f == "joinpath" else b.rpartition("/")[0] or ".", *map(val, n.args)])
        return "*"
    steps = sorted((n for n in ast.walk(tree) if isinstance(n, (ast.Assign, ast.For, ast.With, ast.Call, ast.comprehension))), key=lambda n: (getattr(n, "lineno", None) or n.iter.lineno, not isinstance(n, (ast.Assign, ast.For, ast.comprehension))))
    for n in steps:
        if isinstance(n, ast.Assign):
            for t in n.targets:
                if isinstance(t, ast.Name):
                    held[t.id] = val(n.value)
        elif isinstance(n, (ast.For, ast.comprehension)) and isinstance(n.target, ast.Tuple) and isinstance(n.iter, ast.Call) and getattr(n.iter.func, "id", "") == "enumerate" and n.iter.args and isinstance(n.target.elts[-1], ast.Name):
            held[n.target.elts[-1].id] = val(n.iter.args[0])
        elif isinstance(n, (ast.For, ast.comprehension)) and isinstance(n.target, ast.Tuple) and n.target.elts and isinstance(n.target.elts[0], ast.Name):   # for folder, _, files in os.walk(x)
            held[n.target.elts[0].id] = val(n.iter)
        elif isinstance(n, (ast.For, ast.comprehension)) and isinstance(n.target, ast.Name):
            v = n.iter.elts if isinstance(n.iter, (ast.List, ast.Tuple)) else None
            held[n.target.id] = next((x for x in map(val, v) if harm("delete", place(x, cwd))), "*") if v else val(n.iter)
        elif isinstance(n, ast.Call):
            f = n.func.attr if isinstance(n.func, ast.Attribute) else getattr(n.func, "id", "")
            on = n.func.value if isinstance(n.func, ast.Attribute) else None
            lib = libs.get(on.id, "") if isinstance(on, ast.Name) else ""
            if on is None and f in alone:
                lib, f = alone[f]
            a = [*n.args]
            if f == "open":
                of = on is None or lib
                mode = next((k.value for k in n.keywords if k.arg == "mode"), a[1] if of and len(a) > 1 else a[0] if not of and a else None)
                p = val(a[0]) if of and a else val(on) if on is not None else "*"
                if isinstance(mode, ast.Constant) and re.search(r"[wax+]", str(mode.value)):
                    found.append(("write", p))
                elif LOGIN.search(p):
                    return "login"
            elif f in ("write_text", "write_bytes", "touch") and on is not None:
                found.append(("write", val(on)))
            elif f in ("read_text", "read_bytes") and on is not None and LOGIN.search(val(on)):
                return "login"
            elif lib in ("os", "shutil") and f in ("remove", "unlink", "rmdir", "removedirs", "rmtree", "truncate") and a:
                found.append(("delete", val(a[0])))
            elif lib and f in ("rename", "replace", "move", "copy", "copy2", "copyfile", "copytree") and len(a) > 1:
                found += [("write", val(a[1]))] + ([("delete", val(a[0]))] if not f.startswith("copy") else [])
                if re.search(r"\.state/?$", val(a[1])):   # into the folder, under its own name
                    found.append(("write", val(a[1]).rstrip("/") + "/" + val(a[0]).rpartition("/")[2]))
            elif not lib and on is not None and (f in ("unlink", "rmdir") or f in ("rename", "replace") and len(a) == 1):
                found += [("delete", val(on))] + ([("write", val(a[0]))] if a else [])
            elif lib == "os" and f == "system" or lib == "subprocess":
                x = a[0] if a else None
                t = " ".join(f'"{val(e)}"' for e in x.elts) if isinstance(x, (ast.List, ast.Tuple)) else val(x) if x is not None else ""
                if t and (h := shell(t, cwd)):
                    return h
    return next((h for k, p in found if p.strip("*/") and (h := harm(k, place(p, cwd)))), None)


# ---- shell: what a command line touches
def own():
    """Process numbers of the kit's engine, queue and dashboard."""
    import json
    s, out = Path(os.environ.get("MEDIA_STATE", Path(__file__).resolve().parents[1] / ".state")), set()
    for f in ("engine.pid", "queue/worker.json", "dash.json"):
        try:
            v = json.loads((s / f).read_text("utf-8"))
            out.add(str(v.get("pid") if isinstance(v, dict) else v[0] if isinstance(v, list) else v))
        except (OSError, ValueError, IndexError):
            pass
    return out


def outputs(ws):
    """The last word that is neither an option nor an option's value: ffmpeg -i a.mp4 out.mp4 -y."""
    alone = {"-y", "-n", "-an", "-vn", "-sn", "-dn", "-hide_banner", "-nostdin", "-shortest", "-stats", "-nostats", "-quiet", "-verbose", "-strip", "-flatten", "-negate", "-trim", "-normalize", "-flip", "-flop", "+repage", "-auto-orient", "-copyts", "-bitexact", "-start_at_zero"}
    out = [w for k, w in enumerate(ws) if not w.startswith(("-", "+")) and not (k and ws[k - 1].startswith("-") and ws[k - 1] not in alone)]
    return [w for w in out[-1:] if not re.match(r"(info|txt|histogram|json|null|nul):|-$|null?$", w, re.I)]


def films(ws):
    """ffmpeg writes every file it is not told to read: each take on the line that does not follow -i, however many outputs there are."""
    return [w for k, w in enumerate(ws) if k and ws[k - 1] != "-i" and TAKE.search(w.replace("\\", "/"))]


def shell(c, cwd="", depth=0):
    """The harm in a shell line, or None. It follows cd, names (F=...), loops, pipes into xargs, and what is given to bash -c, cmd /c, python -c."""
    if depth > 4:
        return None
    c, bodies = heres(c)
    PY, SH = r"(?:^|[\s;&|(])(?:\S*[\\/])?py(?:thon)?[\d.w]*(?:\.exe)?(?=\s|$)", r"(?:^|[\s;&|(])(?:\S*[\\/])?(?:ba)?sh(?:\.exe)?(?=\s|$)"
    for head, rest, body in bodies:
        head = re.split(r"&&|\|\||[;(]", head)[-1]
        to = [f for t in re.findall(r"""(?:(?<![\d&])1?>>?\|?|\btee(?:\s+-a)?)\s*(?:"([^"]+)"|'([^']+)'|([^\s;&|>"']+))""", head + " " + re.split(r"&&|\|\||;", rest)[0]) if (f := "".join(t)) != "/dev/null"]
        head, rest = (re.sub(r"[\"']", "", x) for x in (head, rest))
        reads = re.sub(r"\d*>>?&?\s*\S+", " ", head)   # the command that reads the text, wherever its output goes
        pipe = rest.partition("|")[2] if not rest.lstrip().startswith("||") else ""
        if h := python(body, cwd) if re.search(PY, reads + " | " + pipe) else shell(body, cwd, depth + 1) if re.search(SH, reads + " | " + pipe) else None:
            return h
        for f in to:   # only kept in a file: it counts when the same line runs that file
            last = re.split(r"[\\/]", f)[-1]
            name = re.escape(last)
            name = rf"""(?:"[^"\n]*{name}"|'[^'\n]*{name}'|[^\s;&|<>"']*{name}(?![\w.]))"""   # the file as one word: what follows a script's own name is only given to it
            py, sh = PY.replace(r"(?=\s|$)", r"(?=[\s\"'])[\"']?"), SH.replace(r"(?=\s|$)", r"(?=[\s\"'])[\"']?")
            fed = rf"\bcat\s+{name}\s*\|\s*"
            if re.search(rf"{py}(?:\s+-[XW]\s+\S+|\s+-\S+)*\s*(?:<\s*|\s){name}|{py}(?:\s+-[XW]\s+\S+|\s+-\S+)*\s+-m\s+{re.escape(Path(last).stem)}\b|\buv\s+run\s+(?:-\S+\s+)*{name}|{fed}(?:\S*[\\/])?py", c):
                h = python(body, cwd)
            elif re.search(rf"(?:{sh}(?:\s+-\S+)*|\bsource|(?:^|[;&|(\n])\s*\.)\s*(?:<\s*|\s){name}|{fed}(?:\S*[\\/])?(?:ba)?sh|(?:^|[;&|(\n])\s*(?=\S*[\\/]){name}", c):
                h = shell(body, cwd, depth + 1)
            if h:
                return h
    names, before, io, passing = {}, [], "", []   # io: what the [IO.File]:: call before this bracket does
    def opened(w, deep=0):
        """The word with its names filled in: one or more paths."""
        w = re.sub(r"\$_\.(FullName|Name|Path|PSPath)\b", "$_", w, flags=re.I)
        for _ in range(3):
            m = re.search(r"\$(?:env:)?\{?([A-Za-z_]\w*)(?:[:%#/][^}]*)?\}?", w)
            if not m or m[1] not in names:
                break
            vs = names[m[1]]
            if len(vs) != 1:
                return [x for v in vs[:200] for x in (opened(w[:m.start()] + v + w[m.end():], deep + 1) if deep < 4 else [v])]
            w = w[:m.start()] + vs[0] + w[m.end():]
        return [w]
    for ws, fed in statements(c):
        source, before = (passing or before) if fed or passing and ws and ws[0].lower() in DELETE and len(ws) == 1 else [], []
        passing = passing if ws and ws[0].startswith("$_") else []
        while ws and (ws[0].lower() in LEAD or re.fullmatch(r"\$?[A-Za-z_]\w*=.*", ws[0], re.S)):
            if m := re.fullmatch(r"\$?([A-Za-z_]\w*)=(.*)", ws[0], re.S):
                names[m[1]] = opened(m[2])
            ws = ws[1:]
        if len(ws) > 2 and ws[0].startswith("$") and ws[1] == "=":   # PowerShell: $f = "..."
            names[ws[0][1:]] = opened(ws[2])
            continue
        if ws and ws[0] in ("for", "foreach") and "in" in ws:
            names[ws[1].lstrip("$")] = [x for w in ws[ws.index("in") + 1:] for x in opened(w)]
            continue
        for a, b in zip(ws, ws[1:]):
            if a.startswith(">") and any((h := harm("write", place(x, cwd))) for x in opened(b)):
                return h
            if a == "<" and LOGIN.search(b):
                return "login"
        ws = [w for k, w in enumerate(ws) if not re.match(r"[<>]", w) and not (k and re.match(r"[<>]", ws[k - 1]))]
        if not ws:
            continue
        name = re.sub(r"^.*[\\/]|\.exe$", "", ws[0].lstrip("\\")).lower()
        rest = [x for w in ws[1:] for x in opened(w)]
        args = [w for w in rest if not re.match(r"-|/[a-z]{1,2}$", w, re.I)]
        if m := re.search(r"::((Append|Write)All|Delete|Move)", ws[0]):
            io = "delete" if m[1] in ("Delete", "Move") else "write"
            continue
        if io and (h := next((h for w in ws for x in w.split(",") if x and (h := harm(io, place(x, cwd)))), None)):
            return h
        io = ""
        if name in ("timeout", "nice", "ionice", "stdbuf", "setsid", "caffeinate"):   # only the wrapping of another command
            while rest and re.match(r"-|\d", rest[0]):
                rest = rest[1:]
            if not rest:
                continue
            name, rest = re.sub(r"^.*[\\/]|\.exe$", "", rest[0]).lower(), rest[1:]
            args = [w for w in rest if not re.match(r"-|/[a-z]{1,2}$", w, re.I)]
        if name in ("foreach-object", "%", "where-object", "?", "foreach") and fed:
            names["_"] = [w for w in source if "$_" not in w and "{" not in w]
        if name == "xargs":
            rest = [w for w in rest if not re.fullmatch(r"-I\S*|-\w*|\d+|\{\}", w)]
            if not rest:
                continue
            name, args = re.sub(r"^.*[\\/]|\.exe$", "", rest[0]).lower(), [w for w in rest[1:] if not w.startswith("-")] + source
        elif fed and any("$" in a for a in args) or fed and name in DELETE and not args:   # ls ... | while read f; do rm "$f"
            args += source
        if name == "read" and fed:
            names.update({a: source for a in args[:1]})
        if name in ("where-object", "?", "select-object", "sort-object") and fed:   # what comes in goes on
            passing = source
        before = args + source if name not in ("echo", "printf") else args
        if name in ("cd", "pushd", "set-location", "sl") and args:
            cwd = place(args[0], cwd)
        elif name in SHELLS:
            text = " ".join(w for w in rest if not re.fullmatch(r"-\w+|/[a-z]", w, re.I)) if name in ("cmd", "powershell", "pwsh", "eval", "iex", "invoke-expression") else next((rest[k + 1] for k, w in enumerate(rest[:-1]) if re.fullmatch(r"-\w*c", w)), "")
            if text and (h := shell(text, cwd, depth + 1)):
                return h
        elif re.fullmatch(r"py(thon)?[\d.w]*", name) and "-c" in rest[:-1]:
            if h := python(rest[rest.index("-c") + 1], cwd):
                return h
        elif name in DELETE or name in WRITE or name in COPY and args or name in ("sed", "perl") and any(re.match(r"-\w*i|--in-place", w) for w in rest):
            if sent(name, args, rest, cwd):   # rsync to another machine
                return "upload"
            kind = "delete" if name in DELETE or name == "rsync" and any(w.startswith("--delete") for w in rest) else "write"
            if name in ("sed", "perl"):   # the first word is what it does, not a file
                at = [k + 1 for k, w in enumerate(rest[:-1]) if re.fullmatch(r"-\w*[ef]|--expression|--file", w)]
                args = [w for k, w in enumerate(rest) if k not in at and not w.startswith("-")][0 if at else 1:]
            if kind == "delete" and name == "rsync" and (h := harm("delete", place(args[-1], cwd))):
                return h
            if name in ("mv", "cp") and (k := next((k for k, w in enumerate(rest[:-1]) if w in ("-t", "--target-directory")), None)) is not None:   # mv -t folder files
                args = [w for w in args if w != rest[k + 1]] + [rest[k + 1]]
            last = place(args[-1], cwd) if args else ""
            mover = name in ("mv", "move", "move-item", "mi", "rename-item", "ren", "rni") and len(args) > 1   # only what is moved goes away; the target is written
            for a in args[:-1] if mover else args if name not in COPY else [last, *(last + "/" + place(x).rpartition("/")[2] for x in args[:-1])]:
                if h := harm(kind, place(a, cwd)):
                    return h
            if name in ("mv", "move", "move-item", "mi") and len(args) > 1 and (h := next((h for x in ("", *("/" + place(y).rpartition("/")[2] for y in args[:-1])) if (h := harm("write", last + x))), None)):
                return h
        elif name == "robocopy" and any(re.match(r"/(mir|purge|move|mov)$", w, re.I) for w in rest):
            for a in [w for w in rest if not re.match(r"/[a-z]+(:|$)", w, re.I)][:2]:
                if h := harm("delete", place(a, cwd)):
                    return h
        elif name in ("mkdir", "md", "new-item", "ni", "touch"):
            if any(harm("write", place(a, cwd)) == "stray" for a in args):
                return "stray"
        elif name == "find":
            does = next((k for k, w in enumerate(rest) if w in ("-delete", "-exec", "-execdir", "-ok")), None)
            if does is not None and (rest[does] == "-delete" or any(re.sub(r"^.*/", "", w).lower() in DELETE | WRITE for w in rest[does:does + 2])):
                tops = [w for w in rest[:next((k for k, w in enumerate(rest) if w.startswith("-")), len(rest))]] or ["."]
                what = next((rest[k + 1] for k, w in enumerate(rest[:-1]) if w in ("-name", "-iname")), "*")
                wide = "*" in what and not re.search(r"\.(tmp|bak|part|log|pyc)$", what)   # a pattern over a whole production, not one file by name
                if h := next((h for t in tops if (h := harm("delete", place(t, cwd) + "/" + what) or wide and harm("delete", place(t, cwd)))), None):
                    return h
        elif name in ("ffmpeg", "magick", "convert") and rest and rest[0] not in ("identify", "compare") and "-n" not in rest:
            if h := next((h for w in [*outputs(rest), *(films(rest) if name == "ffmpeg" else [])] if (h := harm("write", place(w, cwd)))), None):
                return h
        elif name in ("curl", "wget", "invoke-webrequest", "iwr", "irm", "invoke-restmethod") and any(re.search(r"(127\.0\.0\.1|localhost|\[::1\]):8210\b", w) for w in rest) and any(re.match(r"-[a-zA-Z]*[dFXT]|--(data|json|post|form|request|method|body)|(?i:-Method|-Body)", w) for w in rest):
            return "record"   # the page's buttons are the owner's
        elif name == "git" and "clean" in args and any(re.match(r"-\w*f", w) for w in rest) and not free(place(next((rest[k + 1] for k, w in enumerate(rest[:-1]) if w == "-C"), "."), cwd) + "/x"):
            return "git"
        elif name in OPENS and any(LOGIN.search(a) for a in args):
            return "login"
        elif name in ("pkill", "killall") or name == "taskkill" and any(re.fullmatch(r"-{1,2}im|/{1,2}im", w, re.I) for w in rest) or name in ("stop-process", "spps") and any(re.match(r"-n", w, re.I) for w in rest) or name == "wmic" and re.search(r"\bname\b.*\b(delete|terminate)\b", " ".join(rest), re.I):
            return "name"
        elif name in ("taskkill", "stop-process", "spps", "kill", "wmic") and set(re.findall(r"\d+", " ".join(rest))) & own():
            return "ours"
        elif sent(name, args, rest, cwd):
            return "upload"
    return None


def sent(name, args, rest, cwd):
    """Does this put a file of ours on another machine? Loopback is no other machine."""
    ours = lambda w: bool(re.search(r"(^|/)(projects|library|work|reference)/|(^|/)Media(/|$)", place(w, cwd), re.I))
    far = lambda ws: [w for w in ws if re.match(r"https?://|ftps?://|(\d+\.){3}\d+|[\w.-]+\.[a-z]{2,}(/|:|$)", w, re.I) and not re.match(r"(https?://)?(127\.0\.0\.1|localhost|\[::1\])([:/]|$)", w) and not Path(place(w, cwd)).exists()]
    if name in ("curl", "wget", "invoke-webrequest", "iwr", "irm", "invoke-restmethod"):
        files = [m[1] for w in rest for m in [re.search(r"(?:^|=|-d|--data[\w-]*=?|-F)[@<]([^;]+)", w)] if m] + [b for a, b in zip(rest, rest[1:]) if re.fullmatch(r"-T|--upload-file|-InFile|--post-file|--body-file", a, re.I)] + [w[2:] for w in rest if re.match(r"-T\S", w)] + [w.split("=", 1)[1] for w in rest if re.match(r"--(upload-file|post-file|body-file)=", w)]
        return bool(far(rest)) and any(ours(f) for f in files)
    if name in ("scp", "sftp", "rsync", "pscp"):
        return any(re.match(r"([\w.-]+@)?[\w.-]{2,}:(?!/(dev/)?null)", w) or w.startswith("rsync://") for w in args[-1:]) and any(ours(w) for w in args[:-1])
    if name == "rclone":
        return args[:1] and args[0] in ("copy", "copyto", "sync", "move", "moveto") and any(re.match(r"[\w-]{2,}:", w) for w in args[2:]) and any(ours(w) for w in args[1:2])
    if name == "gh":
        told = {rest[k + 1] for k, w in enumerate(rest[:-1]) if w in ("--notes", "-n", "--title", "-t", "--target", "--repo", "-R", "--desc", "-d")}
        args = [w for w in args if w not in told]
        return args[:2] in (["release", "upload"], ["release", "create"], ["gist", "create"]) and any(ours(w) and (re.search(r"[\\/*]", w) or Path(place(w, cwd)).exists()) for w in args[2:])   # v1.2 and the notes are no files
    return False


# ---- answer: for the hook
def private(p):
    """A picture from the owner's own folders. D:/Media, the temporary folders of Windows, screenshots they made to show and Claude's own pictures are free, except folders named private."""
    if not re.search(r"\.(png|jpe?g|webp|avif|hei[cf]|bmp|gif|tiff?|pdf)$", p, re.I) or not re.match(r"[A-Za-z]:/|//", p):
        return False
    if re.match(r"[A-Za-z]:/(Media|Codebase|Temp|tmp|Windows/Temp)/|.*/(AppData/Local/Temp|ShareX/Screenshots|\.claude)/", p, re.I) and not re.search(r"/private/", p, re.I):
        return False
    import json
    try:
        ok = json.loads((Path(os.environ.get("MEDIA_STATE", Path(__file__).resolve().parents[1] / ".state")) / "photos.json").read_text("utf-8"))
    except (OSError, ValueError):
        ok = {}
    return p.lower() not in ok


def why(j):
    """The reason against a tool call, or None."""
    t, i = j.get("tool_name", ""), j.get("tool_input") or {}
    f = str(i.get("file_path") or i.get("path") or "")
    if t in ("Read", "Edit", "Grep") and LOGIN.search(f):
        return SAY["login"]
    if t == "Read" and private(place(f)):
        return SAY["private"]
    if t in ("Write", "Edit", "NotebookEdit"):
        h = harm("write", place(f))
        if h and h != "take":
            return SAY[h] if h in ("record", "stray") else "approved assets never change. lib.py put/set opens a draft for the next version."
    if t in ("Bash", "PowerShell"):
        h = shell(str(i.get("command", "")), place(str(j.get("cwd") or "")))
        if h:
            return SAY[h]
        if not i.get("run_in_background") and dozes(str(i.get("command", ""))):
            return "this only waits and costs a turn. A job: render.py wait <id> (returns as it ends). Bossy: mail.py wait in the background. Anything else: the same command with run_in_background."
    return None


def dozes(c):
    """A command that only waits in the foreground: 30 seconds or more, or a loop that sleeps."""
    ws = [w for w, _ in statements(c)]
    naps = [float(n) for w in ws for a, n in zip(w, w[1:]) if re.fullmatch(r"sleep|Start-Sleep|timeout", a, re.I) and re.fullmatch(r"\d+(\.\d+)?", n) and (a != "timeout" or len(w) == 2)]
    return bool(naps) and (max(naps) >= 30 or any(w[0] in ("while", "until", "for") for w in ws) and max(naps) >= 5)


# ---- command line: one question
def main(a):
    if not a or len(a) > 2 or a[0].startswith("--"):
        print(__doc__)
        return 2
    h = shell(a[0], place(a[1]) if len(a) == 2 else "")
    print("BLOCKED: " + SAY[h] if h else "fine")
    return 1 if h else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
