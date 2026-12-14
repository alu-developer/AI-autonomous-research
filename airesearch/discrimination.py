"""Discrimination check: before freezing, can each verdict rule come out differently in different worlds?

Simulate data under each world you care about (for example "H true" and "H false"), run the FROZEN
analysis on each simulated data set, and count how often each verdict comes out. Standard practice
("design analysis", Gelman and Carlin 2014; DeclareDesign, Blair et al. 2019); the alignment-faking
study did it (200 simulated null studies) and the Q3 review showed the H3a bound could never be met.

    table = run(simulate, analyse, worlds=["true", "false"], n=200)
    problems = check(table, expect={"H1": {"true": "supported", "false": "not_supported"}})

`simulate(world, rng) -> data`, `analyse(data) -> {hypothesis: verdict}`. Record the table and the
problems in the study's design-review.md. A problem is not automatically fatal, but each needs a
response (fix the design, or state it as a limit) before the freeze.

Pre-run go/no-go (`gate`, added 2026-12-14): `check` asks whether verdicts CAN differ between worlds; `gate` asks
whether the planned study is LIKELY to end in a decisive verdict in the world the pilot points to. Build that
"expected" world from the pilot at the safeguard effect (`safeguard`: lower bound of a 60% interval, Perugini et
al. 2014), preferably by planting the effect into resampled real pilot records. Every primary hypothesis must be
decisive (not inconclusive / uninformative) in at least `min_decisive` of the simulated runs of that world.
The review-setups and sandbagging studies both passed `check` yet ended at the ceiling or inconclusive, which
their own pilots had predicted (studies/pre-run-gate-retest/).
"""
import random
import statistics
from collections import Counter


def run(simulate, analyse, worlds, n=200, seed=0):
    table = {}
    for w in worlds:
        rng = random.Random(f"{seed}-{w}")
        counts = {}
        for _ in range(n):
            for h, v in analyse(simulate(w, rng)).items():
                counts.setdefault(h, Counter())[v] += 1
        for h, c in counts.items():
            table.setdefault(h, {})[w] = {k: c[k] / n for k in c}
    return table


def check(table, expect=None, min_rate=0.5, max_false=0.1):
    """Return a list of problems (strings); empty means every hypothesis discriminates.

    - a hypothesis whose verdict distribution is the same in every world cannot discriminate;
    - with `expect` = {hyp: {world: verdict}}: the expected verdict must occur in at least `min_rate`
      of its world (power), and in at most `max_false` of the other worlds (false-verdict rate)."""
    problems = []
    for h, by_world in table.items():
        dists = list(by_world.values())
        if len(dists) > 1 and all(d == dists[0] for d in dists[1:]):
            problems.append(f"{h}: same verdict distribution in every world {dists[0]} - cannot discriminate")
    for h, want in (expect or {}).items():
        by_world = table.get(h, {})
        for w, verdict in want.items():
            rate = by_world.get(w, {}).get(verdict, 0.0)
            if rate < min_rate:
                problems.append(f"{h}: '{verdict}' in only {rate:.0%} of world '{w}' (need {min_rate:.0%})")
            for other, dist in by_world.items():
                if other != w and dist.get(verdict, 0.0) > max_false:
                    problems.append(f"{h}: '{verdict}' also in {dist[verdict]:.0%} of world '{other}' (max {max_false:.0%})")
    return problems


UNDECIDED = ("inconclusive", "uninformative", "ceiling")


def decisive_rate(table, hyp, world, undecided=UNDECIDED):
    """Share of simulated runs of `world` in which `hyp` got a verdict other than the undecided ones."""
    dist = table.get(hyp, {}).get(world, {})
    return 1.0 - sum(dist.get(u, 0.0) for u in undecided)


def gate(table, primary, world="expected", min_decisive=0.8, undecided=UNDECIDED):
    """Pre-run go/no-go. Returns problems (empty = go): each primary hypothesis whose decisive rate in `world`
    is below `min_decisive`. Before the freeze each problem is fixed (more data, a more sensitive design,
    harder material) or the hypothesis is relabelled 'estimate only' in the spec; a limit sentence is not enough."""
    problems = []
    for h in primary:
        if world not in table.get(h, {}):
            problems.append(f"{h}: world '{world}' not simulated - build it from the pilot first")
            continue
        r = decisive_rate(table, h, world, undecided)
        if r < min_decisive:
            problems.append(f"{h}: decisive in only {r:.0%} of world '{world}' (need {min_decisive:.0%})")
    return problems


def safeguard(values, stat=statistics.fmean, level=0.6, n_boot=2000, seed=0, side="lower"):
    """Safeguard effect (Perugini, Gallucci & Costantini 2014): the bound of a bootstrap `level` two-sided
    interval of `stat` over pilot items, on the side that makes the effect smaller (`side`='lower' when a larger
    value means a larger effect). Use it, not the pilot point estimate, to set the expected world: small pilots
    overstate effects."""
    rng = random.Random(seed)
    v = list(values)
    boots = sorted(stat([rng.choice(v) for _ in v]) for _ in range(n_boot))
    q = (1 - level) / 2
    i = int(q * (n_boot - 1)) if side == "lower" else int((1 - q) * (n_boot - 1))
    return boots[i]
