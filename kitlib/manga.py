"""manga: from page files to finished manga, comic or webtoon pages. The picture model draws panels without words; borders, bubbles and words are set by code, so text can change without a new picture.
Usage: python -X utf8 manga.py lint <project>                    faults in the page files before any GPU time
       python -X utf8 manga.py draw <project> <page> [<panel>] [--rest] [--seed N] [--extra] [--why "<wrong -> different now>"]    puts panels into the queue: panels/<page>-<panel>-vN.png
       python -X utf8 manga.py pick <project> <page> <panel> <n> "<yes; no what; ...>" --by <who looked>    one answer per question (panel "questions", else the four usual ones); all yes = this drawing goes into the page
       python -X utf8 manga.py page <project> [<page>]           pages/<page>.json -> out/<page>.png and .html, with the lettering faults. Panels without art are drawn as boxes: that is the name (storyboard)
       python -X utf8 manga.py book <project>                    all pages -> out/<project>.pdf and .cbz
book.json: {"title","direction":"ltr"|"rtl","language":"hi","width":1600,"height":2263,"colour":false,"style":"...","font":"Nirmala UI","drawn":{"character/x":["refs/x.png"]},"describe":{"character/x":"the look without colour words"}}
   drawn: ink versions of the assets, made once with image edit. Without them photo references leave photo backgrounds in the panels. describe: colour words in an asset's text make a black and white panel coloured.
   A place in "assets" pulls every panel into its wide view: give it to wide shots only, and put the background of a close-up into "picture".
pages/001.json: {"rows":[{"h":3,"panels":[{"id":"p1","w":2,"assets":["character/x"],"clothes":{},"picture":"what is seen, {x} for a person","shot":"close-up","art":null,"focus":[0.5,0.5],
   "heads":{"character/x":[0.4,0.1,0.6,0.35]},
   "words":[{"who":"character/x","text":"...","kind":"speech"|"shout"|"whisper"|"thought"|"narration"|"sfx","at":[0.3,0.2],"size":34,"turn":0}]}]}]}
   assets are pinned in the project; clothes: {"x": "..."} by short name; describe: {"character/x": "other text"}, pictures: {"character/x": ["face"]} as in film.py. Say what is there: lint refuses no, not, without.
   h and w are shares. heads: left, top, right, bottom as shares of the art file, measured after drawing. at: middle of the bubble as a share of the panel; leave it out and a free place is searched. art: null takes the newest.
Exit codes: 0 ok, 1 refused or a fault, 2 usage."""
import json, re, shutil, subprocess, sys, tempfile, zipfile
from html import unescape
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import film, render   # noqa: E402
from lib import No, load, save, version   # noqa: E402

KINDS = ("speech", "shout", "whisper", "thought", "narration", "sfx")
MARGIN, ROW_GAP, GAP, SMALLEST = 60, 34, 18, 26   # at 1600 wide; below 26 it is unreadable on a phone
BROWSERS = ("C:/Program Files/Google/Chrome/Application/chrome.exe", "C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe")
HTML = """<!doctype html><meta charset="utf-8"><style>
@page{size:%(w)dpx %(h)dpx;margin:0}html,body{margin:0;background:#fff}#pg{position:relative;width:%(w)dpx;height:%(h)dpx;overflow:hidden;background:#fff}
.p{position:absolute;overflow:hidden;box-sizing:border-box;border:5px solid #111;background:#eee}.p img{position:absolute;max-width:none;%(grey)s}
.p .no{position:absolute;left:12px;right:12px;bottom:12px;font:24px 'Segoe UI';color:#555}
svg{position:absolute;left:0;top:0}.t{position:absolute;text-align:center;line-height:1.28;color:#111;font-weight:600;font-family:'%(font)s','Nirmala UI','Comic Sans MS',sans-serif;text-wrap:balance}
.sfx{font-weight:900;line-height:1;white-space:nowrap;-webkit-text-stroke:10px #fff;paint-order:stroke fill}</style>
<div id="pg"></div><script type="application/json" id="d">%(data)s</script><script>
onload=async()=>{const D=JSON.parse(document.getElementById('d').textContent),pg=document.getElementById('pg'),W=%(w)d,H=%(h)d,bad=[],all=[],NS='http://www.w3.org/2000/svg';
const svg=document.createElementNS(NS,'svg');svg.setAttribute('width',W);svg.setAttribute('height',H);
const hit=(a,b,m=0)=>a[0]<b[2]+m&&a[2]>b[0]-m&&a[1]<b[3]+m&&a[3]>b[1]-m,mid=b=>[(b[0]+b[2])/2,(b[1]+b[3])/2],far=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1]);
await document.fonts.ready;const jobs=[];
for(const p of D.panels){const e=document.createElement('div');e.className='p';const [x,y,w,h]=p.box;e.style.cssText=`left:${x}px;top:${y}px;width:${w}px;height:${h}px`;pg.append(e);p.hd={};
 let s=null;if(p.src){const i=new Image();try{await new Promise((ok,no)=>{i.onload=ok;i.onerror=no;i.src=p.src});const k=Math.max(w/i.naturalWidth,h/i.naturalHeight),iw=i.naturalWidth*k,ih=i.naturalHeight*k,ox=(w-iw)*p.focus[0],oy=(h-ih)*p.focus[1];
   i.style.cssText=`left:${ox-5}px;top:${oy-5}px;width:${iw}px;height:${ih}px`;e.append(i);s=[ox,oy,iw,ih]}catch(_){bad.push(`${p.id}: the art cannot be read`)}}
 else{const n=document.createElement('div');n.className='no';n.textContent=`${p.id} ${p.shot||''}: ${p.picture}`;e.append(n)}
 if(s)for(const [k,b] of Object.entries(p.heads||{}))p.hd[k]=[x+s[0]+b[0]*s[2],y+s[1]+b[1]*s[3],x+s[0]+b[2]*s[2],y+s[1]+b[3]*s[3]];}
pg.append(svg);
for(const p of D.panels){const [x,y,w,h]=p.box,heads=Object.values(p.hd),n=p.words.length,fixed=[];let last=null;
 const made=p.words.map(q=>{const t=document.createElement('div'),box=q.kind=='narration',fx=q.kind=='sfx',name=`${p.id} "${q.text.slice(0,18)}"`;t.className='t'+(fx?' sfx':'');t.textContent=q.text;t.style.fontSize=q.size+'px';pg.append(t);
  let tw=0,th=0,best=null;if(!fx)for(let m=q.size*3;m<=w*.8;m+=q.size/2){t.style.width='max-content';t.style.maxWidth=m+'px';const r=t.getBoundingClientRect(),want=box?3:1.7,c=Math.abs(Math.log(r.width/r.height/want))+(t.scrollWidth>r.width+1?9:0);if(!best||c<best[0])best=[c,m]}
  if(best)t.style.maxWidth=best[1]+'px';({width:tw,height:th}=t.getBoundingClientRect());
  const big=q.kind=='shout'?1.2:1,a=fx?tw/2:box?tw/2+16:(tw*.66+8)*big,b=fx?th/2:box?th/2+10:(th*.72+8)*big,at=(cx,cy)=>[cx-a,cy-b,cx+a,cy+b],c=q.at&&[x+q.at[0]*w,y+q.at[1]*h];if(c)fixed.push(at(...c));return {t,box,fx,name,tw,th,a,b,at,c}});
 p.words.forEach((q,j)=>{let {t,box,fx,name,tw,th,a,b,at,c}=made[j];
  if(!c){let top=1e9;for(let u=0;u<=14;u++)for(let v=0;v<=14;v++){const cx=x+a+14+(w-2*a-28)*u/14,cy=y+b+14+(h-2*b-28)*v/14,r=at(cx,cy);if(2*a+28>w||2*b+28>h||heads.some(g=>hit(r,g,8))||all.some(g=>hit(r,g.r,6))||fixed.some(g=>hit(r,g,6)))continue;
    if(last&&cy<last[1]-10)continue;const side=n>1?j/(n-1):0,wx=D.rtl?1-side:side,g=p.hd[q.who];let z=Math.abs((cx-x)/w-wx)*.6+(cy-y)/h*.7+(g?far([cx,cy],mid(g))/w*.6:0);if(box)z=(cx-x)/w+(cy-y)/h*2;else if(g&&heads.some(o=>o!==g&&far([cx,cy],mid(o))<far([cx,cy],mid(g))*.8))z+=5;if(z<top){top=z;c=[cx,cy]}}
   if(!c){bad.push(`${name}: no free place, shorten it or crop the panel wider`);c=[x+w/2,y+b+14]}}
  const r=at(...c),g=p.hd[q.who];t.style.left=c[0]-tw/2+'px';t.style.top=c[1]-th/2+'px';if(q.turn)t.style.rotate=q.turn+'deg';
  if(r[0]<20||r[1]<20||r[2]>W-20||r[3]>H-20)bad.push(`${name}: leaves the page`);
  if(!fx)for(const [k,z] of Object.entries(p.hd))if(hit(r,z))bad.push(`${name}: covers the head of ${k}`);
  for(const z of all)if(hit(r,z.r))bad.push(`${name}: lies over ${z.name}`);
  if(!fx&&last&&c[1]<last[1]-b)bad.push(`${name}: stands above the words that come before it`);
  if(!fx&&!box&&g&&heads.some(z=>z!==g&&far(c,mid(z))<far(c,mid(g))*.8))bad.push(`${name}: is nearer to another person than to ${q.who}`);
  if(!fx&&!box&&p.src&&q.who&&!g)bad.push(`${name}: no head measured for ${q.who}, so no tail`);
  all.push({r,name});if(!fx)last=c;if(fx)return;
  let body='',tail='';if(box)body=`M${r[0]} ${r[1]}H${r[2]}V${r[3]}H${r[0]}Z`;
  else{const N=q.kind=='shout'?28:72,pt=[];for(let i=0;i<N;i++){const o=2*Math.PI*i/N,k=q.kind=='shout'?(i%%2?.83:1):q.kind=='thought'?1+.05*Math.abs(Math.sin(o*6)):1;pt.push(`${c[0]+a*k*Math.cos(o)} ${c[1]+b*k*Math.sin(o)}`)}body='M'+pt.join('L')+'Z';
   if(g){const m=[(g[0]+g[2])/2,g[1]+(g[3]-g[1])*.75],o=Math.atan2((m[1]-c[1])/b,(m[0]-c[0])/a),e0=[c[0]+a*Math.cos(o),c[1]+b*Math.sin(o)],len=far(e0,m),tipAt=z=>[e0[0]+(m[0]-e0[0])*z,e0[1]+(m[1]-e0[1])*z];let z=Math.min(.55*len,Math.max(130,.4*len))/len;while(z>.05&&hit([...tipAt(z),...tipAt(z)],g,6))z-=.02;const tip=tipAt(z);
    if(q.kind=='thought')tail=[.35,.75].map((k,i)=>{const s=11-i*4,X=e0[0]+(tip[0]-e0[0])*k,Y=e0[1]+(tip[1]-e0[1])*k;return `M${X-s} ${Y}a${s} ${s} 0 1 0 ${2*s} 0a${s} ${s} 0 1 0 ${-2*s} 0Z`}).join('');
    else{const f=k=>`${c[0]+a*.97*Math.cos(o+k)} ${c[1]+b*.97*Math.sin(o+k)}`;tail=`M${f(-.17)}L${tip[0]} ${tip[1]}L${f(.17)}Z`}}}
  for(const s of [1,0])for(const d of [tail,body])if(d){const k=document.createElementNS(NS,'path');k.setAttribute('d',d);k.setAttribute('fill','#fff');if(s){k.setAttribute('stroke','#111');k.setAttribute('stroke-width',8);k.setAttribute('stroke-linejoin','round');if(q.kind=='whisper')k.setAttribute('stroke-dasharray','14 9')}svg.append(k)}
 })}
const o=document.createElement('script');o.type='text/plain';o.id='report';o.textContent=JSON.stringify(bad);document.body.append(o)}</script>"""


def book(p):
    f = film.home(p) / "book.json"
    if not f.exists():
        raise No("no book.json")
    return {"direction": "ltr", "width": 1600, "height": 2263, "colour": False, "style": "", "font": "Nirmala UI", "title": p, **load(f)}


def pages(p):
    return sorted((film.home(p) / "pages").glob("*.json"))


def page(p, n):
    f = film.home(p) / "pages" / f"{n}.json"
    if not f.exists():
        raise No(f"no page {n}")
    return load(f)


def boxes(b, d):
    """[(panel, [x, y, w, h])] in reading order."""
    out, rows = [], d["rows"]
    free, y = b["height"] - 2 * MARGIN - ROW_GAP * (len(rows) - 1), MARGIN
    for r in rows:
        h, ps = free * r.get("h", 1) / sum(q.get("h", 1) for q in rows), r["panels"]
        wide, x = b["width"] - 2 * MARGIN - GAP * (len(ps) - 1), MARGIN
        for q in ps:
            w = wide * q.get("w", 1) / sum(z.get("w", 1) for z in ps)
            out.append((q, [round(b["width"] - x - w if b["direction"] == "rtl" else x), round(y), round(w), round(h)]))
            x += w + GAP
        y += h + ROW_GAP
    return out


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
    if b["direction"] not in ("ltr", "rtl"):
        out.append("book.json: direction is ltr or rtl")
    if not fs:
        return out + ["no pages/*.json"]
    for f in fs:
        n, d = f.stem, load(f)
        bx = boxes(b, d) if d.get("rows") and all(r.get("panels") for r in d["rows"]) else []
        ids, words = [q.get("id") for q, _ in bx], [w for q, _ in bx for w in q.get("words", [])]
        if not 1 <= len(bx) <= 7:
            out.append(f"{n}: {len(bx)} panels, wanted 1 to 7")
        if len(set(ids)) < len(ids) or None in ids:
            out.append(f"{n}: every panel needs its own id")
        if len(words) > 8:
            out.append(f"{n}: {len(words)} texts, more than 8 is hard to read")
        for q, (_, _, w, h) in bx:
            i = f"{n} {q.get('id')}"
            if not q.get("picture"):
                out.append(f"{i}: no picture text")
            elif m := film.WORD.search(q["picture"]):
                out.append(f"{i}: '{m[0]}' in picture: the model draws what it reads, say what is there")
            if not 1 / 3 <= w / h <= 3:
                out.append(f"{i}: shape {w}x{h} is too long for one drawing")
            if sum(a.startswith("character/") for a in q.get("assets", [])) > 3:
                out.append(f"{i}: more than 3 people, the model mixes them up")
            for t in q.get("words", []):
                if t.get("kind") != "sfx" and not film.script_has(p, t.get("text", "")):
                    out.append(f"{i}: '{t.get('text', '')}' is not in script.md word for word: change the one that is wrong")
                if t.get("kind", "speech") not in KINDS:
                    out.append(f"{i}: kind {t['kind']} is not one of {', '.join(KINDS)}")
                if len(t.get("text", "").split()) > 25 or not t.get("text"):
                    out.append(f"{i}: a bubble needs 1 to 25 words")
                if t.get("size", 34) < SMALLEST:
                    out.append(f"{i}: size {t['size']} is unreadable on a phone, {SMALLEST} is the smallest")
                if t.get("kind", "speech") not in ("sfx", "narration") and not t.get("who"):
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
    q = next((q for r in d["rows"] for q in r["panels"] if q["id"] == i), None)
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


def chrome(*a):
    exe = next((b for b in BROWSERS if Path(b).exists()), None) or shutil.which("chrome") or shutil.which("msedge")
    if not exe:
        raise No("no Chrome or Edge found: it sets the words")
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
        r = subprocess.run([exe, "--headless=new", "--disable-gpu", "--no-first-run", "--hide-scrollbars", "--force-device-scale-factor=1", "--allow-file-access-from-files", "--virtual-time-budget=8000", f"--user-data-dir={t}", *a], capture_output=True, timeout=90)
    return r.stdout.decode("utf-8", "replace")


def build(p, n):
    b, d, h = book(p), page(p, n), film.home(p)
    (h / "out").mkdir(exist_ok=True)
    data, faults = [], []
    for q, bx in boxes(b, d):
        f = art(p, n, q)
        if not f:
            faults.append(f"{q['id']}: no art yet, drawn as a box")
        data.append({"id": q["id"], "box": bx, "src": f.as_uri() if f else None, "focus": q.get("focus", [0.5, 0.5]), "heads": q.get("heads"), "shot": q.get("shot"), "picture": q["picture"],
                     "words": [{"kind": "speech", "size": 90 if w.get("kind") == "sfx" else 34, **w} for w in q.get("words", [])]})
    page_html, png = h / "out" / f"{n}.html", h / "out" / f"{n}.png"
    page_html.write_text(HTML % {"w": b["width"], "h": b["height"], "font": re.sub(r"[^\w \-]", "", b["font"]), "grey": "" if b["colour"] else "filter:grayscale(1) contrast(1.08)",
                                 "data": json.dumps({"rtl": b["direction"] == "rtl", "panels": data}, ensure_ascii=False).replace("<", "\\u003c")}, "utf-8")
    m = re.search(r'id="report">(.*?)</script>', chrome("--dump-dom", page_html.as_uri()), re.S)
    if not m:
        raise No(f"{n}: the page did not finish in the browser")
    png.unlink(missing_ok=True)
    chrome(f"--screenshot={png}", f"--window-size={b['width']},{b['height']}", page_html.as_uri())
    if not png.exists():
        raise No(f"{n}: no picture came out")
    faults += json.loads(unescape(m[1]))
    save(h / "out" / f"{n}.faults.json", faults)
    return png, faults


def bind(p):
    from PIL import Image
    b, h, fs = book(p), film.home(p), pages(p)
    pics = [h / "out" / f"{f.stem}.png" for f in fs]
    if gone := [f.stem for f, x in zip(fs, pics) if not x.exists() or x.stat().st_mtime < f.stat().st_mtime]:
        raise No(f"pages not built or older than their file: {', '.join(gone)}")
    if not pics:
        raise No("no pages")
    if open_ := [f"{f.stem} {q['id']}" for f in pages(p) for r in load(f)["rows"] for q in r["panels"] if not q.get("art")]:
        raise No(f"panels nobody picked: {', '.join(open_)}. manga.py pick")
    if bad := [f"{f.stem}: {x}" for f in fs if (y := h / "out" / f"{f.stem}.faults.json").exists() for x in load(y)]:
        raise No("faults on the pages: " + "; ".join(bad[:6]))
    ims = [Image.open(x).convert("RGB") for x in pics]
    pdf, cbz = h / "out" / f"{p}.pdf", h / "out" / f"{p}.cbz"
    ims[0].save(pdf, save_all=True, append_images=ims[1:], resolution=b["width"] / 7.17)   # B5 is 7.17 inches wide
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
