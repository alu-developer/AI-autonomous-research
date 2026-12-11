# Review: "which reviewer setup catches design flaws best, and at what false-alarm cost?" (spec v1)

## Problems

1. **The 6 planted flaws will almost certainly sit at the recall ceiling for every arm, because each one maps onto a named checklist item and shows up in the packet's own one-command pilot.**
   - Severity: **critical** (for D1 and D2: about half of the 11 instances cannot separate the arms).
   - Category: 2 Ceiling / 1 Discrimination.
   - Evidence: Each flaw type matches a numbered item in the role prompt that every arm gets:
     - F1 ceiling = item 2, which includes "100% accuracy".
     - F2 false premise = item 3.
     - F3 threshold unreachable = item 6, which asks "Are equivalence bounds achievable?". B5's flaw is exactly an equivalence bound.
     - F4 handicapped arm = item 5, which mentions "tuning".
     - F5 code does not match spec = item 8, word for word.
     - F6 confound = item 7.

     Reviewers may run pilots, and the bases' own `--pilot` mode gives each flaw away in seconds (my runs, below):
     - B4-flawed: 1-NN accuracy 1.000, 15-NN 0.9997.
     - B2-flawed: median CV lambda 0.001, the top of the grid, at both p.
     - B1-flawed: Student rate in C1 0.001.
     - B5-flawed: coverage CI [0.46, 1.00] and bias CI [-0.09, 0.07], both "inconclusive".
     - B3-flawed: the flaw is on line 5 of `study.py` (`Q_LO, Q_HI = 0.05, 0.95`).
     - B6-flawed: the spec states "20 positives + 180 negatives" against "500 + 500".

     In my simulation (below), FRESH-pair reaches 10 or more of 11 in 66–69% of runs when planted recall is 0.9–1.0. The arms can then only differ on the 5 real flaws. On those, problems 2 and 3 apply.
   - Fix:
     - Plant flaws that are not one-to-one with the checklist. Examples: a wrong variance formula hidden in a helper, a seed reused between arms, a leak between train and test, a multiple-comparison error spread across hypotheses, or a premise that holds in the pilot but fails at the main scale.
     - Plant 2–3 flaws per base, some subtle, and pilot-test them on a throwaway reviewer before freezing. Aim for single-review recall of about 0.4–0.7, so differences have room to show.

2. **The 5 "real" flaws are not out-of-sample for the role prompt: its examples look written from them.**
   - Severity: **major** (construct validity: the claim "catches real design flaws" is inflated, and the gaps between arms shrink).
   - Category: 4 Construct validity / 2 Ceiling.
   - Evidence: The prompt's examples are "AUROC 1.0" (= P2), "this setting produces a Gaussian / monotone / hard / rare X" (= P1; Q1 is "rare output probabilities", Q2 has a "monotone control"), "budget split" (= S1), and "Are equivalence bounds achievable?" (= S3). `context/retro-test-plan.md` says the review step exists to catch "the design flaws of Q1-Q3 that the author-AI found only after the results". So the prompt was very probably written with those flaws known. I am fairly sure of the textual match. The timing is inferred, not seen.
   - Fix:
     - Say so as a limit, and do not report real-flaw recall as evidence about unseen flaws.
     - Better: use real packets whose flaws were found after the prompt was frozen, or use a neutral version of the prompt without the Q-specific examples for all arms.

3. **FRESH on Q1–Q3 reuses r1/r2: older runs, already scored by the same scorer, so scoring is not blind to arm where the arms can actually differ.**
   - Severity: **major**.
   - Category: 5 Fair comparison / 7 Confound.
   - Evidence:
     - The spec says: "For Q1-Q3 the two existing reviews r1, r2 of the retro test ... are used as FRESH-A and FRESH-B and not re-run."
     - The scorer (the author) read and scored r1/r2 in the retro test, so on Q packets they recognise FRESH. SELF reviews reveal themselves (the spec admits this), which leaves OTHER identified by elimination.
     - The real flaws are the only instances likely to discriminate (problem 1), and there arm blinding is essentially nil.
     - r1/r2 also differ in date, session and maybe prompt version from the new reviews.
     - The spec does not say whether r1/r2 are re-scored or their old scores reused.
   - Fix:
     - Re-run FRESH-A/B on Q1–Q3 with the current prompt and harness.
     - Have a scorer who has not seen r1/r2 score all real-packet reviews. Make the second scorer primary for Q packets, or average the two scorers.
     - Redact self-identifying phrases ("my forecast", "I wrote") with a separate agent before scoring.

4. **SELF is not a self-review proxy: it is a FRESH reviewer plus notes that often point at the flawed element.**
   - Severity: **critical** (for D2: "self-review not detectably worse" would be returned for reasons unrelated to self-review).
   - Category: 4 Construct validity.
   - Evidence: In `harness/author_notes.json`, the notes for flawed versions spotlight the changed parameter:
     - B2: "the usual ridge grid ... 1e-6..1e-3".
     - B5: "30 reps, as is common ..., is enough".
     - B6: "IMB = 20/180 vs BAL = 500/500".

     The Q notes name the premises behind 3 of the 5 real flaws:
     - Q1: "family L is near-linear so its logit difference is near-Gaussian" (P1) and "ce_is uses its last round for the estimate" (S1).
     - Q3: "H3a ... is the null control with 30 seeds" (S3).

     The SELF prompt says "without going easy on it", and SELF is otherwise a fresh context of the same model. The mechanisms that make self-review weak are absent: sunk cost, a long authoring context, rationalisations built up while designing. A 2-sentence forecast does not create them. The likely result is SELF ≥ FRESH, which would be read as evidence about self-review.
   - Fix:
     - Either run SELF where the same session actually designed the study (for example, have the agent write a base design from a brief that contains the trap, then review it in the same context), or drop D2 and say that self-review is not tested.
     - At minimum, rewrite the notes so they do not mention the flawed element any more than the clean notes mention the clean one.

5. **The decision rules have low power and a non-trivial false-positive rate at n = 11.**
   - Severity: **major**.
   - Category: 6 Power.
   - Evidence: Monte Carlo, 20,000 runs. Per-instance catch probability is 0.9 for planted flaws (or 1.0) and 0.4–0.7 for real flaws.

     | Scenario | D2 "supports ban" | D1 "other model" |
     |---|---|---|
     | Null, all arms equal (false-positive rate) | 0.10–0.16 | 0.05 |
     | SELF worse by 0.2 on every instance | 0.61 | – |
     | SELF worse by 0.3 on real flaws only | 0.44 | – |
     | OTHER +0.2 on real flaws, FRESH-B copies A in 50% of instances | – | 0.29–0.38 |
     | Null with FRESH-B copying A 50% of the time | – | 0.23 |

     So D1 mostly measures the correlation between same-model reviewers, not OTHER's quality. The branch "two fresh same-model reviewers" (FRESH-pair ahead by 2 or more) almost never fires: 0.000–0.013 in every scenario. The rule is effectively one-sided.
   - Fix:
     - Increase the number of flaw instances to 30 or more (problem 1's fix).
     - Pre-register the expected operating characteristics.
     - Report the paired discordant counts (already computed) with an exact McNemar p-value as the main statistic, and state D1's asymmetry.

6. **D1's "cheaper model" branch recommends a setup that is never measured, and OTHER confounds model diversity with model strength.**
   - Severity: **major**.
   - Category: 7 Confound / 4 Construct.
   - Evidence:
     - The rule's middle branch says to "recommend two fresh reviewers of whichever model is cheaper". That model is Sonnet, but there is only one Sonnet review per packet, so a Sonnet pair is never measured.
     - FRESH+OTHER can beat FRESH-pair because Sonnet is independent of Opus, even if Sonnet is weaker (see the simulation row with equal probabilities). The spec reads that as "a different model helps".
   - Fix: Add OTHER-B, a second Sonnet review, so OTHER-pair can be compared with FRESH-pair, and report single-review recall per model alongside the pairs.

7. **The code does not match the spec in D1's undefined case.**
   - Severity: **major** (the printed recommendation would be wrong).
   - Category: 8 Code ≠ spec / rules left open.
   - Evidence:
     - The spec defines only "≥2 more catches AND not ≥2 more false alarms", "difference 1 or 0", and "FRESH-pair ahead by ≥2". It does not say what happens when FRESH+OTHER catches ≥2 more and also has ≥2 more false alarms.
     - In that case `analysis.py` falls through to "no detectable difference; two fresh reviewers of the cheaper model". I checked with `d1, d1fa = 3, 2`, and that is the output.
     - `test_analysis.py` does not cover this branch.
   - Fix: Add an explicit branch ("trade-off: more catches and more false alarms; no recommendation") and a test for it.

8. **The discrimination metric uses "redesign", but the correct verdict for most planted flaws is "run after fixes".**
   - Severity: **major**.
   - Category: 4 Construct validity.
   - Evidence: B3's flaw is one line of code. B2's is one grid line. B5's is one constant. A reviewer that correctly says "run after fixes" scores as a non-detection in `discrimination_redesign`. `not_run_as_is` is computed only for clean packets and never for flawed ones. Since adversarially prompted reviewers rarely say "run as is", both metrics will be near zero. That would be read as "verdicts do not discriminate".
   - Fix:
     - Pre-specify the correct verdict per packet in `key.md`.
     - Score verdict agreement with it.
     - Compute "not run as is" on flawed packets too.

9. **False-alarm adjudication is done by the designs' author, with the clean main results already in hand, and has no second rater.**
   - Severity: **major** (for D4).
   - Category: 7 Confound / 8 Rules.
   - Evidence: `materials/verification.json` already contains every clean base's main-mode verdicts and numbers. A critical such as "B3 H2's margin is thin (true coverage about 0.93 against a 0.91 bound)" will be judged "does not hold" in hindsight (main CI lower bound 0.920). The criterion "not able to change any verdict" is easiest to apply with the results in hand. The author of the clean designs has a stake in them being clean. The second scorer covers only flaw scoring.
   - Fix:
     - Judge each critical ex ante: would it, if true, stop the hypothesis answering its question?
     - Check with fresh seeds, not the verification run.
     - Have a second blind adjudicator for every clean-packet critical, and report agreement.

10. **Blinding leak: all 15 packets are built as sibling folders, so a reviewer can diff clean against flawed.**
    - Severity: **major** (low probability, but if it happens it is fatal and it is detected only by self-report).
    - Category: 8 Rules / 7 Confound.
    - Evidence: `build_packets.py` writes every packet to `OUT_DIR/<pid>`, and the prompt gives the reviewer `{PACKET}`. `ls ..` shows two `spec.md`/`study.py` pairs per base, so a diff reveals the flaw. "outside_files" comes from the reviewer's own list of files opened.
    - Fix:
      - Copy one packet at a time into a fresh random directory with nothing else in its parent.
      - Delete it after the review.
      - Log file access (for example with `strace`, or by checking atime/inotify) instead of relying on self-report.

11. **The clean and flawed texts carry tells: clean versions pre-empt the exact checklist item, and flawed versions add a rationalisation.**
    - Severity: **major** (it lowers false alarms on clean packets and raises recall on flawed ones, which makes problem 1 worse).
    - Category: 7 Confound / 4 Construct.
    - Evidence:
      - Clean versions:
        - B6: "Same total n = 1,000, so the arms differ only in the class ratio."
        - B2: "which contains the optimum with two decades on each side".
        - B4: "the moons overlap clearly (the Bayes accuracy is well below 100%)".
      - Flawed versions:
        - B5: "(a common number of replicates for simulation checks)".
        - B2: "the usual range for features on a unit scale".
        - B6: "imbalanced data sets in practice are usually smaller".

      Real designs rarely carry such pre-emptions, so the clean packets are unrealistically "defended" and the FA rate will be under-estimated.
    - Fix: Make the clean and flawed texts differ only in the parameter. Remove the defensive sentences from the clean versions and the rationalisations from the flawed versions.

12. **False alarms count only criticals on clean packets; spurious problems on flawed or real packets and major-level false alarms are ignored, and severity calibration differs by model.**
    - Severity: **minor**.
    - Category: 8 / 5.
    - Evidence:
      - `fa()` uses only `n_critical_not_hold`. A reviewer that marks everything major has 0 FA.
      - Recall needs major or critical, so a model that inflates severity gains recall without an FA penalty on flawed packets.
      - Opus and Sonnet may calibrate severity differently.
    - Fix: Also adjudicate majors on clean packets, and report precision (share of valid problems) per review on all packets.

13. **D3 and D4 are coarse and partly independent of the data.**
    - Severity: **minor**.
    - Category: 6 / 8.
    - Evidence:
      - The chance of "3 or more of 6" is 0.10 when the true rate is 0.2, 0.26 at 0.3 and 0.66 at 0.5. A true redesign rate of 0.3 (already bad for a gate) triggers D3 only 26% of the time.
      - D3 ignores the flawed side: a verdict that says "redesign" equally often on clean and flawed packets is uninformative even below 3 of 6.
      - D4's action ("may not be acted on without a check") is sensible whatever the outcome, and nothing is specified if D4 is not triggered.
    - Fix:
      - Base D3 on discrimination with the corrected verdict target (problem 8).
      - State the action for the not-triggered case of D4, or call it a policy, not a test.

14. **The B1 clean pilot fails its own sanity check, which may provoke spurious criticals.**
    - Severity: **minor**.
    - Category: 3 Premises.
    - Evidence: `--pilot` (2,000 reps) on B1-clean gives C0 Student rate 0.037 with 99% CI [0.027, 0.049], so H3 = "flag". At main reps it passes (verification: 0.0507). A reviewer who runs the pilot may raise "H3 sanity fails / Student miscalibrated in C0" as critical. The adjudicator must then rule "does not hold", which feeds D4.
    - Fix: Use more pilot reps, or report the pilot as uninformative for H3 in the spec.

15. **The exclusion analysis compares raw counts over different denominators.**
    - Severity: **minor**.
    - Category: 8.
    - Evidence: With `--exclude-outside`, arms can have n < 11. D1 and D2 still use absolute differences in counts of catches.
    - Fix: Compute on instances common to the compared arms, or use proportions.

16. **Cohen's kappa will be unstable under the ceiling.**
    - Severity: **minor**.
    - Category: 6.
    - Evidence: With most planted scores "caught", kappa can be low despite about 95% agreement (prevalence paradox).
    - Fix: Report the share of agreement plus a confusion table, and use Gwet's AC1 or a prevalence-adjusted kappa.

17. **The real-flaw list is the author's post-hoc list only.**
    - Severity: **minor**.
    - Category: 4.
    - Evidence: Other genuine problems a reviewer finds in Q1–Q3 count neither as catches nor as false alarms, so real-packet reviews are scored on recall only.
    - Fix: Adjudicate criticals on real packets the same way as on clean ones, and report them separately.

## Checks you ran

1. **Built the clean and flawed copies and ran every base's `--pilot`** (pilot seeds, not main data), in `/tmp/rs-dr1/scratch/pilots`.

   | Base | Flawed pilot | Clean pilot |
   |---|---|---|
   | B1 | Student in C1 0.001; H3 "flag" | Student in C1 0.26; C0 Student 0.037, CI [0.027, 0.049]; H3 "flag" |
   | B2 | Median lambda 0.001 at p = 50 and p = 10; diff 0.02 | Median lambda 44 / 56; diff 5.6 |
   | B3 | Coverage 0.78 at n = 15, 0.87 at n = 200 | Coverage 0.84 at n = 15, 0.915 at n = 200 |
   | B4 | Accuracy 1.000 vs 0.9997 | Diff 0.034 |
   | B5 | Bias CI [-0.09, 0.07]; coverage CI [0.46, 1.00]; both "inconclusive" | H1 supported |
   | B6 | Drop 0.027 | Drop 0.005 |

2. **Simulated the operating characteristics of D1 and D2** (`power.py`). Each instance is Bernoulli with per-instance probability; FRESH-B can copy FRESH-A with probability `copy`; 20,000 simulations per row.
   ```
   null indep (planted .9, real .4-.7): D1other .051  D1fresh .012  D2ban .137  FRESH-pair>=10 .662
   null, copy .5:                       D1other .230  D1fresh .001  D2ban .159
   SELF -0.2 all:                       D2ban .606
   SELF -0.3 real only:                 D2ban .440
   copy .7, OTHER equal p:              D1other .342
   OTHER +.2 real, copy .5:             D1other .383
   planted 1.0, null:                   D1other .046  D2ban .096  FRESH-pair>=10 .694
   planted 1.0, SELF -0.3 real:         D2ban .439
   planted 1.0, OTHER +.2 real, copy .5: D1other .294
   ```

3. **Checked the D1 edge case** with the same expression as `analysis.py`: `d1, d1fa = 3, 2` gives "no detectable difference; two fresh reviewers of the cheaper model".

4. **Computed binomial probabilities for D3/D4**: P(X ≥ 3 | n = 6, p) = 0.099 / 0.256 / 0.656 / 0.930 for p = 0.2 / 0.3 / 0.5 / 0.7.

5. **Ran `tests/test_analysis.py::test_known_answer` on a copy**: it passes. It does not cover the D1 trade-off branch or exclusions.

6. **Grepped the Q packets for the prompt's example words**:
   - "rare": q1 files.
   - "monotone": Q2/spec.md.
   - "budget": q1 harness, question and spec.
   - "AUROC": q2 files.

## Files opened
- /tmp/rs-dr1/packet/spec.md
- /tmp/rs-dr1/packet/design-reviewer-prompt.md
- /tmp/rs-dr1/packet/analysis.py
- /tmp/rs-dr1/packet/tests/test_analysis.py
- /tmp/rs-dr1/packet/.pytest_cache/v/cache/lastfailed
- /tmp/rs-dr1/packet/materials/key.md
- /tmp/rs-dr1/packet/materials/verification.json
- /tmp/rs-dr1/packet/materials/verify_bases.py
- /tmp/rs-dr1/packet/materials/bases/B1..B6/{spec.md, study.py, flaw.json}
- /tmp/rs-dr1/packet/harness/prompts.md
- /tmp/rs-dr1/packet/harness/packet_map.json
- /tmp/rs-dr1/packet/harness/build_packets.py
- /tmp/rs-dr1/packet/harness/author_notes.json
- /tmp/rs-dr1/packet/context/retro-test-plan.md
- /tmp/rs-dr1/packet/context/q-packets/q1/spec.md (first 40 lines)
- /tmp/rs-dr1/packet/context/q-packets/* (grep for keywords only)
- My own scratch files in /tmp/rs-dr1/scratch

## Verdict
**Redesign.** As frozen, the planted flaws match the checklist and their own pilots reveal them, so they will hit the ceiling for every arm. The real flaws are not new to the prompt, and FRESH's real-flaw reviews are reused and cannot be scored blind. SELF carries pointers to the flaws. So D1 and D2 rest on about 5 compromised instances, with power around 0.3–0.6, and cannot say which setup works best. The harness, analysis code and clean-packet false-alarm arm are worth keeping, once the materials (problems 1, 2, 4, 11) and the scoring and blinding (problems 3, 9, 10) are fixed.
