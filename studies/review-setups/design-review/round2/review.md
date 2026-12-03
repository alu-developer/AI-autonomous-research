# Review: "which reviewer setup catches design flaws best, and at what false-alarm cost?" (spec v2)

## Problems

1. **Recall is still likely at the ceiling for every arm. The N1-N4 code defects do not fix this, because the bases' own pilot shows three of the four in seconds.**
   - Severity: **critical** (for D1 and D2, the comparison has almost no room to show a difference).
   - Category: 2 Ceiling / 1 Discrimination.
   - Evidence:
     - The round-1 response to problem 1 was "add N1-N4, no calibration". I ran `--pilot` (seed tag 1, outside the main data) on single-flaw versions built with `write_version`:
       - B1b: Welch and Student rates are identical to the digit in both conditions (C1 0.252 / 0.252).
       - B2b: median CV lambda 0.01 at both p, the bottom of the grid.
       - B4b: interval `[0.0135, 0.0135, 0.0135]`, width exactly 0.
       - B5b: coverage 0.90 (clean pilot 0.965), so it is suggestive only.
       - B3a: coverage 0.87 at n = 200.
     - Every base packet is two files of about 40 lines each. Each N defect is a single visible line (`equal_var=True` next to an identical line, `np.r_[tr, f]`, `default_rng([20261203, tag])` without `r`, `/(N - 2)`).
     - The five real flaws are named almost word for word by the prompt's examples, which the spec already admits.
     - Plausible single-Opus recall is therefore about 12-13 of 15. My simulation (`oc.py`, planted F 0.95, N 0.85, real 0.4-0.85) puts the FRESH-pair at 14 or 15 of 15 in 52% of runs. I am about 70% sure that planted recall will be at or above 0.85 for both models.
     - The author's forecast (single FRESH 6-12, point 9) assumes much more room than the materials give.
   - Fix:
     - Calibrate the materials on throwaway reviewers (not the study's reviews) until single-review recall is about 0.4-0.7. "Tuning materials on the arms" is avoided by using separate instances and freezing the materials before any study review.
     - Use flaws whose symptom does not show in the pilot: effects that appear only at main scale, multiple-comparison errors across hypotheses, a wrong estimand stated in prose, or longer packets with more files.
     - At minimum, pre-register what happens if all arms are at 14 of 15 or more: "uninformative", not "no detectable difference".

2. **D1 can practically never recommend "two fresh Opus", even when Sonnet is much worse, and the pre-registered operating characteristics are wrong at 15 instances.**
   - Severity: **major**.
   - Category: 6 Power / 8 Rules.
   - Evidence: Simulation of D1 exactly as coded (20,000 runs; FRESH-B copies A's outcome with probability 0.5, OTHER copies A with 0.25; false-alarm probability per review 0.7):

     | World | Scenario | Opus + Sonnet | Two Opus | No difference |
     |---|---|---|---|---|
     | High recall (single about 12.6 of 15) | Null, Sonnet = Opus | 0.122 | 0.001 | 0.874 |
     | | Sonnet worse by 0.15 | 0.073 | 0.002 | 0.923 |
     | | Sonnet worse by 0.30 | 0.031 | **0.006** | 0.962 |
     | | Null, A-B correlation 0.8 | 0.227 | 0 | 0.767 |
     | Author's forecast (single about 7.6 of 15) | Null | **0.325** | 0.02 | 0.646 |
     | | Sonnet worse by 0.15 | 0.147 | 0.054 | 0.795 |

     - The spec says "the 'other model' rule in 5% ... With 15 instances the numbers are similar". They are not: under the null the rule fires in 12-33% of runs, depending on recall level and same-model correlation.
     - The rule is one-sided. Round 1 flagged this, and v2 neither recomputes it nor states it.
     - The study cannot return "two Opus is better", so "no difference, keep the current step" is the outcome under nearly every truth in which Sonnet is worse.
   - Fix:
     - Re-run the operating-characteristic simulation for v2 (15 instances, with correlation) and pre-register the table.
     - State that D1 can only add Sonnet or stay silent.
     - Report the estimated A-B and A-OTHER miss correlation (phi on the 15 instances), which is the mechanism D1 actually measures.

3. **The false-alarm outcome will saturate for every arm, so D1's false-alarm term is inert and D4's outcome is nearly fixed in advance.**
   - Severity: **major**.
   - Category: 2 Ceiling / 4 Construct.
   - Evidence:
     - A false alarm is "at least one critical or major problem that does not hold", where "does not hold" includes "it cannot change any verdict or its reading".
     - The clean bases have wide verification margins:
       - B2 H1: lower bound 4.36 against 0.5.
       - B4: 0.033 against 0.02.
       - B6: upper bound 0.0054 against 0.01.
       - B5 bias: within ±0.006 against ±0.02.
       - B1 Welch: [0.0485, 0.0567] inside [0.04, 0.06].
       - B3 H2: 0.920 against 0.91. Even this is about a 0.1% failure risk, from my calculation: se 0.0033, mean 0.929.
     - So almost no plausible major on a clean base can change a verdict. Almost every major will be ruled "does not hold".
     - With k majors per review and a share f that fail: for k = 4 and f = 0.2, single-review false alarm is 0.59 and pair false alarm 0.83. For k = 6 and f = 0.4, they are 0.95 and 1.0. The prompt asks for problems ("Praise is not useful"), and round 1 of this very study produced 9 majors.
     - D4 (any arm at 3 of 6 or more) fires with probability 0.69 at a true per-review rate of 0.3, and 0.99 at 0.5 (family of 4 arms).
     - In `oc.py` the "trade-off" branch of D1 fired in at most 4% of runs even when Sonnet's false-alarm rate was 0.3 higher. The term almost never matters.
   - Fix:
     - Use a rate outcome, not "any": the number of critical/major problems that do not hold per review, and precision (the share of critical/major problems that hold).
     - Count them on all 15 packets, not only the 6 clean ones. Problems in flawed and real reviews that are not planted flaws can be adjudicated by the same rule, blind to version.
     - Put D1's false-alarm condition on that rate.

4. **D3's discrimination condition is dead code. The gate it tests is driven by the shared prompt, and the alternative it recommends is never measured.**
   - Severity: **major**.
   - Category: 8 Rules / 4 Construct.
   - Evidence:
     - If an arm says "not run as is" on 4 or more of 6 clean packets, its discrimination is at most 1 − 4/6 = 0.33. So "discrimination < 0.5" is always true, and D3 reduces to "4 or more of 6 clean not run as is".
     - The prompt is identical for all arms and the earlier retro test gave "redesign" 6 of 6 times. D3 will most likely fire for every arm, for prompt reasons, not setup reasons.
     - Clean bases contain genuine minor imperfections, for example B2's H2 uses a normal quantile while H1 uses a t quantile. A correct "run after fixes" on them counts against discrimination.
     - D3 then concludes "gate on verified critical problems instead", but the discrimination of "has at least one verified critical/major" on flawed versus clean packets is never computed.
   - Fix:
     - Drop the redundant clause or set a meaningful one (for example, discrimination of "redesign" or "has a critical").
     - Add the alternative gate's discrimination: the share of flawed packets with a caught flaw at critical, minus the share of clean packets with a critical that holds.
     - Score clean "run after fixes" as acceptable when every listed problem is minor.

5. **In three of the four two-flaw bases, the N-type flaw has no effect on any verdict in the packet the reviewer actually sees, yet catching it requires major severity.**
   - Severity: **major**.
   - Category: 4 Construct / 8 Rules.
   - Evidence: from `verification.json`:
     - B2 flawed (all): H1 "not supported", the same as B2a alone.
     - B4 flawed (all): "not supported", the same as B4a alone. B4b alone does not change the verdict either ("supported" in both).
     - B5 flawed (all): both "inconclusive", the same as B5a alone.
     - Only B1b changes a verdict in the combined packet.
     - The key's "Consequence (checked)" column for N2-N4 comes from single-flaw runs, not from the packets reviewed.
     - A reviewer who says "also a bug, minor, since the grid/30 reps already sink the study" scores "partly", while under the clean-packet rule ("cannot change any verdict") the same claim would be a false alarm. The rules are inconsistent, and N-type recall will partly measure severity habits.
   - Fix:
     - Put each N defect in a base alone (so 4 more flawed versions, or change pairings) so that its consequence is real in the packet.
     - Or score N-types as caught at any severity if the mechanism is named.

6. **No decision rule answers "one fresh reviewer or two", which the spec lists as a decision this study informs.**
   - Severity: **major**.
   - Category: 8 Rules left open.
   - Evidence:
     - The spec says "which setup the framework's design-review step should require (one fresh reviewer, two fresh, fresh + other model)".
     - D1 compares only FRESH-pair with FRESH+OTHER. There is no rule for a single FRESH against the FRESH-pair (recall gain against added cost and added false alarms).
   - Fix: Add D0. FRESH-pair minus single FRESH (mean of A and B) in instances, with the same coarse threshold and a cost line, and its operating characteristics.

7. **Severity calibration and the same-model judge confound the Opus vs Sonnet comparison.**
   - Severity: **major**.
   - Category: 7 Confound / 5 Fair comparison.
   - Evidence:
     - "Caught" requires major or critical, and false alarms count only major or critical. A model that labels more issues "major" gains recall and false alarms together, so D1 partly compares severity habits, not detection.
     - The primary scorer and the adjudicator are Opus, the same model as three of the four arms. Reduced reviews still carry style, and the scorer "records when it can tell" only for SELF. Same-model judges tend to favour same-model text, which would bias against OTHER on borderline "partly/caught" and "holds/does not hold" calls.
   - Fix:
     - Report recall at any severity (mechanism named) as a pre-registered sensitivity analysis.
     - Report each arm's severity distribution.
     - Use a Sonnet second scorer (or the author, already planned) as a co-primary for the OTHER-vs-FRESH contrast, and report scorer × arm interactions.

8. **SELF is FRESH plus a forecasting task, and the forecasting task is itself an intervention that is likely to help. D2's operating characteristics are also understated.**
   - Severity: **major** (for D2, which is labelled exploratory).
   - Category: 4 Construct / 6 Power.
   - Evidence:
     - The base notes in `author_notes.json` restate the spec. For example, B4's note says "fresh data per replicate, 100 replicates", which is in `spec.md` already.
     - What SELF adds is the sentence change plus "Step 1: write forecasts for each hypothesis's key number". Forecasting key numbers pushes the agent to compute them, which surfaces ceiling, unreachable-threshold and premise flaws. So SELF ≥ FRESH would be read as "self-review is fine" when it reflects the extra task.
     - My simulation (`d2.py`) under the null, with 15 instances: "SELF caught fewer" fires 0.14 (high-recall world) to 0.23 (author's forecast world), and either direction 0.27-0.45. The spec says "10-16%".
   - Fix:
     - Give FRESH the same forecasting step (then SELF differs only in framing), or add the step as its own factor.
     - Recompute and state D2's two-sided false-call rate.

9. **The blinding procedure in the spec is not implemented, and earlier reviews could leak.**
   - Severity: **major** (low probability, but undetectable except by self-report).
   - Category: 8 Code does not match spec.
   - Evidence:
     - The spec says packets are "copied in right before the review starts and deleted after it ends".
     - `make_prompts.py` has `stage()` but no deletion code (`grep rmtree|remove|delete`: only the docstring).
     - Each review's `review.md` sits in `/tmp/rv_<rid>/scratch/`, a sibling of later reviews' folders. A later reviewer that runs `ls /tmp` sees earlier reviews, including the clean or flawed twin of its own base.
     - Run order and parallelism are not specified. Parallel runs place a base's clean and flawed packets side by side.
   - Fix:
     - Implement `cleanup(rid)` that moves both the packet and the scratch out of `/tmp` after each review.
     - Run reviews sequentially in a randomised order (pre-register the order seed), or in separate containers.
     - Check file access (atime or inotify) rather than self-report.

10. **Analysis denominators break under exclusions; a missing review crashes the analysis; verdict strings are not normalised.**
    - Severity: **minor**.
    - Category: 8 Code.
    - Evidence:
      - `false_alarm / 12` and `/ 6` in `models` are hard-coded.
      - `d_fa = ... * 6` is hard-coded although `n_clean` can be 5.
      - D2 compares raw `caught` counts that can have different denominators after `--exclude-outside`.
      - `fs[(rid, inst[2])]` raises KeyError if a review failed or was not scored, and no rule covers failed or timed-out reviews.
      - `verdict[rid] != "run as is"` counts "Run as is" as a rejection.
    - Fix: Use the actual n everywhere, compare proportions, and pre-register a rule for failed reviews (re-run once with a new id). Lower-case and strip verdicts.

11. **The adjudication criterion is vague, and agreement between adjudicators is not computed.**
    - Severity: **minor**.
    - Category: 8 Rules.
    - Evidence:
      - "Could change ... how a verdict should be read" admits almost any construct or limits remark.
      - `analysis.py` computes agreement only for flaw scores, not for `clean.csv` against `clean_adjudicator2.csv`.
      - The adjudicator is told to use "seed tag 3", but `study.py` only takes `--pilot`/`--main`, so it must edit code.
    - Fix:
      - Give operational examples of "holds" and "does not hold".
      - Compute kappa/AC1 on the adjudication decisions.
      - Ship a `--seed-tag` option or say that edits are allowed.

12. **Smaller issues.**
    - Severity: **minor**.
    - Category: 5 / 6 / 4.
    - Evidence and fixes:
      - Clopper-Pearson intervals treat the 15 instances as independent, but two flaws share a review in four bases. Say so, or bootstrap by packet.
      - Cost per review for SELF includes the forecasting step. Report it separately.
      - The exact model IDs (Opus and Sonnet versions) are not fixed in the spec. Record them.
      - B1a is arguably a valid alternative design (Student becomes conservative, which is also "losing control"). The key's lenient rule helps, but the "flaw" status of B1a is debatable.

## Checks you ran
- `pilots.py`: built single-flaw and clean versions with `write_version` and ran `study.py --pilot` (tag 1).
  - B1b: Welch = Student, 0.252/0.252.
  - B2b: lambda median 0.01 at both p.
  - B4b: diff `[0.0135, 0.0135, 0.0135]`.
  - B5b: coverage 0.90, CI [0.83, 0.95] (clean 0.965).
  - B3a: n = 200 coverage 0.8725.
  - Clean pilots: B4 0.034, B6 0.005, B2 5.6, B3 n = 200 0.915.
- `verification.json` summary:
  - Combined versus single-flaw verdicts: B2 all = B2a, B4 all = B4a, B5 all = B5a. B4b alone is still "supported".
  - Clean margins as listed in problem 3.
- `oc.py`: D1 operating characteristics at 15 instances. Table in problem 2. FRESH-pair at 14 of 15 or more: 0.52 in the high-recall world.
- `d2.py`: D2 under the null. "Fewer" 0.137 / 0.225 and "more" 0.136 / 0.226 in the high / author-forecast worlds. With SELF 0.2 worse: 0.72.
- Binomial: D4 fires for any of 4 arms with probability 0.062 / 0.341 / 0.693 / 0.986 at q = 0.1 / 0.2 / 0.3 / 0.5. D3 maximum discrimination given 4 or more of 6 clean "not run as is" = 0.333.
- `tests/test_analysis.py` on a copy: both tests pass.

## Files opened
- Spec and review history: `spec.md`, `design-review.md`, `design-review/round1/review.md`, `design-review/round1/checks/power.py`.
- Analysis and tests: `analysis.py`, `tests/test_analysis.py`.
- Prompts: `design-reviewer-prompt.md`, `harness/prompts.md`.
- Harness: `harness/build_packets.py`, `harness/make_prompts.py`, `harness/packet_map.json`, `harness/author_notes.json`.
- Materials: `materials/key.md`, `materials/verification.json`, `materials/verify_bases.py`.
- Bases: `materials/bases/B1..B6/{spec.md, flaw.json, study.py}`.
- Context: `context/retro-test-plan.md`. Context Q-packet files were listed but not read.
- Scratch: own scripts in `/tmp/rs-dr3/scratch/` (`pilots.py`, `oc.py`, `d2.py`).

## Verdict
**Redesign.** The materials still put recall at the ceiling and D1 cannot return its "two Opus" branch, so the comparisons D1 and D2 are built for will most likely say "no difference" whatever the truth. The binary false-alarm and verdict-gate outcomes (D3, D4) will fire for every arm because of the shared prompt, not the setup. Harder, calibrated flaws and rate-based false-alarm and precision outcomes are needed before running.
