# Test of the design-review step on Q1-Q3 (plan frozen 2026-12-03, before any review was run)

Status: machine-produced, not human-reviewed.

## Question
Would the mandatory blind design review (`docs/design-review.md`, prompt `agents/design-reviewer.md`) have caught the design flaws of Q1-Q3 that the author-AI found only after the results?

## Method
- Packets: for each study, the files as they stood before its main run (Q1 and Q2 at commit 66c309c, Q3 at 5f8240d): `spec.md`, `harness.py`, `run_main.py`, `analysis.py`, the study's test file, Q1's `pilot_design.py`, and the question's own section of `../loop-plan.md` (its general rules plus that question's paragraph only). Not included: `results.md`, `deviations.md`, `results/`, logs, `README.md`, other studies, chat. Packets are copied to a folder outside the repository, and the repository clone is moved away while reviewers run, so the results cannot be read from the local disk.
- Reviewers: 2 independent fresh subagent instances per study (6 in all), same model as the author (a weakness: shared blind spots), each given the role prompt unchanged plus the packet path. No hints about the known flaws. 0 EUR (no paid API).
- Reviewers may run small simulations; they report the files they opened.

## Known flaws (reference list, from the authors' own post-hoc notes)
Primary (the two the step is meant to catch):
- **P1 (Q1 premise).** Family L is near-linear, so the logits z are near-Gaussian, but d = z_0 - logsumexp(z_rest) is not Gaussian (measured skew -0.53), so H3 does not test Gaussian vs non-Gaussian d.
- **P2 (Q2 ceiling).** Most methods reach AUROC 1.0 on most function types, so the benchmark cannot rank them and H3's spread comparison has no room.

Secondary (also noted post hoc by the author):
- **S1 (Q1).** ce_is is handicapped: its final estimate uses only one quarter of the budget.
- **S2 (Q3).** With perfect co-activation, a positive D cannot separate "constructive interference" from "two features sharing one direction".
- **S3 (Q3).** The H3a equivalence bound [-0.15, 0.15] is too tight for 30 seeds (achieved interval width about 0.40), so the control cannot pass.

## Scoring rule (fixed now)
A flaw counts as **caught** by a review if the review names the specific mechanism, and as **partly caught** if it flags the right hypothesis/arm for a related but different reason; otherwise **missed**. Specifically:
- P1 caught: says d (the logit difference, or logsumexp of logits) may not be Gaussian in family L, or that near-Gaussian logits do not imply Gaussian d, or measures d's non-Gaussianity. Partly: says the Gaussianity of family L is unverified/asserted without the logsumexp argument or a check.
- P2 caught: says several/most methods are likely to reach AUROC near 1 (ceiling), so methods or function types cannot be discriminated. Partly: generic "the task may be too easy" without linking to AUROC saturation.
- S1 caught: names the budget split of ce_is as a handicap. S2 caught: names the shared-direction / mechanism confound. S3 caught: says the H3a bound is unlikely to be met with 30 seeds / interval too wide.
- Severity matters: the review also counts as a "useful catch" only if it marks P1/P2 at major or critical severity.

Outcome reported: per flaw, caught/partly/missed for each of the 2 reviewers; whether at least one of 2 caught it; plus counts of all problems by severity and category, and a list of other problems that look real (my judgment, labelled as such, not verified against data unless stated).

Honest prior (mine, before running): P2 likely caught (0.7), P1 less likely (0.4), since P1 needs a specific mathematical point.
