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

For an estimate claim (no verdict rule; rules step 2), the same `run` checks recovery instead: simulate data
with a known true value, let `analyse` return {"H": "covered"} or {"H": "missed"} depending on whether the interval
contains it, and check that "covered" occurs at roughly the interval level.

The pre-run go/no-go gate that stood here from 2026-12-14 was removed on 2026-12-15 (it made no study more
conclusive; see LOG.md). Archived copy for re-running old scripts: studies/pre-run-gate-retest/removed_gate.py.
"""
import random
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

