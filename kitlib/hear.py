"""hear: speech to text with word times, local Whisper large-v3-turbo. Run with ComfyUI's Python; media.hear() does that.
Usage: python -X utf8 hear.py <audio or video> [--language en] [--pieces]   last line = JSON {text, words: [[from, to, word]]}
--pieces: in overlapping parts of 15 s, for songs: with a long intro the listener gets stuck on it and loses the first verse.
Exit codes: 0 ok, 1 failed, 2 usage, 3 GPU busy."""
import json, subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import engine   # noqa: E402


PIECE, LAP = 15, 3   # seconds


def main(f, language=None, pieces=False):
    import numpy as np, torch
    from transformers import pipeline
    raw = subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-i", f, "-vn", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True).stdout
    a = np.frombuffer(raw, np.float32)
    if a.size < 1600 or np.abs(a).max() < 1e-4:
        return {"text": "", "words": []}
    d = next((engine.BASE / "models/audio_encoders/models--openai--whisper-large-v3-turbo/snapshots").iterdir())
    p = pipeline("automatic-speech-recognition", model=str(d), dtype=torch.float16, device=0)
    loose = {"temperature": (0.0, 0.2, 0.4, 0.6, 0.8), "compression_ratio_threshold": 1.35, "logprob_threshold": -1.0, "condition_on_prev_tokens": False, **({"language": language} if language else {})}   # Whisper's own remedy for a stretch it repeats for ever
    cap = lambda n: min(440, int(40 + 40 * n / 16000))   # no speech needs more: a syllable repeated for ever cost a minute for 2 s of sound
    if pieces:
        torch.manual_seed(0)
        out, hop, sec = [], PIECE - LAP, a.size / 16000
        for k in range(max(1, int(np.ceil((sec - LAP) / hop)))):
            s = k * hop
            x = a[s * 16000:(s + PIECE) * 16000]
            if x.size < 1600 or np.abs(x).max() < 1e-4:
                continue
            lo, hi = s + (LAP / 2 if k else -1), s + PIECE - LAP / 2 if s + PIECE < sec else sec + 1   # each word belongs to the part where it is not at the edge
            for c in p({"raw": x.copy(), "sampling_rate": 16000}, return_timestamps="word", generate_kwargs={**loose, "max_new_tokens": cap(x.size)})["chunks"]:
                b, e = c["timestamp"][0] + s, (c["timestamp"][1] or x.size / 16000) + s
                if lo <= (b + e) / 2 < hi:
                    out.append([round(b, 2), round(e, 2), c["text"].strip()])
        return {"text": " ".join(w[2] for w in out), "words": out}
    r = p({"raw": a.copy(), "sampling_rate": 16000}, return_timestamps="word", generate_kwargs={**loose, "compression_ratio_threshold": 2.4, "max_new_tokens": cap(a.size)} if a.size <= 30 * 16000 else {"language": language} if language else {})
    end = round(a.size / 16000, 2)
    return {"text": r["text"].strip(), "words": [[round(c["timestamp"][0], 2), round(c["timestamp"][1] or end, 2), c["text"].strip()] for c in r["chunks"]]}


if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1].startswith("-"):
        print(__doc__)
        sys.exit(2)
    if not Path(sys.argv[1]).is_file():
        sys.exit(f"no file {sys.argv[1]}")
    if Path(sys.executable).resolve() != Path(engine.PY).resolve() and Path(engine.PY).is_file():   # torch lives in ComfyUI's Python only
        sys.exit(subprocess.run([str(engine.PY), "-X", "utf8", *sys.argv]).returncode)
    try:
        with engine.gpu(wait=1200):
            r = main(sys.argv[1], sys.argv[sys.argv.index("--language") + 1] if "--language" in sys.argv else None, "--pieces" in sys.argv)
        print(json.dumps(r, ensure_ascii=False))
    except engine.Busy as e:
        print(e, file=sys.stderr)
        sys.exit(3)
