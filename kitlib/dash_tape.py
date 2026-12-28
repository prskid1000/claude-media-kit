"""dash_tape: the last hour of forming pictures, in memory only, for the dashboard's stage (dash_live.js plays it back).
Usage: python -X utf8 dash_tape.py     prints this. In code: t = Tape(); t.look(state) takes the newest .state/preview.jpg when it changed; t.trim(free GB); t.dump(file), t.load(file) hand all over when the page starts itself again.
Files: reads .state/preview.jpg and preview.json (written by engine.Look); writes nothing. Exit codes: 2 usage."""
import json, sys, threading, time, zlib

HOUR, CAP = 3600, 300e6


class Tape:
    def __init__(self):
        self.pics, self.size, self.n, self.seen, self.sum, self.lock = {}, 0, 0, None, None, threading.Lock()   # {number: (what is known, JPEG)}, oldest first

    def look(self, state):
        """Takes the newest picture, once. True when there was a new one."""
        try:
            f = state / "preview.json"
            s = f.stat().st_mtime_ns
            if s == self.seen:
                return False
            x, b = json.loads(f.read_bytes()), (state / "preview.jpg").read_bytes()
            total = zlib.crc32(b)
            if x.get("sum", total) != total:   # a newer picture came in between: its own words follow at once
                return False
            self.seen = s
            if total == self.sum or time.time() - x["at"] > HOUR or not b.startswith(b"\xff\xd8"):
                return False
            self.sum = total
            return self.add({k: x.get(k) for k in ("at", "step", "of", "tag", "pid")}, b)
        except (OSError, ValueError, KeyError, TypeError, AttributeError):
            return False   # half written or damaged: the next look

    def add(self, x, b):
        with self.lock:
            self.n += 1
            self.pics[self.n] = x, b
            self.size += len(b)
        return True

    def trim(self, free=99.0, now=None):
        """Oldest out first: after an hour, and over the cap, which shrinks when the PC runs short of memory."""
        cap = CAP * min(1, max(.1, free / 8))
        with self.lock:
            while self.pics and (self.size > cap or (now or time.time()) - next(iter(self.pics.values()))[0]["at"] > HOUR):
                self.size -= len(self.pics.pop(next(iter(self.pics)))[1])

    def list(self):
        with self.lock:
            return [{"n": n, **x} for n, (x, _) in self.pics.items()]

    def get(self, n):
        return (self.pics.get(n) or (0, None))[1]

    def dump(self, h):
        with self.lock:
            h.write(json.dumps([[n, x, len(b)] for n, (x, b) in self.pics.items()]).encode() + b"\n")
            for _, b in self.pics.values():
                h.write(b)

    def load(self, h):
        for n, x, size in json.loads(h.readline() or b"[]"):
            b = h.read(size)
            if len(b) < size:
                break
            self.add(x, b)
            self.pics[n] = self.pics.pop(self.n)   # the numbers stay: an open page asks for them
            self.n, self.sum = n, zlib.crc32(b)


if __name__ == "__main__":
    print(__doc__)
    sys.exit(2)
