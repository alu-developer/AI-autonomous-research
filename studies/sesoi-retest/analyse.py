"""SESOI retro test: agreement, verdict changes, planted-effect safety, effect scale.

Reads agents/agent_A.json, agents/agent_B.json, intervals.json; writes results/analysis.json.
Run: python analyse.py   (numpy and scipy)
"""
import json
from math import sqrt
from pathlib import Path

import numpy as np
from scipy import stats

HERE = Path(__file__).parent
SEED = 20261215
N_SIM = 20_000


def load():
    a = {r["id"]: r for r in json.loads((HERE / "agents/agent_A.json").read_text())}
    b = {r["id"]: r for r in json.loads((HERE / "agents/agent_B.json").read_text())}
    iv = {k: v for k, v in json.loads((HERE / "intervals.json").read_text()).items() if not k.startswith("_")}
    assert set(a) == set(b) == set(iv), "ids differ"
    return a, b, iv


def verdict(lo, hi, ref, s):
    """Four-outcome reading of an interval against the band [ref - s, ref + s]."""
    if lo > ref + s or hi < ref - s:
        return "effect that matters"
    if lo >= ref - s and hi <= ref + s:
        return "no meaningful effect"
    if lo > ref or hi < ref:
        return "effect exists, size unclear"
    return "inconclusive"


DECISIVE = {"effect that matters", "no meaningful effect"}


def wilson(k, n, z=1.959964):
    p = k / n
    c = (p + z * z / (2 * n)) / (1 + z * z / n)
    h = z * sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return c - h, c + h


def newcombe_paired(a, b, c, d, z=1.959964):
    """95% interval for p1 - p2 of paired proportions (Newcombe 1998, method 10).
    a: both yes, b: yes in 1 only, c: yes in 2 only, d: both no."""
    n = a + b + c + d
    p1, p2 = (a + b) / n, (a + c) / n
    l1, u1 = wilson(a + b, n, z)
    l2, u2 = wilson(a + c, n, z)
    den = (a + b) * (c + d) * (a + c) * (b + d)
    phi = 0.0 if den == 0 else (a * d - b * c) / sqrt(den)
    diff = p1 - p2
    lo = diff - sqrt((p1 - l1) ** 2 - 2 * phi * (p1 - l1) * (u2 - p2) + (u2 - p2) ** 2)
    hi = diff + sqrt((u1 - p1) ** 2 - 2 * phi * (u1 - p1) * (p2 - l2) + (p2 - l2) ** 2)
    return diff, lo, hi


def safety(ref, s, se, z, direction, rng, mult=1.5, dist="normal"):
    true = ref + direction * mult * s
    if dist == "normal":
        noise = rng.standard_normal(N_SIM)
    else:  # heavier tails, same scale parameter
        noise = rng.standard_t(3, N_SIM)
    est = true + se * noise
    lo, hi = est - z * se, est + z * se
    return float(np.mean((lo >= ref - s) & (hi <= ref + s)))


def main():
    a, b, iv = load()
    rng = np.random.default_rng(SEED)
    rows = []
    for h in iv:
        x = iv[h]
        sa, sb = a[h]["sesoi"], b[h]["sesoi"]
        ra, rb = a[h]["reference"], b[h]["reference"]
        assert ra == rb, f"{h}: references differ"
        ref = ra
        s = sqrt(sa * sb)
        ratio = max(sa, sb) / min(sa, sb)
        z = stats.norm.ppf(0.5 + x["level"] / 2)
        hw = (x["hi"] - x["lo"]) / 2
        se = hw / z
        direction = -1 if x["est"] < ref else 1
        v_mean = verdict(x["lo"], x["hi"], ref, s)
        v_a = verdict(x["lo"], x["hi"], ref, sa)
        v_b = verdict(x["lo"], x["hi"], ref, sb)
        rows.append({
            "id": h, "est": x["est"], "lo": x["lo"], "hi": x["hi"], "level": x["level"],
            "reference": ref, "sesoi_A": sa, "sesoi_B": sb, "sesoi": s, "ratio": ratio,
            "within_2x": ratio <= 2, "own_band": x.get("own_band"),
            "original": x["original"], "decisive_original": x["decisive_original"],
            "verdict_sesoi": v_mean, "verdict_A": v_a, "verdict_B": v_b,
            "decisive_sesoi": v_mean in DECISIVE,
            "ceiling": x.get("ceiling", False),
            "halfwidth_over_sesoi": hw / s,
            "data_factor_for_halfwidth_below_sesoi": (hw / s) ** 2,
            # data needed to be decisive if the true value equals the estimate:
            # inside the band, half-width < s - |est - ref|; outside, < |est - ref| - s
            "data_factor_decisive_at_estimate": (hw / abs(s - abs(x["est"] - ref))) ** 2
            if abs(abs(x["est"] - ref) - s) > 1e-12 else float("inf"),
            "safety_1.5x_normal": safety(ref, s, se, z, direction, rng),
            "safety_1.5x_t3": safety(ref, s, se, z, direction, rng, dist="t3"),
            "safety_1.0x_normal": safety(ref, s, se, z, direction, rng, mult=1.0),
        })

    n = len(rows)
    agree = sum(r["within_2x"] for r in rows)
    became = [r["id"] for r in rows if not r["decisive_original"] and r["decisive_sesoi"]]
    lost = [r["id"] for r in rows if r["decisive_original"] and not r["decisive_sesoi"]]
    worst_safety = max(max(r["safety_1.5x_normal"], r["safety_1.5x_t3"]) for r in rows)

    # paired 2x2: original decisive (1) vs SESOI decisive (2)
    A = sum(r["decisive_original"] and r["decisive_sesoi"] for r in rows)
    B = sum(r["decisive_original"] and not r["decisive_sesoi"] for r in rows)
    C = sum(not r["decisive_original"] and r["decisive_sesoi"] for r in rows)
    D = n - A - B - C
    diff, dlo, dhi = newcombe_paired(A, C, B, D)  # p1 = SESOI decisive, p2 = original
    # PR 12 gate, from studies/pre-run-gate-retest and studies/gate-rerun: 0 in-scope
    # hypotheses became decisive because of the gate.
    g_diff, g_lo, g_hi = newcombe_paired(A + B, 0, 0, C + D)

    out = {
        "n_hypotheses": n,
        "pass_agreement": {"within_2x": agree, "needed": 0.8 * n, "pass": agree >= 0.8 * n},
        "pass_usefulness": {"became_decisive": became, "pass": len(became) >= 1},
        "lost_decisiveness": lost,
        "pass_safety": {"worst_no_meaningful_rate_at_1.5x": worst_safety, "pass": worst_safety <= 0.05},
        "effect_scale": {
            "decisive_original": {"k": A + B, "n": n, "wilson95": wilson(A + B, n)},
            "decisive_sesoi": {"k": A + C, "n": n, "wilson95": wilson(A + C, n)},
            "sesoi_minus_original": {"diff": diff, "newcombe95": [dlo, dhi], "table_a_b_c_d": [A, B, C, D]},
            "pr12_gate_minus_original": {"diff": g_diff, "newcombe95": [g_lo, g_hi],
                                         "note": "0 newly decisive in pre-run-gate-retest and gate-rerun"},
        },
        "rows": rows,
    }
    (HERE / "results").mkdir(exist_ok=True)
    (HERE / "results/analysis.json").write_text(json.dumps(out, indent=1, default=float))
    print(f"agreement {agree}/{n}; became decisive {became}; lost {lost}; worst safety {worst_safety:.4f}")
    print(f"decisive original {A+B}/{n}, SESOI {A+C}/{n}; diff {diff:+.3f} [{dlo:+.3f}, {dhi:+.3f}]; gate {g_diff:+.3f} [{g_lo:+.3f}, {g_hi:+.3f}]")
    for r in rows:
        print(f"{r['id']:13s} S={r['sesoi']:.3g} ({r['sesoi_A']}/{r['sesoi_B']}, own {r['own_band']}) "
              f"[{r['lo']}, {r['hi']}] {r['original'][:28]:28s} -> {r['verdict_sesoi']:28s} "
              f"hw/S={r['halfwidth_over_sesoi']:.2f} xdata={r['data_factor_for_halfwidth_below_sesoi']:.1f}/{r['data_factor_decisive_at_estimate']:.1f} safe={r['safety_1.5x_normal']:.4f}/{r['safety_1.5x_t3']:.4f} edge={r['safety_1.0x_normal']:.3f}")


if __name__ == "__main__":
    main()
