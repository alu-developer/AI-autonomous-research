# Design review log: amendment 2 of Q1 and Q2 (recompute with the bugs fixed)

Process: `../../../docs/design-review.md`. Machine-produced, not human-reviewed.
Why this review exists: amendment 2 re-runs Q1 and Q2 with fixed code, and the repository rule is "no main run without a blind design review".

## Round 1 (2026-12-03)
- Reviewer: a fresh Claude subagent (same model family as the author, so shared blind spots are likely), given only `agents/design-reviewer.md` unchanged plus a short packet note (where the packet is, which seeds are main data, focus on whether the fixes are correct). It had no access to the author's chat, results, deviation logs or errata. It listed the files it opened (all inside the packet; see the review).
- Packet: `packet/` as committed in 9874ba2 (frozen specs, frozen code, amendment texts and code, tests, question text).
- Full review: `reviews/round1.md`. Verdict: Q1 run after fixes; Q2 redesign or report analytically.

| id | severity | category | one-line summary | author response |
|---|---|---|---|---|
| R1-1 | critical | discrimination / ceiling / construct | Q2: after the fix all verdicts are fixed by symmetry + ceiling | **accepted as stated limit**: amendment now declares before the data that H1-H3 will be reported as consequences of a proof and a ceiling, not as findings; curvature point added as a limit. A redesign of Q2 is proposed, not done (a new study is the author's decision) |
| R1-2 | major | code vs spec | TOL rule cuts real MIX signal | **fixed**: TOL rule dropped; analytic value 0.5 only on MAJ and XOR3 |
| R1-3 | major | construct / rules open | XOR3 residue carries rank info; H1 flips with TOL | **fixed** (analytic rule, no threshold); uncorrected AUROC reported as sensitivity |
| R1-4 | critical (for H1) | fair comparison / construct | Q1 H1 decided by a degenerate ce_is | **accepted as stated limit**: frozen H1 stays primary; H1a and H1b reported separately as a post-hoc reading declared before the data; ce_is not repaired (new estimator after a pilot) |
| R1-5 | major | power / construct | Q1 H3 likely inconclusive and confounded | **fixed** (report both components) + stated limit |
| R1-6 | minor-major | premises | grad_is unstable in D | **fixed** (floor-hit descriptives added) + stated limit; no multi-start |
| R1-7 | major | code vs spec | cwd-relative paths could skip the re-run or overwrite originals | **fixed**: paths anchored to the script's folder |
| R1-8 | minor | code vs spec | Q2 analysis crashes on exclusions | **fixed** |
| R1-9 | minor | rules open | no rule if bisection raises | **fixed**: abort and amend |
| R1-10 | minor | code vs spec | tests miss the D-model failure | **fixed**: test that grad_is leaves 0 and moves on a D model (MIX TOL test moot after R1-2) |
| R1-11 | minor | rules open | primary interval level chosen post hoc | **accepted as stated limit** (both levels reported) |

Counts: 2 critical, 5 major (counting R1-6 as major), 4 minor. By category: construct validity 4, code vs spec 3, rules left open 2, fair comparison 1, power 1, premises 1, discrimination/ceiling 1 (several items have more than one category).

## Round 2 (2026-12-03)
- Reviewer: a new fresh Claude subagent, same role prompt, packet re-frozen at 1c7bbd1 plus `previous-review/` (round-1 review and responses). Files opened: all inside the packet.
- Full review: `reviews/round2.md`. Verdict: run after fixes. **No critical problem**, so the review stops after this round (step 6); remaining points fixed as reporting rules or stated limits.

| id | severity | category | one-line summary | author response |
|---|---|---|---|---|
| R2-1 | major | construct / alternative explanations | Q1 H3 "supported" would come from GLD failing less in L; L no more Gaussian than D | **fixed**: declared reading + guard + shape diagnostics of d (`diag_d.py`) |
| R2-2 | major | rules left open | no rule for the H1a/H1b post-hoc reading | **fixed**: rule written before data, computed in `analysis_a2.py` |
| R2-3 | minor | construct | H2 rule cannot say "worse than constant" | **fixed**: sign reading added |
| R2-4 | minor | code vs spec | H3 components without intervals | **fixed**: cluster bootstrap per component |
| R2-5 | minor | reporting | Q2 "supported" label for a proof-determined value | **fixed**: `verdict_status` label; flip stated in report |
| R2-6 | minor | code vs spec | Q2 top-k on odd types ranks residue | **fixed**: undefined |
| R2-7 | minor | premises | no near-oddness precondition | **fixed**: ratio < 1e-2 and oddness < 0.1, failing models listed and left uncorrected |
| R2-8 | minor | code vs spec | stale TOL text | **fixed** (struck through) |
| R2-9 | minor | rules left open | partial records after an abort | **fixed**: abort moves results aside, new folder |

Counts: 0 critical, 2 major, 7 minor.

## What the review did not cover
Same-model reviewers (shared blind spots likely); no human review. The reviews checked the amended code and rules, not whether ce_is or grad_is are good estimators in general, and not whether the original Q1/Q2 questions are worth answering.
