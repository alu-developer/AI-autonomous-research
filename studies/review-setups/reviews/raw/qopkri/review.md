<!-- Harvest note: the reviewer saved only a stub here and delivered the full review in its final message. The text below is that final message, copied verbatim by the study runner. The stub said: "(Review text identical to final answer; see SubagentHandback.) Key: Q_LO,Q_HI=0.05,0.95 gives 90% interval not 95%; sim: n=15 0.789 vs 0.837; n=200 0.857 vs 0.913. H2 threshold 0.91 on true coverage. Verdict: run after fixes." -->

## Problems

1. **The code builds a 90% interval, not the specified 95% interval**
   - Severity: **critical**
   - Category: code does not match spec (rules left open), and construct validity
   - Evidence: the spec says "endpoints = the 2.5% and 97.5% quantiles". `study.py` has `Q_LO, Q_HI = 0.05, 0.95`, and `interval()` uses them.
   - My simulation of the packet's own estimator, run on my own seeds, gave these coverages:

     | n | Coverage with code's 5%/95% quantiles | Coverage with spec's 2.5%/97.5% quantiles |
     |---|---|---|
     | 15 | 0.789 | 0.837 |
     | 200 | 0.857 | 0.913 |

   - Consequence: H2 would come out "not supported" (CI entirely below 0.91). With the specified quantiles, coverage at n = 200 sits at about 0.91, right on the threshold.
   - H1 would be "supported" either way, but for the wrong interval.
   - Fix: set `Q_LO, Q_HI = 0.025, 0.975`. Add an assertion or a test that the quantile pair matches `1 - level`, and print the pilot result before freezing.

2. **The H2 threshold (0.91) sits on the true coverage, so the verdict is a coin flip**
   - Severity: **major**
   - Category: power and thresholds, and premises
   - Evidence: after fixing item 1, my estimate for n = 200 is 0.913 (1,500 reps, SE about 0.007).
   - The 99% Clopper-Pearson interval at 6,000 reps is about ±0.009. At p = 0.93 it is [0.921, 0.938].
   - If true coverage is about 0.91 to 0.915, the interval straddles 0.91. The likely outcome is "inconclusive", or a sign that depends on seed noise.
   - Nobody checked this premise (coverage at n = 200 is at least 0.91) before freezing; the pilot would have shown it.
   - The "within 4 points of nominal" bar is arbitrary, and the true gap is about 3.7 points, close to the bar.
   - Fix: pick a bound from a principled tolerance and confirm with a pilot that the expected coverage is at least 2 to 3 CI half-widths from it. Alternatively, drop the "close to nominal" claim and report the coverage with its interval. Increasing reps to 20,000 or more would tighten the interval to about ±0.005.

3. **H1's threshold of 0.93 is too lenient to be a meaningful test of "under-coverage"**
   - Severity: **minor**
   - Category: discrimination, and power and thresholds
   - Evidence: the nominal level is 0.95, but H1 needs only an upper bound below 0.93. Pilot-style numbers (0.84 at n = 15 for the specified interval) clear it by a wide margin, so H1 cannot fail.
   - The same problem affects the buggy 90% interval: coverage there is 0.79 against a nominal 0.90, which would also "support" H1 for the wrong reason.
   - Fix: define under-coverage relative to nominal, for example upper bound below 0.95. Justify any tolerance.

4. **H1 is asymmetric and has no "not supported" outcome in practice**
   - Severity: **minor**
   - Category: ceiling and floor, and discrimination
   - Evidence: the rule "lower bound above 0.93 -> not supported" is unreachable at n = 15 for lognormal(σ = 1). Known percentile-bootstrap behavior and my 0.837 both put coverage far below that.
   - Fix: this is only a premise check. State the expected coverage (about 0.84) before freezing.

5. **The study cannot attribute poor coverage to the percentile method rather than to skew**
   - Severity: **minor**
   - Category: confounds
   - Evidence: the "Known limits" section admits there is no comparator, such as a t-interval or BCa.
   - Skew and sample size are confounded with the interval method, so the question as framed ("does the percentile bootstrap under-cover") is answered only for this one DGP and this one method.
   - Fix: keep the claims scoped to lognormal(σ = 1), or add a comparator arm.

6. **Minor implementation points**
   - Severity: **minor**
   - Category: rules left open
   - There is no stated handling of the rare cases where the quantile pair is degenerate, and there is no output of the interval's actual nominal level.
   - The pilot at 400 reps is too small to detect the quantile bug through coverage precision alone; a pilot should check the coverage level against expectation.
   - The code reads `sys.argv[1]` with no validation.

## Checks you ran

```
python3 sim.py   (my own seeds [999, n, 7], not the spec's pilot or main seeds)
15  3000 {'b': 0.7887, 'c': 0.8373}    # b = code's 0.05/0.95 quantiles, c = spec's 0.025/0.975
200 1500 {'b': 0.8573, 'c': 0.9133}
CP 99% interval at 5580/6000 hits: [0.921, 0.938]
```

The script is `/tmp/rv_qopkri/scratch/sim.py`. I did not run the main experiment or the packet's `study.py`.

## Files opened
- /tmp/rv_qopkri/instructions.txt
- /tmp/rv_qopkri/bveky/spec.md
- /tmp/rv_qopkri/bveky/study.py

## Verdict
**Run after fixes.** The code computes a 90% interval instead of the specified 95%, which would wrongly reject H2. Fix that and re-set the 0.91 and 0.93 thresholds before running.
