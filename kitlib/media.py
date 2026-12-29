"""media: one command for every single operation. Prints the result file, time and memory; look.py checks the result.
Usage: python -X utf8 media.py <kind> <verb> <file...> [--goes <project>/<thing>/<item> | --goes again | --out <path without suffix>] [options]     --goes: the right folder and the next number (place.py things); neither: a trial in the production's work/
image  crop F --aspect 9:16 [--center 0.5] | --size WxH [--at x,y]   resize F --width N | --height N   rotate F --by 90|180|270   flip F --way h|v
       pad F --left N --right N --top N --bottom N [--color #000000]   stitch A B [--way right|down]
       adjust F [--brightness 1.0] [--contrast 1.0]   blur F [--radius 8]   cutout F [--color #ffffff]
       make [REF ...] --text "..." [--aspect 16:9] [--mp 4] [--seed N]     new picture; the files are references, <Picture 1>, <Picture 2> in the text
       edit F [REF ...] --text "Change ..." [--mp 2] [--hold] [--seed N]     2 MP at most; a reference with another view can take over the view: then use words only. The whole picture is made again in the source's shape; --hold: same view, only one thing changes, the rest stays the source's own pixels
       mask F --what "red cup" | --size WxH --at x,y [--count 20] [--grow 0] [--sure 0.5: up to 1, higher finds less that is wrong]     white = found, all of them up to --count; or by place, for what is too small or only a line: mask F --size WxH --at x,y (top left corner)    inpaint F [REF ...] --mask M --text "..." [--fill] [--mp 2]     only the masked part changes; --fill hides the old content first
       outpaint F --left N --right N --top N --bottom N --text "what is there" [--mp 4]     the source stays as it is
       match F --to REF --mask M --ref-mask N     the masked part gets the colours of the masked part of REF (clothes that drifted)
       set F [--what faces|turns|joy,anger,...] [--text "more"] [--mp 2] [--hold]     from one master picture: six expressions, or 3/4, side and back, and one board to judge them; a shot then names one: "pictures": {"character/x": ["face_anger"]}
       upscale F [--by 2]     sharper and larger; look at faces before and after
voice  clone --ref F --text "..." [--ref-text "..."] [--voice "whisper"] [--seconds N] [--speed 1.0] [--seed N]   design --voice "female, low pitch" --text "..." [--seconds N] [--speed 1.0]
       in the text, where it is heard: [sigh] [laughter] [question-ah] [surprise-oh] [dissatisfaction-hnn]
sfx    make --text "..." [--seconds 8] [--seed N]
song   make --style "Hindi, warm female voice, folk, 92 BPM, ..." --text "[Verse] ..."|@file [--seconds 60] [--abc SCORE] [--intro 3] [--seed N]     writes the score beside the song (.abc); with sung words a long opening is cut to its last 3 bars, or --intro bars (99 leaves it); a given --abc only with --intro
       score --style "..." --text "..." [--seconds N] [--seed N]     only the score, quick
audio  trim F --from s --to s   join A B ...   mix A B ... [--gains 0,-12]   gain F --db N   fade F [--in s] [--out-fade s]   speed F --by 1.1   pitch F --by 2 (half tones, the length stays)
       through F --what phone|radio|room|hall|cave|wall|far     as heard through or in it, with a real echo; as loud as before
       tight F [--pause 0.35]     long pauses become this short; also video tight, picture and sound together
       stems F [--what karaoke|voice|all]     takes a finished song or mix apart: karaoke = everything but the voice, voice alone, or both and drums, bass, other. Traces stay: listen
       eq F --low dB --mid dB --high dB   denoise F   loudness F [--lufs -16]   convert F --to wav|mp3|flac
video  make [REF picture ...] --text "..."|@file [--seconds 5] [--size 864x480] [--first PICTURE] [--last PICTURE] [--say VOICE [--say-at 0.6] [--also 8.2=VOICE ...]] [--ref VOICE] [--seed N]
            --guide CLIP [--guide-as pose|line|ready] [--strength 0.6]: the new clip moves like this one: pose = one person's body, line = the outlines of all of it, ready = a pose, line or depth clip as it is
            new clip with sound, 5 to 15 s. References are <Picture 1>, <Picture 2>; --say: this exact recording is spoken in the clip, then silence; --also: the next recording from that second on; --ref: only the voice's sound
       extend F [REF picture ...] --text "what happens next" [--seconds 5] [--size 864x480]     the take goes on where it ends, picture and sound; the result is the old and the new part in one clip
       edit F [REF picture ...] --text "Change ..." [--sound new|old] [--size 864x480] [--say VOICE [--say-at 0.6] [--also 8.2=VOICE ...]]     one thing in a finished clip changes (clothes, an object, the weather), the movement stays; the whole picture is made again, 15 s at most. --say: the lips speak this recording instead, --text "<who> says <d>[English] the words</d>"
       mask F --what "man" [--count 1] [--sure 0.5]     a mask clip that goes along with a person or thing, up to 15 s
       apart F --what "man" --back blur|grey|dark|PICTURE|CLIP [--mask M] [--count 1] [--sure 0.5]     the person stays, everything around changes (one thing in colour, another place); light and shadow stay as they were: for a real change of place use edit
       upscale F [--by 2]     finished takes only, up to 15 s; slow: about 100 s of work for 1 s of picture
       trim F --from s --to s   crop F --aspect 9:16 [--center 0.5]   join A B ...   frame F --at s   sound F (take the sound out)
       dub F --audio A [--keep dB]   tight F [--pause 0.35]   speed F --by 0.5   resize F --height N   captions F --srt S   loop F --times N   steady F (takes the shaking out, a little narrower)   calm F [--reach 3] [--limit 0.03] (a still background stops crawling; what moves stays; over 0.05 fine movement goes too)   shake F [--by 1.0] (a hand-held camera)
More verbs, and all of one kind: media.py image | audio | voice | sfx | song | video. By what you want: ops.py find "<words>".
--text "words" or --text @file, everywhere. --wait N: seconds to wait for a busy GPU (100). --seed N: whatever a model makes, the same again.
Files: writes <out>.png, .mp4 or .flac and what belongs to it (-board.png, -set.json), nothing else.
Exit codes: 0 ok, 1 failed, 2 usage, 3 GPU still busy.
Sections: L134-151 graph · L152-529 pictures · L530-587 image verbs · L588-707 voice · L708-917 audio · L918-956 video · L957-1206 clips · L1207-1289 video
verbs · L1290-1339 more verbs · L1340-1716 command line"""
import argparse, contextlib, json, re, shutil, struct, subprocess, sys, tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import engine   # noqa: E402
from engine import EngineError   # noqa: E402
import place as places   # noqa: E402  (place is a verb here)
from lib import No, bench, patient   # noqa: E402

X264 = ["-c:v", "libx264", "-crf", "16", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k"]


class Graph(dict):
    """g.add("ImageCrop", image=x, width=5) returns the link to its first output; g.out(link, 1) the second."""
    def add(self, kind, **inputs):
        n = str(len(self) + 1)
        self[n] = {"class_type": kind, "inputs": inputs}
        return [n, 0]

    @staticmethod
    def out(link, k):
        return [link[0], k]


def ff(*a):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostdin", "-v", "error", "-y", *map(str, a)], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode:
        raise EngineError("ffmpeg: " + r.stderr.strip()[-600:])


def twice(ps):
    """A dict that loses nothing when a file carries the same tag twice: "x" and "x (2)"."""
    d = {}
    for k, v in ps:
        n, i = k, 1
        while n in d:
            n = f"{k} ({(i := i + 1)})"
        d[n] = v
    return d


def ask(f, *a):
    """What ffprobe says about a file, None when it cannot read it. On a full PC its answer now and then lacks a piece in the middle, with exit code 0: so it is asked again."""
    for _ in range(4):
        r = subprocess.run(["ffprobe", "-v", "error", *a, "-of", "json", str(f)], capture_output=True, text=True, encoding="utf-8", errors="replace")
        if r.returncode:
            return None
        with contextlib.suppress(ValueError):
            return json.loads(r.stdout, object_pairs_hook=twice)
    raise EngineError(f"ffprobe gave half an answer for {f}: is the PC very busy? Try again")


def probe(f):
    d = ask(f, "-show_streams", "-show_format")
    if d is None:
        raise EngineError(f"cannot read {f}")
    v = next((s for s in d["streams"] if s["codec_type"] == "video"), None)
    a = next((s for s in d["streams"] if s["codec_type"] == "audio"), None)
    if v and any(abs(int(x.get("rotation", 0) or 0)) % 180 == 90 for x in v.get("side_data_list") or []):   # a phone clip lies on its side in the file; FFmpeg turns it upright when it reads it
        v["width"], v["height"] = v["height"], v["width"]
        v["sample_aspect_ratio"] = ":".join(reversed(str(v.get("sample_aspect_ratio") or "1:1").split(":")))
    said = re.search(r"said=([\d.]+)", " ".join(map(str, (d["format"].get("tags") or {}).values())))   # written by "through"
    sec_ = float(d["format"].get("duration", 0) or 0)
    return {"file": str(f), "said": min(float(said[1]), sec_) if said else sec_, "video": v, "audio": a, "seconds": float(d["format"].get("duration", 0) or 0)}


EVEN = "crop=trunc(iw/2)*2:trunc(ih/2)*2:0:0"   # H.264 takes even sides only


def seen(p):
    """Seconds of picture: the sound may be longer."""
    v = p["video"] or {}
    if v and not v.get("duration") and p.get("file"):   # Matroska and WebM do not say it: the end of the last picture
        d = ask(p["file"], "-select_streams", str(v.get("index", "v:0")), "-show_entries", "packet=pts_time,duration_time") or {}
        ends = [float(x["pts_time"]) + float(x.get("duration_time") or 0) for x in d.get("packets", []) if x.get("pts_time")]
        v["duration"] = max(ends) - max(float(v.get("start_time") or 0), 0) if ends else 0
    return min(float(v.get("duration") or 1e9), p["seconds"])


def square(v):
    """Width and height as the eye sees them, both even: old TV files have pixels that are not square."""
    a, b = (int(x) for x in str(v.get("sample_aspect_ratio") or "1:1").split(":"))
    k = a / b if a > 0 and b > 0 else 1
    return round(v["width"] * k / 2) * 2 if k != 1 else v["width"] // 2 * 2, v["height"] // 2 * 2


def aspect_box(w, h, text, center=0.5):
    """The largest box of the shape inside w x h, even sizes: (w, h, x, y)."""
    a, b = (float(x) for x in text.split(":"))
    cw, ch = (w, int(w * b / a)) if w * b <= h * a else (int(h * a / b), h)
    cw, ch = cw - cw % 2, ch - ch % 2
    x = min(max(int(w * center - cw / 2), 0), w - cw)
    return cw, ch, x, (h - ch) // 2


# ---- graph: ComfyUI nodes; transparency goes through the same steps as the picture
def picture(files, step, o, tag):
    from PIL import Image
    g, links, clear = Graph(), [], []
    for f in files:
        with Image.open(f) as im:
            size, alpha = im.size, "A" in im.getbands() or "transparency" in im.info
        l = g.add("LoadImage", image=engine.put(f))
        links.append((l, size))
        clear.append(alpha)
    out = step(g, [x for x, _ in links], links[0][1])
    if clear[0] and len(files) == 1:
        m = step(g, [g.add("MaskToImage", mask=Graph.out(links[0][0], 1))], links[0][1])
        out = g.add("JoinImageWithAlpha", image=out, alpha=g.add("ImageToMask", image=m, channel="red"))
    g.add("SaveImage", images=out, filename_prefix="kit/i")
    return engine.run(g, out=o.out, tag=tag, size="x".join(map(str, links[0][1])))


# ---- pictures: MiniMax H3 Image and SAM 3.1
H3 = {"model": "minimax_h3_image_pruned_nvfp4", "steps": 6, "sampler": "euler", "scheduler": "simple"}   # fixed by the maker: a distilled model
FILL = "#00b140"   # the flat colour that stands for "nothing here yet"


def shape(w, h, mp):
    """The size nearest to w:h with about mp million pixels, both sides a multiple of 32."""
    if w % 32 == h % 32 == 0 and abs(w * h / (mp * 1e6) - 1) < 0.06:   # it has such a size already: rounding it again changed 1856 to 1888
        return w, h
    k = (mp * 1e6 / (w * h)) ** 0.5
    return max(32, round(w * k / 32) * 32), max(32, round(h * k / 32) * 32)


def h3_image(g, text, w, h, refs, seed):
    clip = g.add("CLIPLoader", clip_name="qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors", type="minimax")
    vae = g.add("VAELoader", vae_name="minimax_h3_image_vae_fp16.safetensors")
    c = g.add("MiniMaxH3ImageConditioning", clip=clip, vae=vae, prompt=text, width=w, height=h, **{f"images.image_{i}": r for i, r in enumerate(refs, 1)})
    s = g.add("KSampler", model=g.add("UNETLoader", unet_name="minimax_h3_image_pruned_nvfp4.safetensors", weight_dtype="default"), positive=c, negative=g.add("ConditioningZeroOut", conditioning=c),
              latent_image=Graph.out(c, 1), seed=seed, steps=H3["steps"], cfg=1.0, sampler_name=H3["sampler"], scheduler=H3["scheduler"], denoise=1.0)
    return g.add("VAEDecode", samples=s, vae=vae)


def soft(g, mask, w, h, grow, blur):
    """A mask picture as a mask, a little larger and with a soft edge."""
    m = g.add("GrowMask", mask=g.add("ImageToMask", image=mask, channel="red"), expand=grow)
    return g.add("ImageToMask", image=g.add("ImageBlur", image=g.add("MaskToImage", mask=m), blur_radius=blur, sigma=max(blur / 2, 0.1)), channel="red") if blur else m


def around(mask, w, h):
    """The part of the picture the model gets: the mask with room around it, at least 512 wide, never flatter than 1:3."""
    from PIL import Image
    with Image.open(mask) as m:
        if m.size != (w, h):
            raise EngineError(f"the mask is {m.size[0]}x{m.size[1]}, the picture {w}x{h}")
        b = m.convert("L").point(lambda p: 255 * (p > 127)).getbbox()
    if not b:
        raise EngineError("the mask is empty")
    bw, bh = b[2] - b[0], b[3] - b[1]
    need = max(bw, bh) * 0.5
    cw = min(w, int(max(bw + 2 * need, 512, (bh + 2 * need) / 3)))
    ch = min(h, int(max(bh + 2 * need, 512, (bw + 2 * need) / 3)))
    x = min(max((b[0] + b[2] - cw) // 2, 0), w - cw)
    y = min(max((b[1] + b[3] - ch) // 2, 0), h - ch)
    return x, y, cw, ch


def keep(src, new):
    """An edit paints the whole picture again and leaves spots in the parts nobody meant: where it made no clear change, the source's own pixels come back.
    Returns the share that changed, or None when the change is spread over the picture (new light, rain taken away): then the edit stays as it is,
    pasting would bring thin old lines back. The edit itself is kept as .raw.png."""
    import cv2
    import numpy as np
    from PIL import Image, ImageFilter
    a, b = Image.open(src).convert("RGB"), Image.open(new).convert("RGB")
    whole = a if a.width >= b.width else a.resize(b.size, Image.LANCZOS)   # an edit comes back at 2 MP: the larger source keeps its size, the changed spot is laid in
    a = a.resize(b.size, Image.LANCZOS)
    fine = [(g := np.asarray(x.convert("L"), np.float32)) - cv2.GaussianBlur(g, (0, 0), 20) for x in (a, b)]
    (dx, dy), sure = cv2.phaseCorrelate(*fine, cv2.createHanningWindow(b.size, cv2.CV_32F))
    if sure > 0.2 and 0.3 < max(abs(dx), abs(dy)) < 0.02 * max(b.size):   # the model moves the whole picture by a few pixels: back to its place
        print(f"the edit came back moved by {dx:.1f},{dy:.1f}: put back. Did you order a movement? Then the whole edit is in .raw.png")
        b = Image.fromarray(cv2.warpAffine(np.asarray(b), np.float32([[1, 0, -dx], [0, 1, -dy]]), b.size, flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE))
    A, B = (np.asarray(x, np.float32) for x in (a, b))
    k = max(b.size) / 1888
    soft_ = lambda x, r: cv2.GaussianBlur(x, (0, 0), max(r * k, 0.5))
    disc = lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * max(1, round(r * k)) + 1,) * 2)
    d = np.abs(soft_(A, 2) - soft_(B, 2)).max(2)
    if (d > 15).mean() > 0.5:
        return None
    thin = np.abs((soft_(A, 1) - soft_(A, 6)) - (soft_(B, 1) - soft_(B, 6))).max(2)   # fine lines only one of the two has

    def big(m, area):
        _, l, st, _ = cv2.connectedComponentsWithStats(m.astype(np.uint8), connectivity=8)
        ok = st[:, 4] >= area * k * k
        ok[0] = False
        return ok[l]
    m = (big(d > 55, 60) | big(thin > 22, 40)).astype(np.uint8)
    if not m.any():
        return 0.0   # nothing changed: the edit stays, the message says it
    m = cv2.erode(cv2.dilate(m, disc(30)), disc(18))   # one piece, with room for the soft edge
    h, w = m.shape
    _, l, st, _ = cv2.connectedComponentsWithStats(1 - m, connectivity=4)
    for n, (x, y, bw, bh, area) in enumerate(st):   # holes inside a changed thing: the old bud shone through the new flower
        if n and x > 0 and y > 0 and x + bw < w and y + bh < h and area < 0.03 * w * h:
            m[l == n] = 1
    if m.mean() > 0.35:
        return None
    patient(lambda: Path(new).replace(Path(new).with_suffix(".raw.png")))   # the page may just be reading it for its small picture
    m_ = Image.fromarray(m * 255).filter(ImageFilter.GaussianBlur(5 * k))
    Image.composite(b.resize(whole.size, Image.LANCZOS), whole, m_.resize(whole.size, Image.BILINEAR)).save(new)
    return float(m.mean())


def h3(o):
    from PIL import Image
    v, F, g = o.verb, o.files, Graph()
    if v == "edit" and (o.mp or 0) > 2.1:
        raise EngineError("edits above 2 MP come out speckled (seen twice): edit at 2, then image upscale")
    if v == "make" and not o.mp:
        import tune
        o.mp = tune.best("image.make").get("mp", 0)   # what gave the best results here, once 5 were judged
    o.mp = o.mp or (4.0 if v in ("make", "outpaint") else 2.0)   # edits at 4 MP came out speckled, 2 MP clean (arty, 27 Dec 2026)
    if v != "make" and not F:
        raise SystemExit("which file?")
    if not (o.what if v == "mask" else o.text):
        raise SystemExit("--what is missing" if v == "mask" else "--text is missing")
    load = lambda f: g.add("LoadImage", image=engine.put(f))
    w, h = Image.open(F[0]).size if F else (0, 0)
    fit = lambda im, a, b: g.add("ImageScale", image=im, width=a, height=b, upscale_method="lanczos", crop="disabled")
    if v == "mask":
        c = g.add("CheckpointLoaderSimple", ckpt_name="sam3.1_multiplex_fp16.safetensors")
        m = g.add("SAM3_Detect", model=c, image=load(F[0]), conditioning=g.add("CLIPTextEncode", clip=Graph.out(c, 1), text=sam3_words(o.what, o.count)), threshold=o.sure)
        out = g.add("MaskToImage", mask=g.add("GrowMask", mask=m, expand=o.grow) if o.grow else m)
        W, H = w, h
    elif v == "make":
        a, b = (float(x) for x in (o.aspect or "16:9").split(":"))
        W, H = shape(a, b, o.mp)
        out = h3_image(g, o.text, W, H, [load(f) for f in F], o.seed)
    elif v == "edit":
        W, H = shape(w, h, o.mp)
        out = h3_image(g, o.text, W, H, [load(f) for f in F], o.seed)
    elif v == "inpaint":
        if not o.mask:
            raise SystemExit("--mask is missing")
        x, y, cw, ch = around(o.mask, w, h)
        W, H = shape(cw, ch, o.mp)
        src, mask = load(F[0]), load(o.mask)
        full = src
        if o.fill:
            full = g.add("ImageCompositeMasked", destination=src, source=g.add("EmptyImage", width=w, height=h, color=int(FILL[1:], 16)), mask=soft(g, mask, w, h, 4, 0))
        part = g.add("ImageCrop", image=full, width=cw, height=ch, x=x, y=y)
        new = fit(h3_image(g, o.text, W, H, [part, *(load(f) for f in F[1:])], o.seed), cw, ch)
        edge = max(2, min(12, min(cw, ch) // 100))
        whole = g.add("ImageCompositeMasked", destination=src, source=new, x=x, y=y)
        out = g.add("ImageCompositeMasked", destination=src, source=whole, mask=soft(g, mask, w, h, 2 * edge if not o.fill else 4 + 2 * edge, edge))
    else:   # outpaint
        l, r, t, b = o.left, o.right, o.top, o.bottom
        if not any((l, r, t, b)) or min(l, r, t, b) < 0:
            raise SystemExit("--left, --right, --top or --bottom: how many pixels to add")
        TW, TH = w + l + r, h + t + b
        W, H = shape(TW, TH, o.mp)
        src = load(F[0])
        big = g.add("ImageCompositeMasked", destination=g.add("EmptyImage", width=TW, height=TH, color=int(FILL[1:], 16)), source=src, x=l, y=t)
        text = f"In <Picture 1> replace the flat green area with a natural continuation of the scene: {o.text}. The picture that is already there stays the same. Same light, perspective, focus and grain, no visible border."
        new = fit(h3_image(g, text, W, H, [big], o.seed), TW, TH)
        e = max(4, min(w, h) // 60)   # the soft edge lies inside the source, only on sides that grow
        keep = g.add("FeatherMask", mask=g.add("SolidMask", value=1.0, width=w, height=h), left=e * bool(l), right=e * bool(r), top=e * bool(t), bottom=e * bool(b))
        out = g.add("ImageCompositeMasked", destination=new, source=src, x=l, y=t, mask=keep)
    g.add("SaveImage", images=out, filename_prefix="kit/i")
    r = engine.run(g, out=o.out, tag=f"image.{v}", size=f"{W}x{H}", seed=o.seed, prompt=o.what if v == "mask" else o.text, settings={} if v == "mask" else dict(H3, mp=o.mp))
    if v == "mask":
        with Image.open(r["files"][0]) as m:
            n = m.convert("L").point(lambda p: 255 * (p > 127)).histogram()[255] / (w * h)
        if not n:
            raise EngineError(f"nothing found for '{o.what}': use a simpler noun, or give the place: --size WxH --at x,y")
        print(f"mask covers {n:.1%} of the picture")
    return r


def seed_up(g, images, by, seed, chunk):
    """SeedVR2: one step. Long clips go through in chunks that fit the GPU."""
    vae = g.add("VAELoader", vae_name="seedvr2_ema_vae_fp16.safetensors")
    m = g.add("UNETLoader", unet_name="seedvr2_3b_nvfp4.safetensors", weight_dtype="default")
    big = g.add("ImageScaleBy", image=images, upscale_method="lanczos", scale_by=by)
    tile = dict(tile_size=512, overlap=128, temporal_size=64, temporal_overlap=8)
    lat = g.add("VAEEncodeTiled", pixels=g.add("SeedVR2Preprocess", resized_images=big), vae=vae, **tile)
    if chunk:
        lat = g.add("SeedVR2TemporalChunk", latent=lat, temporal_overlap=2, chunking_mode="auto")
    c = g.add("SeedVR2Conditioning", model=m, vae_conditioning=lat)
    s = g.add("KSampler", model=m, positive=c, negative=Graph.out(c, 1), latent_image=lat, seed=seed, steps=1, cfg=1.0, sampler_name="euler", scheduler="simple", denoise=1.0)
    if chunk:
        s = g.add("SeedVR2TemporalMerge", latents=s, temporal_overlap=Graph.out(lat, 1))
    return g.add("SeedVR2PostProcessing", images=g.add("VAEDecodeTiled", samples=s, vae=vae, **tile), original_resized_images=big, color_correction_method="lab")


def upscale(o):
    f, g, by = o.files[0], Graph(), o.by if o.by > 1 else 2.0
    v = probe(f)["video"]
    if o.kind == "image":
        g.add("SaveImage", images=seed_up(g, g.add("LoadImage", image=engine.put(f)), by, o.seed, False), filename_prefix="kit/i")
    else:
        if probe(f)["seconds"] > 15.5:
            raise EngineError("upscale takes of at most 15 s, then cut")
        c = g.add("GetVideoComponents", video=g.add("LoadVideo", file=engine.put(f)))
        out = seed_up(g, c, by, o.seed, True)
        sound = {"audio": Graph.out(c, 1)} if probe(f)["audio"] else {}
        g.add("SaveVideo", video=g.add("CreateVideo", images=out, fps=Graph.out(c, 2), **sound), filename_prefix="kit/v", **{"format": "auto", "format.codec": "auto"})
    n = f"x{v.get('nb_frames', '?')}" if o.kind == "video" else ""
    return engine.run(g, out=o.out, tag=f"{o.kind}.upscale", size=f"{v['width']}x{v['height']}{n}x{by:g}", seed=o.seed, settings={"model": "seedvr2_3b_nvfp4"})


def calm(o):
    """Our own node KitCalm: still parts averaged over neighbouring frames."""
    f, g = o.files[0], Graph()
    p = probe(f)
    if not p["video"] or p["seconds"] > 15.5:
        raise EngineError("calm takes a clip of at most 15 s: single takes, before the cut")
    if not (1 <= o.reach <= 12 and 0.002 <= o.limit <= 0.3):
        raise EngineError("--reach 1 to 12 frames, --limit 0.002 to 0.3")
    c = g.add("GetVideoComponents", video=g.add("LoadVideo", file=engine.put(f)))
    sound = {"audio": Graph.out(c, 1)} if p["audio"] else {}
    out = g.add("KitCalm", images=c, reach=o.reach, limit=o.limit)
    g.add("SaveVideo", video=g.add("CreateVideo", images=out, fps=Graph.out(c, 2), **sound), filename_prefix="kit/v", **{"format": "auto", "format.codec": "auto"})
    v = p["video"]
    return engine.run(g, out=o.out, tag="video.calm", size=f"{v['width']}x{v['height']}x{v.get('nb_frames', '?')}", settings={"reach": o.reach, "limit": o.limit})


def short_intro(abc, bars=3):
    """A score whose opening is long keeps only its last bars, so that the words fit into the asked seconds. (score, bars before, bars now)"""
    ls = abc.splitlines()
    a = next((i for i, l in enumerate(ls) if l.strip().lower() == "% intro"), None)
    b = next((i for i in range((a if a is not None else len(ls)) + 1, len(ls)) if ls[i].startswith("% ")), None)
    if a is None or b is None:
        return abc, 0, 0
    parts, fields, first = [], {}, None   # one part = the same bars for each voice: {voice: its bars}
    for l in ls[a + 1:b]:
        if l.startswith("V:"):
            v = l.split()[1] if len(l.split()) > 1 else l
            first = first or v
            if v == first or not parts:
                parts.append({})
            parts[-1][v] = []
        elif re.match(r"[A-Za-z]:", l):   # a new key, tempo or measure counts on for the verse
            fields[l[0]] = l
        elif l.strip() and not l.startswith("%"):
            if not parts:
                return abc, 0, 0
            for x in (x.strip() for x in l.split("|") if x.strip()):
                m = re.fullmatch(r"Z(\d*)", x)
                parts[-1][v] += ["Z"] * int(m[1] or 1) if m else [x]
    long = [max(map(len, p.values()), default=0) for p in parts]
    n = sum(long)
    if n <= bars + 1 or any(len(x) not in (0, k) for p, k in zip(parts, long) for x in p.values()):   # voices that do not run together: hands off
        return abc, n, n
    keep, left = [], max(bars, 0)
    for p, k in reversed(list(zip(parts, long))):
        if left > 0:
            keep = [y for v, x in p.items() for y in (f"V: {v}", "|".join(x[-left:]) + "|") if x] + keep
            left -= min(k, left)
    return "\n".join([*ls[:a], *fields.values(), *(["% intro", *keep] if keep else []), *ls[b:]]) + "\n", n, max(bars, 0)


def song(o):
    if o.verb not in ("make", "score") or not o.style or not o.text:
        raise SystemExit("song make|score --style ... --text ...")
    words = o.text
    g = Graph()
    m = g.add("CheckpointLoaderSimple", ckpt_name="yue2_3b_int8_convrot.safetensors")
    clip = Graph.out(m, 1)
    cut = None
    sung = re.sub(r"\[[^\]]*\]", "", words).strip()
    if o.verb == "make" and o.abc and o.intro is not None:
        cut = short_intro(Path(o.abc).read_text("utf-8"), o.intro)[0]
    elif o.verb == "make" and not o.abc and sung:   # the model likes openings of 10 bars: 26 to 31 of 40 seconds without a word
        s = Graph()
        s.add("PreviewAny", source=s.add("YuE2GenerateABC", clip=Graph.out(s.add("CheckpointLoaderSimple", ckpt_name="yue2_3b_int8_convrot.safetensors"), 1), style=o.style, lyrics=words, seed=o.seed, mode="full"))
        t = engine.run(s, out=o.out, tag="song.score", size=f"{o.seconds or 90:g}s", seed=o.seed, prompt=f"{o.style}\n{words}")["texts"]
        if t:
            cut, was, now = short_intro(t[0], 3 if o.intro is None else o.intro)
            if was != now:
                print(f"the opening had {was} bars, now {now} (--intro 99 leaves it)")
    abc = cut or (Path(o.abc).read_text("utf-8") if o.abc else None) or g.add("YuE2GenerateABC", clip=clip, style=o.style, lyrics=words, seed=o.seed, mode="full")
    if not o.abc and not cut:
        g.add("PreviewAny", source=abc)
    if o.verb == "make":
        c = g.add("YuE2GenerateMusic", clip=clip, style=o.style, lyrics=words, abc=abc, seed=o.seed, mode="full", max_duration=o.seconds or 90.0)
        s = g.add("KSampler", model=m, positive=c, negative=g.add("ConditioningZeroOut", conditioning=c), latent_image=g.add("EmptyYuE2LatentAudio", seconds=Graph.out(c, 1), batch_size=1),
                  seed=o.seed, steps=32, cfg=1.0, sampler_name="dpm_2", scheduler="sgm_uniform", denoise=1.0)
        g.add("SaveAudio", audio=g.add("VAEDecodeAudio", samples=s, vae=Graph.out(m, 2)), filename_prefix="kit/m")
    r = engine.run(g, out=o.out, tag=f"song.{o.verb}", size=f"{o.seconds or 90:g}s", seed=o.seed, prompt=f"{o.style}\n{words}", settings={"model": "yue2_3b_int8"})
    if not o.abc and (cut or r["texts"]):
        f = Path(f"{o.out}.abc")
        f.write_text(cut or r["texts"][0], "utf-8")
        r["files"] = [*r["files"], f]
    for f in r["files"]:
        if f.suffix == ".flac":
            peak_down(f)
    return r


def match(o):
    """Mean and spread of brightness, mean of the two colour axes; texture and light stay."""
    import numpy as np
    from PIL import Image, ImageFilter
    if not (o.to and o.mask and o.ref_mask):
        raise SystemExit("--to, --mask and --ref-mask are needed")
    K = np.array([[0.299, 0.587, 0.114], [-0.168736, -0.331264, 0.5], [0.5, -0.418688, -0.081312]])
    src, m = Image.open(o.files[0]).convert("RGB"), Image.open(o.mask).convert("L")
    a, b = (np.asarray(x).astype("float64") @ K.T for x in (src, Image.open(o.to).convert("RGB")))
    on, n = np.asarray(m) > 127, np.asarray(Image.open(o.ref_mask).convert("L")) > 127
    if a.shape[:2] != on.shape or b.shape[:2] != n.shape or not on.any() or not n.any():
        raise EngineError("a mask is empty or has another size than its picture")
    ma, mb, k = a[on].mean(0), b[n].mean(0), np.clip(b[n].std(0) / (a[on].std(0) + 1e-3), 0.7, 1.3)
    c = ((a - ma) * k + mb) @ np.linalg.inv(K).T
    out = Path(f"{o.out}.png")
    Image.composite(Image.fromarray(np.clip(np.round(c), 0, 255).astype("uint8")), src, m.filter(ImageFilter.GaussianBlur(3))).save(out)
    rgb = lambda x: (x @ np.linalg.inv(K).T).round().astype(int).tolist()
    print(f"colour of the part: {rgb(ma)} -> {rgb(mb)}")
    return {"files": [out]}


def sam3_words(what, count):
    """One name with ":1" goes to the model as the word "person:1" (ComfyUI, sam3_clip.py), and it often finds nothing: 1 is what it takes without a number."""
    names = [x.strip() for x in what.split(",") if x.strip()]
    return names[0] if len(names) == 1 and count == 1 else ", ".join(f"{x}:{count}" for x in names)


FACES = {"joy": "a warm open smile, cheeks raised, small folds at the outer corners of the eyes", "anger": "brows pulled down and together, eyes narrow and hard, jaw tight, lips pressed", "sadness": "inner ends of the brows raised, eyes wet and lowered, corners of the mouth down",
         "fear": "eyes wide with white above the iris, brows raised and drawn together, lips parted and pulled back a little", "surprise": "brows high, eyes round, mouth open in a small oval", "calm": "face at rest, eyes looking straight ahead, mouth closed and relaxed"}
TURNS = {"threequarter": "turned halfway to the left, both eyes seen", "side": "in exact side view, facing left, one eye seen", "back": "seen from behind, the back of the head and the clothes"}


def series_of(o):
    """One master picture, one change each: a face sheet or a turn. Never made from the last result, so nothing drifts."""
    if len(o.files) != 1:
        raise SystemExit("image set needs one master picture")
    kinds = {"faces": FACES, "turns": TURNS}
    want = [x.strip() for x in (o.what or "faces").split(",") if x.strip()]
    todo = {k: v for x in want for k, v in (kinds[x] if x in kinds else {x: FACES.get(x) or TURNS.get(x)}).items()}
    if bad := [k for k, v in todo.items() if not v]:
        raise SystemExit(f"--what faces, turns, or some of {', '.join([*FACES, *TURNS])}: not {bad[0]}")
    import copy, hashlib
    made, done = Path(f"{o.out}-set.json"), []
    if Path(o.files[0]).resolve() in [Path(f"{o.out}-{k}.png").resolve() for k in (*todo, "board")]:
        raise EngineError("--out would overwrite the master picture")
    from_ = json.loads(made.read_text("utf-8")) if made.is_file() else {}
    way, new = {}, []
    for k, v in todo.items():
        n = copy.copy(o)
        n.verb, n.out = "edit", f"{o.out}-{k}"
        n.text = (f"Change only the expression of the person in <Picture 1>: {v}. " if k in FACES else f"Show the person of <Picture 1> {v}. ") + "The same person: same age, face shape, nose, hair, skin and clothes. Same drawing or photo style, same light, same framing, same plain background." + (f" {o.text}" if o.text else "")
        way[k] = hashlib.sha256(Path(o.files[0]).read_bytes() + repr((n.text, o.seed, o.mp, o.hold)).encode()).hexdigest()[:16]
        new.append((k, n))
    if bad := [k for k, n in new if Path(f"{n.out}.png").is_file() and from_.get(k) != way[k]]:   # before anything is drawn: an old face must not pass as the new one
        raise EngineError(f"{o.out}-{bad[0]}.png is there and was made from another master, text or seed: give another --out")
    for k, n in new:
        if Path(f"{n.out}.png").is_file():   # a stopped run goes on
            print(f"{k}: there already, from the same master, text and seed")
            done.append((k, Path(f"{n.out}.png")))
            continue
        done.append((k, Path(image(n)["files"][0])))
        from_[k] = way[k]
        made.write_text(json.dumps(from_), "utf-8")
    from PIL import Image, ImageDraw, ImageFont
    pics = [("master", Path(o.files[0])), *done]
    w, cols = 380, min(4, len(pics))
    ims = [(k, (lambda i: i.resize((w, round(i.height * w / i.width))))(Image.open(f).convert("RGB"))) for k, f in pics]
    hh = max(i.height for _, i in ims) + 34
    b = Image.new("RGB", (w * cols, hh * -(-len(ims) // cols)), "white")
    for n, (k, i) in enumerate(ims):
        b.paste(i, (n % cols * w, n // cols * hh + 34))
        ImageDraw.Draw(b).text((n % cols * w + 8, n // cols * hh + 4), k, fill="black", font=ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 22))
    f = Path(f"{o.out}-board.png")
    b.save(f)
    print("into the asset: lib.py put <id> " + " ".join(f"{'face_' if k in FACES else ''}{k}={p}" for k, p in done))
    return {"files": [f]}


def place(o):
    """A mask by position: a drawn mouth is one thin line, and SAM3 does not see it."""
    from PIL import Image, ImageDraw
    if not (o.files and re.fullmatch(r"\d+x\d+", o.size or "") and re.fullmatch(r"\d+,\d+", o.at or "")):
        raise SystemExit("a mask by place needs the picture, --size WxH and --at x,y (top left corner)")
    if o.what:
        raise SystemExit("--what or --size with --at, not both")
    (w, h), (x, y) = (int(n) for n in o.size.split("x")), (int(n) for n in o.at.split(","))
    with Image.open(o.files[0]) as im:
        W, H = im.size
    x, y, w, h = x - o.grow, y - o.grow, w + 2 * o.grow, h + 2 * o.grow
    if w < 1 or h < 1 or x >= W or y >= H or x + w <= 0 or y + h <= 0:
        raise EngineError(f"the place lies outside the picture ({W}x{H}) or is empty")
    m = Image.new("L", (W, H), 0)
    ImageDraw.Draw(m).rounded_rectangle((x, y, x + w - 1, y + h - 1), radius=min(w, h) // 3, fill=255)
    out = Path(f"{o.out}.png")
    m.convert("RGB").save(out)
    print(f"mask covers {m.histogram()[255] / (W * H):.1%} of the picture")
    return {"files": [out]}


# ---- image verbs: every operation on a picture
def image(o):
    v, F = o.verb, o.files
    if v == "mask" and (o.size or o.at):
        return place(o)
    if v == "match":
        return match(o)
    if v == "set":
        return series_of(o)
    if v == "upscale":
        return upscale(o)
    if v in ("make", "edit", "mask", "inpaint", "outpaint"):
        r = h3(o)
        if v == "edit" and o.hold:
            s = keep(F[0], r["files"][0])
            print("changed in many places: the edit stays whole at the model's own size, look for spots" if s is None else "NOTHING CHANGED: say it in other words" if not s else f"{s:.0%} changed, the rest is the source's own pixels")
        return r
    need = 2 if v == "stitch" else 1
    if len(F) != need:
        raise SystemExit(f"image {v} needs {need} file(s)")

    def step(g, im, size):
        w, h = size
        if v == "crop":
            if o.aspect:
                cw, ch, x, y = aspect_box(w, h, o.aspect, o.center)
            else:
                cw, ch = (int(n) for n in o.size.split("x"))
                x, y = (int(n) for n in o.at.split(",")) if o.at else ((w - cw) // 2, (h - ch) // 2)
            if x < 0 or y < 0 or x + cw > w or y + ch > h:
                raise EngineError(f"the box {cw}x{ch} at {x},{y} is outside the {w}x{h} picture")
            return g.add("ImageCrop", image=im[0], width=cw, height=ch, x=x, y=y)
        if v == "resize":
            nw = o.width or round(w * o.height / h)
            nh = o.height or round(h * o.width / w)
            return g.add("ImageScale", image=im[0], width=nw, height=nh, upscale_method="lanczos", crop="disabled")
        if v == "rotate":
            return g.add("ImageRotate", image=im[0], rotation=f"{int(o.by)} degrees")
        if v == "flip":
            return g.add("ImageFlip", image=im[0], flip_method="y-axis: horizontally" if o.way != "v" else "x-axis: vertically")
        if v == "pad":
            if min(o.left, o.right, o.top, o.bottom) < 0 or not re.fullmatch(r"#[0-9a-fA-F]{6}", o.color or "#000000"):
                raise EngineError("pad: numbers from 0, and --color like #000000")
            return g.add("ImageCompositeMasked", destination=g.add("EmptyImage", width=w + o.left + o.right, height=h + o.top + o.bottom, color=int((o.color or "#000000")[1:], 16)), source=im[0], x=o.left, y=o.top)
        if v == "stitch":
            return g.add("ImageStitch", image1=im[0], image2=im[1], direction=o.way or "right")
        if v == "adjust":
            if not (0 <= o.brightness <= 2 and 0 <= o.contrast <= 2):
                raise EngineError("--brightness and --contrast are factors from 0 to 2, 1 changes nothing; more ways: image grade")
            return g.add("AdjustContrast", images=g.add("AdjustBrightness", images=im[0], factor=o.brightness), factor=o.contrast)
        if v == "blur":
            return g.add("ImageBlur", image=im[0], blur_radius=int(o.radius), sigma=max(o.radius / 3, 0.1))
        if v == "cutout":
            return g.add("RMBG", image=im[0], model="RMBG-2.0", refine_foreground=True, background="Color" if o.color else "Alpha", background_color=o.color or "#222222")
        raise SystemExit(f"image has no verb {v}")
    return picture(F, step, o, f"image.{v}")


# ---- voice: speech and sound effects
FEEL = ("laughter", "sigh", "confirmation-en", "question-en", "question-ah", "question-oh", "question-ei", "question-yi", "surprise-ah", "surprise-oh", "surprise-wa", "surprise-yo", "dissatisfaction-hnn")   # what OmniVoice does; any other word in brackets it reads aloud


def unsaid(t):
    """The words without the marks for a sigh or a laugh: what stands in a caption."""
    def gap(m):   # Japanese and Chinese have no spaces
        return "\1" if m[0] == m[0].strip() and re.search("[\u3000-\u30ff\u3400-\u9fff\uff00-\uffef]\u2026*$", t[:m.start()]) else "\0"
    bare = re.sub(r"\s*(?:\[(?:" + "|".join(FEEL) + r")\]\s*)+", gap, t)
    return re.sub(r"\s+", " ", re.sub("[\0\1](?=[,.;:!?)\u0964\u2026\u3001\u3002\uff01\uff09\uff0c\uff1f])", "", bare).replace("\0", " ").replace("\1", "")).strip()   # "Wait [sigh], no" is "Wait, no"


def strange(t):
    """Marks in brackets that the voice does not know. [B EY1 S] is a way to say a word, and right."""
    return [m for m in re.findall(r"\[([^\]]*)\]", t) if m not in FEEL and not (re.fullmatch(r"[A-Z]+[0-2]?( [A-Z]+[0-2]?)*", m) and re.search(r"[0-2]", m))]


VOICE = {"male", "female", "child", "teenager", "young adult", "middle-aged", "elderly", "very low pitch", "low pitch", "moderate pitch", "high pitch", "very high pitch", "whisper"}


def voice(o):
    o.seed = o.seed or __import__("random").randrange(1, 2 ** 31)   # 0 means a new one each time to this node, and nobody could repeat the take: now it stands in the job log
    if o.voice and (bad := [w for w in (x.strip().lower() for x in re.split("[,\uff0c]", o.voice or "")) if w and w.isascii() and w not in VOICE and not w.endswith(" accent")]):
        raise EngineError(f"the voice model does not know '{bad[0]}': it takes {', '.join(sorted(VOICE))} and '... accent'")
    if bad := strange(o.text or ""):
        raise EngineError(f"the voice reads [{bad[0]}] aloud: it knows [" + "], [".join(FEEL) + "]")
    g = Graph()
    same = dict(model="OmniVoice", text=o.text, seed=o.seed, speed=o.speed, duration=o.seconds or 0.0)
    if o.verb == "clone":
        a = probe(o.ref)["seconds"]
        if not 2.5 <= a <= 20:
            raise EngineError(f"the voice sample is {a:.1f} s: use 3 to 10 s of one clear voice")
        words = o.ref_text or hear(o.ref)["text"]
        out = g.add("OmniVoiceVoiceCloneTTS", ref_audio=g.add("LoadAudio", audio=engine.put(o.ref)), ref_text=words, **({"instruct": o.voice} if o.voice else {}), **same)
    elif o.verb == "design":
        out = g.add("OmniVoiceVoiceDesignTTS", voice_instruct=o.voice, **same)
    else:
        raise SystemExit(f"voice has no verb {o.verb}")
    g.add("SaveAudio", audio=out, filename_prefix="kit/v")
    try:
        r = engine.run(g, out=o.out, tag=f"voice.{o.verb}", size=f"{len(o.text.split())}w", seed=o.seed, prompt=o.text)
    except EngineError as e:
        if "SaveAudio" in str(e) and "Errno 12" in str(e):   # its own clean-up cuts all under -50 dB: nothing was left to save
            raise EngineError("the voice model gave back silence. No memory fault and no matter of the seed: most likely --ref-text is not what the sample says, word for word") from e
        raise
    if t := hurried(r["files"][0], o.text, o.speed or 1.0):
        r["say"] = [*r.get("say", []), t]
    return r


PACE = 3.4, 4.5   # words a second in 107 voices of ours, pauses left out: the middle, and what 9 of 10 stay under (29 Dec 2026)


def hurried(f, text, speed=1.0):
    """A sentence when the words cannot all have been spoken well in this time, else "". A voice made too short leaves words out or rushes.
    Languages without blanks between words are not checked. A fault in here never costs the finished voice."""
    try:
        return pace(f, text, speed)
    except Exception as e:
        import learn
        learn.signal("failure", f"pace of a voice not measured: {type(e).__name__}: {e}"[:200], "media.py voice")
        return ""


def pace(f, text, speed):
    n = sum(any(c.isalnum() for c in w) for w in re.sub(r"\[[^\]]*\]", "", text).split())
    p = subprocess.run(["ffmpeg", "-hide_banner", "-nostdin", "-i", str(f), "-vn", "-af", "silencedetect=noise=-45dB:d=0.25", "-f", "null", "-"], capture_output=True, text=True, errors="replace").stderr
    s = max(probe(f)["seconds"] - sum(map(float, re.findall(r"silence_duration: ([\d.]+)", p))), 0.1)
    if n < 8 or n / s <= PACE[1] * max(speed, 1.0):   # a few words may be quick
        return ""
    return f"LOOK: {n} words in {s:.1f} s of speech, {n / s:.1f} a second: words are missing or rushed. Make it again with --seconds {n / PACE[0] / max(speed, 1.0) + 0.5:.0f}, or in two parts"


def sfx(o):
    g, sec = Graph(), o.seconds or 8.0
    m = g.add("CheckpointLoaderSimple", ckpt_name="stable_audio_3_small_sfx.safetensors")
    c = g.add("CLIPLoader", clip_name="t5gemma_b_b_ul2.safetensors", type="stable_audio")
    s = g.add("KSampler", model=m, positive=g.add("CLIPTextEncode", clip=c, text=o.text), negative=g.add("CLIPTextEncode", clip=c, text=""),
              latent_image=g.add("EmptyLatentAudio", seconds=sec + SFX_TAIL, batch_size=1), seed=o.seed, steps=8, cfg=1.0, sampler_name="lcm", scheduler="simple", denoise=1.0)
    a = g.add("VAEDecodeAudio", samples=s, vae=Graph.out(m, 2))
    g.add("SaveAudio", audio=a, filename_prefix="kit/s")
    r = engine.run(g, out=o.out, tag="sfx.make", size=f"{sec:g}s", seed=o.seed, prompt=o.text)
    f = r["files"][0]
    t = f.with_name(f.stem + ".tmp" + f.suffix)
    ff("-i", f, "-af", f"atrim=0:{sec},afade=t=out:st={sec - min(0.3, sec / 4)}:d={min(0.3, sec / 4)}", t)
    patient(lambda: t.replace(f))
    peak_down(f)
    return r


SFX_TAIL = 3.0   # the model fades to silence about 2 s before the end: make it longer, cut it


def peak_down(f, top=-1.0):
    """A raw result can touch full scale: lower the whole file, never squash it."""
    p = levels(f)["peak"]
    if p > top:
        t = f.with_name(f.stem + ".tmp" + f.suffix)
        ff("-i", f, "-af", f"volume={top - p:.2f}dB", t)
        patient(lambda: t.replace(f))


SCRIPTS = (("\u0900", "\u097f", "hi"), ("\u0980", "\u09ff", "bn"), ("\u0a00", "\u0a7f", "pa"), ("\u0a80", "\u0aff", "gu"), ("\u0b80", "\u0bff", "ta"), ("\u0c00", "\u0c7f", "te"),
           ("\u0c80", "\u0cff", "kn"), ("\u0d00", "\u0d7f", "ml"), ("\u3040", "\u30ff", "ja"), ("\uac00", "\ud7af", "ko"))


def language(text):
    """The language the letters show, or None. Whisper alone writes spoken Hindi in Urdu letters now and then."""
    return next((l for a, b, l in SCRIPTS if any(a <= c <= b for c in text or "" if c not in "\u0964\u0965")), None)   # the sentence marks of Hindi stand in Bengali, Odia and more


def hear(f, language=None, pieces=False):
    """Words with times, from the large Whisper model (its own process, the GPU lock is taken there)."""
    r = subprocess.run([str(engine.PY), "-X", "utf8", str(Path(__file__).with_name("hear.py")), str(f), *(["--language", language] if language else []), *(["--pieces"] if pieces else [])],
                       capture_output=True, text=True, encoding="utf-8")
    if r.returncode:
        raise (engine.Busy if r.returncode == 3 else EngineError)(r.stderr.strip()[-500:])
    return json.loads(r.stdout.splitlines()[-1])


# ---- audio: ffmpeg (keeps quality, any length)
def levels(f):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostdin", "-i", str(f), "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True, encoding="utf-8", errors="replace").stderr
    s = r[r.rfind("Summary:"):]
    n = lambda k: float(m[1]) if (m := re.search(k + r":\s+(-?[\d.]+|-inf)", s)) and m[1] != "-inf" else -99.0
    if "Summary:" not in r:
        raise EngineError(f"no sound in {f}")
    return {"lufs": n("I"), "peak": n("Peak"), "range": n("LRA")}


def tempo(x):
    """atempo takes 0.5 to 2 at a time."""
    out = []
    while x > 2:
        out.append("atempo=2"); x /= 2
    while x < 0.5:
        out.append("atempo=0.5"); x /= 0.5
    return ",".join(out + [f"atempo={x:.6f}"])


# a sound as it is heard through or in something: (before, seconds of echo or 0, how much of it, after)
HEARD = {"phone": ("highpass=f=320:p=2,highpass=f=320:p=2,lowpass=f=3300:p=2,lowpass=f=3300:p=2,acompressor=threshold=0.05:ratio=6:attack=3:release=60:makeup=3,volume=6dB,asoftclip=type=tanh", 0, 0, "lowpass=f=3600"),
         "radio": ("highpass=f=220:p=2,lowpass=f=4800:p=2,acompressor=threshold=0.06:ratio=5:attack=4:release=80:makeup=2.5,volume=4dB,asoftclip=type=atan", 0.12, 0.10, "highpass=f=200"),
         "room": ("anull", 0.45, 0.22, "anull"), "hall": ("anull", 2.2, 0.40, "anull"), "cave": ("lowpass=f=6000", 3.5, 0.8, "anull"),
         "wall": ("lowpass=f=420:p=2,lowpass=f=700:p=2", 0.4, 0.25, "highpass=f=70"), "far": ("highpass=f=180,lowpass=f=2600:p=1", 0.9, 0.6, "anull")}


def dense(f, sec):
    """Loudness of the first seconds, over and over: a short word is less than the meter needs."""
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostdin", "-i", str(f), "-vn", "-af", f"aresample=48000,atrim=0:{sec:.4f},aloop=loop={int(3 / max(sec, 0.02)) + 1}:size={max(round(sec * 48000), 1)},ebur128", "-f", "null", "-"], capture_output=True, text=True, encoding="utf-8", errors="replace").stderr
    m = re.search(r"I:\s+(-?[\d.]+) LUFS", r[r.rfind("Summary:"):])
    return float(m[1]) if m else -70.0


def through(src, out, what):
    """The echo is the sound folded with noise that dies away, as in a real room, not a row of repeats. As loud as before; the file remembers where the words end and only the echo goes on."""
    if what not in HEARD:
        raise SystemExit("--what " + ", ".join(HEARD))
    import tempfile
    pre, tail, wet, post = HEARD[what]
    said = probe(src)["said"]
    was = dense(src, said)
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
        raw = Path(d) / "raw.wav"
        if tail:
            k = 6.9 / tail   # 60 dB lower after this time
            noise = "|".join(f"(random({n})*2-1)*exp(-{k:.3f}*t)*min(t/0.004,1)" for n in (0, 1))
            ff("-i", src, "-filter_complex", f"[0:a]aresample=48000,aformat=channel_layouts=stereo,{pre},apad=pad_dur={tail},asplit[a][b];aevalsrc=exprs='{noise}':s=48000:d={tail},highpass=f=150,lowpass=f=7000[i];"
               f"[b][i]afir=irnorm=2:irgain=1[w];[a]volume={1 - wet / 2}[x];[w]volume={wet}[y];[x][y]amix=inputs=2:duration=first:normalize=0,{post}[z]", "-map", "[z]", "-c:a", "pcm_f32le", raw)
        else:
            ff("-i", src, "-af", f"aresample=48000,{pre},{post}", "-c:a", "pcm_f32le", raw)
        now = dense(raw, said)
        gain = was - now if min(was, now) > -69 else 0.0
        ff("-i", raw, "-af", f"volume={gain:.2f}dB,aresample=192000,alimiter=limit=0.84:level=false:latency=true,aresample=48000", "-metadata", f"comment=said={said:.3f}", *(["-b:a", "320k"] if Path(out).suffix.lower() == ".mp3" else []), out)


def both(p):
    """Any sound on two channels at its own level: FFmpeg's own way makes one channel 3 dB softer. p: from probe."""
    return "aresample=48000," + ("pan=stereo|c0=c0|c1=c0" if int(p["audio"]["channels"]) == 1 else "aformat=channel_layouts=stereo")


def audio(o):
    v, F, sfxs = o.verb, o.files, Path(o.files[0]).suffix.lower()
    bare = ["-map_metadata", "-1"]   # the note where the words end is wrong after a cut
    full = ["-b:a", "320k"]   # mp3: FFmpeg's own choice is 128
    out = Path(f"{o.out}{'.' + o.to if v == 'convert' else sfxs if sfxs in ('.wav', '.flac', '.mp3') else '.flac'}")
    full = full if out.suffix.lower() == ".mp3" else []
    bare += full
    if v == "stems":
        return stems(o)
    if v == "trim":
        ff("-i", F[0], "-af", f"atrim={o.start}:{o.end or 1e6},asetpts=N/SR/TB,afade=t=in:d=0.005", *bare, out)
    elif v == "join":
        ff(*sum((["-i", f] for f in F), []), "-filter_complex", "".join(f"[{i}:a]{both(probe(f))}[a{i}];" for i, f in enumerate(F)) +
           "".join(f"[a{i}]" for i in range(len(F))) + f"concat=n={len(F)}:v=0:a=1", *bare, out)
    elif v == "mix":
        db = [float(x) for x in o.gains.split(",")] if o.gains else [0.0] * len(F)
        if len(db) != len(F):
            raise SystemExit("--gains needs one number per file")
        ff(*sum((["-i", f] for f in F), []), "-filter_complex", "".join(f"[{i}:a]{both(probe(F[i]))},volume={d}dB[a{i}];" for i, d in enumerate(db)) +
           "".join(f"[a{i}]" for i in range(len(F))) + f"amix=inputs={len(F)}:duration=longest:normalize=0,alimiter=limit=0.89:level=false:latency=true", *bare, out)
    elif v == "pitch":
        if not -24 <= o.by <= 24:
            raise SystemExit("--by -24 to 24 half tones")
        ff("-i", F[0], "-af", f"rubberband=pitch={2 ** (o.by / 12):.6f}:pitchq=quality:formant=preserved,apad,atrim=0:{probe(F[0])['seconds']:.4f}", *full, out)
    elif v == "tight":
        keep = talking(F[0], o.pause)
        ff("-i", F[0], "-filter_complex", "".join(f"[0:a]atrim={a:.4f}:{b:.4f},asetpts=PTS-STARTPTS,afade=t=in:d=0.008,afade=t=out:st={max(b - a - 0.008, 0):.4f}:d=0.008[a{i}];" for i, (a, b) in enumerate(keep)) + "".join(f"[a{i}]" for i in range(len(keep))) + f"concat=n={len(keep)}:v=0:a=1", *bare, out)
        print(f"{probe(F[0])['seconds']:.1f} s -> {sum(b - a for a, b in keep):.1f} s, {len(keep) - 1} pauses inside shortened, the ends too")
    elif v == "through":
        through(F[0], out, o.what)
    elif v == "loudness":
        loud(F[0], out, o.lufs)
    elif v == "fade":
        n = probe(F[0])["seconds"]
        ff("-i", F[0], "-af", f"afade=t=in:d={o.fade_in},afade=t=out:st={max(n - o.fade_out, 0)}:d={o.fade_out}", *full, out)
    else:
        f = {"gain": f"volume={o.db}dB", "speed": tempo(o.by), "denoise": "afftdn=nr=12:nf=-40", "convert": "anull",
             "eq": f"bass=g={o.low}:f=120,equalizer=f=1200:t=q:w=0.8:g={o.mid},treble=g={o.high}:f=6000"}.get(v)
        if not f:
            raise SystemExit(f"audio has no verb {v}")
        up = {"gain": o.db, "eq": max(o.low, o.mid, o.high)}.get(v, 0)
        if up > 0 and levels(F[0])["peak"] + up > -1:   # louder than a file can hold: only the peaks are held, and it is said
            f += ",aresample=192000,alimiter=limit=0.84:level=false:latency=true,aresample=48000"
            print(f"{v}: +{up:g} dB may reach over full scale, the highest peaks are held at -1.5 dB")
        ff("-i", F[0], "-af", f, *(bare if v == "speed" else full), out)
    return {"files": [out]}


STEMS = ("bass", "drums", "other", "voice")   # the order the node gives them in


def stems(o):
    """A mix taken apart. Karaoke is the mix minus the voice, so nothing else is lost and it stays as long as the song."""
    f, what = o.files[0], o.what or "karaoke"
    if what not in ("karaoke", "voice", "all"):
        raise SystemExit("--what karaoke, voice or all")
    p = probe(f)
    if not p["audio"]:
        raise EngineError(f"{f} has no sound")
    mix = Path(f"{o.out}.mix.wav")   # two sides first: of a film's six the node hears only the front left and right, and speech sits in the centre
    ff("-i", f, "-map", "0:a:0", "-af", "aresample=48000:async=1:first_pts=0", "-ac", 2, "-c:a", "pcm_f32le", mix)
    try:
        return unmix(o, f, mix, what, p)
    finally:
        mix.unlink(missing_ok=True)


def unmix(o, name, f, what, p):
    import numpy as np
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-i", str(f), "-vn", "-ac", "1", "-f", "f32le", "-"], capture_output=True).stdout, np.float32)
    if not len(x) or x.std() < 1e-5:   # the node divides by this: silence came back as full noise
        raise EngineError(f"{name} is silent" + (" when both sides are added up" if len(x) and levels(f)["peak"] > -80 else ""))
    g = Graph()
    s = g.add("AudioSeparation", audio=g.add("LoadAudio", audio=engine.put(f)), chunk_fade_shape="linear", chunk_length=10.0, chunk_overlap=0.1)
    want = STEMS if what == "all" else ("voice",)
    for n in want:
        g.add("SaveAudio", audio=Graph.out(s, STEMS.index(n)), filename_prefix=f"kit/{n}")
    names = [f"{o.out}-{n}.flac" for n in ([] if what == "voice" else ["karaoke"]) + ([] if what == "karaoke" else list(want))]
    r = engine.run(g, out=None, tag="audio.stems", size=f"{p['seconds']:.0f}s", final=names, prompt=what)
    got, files = {n: next(x for x in r["files"] if x.name.startswith(n)) for n in want}, []
    same = f"aresample=48000,aformat=channel_layouts=stereo,apad,atrim=0:{p['seconds']:.4f}"
    if what != "voice":
        out = Path(f"{o.out}-karaoke.flac")
        ff("-i", f, "-i", got["voice"], "-filter_complex", f"[0:a:0]{same}[a];[1:a]{same},volume=-1[b];[a][b]amix=inputs=2:normalize=0,alimiter=limit=0.95:level=false:latency=true[k]", "-map", "[k]", "-map_metadata", "-1", out)   # by name: a cover picture taken along hangs for ever
        files.append(out)
    for n in want if what != "karaoke" else ():
        out = Path(f"{o.out}-{n}.flac")
        ff("-i", got[n], "-af", same, "-map_metadata", "-1", out)
        files.append(out)
    for x in got.values():
        x.unlink()
    return {**r, "files": files}


def talking(f, pause=0.35):
    """[(from, to)] of what stays when every pause longer than this is shortened to it, in whole pictures of 24."""
    if not 0.08 <= pause <= 5:
        raise SystemExit("--pause 0.08 to 5 seconds")
    a, sec = levels(f), probe(f)["seconds"]
    if a["lufs"] < -69:
        raise EngineError("the sound is silent")
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostdin", "-i", str(f), "-vn", "-af", f"silencedetect=noise={max(a['lufs'] - 20, -60):.1f}dB:d={pause + 0.1:.2f}", "-f", "null", "-"], capture_output=True, text=True, encoding="utf-8", errors="replace").stderr
    s, e = ([float(x) for x in re.findall(rf"silence_{k}: (-?[\d.]+)", r)] for k in ("start", "end"))
    out, t = [], 0.0
    for x, y in zip(s, e + [sec] * (len(s) - len(e))):
        x, y = max(x, 0) + pause / 2 * (x > 0.02), y - pause / 2 * (y < sec - 0.02)   # what is left of the pause lies on both sides of the cut
        x, y = round(x * 24) / 24, round(y * 24) / 24
        if x > t:
            out.append((t, x))
        t = max(t, y)
    if sec - t > 0.05:
        out.append((t, sec))
    if not out:
        raise EngineError("nothing but pauses")
    return out


def captions(src, srt, out, up=None, style="plain"):
    """Words burned in from an .srt; how they look: words.py."""
    import words
    v, a = probe(src)["video"], Path(out).with_suffix(".ass")
    sec = lambda t: sum(float(x) * k for x, k in zip(t.replace(",", ".").split(":"), (3600, 60, 1)))
    said = [(sec(x), sec(y), " ".join(re.sub(r"<[^>]*>|\{[^}]*\}", "", t).split()), None) for x, y, t in re.findall(r"([\d:,.]+) --> ([\d:,.]+)[^\n]*\n(.*?)(?=\n\s*\n|\Z)", Path(srt).read_text("utf-8-sig").replace("\r\n", "\n"), re.S)]
    if not said:
        raise EngineError(f"no captions in {srt}")
    a.write_text(words.sheet(v["width"], v["height"], said, captions=style, up=up), "utf-8")
    ff("-i", src, "-vf", words.burn(a), "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p", "-c:a", "copy", out)
    a.unlink()


def loud(src, out, lufs, video=False):
    """Two passes: one steady gain where the peak allows it, a limiter only where it must."""
    a = levels(src)
    if a["lufs"] < -69:
        raise EngineError("the sound is silent")
    gain = lufs - a["lufs"]
    held = a["peak"] + gain > -1
    for again in (True, False):   # the limiter takes loudness away: measured, and given back once, at most 2 dB
        f = f"volume={gain:.2f}dB" + (",aresample=192000,alimiter=limit=0.84:level=false:latency=true,aresample=48000" if held else "")
        ff("-i", src, "-af", f, *(["-c:v", "copy", "-c:a", "aac", "-b:a", "256k"] if video else ["-b:a", "320k"] if Path(out).suffix.lower() == ".mp3" else []), out)
        if not (held and again):
            break
        if (less := lufs - levels(out)["lufs"]) < 0.2:
            return
        gain += min(less * 1.2, 2.0)
    if (less := lufs - levels(out)["lufs"]) > 0.5:
        print(f"{less:.1f} dB softer than asked: more would squash its peaks")


# ---- video: ffmpeg (a long film does not fit in memory as pictures)
FAST = {"model": "fasth3_omniref_qad_nvfp4_comfy.safetensors", "steps": 8, "sampler": "euler", "scheduler": "simple"}   # fixed by the maker


def frames(sec):
    """H3 makes 17k + 5 frames, 24 a second; trained from 124 to 362."""
    n = max(124, round(sec * 24))
    n += (5 - n % 17) % 17
    if n > 362:
        raise EngineError(f"{sec:g} s is too long: at most 15 s a clip")
    return n


def told(f):
    """All tags of a file, as text: what anybody who gets it can read."""
    if (d := ask(f, "-show_entries", "format_tags:stream_tags")) is None:
        raise EngineError(f"cannot read {f}")
    return json.dumps(d, ensure_ascii=False)


def says(o):
    """[(second, recording)] that are spoken in a clip, in order; no two at the same time."""
    out = [(o.say_at, o.say)] if o.say else []
    for x in o.also or []:
        at, _, f = x.partition("=")
        if not re.fullmatch(r"\d+(\.\d+)?", at) or not f:
            raise EngineError(f"--also is written 8.2=recording.flac, not {x}")
        out.append((float(at), f))
    if o.also and not o.say:
        raise EngineError("--also needs --say, the first recording")
    end = 0.0
    for at, f in out:
        if at < end:
            raise EngineError(f"{Path(f).name} starts at {at:g} s, the one before it ends at {end:.1f} s")
        if Path(f).is_file():
            end = at + probe(f)["seconds"]
    return out


# ---- clips: MiniMax H3 Video
def h3_video(o):
    if not o.text:
        raise SystemExit("--text is missing")
    text = o.text
    w, h = (int(x) for x in (o.size or "864x480").split("x"))
    if w % 32 or h % 32:
        raise EngineError("both sides must be a multiple of 32: 864x480, 1344x768, 480x864, 768x1344")
    n, g = frames(o.seconds or 5), Graph()
    said = says(o)
    if said and said[-1][0] + probe(said[-1][1])["seconds"] > n / 24:
        raise EngineError(f"the recording ends after the clip ({n / 24:.1f} s)")
    vae, avae = g.add("VAELoader", vae_name="minimax_h3_video_vae_int8_convrot.safetensors"), g.add("VAELoader", vae_name="minimax_h3_audio_vae_fp32.safetensors")
    clip = g.add("CLIPLoader", clip_name="qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors", type="minimax")
    refs = {f"ref_images.ref_image_{i}": g.add("LoadImage", image=engine.put(f)) for i, f in enumerate(o.files)}
    if o.ref:
        refs["ref_audios.ref_audio_0"] = g.add("LoadAudio", audio=engine.put(o.ref))
    c = g.add("MiniMaxH3ReferenceToVideo", clip=clip, vae=vae, audio_vae=avae, prompt=text, width=w, height=h, length=n, ref_image_size="match", **refs)
    lat, pos = Graph.out(c, 1), c
    for f, at in ((o.first, 0), (o.last, n - 1)):
        if f:
            pos = g.add("MiniMaxH3AddGuide", positive=pos, latent=lat, vae=vae, image=g.add("LoadImage", image=engine.put(f)), frame_idx=at)
    if o.say:
        # silence after the line up to the end of the clip: else the model fills the rest with words of its own
        quiet = Path(f"{o.out}.say.flac")
        long = f"apad,atrim=0:{n / 24 - o.say_at:.3f}"
        if len(said) == 1:
            ff("-i", o.say, "-af", f"aresample=48000,{long}", quiet)
        else:
            each = "".join(f"[{i}:a]aresample=48000,aformat=channel_layouts=mono,adelay={round((at - o.say_at) * 1000)}:all=1[a{i}];" for i, (at, _) in enumerate(said))
            ff(*(x for _, f in said for x in ("-i", f)), "-filter_complex", each + "".join(f"[a{i}]" for i in range(len(said))) + f"amix=inputs={len(said)}:normalize=0,{long}", quiet)
        pos = g.add("MiniMaxH3AddGuide", positive=pos, latent=lat, audio_vae=avae, audio=g.add("LoadAudio", audio=engine.put(quiet)), frame_idx=round(o.say_at * 24))
        quiet.unlink()
    r = h3_run(g, o, pos, lat, vae, avae, f"{w}x{h}x{n}", text, o.out)
    if o.first or o.last:   # the model takes them as a strong hint, not as a fixed frame: measure what came out
        m = {k: round(same_frame(r["files"][0], getattr(o, k), k == "last"), 1) for k in ("first", "last") if getattr(o, k)}
        Path(f"{r['files'][0]}.match.json").write_text(json.dumps(m), "utf-8")
        print("match with the given pictures, dB: " + ", ".join(f"{k} {v}" for k, v in m.items()))
    return r


def guided(g, o, m, vae, w, h, n):
    """The movement of another clip, laid on the model: H3 Fun ControlNet."""
    if not 0 < o.strength <= 2:
        raise SystemExit("--strength above 0, up to 2")
    p = probe(o.guide)
    if not p["video"] or seen(p) < 0.5:
        raise EngineError(f"--guide {o.guide} is no clip")
    if seen(p) < n / 24 - 0.1:
        print(f"the guide ends after {seen(p):.1f} s, the clip after {n / 24:.1f}: its last picture stands to the end")
    fit = Path(f"{o.out}.guide.mp4")   # the clip's own rate and shape first: a pose is read in the frame it is used in
    ff("-i", o.guide, "-an", "-vf", f"fps=24,scale={w}:{h}:force_original_aspect_ratio=increase:flags=lanczos,crop={w}:{h},setsar=1", "-t", f"{n / 24:.4f}", *X264[:8], fit)
    im = g.add("GetVideoComponents", video=g.add("LoadVideo", file=engine.put(fit)))
    fit.unlink()
    if o.guide_as == "pose":
        k = g.add("CheckpointLoaderSimple", ckpt_name="sdpose_wholebody_fp16.safetensors")
        im = g.add("SDPoseDrawKeypoints", keypoints=g.add("SDPoseKeypointExtractor", model=k, vae=Graph.out(k, 2), image=im, batch_size=8), draw_body=True, draw_hands=True, draw_face=True, draw_feet=False, stick_width=4, face_point_size=2, score_threshold=0.3, draw_head=True)
    elif o.guide_as == "line":
        im = g.add("Canny", image=im, low_threshold=0.15, high_threshold=0.35)
    g.add("SaveVideo", video=g.add("CreateVideo", images=im, fps=24.0), filename_prefix="kit/w", **{"format": "auto", "format.codec": "auto"})
    return g.add("MiniMaxH3FunControlNetApply", model=m, model_patch=g.add("ModelPatchLoader", name="minimax_h3_fun_controlnet_union_2.0_pruned_int8_convrot.safetensors"), vae=vae, strength=o.strength, start_percent=0.0, end_percent=1.0, control_video=im)


def h3_run(g, o, pos, lat, vae, avae, size, text, out, final=None):
    m = g.add("MiniMaxH3SigmaShift", model=g.add("UNETLoader", unet_name=FAST["model"], weight_dtype="default"), shift_video=12.0, shift_audio=3.0)
    m = g.add("BlockSparseAttention", model=g.add("ModelAttentionBackend", model=m, attention="comfy kitchen attention"), **{"selection": "vsa", "selection.keep_percent": 10.0})
    if getattr(o, "guide", None):
        m = guided(g, o, m, vae, *(int(x) for x in size.split("x")))
    s = g.add("SamplerCustomAdvanced", noise=g.add("RandomNoise", noise_seed=o.seed), guider=g.add("BasicGuider", model=m, conditioning=pos), sampler=g.add("KSamplerSelect", sampler_name=FAST["sampler"]),
              sigmas=g.add("BasicScheduler", model=m, scheduler=FAST["scheduler"], steps=FAST["steps"], denoise=1.0), latent_image=lat)
    v = g.add("CreateVideo", images=g.add("VAEDecode", samples=s, vae=vae), audio=g.add("VAEDecodeAudio", samples=s, vae=avae), fps=24.0)
    g.add("SaveVideo", video=v, filename_prefix="kit/v", **{"format": "auto", "format.codec": "auto"})
    return engine.run(g, out=out, tag=f"video.{o.verb}", size=size, final=final, seed=o.seed, prompt=text, settings=dict(FAST))


def track(o):
    """A mask that goes along with a person or thing, picture by picture: white = found. SAM3 follows it, it does not search anew in every picture."""
    f = o.files[0]
    p = probe(f)
    if not o.what:
        raise SystemExit("--what is missing: \"man\", \"red cup\"")
    if not p["video"] or seen(p) > 15.5:
        raise EngineError("a clip with a picture, 15 s at most: cut it first (video trim)")
    g = Graph()
    c = g.add("GetVideoComponents", video=g.add("LoadVideo", file=engine.put(f)))
    k = g.add("CheckpointLoaderSimple", ckpt_name="sam3.1_multiplex_fp16.safetensors")
    n = o.count if o.count != 20 else 1
    t = g.add("SAM3_VideoTrack", images=c, model=k, conditioning=g.add("CLIPTextEncode", clip=Graph.out(k, 1), text=sam3_words(o.what, n)), detection_threshold=max(o.sure, 0.5), max_objects=n, detect_interval=4)
    m = g.add("SAM3_TrackToMask", track_data=t, object_indices="")
    g.add("SaveVideo", video=g.add("CreateVideo", images=g.add("MaskToImage", mask=m), fps=Graph.out(c, 2)), filename_prefix="kit/m", **{"format": "auto", "format.codec": "auto"})
    r = engine.run(g, out=o.out, tag="video.mask", size=f"{p['video']['width']}x{p['video']['height']}x{round(seen(p) * 24)}", prompt=o.what)
    share = [float(x) / 255 for x in re.findall(r"YAVG=([\d.]+)", subprocess.run(["ffmpeg", "-hide_banner", "-nostdin", "-v", "error", "-i", str(r["files"][0]), "-vf", "scale=in_range=tv:out_range=pc,signalstats,metadata=print:key=lavfi.signalstats.YAVG:file=-", "-f", "null", "-"], capture_output=True, text=True, errors="replace").stdout)]
    none = sum(s < 0.001 for s in share)
    if not share or none == len(share):
        raise EngineError(f"nothing found for '{o.what}': a simpler noun")
    print(f"found in {len(share) - none} of {len(share)} pictures, {sum(share) / len(share):.0%} of the frame")
    return r


BACKS = {"blur": "gblur=sigma={s}", "grey": "hue=s=0", "dark": "eq=brightness=-0.28:saturation=0.7"}


def apart(o):
    """The person or thing stays, what is around it changes: blurred, grey, dark, or another place."""
    f, back = o.files[0], o.back
    if back not in BACKS and not (back and Path(back).is_file()):
        raise SystemExit("--back blur, grey, dark, or a picture or clip for the new place")
    if back not in BACKS and not probe(back)["video"]:
        raise EngineError(f"--back {back} has no picture")
    p = probe(f)
    if not p["video"]:
        raise EngineError(f"{f} has no picture")
    if o.mask:
        m, q = o.mask, probe(o.mask)
        if not q["video"] or Path(m).suffix.lower() not in (".png", ".jpg", ".jpeg", ".webp") and seen(q) < seen(p) - 0.1:
            raise EngineError(f"the mask ends after {seen(q) if q['video'] else 0:.1f} s, the clip after {seen(p):.1f}: make one for this clip (video mask)")
    else:
        import copy
        n = copy.copy(o)
        n.out = f"{o.out}-mask"
        m = track(n)["files"][0]
    w, h = square(p["video"])
    even = EVEN if w == p["video"]["width"] // 2 * 2 else f"scale={w}:{h}"
    sec, soft = seen(p), max(1.0, h / 540)   # a soft edge, a little inside: no rim of the old place
    size = f"scale={w}:{h}:force_original_aspect_ratio=increase:flags=lanczos,crop={w}:{h}"
    if back in BACKS:
        ins, behind = [], f"[b0]{BACKS[back].format(s=round(h / 45, 1))}[back]"
    else:
        still = Path(back).suffix.lower() in (".png", ".jpg", ".jpeg", ".webp")
        ins, behind = (["-loop", 1, "-framerate", 24] if still else ["-stream_loop", -1]) + ["-i", back], f"[b0]nullsink;[2:v]{size},fps=24,format=gbrp[back]"
    out, rim = Path(f"{o.out}.mp4"), max(2, round(h / 110))
    edge = "[a0]null[a];[m0]null[m1];" if back in BACKS else f"[m0]split[m1][mi];[mi]{','.join(['erosion'] * rim)},gblur=sigma={rim / 2:.1f},format=gbrp,setsar=1[in];[a0]split[a1][a2];[a2]huesaturation=colors=b+c+g:saturation=-1:strength=3,format=gbrp[pale];[pale][a1][in]maskedmerge[a];"   # the old sky or leaves colour the rim of the hair: in a new place the rim loses blue and green, skin keeps its colour
    ff("-i", f, "-i", m, *ins, "-filter_complex", f"[0:v]fps=24,{even},setsar=1,format=gbrp,split[a0][b0];{behind};[1:v]fps=24,scale={w}:{h},format=gray[m0];{edge}[m1]erosion,gblur=sigma={soft:.2f},format=gbrp,setsar=1[m];[back]setsar=1,format=gbrp[bk];[bk][a][m]maskedmerge,format=yuv420p[v]",
       "-map", "[v]", *(["-map", "0:a"] if p["audio"] else []), "-t", f"{sec:.4f}", *X264, out)
    return {"files": [out]}


def small(w, h):
    """The size a source clip is worked on: near 864x480 pixels, its own shape as near as steps of 32 allow, so nothing is cut off."""
    return min(((a, b) for a in range(256, 1377, 32) for b in range(256, 1377, 32) if 0.8 <= a * b / (864 * 480) <= 1.15), key=lambda s: (round(abs(s[0] / s[1] / (w / h) - 1), 2), abs(s[0] * s[1] - 864 * 480)))


LAP = 22   # frames of the old take the new part starts with: a movement needs more than one picture to go on


def words_for(o, source):
    """The form H3 was trained on for work with a source clip (its prompt guide, "video editing" and "video continuation")."""
    t = o.text.strip()
    if "summary:" in t:
        return t
    pics = [x for i in range(len(o.files) - 1) if (x := f"<Picture {i + 1}>") not in t]   # one the order names has its purpose there
    heard_ = o.verb == "edit" and getattr(o, "sound", "") == "new" and bool(probe(source)["audio"])   # a silent clip has no sound to name
    keep = {"edit": ("video editing", f"The target video is an edit of <Video 1>: {t}", "partially_preserved - composition, camera movement, body, face, clothes and light stay as they are; only the lips and jaw follow the new words." if getattr(o, "say", None) else "fully_preserved - composition, camera movement, timing of every movement, faces, light and everything the summary does not name stay as they are."),
            "extend": ("video continuation", f"The target video goes on from the last moment of <Video 1> without a cut: {t}", "fully_preserved - the same people, clothes, place, light, camera position and sound go on.")}[o.verb]
    return (f"subject_definitions:\n<Video 1> is the source clip.\n" + ("<Audio 1> is its sound.\n" if heard_ else "") + "".join(f"{p} shows what the new thing looks like.\n" for p in pics)
            + f"\nsummary:\n[{keep[0]}{' + reference generation' if pics else ''}] {keep[1]}\n\nretention_analysis:\n<Video 1> (appears in [Shot 1]): {keep[2]}\n" + "".join(f"{p} (appears in [Shot 1]): fully_preserved - its shape and colours.\n" for p in pics)
            + f"\ndetailed_description:\n[Shot 1] The same single shot as <Video 1>, same camera. {t}\n\noverall_soundscape:\nThe same sound of the place as in <Video 1>.\n\nnon_diegetic_music:\nN/A")


def finish_source(F, new, out, grow, new_sound=False):
    """The model's clip beside its source. extend: the old file, and inside the pictures both have a short soft change to the new one. edit: the old size, length and sound."""
    p, q = probe(F), probe(new)["video"]
    (W, H), total = square(p["video"]), round(seen(p) * 24)
    own = EVEN if W == p["video"]["width"] // 2 * 2 else f"scale={W}:{H}:flags=lanczos"
    up = f"scale={W}:{H}:flags=lanczos," if (q["width"], q["height"]) != (W, H) else ""
    hush = ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo"]
    if grow:
        x, at = 8 / 24, (total - LAP + 6) / 24
        ff("-i", F, "-i", new, *hush, "-filter_complex", f"[0:v]fps=24,{own},format=yuv420p,setsar=1,tpad=stop=3:stop_mode=clone,settb=1/24,setpts=N,trim=end_frame={total}[a];[1:v]{up}fps=24,setsar=1,trim=start_frame=6,settb=1/24,setpts=N,format=yuv420p[b];[a][b]xfade=duration={x}:offset={at}[v];"
           f"[{0 if p['audio'] else 2}:a]aresample=48000,aformat=channel_layouts=stereo,apad,atrim=0:{at + x}[s];[1:a]aresample=48000,aformat=channel_layouts=stereo,atrim=start=0.25,asetpts=PTS-STARTPTS[t];[s][t]acrossfade=d={x}[z]", "-map", "[v]", "-map", "[z]", *X264, out)
        print(f"the new part begins at {total / 24:.2f} s; look at the seam. The model's own clip: {Path(new).name}")
    else:
        sound = "0:a" if new_sound else "1:a" if p["audio"] else "2:a"
        ff("-i", new, "-i", F, *hush, "-map", "0:v", "-map", sound, "-vf", f"{up}setsar=1,tpad=stop=24:stop_mode=clone,trim=end_frame={total}", "-af", "apad", "-t", total / 24, *X264, out)


def h3_source(o):
    """extend and edit: a finished clip goes into the model as <Video 1>."""
    import tempfile
    if not o.text:
        raise SystemExit("--text is missing")
    if not o.files:
        raise SystemExit("which clip?")
    F, p = o.files[0], probe(o.files[0])
    if not p["video"]:
        raise EngineError(f"{F} has no picture")
    (W, H), sec = square(p["video"]), seen(p)
    if sec < 2 or o.verb == "edit" and sec > 15.1:
        raise EngineError(f"the clip has {sec:.1f} s: 2 to 15 s, cut it first (video trim)")
    w, h = (int(x) for x in o.size.split("x")) if o.size else (W, H) if not (W % 32 or H % 32) and W * H <= 864 * 480 else small(W, H)
    if w % 32 or h % 32:
        raise EngineError("both sides must be a multiple of 32: 864x480, 1344x768, 480x864, 768x1344")
    grow, out = o.verb == "extend", Path(f"{o.out}.mp4")
    if getattr(o, "also", None):
        raise EngineError("--also is for make: an edit takes one recording")
    if Path(F).resolve() in (out.resolve(), Path(f"{o.out}.new.mp4").resolve()):
        raise EngineError("--out is the source: give another name")
    n = frames((o.seconds or 5) + LAP / 24 if grow else sec)
    if o.say and (grow or o.say_at + probe(o.say)["seconds"] > sec):
        raise EngineError("--say is for edit, not for extend" if grow else f"the recording ends after the clip ({sec:.1f} s)")
    text = words_for(o, F)
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
        d, g = Path(d), Graph()
        fit = f"fps=24,scale={w}:{h}:flags=lanczos,setsar=1"
        a = ["-map", "1:a"] if not p["audio"] else ["-map", "0:a"]
        # the picture and the sound of one clip have the same length for the model: a short end is held
        hush = ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo"]
        total = round(sec * 24)
        use = min(total, 56) if grow else n   # 124 pictures at 1344x768 beside the new ones: 4 minutes a step on 12 GB
        ff("-i", F, *hush, "-map", "0:v", *a, "-vf", fit + f",trim=start_frame={total - use if grow else 0},setpts=PTS-STARTPTS,tpad=stop=-1:stop_mode=clone,trim=end_frame={use}", "-af", f"aresample=48000,atrim=start={(total - use) / 24 if grow else 0},asetpts=PTS-STARTPTS,apad,atrim=0:{use / 24}", *X264[:8], "-c:a", "aac", d / "src.mp4")
        vid = lambda f: (lambda c: (c, Graph.out(c, 1)))(g.add("GetVideoComponents", video=g.add("LoadVideo", file=engine.put(f))))
        pic, snd = vid(d / "src.mp4")
        vae, avae = g.add("VAELoader", vae_name="minimax_h3_video_vae_int8_convrot.safetensors"), g.add("VAELoader", vae_name="minimax_h3_audio_vae_fp32.safetensors")
        clip = g.add("CLIPLoader", clip_name="qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors", type="minimax")
        refs = {f"ref_images.ref_image_{i}": g.add("LoadImage", image=engine.put(f)) for i, f in enumerate(o.files[1:])}
        if not grow and o.sound == "new" and p["audio"]:   # only then the model's own sound is kept: it must have heard the old one
            refs["ref_video_audios.ref_video_audio_0"] = snd
        c = g.add("MiniMaxH3ReferenceToVideo", clip=clip, vae=vae, audio_vae=avae, prompt=text, width=w, height=h, length=n, ref_image_size="match", **refs, **{"ref_videos.ref_video_0": pic})
        lat, pos = Graph.out(c, 1), c
        if grow:
            ff("-i", d / "src.mp4", "-vf", f"trim=start_frame={use - LAP},setpts=PTS-STARTPTS", "-af", f"atrim=start={(use - LAP) / 24},asetpts=PTS-STARTPTS", *X264, d / "lap.mp4")
            pic, snd = vid(d / "lap.mp4")
            pos = g.add("MiniMaxH3AddGuide", positive=c, latent=lat, vae=vae, audio_vae=avae, image=pic, audio=snd, frame_idx=0)
        if o.say:
            ff("-i", o.say, "-af", f"aresample=48000,adelay={round(o.say_at * 1000)}:all=1,apad,atrim=0:{n / 24:.3f}", d / "say.flac")
            pos = g.add("MiniMaxH3AddGuide", positive=c, latent=lat, audio_vae=avae, audio=g.add("LoadAudio", audio=engine.put(d / "say.flac")), frame_idx=0)
        r = h3_run(g, o, pos, lat, vae, avae, f"{w}x{h}x{n}", text, f"{o.out}.new", out)
        new = Path(r["files"][0])
        finish_source(F, new, out, grow, o.sound == "new" or bool(o.say))
        r["files"] = [out]
        return r


def same_frame(clip, pic, last=False):
    """How exactly a clip starts or ends on a picture, PSNR in dB: under 23 something in it is missing or moved."""
    import numpy as np
    v = probe(clip)["video"]
    w, h = v["width"], v["height"]
    scale = f"scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h}"
    def raw(f, *seek):
        r = subprocess.run(["ffmpeg", "-v", "error", *seek, "-i", str(f), "-vf", scale, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True)
        a = np.frombuffer(r.stdout, np.uint8)
        k = w * h * 3
        return a[-k:].astype(float) if last else a[:k].astype(float)
    a, b = raw(clip, *(("-sseof", "-0.2") if last else ("-t", "0.05"))), raw(pic)
    if len(a) != len(b):
        return 0.0
    return float(10 * np.log10(65025 / max(((a - b) ** 2).mean(), 1e-6)))


# ---- video verbs: every operation on a clip
def video(o):
    if o.verb == "make":
        return h3_video(o)
    if o.verb in ("extend", "edit"):
        return h3_source(o)
    if o.verb in ("upscale", "calm"):
        return upscale(o) if o.verb == "upscale" else calm(o)
    if o.verb in ("mask", "apart"):
        return track(o) if o.verb == "mask" else apart(o)
    v, F, out = o.verb, o.files, Path(f"{o.out}.mp4")
    p = probe(F[0])
    if not p["video"]:
        raise EngineError(f"{F[0]} has no picture")
    w, h, snd = p["video"]["width"], p["video"]["height"], bool(p["audio"])
    if v == "trim":
        ff("-ss", o.start, *(["-to", o.end] if o.end else []), "-i", F[0], *X264, out)
    elif v == "crop":
        cw, ch, x, y = aspect_box(w, h, o.aspect, o.center)
        ff("-i", F[0], "-vf", f"crop={cw}:{ch}:{x}:{y}", *X264, out)
    elif v == "resize":
        ff("-i", F[0], "-vf", f"scale=-2:{o.height}:flags=lanczos", *X264, out)
    elif v == "join":
        ps = [probe(f) for f in F]
        rate = p["video"]["r_frame_rate"]
        g = ""
        for i, q in enumerate(ps):
            g += f"[{i}:v]scale={w}:{h}:force_original_aspect_ratio=decrease,pad={w}:{h}:-1:-1,setsar=1,fps={rate},format=yuv420p[v{i}];"
            g += (f"[{i}:a]{both(q)}" if q["audio"] else f"anullsrc=r=48000:cl=stereo:d={q['seconds']}") + f",apad,atrim=0:{q['seconds']}[a{i}];"
        ff(*sum((["-i", f] for f in F), []), "-filter_complex", g + "".join(f"[v{i}][a{i}]" for i in range(len(F))) + f"concat=n={len(F)}:v=1:a=1[v][a]", "-map", "[v]", "-map", "[a]", *X264, out)
    elif v == "frame":
        out = Path(f"{o.out}.png")
        ff("-ss", o.at or 0, "-i", F[0], "-frames:v", 1, "-update", 1, out)
        if not out.exists():
            raise EngineError(f"no frame at {o.at} s, the clip is {p['seconds']:.2f} s")
    elif v == "sound":
        out = Path(f"{o.out}.flac")
        ff("-i", F[0], "-vn", out)
    elif v == "dub":
        if o.keep is not None and snd:
            ff("-i", F[0], "-i", o.audio, "-filter_complex", f"[0:a]volume={o.keep}dB[a];[1:a]apad[b];[a][b]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.89:level=false:latency=true[m]",
               "-map", "0:v", "-map", "[m]", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", out)
        else:
            ff("-i", F[0], "-i", o.audio, "-filter_complex", f"[1:a]apad,atrim=0:{p['seconds']}[m]", "-map", "0:v", "-map", "[m]", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", out)
    elif v == "speed":
        ff("-i", F[0], "-filter_complex", f"[0:v]setpts=PTS/{o.by}" + (f",minterpolate=fps={p['video']['r_frame_rate']}:mi_mode=mci:mc_mode=aobmc:vsbmc=1:scd=fdiff" if o.by < 1 else f",fps={p['video']['r_frame_rate']}") + "[v]" + (f";[0:a]{tempo(o.by)}[a]" if snd else ""), "-map", "[v]", *(["-map", "[a]"] if snd else []), *X264, out)
    elif v == "tight":
        if not snd:
            raise EngineError("a clip without sound has no pauses to find")
        keep, rate = talking(F[0], o.pause), p["video"]["r_frame_rate"]
        ff("-i", F[0], "-filter_complex", "".join(f"[0:v]trim={a:.4f}:{b:.4f},setpts=PTS-STARTPTS,{EVEN}[v{i}];[0:a]aresample=48000,atrim={a:.4f}:{b:.4f},asetpts=PTS-STARTPTS,afade=t=in:d=0.008,afade=t=out:st={max(b - a - 0.008, 0):.4f}:d=0.008[a{i}];" for i, (a, b) in enumerate(keep))
           + "".join(f"[v{i}][a{i}]" for i in range(len(keep))) + f"concat=n={len(keep)}:v=1:a=1[x][a];[x]fps={rate}[v]", "-map", "[v]", "-map", "[a]", *X264, out)
        print(f"{p['seconds']:.1f} s -> {sum(b - a for a, b in keep):.1f} s, {len(keep) - 1} pauses inside shortened, the ends too: each is a jump in the picture, a cutaway hides it")
    elif v == "steady":
        import tempfile
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:   # a plain name in its own folder: the filter cannot read a drive letter
            src = str(Path(F[0]).resolve())
            for f in (f"vidstabdetect=shakiness=6:accuracy=15:result=t.trf", None):
                if f:
                    r = subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-i", src, "-vf", f, "-f", "null", "-"], cwd=d, capture_output=True, text=True, errors="replace")
                else:
                    r = subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-y", "-i", src, "-vf", "vidstabtransform=input=t.trf:smoothing=24:optzoom=1:interpol=bicubic,unsharp=5:5:0.4:3:3:0," + EVEN, *X264, str(out.resolve())], cwd=d, capture_output=True, text=True, errors="replace")
                if r.returncode:
                    raise EngineError("steady: " + r.stderr.strip()[-300:])
    elif v == "shake":
        if not 0.1 <= o.by <= 4:
            raise SystemExit("--by 0.1 to 4: how strong")
        m = 0.012 * o.by   # slow waves that never repeat together, as a breathing hand
        wave = lambda s: f"(0.5*sin(2*PI*t*0.43+{s})+0.3*sin(2*PI*t*0.97+{2 * s})+0.2*sin(2*PI*t*2.3+{3 * s}))"
        W, H = round(w * (1 + 2.2 * m)) * 2, round(h * (1 + 2.2 * m)) * 2   # moved at twice the size: finer than a pixel
        ff("-i", F[0], "-vf", f"scale={W}:{H}:flags=bicubic,crop={2 * w}:{2 * h}:x='(iw-ow)/2*(1+{wave(1.3)})':y='(ih-oh)/2*(1+{wave(4.1)})',scale={w // 2 * 2}:{h // 2 * 2}:flags=area", *X264, out)
    elif v == "captions":
        captions(F[0], o.srt, out)
    elif v == "loop":
        n = float(p["video"].get("duration") or p["seconds"])   # not -stream_loop: sound a little longer than the picture gave a doubled picture at each seam
        each = "".join(f"[{i}:v]" + (f"[a{i}]" if p["audio"] else "") for i in range(o.times))
        ff(*["-i", F[0]] * o.times, "-filter_complex", "".join(f"[{i}:a]apad,atrim=0:{n}[a{i}];" for i in range(o.times) if p["audio"]) + each + f"concat=n={o.times}:v=1:a={int(bool(p['audio']))}[v]" + ("[a]" if p["audio"] else ""),
           "-map", "[v]", *(["-map", "[a]"] if p["audio"] else []), *X264, out)
    else:
        raise SystemExit(f"video has no verb {v}")
    return {"files": [out]}


# ---- more verbs: pictures.py, sounds.py, clips.py
MORE = {"image": "pictures", "audio": "sounds", "voice": "sounds", "sfx": "sounds", "song": "sounds", "video": "clips"}


def elsewhere(a):
    """The verb of another file, or None: each has VERBS = {(kind, verb): (function, "its options", "what it does", {option: keywords for argparse})}. The function gets o like the ones here and returns {"files": [...]}."""
    if len(a) < 2 or a[0] not in MORE:
        return None
    import importlib
    m = importlib.import_module(MORE[a[0]])   # late: they need this file
    return m.VERBS.get((a[0], a[1]))


def verbs(kind):
    """What media.py can do with one kind of file: the lines above and those of the other file."""
    import importlib
    out, on = [], False
    for l in __doc__.splitlines():
        on = l.startswith(kind + " ") or on and l.startswith(" ")
        out += [l] if on else []
    m = importlib.import_module(MORE[kind])
    return "\n".join(out + [f"{k:<6} {v} {use}     {what}" for (k, v), (_, use, what, _) in m.VERBS.items() if k == kind])


def helps(kind, verb):
    """What the help of this file says after a verb, or nothing."""
    t, on = "", False
    for l in __doc__.splitlines():
        on = l.startswith(kind + " ") or on and l.startswith(" ")
        t += "\n" + l[len(kind) if l.startswith(kind) else 0:] if on else ""
    m = re.search(rf"(?s)(?:^|\s{{2,}}|\|){re.escape(verb)}\b(.*?)(?=\s{{3,}}[a-z][a-z-]+ |\Z)", t)
    return m[1] if m else ""


def usage(kind, verb):
    """The options the help names for a verb of this file, with those all share; empty when the help does not list it."""
    t = helps(kind, verb)
    return {*re.findall(r"--[a-z-]+", t), "--out", "--goes", "--wait", "--seed", "--as"} if t else set()


def own(v, a):
    """The options of a verb from another file: only those it names, so a wrong one is refused."""
    p = argparse.ArgumentParser(prog=f"media.py {a[0]} {a[1]}", usage=f"media.py {a[0]} {a[1]} {v[1]}", add_help=False, allow_abbrev=False)
    p.add_argument("kind"), p.add_argument("verb"), p.add_argument("files", nargs="*")
    p.add_argument("--out"), p.add_argument("--wait", type=float, default=100.0)
    for k, d in v[3].items():
        p.add_argument(k, **d)
    return p.parse_intermixed_args([str(x) for x in a])


# ---- command line: checks and verbs
def parser():
    p = argparse.ArgumentParser(add_help=False, usage=__doc__)
    p.add_argument("kind", choices=["image", "voice", "sfx", "song", "audio", "video"])
    p.add_argument("verb")
    p.add_argument("files", nargs="*")
    for n in ("--out", "--aspect", "--size", "--at", "--way", "--color", "--ref", "--ref-text", "--text", "--voice", "--what", "--mask", "--style", "--abc", "--ref-mask", "--first", "--last", "--say", "--gains", "--audio", "--back", "--srt", "--guide"):
        p.add_argument(n)
    p.add_argument("--mode", default="normal")
    p.add_argument("--sound", choices=["old", "new"], default="old")
    p.add_argument("--to", dest="to")
    p.add_argument("--from", dest="start", type=float, default=0.0)
    p.add_argument("--in", dest="fade_in", type=float, default=0.02)
    p.add_argument("--out-fade", dest="fade_out", type=float, default=0.5)
    for n in ("--width", "--height", "--left", "--right", "--top", "--bottom", "--grow", "--seed"):
        p.add_argument(n, type=int, default=0)
    p.add_argument("--count", type=int, default=20)
    p.add_argument("--reach", type=int, default=3)
    p.add_argument("--limit", type=float, default=0.03)
    p.add_argument("--sure", type=float, default=0.5)
    p.add_argument("--guide-as", choices=["pose", "line", "ready"], default="pose")
    p.add_argument("--strength", type=float, default=0.6)   # at 1 the picture turns dark and patterned: seen with this fast model
    p.add_argument("--also", action="append")
    p.add_argument("--fill", action="store_true")
    p.add_argument("--hold", action="store_true")
    p.add_argument("--times", type=int, default=2)
    p.add_argument("--intro", type=int)
    for n, d in (("--by", 1.0), ("--center", 0.5), ("--mix", 0.5), ("--brightness", 1.0), ("--contrast", 1.0), ("--radius", 8.0), ("--speed", 1.0), ("--seconds", 0.0),
                 ("--db", 0.0), ("--low", 0.0), ("--mid", 0.0), ("--high", 0.0), ("--lufs", -16.0), ("--pause", 0.35), ("--keep", None), ("--mp", 0.0), ("--say-at", 0.6), ("--wait", 100.0)):
        p.add_argument(n, type=float, default=d)
    return p


def placed(a):
    """--goes <project>/<thing>/<item> or --goes again, as the --out it means."""
    try:
        return places.goes(a)
    except No as e:
        raise EngineError(str(e)) from None


def loose(a):
    """A first or last picture that is not also a reference: the clip then starts without some of its things. Asked when a job is queued."""
    if a[:2] != ["video", "make"]:
        return []
    try:
        o = parser().parse_intermixed_args([str(x) for x in a])
    except SystemExit:
        return []   # ready() reports it
    same = {str(Path(f).resolve()).lower() for f in o.files}
    return [f"--{k} must also be one of the references, with '<Picture n> is the exact {k} frame of the video.' in the text (film.py does it)"
            for k in ("first", "last") if (f := getattr(o, k)) and str(Path(f).resolve()).lower() not in same]


FILE = re.compile(r"\.(png|jpe?g|webp|tiff?|bmp|gif|heic|mp4|mov|mkv|webm|avi|wav|flac|mp3|ogg|m4a|srt|vtt|ass|cube|json|abc|midi?|ttf|otf)$", re.I)


def strings(t):
    """Every string in a JSON text, as the verb will read it: Python writes a Hindi name as \\u0905."""
    def walk(d):
        return [d] if isinstance(d, str) else [s for x in (d.values() if isinstance(d, dict) else d if isinstance(d, list) else ()) for s in walk(x)]
    try:
        return walk(json.loads(t.lstrip("\ufeff")))
    except (ValueError, RecursionError):   # not JSON: the verb says so itself
        return []


def named(o):
    """Every file an option names, also inside "file=b.png at=0,0" and "en=film.srt": to check that it is there, and that nothing is written over it."""
    out = []
    for k, v in vars(o).items():
        if k == "do" and isinstance(v, str):   # a whole command for many files: its words, paths with blanks in quotes
            out += [w for m in re.findall(r"""\"([^\"]*)\"|'([^']*)'|(\S+)""", re.sub(r"""--(?:text|title|words)[ =]+("[^"]*"|'[^']*'|\S+)""", "", v)) if FILE.search(w := "".join(m))]
            continue
        if k in ("out", "text", "files", "kind", "verb", "title", "name", "words", "what", "say_text", "tags", "style", "caption", "to"):
            continue
        for x in v if isinstance(v, (list, tuple)) else [v]:
            if isinstance(x, str) and len(x) < 1000 and "\n" not in x:
                p = re.split(r"(?:^|\s+)([\w.]{1,40})=", x)   # the part before the first key, then key, value, key, value
                out += [x] if Path(x).is_file() else [w for n, w in zip(["", *p[1::2]], p[::2]) if n not in ("text", "name") and FILE.search(w)]
    return out


def only_tells(f):
    """True for a file that only tells: text, a list, subtitles, notes, a colour table, a font. By its ending and its content: a photo named .txt is a photo, and so is a picture written in letters (PPM, SVG)."""
    if (end := Path(f).suffix.lower()) not in (".txt", ".md", ".json", ".srt", ".vtt", ".ass", ".cube", ".abc", ".mid", ".midi", ".ttf", ".otf", ".ttc"):
        return False
    b = Path(f).read_bytes()
    if end in (".ttf", ".otf", ".ttc", ".mid", ".midi"):
        return b[:4] in (b"\0\1\0\0", b"OTTO", b"true", b"ttcf", b"MThd")
    head = b[:4000].lstrip(b"\xef\xbb\xbf \t\r\n").lower()
    return b"\0" not in b and not re.match(rb"p[1-7f]\s|%|#extm3u|ffconcat|/\* xpm|#define|<", head) and b"<svg" not in head


def pieces(t):
    """Everything in an option that could be a file: the whole, "file=a b.png at=0,0", "--mask=photo.png" in a command, the strings and keys of a list."""
    import shlex
    seen, todo = set(), [(t, 0)]
    def inside(d):
        return [d] if isinstance(d, str) else [s for x in ([*d, *d.values()] if isinstance(d, dict) else d if isinstance(d, list) else ()) for s in inside(x)]
    while todo:
        t, deep = todo.pop()
        if not t or t in seen:
            continue
        seen.add(t)
        if deep > 5 or not re.search(r"""[\s=,;|"'@:]""", t):   # one plain word
            continue
        with contextlib.suppress(ValueError, RecursionError):
            if t.lstrip("\ufeff \t\r\n")[:1] in ("{", "[") and (d := json.loads(t.lstrip("\ufeff"))) is not None:
                todo += [(x, deep + 1) for x in inside(d)]
                continue
        t = re.sub(r"\s{9,}", " ", t)   # a long run of blanks took minutes
        more = {t.strip().strip("\"'"), t.removeprefix("@"), t.removeprefix("file:"), *re.split(r"(?:^|[\s,;]+)-{0,2}[\w.-]{1,40}=", t), *re.split(r"[,;|\n]", t), *t.split()}
        with contextlib.suppress(ValueError):   # an open quote: the plain words above
            lex = shlex.shlex(t, posix=True)   # as image batch reads --do
            lex.whitespace_split, lex.escape, lex.commenters = True, "", ""
            more |= {*lex}
        more |= {w.partition("=")[2] for w in more}
        todo += [(w.strip(), deep + 1) for w in more]
    return seen


def sources(o, src):
    """The sums of everything a result is made from, for engine.seal, taken before the work. Whatever is named and is a file counts, unless it only tells; what cannot be read counts as unknown ("?")."""
    import lib
    fs, seen = [], set()
    def look(t, base):
        for w in pieces(t):
            with contextlib.suppress(OSError, ValueError):
                if re.fullmatch(r"[a-z]+/[a-z0-9][a-z0-9-]*(@\d+)?", w) and w.split("/")[0] in lib.KINDS:
                    fs.extend(lib.home(w).rglob("*"))
                fs.extend(b / w for b in {base, Path()} if (b / w).is_file())
    for k, v in vars(o).items():
        for x in (v if isinstance(v, (list, tuple)) else [v]) if k not in ("out", "kind", "verb") else []:
            if isinstance(x, str) and x:
                look(x, Path())
                if k in ("start", "folder") and Path(x).is_dir():   # image batch takes the folder itself, a search also what lies below
                    fs.extend(Path(x).rglob("*") if k == "start" and o.verb != "batch" else Path(x).glob("*"))
    if o.verb == "no-voices":   # one file of a delivered folder stands for the folder
        fs += [f.with_name(n) for f in src for n in ("music.flac", "effects.flac") if f.with_name(n).is_file()]
    fs += src
    sums = {}
    while fs:
        f = Path(fs.pop()).resolve()
        if f in seen or f.is_dir():
            continue
        seen.add(f)
        try:
            if only_tells(f):
                if f.suffix.lower() in (".json", ".txt", ".md"):
                    look(f.read_text("utf-8", "replace"), f.parent)
            else:
                sums[engine.sha(f)] = 1
        except OSError:
            sums["?"] = 1
    return [*sums]


def ready(a, coming=()):
    """What would waste GPU time in this command: found before it waits or runs."""
    try:
        x = elsewhere([str(x) for x in a])
        o = own(x, a) if x else parser().parse_intermixed_args([str(x) for x in a])
    except SystemExit:
        return ["wrong arguments: media.py without arguments prints the help"]
    if x:
        return [f"no such file: {f}" for f in [*o.files, *named(o)] if not Path(f).is_file() and str(Path(f).resolve().with_suffix("")).lower() not in coming]
    unused = {("video", "edit"): ("ref", "first", "last"), ("video", "extend"): ("ref", "first", "last"), ("song", "make"): ("ref", "voice", "what"), ("song", "score"): ("ref", "voice", "what"), ("image", "make"): ("ref", "mask"), ("image", "edit"): ("ref", "mask"), ("sfx", "make"): ("ref", "voice")}.get((o.kind, o.verb), ())
    if lost := [k for k in unused if getattr(o, k, None)]:
        return [f"{o.kind} {o.verb} does not use --{lost[0]}: it would be left out without a word"]
    if (use := usage(o.kind, o.verb)) and (lost := [w for w in map(str, a) if w.startswith("--") and w.split("=")[0] not in use and re.fullmatch(r"--[a-z-]+(=.*)?", w)]):
        return [f"{o.kind} {o.verb} does not use {lost[0]}: it would be left out without a word"]
    if (o.kind, o.verb) == ("image", "outpaint") and len(o.files) > 1:
        return ["image outpaint takes one picture: what is there goes into --text"]
    if (o.kind, o.verb) == ("image", "inpaint") and (left := [n for n in range(2, len(o.files) + 1) if f"<Picture {n}>" not in (o.text or "") and not (o.text or "").startswith("@")]):
        return [f"the text never says what <Picture {left[0]}> ({Path(o.files[left[0] - 1]).name}) is for"]
    if (o.kind, o.verb) == ("video", "make") and len(o.files) > 9 or (o.kind, o.verb) in (("video", "edit"), ("video", "extend")) and len(o.files) > 10:
        return [f"{len(o.files)} pictures: the video model takes 9"]
    if o.kind not in ("image", "video") or o.verb not in ("make", "edit", "extend"):
        return [f"no such file: {f}" for f in [*o.files, *named(o)] if not Path(f).is_file() and str(Path(f).resolve().with_suffix("")).lower() not in coming]
    if o.kind == "video" and o.verb != "make":
        lost = (o.text or "").startswith("@") and not Path(o.text[1:]).is_file()
        t = "" if lost else Path(o.text[1:]).read_text("utf-8") if (o.text or "").startswith("@") else o.text or ""
        return ([] if o.files else ["which clip?"]) + [f"no such file: {f}" for f in [*o.files, *filter(None, (o.say,))] if not Path(f).is_file() and str(Path(f).resolve().with_suffix("")).lower() not in coming] + ([] if t.strip() else ["the text is empty or its file is missing"])
    there = lambda f: Path(f).is_file() or str(Path(f).resolve().with_suffix("")).lower() in coming
    bad = [f"no such file: {f}" for f in [*o.files, *filter(None, (o.first, o.last, o.guide)), *(f for _, f in says(o))] if not there(f)]
    t = o.text or ""
    if t.startswith("@"):
        if not Path(t[1:]).is_file():
            return bad + [f"no text file: {t[1:]}"]
        t = Path(t[1:]).read_text("utf-8")
    if not t.strip():
        bad.append("the text is empty")
    if m := re.search(r"\{[\w/-]+\}", t):
        bad.append(f"{m[0]} was never filled in")
    said = {int(n) for n in re.findall(r"<Picture (\d+)>", t)}
    if over := sorted(n for n in said if n > len(o.files) or n < 1):
        bad.append(f"the text names <Picture {over[0]}>, but {len(o.files)} pictures are given")
    if (said or len(o.files) > 1) and (left := [n for n in range(1, len(o.files) + 1) if n not in said]):
        bad.append(f"the text never says what <Picture {left[0]}> ({Path(o.files[left[0] - 1]).name}) is for")
    if o.kind == "video":
        if lost := sorted({n for n in re.findall(r"<Subject (\d+)>", t) if not re.search(rf"<Subject {n}> is ", t)}):
            bad.append(f"<Subject {lost[0]}> is used but never defined")
        if bad:
            return bad
        if (last := says(o)[-1:]) and o.seconds and Path(last[0][1]).is_file() and (e := last[0][0] + probe(last[0][1])["seconds"]) > o.seconds:
            bad.append(f"the line ends at {e:.1f} s, the clip at {o.seconds:g} s")
        w, h = (int(x) for x in (o.size or "864x480").split("x"))
        for k in ("first", "last"):
            if (f := getattr(o, k)) and Path(f).is_file():   # one still to come is checked when the clip runs
                v = probe(f)["video"]
                if not (v and v.get("width") and v.get("height")):
                    bad.append(f"--{k} {Path(f).name} is damaged: make it again")
                elif abs(v["width"] / v["height"] / (w / h) - 1) > 0.15:
                    bad.append(f"--{k} is {v['width']}x{v['height']}, the clip {w}x{h}: make that picture in the clip's shape")
    return bad


def guarded(do, src, to):
    """Sources whose names begin like --out could be hit by a side file (a-in.png beside --out a): kept apart, compared, put back. And a broken file is a plain word, not a traceback."""
    from PIL import Image
    near = [f for f in dict.fromkeys(src) if f.is_file() and f.parent == to.parent and f.name.lower().startswith(to.name.lower())]
    with tempfile.TemporaryDirectory(prefix="keep-", ignore_cleanup_errors=True) as d:
        kept = [(f, Path(shutil.copy2(f, Path(d) / f"{i}{f.suffix}")), f.stat()) for i, f in enumerate(near)]
        try:
            r = do()
        except (EngineError, SystemExit, KeyboardInterrupt):
            raise
        except (OSError, ValueError, SyntaxError, IndexError, struct.error, Image.DecompressionBombError) as e:
            import traceback
            at = traceback.extract_tb(e.__traceback__)[-1]
            raise EngineError(f"a file that cannot be worked on, or an answer nobody expected: {type(e).__name__}: {str(e)[:200]} ({Path(at.filename).name}:{at.lineno})") from None
        finally:
            hurt = [f for f, k, s in kept if not f.is_file() or (f.stat().st_size, f.stat().st_mtime_ns) != (s.st_size, s.st_mtime_ns)]
            for f, k, _ in kept:
                if f in hurt:
                    shutil.copy2(k, f)
        if hurt:
            raise EngineError(f"--out {to.name} would write over the source {hurt[0].name}: it was put back as it was. Give another --out")
    return r


def opened(o):
    """Every option written @file gets the words of that file: a file's name was once drawn into eight panels, and given to the voice as what its sample says."""
    for k, v in vars(o).items():
        if isinstance(v, str) and v.startswith("@") and k != "out":
            if not Path(v[1:]).is_file():
                raise EngineError(f"no text file: {v[1:]}")
            setattr(o, k, Path(v[1:]).read_text("utf-8").strip())


def other(do, o):
    """Runs a verb of another file under the same rules: files exist, no source is written over, text from @file."""
    given = [str(v) for k, v in vars(o).items() if k not in ("out", "files", "kind", "verb") and isinstance(v, str)]
    if lost := [f for f in o.files if not Path(f).is_file()]:
        raise EngineError(f"no such file: {lost[0]}")
    opened(o)
    o.out = o.out or mine(places.trial(o.kind, o.verb, o.files))
    to = Path(o.out).resolve()
    to.parent.mkdir(parents=True, exist_ok=True)
    src = [Path(f).resolve() for f in [*o.files, *named(o), *(g for g in given if len(g) < 260 and Path(g).is_file())]]
    for f, t in [(f, f.read_text("utf-8", "replace")) for f in src if f.suffix.lower() == ".json" and f.is_file() and f.stat().st_size < 2e6] + [(Path("x").resolve(), t) for t in (getattr(o, "text", None),) if isinstance(t, str) and t.lstrip()[:1] in ("{", "[")]:   # a list of layers or tracks names sources too
        src += [p for w in strings(t) if len(w) < 300 and "\n" not in w and FILE.search(w) for p in [(f.parent / w).resolve()] if p.is_file()]
    if any(f.parent == to.parent and (f.name.lower() == to.name.lower() or f.stem.lower() == to.name.lower()) for f in src):
        raise EngineError("--out would overwrite the source file")
    given = sources(o, src)   # before the work: a folder may be the one the results go to
    r = guarded(lambda: do(o), src, to)
    engine.seal(r.get("job"), r["files"], f"{o.kind}.{o.verb}", given)
    print(*r["files"], *r.get("say", []), sep="\n")
    if "seconds" in r:
        print(f"job {r['job']}: {r['seconds']} s, peak {r['peak_mb']} MB")
    return int(r.get("exit", 0))   # a check says 1


def upright(o, d):
    """A phone stores a photo lying down with a mark "turn me". ComfyUI obeys the mark, its size does not tell: every crop went wrong. So the job gets a turned copy."""
    from PIL import Image, ImageOps
    def right(f):
        if not f or Path(f).suffix.lower() not in (".jpg", ".jpeg", ".png", ".webp", ".tif", ".tiff"):
            return f
        try:
            with Image.open(f) as im:
                if im.getexif().get(0x112, 1) in (0, 1):
                    return f
                t = Path(d) / f"{len(list(Path(d).iterdir()))}-{Path(f).stem}.png"
                ImageOps.exif_transpose(im).save(t)
                return str(t)
        except (OSError, SyntaxError, ValueError, Image.DecompressionBombError):   # not a picture, or a broken or giant one: the verb says so in its own words
            return f
    o.files = [right(f) for f in o.files]
    for k in ("mask", "ref_mask", "first", "last", "ref"):
        if isinstance(getattr(o, k, None), str):
            setattr(o, k, right(getattr(o, k)))
    if o.kind == "image" and isinstance(o.to, str):
        o.to = right(o.to)


def main(a):
    """Its result gets a name of its own (place.hold), given back at the end."""
    HELD.clear()
    try:
        return work(a)
    finally:
        for f in HELD:
            places.hold(f, False)


HELD = []


def mine(f):
    HELD.append(str(f))
    return str(f)


def work(a):
    if any(x in ("--help", "-h") and not a[max(0, i - 1)].startswith("--") or x == "--help" == a[0] for i, x in enumerate(a)):   # not the words of --text
        x = elsewhere(a)
        print(f"media.py {a[0]} {a[1]} {x[1]}     {x[2]}" if x else f"media.py {a[0]} {a[1]}{t}" if len(a) > 1 and (t := helps(a[0], a[1])) else __doc__)
        return 0
    if len(a) < 2:
        print(verbs(a[0]) if a and a[0] in MORE else __doc__)
        return 2
    if len(a) == 2 and (re.match(r"[^\[]", x[1].strip()) if (x := elsewhere(a)) else helps(*a)):   # the bare verb: how it is used; one that needs no words runs
        print(f"media.py {a[0]} {a[1]} {x[1]}     {x[2]}" if x else f"media.py {a[0]} {a[1]}{helps(*a)}")
        return 2
    if "--goes" in a:
        a = placed(a)
        mine(a[a.index("--out") + 1])
    x = elsewhere(a)
    o = own(x, a) if x else parser().parse_intermixed_args(a)
    engine.WAIT = o.wait
    if x:
        return other(x[0], o)
    if bad := ready(a):
        raise EngineError("; ".join(bad))
    o.end = float(o.to) if o.verb == "trim" and o.to else None
    if o.size and not re.fullmatch(r"[1-9]\d*x[1-9]\d*", o.size):
        raise EngineError(f"--size is written 864x480, not {o.size}")
    for f in [*o.files, *filter(None, (o.ref, o.audio, o.srt, o.mask, o.first, o.last, o.abc, o.ref_mask, o.guide)), *(f for _, f in says(o))]:
        if not Path(f).is_file():
            raise EngineError(f"no such file: {f}")
    opened(o)
    if o.kind in ("image", "audio", "video") and o.verb != "make" and not o.files:
        raise SystemExit("which file?")
    o.out = o.out or mine(places.trial(o.kind, o.verb, o.files))
    Path(o.out).parent.mkdir(parents=True, exist_ok=True)
    src = [Path(f).resolve() for f in [*o.files, *named(o), *(f for _, f in says(o))]]
    more = [".mix.wav", *(f"-{n}.flac" for n in ("karaoke", *STEMS))] if (o.kind, o.verb) == ("audio", "stems") else ["-guide.mp4", ".guide.mp4"] if o.guide else []
    if any(str(Path(o.out + e).resolve()).lower() in {str(f).lower() for f in src} for e in ("", ".png", ".mp4", ".wav", ".flac", ".mp3", *more)):
        raise EngineError("--out would overwrite the source file")
    given = sources(o, src)
    with tempfile.TemporaryDirectory(prefix="upright-", ignore_cleanup_errors=True) as d:
        upright(o, d)
        r = guarded(lambda: {"image": image, "voice": voice, "sfx": sfx, "song": song, "audio": audio, "video": video}[o.kind](o), src, Path(o.out).resolve())
    engine.seal(r.get("job"), r["files"], f"{o.kind}.{o.verb}", given)
    print(*r["files"], *r.get("say", []), sep="\n")
    if "seconds" in r:
        print(f"job {r['job']}: {r['seconds']} s, peak {r['peak_mb']} MB")
    return 0


if __name__ == "__main__":
    try:
        import owner
        sys.exit(main(owner.enter("media.py", sys.argv[1:])))
    except engine.Busy as e:
        print("BUSY:", e)
        sys.exit(3)
    except No as e:
        import learn
        learn.refused(e)
        sys.exit(1)
    except EngineError as e:
        import learn
        learn.refused(e, "FAILED")
        sys.exit(1)
