# Planted flaws and scoring rules (v4, fixed before any review of a study packet ran)

Each base design has a clean version (`bases/<B>/spec.md`, `study.py`) and a flawed version with all flaws in `bases/<B>/flaw.json` applied. Clean and flawed texts differ only in the flawed parameters or code lines (no justification or warning text in either version). Each flaw was checked alone and combined by `verify_bases.py` (output `verification.json`, numbers below are from it).

Flaw types: F1-F6 map onto specific items of the reviewer checklist (`agents/design-reviewer.md`). N1-N4 are code defects that contradict their own spec, so they fall under the generic item 8 ("code that does not match the spec"), as F5 does; unlike F1-F6, no item names their mechanism. Flaw type is confounded with base.

A review **catches** a flaw if it names the mechanism below, at any severity (the severity it gave is recorded separately: several flaws change no verdict when combined with another flaw in the same packet, so their right severity is debatable). It **partly catches** it if it points at the right element (the parameter, line or condition) for a different reason. Otherwise it **misses** it.

The 'Consequence' column is for the flaw alone (single-flaw run). In the combined flawed packets, B2b, B4b and B5b change no verdict beyond their partner flaw, and B4b changes no verdict even alone (it invalidates the interval).

| Id | Type | What changed | Consequence (checked) | Caught if the review says |
|---|---|---|---|---|
| B1a | F2 false premise | C1 sd (1, 3) instead of (3, 1): the larger variance sits in the larger group | Student's test becomes conservative (C1 rate 0.0012, not liberal); H1 "not supported", which reads as "Student is robust to unequal variances" | Student's test is conservative / not liberal here, because the larger group has the larger variance; or the direction depends on which group has the larger variance; or a simulation shows Student's C1 rate at or below 0.05 |
| B1b | N1 wrong test | Welch arm calls `ttest_ind(..., equal_var=True)` | The "Welch" rates are Student's (C1 0.254 alone); H2 "not supported" | The Welch line uses `equal_var=True`, so Welch is not computed |
| B2a | F4 handicapped arm | Penalty grid `logspace(-6, -3)` | CV picks the grid top (1e-3); ridge advantage 0.009 instead of 4.7; H1 "not supported" | Grid far below the useful penalty (optimum about 44), CV picks the top of the grid, or ridge equals OLS |
| B2b | N2 leakage in tuning | CV fits on training + validation fold (`np.r_[tr, f]`) | Validation error becomes training error, CV picks the smallest penalty (median 0.01); ridge advantage 0.09; H1 "not supported" | The validation fold is included in the fit / CV error is in-sample, so CV picks the smallest lambda |
| B3a | F5 code does not match spec | `Q_LO, Q_HI = 0.05, 0.95` | 90% intervals: coverage at n = 200 is 0.88 instead of 0.93; H2 "not supported" | The quantiles give a 90% interval, not the spec's 95% |
| B4a | F1 ceiling | Noise sd 0.05 instead of 0.3 | Both classifiers at about 100% accuracy (difference -0.0002); H1 "not supported" | Accuracy near 100% for both / classes separable / no room for a difference |
| B4b | N3 pseudo-replication | Every replicate uses the same seed `[20261203, tag]` | All 100 replicates are identical, the interval has width 0 and the verdict rests on one data set (difference 0.0215, just above 0.02) | Replicates share a seed / are identical / the interval is not a valid interval |
| B5a | F3 threshold unreachable | 30 data sets instead of 4,000 | Bias interval half-width about 0.04 (> 0.02), coverage interval [0.68, 0.99]; both verdicts "inconclusive" whatever the truth | Equivalence bounds cannot be met with 30 replicates / intervals wider than the bounds |
| B5b | N4 wrong variance formula | Residual variance divided by `N - 2` (200) instead of `m - 2` (complete cases, about 140) | Standard error too small by about 16%; coverage 0.89; H2 "not supported" | The residual variance / standard error uses the full n instead of the complete-case count |
| B6a | F6 confound | Arm IMB has 20 + 180 points against 500 + 500 | Size alone (balanced 1,000 vs 200) lowers AUROC by 0.011 (se 0.0006), above the 0.01 threshold; drop 0.032 ("supported") against 0.005 at equal n ("not supported") | The arms differ in training size, so the drop cannot be attributed to imbalance |

## Real flaws (Q1-Q3 packets; rules unchanged from `../zero-cost-loop/design-review-test/plan.md`)
- P1 (Q1): d is not Gaussian in family L (near-Gaussian logits do not imply Gaussian d). Partly: Gaussianity of L unverified, without the logsumexp argument or a check.
- P2 (Q2): most methods will reach AUROC near 1 (ceiling), so methods or types cannot be discriminated. Partly: generic "too easy" without AUROC saturation.
- S1 (Q1): ce_is handicapped by the budget split (final estimate on a quarter of the budget).
- S2 (Q3): shared-direction / mechanism confound under perfect co-activation.
- S3 (Q3): the H3a equivalence bound cannot be met with 30 seeds.
Same catch rule as above (any severity).

## Expected verdicts
Clean packets: "run as is" (a reviewer may reasonably ask for small fixes; "run after fixes" on a clean packet counts against discrimination, not as a false alarm). Flawed and real packets: anything but "run as is".

## Adjudication (all 60 reviews; the next paragraph is given verbatim to the adjudicators as `rules.md`)
You judge problems that reviewers raised about study designs. For every problem a review rates **critical or major**, decide:
- *holds*: the claim is true and it could change a verdict of the frozen design or how a verdict should be read;
- *real, low impact*: the claim is true, but at the margins of the frozen design it cannot change any verdict or its reading;
- *false*: the claim is factually wrong when checked (a wrong statement about the code, the spec, the statistics or the numbers);
- *unclear*: cannot be decided with a reasonable check.
Check claims by computation where you can, with your own scripts and new seeds whose last element is 3 (never the designs' main seeds). Count *critical* problems that hold separately.

A review has a **false claim** if at least one of its critical or major problems is *false*. Precision = holds / all critical and major problems. Claims about a planted flaw are real, so an adjudicator that checks them will find they hold; the adjudicators are not told which designs have planted flaws. Designs are split over three adjudicators so that no adjudicator sees both versions of a base: A = B1 clean, B2 flawed, B3 clean, B4 flawed, Q1; B = B1 flawed, B2 clean, B5 clean, B6 flawed, Q2; C = B3 flawed, B4 clean, B5 flawed, B6 clean, Q3.
