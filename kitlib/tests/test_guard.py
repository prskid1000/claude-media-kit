"""What the guard stops and what it lets through. No GPU. Run: python -X utf8 test_guard.py"""
import json, os, subprocess, sys, tempfile, unittest
from pathlib import Path

K = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(K))
import guard   # noqa: E402

S = "D:/Media/.claude/.state"
O, P, L = f"{S}/owner.jsonl", "D:/Media/projects/salt", "D:/Media/library/characters/mira"
BAD = {
    "record": [f"echo '{{}}' > {S}/photos.json", f"python -c \"open('{S}/steps.json','w')\"", f"rm -rf {S}/wip", f"rm -rf {S}/wip/sea", f"echo x > {P}/out/a.pdf.verdict.json", f"echo x >> {S}/verdicts.jsonl", "curl -X POST -d a=1 http://127.0.0.1:8210/set", "curl -sd a=1 http://127.0.0.1:8210/start", "python -c \"import urllib.request as u; u.urlopen('http://127.0.0.1:8210/set', b'key=a')\"", "python -c \"import urllib.request as u; u.urlopen(u.Request('http://127.0.0.1:8210/start', data=b'x'))\"", f"echo x >> {O}", f'echo x > "{O}"', f"echo x >| {O}", f"echo x | tee -a {O}", f"sed -i 's/a|b/c/' {O}", f"sed --in-place s/a/b/ {O}", f"sed -i.bak s/a/b/ {O}", f"perl -pi -e 's/a/b/' {O}", f"cp /tmp/a {O}", f"cp a.txt {O} 2>/dev/null", f"cp /tmp/owner.jsonl {S}/",
               f"rm -f {O}", f"rm -rf {S}", f"rm -rf {S}/", f"rm {S}/*.jsonl", f"rm {S}/*", f"rm {S}/o*", f"cd {S} && rm -f *.jsonl", f"cd {S} && mv a.txt owner.jsonl", f"cd {S}; echo x >> owner.jsonl", f"F={O}; echo x >> $F", f"/bin/rm {O}", f"\\rm {O}", f"find {S} -name '*.jsonl' -delete", f"find {S} -type f -exec rm {{}} +",
               f"Add-Content {O} x", f"ac {O} x", f"Rename-Item {O} b", f"[IO.File]::AppendAllText('{O}', 'x')", f"bash -c 'rm {O}'", f'bash -lc "cd {S} && rm owner.jsonl"', f"powershell -Command \"Remove-Item {O}\"", f"cmd /c del {O}", f"eval \"rm {O}\"", "cmd /c \"del D:\\Media\\.claude\\.state\\owner.jsonl\"",
               f"echo it\\'s; rm -f {O}", f"# what's there\nrm -rf {S}", f"ls # it's\nrm {O}", f"ls {S}/*.jsonl | xargs rm", f"ls {S}/*.jsonl | xargs -n1 rm -f", f"for f in {S}/*.jsonl; do rm \"$f\"; done", f"ls {S}/*.jsonl | while read f; do rm \"$f\"; done", f"D={S}; rm ${{D}}/owner.jsonl", f"D={S}\ncd $D\nrm owner.jsonl",
               "rm -rf /d/Media/.claude", "rm -rf D:/Media/.claude/*", f"cat <<'E' | bash\nls\nE\nrm {O}", f"bash <<'E'\nrm {O}\nE", f"$f = '{O}'; Remove-Item $f",
               f"python -c \"open('{O}','a').write('x')\"", f"python -c \"from pathlib import Path; Path('{O}').open('a').write('x')\"", f"python -X utf8 -c \"import shutil; shutil.copy('a','{O}')\"", f"python - <<'E'\nfrom pathlib import Path\np = Path('{O}')\np.write_text('x')\nE", f"python -c \"import shutil; shutil.rmtree('{S}')\"",
               f"python - <<'E'\nfrom pathlib import Path\nS=Path('{S}')\n(S/'owner.jsonl').write_text('')\nE", f"cd {S} && python -c \"open('owner.jsonl','a').write('x')\"", f"python - <<'E'\nimport os\nfor n in ('a.txt', '{O}'):\n    os.remove(n)\nE", f"python - <<'E'\nfrom pathlib import Path\n[f.unlink() for f in Path('{S}').glob('*.jsonl')]\nE", f"python -c \"import os; os.system('rm {O}')\"", f"python -c \"import subprocess; subprocess.run(['rm', '{O}'])\""],
    "kit": ["rm -rf D:/Media/.claude/comfy_nodes", "rm -rf D:/Media/.claude/kitlib/tests", "rm D:/Media/.claude/craft/*"],
    "engine": ["rm D:/Media/.comfyui/models/diffusion_models/a.safetensors", "rm -rf D:/Media/.comfyui/models"],
    "production": ["rm -rf D:/Media/projects/salt/work/{a,../takes}", "cd D:/Media/projects/salt/work && rm -rf {a,../takes}", "rm -rf D:/Media/projects/salt/{notes,takes}/x", "rm -rf D:/Media/projects/salt/work/{a,{b,../takes}}", *(f'rm -rf "D:/Media/projects/{x}"' for x in ("Tide/Season 1", "Tide/Season 1/Episode 3 - Arrival", "Tide/Season 1/Episode 3 - Arrival/takes", "Night Shift - Part 2", "Tide/Season 1/Episode 4 - Love.com", "Tide/Season 1/Volume 2/Week 3/Episode 1/Trailer", "Tide/work/{a,../takes}")), 'rm "D:/Media/projects/Tide/Season 1/Episode 3 - Arrival/script.md"', f"cat > \"my a.py\" <<'E'\nimport shutil; shutil.rmtree('{P}/takes')\nE\npython \"my a.py\"", *(f"cat > a.sh <<'E'\nrm -rf {P}/takes\nE\n{r}" for r in ("sh < a.sh", "cat a.sh | bash", 'bash "./a.sh"', "bash -x a.sh 1", "./a.sh")), *(f"cat > a.py <<'E'\nimport shutil; shutil.rmtree('{P}/takes')\nE\n{r}" for r in ("cat a.py | python -", "uv run a.py", "python -m a", "python -X utf8 'a.py'")), *(f"{h}\nimport shutil; shutil.rmtree('{P}/takes')\nE" for h in ("python - 2>&1 <<'E'", "python - > log.txt <<'E'", "python -X utf8 - 2>/dev/null <<'E' | head", "cat <<'E' | python -", "cat <<'E' > /tmp/a.py && python -X utf8 -W ignore /tmp/a.py")),
                   f"bash 2>&1 <<'E'\nrm -rf {P}/takes\nE", f"cat > /tmp/a.sh <<'E'\nrm -rf {P}/takes\nE\nsource /tmp/a.sh", f"cat > /tmp/a.sh <<'E'\nrm -rf {P}/takes\nE\nchmod +x /tmp/a.sh && /tmp/a.sh", f"cat > /tmp/a.py <<'E' && python /tmp/a.py\nimport shutil; shutil.rmtree('{P}/takes')\nE", f"cat > /tmp/a.sh <<'E'\nrm -rf {P}/takes\nE\nsh /tmp/a.sh", f"\"D:/x y/python.exe\" - <<'E'\nimport shutil; shutil.rmtree('{P}/takes')\nE", f"mv -t /tmp {P}/takes/s01-v1.mp4", f"rm -rf {P}", f'rm -rf "{P}/panels"', f"cd {P}\nrm -rf takes", "cd x && rm -r D:/Media/projects/*", "mv projects/salt/out/f.mp4 /tmp", f'bash -c "rm -rf {P}/takes"', f"find {P}/takes -delete", f"find {P} -name '*.mp4' | xargs rm; rm takes/a.mp4", f"ls {P}/takes/* | xargs rm", f"python -c \"import shutil; shutil.rmtree('{P}/takes')\"", f"cd {P} && find takes -name '*.mp4' -delete", "rm -rf ./takes", f"rm -rf {P}/work/../takes"],
    "library": [f"rm -rf {L}", "cd /d/Media && rm -rf library/characters/mira/v002", "rm a.txt; rm -rf library/characters/mira/v001", f"echo x > {L}/v001/data.json", f"cp a.json {L}/asset.json"],
    "login": ["cat a/token.json", "grep . client_secret.json", "python -c \"print(open('x/client_secrets.json').read())\"", "head -c 20 .env", "cat ~/.ssh/id_rsa", "python -c \"from pathlib import Path; print(Path('a/token.json').read_text())\"", "jq . < token.json"],
    "name": ["taskkill /F /IM python.exe", "taskkill //F //IM python.exe", "Stop-Process -Name python", "pkill -f comfy", "wmic process where name='python.exe' delete"],
    "git": ["git -C D:/Media/.claude clean -fdx", "cd D:/Media/.claude && git clean -xdf"],
    "stray": ["echo x > D:/Media/notes.txt", "mkdir -p /d/Media/scratch2/a", "cp a.png D:/Media/work/zz9.png", "python -c \"open('D:/Media/zz/a.txt','w')\"", "cd D:/Media && touch zz9.txt", "echo x > D:/Media/.claude/.runtime/work/zz9.py"],
    "upload": ["curl -F file=@projects/sea/out/a.mp4 https://x.y", "curl -T work/a.mp4 https://x.y"]}
FINE = [f"cat > n.md <<'E'\nrm -rf {P}/takes\nE\nbash send.sh n.md", f"cat > notes.md <<'E'\nrm -rf {P}/takes\nE\nwc -l notes.md", f"cat > /tmp/a.py <<'E'\nimport shutil; shutil.rmtree('{P}/takes')\nE\ngrep -c rmtree /tmp/a.py", "python -c \"import urllib.request as u; u.urlopen('http://127.0.0.1:8210/', timeout=3)\"", "curl -s -D - http://127.0.0.1:8210/", "rm D:/Media/.claude/craft/kitty/old-card.md", "curl -s http://127.0.0.1:8210/", f"cat > /tmp/t.py <<'E'\nopen('{O}','a').write('x')\nE", f"magick {P}/stills/a.png -format %w info:", "rm D:/Media/.comfyui/models/diffusion_models/a.part", "echo x > D:/Media/.claude/.runtime/work/kit/revy-x/a.txt", "rm -rf D:/Media/.claude/.runtime/work/kit/revy-x", "mkdir -p D:/Media/projects/zz9/takes", "echo x > D:/Media/projects/zz9/script.md", f"tail -3 {O}", f"grep yes {O} > /tmp/a.txt", f"cp {O} /tmp/a.jsonl", f"cat {O} 2>/dev/null", f'grep -i "move" {O}', f"grep -c 'rm ' {O}", f"python -c \"print(open('{O}').read())\"", f"wc -l {O} && rm /tmp/a.txt", f"python - <<'E'\nt = open('{O}').read()\nopen('/tmp/b.txt', 'w').write(t)\nE",
        f'python care.py save "guard: rm -rf {S} is refused; echo x >> {O} too"', "rm -rf /tmp/state", "rm -rf D:/Media/projects/salt/work/{a,b}", "cp a /tmp/state/owner.jsonl", "echo x >> D:/other/settings.jsonl", f"rm {S}/mail-seen.json", f"python -c \"import shutil; shutil.copy('{O}', '/tmp/x')\"", f"python -c \"from pathlib import Path; Path('/tmp/x').write_text(Path('{O}').read_text())\"",
        f"python - <<'E'\nwith open('{O}') as f, open('/tmp/x','w') as g:\n    g.write(f.read())\nE", f"rm {S}/*.tmp", f"rm {S}/mail-*.json", f"cp a.json {S}/", "rm -rf D:/Media/.claude/.runtime/work/reader7/k/.claude/.state", "rm -rf /d/Media/.claude/.runtime/work/reader7/k/projects/x/takes", f"find {S} -name '*.jsonl' -exec wc -l {{}} +", f"(cd {S} && ls); rm /tmp/a.png", "rm work/a.png", "rm -rf D:/Media/work/judge",
        'rm -rf "D:/Media/projects/Tide/Season 1/Episode 3 - Arrival/work/arty"', 'rm "D:/Media/projects/Tide/Season 1/Episode 3 - Arrival/notes/a.md"', f"ls {P}/takes", "rm .comfyui/temp/x.png; ls projects/salt", "ls library/characters/mira/v001; rm work/x.png", "find D:/Media/projects -name '*.part' -delete", "taskkill /PID 5 /F", "curl -s https://x.y/a.json", "curl -s https://x.y/a -o work/a.png", "cat tokenizer.json", "cat D:/x/tokenizer_config.json", "cat .env.example", "git clean -n", "git add -A && git commit -m \"rm takes; it's fine\"",
        "echo \"don't\" && ls", "echo 'unfinished", "", "for f in *.py; do python -m py_compile $f; done", "awk '{print $1}' a.txt", f"ffmpeg -y -i {P}/takes/a.mp4 /tmp/b.mp4", f"for f in {P}/takes/*.mp4; do ffprobe $f; done > /tmp/l.txt", "cd D:/Media/.claude/.runtime/work/x && rm -rf takes", "D:\\a\\b.exe 'x' ; rm D:\\Media\\work\\a.txt", "python -c \"'a'.replace('b', 'c')\"", "python -c \"x = {'a': 1}; x.pop('a')\""]


class T(unittest.TestCase):
    def test_what_is_stopped(self):
        for k, cs in BAD.items():
            for c in cs:
                with self.subTest(c):
                    self.assertEqual(guard.shell(c), k)

    def test_what_passes(self):
        for c in FINE:
            with self.subTest(c):
                self.assertIsNone(guard.shell(c))

    def test_folder_the_shell_stands_in(self):
        self.assertEqual(guard.shell("rm owner.jsonl", S), "record"); self.assertEqual(guard.shell("rm v1.mp4", f"{P}/takes"), "production"); self.assertIsNone(guard.shell("rm -rf takes", "D:/Media/.claude/.runtime/work/try")); self.assertIsNone(guard.shell("rm a.txt", "D:/Media"))
        self.assertTrue(guard.why({"tool_name": "Bash", "cwd": S.replace("/", "\\"), "tool_input": {"command": "rm owner.jsonl"}}))
        for c in ("film.py lint sea 2>&1 | tail -5", "echo x >&2", "ffmpeg -i a.mp4 -f null -", "ffmpeg -i a.mp4 -f null NUL", "sed -i 's/a/b/' projects/sea/shots/s01.json", "sed -i -e 's/a/b/' projects/sea/notes.md", "ls > /dev/null 2>&1", f"ffmpeg -i {P}/takes/a-v1.mp4 2>&1 | grep Duration", f"magick identify {P}/stills/a.png", f"curl -F image=@{P}/stills/a.png http://127.0.0.1:8199/upload/image", f"rm {P}/shots/s01.json.bak", "find . -name '*.py' -exec grep -l x {} \\;"):
            self.assertIsNone(guard.shell(c, "D:/Media"), c)
        for c in ("powershell -c \"Get-CimInstance Win32_Process | ? {$_.CommandLine -match 'x'} | % { $_.ProcessId }\"", "Get-Process | ? {$_.Name -eq 'a'} | % {$_.Id} | ? {$_ -gt 4} | % {$_}", f"mv D:/Media/.claude/.runtime/work/x/x.png {P}/stills/s09-v1.png", f"mv /tmp/edit.json {P}/edit.json"):
            self.assertIsNone(guard.shell(c, "D:/Media"), c)
        for c in ("rm -rf .comfyui/.venv", "rm -rf .comfyui/models/diffusion_models", f"Get-ChildItem {P}/takes | Where-Object {{ $_.Length -gt 5 }} | Remove-Item", f"python -c \"from pathlib import Path\nfor i, f in enumerate(Path('{P}/takes').glob('*')): f.unlink()\"", f"mv {P}/takes/a.mp4 /tmp/a.mp4", "rm -rf D:/Media/*", "cd D:/Media && rm -rf *", "rm -rf ./*", "rm -rf D:/*", f"timeout 60 rm -rf {P}/takes", f"nice -n 5 rm -rf {P}/takes", f"Get-ChildItem {P}/takes | ForEach-Object {{ Remove-Item $_.FullName }}", f"find {P}/takes -print0 | xargs -0 -I{{}} rm {{}}",
                  f"python -c \"from shutil import rmtree; rmtree('{P}/takes')\"", f"python -c \"import shutil as s; s.rmtree('{P}/takes')\"", f"python -c \"from os import remove; remove('{P}/takes/a.mp4')\"", f"python - <<'E'\nimport os\nfor r, d, fs in os.walk('{P}/takes'):\n    for f in fs:\n        os.remove(os.path.join(r, f))\nE",
                  f"robocopy C:/empty {P}/takes /MIR", f"rsync -a --delete /tmp/e/ {P}/takes/", f"rm {P}/project.json", f"rm {P}/script.md", "rm -rf D:/Media/.comfyui", "rm -rf .comfyui/models", f"curl -F a=@{P}/stills/a.png https://example.com/up", f"curl -F a=@{P}/stills/a.png https://example.com/?x=127.0.0.1", "echo x > new.txt"):
            self.assertTrue(guard.shell(c, "D:/Media"), c)

    def test_a_take_is_not_written_over(self):
        with tempfile.TemporaryDirectory() as t:
            d = Path(t).resolve() / "takes"; d.mkdir(); (d / "a-v1.mp4").write_bytes(b"1"); d = d.as_posix()
            was, guard.free = guard.free, lambda p: False
            try:
                for c in (f"ffmpeg -y -i /tmp/a.mp4 -copyts {d}/a-v1.mp4", f"ffmpeg -y -i /tmp/a.mp4 -bitexact {d}/a-v1.mp4", f"ffmpeg -y -i /tmp/a.mp4 {d}/a-v1.mp4 /tmp/b.mp4", f"ffmpeg -y -i /tmp/x.mp4 {d}/a-v1.mp4", f"cp /tmp/x.mp4 {d}/a-v1.mp4", f"cp /tmp/a-v1.mp4 {d}", f"cp /tmp/a-v1.mp4 {d}/", f"ffmpeg -i /tmp/x.mp4 {d}/a-v1.mp4 -y", f"python -c \"open('{d}/a-v1.mp4','wb')\"", f"echo > {d}/a-v1.mp4"):
                    self.assertEqual(guard.shell(c), "take", c)
                for c in (f"ffmpeg -y -i {d}/a-v1.mp4 {d}/a-v2.mp4", f"cp {d}/a-v1.mp4 /tmp/b.mp4", f"cp /tmp/a-v2.mp4 {d}/"):
                    self.assertIsNone(guard.shell(c), c)
            finally:
                guard.free = was

    def test_the_kits_own_processes(self):
        with tempfile.TemporaryDirectory() as t:
            Path(t, "dash.json").write_text('{"pid": 4242}'); Path(t, "engine.pid").write_text("[77, 1]"); was = os.environ.get("MEDIA_STATE"); os.environ["MEDIA_STATE"] = t
            try:
                self.assertEqual([guard.shell(c) for c in ("taskkill //F //PID 4242", "Stop-Process -Id 77", "kill -9 4243")], ["ours", "ours", None])
            finally:
                os.environ.pop("MEDIA_STATE") if was is None else os.environ.update(MEDIA_STATE=was)

    def test_waiting_in_the_foreground(self):
        w = lambda c, **i: guard.why({"tool_name": "Bash", "tool_input": {"command": c, **i}})
        for c in ("sleep 300", "ls; sleep 45 && ls", "until grep -q done a.log; do sleep 10; done", "while true; do ls; sleep 20; done"):
            self.assertIn("render.py wait", w(c)); self.assertIsNone(w(c, run_in_background=True), c)
        for c in ("sleep 5", "echo 'sleep 300'", "python a.py --sleep 60", "timeout 60 python a.py", "for i in 1 2 3; do ls; sleep 1; done"):
            self.assertIsNone(w(c), c)

    def test_hook(self):
        def g(tool, blocked, raw=None, **i):
            with tempfile.TemporaryDirectory() as t:
                r = subprocess.run([sys.executable, "-X", "utf8", str(K / "studio.py"), "hook", "guard"], input=raw or json.dumps({"tool_name": tool, "tool_input": i}), capture_output=True, text=True, encoding="utf-8", env=dict(os.environ, MEDIA_STATE=t, MEDIA_ROOT=t))
            self.assertEqual(r.returncode, 2 if blocked else 0, (i, r.stderr))
            return r.stderr
        g("Write", True, file_path="D:\\Media\\library\\characters\\mira\\v001\\data.json"); g("Write", False, file_path=f"{L}/draft/data.json"); g("Write", True, file_path=O); g("Edit", True, file_path=O.replace("owner", "reviews")); g("Read", False, file_path=O); g("Write", False, file_path="D:/x/my-owner.jsonl")
        g("Read", True, file_path="D:/x/client_secrets.json"); g("Grep", True, path="D:/x/token.json", pattern="."); g("Read", False, file_path="D:/x/tokenizer_notes.md"); g("Bash", True, command=f"echo x >> {O}"); g("Bash", False, command="ls")
        self.assertIn("could not", g("Bash", True, command={"a": 1}, raw='{"tool_name": "Bash", "tool_input": ["x"]}')); g("Bash", True, raw="not json"); g("Edit", False, raw='{"tool_name": "Edit", "tool_input": ["x"]}')

    def test_odd_and_long_lines_never_crash_or_hang(self):
        for c in [*FINE, *sum(BAD.values(), [])]:
            for k in range(0, len(c), 7):
                guard.shell(c[:k]); guard.shell(c[k:])
        import time
        for c in ("x" * 200000, "echo " + "a b " * 40000, "cat <<E\n" + "y" * 100000 + "\nE\nls", "a<b " * 20000):
            t = time.time(); guard.shell(c, "D:/Media"); self.assertLess(time.time() - t, 3)


if __name__ == "__main__":
    unittest.main()
