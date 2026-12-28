"""Runs in plugin.py test: a noisy still wall gets calm, a hard cut does not smear, one picture alone stays as it is."""


def noisy(n, seed, base):
    return {f"e{seed}": {"class_type": "EmptyImage", "inputs": {"width": 96, "height": 64, "batch_size": n, "color": base}},
            f"n{seed}": {"class_type": "ImageAddNoise", "inputs": {"image": [f"e{seed}", 0], "seed": seed, "strength": 0.04}}}


def calm(src, **more):
    return {"c": {"class_type": "KitCalm", "inputs": {"images": src, "reach": 3, "limit": 0.03, **more}},
            "s": {"class_type": "SaveImage", "inputs": {"images": ["c", 0], "filename_prefix": "t"}}}


GRAPHS = {"before": {**noisy(8, 1, 0x808080), "s": {"class_type": "SaveImage", "inputs": {"images": ["n1", 0], "filename_prefix": "b"}}},
          "wall": {**noisy(8, 1, 0x808080), **calm(["n1", 0])},
          "cut": {**noisy(4, 1, 0x303030), **noisy(4, 2, 0xC0C0C0), "j": {"class_type": "ImageBatch", "inputs": {"image1": ["n1", 0], "image2": ["n2", 0]}}, **calm(["j", 0])},
          "one": {**noisy(1, 1, 0x808080), **calm(["n1", 0])}}


def check(results):
    import numpy as np
    crawl = lambda ps: float(np.abs(np.diff(np.stack(ps).astype(float), axis=0)).mean())
    a, b = crawl(results["before"]), crawl(results["wall"])
    assert a > 4, f"the test wall must crawl first ({a:.1f})"
    assert b < a / 2, f"the wall still crawls: {a:.1f} before, {b:.1f} after"
    assert len(results["cut"]) == 8, "as many pictures as before"
    c = [float(p.mean()) for p in results["cut"]]
    assert abs(c[3] - 0x30) < 3 and abs(c[4] - 0xC0) < 3, f"the two sides of a cut run into each other: {c[3]:.0f}, {c[4]:.0f}"
    assert len(results["one"]) == 1 and results["one"][0].std() > 4, "one picture alone stays as it is"
