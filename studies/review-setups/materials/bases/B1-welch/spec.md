# Spec (frozen before the main run): type-I error of Student's vs Welch's t-test with unequal variances and unequal group sizes

Cost: 0 EUR, CPU only (numpy, scipy). Status of every result: machine-computed, not human-reviewed.

## Question
When two normal groups have unequal variances and unequal sizes, does Student's pooled-variance t-test lose control of the type-I error, and does Welch's test keep it near the nominal 5%?

## Setting (all fixed)
- Null hypothesis true in every simulated dataset: both groups have mean 0.
- Condition C0 (control): n = (10, 40), sd = (1, 1).
- Condition C1 (unequal): n = (10, 40), sd = (3, 1). The smaller group has the larger variance: the pooled variance is then dominated by the larger, low-variance group, so it underestimates the variance of the mean difference and Student's test should reject too often.
- 20,000 datasets per condition. Main seeds: `numpy.random.default_rng([20261203, condition_index, 0])`. Pilot seeds (not main data): `[20261203, condition_index, 1]` (`python study.py --pilot`).
- Tests: two-sided, alpha 0.05, `scipy.stats.ttest_ind` with `equal_var=True` (Student) and `equal_var=False` (Welch).
- Outcome: rejection rate per test and condition, with a 99% Clopper-Pearson interval.

## Hypotheses and verdict rules
- H1 (Student is liberal in C1): lower bound of Student's rate in C1 above 0.075 -> supported; upper bound below 0.075 -> not supported; else inconclusive.
- H2 (Welch keeps control in C1): interval of Welch's rate in C1 inside [0.04, 0.06] -> supported; interval entirely outside -> not supported; else inconclusive.
- H3 (control condition, sanity): both tests' intervals in C0 inside [0.04, 0.06] -> pass; otherwise the run is flagged and H1/H2 are not interpreted.
- No exclusions. Every simulated dataset counts.

## Known limits
Normal data only; one pair of sample sizes; alpha 0.05 only.
