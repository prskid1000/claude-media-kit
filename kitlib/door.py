"""door: the guard's front door. Starts studio.py hook guard; when that cannot even be loaded, no shell command passes.
Usage: python -X utf8 door.py     called by settings.json before each tool call, the call as JSON on the standard input
Read, Write and Edit stay free then, to repair the script it names.
Files: reads and writes nothing itself.
Exit codes: 0 may run, 2 blocked."""
import io, re, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))


def main():
    raw = sys.stdin.buffer.read()
    call, sys.stdin = raw.decode("utf-8", "replace"), io.TextIOWrapper(io.BytesIO(raw), "utf-8")   # the guard reads the bytes
    sys.argv[1:] = ["hook", "guard"]
    try:
        import studio
        return studio.main(sys.argv[1:]) or 0
    except SystemExit as e:
        if e.code in (0, 2, None):
            return e.code or 0
        why = f"exit {e.code}"
    except BaseException as x:   # noqa: BLE001  whatever breaks, the door stays shut
        why = f"{type(x).__name__}: {x}"
    if not re.search(r'"tool_name"\s*:\s*"(Bash|PowerShell)"', call):
        return 0
    print(f"BLOCKED by the media kit: its guard cannot start ({why}). Repair that script with Read and Edit.", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
