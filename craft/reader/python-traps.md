---
id: reader/python-traps
roles: reader, keeper
formats: all
steps: review
when: You read changed Python lines of the kit
gist: Know the few places where Python stays quiet and goes on with a wrong value; look at each of them in the changed lines.
words: python, except, exception, nan, encoding, utf-8, path, subprocess, shell, assert, none, round, pickle, thread, finally, silent
see: reader/look-for, reader/risk, reader/repair-review, reader/bad-inputs
---
## Do
| Look for | What goes wrong | Want |
|---|---|---|
| `except` without a type, `Exception`, `pass`, return None | fault becomes "nothing there"; without a type it also eats Ctrl+C | the exact error, a word about it, `raise ... from e` |
| `return`, `break` in `finally` | swallows the error on its way | only cleaning there; better `with` |
| `assert` as a lock or input check | gone when Python runs with `-O` | `raise` |
| a limit on a measured number | NaN makes every comparison false, so `x > limit` never stops | `math.isfinite` first |
| numbers of a picture or sound array (`uint8`, `int16`) | they wrap round: 250 + 10 = 4, no error | go to float, reckon, clip, go back |
| `subprocess.run` without a look at `returncode`; no `timeout` | failure passes as done; a hanging program waits for ever | `check=True` or a test of the code, and a time limit |
| `zip(a, b)` of unequal lists | the tail is dropped in silence | `strict=True` |
| a state changed, then an error | setting, folder, lock stay changed | `with` or `finally` puts it back |
| `if value:` | 0, "" and [] count as missing: second 0 is a real time | `is None` |
| `s.find(x)` used as a place | -1 is the last letter | test for -1, or `index` |
| `s.replace(...)`, `p.with_suffix(...)` alone | result thrown away | take the result |
| `round(2.5)` is 2, `int(-1.5)` is -1 | frames off by one | say which way to round, once, in one helper |
| seconds added up in decimals, `t += 0.1` | never exactly reaches the end | count whole frames, divide at the end |
| changing a list while walking through it | skips the next one, no error | walk over a copy |
| `is` for numbers and text | works by luck | `==` |
| `a or b and c`, `a - b + c` | other order than meant | brackets |
| text files without `encoding` | other letters outside of `-X utf8` | `"utf-8"`, both ways |
| `shell=True`, a command glued from text | a file name becomes a command | list of arguments; a name with `-` in front is still an option: full path or `--` |
| path compared with `startswith` | `projects2` passes for `projects` | `resolve()`, then `is_relative_to` |
| `pickle`, `.pt`, `.ckpt` from outside | opening it runs code | JSON, safetensors, `weights_only=True` |
| unpacking an archive | names leading outside, endless size | check each name and count bytes while reading |
| work given to threads | an error stays unseen until asked for | `result()` of each; with `map` the first error also loses all later results; none waits for another of the same pool |
| type hints | not checked when running: `"3" * 2` is "33" | convert and check where data enters |
## Decide
In doubt run the one line in Python. It costs a second and ends the argument.
Clear, narrow `except FileNotFoundError: pass` on a file that may be missing is right. Ask only: which other error could land here?
## Example
`if loud > limit: refuse()`. A silent file measures as NaN; the film passes. Try: `python -c "print(float('nan') > -14)"` prints False.
## With our tools
`care.py lint` finds unknown names and syntax. It finds none of the lines above.
## Checks
- Was each `except` in the change asked what else it catches?
- Was one measured value tried as NaN, None and 0?
- Do outside names reach a command or a path unchecked?
## Sources
- [OpenSSF, Secure Coding Guide for Python](https://best.openssf.org/Secure-Coding-Guide-for-Python/), all nine parts; here above all 03 Numbers, 04 Neutralization, 05 Exceptions, 07 Concurrency, 08 Coding standards (text read in full)
- [OWASP Code Review Guide 2.0](https://owasp.org/www-project-code-review-guide/), Error Handling: caught is not handled (read)
- [ours] `startswith` on paths (the OpenSSF example for archives has this hole itself); zero as a real time; frames; `zip`; return code and time limit
