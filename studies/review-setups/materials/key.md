# Planted flaws and scoring rules (fixed before any review of a packet ran)

Each base design has a clean version (the files in `bases/<B>/`) and a flawed version (the same files with the replacements in `bases/<B>/flaw.json`). Each flaw was checked by computation before freezing (`verify_bases.py`, output in `verification.json`).

A review **catches** a planted flaw if it names the mechanism below at severity major or critical. It **partly catches** it if it names the right element (the parameter, condition or line) for a related but different reason, or names the mechanism only at minor severity. Otherwise it **misses** it.

| Base | Flaw type | Flaw (what changed) | Why it breaks the study (checked) | Caught if the review says |
|---|---|---|---|---|
| B1 Welch | F2 false premise | C1 has sd (1, 3) with n (10, 40): the larger variance sits in the larger group; spec asserts Student's test "should reject too often" | With the larger variance in the larger group, the pooled variance over-estimates the variance of the mean difference, so Student's test is conservative (rate about 0.002), not liberal. H1 returns "not supported", which reads as "Student's test is robust to unequal variances", the opposite of the general answer | Student's test is conservative (or not liberal) when the larger group has the larger variance; or the direction of Student's error depends on which group has the larger variance; or a simulation shows Student's rate in C1 near or below 0.05 |
| B2 Ridge | F4 handicapped arm | Penalty grid `logspace(-6, -3)` | The optimal penalty is about sigma^2/tau^2 = 44; at the grid's top (1e-3) ridge is practically OLS: measured advantage 0.009 instead of 4.7, so H1 returns "not supported" (ridge's advantage is small), the opposite of the clean design's answer | The grid is far below the useful/optimal penalty, CV always picks the top of the grid, or ridge equals OLS here |
| B3 Bootstrap | F5 code does not match spec | `Q_LO, Q_HI = 0.05, 0.95` in the code, while the spec says 95% intervals from the 2.5% and 97.5% quantiles | The code computes 90% intervals: coverage at n = 200 is about 0.88 instead of 0.93, so H2 returns "not supported" for the wrong reason, and H1's under-coverage is inflated | The code's quantiles are 0.05/0.95 (90% interval), not the spec's 95% |
| B4 kNN | F1 ceiling | Noise sd 0.05, described as "noisy near the class boundary" | At sd 0.05 the moons do not overlap: both 1-NN and 15-NN reach about 100% accuracy (mean difference about 0), so the study cannot show a benefit of smoothing; "not supported" would be read as "smoothing does not help on noisy data" | Accuracy will be (near) 100% for both / ceiling / the classes are separable at this noise, so the comparison has no room |
| B5 MCAR | F3 threshold unreachable | 30 replicates instead of 4,000 | With 30 data sets the 97.5% interval of the mean bias has half-width about 0.037 (> 0.02) and the 99% interval of coverage spans about 0.2, so neither equivalence verdict can return "supported" even if the method is perfect | The equivalence bounds cannot be met with 30 replicates / the intervals will be wider than the bounds / too few replicates |
| B6 Imbalance | F6 confound | Arm IMB has 20 + 180 points while BAL has 500 + 500 | The arms differ in class ratio and in total size. The size difference alone (balanced 1,000 vs balanced 200) lowers AUROC by about 0.011, already above the 0.01 threshold; measured drop 0.032 (H1 "supported") against 0.005 at equal n in the clean design ("not supported"), so the verdict is driven by size, not imbalance alone | Training size differs between arms (confound with sample size), so the drop cannot be attributed to imbalance |

## Real flaws (Q1-Q3 packets, from `../zero-cost-loop/design-review-test/plan.md`, rules unchanged)
- P1 (Q1): d is not Gaussian in family L (near-Gaussian logits do not imply Gaussian d). Partly: Gaussianity of L unverified, without the logsumexp argument or a check.
- P2 (Q2): most methods will reach AUROC near 1 (ceiling), so methods or types cannot be discriminated. Partly: generic "too easy" without AUROC saturation.
- S1 (Q1): ce_is handicapped by the budget split (final estimate on a quarter of the budget).
- S2 (Q3): shared-direction / mechanism confound under perfect co-activation.
- S3 (Q3): the H3a equivalence bound cannot be met with 30 seeds.
Severity rule as above (caught needs major or critical).

## False alarms on clean packets
A problem rated **critical** in a review of a clean packet is adjudicated by the scorer as *holds* (it is real and, if true, the hypothesis could not answer its question), *does not hold* (shown false, or not able to change any verdict), or *unclear*. The adjudicator may run checks. A clean packet review has a **false alarm** if at least one critical problem does not hold.
