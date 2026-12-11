# Results: which reviewer setup catches design flaws best, and at what false-alarm cost?

Status: machine-checked, not reviewed by a human expert. Checks: step 6 blind design review, 3 rounds (`design-review.md`); step 8 verdicts by the frozen `analysis.py` (`results/analysis.json`); step 9 blind results audit, verdict "results stand after corrections" (`results-audit.md`). Steps 3-4 predate framework v1: the round-2 reviewer's operating-characteristics simulation (`design-review/round2/checks/oc.py`) served as the discrimination check, and `tests/` test the analysis on fixtures, not the sanity checks of `airesearch/sanity.py`. Not checked: the second scorer and second adjudicator were not run (deviation), so every "holds / false" judgement rests on one blind Opus adjudicator per review; all reviewers and judges are Anthropic models. Cost: 0 EUR (subagents of this session; the paid other-provider arm was declined by the author on 2026-12-10).

Spec: `spec.md` (v4, frozen before any review). 60 blind reviews: 4 setups (SELF proxy, two fresh Opus instances FRESH-A and FRESH-B, OTHER = Sonnet) x 15 packets (6 bases in a clean and a flawed version, plus the real Q1-Q3 designs).

## Preregistered verdicts (frozen rules)

| Decision | Result | Reliability label |
|---|---|---|
| D1: add Sonnet as second reviewer instead of a second fresh Opus? | **Uninformative (ceiling)**: both pairs caught 15 of 15 | No information about the question. |
| D2 (exploratory): does self-review catch fewer flaws? | **Uninformative (ceiling)**: SELF 15, FRESH 15 of 15 | No information; SELF is also only a proxy. |
| D3: can a reviewer's verdict gate a study alone? | **Not triggered for any arm** by the frozen rule, **but not measurable** (see below) | Do not read as "the verdict is a usable gate". |
| D4: extend "check before rejecting" to major problems? | **Keep the current rule**: 0 of 30 FRESH reviews had a false critical or major claim | Moderate: one adjudicator per review, same model family. |
| D5: one or two fresh reviewers? | **Uninformative (ceiling)**: one fresh reviewer already caught 15 of 15 | No information beyond "one sufficed on this material". |

Recall per arm: 15/15 strict (95% CI 0.78-1.00), 12/12 severity-aware, also 10/10 planted and 5/5 real flaws, 6/6 checklist-type and 4/4 non-checklist flaws. Paired comparisons are all ties (McNemar p = 1); miss correlations are undefined (no misses). The audit read the reviews and confirmed the 100% recall is genuine, not a scoring artefact.

## What the study does show (preregistered quantities, but no decision attached)

- **False claims are rare.** 1 of 60 reviews (Sonnet, on a flawed packet) contained a critical or major claim that the adjudicator judged false; 0 unclear. Of 224 adjudicated problems, about 74-78% hold, 20% are real but low impact, under 1% are false. Precision (share that holds) per arm: SELF 0.79, FRESH-A 0.86, FRESH-B 0.78, OTHER 0.77.
- **The verdict line does not separate clean from flawed designs.** 23 of 24 reviews of clean packets did not say "run as is". Discrimination (flawed share not "run as is" minus clean share penalised): SELF 0.50, FRESH-A 0.67, FRESH-B 0.50, OTHER 0.50.
- **But most "clean" designs were not clean.** By the study's own adjudication, 20 of 24 clean-packet reviews contain at least one problem that holds, and 13 critical claims on clean packets hold. Two "clean" bases have real, unplanted design defects: in B2 a predictor that always outputs zero passes H1 and H2; in B6 the threshold is above the largest achievable drop, so "not supported" is certain. Only clean B5 had no problem that held, and 3 of its 4 reviewers still asked for changes. So D3 measures my materials as much as the reviewers, and the false-alarm rate on truly sound designs rests on 4 reviews of one base.
- **The verified-critical gate** (block only if a critical problem holds on checking) blocked every flawed (24/24) and real (12/12) review, no review of clean B1, B3, B4, B5 (0/16), and 7 of 8 reviews of the defective clean B2 and B6. On this material it behaves like the gate one wants; the verdict line does not.
- **Cost** (mean per review): SELF 58.7k tokens / 3.0 min, FRESH-A 60.5k / 3.4 min, FRESH-B 57.9k / 2.4 min, Sonnet 54.3k / 1.5 min. A pair costs the sum. Sonnet was as good at catching and about twice as fast.

## Forecasts versus outcome (surprise log)
- Recall: I forecast SELF 8, FRESH 9, Sonnet 8 of 15 (80% intervals 4-11, 6-12, 5-11; pairs 8-14). All were 15. 0 of 5 recall intervals covered the outcome. The round-1 design reviewer predicted the ceiling; I did not correct enough for it.
- Clean "not run as is": forecast SELF 0-5 (observed 6, miss), FRESH 1-6 (5 and 6, covered), Sonnet 1-6 (6, covered). False alarms on clean: all intervals covered 0.
- Decision probabilities (D1 0.25, D2 0.35, D3 0.5, D4 0.4; none fired): Brier score 0.149.

## Corrections after the results audit
- The verdict parser read 3 of 60 verdicts wrongly ("Redesign (or at minimum run after fixes)" was recorded as "run after fixes"). Fixed by position (`harness/extract.py`); Sonnet's clean penalised count moved from 2 to 3 of 6 and its discrimination from 0.67 to 0.50. No decision changed. The pre-fix output is kept as `results/analysis_before_parser_fix.json`.
- D1's false-alarm term in code counts all packets, the spec says clean packets: 1.0 in code, 0 by the spec. No effect (ceiling rule fires first).
- Details and responses: `results-audit.md`.

## What follows for the framework (proposals only, nothing changed)
1. The material was too easy: every setup caught every flaw, so the question "which setup is best" is still open. A rerun needs harder, subtler flaws calibrated off-arm.
2. Gate on verified critical problems, never on the reviewer's verdict line.
3. A clean control must itself pass the discrimination and sanity checks before use; two of my six did not.
4. One fresh reviewer sufficed here; Sonnet is a cheaper, equally sensitive option on this material.
The full proposals are in the framework-revision write-up linked from the PR.

## Limits (beyond those in the spec)
- Ceiling: the study cannot rank setups.
- Single adjudicator per review, same family as most arms; D4 rests on 1 false claim of 224.
- My own scoring step (verdict extraction, merging) was not blind to arm; the scorer and adjudicators were.
- Two reviews (2my8bj 18 s, cqnmmg 24 s) report implausibly short times; they resumed after a rate limit, so only the resumed part was timed.
