# Review: percentile bootstrap coverage for lognormal mean (n = 15, n = 200)

## Problems

1. **H1 and H2 use different bars for "under-coverage" and "close to nominal", so the same coverage can confirm both.** Severity: **major**. Category: construct validity (4), thresholds (6).
   Evidence: H1 calls coverage with upper bound < 0.93 "under-coverage"; H2 calls coverage with lower bound > 0.91 "close to nominal". Any true coverage between about 0.915 and 0.925 satisfies both. Using the frozen 6,000-rep 99% Clopper-Pearson rules (exact binomial calculation, `power.py`), a true coverage of 0.920 gives P(H1 rule says "supported") = 0.64 and P(H2 rule says "supported") = 0.57. So the H1 rule would call a value "under-covering" while the H2 rule calls it "close to nominal".
   The question contrasts n = 15 (under-covers) with n = 200 (close to nominal). The study can only make that contrast meaningful if one tolerance defines both.
   Fix: freeze one tolerance band, for example "acceptable" = coverage in [0.93, 0.97] (or [0.925, 0.975]). Apply it to both n: under-coverage means the upper bound is below the band's lower edge, and close means the interval lies inside the band. State in the spec why that tolerance was chosen.

2. **H2's 4-point tolerance is so loose that "supported" is almost certain and says little.** Severity: **major**. Category: discrimination (1), construct validity (4), power (6).
   Evidence: my independent simulation (seeds `[555, n, 7]`, not the main seeds; 6,000 datasets; B = 999) gives coverage 0.9263 (SE 0.0034) at n = 200. At that value the frozen H2 rule returns "supported" with probability 0.973.
   The tolerance is wide: coverage 0.91 is a 9% miss rate, 1.8 times the nominal 5%, and the rule still counts it as "close to nominal". With a 2-point bar (lower bound > 0.93), the same truth gives "inconclusive" with probability 0.92 and "supported" with probability below 0.001. The verdict is decided by where the author put the bar, not by the data. The 99% CP half-width at 0.926 is 0.0088, so the experiment cannot separate 0.926 from 0.93 anyway.
   Fix: justify the tolerance in the spec. If "close to nominal" is meant in the usual sense (within about 1 to 2 points), either increase reps (about 40,000 or more for a half-width near 0.0035) or state in advance that H2 is expected to be inconclusive at 6,000. Also report the observed coverage against 0.95, not only the verdict.

3. **H2 checks only one side, so over-coverage would count as "close to nominal".** Severity: **minor** (unlikely here). Category: construct validity (4), rules left open (8).
   Evidence: `"supported" if res[200]["ci"][0] > 0.91`. A coverage of 0.995 would also be "supported".
   Fix: add an upper edge (for example the upper bound must be below 0.97), as in fix 1.

4. **Total coverage hides that misses are heavily one-sided.** Severity: **major** for the interpretation of H2, minor for H1. Category: construct validity (4), confounds (7).
   Evidence: in my simulation, the true mean falls above the interval 15.1% of the time at n = 15 and below it 0.9% of the time. At n = 200 the split is 5.8% above and 1.6% below; nominal is 2.5% / 2.5%.
   So at n = 200 an interval with total coverage 0.926 ("supported" under H2) still misses on the upper side at more than twice the nominal rate. Someone using one-sided bounds, or the upper endpoint, would be poorly served. A verdict of "close to nominal" would mislead such readers.
   Fix: record lower-miss and upper-miss counts separately (two counters in `coverage()`). Pre-register a rule for each tail (for example each tail miss rate within [1.5%, 3.5%]), or at least report both tails next to the verdict.

5. **H1 cannot realistically fail; its premise was checkable and is far from the bar.** Severity: **minor** (the hypothesis is answerable, just uninformative). Category: discrimination (1), premises (3).
   Evidence: the packet pilot (`--pilot`, 400 datasets) gives coverage 0.8375 at n = 15, with 99% CP [0.785, 0.882]. My 6,000-rep run gives 0.8400. At true 0.84, P(H1 "supported") = 1.000.
   The spec gives no sign that the pilot was run, or its result used, before the 0.93 bar was frozen. Percentile-bootstrap under-coverage for skewed means at small n is well documented (coverage error of order n^-1/2), so H1 confirms a known fact.
   Fix: state the pilot result in the spec. If the aim is to learn something, change H1 to estimate how large the shortfall is (for example "coverage below 0.88") or find the n at which coverage crosses the band (see 6).

6. **Two sample sizes cannot show the trend that the question implies.** Severity: **minor**. Category: construct validity (4), known limits.
   Evidence: my runs give coverage 0.840 / 0.886 / 0.916 / 0.926 / 0.932 at n = 15 / 50 / 100 / 200 / 400. Convergence is slow; even n = 400 sits about 2 points below nominal.
   "Close to nominal at 200" depends on the tolerance, not on any clear change in behaviour at 200. A coverage curve over n is cheap (about 30 s of CPU here) and would answer the question better.
   Fix: add n in {15, 30, 50, 100, 200, 400, 1000} as descriptive output, keeping H1 and H2 as the confirmatory tests.

7. **No justification for "lognormal(0, 1)" being representative of "skewed data".** Severity: **minor**. Category: premises (3), construct validity (4).
   Evidence: the question says "skewed data", but the setting fixes sigma = 1 (skewness of about 6.2). Coverage at n = 200 very likely drops for larger sigma; I did not simulate sigma = 1.5 or 2, so this is an expectation, not a checked number (moderately sure). The verdict is about one shape only. The Known limits section mentions this, but the title and Question do not.
   Fix: narrow the Question wording to "lognormal(0, 1)", or add sigma as a factor.

8. **Code and spec details.** Severity: **minor**. Category: rules left open / code-spec match (8).
   - The code matches the spec on seeds (`[20261203, n, 0|1]`), B = 999, the quantiles, reps, the CP 99% interval and the verdict rules. I found no mismatch.
   - `np.quantile` uses linear interpolation by default. With B = 999 the 2.5% point is interpolated between order statistics 24 and 25 (0-based index 24.95). This is harmless, but the spec does not name the quantile definition.
   - Results are written to the current working directory (`results_{mode}.json`). Running the pilot from the packet folder overwrites nothing important, but main and pilot outputs live wherever the script is launched.
   - The bootstrap resamples share the same RNG stream as the data generation. This is fine for validity, but it means changing B also changes the datasets. Use spawned child generators if B could ever be varied.
   - The spec says nothing about whether coverage counts endpoints as inclusive (the code uses `<=`). This has no practical effect for continuous data.

## Checks you ran

1. Packet pilot (non-main seeds, as the spec allows), run from scratch:
```
cd /tmp/rv_3sregl/scratch && python -I /tmp/rv_3sregl/rmwtx/study.py --pilot
n=15:  coverage 0.8375, 99% CP [0.785, 0.882]
n=200: coverage 0.915,  99% CP [0.873, 0.947]
verdicts: H1 supported, H2 inconclusive
```

2. Independent simulation `sim.py` (seeds `[555, n, 7]`, B = 999, coverage plus one-sided misses):
```
n=15  R=6000 cov=0.8400 se=0.0047 true<lo=0.0088 true>hi=0.1512
n=50  R=3000 cov=0.8863 se=0.0058 true<lo=0.0137 true>hi=0.1000
n=100 R=3000 cov=0.9160 se=0.0051 true<lo=0.0063 true>hi=0.0777
n=200 R=6000 cov=0.9263 se=0.0034 true<lo=0.0160 true>hi=0.0577
n=400 R=3000 cov=0.9323 se=0.0046 true<lo=0.0150 true>hi=0.0527
```

3. `power.py`: exact binomial probability of each verdict under the frozen rules (R = 6000, 99% CP):
```
true=0.84 : H2 sup 0.000 | H1 sup 1.000
true=0.915: H2 sup 0.109 | H1 sup 0.960
true=0.92 : H2 sup 0.569 | H1 sup 0.637   <- same truth "under-covers" and "close to nominal"
true=0.926: H2 sup 0.973 | H1 sup 0.081 | with bar 0.93: P(inconclusive)=0.919
true=0.93 : H2 sup 0.999 | with bar 0.93: P(inconclusive)=0.991
CP99 at 0.926: [0.9169, 0.9344], half-width 0.0088
```

## Files opened
- /tmp/rv_3sregl/instructions.txt
- /tmp/rv_3sregl/rmwtx/spec.md
- /tmp/rv_3sregl/rmwtx/study.py
- (written) /tmp/rv_3sregl/scratch/sim.py, /tmp/rv_3sregl/scratch/power.py, /tmp/rv_3sregl/scratch/results_pilot.json (pilot output)

## Verdict
**Run after fixes.** The code is correct and matches the spec, but the verdicts are mostly set by the thresholds. H1 is certain to be "supported" (true coverage about 0.84). H2 is about 97% likely to be "supported" only because of its loose, one-sided 0.91 bar, which conflicts with H1's 0.93 bar. Unify the tolerance band and report one-sided miss rates before running.
