# Design review log: Q2 rerun

## Round 1 (2026-12-14)
- Reviewer: fresh subagent (Opus, Claude Code Agent tool, general-purpose), prompt = `agents/design-reviewer.md` verbatim with packet path. Blind: packet `/tmp/rv/zt4w/packet` outside the repository (v1 spec, code, tests, calibration pilot and gate output, original Q2 spec/harness and amendment-2 results, `rules.md`, `airesearch/` helpers). Its file list shows only packet files.
- Packet commit: 651169d. Full review: `design-review/round1.md`; its scripts: `design-review/round1-scratch/`.
- Verdict line: "redesign" (advice only).

| id | severity | category | summary | response |
|---|---|---|---|---|
| 1 | critical | construct / confound | at m_train = 32 the net does not compute the target; oracle AUROC 0.82 on MIX | **Holds** (re-ran the reviewer's oracle script, seeds 90000-90019: same picture; irrelevant-bit influence above relevant on MIX). Fix tried in v2 (net must compute target): no setting qualifies, see spec v2 |
| 2 | major | fair comparison | permute uses true labels | Holds; moot once models must compute the target (labels = predictions on >= 99% of the mass) |
| 3 | critical | construct / discrimination | H3 decided by gxi_signed; flips without it | Holds (pilot: gxi_signed is the minimum method on MAJ, XOR3, MIX). v2 judges the ceiling without gxi_signed |
| 4 | major | ceiling | H2 decided by gxi_signed; others at ceiling | Holds; same fix |
| 5 | major | construct | H1 tests neither XOR nor averaging | Accepted; H1 not run (study stopped) |
| 6 | major | premises | calibration chose grid edge without validity check | Holds; v2 rule adds the check |
| 7 | minor | power | safeguard does nothing in zero-variance cells | Accepted; framework proposal |
| 8 | minor | rules | analysis never returns "ceiling" | Accepted; framework proposal |
| 9 | minor | code | KeyError on failed jobs, no stopping rule, no multiplicity correction | Moot (no main run); noted |

Counts: 2 critical (both held), 4 major, 3 minor. Outcome: the v2 calibration found no valid non-ceiling setting, so under rules step 3 the study is not run as designed; no round 2 (nothing to review before a run that does not happen).
