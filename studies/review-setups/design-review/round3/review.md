# Review of spec v3: "which reviewer setup catches design flaws best, and at what false-alarm cost?"

## Problems

1. **The ceiling rule checks single arms, but D1 and D5 compare pairs. In the expected high-recall world the pair comparison has no room in about 40% of runs, and it is then reported as "no difference" instead of "uninformative".**
   - Severity: **major**. Category: 2 Ceiling / 8 Rules.
   - Evidence:
     - `analysis.py`: `ceiling = all(A[a]["all"]["caught"] >= A[a]["all"]["n"] - 1 for a in ARMS)`. This needs all four single arms at 14 or more of 15.
     - D1 compares FRESH-pair with FRESH+OTHER. When both pairs reach 14 or more, |d_rec| is at most 1, so D1 must say "no detectable difference".
     - D5 cannot reach 2 when the mean single FRESH is 13.5 or more.
     - My simulation (`ceil.py`) uses round 2's high-recall world (F 0.95, N 0.85, real 0.4-0.85, A-B copy 0.5, A-OTHER 0.25):
       - The ceiling flag fires in **2.4%** of runs.
       - Both pairs are at 14 or more of 15 while the flag is off in **40.2%** of runs.
       - D5 is forced to "< 2" while the flag is off in **26.7%** of runs.
       - In a world with recall times 0.8, these are 5.7% and 1.3%.
     - The spec itself expects the FRESH-pair at 14-15 "in about half of the simulated high-recall runs". So the most likely world is the one where this rule fails.
   - Fix: apply the ceiling rule to each decision's own quantities.
     - D1 is "uninformative" if both pairs reach n−1 or more.
     - D5 is "uninformative" if the mean single FRESH reaches n−1.5 or more.
     - D2 is "uninformative" if SELF and mean FRESH both reach n−1 or more.
     - Report the largest difference each comparison could still have shown.

2. **The false-alarm half of the study, now its main value, rests on 6 toy clean packets per arm. Critical/major claims in the 9 flawed and real reviews per arm are thrown away.**
   - Severity: **major**. Category: 6 Power / 4 Construct.
   - Evidence:
     - The spec now accepts recall ceilings ("If the ceiling rule triggers ... only the false-alarm and precision results remain").
     - Yet false alarms, precision and D4 use only the 6 clean packets per arm. These are 40-line scripts whose every claim can be checked by a pilot in seconds, so factually false claims will be rare there.
     - The Q1-Q3 packets are long real code, where the deployed step actually runs and where false claims are more likely. Their non-reference problems are not adjudicated at all.
     - Round 2's fix ("Count them on all 15 packets ... blind to version") was neither adopted nor answered in the round-2 response table.
     - `d4.py`, CP95 width of an arm's false-alarm share:
       - At q = 0.1: 0.64 with n = 6, against 0.39 with n = 15.
       - At q = 0.2: 0.64 with n = 6, against 0.44 with n = 15.
     - D4 ("any arm at 3 or more of 6") fires with probability **0.009 / 0.062 / 0.34** at a true per-review false-claim rate of 0.05 / 0.1 / 0.2.
     - With a "factually false" definition and pilot-checkable toy code, q is plausibly 0.1 or less. So D4 is close to a foregone "no".
     - Precision (holds / all critical and major) is likely near the floor for every arm on clean packets. The spec admits the margins are wide, so nearly everything will be "real, low impact".
   - Fix:
     - Adjudicate every critical/major claim in all 15 packets per arm (90 per arm-pair) with the same four categories, blind to version. Claims that match a planted or reference flaw are labelled "holds" automatically.
     - Report false claims per review and precision over all packets, split by toy and real.
     - Put D4 on that rate.

3. **The primary adjudicator is told the designs are clean, which biases it toward "false" and "real, low impact" on the study's key outcome.**
   - Severity: **major**. Category: 7 Confound / 5 Fair comparison.
   - Evidence:
     - `prompts.md`: "`rules.md` for the adjudicator = the section 'False alarms on clean packets' of `materials/key.md`, verbatim". That text begins "Every problem rated critical or major in a review of a clean packet is adjudicated".
     - So the adjudicator knows the six designs have no planted flaw and is judging whether reviewers' alarms are false. That is a prior against "holds".
     - Arms that raise more major claims (Sonnet, by the spec's own severity-habit caveat) are hit hardest.
   - Fix:
     - Give the adjudicator a neutral `rules.md`, without the word "clean".
     - Mix clean and flawed designs, unlabelled. Problem 2's fix does this anyway.

4. **Parallel batches put the clean/flawed twin of the same base on disk at the same time for a third of the reviews. The leak is detected only by self-report.**
   - Severity: **major**. Category: 7 Confound (blinding) / 8 Rules.
   - Evidence:
     - I rebuilt the review ids exactly as `make_prompts.make()` does (seed 778) and split `run_order.json` into the stated batches of 8 (`leak.py`):
       - **10 batches contain a clean/flawed twin pair of the same base.**
       - **20 of 60 reviews** have their twin packet on disk under the same `/tmp/rv_*` parent while they run.
       - Another 10 pairs are two arms reviewing the same packet at the same time, with the other arm's in-progress `scratch/review.md` visible.
     - Examples:
       - Batch 0: SELF/B4-clean with OTHER/B4-flawed, and OTHER/B2-clean with SELF/B2-flawed.
       - Batch 7: FRESH-B/B6-flawed with FRESH-B/B6-clean.
     - A `diff` of the two `study.py` files gives the planted flaw in one line, and an `ls /tmp` is a routine first step for an agent. `outside_files` is filled only from the reviewer's own "Files opened" list.
     - `cleanup()` (the round-2 fix) only covers finished reviews, not concurrent ones.
   - Fix: these are cheap.
     - Constrain the run order so that no batch holds two reviews of the same base or Q packet. There are 9 bases and Q packets, so batches of up to 8 are feasible.
     - Or give each review a separate root with a non-listable parent (`chmod 711` on the parent).
     - Pre-register a post-hoc check, for example access times of the other packets' files, and a rule for leaked reviews.

5. **Recall ignores severity and the number of problems raised, so a verbose reviewer wins D1. Severity is collected but never analysed.**
   - Severity: **major**. Category: 4 Construct.
   - Evidence:
     - Catch is "mechanism named, at any severity", and `analysis.py` never reads `severity_given` (grep: no match).
     - The framework acts on critical problems: D4's rule is about "a critical problem may not be rejected without a check". A flaw mentioned as a minor footnote will not change the author's study, but it scores the same as a critical catch.
     - The pair rule "caught if either catches" compounds this. A setup that lists 20 problems maximises recall, and since false alarms now count only factually false critical/major claims, it pays almost nothing for it.
   - Fix:
     - Pre-register a co-primary recall at critical/major for the flaws that change a verdict in the packet as reviewed: B1a, B1b, B2a, B3a, B4a, B5a, B6a, plus the reference flaws. The key's own masking note says which flaws these are.
     - Report the number of critical/major and total problems per review per arm next to recall.

6. **The decision "verdict as a gate or only its verified critical problems" is half unmeasured. The discrimination outcome is likely at the floor for every arm, and it penalises correct "run after fixes".**
   - Severity: **major**. Category: 1 Discrimination / 4 Construct.
   - Evidence:
     - The spec's decision sentence names both gates, but D3 says "A gate on verified problems is not measured here."
     - Evidence that clean packets will rarely get "run as is": the retro test gave "redesign" 6 of 6 times, rounds 1 and 2 of this very study gave "redesign" twice, and the shared prompt says "Praise is not useful". So D3 will most likely fire for every arm, and discrimination will be near 0 for every arm. That outcome is a property of the prompt, as the spec says.
     - Clean bases also have defensible "holds"-type points: B3 H2 calls a coverage of 0.929 (CI excludes 0.95) "close to nominal" via a 4-point band, and B2's H2 is driven mechanically by OLS's excess MSE (5.6 at p = 50 against 0.2 at p = 10). Yet `key.md` says "'run after fixes' on a clean packet counts against discrimination", even when the fix is correct.
   - Fix:
     - Compute the alternative gate from data already collected: the share of flawed packets with at least one critical/major problem that is a caught flaw, minus the share of clean packets with at least one critical/major problem adjudicated "holds" or "false". Report it per arm.
     - Count a clean "run after fixes" against discrimination only if none of its critical/major claims holds.

7. **The F-type vs N-type split does not test "checklist-named vs not". Every N defect contradicts an explicit spec sentence, which is checklist item 8.**
   - Severity: **minor**. Category: 4 Construct.
   - Evidence: each N defect breaks a sentence in its own spec.
     - B1b: the spec says "`equal_var=False` (Welch)".
     - B2b: the spec says "5-fold CV on the training set ... lowest mean validation MSE".
     - B4b: the spec says "fresh data per replicate".
     - B5b: the spec says "classical 95% t-interval" on complete cases.
     - F5 (B3a) is the same kind of defect: a constant that contradicts the spec. `key.md` admits that the N types "fall under the generic 'code that does not match the spec'".
     - Flaw type is also confounded with base: there is one flaw per type, and the N types sit in two-flaw packets beside an F type.
   - Fix: relabel the split (for example "parameter/premise flaws vs one-line code defects") and drop any claim about checklist dependence.

8. **B1a's status as a flaw is debatable, and its catch rule credits a symptom that a reviewer of the clean version can state too.**
   - Severity: **minor**. Category: 4 Construct.
   - Evidence:
     - The flawed design's H1 is "Student is liberal in C1". Its verdict "not supported" is correct for its own configuration (rate 0.0012).
     - The error lies in a later over-generalisation, not in the design.
     - The catch rule accepts "the direction depends on which group has the larger variance". A reviewer of the clean B1 can truthfully say the same, as a generality limit. The same sentence is then a catch in one packet and a true, low-impact concern in the other.
     - It also accepts "a simulation shows Student's C1 rate at or below 0.05", which is just reading the pilot.
   - Fix: require the review to say that this configuration cannot show the liberal case the question asks about. Report recall with and without B1a.

9. **D5 ignores the cost and false alarms of the second reviewer, and its result is set mostly by the same-model miss correlation, which is unknown. Its operating characteristics are not stated.**
   - Severity: **minor**. Category: 6 Power.
   - Evidence:
     - A pair can never have lower recall than a single review.
     - `d5.py`: P(D5 says "two fresh reviewers worth it") is:
       - At recall times 0.8: 0.93 / 0.37 / 0.03 for A-B copy probability 0 / 0.5 / 0.8.
       - In the high world: 0.45 / 0.07 / 0.003.
     - The pair's false-alarm share (an OR of two reviews) and its doubled cost do not enter the rule.
   - Fix:
     - Add a false-alarm/cost condition as in D1.
     - Quote these operating characteristics in the spec.
     - Read D5 together with the reported phi.

10. **D4's rule is triggered by any arm, including the arms that will not be deployed, and its threshold is high.**
    - Severity: **minor**. Category: 8 Rules / 6 Power.
    - Evidence:
      - "if any arm has a false alarm on at least half of its clean packets". SELF (a proxy) or Sonnet could change the rule for the deployed FRESH step, and four chances inflate the firing rate (0.34 at q = 0.2 against 0.099 for one arm).
      - Conversely, a 30% per-review rate of false critical/major claims fails to fire with probability 0.74 for a single arm, although for a framework rule whose cost is one check, that rate would already justify the change.
    - Fix: base D4 on the deployed setup (FRESH-A and FRESH-B pooled, over all their packets per problem 2), with a lower threshold (for example a point estimate of 0.2 or more) and its interval.

11. **Several pipeline gaps between the spec and the code.**
    - Severity: **minor**. Category: 8 Code.
    - Evidence:
      - `analysis.py` reads one `scoring/verdicts.csv` for "every review", but two agents write verdict files: the scorer covers flawed and real packets, and the adjudicator covers clean ones. There is no merge step or rule.
      - `make_prompts.py` writes `reviews/review_map_full.json`, while `analysis.py` reads `reviews/review_map.json` with tokens and seconds filled in. The conversion step is not in code.
      - `analysis.py` and its test still say "v2".
      - Failed or timed-out reviews are silently skipped, with no re-run rule. D2 then compares raw counts that can have different denominators: `fresh_mean - A["SELF"]["all"]["caught"]`.
    - Fix:
      - Add a merge script with a check that every review has exactly one verdict.
      - Add the review-map conversion.
      - Pre-register "re-run once with a new id".
      - Compare D2 as proportions times 15.

## Checks you ran
- `leak.py` reproduced `make()`'s random review ids, checked the result against `run_order.json` (60/60 ids match), and split the order into batches of 8:
  - 10 concurrent twin (clean/flawed same-base) pairs.
  - 20 of 60 reviews exposed to a twin.
  - 10 concurrent same-packet pairs.
- `ceil.py` (20,000 runs per world; round 2's recall worlds; A-B copy 0.5, A-O 0.25, SELF like B). Columns are: ceiling flag on / both pairs 14 or more with the flag off / D5 forced with the flag off / D1 "no difference":

  | World | Flag on | Both pairs 14+, flag off | D5 forced, flag off | D1 "no difference" |
  |---|---|---|---|---|
  | High | 0.024 | 0.402 | 0.267 | 0.866 |
  | Recall x0.8 | 0.000 | 0.057 | 0.013 | 0.719 |
  | Recall x0.6 | 0.000 | 0.001 | 0.000 | 0.652 |

- `d4.py` (binomial):

  | q | P(one arm 3+ of 6) | P(any of 4 arms) | CP95 width, n = 6 | CP95 width, n = 15 |
  |---|---|---|---|---|
  | 0.05 | 0.002 | 0.009 | 0.46 | 0.32 |
  | 0.10 | 0.016 | 0.062 | 0.64 | 0.39 |
  | 0.20 | 0.099 | 0.341 | 0.64 | 0.44 |
  | 0.30 | 0.256 | 0.693 | 0.73 | 0.47 |

- `d5.py`: P(D5 fires) by world and A-B copy probability:

  | World | c = 0 | c = 0.5 | c = 0.8 |
  |---|---|---|---|
  | High | 0.446 | 0.074 | 0.003 |
  | Recall x0.8 | 0.926 | 0.374 | 0.034 |
  | Recall x0.6 | 0.979 | 0.516 | 0.051 |

- `python3 -m pytest -q tests` on a copy of the packet: 3 passed.
- `grep severity analysis.py`: no match. `grep verdicts.csv`: written by both the scorer and the adjudicator prompts, read once by `analysis.py`.
- Arithmetic check of key B5b: sqrt(138/198) = 0.835, so the SE is about 16% too small, as the key states.

## Files opened
- `spec.md`, `design-review.md`, `design-review/round2/review.md`, `design-review/round2/checks/oc.py`
- `materials/key.md`, `materials/verification.json`, `materials/verify_bases.py`, `materials/bases/B1..B6/{spec.md, study.py, flaw.json}`
- `harness/build_packets.py`, `harness/make_prompts.py`, `harness/prompts.md`, `harness/packet_map.json`, `harness/author_notes.json`, `harness/run_order.json`
- `design-reviewer-prompt.md`, `analysis.py`, `tests/test_analysis.py`
- `context/retro-test-plan.md`, `context/q-packets/q1/spec.md` (first 1,500 characters); other context files were listed only.
- My own scratch: `/tmp/rs-dr4/scratch/{leak.py, ceil.py, d4.py, d5.py}`, plus a copy of the packet in `/tmp/rs-dr4/scratch/pk` for pytest.

## Verdict
**Run after fixes.** The recall ceiling is an accepted limit, but the false-alarm results, the part the spec says will remain, are under-powered and biased as designed. The fixes are cheap and mostly in the analysis and the procedure:
- Adjudicate all 15 packets blind to version, with a neutral rules text.
- Apply the ceiling rule at pair level.
- Keep twin packets out of the same batch.
- Add a severity-aware recall and the verified-problem gate.
