"""ui: looks at a running dashboard in a browser nobody sees and measures it; no unit test, run it after a change of the page.
Usage: python -X utf8 ui.py [--port 8210] [space|popups]     both without a word; about a minute
space: every tab at four widths, all closed, each part open, all open: how much of the area is empty, with the largest hole (limit 6 %)
popups: the mouse over up to 3 cells of each kind on every tab, and the first tab on a phone: something opens, inside the window, no word broken into letters
Reads the page only, changes nothing. Measured by dash_space.js and dash_pops.js in the page itself, all tabs side by side.
Exit codes: 0 ok, 1 something is wrong with the page, 2 usage, 3 not measured: no page, no browser."""
import argparse, asyncio, sys, time, urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
LIMIT, OPEN = 6, 12   # percent of a tab that may be empty; parts opened one by one
js = lambda n: (HERE / n).read_text("utf-8").split("\n", 1)[1]
PARTS = "[...document.querySelectorAll('#tab-%s details')].filter(d => d.offsetParent && !d.matches('.sec .sec *'))"
STILL = """t => [document.documentElement.scrollHeight, [...document.querySelectorAll('#tab-' + t + ' details[open]>[data-lazy]')].filter(x => x.offsetParent && !x.children.length).length
  + [...document.querySelectorAll('#tab-' + t + ' .sec>.bd>.empty')].filter(x => x.offsetParent && !x.closest('details:not([open])') && x.textContent === 'Reading…').length]"""


async def page(b, url, tab, width, height, faults):
    g = await b.new_page(viewport={"width": width, "height": height})
    g.on("pageerror", lambda x: faults.append(f"{width} {tab}: {x}"))
    g.on("console", lambda m: m.type == "error" and faults.append(f"{width} {tab}: {m.text}"))
    await g.goto(f"{url}/#{tab}", wait_until="commit")
    await g.wait_for_selector(f"#tab-{tab} :is(.fig,.tile,.empty)")
    return g


async def still(g, tab):
    """Until the page has its answers and its height does not change any more."""
    was, end = None, time.time() + 12
    while time.time() < end:
        await asyncio.sleep(0.15)
        now = await g.evaluate(STILL, tab)
        if now == was and not now[1]:
            return
        was = now


async def space(b, url, tab, width, faults):
    g, out, many = await page(b, url, tab, width, 1100, faults), {}, PARTS % tab
    async def see(name):
        await still(g, tab)
        x = await g.evaluate(js("dash_space.js"), tab)
        out[name] = max(out.get(name, x), x, key=lambda y: y["p"])
    await still(g, tab)
    await g.evaluate(many + ".forEach(d => { d.open = false })")
    await see("closed")
    for i in range(min(OPEN, await g.evaluate(many + ".length"))):
        await g.evaluate(f"(window.d_ = {many}[{i}]) && (d_.open = true)")
        await see("one open")
        await g.evaluate("window.d_ && (d_.open = false)")
    await g.evaluate(many + ".forEach(d => { d.open = true })")
    await see("all open")
    await g.close()
    print(f"space {width} {tab}:", ", ".join(f"{k} {v['p']:.1f} %" for k, v in out.items()), flush=True)
    return [f"space {width} {tab}, {k}: {v['p']:.1f} % empty, the largest hole {v['w']}" for k, v in out.items() if v["p"] > LIMIT]


async def popups(b, url, tab, width, faults):
    g = await page(b, url, tab, width, 900, faults)
    await g.evaluate("t => document.querySelectorAll('#tab-' + t + ' details').forEach(d => { if (!d.querySelector(':scope>.tw')) d.open = true })", tab)
    await still(g, tab)
    r = await g.evaluate(js("dash_pops.js"), [tab, 3])
    none = await g.locator(f"#tab-{tab} [data-k=none]").count()   # before the first job there is nothing to point at
    await g.close()
    print(f"popups {width} {tab}: {r['n']} opened", flush=True)
    return [f"popups {width} {tab}: {k}, {n} times, first: {x}" for k, (n, x) in r["bad"].items()] + ([] if r["n"] or none else [f"popups {width} {tab}: no cell found"])


async def measure(url, what):
    from playwright.async_api import async_playwright
    from dash_view import TABS
    faults, jobs = [], []
    async with async_playwright() as w:
        b = await w.chromium.launch(channel="chrome", headless=True)
        if "popups" in what:
            jobs += [popups(b, url, t, 1500, faults) for t in TABS] + [popups(b, url, "now", 390, faults)]
        if "space" in what:
            jobs += [space(b, url, t, x, faults) for x in (1280, 1500, 2000, 2560) for t in TABS]
        bad = [x for r in await asyncio.gather(*jobs) for x in r]
        await b.close()
    return bad + sorted(set(faults))


if __name__ == "__main__":
    p = argparse.ArgumentParser(usage=__doc__)
    p.add_argument("what", nargs="?", choices=("space", "popups")); p.add_argument("--port", type=int, default=8210)
    o, t0 = p.parse_args(), time.time()
    url = f"http://127.0.0.1:{o.port}"
    try:
        urllib.request.urlopen(url, timeout=10).close()
        bad = asyncio.run(measure(url, [o.what] if o.what else ["popups", "space"]))
    except (OSError, ImportError) as e:
        print(f"NOT MEASURED: {e}"); sys.exit(3)
    except Exception as e:   # what the browser says when it is missing or gives up
        print(f"NOT MEASURED: {type(e).__name__}: {str(e)[:300]}"); sys.exit(3)
    print(*(f"WRONG {x}" for x in bad), f"{len(bad)} faults, {time.time() - t0:.0f} s", sep="\n")
    sys.exit(1 if bad else 0)
