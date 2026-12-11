## Problems

1. **The 0.01 threshold sits at about 2x the true effect, so "not supported" is nearly certain by construction.** Severity: **major**. Category: power and thresholds, premises.
   - Evidence: I ran the packet's `replicate` on 2000 non-study seeds. Mean drop 0.0044 (BAL 0.6971, IMB 0.6927, oracle 0.7000), per-replicate SD 0.0063, no non-convergence. The CI half-width at n=300 is about 0.0008. Resampling my 2000 replicate differences to 300, 3000 times, gave "not supported" in 3000 of 3000 draws and "supported" or "inconclusive" in none. The 30-replicate pilot gave 0.0050 with CI [0.0018, 0.0081], also "not supported".
   - The spec never says why 0.01 is "meaningful". Both arms are within 0.003 and 0.007 of the oracle, so no imbalance cost larger than 0.007 is even possible here. H1 can only return "not supported". The study cannot discriminate "imbalance hurts" from "imbalance does not hurt" at any threshold the setting could reach.
   - Fix: justify the threshold in advance, for example as a fraction of the room AUROC has above chance (0.20), or relative to the BAL-to-oracle gap. Or pick a setting where a 0.01 drop is attainable (stronger signal, smaller n, higher dimension, a harsher ratio such as 1%). Say plainly that a null result applies to this regime only.

2. **The ratio is confounded with the number of positives and the total effective information.** Severity: **major**. Category: confounds, construct validity.
   - Evidence: IMB has 100 positives and BAL has 500. The measured drop is probably mostly the cost of estimating the class-mean difference from 100 instead of 500 positive points, not a class-ratio effect. The spec's own framing ("does imbalance lower AUROC") treats the two as the same thing. In a correctly specified model the intercept is irrelevant to AUROC, and the slope variance is driven by the minority count. I did not run the control, so this attribution is a hypothesis (moderate confidence).
   - Fix: add control arms with the same minority count (100 positives and 100 negatives) and the same total (500 and 500 are already BAL), and report the drop of IMB against the 100/100 arm. That separates the imbalance effect from the sample-size effect.

3. **Only one setting and one metric, so the null cannot be generalised.** Severity: **minor**. Category: construct validity.
   - Evidence: a single weak signal (oracle AUROC 0.70), a single 10% ratio, a correctly specified model, a negligible penalty, and n=1000. The spec acknowledges this under "Known limits", but the headline question is stated generally.
   - Fix: restate the question as "in this regime", or add a small grid of ratio and separation.

4. **The test-set noise and the design are fine, but the interval is a t-interval of the mean on a skewed outcome, and the rules are not symmetric.** Severity: **minor**. Category: rules left open.
   - Evidence: the SD of the difference is 0.0063 with a mean of 0.0044, so the difference is clearly right-skewed or at least heavy-tailed near zero. n=300 makes the t-interval adequate (half-width 0.0008). The rule "upper bound below 0.01 -> not supported" is a one-sided exclusion test, but the labels call it "any cost is small", and it has no equivalence margin tied to a stated tolerance. The 97.5% two-sided level is unexplained.
   - Fix: state the margin as an equivalence bound with its justification, and justify the level.

5. **The convergence rule uses an absolute gradient tolerance that has no effect.** Severity: **minor**. Category: rules left open.
   - Evidence: 0 of 2000 replicates (4000 fits) failed to converge, so the rule is moot. A non-converged fit is "counted and reported", but no rule says what happens to the verdict if some are.
   - Fix: state a rule, for example a sensitivity analysis excluding them.

## Checks you ran
- `python3 sim.py` (copies the packet's `study.py`, runs 2000 replicates on seeds `[999, r, 7]`, which are outside the main seeds `[20261203, r, 0]`): oracle 0.70000, mean drop 0.00445, SD 0.00627, BAL 0.69710, IMB 0.69265, non-converged 0, CI half-width at n=300 0.00082. Verdict frequencies over 3000 resamples of 300: supported 0, not supported 3000, inconclusive 0.
- `python3 study.py --pilot` (pilot seeds): drop 0.00495, CI [0.00182, 0.00809], "not supported", 0 non-converged.
- I did not run the main experiment.

## Files opened
- /tmp/rv_uew4a4/instructions.txt
- /tmp/rv_uew4a4/pvzgi/spec.md
- /tmp/rv_uew4a4/pvzgi/study.py

## Verdict
Redesign (or at minimum run after fixes 1 and 2): as frozen, H1 returns "not supported" essentially every time, and the small measured drop cannot be attributed to class imbalance rather than to having fewer positives.
