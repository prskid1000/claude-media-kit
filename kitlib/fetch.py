"""Download the models in models.json: resumable, sha256-checked, one at a time.
fetch.py            download what is missing
fetch.py status     show progress only"""
import hashlib, json, shutil, subprocess, sys, time, urllib.request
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

if __name__ == "__main__":
    if sys.argv[1:] == ["status"]: status()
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
