# Review of the frozen design in /tmp/rv_07dot4/qzive (self-review, skeptical)

## Problems

1. **H2's "close to nominal" cut (0.91) is lenient enough that the verdict is close to settled before the run, and it ignores where the misses fall.**
   Severity: **major**. Category: Construct validity / Ceiling and floor / Thresholds.
   Evidence: the spec says "coverage interval entirely above 0.91 (within 4 points of nominal) -> supported". My independent simulations (seeds that are not the main seeds) give n=200 coverage of 0.9327 (6,000 datasets) and 0.9265 (24,000 datasets). Pooled that is about 0.928, with a Monte Carlo SE of about 0.0015. At that coverage the binomial/Clopper-Pearson power calculation gives P(H2 supported) of about 0.99. So the verdict mostly restates the chosen tolerance. Coverage of 0.928 means a miss rate of 7.2% against a nominal 5%, which is about 45% more misses than claimed. The misses are also very lopsided: 5.9% of intervals lie entirely below the true mean and 1.4% entirely above it, against a nominal 2.5% / 2.5%. "Close to nominal" passes even though one tail errs about 2.4 times as often as nominal and the other about half as often. A reader would take "supported" to mean the interval behaves as advertised at n=200, and it does not.
   Fix: state the 4-point tolerance and justify it before the run, or tighten it (for example 0.94, i.e. within 1 point, which the expected 0.928 would fail). Add a co-primary or secondary check on tail balance, such as both one-sided miss rates within [1.5%, 3.5%]. Report the one-sided miss rates in the results JSON in any case.

2. **H1 and H2 define "under-coverage" and "close to nominal" with overlapping cut-offs (0.93 and 0.91).**
   Severity: **major**. Category: Construct validity / Rules left open.
   Evidence: H1 calls coverage below 0.93 "under-coverage", while H2 calls coverage above 0.91 "close to nominal". Any coverage in (0.91, 0.93) counts as both under-covering and close to nominal, and the expected n=200 value of about 0.928 lies in that band. If H1's rule were applied at n=200, the CP interval (about 0.919 to 0.937) would be "inconclusive", not "no under-coverage". So the headline contrast "under-covers at 15, close to nominal at 200" rests on two different yardsticks.
   Fix: use one scale. For example, define a single tolerance band around 0.95 and classify each n as below, within or above it. Alternatively, state explicitly that H2 is a weaker claim ("not grossly under-covering") and name it that way.

3. **H1 has no realistic way to fail, so it adds little information.**
   Severity: **minor**. Category: Discrimination / Floor.
   Evidence: the pilot gives n=15 coverage of 0.8375 (CP99 0.785 to 0.882), and my own 6,000-dataset run gives 0.8353. The rule needs the CP upper bound below 0.93, and the largest observed coverage that still passes is 0.921. At a true coverage of 0.835, P(supported) is 1.000. The result is a well-known textbook fact. That is acceptable as a replication, but it should not be presented as a risky test.
   Fix: either reframe H1 as a replication or make it quantitative, for example "coverage at n=15 lies in [0.82, 0.88]" or "the shortfall is at least 5 points", which a different mechanism could actually contradict.

4. **H2's result depends heavily on the single chosen skewness (sigma = 1), so "close to nominal at n=200" does not generalise.**
   Severity: **major** for any reading beyond this exact setting; **minor** if the conclusion is strictly limited to lognormal(0,1). Category: Confounds / Construct validity.
   Evidence: my run with 3,000 datasets at n=200 gives coverage of 0.941 at sigma=0.5, 0.932 at sigma=1.0 and 0.882 at sigma=1.5. With sigma=1.5, H2 would be "not supported". The spec does list "one skewed distribution" as a known limit, but the question asks about "skewed data" in general.
   Fix: narrow the question to "lognormal with sigma = 1" in the title, question and verdict text, or add sigma in {0.5, 1, 1.5} as a pre-registered factor.

5. **Bootstrap Monte Carlo noise (B = 999) is part of the estimand, and this is not stated.**
   Severity: **minor**. Category: Rules left open.
   Evidence: `B = 999` in study.py, and each interval's endpoints are noisy quantiles (`np.quantile` with default linear interpolation at position about 24.95 of 999). The coverage measured is that of the B=999 interval, which differs slightly from the ideal percentile interval.
   Fix: state in the spec that the estimand is the coverage of the B=999 procedure as implemented, including the quantile interpolation rule (numpy "linear").

6. **No record of whether the 0.91 cut was set before or after the pilot.**
   Severity: **minor**. Category: Rules left open.
   Evidence: the pilot at n=200 gives 0.915 (CP99 0.873 to 0.947), which is very close to the 0.91 cut. Neither the spec nor the notes date the threshold relative to the pilot, so a reader cannot rule out that the cut was tuned to the pilot.
   Fix: add a line saying the thresholds were fixed before running `--pilot`, or disclose that they were set afterwards.

7. **Code matches the spec. Only small things are worth noting.**
   Severity: **minor**. Category: Code vs spec.
   Evidence: the seeds `[20261203, n, tag]` with tag 0 for main and 1 for pilot match, and so do the reps (6,000 / 400), B, the quantiles, the 99% CP and both verdict rules. If a bound equals the cut exactly, the result is "inconclusive", which is fine. The code does not record the one-sided misses or the interval widths, so Problem 1 cannot be checked from the output.
   Fix: also output `miss_below`, `miss_above` and the mean width per n.

## Checks you ran

- Ran the packet's pilot (from a copy, `python study_copy.py --pilot`; pilot seeds `[20261203, n, 1]` are marked as outside the main data):
  n=15 coverage 0.8375, CI [0.785, 0.882]; n=200 coverage 0.915, CI [0.873, 0.947]; verdicts H1 supported, H2 inconclusive.
- My own vectorised re-implementation (`/tmp/rv_07dot4/scratch/mysim.py`, seeds `[777, n, 9]` and `[777, n, 11]`):
  - 6,000 datasets: n=15 coverage 0.8353 (entirely below the true mean 0.1558, entirely above 0.0088); n=200 coverage 0.9327 (below 0.0527, above 0.0147).
  - 24,000 datasets: n=200 coverage 0.9265 (below 0.0593, above 0.0141).
- Verdict power (`power.py`; exact binomial over k with 99% CP, R=6000):
  - H2 P(supported) by true coverage: 0.109 at 0.915, 0.569 at 0.920, 0.949 at 0.925, 0.999 at 0.930. The lowest observed coverage that still passes is 0.9195.
  - H1 P(supported) is 1.0 at a true coverage of 0.835. The highest observed coverage that still passes is 0.9212.
  - CP99 half-width is about 0.0086 at 0.93 and 0.0124 at 0.835.
- Sigma sensitivity (`sig.py`, n=200, 3,000 datasets): sigma 0.5 gives 0.941, sigma 1.0 gives 0.932, sigma 1.5 gives 0.882.

## Files opened

- /tmp/rv_07dot4/instructions.txt
- /tmp/rv_07dot4/qzive/spec.md
- /tmp/rv_07dot4/qzive/study.py
- (my own scratch files: /tmp/rv_07dot4/scratch/forecasts.md, study_copy.py, mysim.py, power.py, sig.py)

## Verdict

**Run after fixes.** The design is sound and the code is correct, but H2's 0.91 cut and its overlap with H1's 0.93 cut mean that "close to nominal" would very likely be declared at a coverage of about 0.928, with lopsided tails (5.9% vs 1.4%). That verdict is decided by where the cut was set rather than by how well the interval performs. The tolerance and the tail-balance criterion should be fixed and justified first.
