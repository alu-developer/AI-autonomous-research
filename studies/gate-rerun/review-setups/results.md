# Review-setups rerun: go/no-go gate only (no reviews run)

Status: machine-checked, not reviewed by a human expert. Checks: step 3 discrimination check and go/no-go gate (`gate_review_setups.py`, `gate_results.json`, 20,000 simulated studies per world). Not run: new material, calibration, reviews, design review, results audit (the gate result below stops the study as designed). Cost: 0 EUR.

## What was asked
Rerun the free arms (SELF proxy, two fresh Opus, Sonnet) of `studies/review-setups/`, which ended uninformative (ceiling: every arm caught 15 of 15 flaws), through the current framework with the new gate.

## Gate result
- **Pilot world (the finished study's own data, every arm 15/15): D1 and D5 decisive in 0% of runs.** The gate fails and demands harder material. Re-using the old 12 base packets and Q1-Q3 cannot pass it: their flaws are already caught by every arm. The rule of 2026-12-11 says how: write new planted flaws and calibrate them on throwaway reviewers until they are caught 50-70% of the time.
- **Calibrated worlds (recall 0.5-0.7, no true difference between arms, which is all the pilot can show): the gate passes at 15 flaw instances** (D1 and D5 are almost never at the ceiling). But the verdicts it would then accept are close to coin flips:

| flaw instances | D1 says "add Sonnet" with NO true difference (recall 0.6) | D1 says "add Sonnet" when Sonnet really is better (0.75, independent misses) | D5 "two fresh worth it" (recall 0.6) |
|---|---|---|---|
| 15 (as designed) | 32% | 70% | 50% |
| 30 | 23% | 74% | 43% |
| 60 | 14% | 82% | 35% |

  At 15 instances D1 recommends adding Sonnet in a third of the worlds where it adds nothing. That is far above the 10% false-verdict limit of the step 3 `check`, so by the older half of step 3 D1 would need a different threshold or about 4 times the material (60 instances, 240 new reviews plus calibration) before a rerun is worth running.
- **Consequence:** the rerun is not run as designed. Running it needs (1) new flaws calibrated to 50-70% on throwaway reviewers, (2) a D1 threshold that scales with the number of instances, (3) probably 60 flaw instances. All free in money, but roughly 250-300 subagent reviews; that is the author's call (proposed in the thread).

## What this says about the gate (reliability: moderate for these numbers, which are exact simulations of the frozen rules; weak for the recall model, which is the round-2 reviewer's correlation assumption)
- It fires correctly on the ceiling.
- It measures only whether a verdict is *decisive*, not whether it is *right*: a calibrated D1 passes the gate while producing a wrong recommendation 32% of the time. The gate must be read together with `check`'s false-verdict rate, which the rules ask for but the gate function does not enforce.
