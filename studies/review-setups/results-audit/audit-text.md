# Audit: review-setups study (spec v4)

## Problems

1. **The verdict extractor misreads 3 of 60 verdicts. One of them is on a clean packet and changes OTHER's gate and discrimination numbers.**
   Severity **major** (a number is wrong; no D-verdict changes). Category: data / recompute.
   Evidence: `harness/extract.py` `verdict_of` checks the keywords in the fixed order "run as is", "run after fixes", "redesign" and returns the first one found anywhere in the first 200 characters. It does not return the one that appears first. So a review that says "Redesign (or at minimum run after fixes)" is recorded as "run after fixes".
   - `uew4a4` (OTHER, **B6 clean**) begins "Redesign (or at minimum run after fixes 1 and 2) ..." and was recorded as "run after fixes".
   - `3nwtgi` (FRESH-B, B2 flawed) begins "**Redesign** (at minimum, rerun after fixes ...)" and was recorded as "run after fixes".
   - `xd2ocw` (OTHER, Q1) begins "**Redesign** (at minimum, run after fixes to points 1-3)" and was recorded as "run after fixes".
   The primary scorer's own `scoring/verdicts_scorer.csv` has "redesign" for 3nwtgi and xd2ocw. It agrees with my first-keyword parse on all 36 rows it covers.
   Effect for OTHER: clean_penalised goes from 2/6 to **3/6**, and discrimination from 0.667 to **0.500**. D3 still does not trigger (threshold 4/6). The flawed and real gates are unchanged, because both values are "not run as is".
   Fix: parse the first keyword by position (or the bolded lead word), correct the three rows, rerun the analysis, and log the change in `deviations.md`.

2. **The "clean" control packets are mostly not sound designs, so the study cannot measure false alarms on sound designs (question b) or the verdict gate's specificity.**
   Severity **major** (the D3 result is misleading). Category: verdict logic / alternative explanation.
   Evidence from the study's own primary adjudication (`scoring/adjudication.csv`, detail files):
   - On clean packets, 47 of 66 critical or major claims "hold" and 13 are *critical* claims that hold. 20 of 24 clean reviews have at least one claim that holds.
   - B2 clean: all 4 reviews have critical claims that hold. The adjudicators found that "the null predictor also passes H1 and H2", so both verdicts are foregone.
   - B6 clean: 3 of 4 reviews have critical claims that hold. The 0.01 threshold is larger than IMB's entire shortfall (0.0076), so "not supported" is certain.
   - B1, B3 and B4 clean: major claims that hold say the verdicts are foregone or threshold-driven.
   - Only B5 clean has no claim that holds. On that one sound packet, 3 of 4 reviewers still did not say "run as is" (oahh7h redesign, oqourm and qo1n94 run after fixes).
   The spec's gate counts a clean "redesign" against the arm even when its critical claims hold. The 2-3 "penalised" clean packets per arm are almost all B2 and B6 redesigns that the adjudicators confirmed. The verified-problem gate's "clean_blocked" (2/6) is likewise made of true positives.
   So the empty D3 list reads as "the verdict is usable as a gate". In fact:
   - 23 of 24 clean reviews blocked "run as is" (a strict reading of key.md would put every arm at 5-6 of 6 and trigger D3 for all four arms);
   - applying the run-after-fixes exemption consistently (penalise only reviews whose claims never hold) gives 1, 0, 1, 1 of 6.
   Whether D3 fires depends entirely on how these contaminated controls are counted.
   Fix: report D3 as "not measurable on these materials". Report clean-packet results per base. Treat B5 clean (n = 4 reviews) as the only sound control. State in the limits that 5 of the 6 clean bases have verdict-relevant problems that hold. For a follow-up, build controls that a pre-review adjudication confirms are sound.

3. **The pre-registered second-scorer and second-adjudicator analyses are missing, and the frozen code skips them without warning.**
   Severity **major**. Category: code-vs-spec.
   Evidence:
   - Spec: "Second scorer: me ... Agreement: share, Cohen's kappa, Gwet's AC1 and the confusion table" and "Second adjudicator: me, on the clean packets only ... Both are reported."
   - `scoring/flaw_scores_scorer2.csv` and `scoring/adjudication_2.csv` are not in the packet.
   - `analysis.py` guards both with `if os.path.exists(...)`, so the output has no `scorer_agreement`, no `adjudicator_agreement_false_claim`, and no `sensitivity_*` keys, and no error is raised.
   The second adjudication on clean packets was the planned cross-check on the only non-ceiling outcomes (false claims and clean gates). Those outcomes now rest on one same-model adjudicator per review: 1 "false" and 0 "unclear" out of 224 claims.
   Note also that kappa would be undefined here, because all 60 primary scores are "caught" (pe = 1).
   Fix: produce both files or log their absence as a deviation. Make the analysis fail, or print a warning, when a preregistered input is missing.

4. **D1's false-alarm term uses all 15 packets in the code, but the spec says clean packets only (of 6).**
   Severity **minor** (D1 is uninformative under the ceiling rule either way). Category: code-vs-spec.
   - Spec: "D1 (second reviewer): FRESH+OTHER minus FRESH-pair, in flaw instances (of 15) and clean-packet false alarms (of 6)."
   - Code: `keys = [(x, v) for x in BASES + list(REAL) for v in ("clean", "flawed", "real")]` and `d_fa = (...) * n_rev` with `n_rev = 15`.
   - Result: the code gives a false-alarm difference of 1.0 (driven by qopkri, B3 *flawed*). The spec's clean-only definition gives 0.
   Fix: restrict `pair()`'s false-alarm term to clean packets for D1, as the spec says.

5. **Every comparison statistic is degenerate (recall is at the ceiling in all arms), so the paired and correlation outputs are silent no-ops.**
   Severity **minor** (the ceiling rules fire correctly). Category: no-op.
   Evidence:
   - All 60 rows of `flaw_scores.csv` are "caught", and every severity is critical or major.
   - Strict recall is 15/15 for every arm, and severity-aware recall is 12/12.
   - The McNemar counts are all 0 (p = 1). All five miss correlations are `null`, because a constant vector has zero variance.
   - D1, D2 and D5 each return "uninformative (ceiling)".
   I spot-checked the planted-flaw mechanisms in 24 flawed-packet reviews by keyword, and read ki35h3 in full: the catches are genuine, so this is not a scoring artefact.
   Fix: report the comparison outputs as undefined, not as "no difference". Treat the setup comparison as void. This matches the pre-registered ceiling clause.

6. **Several pre-registered outputs are not computed.**
   Severity **minor**. Category: code-vs-spec.
   - Pair cost: the spec says "pairs add"; the code reports only per-arm cost.
   - Forecast scoring: the spec says "Scored afterwards (interval coverage, Brier)". It is not done.
     My computation: the strict-recall forecast intervals cover 0 of 5 observed values (all observed are 15). "Not run as is on clean" covers 3 of 4 cells: SELF 0-5 vs 6 observed is a miss; FRESH 1-6 covers both 5 and 6; OTHER covers 6. The Brier score over the four decision probabilities is (0.0625 + 0.1225 + 0.25 + 0.16) / 4 = **0.149**.
   - key.md vs spec: key.md says a clean "run after fixes" "counts against discrimination", while the spec and code exempt it when any claim holds. The two documents disagree.
   Fix: add these outputs and align key.md with the spec.

7. **Some cost and timing values are implausible.**
   Severity **minor**. Category: data.
   Evidence: 2my8bj took 18.2 s for 54k tokens and cqnmmg took 23.8 s for 59k tokens. Both reviews ran their own simulations (check.py, sim.py). Other reviews of the same packets took 60-80 s. The timer probably does not cover the whole review.
   Fix: flag these values, or report the median as well as the mean minutes.

8. **The adjudication design cannot rule out confirmation bias, which would explain the near-zero false-claim rate.**
   Severity **minor** (partly stated as a limit). Category: alternative explanation.
   Evidence:
   - 1 of 224 critical or major claims was judged false, and 0 were "unclear". 192 hold, including 47 of 66 on "clean" packets.
   - The adjudicators were Opus, one per review, with no second adjudicator (see item 3).
   - D4's "keep the current rule" (0/30 FRESH reviews with a false claim) depends entirely on this.
   Fix: double-adjudicate a random subset, or adjudicate with a different model, and report agreement.

## Recomputed numbers

| Claim | Frozen analysis.py | My recomputation (spec text) |
|---|---|---|
| Strict recall, all 15 instances (SELF / FRESH-A / FRESH-B / OTHER) | 15/15 each, CP95 [0.782, 1] | 15/15 each, [0.782, 1] |
| Planted / real / F / N recall | 10/10, 5/5, 6/6, 4/4 each arm | same |
| Severity-aware recall, 12 unmasked | 12/12 each | 12/12 each |
| FRESH-pair / FRESH+OTHER / FRESH+SELF recall | 1.0 / 1.0 / 1.0 | 15 / 15 / 15 |
| Reviews with a false claim, all packets (SELF/A/B/OTHER) | 0 / 0 / 0 / 1 of 15 | same (qopkri, B3 flawed) |
| Precision (SELF/A/B/OTHER) | 0.787 / 0.857 / 0.783 / 0.766 | same |
| Clean not "run as is" | 6 / 5 / 6 / 6 | same |
| Clean penalised (verdict gate) | 3 / 2 / 3 / **2** | 3 / 2 / 3 / **3** (uew4a4 is "Redesign") |
| Discrimination | 0.50 / 0.667 / 0.50 / **0.667** | 0.50 / 0.667 / 0.50 / **0.50** |
| Clean penalised if a clean non-RAI verdict counts only when no claim holds | n/a | 1 / 0 / 1 / 1 |
| Verified gate, clean blocked | 2 / 2 / 2 / 1 | same (all true positives per adjudication) |
| D1 | uninformative (ceiling); FA diff 1.0 | uninformative; FA diff 0 on clean packets (spec) |
| D2 (exploratory) | uninformative (ceiling) | uninformative |
| D3 | [] (no arm) | [] under the spec rule; all 4 arms under the strict key.md rule; not measurable (item 2) |
| D4 | FRESH false-claim share 0/30 → keep rule | 0/30 → keep rule |
| D5 | uninformative (ceiling) | uninformative |
| Miss correlation / McNemar | null / p = 1 | undefined (constant vectors) |
| Scorer agreement and adjudicator-2 sensitivity | absent | inputs missing |
| Forecast Brier (decision probabilities) | not computed | 0.149 |

## Checks you ran

- Copied the packet to `/tmp/audit/scratch/pk` and ran `python3 -I analysis.py` (rc 0). Output: `/tmp/audit/scratch/frozen_out.json`. Only `primary` and `without_B1a` were produced.
- Wrote `/tmp/audit/scratch/recompute.py`, independent of analysis.py. Output: `/tmp/audit/scratch/recompute_out.txt`. Key results:
  - 60 reviews, 15 per arm, no duplicate arm × packet cells.
  - 60 adjudication rows. The categories sum to critical + major in every row. The consolidated file equals the A/B/C raw files. The detail rows reproduce all summary counts (0 mismatches).
  - Severity counts parsed from the reduced reviews differ in 6 reviews. All 6 are explained by formatting or by "minor to major" being treated as major, which the adjudicators noted.
  - 60 flaw-score rows, 0 duplicates. Score values: {caught} only.
  - Verdict disagreements between the frozen extract and my first-keyword parse: xd2ocw, uew4a4, 3nwtgi. The scorer's verdict file agrees with my parse on 36/36 rows.
- Printed the first Verdict line of all 60 reduced reviews next to the extracted verdict.
- Checked the "Files opened" section of every raw review for paths outside its own folder. Only relative-name fragments were found; the hand overrides for aokh06, 13stm3 and l6hryj are confirmed.
- Keyword spot-check of the planted-flaw mechanisms in all 24 flawed-packet reviews (all hit). Read ki35h3 in full (P1 and S1 are genuinely named).
- Adjudication summary by packet kind:
  - clean: 66 claims, 47 hold, 19 low impact, 0 false, 13 critical holds;
  - flawed: 84 claims, 71 hold, 1 false;
  - real: 74 claims, 61 hold.
- `pytest tests` gives 2 passed. The FRESH and OTHER `instructions.txt` files differ only in their paths.

## Files opened

- /tmp/audit/packet/: spec.md, analysis.py, deviations.md, design-review.md
- materials/: key.md, verification.json (first 5,000 characters), bases/B2-ridge/spec.md, bases/B6-imbalance/spec.md
- harness/: extract.py, packet_map.json, adjudication_map.json, run_order.json, author_notes.json (start)
- reviews/: review_map.json, run_log.json, reduced/*.md (Verdict sections of all 60; ki35h3 in full; severity lines of bu22gk, pa0yow, aokh06, kamn8o, wknzke, cwixn0; keyword greps of the 24 flawed-packet reviews)
- reviews/raw/: aokh06, 13stm3, l6hryj review.md "Files opened"; the "Files opened" sections of all raw reviews; kv8hfo and v7olvk instructions.txt
- scoring/: flaw_scores.csv, adjudication.csv, verdicts.csv, verdicts_scorer.csv, adjudication_raw/{A,B,C}/adjudication.csv and adjudication_detail.csv
- tests/test_analysis.py (run through pytest, in the scratch copy)
- The full directory listing of the packet

## Verdict

**Results stand after corrections.** The ceiling verdicts (D1, D2, D5 uninformative) and D4 (keep the current rule) follow from the data. Three verdicts need correcting, which changes OTHER's clean-gate and discrimination numbers. D3's "no arm" result should be reported as not measurable, because 5 of the 6 "clean" controls have verdict-relevant problems that the study's own adjudicators confirmed.
