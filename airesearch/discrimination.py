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
