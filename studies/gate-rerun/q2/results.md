# Q2 rerun: stopped at the gate after design review (no main run)

Status: machine-checked, not reviewed by a human expert. Checks: step 3 go/no-go gate (`gate_q2.py`, v1), step 4 tests (`tests/`), step 6 blind design review round 1 (`design-review.md`: 2 critical problems, both verified), two calibration pilots (`results/pilot.jsonl`, `results/pilot_v2.jsonl`). Not run: main run, results audit (no main data exists). Cost: 0 EUR.

## Short answer
The gate fired, the fix it demanded (harder material) broke the study's ground truth, and the repaired calibration found no setting that is both valid and off the ceiling. So Q2 was not run. The original decision sentence now has firmer support, labelled as pilot evidence, not a preregistered finding: **this tiny boolean benchmark cannot rank these attribution methods.** Whenever a net really computes the target function, the four meaningful methods (gxi_abs, ig_abs, ablate0, permute) recover its relevant bits almost perfectly (mean AUROC >= 0.984 in every cell, 30 pilot nets per type and size); they differ only in nets that do not compute the target, where low AUROC is not an attribution failure.

## Step by step
1. **Gate on the original design:** all three hypotheses at the ceiling (four of five methods at AUROC 1.000; gxi_signed 0.5 by proof) -> 0% decisive -> harder material demanded.
2. **v1 calibration** (rule fixed before the pilot): biased inputs (p = 0.7) and fewer training inputs; only m_train = 32 took methods off the ceiling; the gate then asked 160 models per type (original 40).
3. **Blind design review, round 1:** at m = 32 the nets do not compute the target (MIX evaluation accuracy 0.74; a perfectly faithful oracle scores AUROC 0.82 against the target's bits), and H2/H3 were decided by gxi_signed alone (H3 flips without it). Both checked; both hold.
4. **v2 calibration** (rule fixed before the pilot, commit 090249f): count only nets with cube accuracy >= 0.99, judge the ceiling without gxi_signed. Result over m in {32, 48, 64, 96, 128}: no qualifying setting.

| m_train | retained share AND / MAJ / XOR3 / MIX | lowest mean AUROC of the 4 methods (MAJ / XOR3 / MIX) |
|---|---|---|
| 128 | 1.00 / 1.00 / 1.00 / 0.53 | 1.000 / 0.998 / 1.000 |
| 96 | 1.00 / 1.00 / 0.87 / 0.17 | 1.000 / 1.000 / 1.000 |
| 64 | 0.93 / 1.00 / 0.43 / 0.00 | 1.000 / 0.993 / none |
| 48 | 0.77 / 0.87 / 0.10 / 0.00 | 1.000 / 0.984 / none |
| 32 | 0.07 / 0.57 / 0.00 / 0.00 | 1.000 / none / none |

5. By rules step 3, no primary hypothesis can be made decisive on valid material, so the study is not run as designed. Nothing was spent.

## Did the gate help? (reliability labels)
- **It prevented a wasted, misleading main run: likely, but via the design review.** The gate alone pushed toward a benchmark that measured generalisation, not attribution; a v1 main run would have produced decisive but construct-invalid verdicts (H1 supported, H2 not supported in 100% of simulated runs). The blind design review caught that. Evidence: reviewer's oracle check, re-run by me (seeds 90000-90019).
- **Lesson for the framework:** "harder material" must come with a validity check of the material (here: the net must compute the target). See `../results.md`.

## What next (author's choice, not done)
An empirical Q2 needs a different ground truth, for example each net's own exact flip influence, which is a new question.
