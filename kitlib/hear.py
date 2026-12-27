"""hear: speech to text with word times, local Whisper large-v3-turbo. Run with ComfyUI's Python; media.hear() does that.
Usage: <venv python> -X utf8 hear.py <audio or video> [--language en]   last line = JSON {text, words: [[from, to, word]]}
Exit codes: 0 ok, 1 failed, 3 GPU busy."""
import json, subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import engine   # noqa: E402


def main(f, language=None):
    import numpy as np, torch
    from transformers import pipeline
    raw = subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-i", f, "-vn", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True).stdout
    a = np.frombuffer(raw, np.float32)
    if a.size < 1600 or np.abs(a).max() < 1e-4:
        return {"text": "", "words": []}
    d = next((engine.BASE / "models/audio_encoders/models--openai--whisper-large-v3-turbo/snapshots").iterdir())
    p = pipeline("automatic-speech-recognition", model=str(d), dtype=torch.float16, device=0)
    r = p({"raw": a.copy(), "sampling_rate": 16000}, return_timestamps="word", generate_kwargs={"language": language} if language else {})
    end = round(a.size / 16000, 2)
    return {"text": r["text"].strip(), "words": [[round(c["timestamp"][0], 2), round(c["timestamp"][1] or end, 2), c["text"].strip()] for c in r["chunks"]]}


if __name__ == "__main__":
    try:
        with engine.gpu(wait=1200):
            r = main(sys.argv[1], sys.argv[sys.argv.index("--language") + 1] if "--language" in sys.argv else None)
        print(json.dumps(r, ensure_ascii=False))
    except engine.Busy as e:
        print(e, file=sys.stderr)
        sys.exit(3)
