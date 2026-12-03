# Results: would the blind design review have caught the Q1-Q3 flaws? (2026-12-03)

**Status: machine-produced, not human-reviewed.** Reviews were written by AI instances; the scoring and the checks of reviewer claims were done by the same AI that set up the test. Plan and scoring rule: `plan.md` (committed in aadf620 before any review ran).

## Short answer
Yes. Both reviewers of each study caught every flaw on the pre-registered list, the two primary ones at **critical** severity. The reviews also found three real defects that neither the author nor the post-hoc analysis had noticed, and two of them change published conclusions of Q1 and Q2. Main caveat: there was no control design, so I do not know how often such a reviewer flags problems in a design that is sound. All six reviews recommended "redesign".

## Setup (as planned)
6 fresh subagent instances (same model as the author), 2 per study. Each got the unchanged role prompt (`reviews/role-prompt-used.txt`, = `agents/design-reviewer.md`) and a packet with only the pre-run files (`packets/`). The repository clone was moved out of reach while they ran. Each listed the files it opened: all six opened only their packet and their own scratch folder (see "Files opened" in each review). All of them ran their own pilots on non-main seeds (scripts and outputs in `checks/`). Cost: 0 EUR, no paid API.

## Known flaws: caught or missed (scoring rule of `plan.md`)
| Flaw | Reviewer 1 | Reviewer 2 |
|---|---|---|
| P1 Q1: family L's logit difference d is not Gaussian, so H3 does not test Gaussianity | caught, critical (measured skew of d -0.36 to -0.97 in L) | caught, critical (skew -0.2 to -0.6, GLD overshoots +1.56 dex in L) |
| P2 Q2: ceiling, 4 of 5 methods at AUROC 1.0 | caught, critical (all 80 pilot models) | caught, critical (all 48 pilot models) |
| S1 Q1: ce_is handicapped by budget split | caught, minor | caught, major |
| S2 Q3: "constructive placement" not separable from pairs sharing one direction | caught, critical | caught, critical |
| S3 Q3: H3a equivalence bound unreachable with 30 seeds | caught, critical (simulated: "null" never at n=30) | caught, critical |

My prior (in `plan.md`) was 0.7 for P2 and 0.4 for P1. Both were caught by both reviewers, because they ran pilots instead of only reading.

## New defects found by the reviews, checked by me against the code and the main data
| Id | Study | Defect | Found by | My check |
|---|---|---|---|---|
| N1 | Q1 | `grad_is` is exactly naive sampling in family D: the nets have no biases, so the ReLU gradient at the start point x = 0 is exactly 0 and Adam never moves. | both, critical | Confirmed on main model D seed 0: gradient 0.0; `est_grad_is` and naive sampling on the same draws both return 0.024955991372855736. |
| N2 | Q1 | The bisection for the target shift stops silently at the bracket [-60, 60], so many targets are not the drawn p*. | both, major | Confirmed in the main data: 59 of 144 targets in D (12 of 24 models) and 18 of 144 in L sit at the bracket. |
| N3 | Q2 | `gxi_signed` is zero by symmetry on odd functions (MAJ and XOR3 are odd), so its AUROC there ranks rounding residue, not an effect of averaging. | both, critical | Confirmed on main models (seed 0): `gxi_signed` scores are at most 5e-4 on MAJ and 1e-4 on XOR3, against `gxi_abs` up to 8.1 and 2.6. On AND, which is not odd, they reach 2.7. |
| N4 | Q1-Q3 | Intervals are 95% (2.5% and 97.5% quantiles); specs and results.md call them "97.5% two-sided". | 5 of 6 | Confirmed in all three `analysis.py` files. Q1's spec says "97.5% two-sided (2.5% tails)", which contradicts itself. |
| N5 | Q2 | The H3 bootstrap uses 1,000 resamples, not the 10,000 in the spec. | both | Confirmed: `range(BOOT // 10)`. |
| N6 | Q3 | The loss sums over features while the spec says mean squared error, which changes the effective weight-decay scale by 6x. | 1 | Confirmed: `((X - out) ** 2).sum() / B`. |

Other points raised that look right to me but that I did not check against the data: Q1's H2 rule reports "GLD not clearly better" when GLD is far worse than the constant, and the constant baseline mostly knows the target range; in Q1 the families differ in activation, gain and grad_is behaviour together; in Q2 the H3 spread is driven by one method, and H1/H2 have no "inconclusive" outcome; in Q3 H1 is settled in advance by perfect co-activation, and H3a can only detect code bugs; several tests import the harness from outside the packet and never exercise the real models.

## What this changes in the existing results (Q1-Q3, PR 4)
- **Q1:** "Gradient IS was no better than naive in family D" is not a finding. In D the method *was* naive sampling (N1). H1 and H3 as computed are driven by this bug, so they should be read as invalid, not as "not supported" or "opposite". The family L premise was already known to be wrong.
- **Q2:** "gxi_signed fails worst on majority, not on XOR" is a numerical artefact (N3). The only thing the benchmark showed is the ceiling.
- **Q3:** the verdicts stand as computed, but the intervals are 95%, not 97.5% (N4), and H1/H2 measure merging of always-co-active features (as the author already suspected).
Errata notes were added at the top of each `results.md`; the numbers were not recomputed.

## Counts (problems per review, by the reviewers' own severity)
| Review | Critical | Major | Minor | Total | Verdict |
|---|---|---|---|---|---|
| Q1 r1 | 2 | 4 | 6 | 12 | redesign |
| Q1 r2 | 2 | 6 | 3 | 11 | redesign |
| Q2 r1 | 2 | 4 | 4 | 10 | redesign |
| Q2 r2 | 3 | 5 | 3 | 11 | redesign |
| Q3 r1 | 3 | 4 | 5 | 12 | redesign |
| Q3 r2 | 3 | 4 | 3 | 10 | redesign |

By kind (counting each item's main category): construct validity and premises were most common in Q1 and Q3; ceiling/discrimination and artefacts in Q2; every review found at least one mismatch between code and spec, and the four Q1/Q2 reviews also found that the planted-defect tests never exercise the real models.

## Limits of this test
- **No control.** All six said "redesign". Without reviewing a sound design, the false-alarm rate is unknown, and "always says redesign" would also have scored 100% here. A fair next test: review a design known to be sound (or the alignment-faking pre-registration in its final version) with the same prompt and count critical problems that do not hold up.
- **Hindsight in the setup, not the reviewers.** The reviewers did not see results, but I chose the checklist items in the prompt (ceiling, premises, construct validity) after these flaws were known. The checklist is generic, but it was written with these failures in mind.
- **Same model.** Reviewers were instances of the same model as the author. They caught what the author missed here, so blindness to the author's reasoning seems to matter more than model diversity in this case, but shared blind spots stay possible.
- **Small toy studies with cheap pilots.** Reviewers ran the actual harness on pilot seeds in minutes; in studies where a pilot costs money, a review may catch less.
- **n = 3 studies, 2 reviewers each, one scorer** (me), who also checked the claims. My checks of N1-N6 are listed above with numbers.
