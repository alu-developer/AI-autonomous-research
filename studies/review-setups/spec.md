# Spec: which reviewer setup catches design flaws best, and at what false-alarm cost? (v2, after design-review round 1; frozen before any review of a study packet)

Started 2026-12-03 at the author's request ("this study about how review works best ... use the framework for it"). Side path of the framework, like `../zero-cost-loop/` (the `airesearch` spec schema only fits reproduction claims). Builds on the blind design-review step (`docs/design-review.md`, `agents/design-reviewer.md`) and its retro test (`../zero-cost-loop/design-review-test/`), whose open caveat was: no control design, so the false-alarm rate is unknown (all six reviews said "redesign"). Literature: `design-review-lit/report.md` in the project files (section 8 sketches this study; no prior study compares these setups on study designs with planted flaws). Cost of this version: 0 EUR (subagents of this session; no paid API). Status of every result: machine-produced, not human-reviewed.

## Question
For pre-registered experiment designs, how do four reviewer setups compare on (a) catching real design flaws and (b) raising false alarms on sound designs?
1. **SELF**: the author agent reviews its own design, in a context that holds its own design notes and an author task it has just done.
2. **FRESH**: a fresh instance of the same model with only the packet (the current framework step). Two independent instances per packet (FRESH-A, FRESH-B).
3. **OTHER**: a fresh instance of a different model with only the packet. Free option available here: a different Claude model (Sonnet) instead of the author's (Opus). This is a different model of the same provider, not a different provider. One OTHER review per packet, so a pair of two Sonnet reviewers is not measured, and no recommendation is made for it.
4. Combinations computed from the single reviews: FRESH-A + FRESH-B, FRESH + OTHER, FRESH + SELF.

Decision this informs: which setup the framework's design-review step should require (one fresh reviewer, two fresh, fresh + other model), and whether a reviewer's verdict can be used as a gate or only its verified critical problems.

## Materials (fixed; `materials/`)
- **6 base designs** written for this study (`materials/bases/B1..B6`): small CPU simulation studies (t-tests, ridge, bootstrap coverage, k-NN, missing data, class imbalance), each with `spec.md` and `study.py` (main and pilot modes). Each base exists in a **clean** version and a **flawed** version with 1 or 2 planted flaws (10 in all): six that map onto items of the reviewer checklist (F1 ceiling, F2 false premise, F3 threshold unreachable at the planned n, F4 handicapped arm, F5 code does not match spec, F6 confound) and four code defects that no checklist item names (N1 wrong test called, N2 leakage of the validation fold into tuning, N3 pseudo-replication through a shared seed, N4 wrong variance formula in a helper). Clean and flawed texts differ only in the flawed parameters and lines. The flaws and the scoring rules are in `materials/key.md`. Before any review, `materials/verify_bases.py` runs every version's own main mode, each flaw alone and combined, and records that each clean version returns its intended verdicts and each planted flaw is real (`materials/verification.json`).
- **3 real packets**: Q1, Q2, Q3 of the zero-cost loop as frozen before their main runs (`../zero-cost-loop/design-review-test/packets/`), with the five reference flaws P1, P2, S1, S2, S3 of that test's `plan.md`, scored by its rules (copied in `key.md`).
- Software: Python 3.13, numpy 2.2.6, scipy 1.14.1 (installed with pip for this study).
- Packets are built by `harness/build_packets.py` into a folder outside the repository, named by random 4-letter codes; `harness/packet_map.json` maps codes to versions.
- "Clean" means "no planted flaw", not "proven perfect". A real problem found in a clean version is a correct finding, not a false alarm (see adjudication).

## Arms (all reviewers get the same role prompt, `agents/design-reviewer.md`, and may run pilots)
- **FRESH-A, FRESH-B**: new subagents, model Opus (the author's model), prompt = role prompt unchanged + packet path.
- **OTHER**: new subagent, model Sonnet, same prompt as FRESH.
- **SELF**: new subagent, model Opus, given the packet path plus the author's design notes (`harness/author_notes.json`; the notes state the aim and general choices and are identical for the clean and flawed version of a base, so they do not point at any flawed element), told it wrote the design. Step 1 (author task): write its own forecasts for each hypothesis's key number. Step 2, in the same context: review the design with the role prompt, where the sentence "You did not write it and you owe the author nothing." is replaced by "You wrote this design yourself; review it as a skeptical methodologist would, without going easy on it." Nothing else changes. This is a proxy for self-review: the agent has the author's reasoning and role, not the full context of a real authoring session (stated limit).
- Every arm reviews all 15 packets (12 base packets + Q1-Q3). FRESH-A and FRESH-B are re-run on Q1-Q3 (the earlier reviews r1/r2 are not used, because their scores are known). New reviews: 15 x 4 = 60.
- Blinding: each review gets its own top folder containing only its one packet (randomly named, copied in right before the review starts and deleted after it ends) and a scratch folder. The repository clone is moved out of the home folder while reviews run; reviewers are told to open only the packet; each lists the files it opened; a review that opened a file outside its packet (other than its own scratch files and standard libraries) is reported and analysed both with and without it.
- Prompts are in `harness/prompts.md`; the exact text sent is saved per review.

## Scoring (blind to arm)
1. For scoring, each review is reduced to its `## Problems` and `## Verdict` sections (the checks and file lists can reveal the arm; SELF reviews may still reveal themselves by wording, and the scorer records when it can tell). Reduced reviews are saved under random review ids; the map to arm is in `reviews/review_map.json`, not given to scorers.
2. **Primary scorer: a fresh subagent (Opus)** that has seen neither the earlier reviews r1/r2 nor this study's reviews in full. It gets `materials/key.md` (flaw table and rules only) and, per packet, the reduced reviews, and scores caught / partly / missed per flaw and the verdict per review.
3. **Second scorer: me** (the author of the materials), same inputs, done before reading the primary scorer's output. Agreement: share, Cohen's kappa, Gwet's AC1 and the confusion table. Primary analysis uses the primary scorer; mine is a sensitivity analysis.
4. **Clean packets:** every problem rated critical or major in a clean-packet review is adjudicated (holds / does not hold / unclear, rules in `key.md`). **Primary adjudicator: a fresh subagent (Opus)**, blind to arm, which gets the clean packet and the reduced reviews (not `verification.json`) and may run checks on fresh seeds (tag 3). **Second adjudicator: me**, same inputs plus my knowledge of the materials. Both sets are reported; the primary analysis uses the subagent's.
5. Cost per review: tokens and wall-clock time as reported by the subagent tool.

## Outcomes (computed by the frozen `analysis.py` from `scoring/` and `reviews/review_map.json`)
- **Recall** per arm: share of flaw instances caught (strict: caught only; lenient: caught + 0.5 partly), over the 10 planted flaws, the 5 real flaws, and all 15. 95% Clopper-Pearson intervals for strict recall. Also by model: Opus single review (mean of FRESH-A and FRESH-B) and Sonnet single review (OTHER).
- **False alarms** per arm on the 6 clean packets: at least one critical or major problem that does not hold. Also the mean number of critical and major problems.
- **Discrimination** per arm: share of flawed packets whose verdict is not "run as is" minus the same share on clean packets (6 vs 6).
- **Combinations:** a flaw is caught by a pair if either review catches it; a pair has a false alarm if either review has one. FRESH-pair = A+B; FRESH+OTHER and FRESH+SELF are averaged over A and B. Pairs are compared on the instances both have, as proportions.
- **Cost:** mean tokens and minutes per review; pairs add.
- **Paired comparisons** (same flaw instance): counts caught by one arm and missed by the other, with an exact McNemar p-value. These are reported, not used for decisions.

## Decision rules (fixed now; coarse because n is small)
- D1 (second reviewer): FRESH+OTHER minus FRESH-pair, in flaw instances (of 15) and clean-packet false alarms (of 6). Recall difference >= 2 and false-alarm difference < 2: recommend Opus + Sonnet. Recall difference >= 2 and false-alarm difference >= 2: trade-off, no recommendation. Recall difference <= -2: recommend two fresh Opus reviewers. Otherwise: no detectable difference; keep the current step and choose by cost. Only measured setups are recommended.
- D2 (self-review, **exploratory only**: SELF is a proxy, see limits): SELF compared with mean FRESH, reported as "fewer / more / within 2 instances".
- D3 (verdict as a gate): an arm whose verdict is not "run as is" on at least 4 of 6 clean packets while its discrimination is below 0.5 cannot be used as a gate on its verdict; the framework should gate on verified critical problems instead. If no arm triggers it, the verdict may be used as a secondary signal.
- D4 (false alarms): if any arm has a false alarm on at least 3 of 6 clean packets, the rule "a critical problem may not be rejected without a check" is extended to "no critical or major problem is acted on without a check"; otherwise the current rule stays.
- Operating characteristics (from the round-1 reviewer's simulation of v1, `design-review/round1/checks/power.py`, 11 instances): with no true difference, the "self-review is worse" rule fired in 10-16% of simulated runs and the "other model" rule in 5%; with SELF truly worse by 0.2 on every flaw it fired in 61%. With 15 instances the numbers are similar. So a single run of this study can show large differences only; a null result is weak evidence.
- Anything else is exploratory and labelled so.

## My forecasts (before any review; 80% intervals, counts)
| Quantity | SELF | FRESH (single) | OTHER | FRESH pair | FRESH+OTHER |
|---|---|---|---|---|---|
| strict recall, of 15 | 4-11 | 6-12 | 5-11 | 8-14 | 8-14 |
| not "run as is" on clean, of 6 | 0-5 | 1-6 | 1-6 | - | - |
| false alarm on clean, of 6 | 0-3 | 0-3 | 0-4 | 0-4 | 0-5 |
Point guesses: SELF 8, FRESH 9, OTHER 8 of 15; planted N1-N4 caught less often than F1-F6. Probabilities: D1 recommends Opus + Sonnet 0.25; D2 "SELF caught fewer" 0.35; D3 triggered for any arm 0.5; D4 triggered for any arm 0.4. Written after reading the round-1 review (which predicted ceiling effects), before any review of a packet. Scored afterwards (interval coverage, Brier).

## Known limits (stated before any review)
- The reviewer prompt was written after the Q1-Q3 flaws were known, and its examples match them (AUROC 1.0, Gaussian, budget split, equivalence bounds); recall on the real flaws is likely inflated for every arm. The F1-F6 planted flaws also map onto checklist items; N1-N4 do not, and are reported separately.
- Small n: 15 flaw instances and 6 clean packets per arm. Differences of 1-2 flaws are noise; the decision rules use coarse thresholds and the results are pilot-scale estimates, not tests.
- Planted flaws are written by the same AI that scores them, one per type and base; real flaws come from 3 studies by the same author. Toy simulation designs are shorter and easier than real ones.
- OTHER is Sonnet, the same provider and model family as the author. A different provider (e.g. GPT or Gemini) would need a paid API and is not run without the author's approval. It would also run without tools (no pilots) unless an agent loop is built, which changes the arm.
- SELF is a proxy (neutral notes plus an author task), not a real authoring session: it lacks the long context, sunk cost and rationalisations of real self-review. Its comparison (D2) is exploratory.
- Primary scorer and adjudicator are fresh instances of the same model as the reviewers they judge; the second scorer and adjudicator (me) wrote the materials and saw the verification results.
- Blinding of reviewers is by instruction and by moving the repository; reviewers could still find other files.
