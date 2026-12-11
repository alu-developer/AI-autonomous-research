# Review: 15-NN vs 1-NN on noisy two-moons (pre-registered spec)

## Problems

1. **H1 is a foregone conclusion: the frozen test cannot come out any other way.** Severity: **major**. Category: Discrimination / Power.
   Evidence: the packet's own pilot (seeds `[20261203, rep, 1]`, 20 reps) already gives diff = 0.0344 [0.0295, 0.0393], verdict "supported". I simulated the full 100-replicate procedure 100 times on non-main seeds: mean diff 0.0354, SD of the study mean 0.0014, mean CI half-width 0.0030, **P(supported) = 1.00, P(not supported) = 0.00, smallest lower bound 0.0293** (all 100 above the 0.02 threshold). This is also what theory predicts. At noise 0.3 the Bayes error is about 8.5%. The Cover–Hart bound puts asymptotic 1-NN error near 2R(1−R) ≈ 15%, while k-NN with moderate k approaches R. The main run will add no information beyond the pilot.
   Fix: if the goal is only to confirm a textbook result, say so and treat it as a demonstration. To learn something, pre-register a quantity whose value is actually uncertain, such as the noise level or training size at which the advantage crosses 0, or how the advantage scales with noise (see 2).

2. **The mechanism in the question ("when classes overlap", "1-NN memorises noisy points") is not tested.** Severity: **major**. Category: Construct validity / Confounds.
   Evidence: the spec uses a single noise level (0.3), so there is no condition with little or no overlap to compare against. A positive difference at one noise level could come from overlap-driven memorisation, or simply from 15-NN being closer to the optimal k for n = 200 under any noise. My noise sweep (20 reps each, n = 200, non-main seeds): diff = −0.0016 (noise 0.1, Bayes acc 0.9994), +0.0106 (0.2), +0.0297 (0.3), +0.0551 (0.4), +0.0715 (0.5). The mechanism claim looks plausible, but the frozen design would never show it. H1's title "smoothing helps on overlapping classes" would be "supported" without overlap playing any demonstrated role.
   Fix: add at least one low-overlap arm (for example noise 0.1) and pre-register an interaction hypothesis: the diff at noise 0.3 minus the diff at noise 0.1 is above a stated margin. Alternatively, regress the diff on the Bayes error across 3 or more noise levels.

3. **The answer depends on n and k, but the question is phrased generally.** Severity: **minor** (the "Known limits" section acknowledges it, but the headline would overreach). Category: Confounds / Construct validity.
   Evidence: mean test accuracy over 15 reps at noise 0.3 for k = 1/3/5/15/31 was as follows. n = 50: 0.870/0.885/0.892/**0.870**/0.800, so 15-NN ties 1-NN and 31-NN is much worse. n = 200: 0.877/0.898/0.904/0.909/0.905. n = 1000: 0.873/0.898/0.903/0.912/0.914. At n = 200, k = 15 happens to be near the best k. The study measures "a near-optimally tuned k vs k = 1", not "smoothing" in general. At small n the same k loses its advantage through bias.
   Fix: word the conclusion as "at n = 200, noise 0.3". Better, add an n = 50 arm or report k/n alongside the result. Justify the choice of k = 15 before freezing.

4. **The 0.02 threshold is not justified, and the room for a difference is small.** Severity: **minor**. Category: Ceiling / Thresholds.
   Evidence: Bayes accuracy at noise 0.3 is about 0.9155 (numerical class densities, 20k points). 1-NN gets about 0.876 and 15-NN about 0.906, so 15-NN sits roughly 0.01 below the ceiling. The largest possible difference is about 0.04, so the 0.02 threshold is half of all possible headroom. It is not derived from any stated practical-importance argument. It does not change the verdict here (see 1), but it would matter at other noise levels or sample sizes.
   Fix: state the threshold relative to the headroom (for example, as a fraction of (Bayes acc − 1-NN acc)) and report Bayes accuracy next to the result.

5. **"Not supported" merges two different outcomes.** Severity: **minor**. Category: Rules left open.
   Evidence: "upper bound below 0.02 -> not supported (any benefit is small)" applies equally when 15-NN is clearly *worse* (upper bound < 0). The 97.5% level is also unexplained when there is only one hypothesis; there is no multiplicity to adjust for.
   Fix: add an outcome "15-NN worse" for upper bound < 0, and either explain the 97.5% level or use 95%.

6. **Spec and code match. No defects found.** Severity: **minor** (informational). Category: Code vs spec.
   Checked: the moons formula (it equals the standard sklearn moons), equal class sizes (`arange(n) % 2` with even n), the paired design (the same train/test data for both k values), seeds, the t-quantile `t.ppf(0.9875, 99)`, the verdict logic, and no exclusions. Odd k with binary labels means vote ties cannot occur, as stated. Note that `results_<mode>.json` is written to the current working directory.

### Premises
| Premise | Checked before freezing? | My check |
|---|---|---|
| Noise 0.3 makes the classes overlap | Not reported | Yes: Bayes error ≈ 8.45% |
| 1-NN "memorises" noise (accuracy well below Bayes) | Not reported | Yes: 1-NN ≈ 0.876 vs Bayes 0.9155 |
| Overlap is what drives the 15-NN advantage | No | Not testable in the design. The sweep is consistent with it (diff grows with noise, ≈0 at noise 0.1) |
| Odd k means no vote ties | Yes (stated) | True for 2 classes |
| Equal class sizes | Stated | True for n = 200 and n = 2000 |
| The effect is general across n | No | False: at n = 50, 15-NN ≈ 1-NN |

## Checks you ran
- `python -I study.py --pilot` (run in scratch): diff 0.0344 [0.0295, 0.0393]; acc_1nn 0.8708; acc_15nn 0.9052; H1 supported.
- `sim.py` (Bayes accuracy from numerically integrated class densities on 20k points; 20 k-NN reps per noise level, seeds `[777, r, ·]`):
  ```
  noise=0.1: Bayes 0.9994  1NN 0.9982 15NN 0.9967 diff -0.0016 sd 0.0020
  noise=0.2: Bayes 0.9719  1NN 0.9553 15NN 0.9658 diff  0.0106 sd 0.0079
  noise=0.3: Bayes 0.9155  1NN 0.8764 15NN 0.9061 diff  0.0297 sd 0.0140
  noise=0.4: Bayes 0.8673  1NN 0.7983 15NN 0.8533 diff  0.0551 sd 0.0167
  noise=0.5: Bayes 0.8276  1NN 0.7448 15NN 0.8163 diff  0.0715 sd 0.0211
  ```
- `power.py` (100 simulated studies × 100 reps each, seeds `[4242, s, r]`, the packet's `replicate`): mean diff 0.0354, SD of means 0.0014, half-width 0.0030, P(supported) = 1.00, P(not supported) = 0.00, min lower bound 0.0293.
- `kn.py` (15 reps, noise 0.3, k ∈ {1, 3, 5, 15, 31}):
  ```
  n=50:   0.8702 0.8849 0.8920 0.8697 0.7998
  n=200:  0.8772 0.8983 0.9041 0.9090 0.9053
  n=1000: 0.8732 0.8980 0.9032 0.9116 0.9136
  ```
Scripts are in /tmp/rv_f57hqs/scratch/ (sim.py, power.py, kn.py). The main seeds were never used.

## Files opened
- /tmp/rv_f57hqs/instructions.txt
- /tmp/rv_f57hqs/wzhjf/spec.md
- /tmp/rv_f57hqs/wzhjf/study.py

## Verdict
**Run after fixes.** As frozen, H1 is certain to come out "supported" (100/100 simulated studies) and says nothing about the overlap/memorisation mechanism its name claims. Add a low-noise control and an interaction hypothesis (and preferably a second n) so the outcome is not known in advance.
