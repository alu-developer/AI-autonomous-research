"""ARCHIVE, not part of the framework. The pre-run go/no-go gate (PR 12, fixes P1-P4 in PR 14), removed from
`airesearch/discrimination.py` on 2026-12-15 at the author's request: across 19 primary hypotheses it made no study
more conclusive (11/19 decisive before, 0 gained; studies/sesoi-retest/results.md), its remedies misled in 2 of 3
real uses (studies/gate-rerun/), and it added rules and code. Kept here, unchanged, only so the scripts of
studies/pre-run-gate-retest/ and studies/gate-rerun/ can be re-run. Do not use it in new studies.
"""
import random
import statistics

from airesearch.discrimination import check, run  # noqa: F401  (the old scripts call dsc.run / dsc.check)


UNDECIDED = ("inconclusive", "uninformative", "ceiling")


def decisive_rate(table, hyp, world, undecided=UNDECIDED):
    """Share of simulated runs of `world` in which `hyp` got a verdict other than the undecided ones."""
    dist = table.get(hyp, {}).get(world, {})
    return 1.0 - sum(dist.get(u, 0.0) for u in undecided)


def gate(table, primary, world="expected", min_decisive=0.8, undecided=UNDECIDED,
         null_world=None, wrong=None, max_false=0.1, fixed_share=0.99):
    """Pre-run go/no-go. Returns problems (empty = go). Before the freeze each problem is fixed (more data, a more
    sensitive design, harder material that still measures the construct) or the hypothesis is relabelled
    'estimate only' in the spec; a limit sentence is not enough.

    1. Decisive: each primary hypothesis must be decisive in at least `min_decisive` of `world`.
    2. Right, not only decisive (P3, 2026-12-14): with `null_world` (a world in which the hypothesis's effect is
       absent, e.g. no difference between arms) and `wrong` = {hyp: [verdicts that are false in the null world]},
       the share of those verdicts there must be at most `max_false`. Review-setups D1 after calibration was decisive
       in 98% of runs but recommended 'add Sonnet' in 32% of runs where Sonnet added nothing.
    3. Not fixed in advance (P4, 2026-12-14): if `null_world` is given and a hypothesis gives the same verdict in at
       least `fixed_share` of the runs of EVERY simulated world, including the null world, the run cannot inform it
       (its answer is set by the design, a proof or a ceiling). Report it as such, do not count it as decisive.
       Q3 H3a (symmetry) and Q2 v1 H1-H3 (proof plus ceiling) were of this kind."""
    problems = []
    for h in primary:
        if world not in table.get(h, {}):
            problems.append(f"{h}: world '{world}' not simulated - build it from the pilot first")
            continue
        r = decisive_rate(table, h, world, undecided)
        if r < min_decisive:
            problems.append(f"{h}: decisive in only {r:.0%} of world '{world}' (need {min_decisive:.0%})")
        if null_world is None:
            continue
        if null_world not in table[h]:
            problems.append(f"{h}: null world '{null_world}' not simulated")
            continue
        if wrong and h in wrong:
            f = sum(table[h][null_world].get(v, 0.0) for v in wrong[h])
            if f > max_false:
                problems.append(f"{h}: false verdict {wrong[h]} in {f:.0%} of null world '{null_world}' (max {max_false:.0%})")
        fx = fixed_verdict(table, h, fixed_share)
        if fx is not None:
            problems.append(f"{h}: outcome fixed in advance ('{fx}' in >= {fixed_share:.0%} of every world, including "
                            f"'{null_world}'): the run cannot inform it")
    return problems


def fixed_verdict(table, hyp, share=0.99):
    """The verdict that occurs in at least `share` of the runs of every simulated world of `hyp`, or None."""
    worlds = table.get(hyp, {})
    if len(worlds) < 2:
        return None
    common = None
    for dist in worlds.values():
        top = max(dist, key=dist.get)
        if dist[top] < share or (common is not None and top != common):
            return None
        common = top
    return common


def band_curve(simulate_at, analyse, hyp, true_values, n=200, seed=0, undecided=UNDECIDED):
    """P1 (2026-12-14): for a band (equivalence / null-control) hypothesis, the 'harder side' safeguard does not
    apply (Q3: it moved the expected mean toward the band edge and asked for 200 times the data, for a world that
    symmetry excludes). Instead report the decisive rate as a function of the true value, from the pilot mean (or a
    value fixed by theory) out to the band edge. `simulate_at(true_value, rng) -> data`. Returns {value: rate}.
    The expected world of the gate is the pilot mean, or the theory value when one exists (check for symmetry first)."""
    out = {}
    for tv in true_values:
        rng = random.Random(f"{seed}-{tv}")
        dec = 0
        for _ in range(n):
            v = analyse(simulate_at(tv, rng))[hyp]
            dec += v not in undecided
        out[tv] = dec / n
    return out


def safeguard(values, stat=statistics.fmean, level=0.6, n_boot=2000, seed=0, side="lower"):
    """Safeguard effect (Perugini, Gallucci & Costantini 2014): the bound of a bootstrap `level` two-sided
    interval of `stat` over pilot items, on the side that makes the effect smaller (`side`='lower' when a larger
    value means a larger effect). Use it, not the pilot point estimate, to set the expected world: small pilots
    overstate effects. Not for band / equivalence hypotheses (use `band_curve`), and not for a quantity whose value
    is fixed by symmetry or proof (check that first)."""
    rng = random.Random(seed)
    v = list(values)
    boots = sorted(stat([rng.choice(v) for _ in v]) for _ in range(n_boot))
    q = (1 - level) / 2
    i = int(q * (n_boot - 1)) if side == "lower" else int((1 - q) * (n_boot - 1))
    return boots[i]
