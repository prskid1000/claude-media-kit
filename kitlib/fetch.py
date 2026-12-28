"""fetch: download the models in models.json: resumable, sha256-checked, one at a time.
Usage: python -X utf8 fetch.py            download what is missing
       python -X utf8 fetch.py status     show progress only
       python -X utf8 fetch.py remove <file> --owner-said "<their words>"     a model file that is in no list any more
Files: reads models.json; writes .comfyui/models, .part while a file is not whole.
Exit codes: 0 ok, 1 a file failed or another download runs, 2 usage."""
import hashlib, json, re, shutil, subprocess, sys, time, urllib.request
from pathlib import Path
HERE = Path(__file__).resolve().parent
MODELS = HERE.parents[1] / ".comfyui" / "models"
ITEMS = []
for m in json.loads((HERE / "models.json").read_text("utf-8")):   # "files" + "folder": a model of many files, at one fixed version
    ITEMS += [{**m, "file": f, "to": f"{m['folder']}/{f}"} for f in m["files"]] if "files" in m else [m]

def dest(i): return MODELS / i.get("to", i["file"])
def part(i): d = dest(i); return d.with_name(d.name + ".part")

def info(i):
    if "url" in i: return i["size"], i["sha256"]   # from the maker's own server: size and sum are written down here
    req = urllib.request.Request(f"https://huggingface.co/api/models/{i['repo']}/revision/{i.get('rev', 'main')}?blobs=true", headers={"User-Agent": "python-urllib"})
    for s in json.load(urllib.request.urlopen(req, timeout=60))["siblings"]:
        if s["rfilename"] == i["file"]: return s["size"], (s.get("lfs") or {}).get("sha256") or s["blobId"]
    raise SystemExit(f"not in repo: {i['repo']} {i['file']}")

def status():
    for i in ITEMS:
        d, p = dest(i), part(i)
        state = f"done {d.stat().st_size/1e9:6.2f} GB" if d.exists() else f"part {p.stat().st_size/1e9:6.2f} GB" if p.exists() else "waiting       "
        print(f"{state}  {i['job']:<15} {d.name}")

def fetch(i):
    d, p = dest(i), part(i)
    if d.exists(): return True
    d.parent.mkdir(parents=True, exist_ok=True)
    size, sha = info(i)
    room = shutil.disk_usage(MODELS).free - (size - (p.stat().st_size if p.exists() else 0))
    if room < 25e9: raise SystemExit(f"{d.name}: needs {size/1e9:.0f} GB and 25 GB must stay free. care.py disk")
    for _ in range(200):
        have = p.stat().st_size if p.exists() else 0
        if have >= size: break
        subprocess.run(["curl", "-sSfL", "-C", "-", "--connect-timeout", "30", "--speed-limit", "1000", "--speed-time", "60",
                        "-o", str(p), i.get("url") or f"https://huggingface.co/{i['repo']}/resolve/{i.get('rev', 'main')}/{i['file']}"])
        if (p.stat().st_size if p.exists() else 0) < size: time.sleep(10)
    h = hashlib.sha256() if len(sha) == 64 else hashlib.sha1(b"blob %d\0" % size)   # small files carry only a git hash
    with p.open("rb") as f:
        while b := f.read(1 << 24): h.update(b)
    if h.hexdigest() != sha:
        print("BAD CHECKSUM, kept as .bad:", d.name, flush=True); p.replace(p.with_suffix(".bad")); return False
    p.replace(d); print("OK", d.name, flush=True); return True

def remove(name, said):
    """Only a file nobody needs, only with the owner's own words."""
    from lib import No, heard, yes
    p = (MODELS / name).resolve()
    if MODELS.resolve() not in p.parents or not p.is_file():
        raise No(f"no file {name} in {MODELS}: give its path from there, diffusion_models/x.safetensors")
    if p in {dest(i).resolve() for i in ITEMS}:
        raise No(f"{p.name} is in models.json: a command needs it")
    yes(said, f"deleting {p.name}")
    if not heard(said, whole=True) or not re.search(r"(?<![\w.-])" + re.escape(p.name) + r"(?![\w-]|\.\w)", said, re.I) or re.search(r"\b(keep|except|rakho|rakhna)\b", said, re.I) or not re.search(r"\b(delete|remove|erase|hatao|hata do|mita do)\b", said, re.I):
        raise No(f"no message of the owner here says delete {p.name}: ask them; the answer needs that word and the file's whole name")
    p.unlink()
    return p

if __name__ == "__main__":
    if sys.argv[1:] == ["status"]: status()
    elif len(sys.argv) == 5 and sys.argv[1] == "remove" and sys.argv[3] == "--owner-said":
        from lib import No
        try: print("deleted", remove(sys.argv[2], sys.argv[4]))
        except No as e: print("REFUSED:", e); sys.exit(1)
    elif sys.argv[1:]:   # "--help" once started the real run
        print(__doc__)
        sys.exit(2)
    else:
        bad = []
        from lib import No, locked
        try:
            with locked("fetch", 1):
                for i in ITEMS:
                    try: ok = fetch(i)
                    except Exception as e: print("ERROR", i["file"], e, flush=True); ok = False
                    if not ok: bad.append(i["file"])
        except No: sys.exit("another download is running: fetch.py status")
        import mail   # late: status needs no state
        mail.event("model downloads ended: " + ("all fine" if not bad else f"failed: {bad}"))
        print("ALL DONE" if not bad else f"FAILED: {bad}"); sys.exit(bool(bad))
