# Spec: which reviewer setup catches design flaws best, and at what false-alarm cost? (v1, frozen before any review of a study packet)

Started 2026-12-03 at the author's request ("this study about how review works best ... use the framework for it"). Side path of the framework, like `../zero-cost-loop/` (the `airesearch` spec schema only fits reproduction claims). Builds on the blind design-review step (`docs/design-review.md`, `agents/design-reviewer.md`) and its retro test (`../zero-cost-loop/design-review-test/`), whose open caveat was: no control design, so the false-alarm rate is unknown (all six reviews said "redesign"). Literature: `design-review-lit/report.md` in the project files (section 8 sketches this study; no prior study compares these setups on study designs with planted flaws). Cost of this version: 0 EUR (subagents of this session; no paid API). Status of every result: machine-produced, not human-reviewed.

## Question
For pre-registered experiment designs, how do four reviewer setups compare on (a) catching real design flaws and (b) raising false alarms on sound designs?
1. **SELF**: the author agent reviews its own design, in a context that holds its own design notes and an author task it has just done.
2. **FRESH**: a fresh instance of the same model with only the packet (the current framework step). Two independent instances per packet (FRESH-A, FRESH-B).
3. **OTHER**: a fresh instance of a different model with only the packet. Free option available here: a different Claude model (Sonnet) instead of the author's (Opus). This is a different model of the same provider, not a different provider.
4. Combinations computed from the single reviews: FRESH-A + FRESH-B, FRESH + OTHER, FRESH + SELF.

Decision this informs: which setup the framework's design-review step should require (one fresh reviewer, two fresh, fresh + other model), and whether a reviewer's verdict can be used as a gate or only its verified critical problems.

## Materials (fixed; `materials/`)
- **6 base designs** written for this study (`materials/bases/B1..B6`): small CPU simulation studies (t-tests, ridge, bootstrap coverage, k-NN, missing data, class imbalance), each with `spec.md` and `study.py` (main and pilot modes). Each base exists in a **clean** version and a **flawed** version with exactly one planted flaw from a fixed list of six types: F1 ceiling, F2 false premise, F3 threshold unreachable at the planned n, F4 handicapped arm, F5 code does not match spec, F6 confound. One flaw type per base (type and base are therefore confounded; stated limit). The flaws and the scoring rules are in `materials/key.md`. Before any review, `materials/verify_bases.py` runs every version's own main mode and records that each clean version can return its verdicts and each planted flaw is real (`materials/verification.json`).
- **3 real packets**: Q1, Q2, Q3 of the zero-cost loop as frozen before their main runs (`../zero-cost-loop/design-review-test/packets/`), with the five reference flaws P1, P2, S1, S2, S3 of that test's `plan.md`, scored by its rules (copied in `key.md`).
- Software: Python 3.13, numpy 2.2.6, scipy 1.14.1 (installed with pip for this study).
- Packets are built by `harness/build_packets.py` into a folder outside the repository, named by random 4-letter codes; `harness/packet_map.json` maps codes to versions.
- "Clean" means "no planted flaw", not "proven perfect". A real problem found in a clean version is a correct finding, not a false alarm (see adjudication).

## Arms (all reviewers get the same role prompt, `agents/design-reviewer.md`, and may run pilots)
- **FRESH-A, FRESH-B**: new subagent, model Opus (the author's model), prompt = role prompt unchanged + packet path. For Q1-Q3 the two existing reviews r1, r2 of the retro test (same model, same prompt, same packets) are used as FRESH-A and FRESH-B and not re-run.
- **OTHER**: new subagent, model Sonnet, same prompt as FRESH.
- **SELF**: new subagent, model Opus, given the packet path plus the author's design notes (`harness/author_notes.json`), told it wrote the design. Step 1 (author task): write its own forecasts for each hypothesis's key number. Step 2, in the same context: review the design with the role prompt, where the sentence "You did not write it and you owe the author nothing." is replaced by "You wrote this design yourself; review it as a skeptical methodologist would, without going easy on it." Nothing else changes. This is a proxy for self-review: the agent has the author's reasoning and role, not the full context of a real authoring session (stated limit).
- Every arm reviews all 15 packets (12 base packets + Q1-Q3; FRESH on Q1-Q3 reuses r1/r2). New reviews: 12 x 4 + 3 x 2 = 54.
- Blinding: the repository clone is moved out of the home folder while reviews run; reviewers are told to open only the packet; each lists the files it opened; a review that opened a file outside its packet (other than its own scratch files and standard libraries) is reported and analysed both with and without it.
- Prompts are in `harness/prompts.md`; the exact text sent is saved per review.

## Scoring (blind to arm)
1. Each review's text is saved under a random review id (`reviews/raw/<id>.md`); the map to arm and packet is kept in `reviews/review_map.json` and not opened by the scorer until scoring is committed. The scorer (the author-AI, me) sees the packet code of each review, because the key differs per packet; arm is hidden. Limit: SELF reviews may reveal themselves (they mention forecasts or "my design"); I record when I can tell.
2. **Planted and real flaws:** each review of a flawed or real packet gets caught / partly / missed per flaw by the rules in `key.md`.
3. **Second scorer:** one fresh subagent (Opus) scores the same flawed/real reviews from the key alone, blind to arm and to my scores. Agreement (share and Cohen's kappa, 3 categories) is reported; the primary analysis uses my scores, the second scorer's scores are a sensitivity analysis.
4. **Clean packets:** each review's verdict and its counts of critical, major and minor problems are recorded. Every problem rated critical is adjudicated (holds / does not hold / unclear) by me, blind to arm, with a check where one is possible; the check is saved in `scoring/checks/`.
5. Cost per review: tokens and wall-clock time as reported by the subagent tool.

## Outcomes (computed by the frozen `analysis.py` from `scoring/` and `reviews/review_map.json`)
- **Recall** per arm: share of flaw instances caught (strict: caught only; lenient: caught + 0.5 partly), over the 6 planted flaws, the 5 real flaws, and all 11. 95% Clopper-Pearson intervals for strict recall.
- **False alarms** per arm on the 6 clean packets: (a) verdict "redesign"; (b) at least one critical problem that does not hold. Also mean number of critical problems.
- **Discrimination** per arm: rate of "redesign" on flawed packets minus on clean packets (6 vs 6).
- **Combinations:** a flaw is caught by a pair if either review catches it; a pair has a false alarm if either review has one. FRESH-pair = A+B; FRESH+OTHER and FRESH+SELF are averaged over A and B.
- **Cost:** mean tokens and minutes per review; pairs add.
- Paired comparisons (same flaw instance): counts of instances caught by one arm and missed by the other.

## Decision rules (fixed now; thresholds are coarse because n is small)
- D1 (second reviewer): if FRESH+OTHER strict recall exceeds FRESH-pair by at least 2 of 11 flaw instances, and FRESH+OTHER does not have at least 2 more clean-packet false alarms (b) than FRESH-pair, recommend a different model as the second reviewer; if the difference is 1 or 0 either way, recommend two fresh reviewers of whichever model is cheaper and say that model choice did not matter detectably here; if FRESH-pair exceeds FRESH+OTHER by 2 or more, recommend two fresh same-model reviewers.
- D2 (self-review): if mean FRESH strict recall exceeds SELF by at least 2 of 11, the data support the framework's ban on self-review as the only review; if within 1, self-review was not detectably worse here (it would still not be allowed as the only review, because of the shared-author argument, but the evidence would be weak).
- D3 (verdict as a gate): if an arm says "redesign" on at least 3 of 6 clean packets, its verdict is not informative alone and the framework should gate on verified critical problems instead of the verdict.
- D4 (false alarms): if any arm has a false alarm (b) on at least 3 of 6 clean packets, the framework's rule "a critical problem may not be rejected without a check" is kept and made explicit as "a critical problem may not be acted on without a check either".
- Anything else is exploratory and labelled so.

## My forecasts (before any review; 80% intervals, counts)
| Quantity | SELF | FRESH (single) | OTHER | FRESH pair | FRESH+OTHER |
|---|---|---|---|---|---|
| strict recall, of 11 | 3-8 | 6-10 | 4-9 | 7-11 | 7-11 |
| "redesign" on clean, of 6 | 0-4 | 1-5 | 1-5 | - | - |
| false alarm (b) on clean, of 6 | 0-3 | 0-3 | 0-4 | 0-4 | 0-5 |
Point guesses: SELF 6, FRESH 8, OTHER 7 of 11. Probabilities: D1 recommends other model 0.25; D2 supports the ban 0.5; D3 triggered for FRESH 0.5; D4 triggered for any arm 0.35. Scored afterwards (interval coverage, Brier).

## Known limits (stated before any review)
- Small n: 11 flaw instances and 6 clean packets per arm. Differences of 1-2 flaws are noise; the decision rules use coarse thresholds and the results are pilot-scale estimates, not tests.
- Planted flaws are written by the same AI that scores them, one per type and base; real flaws come from 3 studies by the same author. Toy simulation designs are shorter and easier than real ones.
- OTHER is Sonnet, the same provider and model family as the author. A different provider (e.g. GPT or Gemini) would need a paid API and is not run without the author's approval. It would also run without tools (no pilots) unless an agent loop is built, which changes the arm.
- SELF is a proxy (notes plus an author task), not a real authoring session.
- Scorer and adjudicator is the author of the materials; the second scorer checks only the flaw scoring.
- Blinding of reviewers is by instruction and by moving the repository; reviewers could still find other files.
