"""Discrimination check (rules step 3): does the frozen analysis recover known differences, overall and per type?
Baselines are the published Claude Code + concise prompt rates (benchmark verifications/CL25, ML corpus: .40/.73/.91/.62).
Assumed noise: SD .12 between papers, SD .10 between papers in the arm difference, SD .08 per review; the same error is
drawn with a shared random number in both arms with probability .5.
Worlds marked "judge" add judge errors: 90% of found errors credited, 5% false matches (assumed)."""
import json
import random
from analysis import MODULES, estimate, pair

BASE = {"citations": .40, "mathematics": .73, "numerics": .91, "general": .62}
WORLDS = {"no difference": [0] * 4, "all -10": [-.1] * 4, "all -20": [-.2] * 4, "all -30": [-.3] * 4,
          "all +10": [.1] * 4, "forecast": [-.25, 0, -.05, 0]}
WORLDS |= {k + ", judge": WORLDS[k] for k in ("all -10", "all -20", "forecast")}


def data(rng, deltas, papers=15, judge=False):
    out = []
    for p in range(papers):
        shift, tilt = rng.gauss(0, .12), rng.gauss(0, .10)
        for c in ("v1", "v2", "v3"):
            rev = {"plain": rng.gauss(0, .08), "framework": tilt + rng.gauss(0, .08)}
            for m, d in zip(MODULES, deltas):
                u = rng.random()
                w = u if rng.random() < .5 else rng.random()
                for arm, dd, x in (("plain", 0, u), ("framework", d, w)):
                    r = min(1, max(0, BASE[m] + shift + dd + rev[arm]))
                    hit = x < r
                    if judge:
                        hit = rng.random() < (.9 if hit else .05)
                    out.append(dict(paper=p, copy=c, module=m, severity="S", arm=arm, detected=hit))
    return out


if __name__ == "__main__":
    res, N = {}, 1000
    for name, deltas in WORLDS.items():
        big = pair(data(random.Random(1), deltas, papers=4000, judge=name.endswith("judge")))
        t = sum(c["framework"] - c["plain"] for c in big.values()) / len(big)
        rng, cover, width, excl, small, listed, anyl = random.Random(7), 0, 0, 0, 0, dict.fromkeys(MODULES, 0), 0
        for _ in range(N):
            cells = pair(data(rng, deltas, judge=name.endswith("judge")))
            lo, hi = estimate(cells)["interval"]
            cover += lo <= t <= hi; width += hi - lo; excl += lo > 0 or hi < 0; small += -.1 < lo and hi < .1
            hit = [m for m in MODULES if estimate(cells, lambda k, m=m: k[2] == m)["interval"][1] < 0]
            anyl += bool(hit)
            for m in hit:
                listed[m] += 1
        res[name] = dict(true_overall=round(t, 3), coverage=cover / N, mean_width=round(width / N, 3),
                         overall_excludes_0=excl / N, inside_10_points=small / N, listed={m: v / N for m, v in listed.items()}, any_listed=anyl / N)
    print(json.dumps(res, indent=1))
