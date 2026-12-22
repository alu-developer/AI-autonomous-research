"""Discrimination check: does the paper bootstrap recover known differences? (rules step 3)
Baseline rates per module are the published Claude Code + concise prompt rates (benchmark code CL25, ML corpus)."""
import json
import random
from analysis import MODULES, estimate, pair

BASE = {"citations": .40, "mathematics": .73, "numerics": .91, "general": .62}


def data(rng, delta, papers=15, paper_sd=.12):
    out = []
    for p in range(papers):
        shift = rng.gauss(0, paper_sd)
        for c in ("v1", "v2", "v3"):
            for m in MODULES:
                u = rng.random()  # half of the noise is shared between arms (same error, same difficulty)
                for arm, d in (("plain", 0), ("framework", delta)):
                    r = min(1, max(0, BASE[m] + shift + d))
                    x = u if rng.random() < .5 else rng.random()
                    out.append(dict(paper=p, copy=c, module=m, severity="S", arm=arm, detected=x < r))
    return out


def truth(delta):
    rng = random.Random(1)
    e = [pair(data(rng, delta, papers=4000))]
    n = len(e[0])
    return sum(c["framework"] - c["plain"] for c in e[0].values()) / n


res = {}
for delta in (-.2, -.1, 0.0, .1):
    t, rng, cover, width, excl, N = truth(delta), random.Random(7), 0, 0, 0, 300
    for _ in range(N):
        e = estimate(pair(data(rng, delta)), resamples=1000)
        lo, hi = e["interval"]
        cover += lo <= t <= hi; width += hi - lo; excl += lo > 0 or hi < 0
    res[delta] = dict(true=round(t, 3), coverage=cover / N, mean_width=round(width / N, 3), excludes_zero=excl / N)
print(json.dumps(res, indent=1))
