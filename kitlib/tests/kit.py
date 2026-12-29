"""kit: the ground of tests that load the scripts themselves: a throwaway copy of the kit and an empty MEDIA_ROOT. Never touches D:/Media itself.
Usage: imported by test_care, test_claims, test_records, test_queue, test_cost."""
import os, shutil, subprocess, sys, tempfile
from pathlib import Path

FROM = Path(__file__).resolve().parents[2]
TMP = tempfile.TemporaryDirectory(prefix="kit-port-", ignore_cleanup_errors=True)
R = Path(TMP.name).resolve()
K, S = R / ".claude" / "kitlib", R / ".claude" / ".state"
shutil.copytree(FROM, R / ".claude", ignore=shutil.ignore_patterns(".git", ".state", ".runtime", "research", "__pycache__"))
for d in (S / "queue", R / "projects", R / "library", R / "comfy"):
    d.mkdir(parents=True)
os.environ.update(MEDIA_ROOT=str(R), MEDIA_STATE=str(S), MEDIA_KIT=str(R / ".claude"), MEDIA_COMFY=str(R / "comfy"), MEDIA_PORT="1", MEDIA_PROJECT="", MEDIA_BATTERY="", CLAUDE_CODE_SESSION_ID="", PYTHONIOENCODING="utf-8", PYTHONDONTWRITEBYTECODE="1")
sys.path.insert(0, str(K))


def go(t, script, *a, code=0):
    """Runs a script as the crew does and checks its exit code."""
    r = subprocess.run([sys.executable, "-X", "utf8", str(K / script), *map(str, a)], capture_output=True, text=True, encoding="utf-8", input="{}")
    t.assertEqual(r.returncode, code, r.stdout + r.stderr)
    return r.stdout + r.stderr


def empty():
    for d in (S, R / "projects"):
        shutil.rmtree(d, ignore_errors=True)
        d.mkdir(parents=True, exist_ok=True)
    (S / "queue").mkdir()
