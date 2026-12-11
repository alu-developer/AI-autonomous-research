"""Generic sanity assertions for study code. Call them from a study's tests ON THE REAL CODE PATH
(the real harness, a small pilot seed), not on stubs.

Each check targets a bug class that actually slipped through in this repo (zero-cost loop Q1-Q3,
found by the blind design review, see studies/zero-cost-loop/design-review-test/results.md):
- same_draws_differ: a method silently equals its baseline (Q1 grad_is was naive sampling in family D)
- share_at_bounds:   a search/clamp silently stops at its bracket (Q1 bisection hit +-60 for 59/144 targets)
- not_degenerate:    a score is zero/constant by construction (Q2 gxi_signed on odd functions)
- interval_level / resample_count: code and spec disagree (Q1-Q3 used 95%, spec said 97.5%; Q2 1,000 vs 10,000)
- required_inputs:   a preregistered input file is missing and the analysis skips it silently
  (review-setups analysis.py skipped the absent second-scorer files with os.path.exists, 2026-12-11)
Every function raises SanityError with a message; none of them returns silently on failure.
"""
import math


class SanityError(AssertionError):
    pass


def _flat(x):
    try:
        import numpy as np
        return [float(v) for v in np.asarray(x, dtype=float).ravel()]
    except ImportError:  # pragma: no cover
        return [float(v) for v in x]


def same_draws_differ(method_value, baseline_value, name="method", rtol=1e-12):
    """Run a method and its baseline on the SAME random draws; raise if they return the same numbers."""
    a, b = _flat(method_value), _flat(baseline_value)
    if len(a) == len(b) and all(math.isclose(x, y, rel_tol=rtol, abs_tol=0.0) for x, y in zip(a, b)):
        raise SanityError(f"{name} returns exactly the baseline's values on the same draws; it is not doing anything")


def share_at_bounds(values, lo, hi, max_share=0.0, name="values", atol=1e-9):
    """Raise if more than max_share of values sit on a search bracket or clamp bound."""
    v = _flat(values)
    if not v:
        raise SanityError(f"{name}: no values")
    n = sum(abs(x - lo) <= atol or abs(x - hi) <= atol for x in v)
    if n / len(v) > max_share:
        raise SanityError(f"{name}: {n} of {len(v)} values sit at the bound [{lo}, {hi}]; the search stopped silently")
    return n


def not_degenerate(values, reference=None, rel=1e-3, name="values", min_spread=1e-8):
    """Raise if all values are (near) zero or (near) constant, e.g. a score that vanishes by symmetry.

    With `reference` (values of a comparable method on the same input), the spread must also be at least
    `rel` times the reference's largest magnitude, so rounding residue (1e-4 next to 8.0) does not pass."""
    v = _flat(values)
    if not v:
        raise SanityError(f"{name}: no values")
    spread = max(v) - min(v)
    floor = min_spread
    if reference is not None:
        r = _flat(reference)
        floor = max(floor, rel * max(abs(x) for x in r))
    if spread < floor:
        raise SanityError(f"{name}: spread {spread:.3g} is below {floor:.3g} (constant or zero by construction?)")


def interval_level(lower_quantile, upper_quantile, level, name="interval"):
    """Check that the quantiles the code uses give the coverage the spec states (two-sided)."""
    got = upper_quantile - lower_quantile
    if not math.isclose(got, level, abs_tol=1e-9):
        raise SanityError(f"{name}: code uses quantiles {lower_quantile}-{upper_quantile} = {got:.4f} coverage, spec says {level}")


def resample_count(used, specified, name="bootstrap"):
    if used != specified:
        raise SanityError(f"{name}: code uses {used} resamples, spec says {specified}")


def required_inputs(paths, name="analysis"):
    """Call at the top of an analysis script with every input the spec preregisters.
    Raise if any is missing or empty, instead of letting the analysis skip it with os.path.exists."""
    import os
    missing = [p for p in paths if not os.path.isfile(p) or os.path.getsize(p) == 0]
    if missing:
        raise SanityError(f"{name}: preregistered inputs missing or empty: {', '.join(map(str, missing))}. "
                          "Produce them, or record their absence as a deviation and pass only the inputs that exist.")
