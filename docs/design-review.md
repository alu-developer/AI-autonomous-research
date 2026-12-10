# Mandatory design review (before any main run)

Added 2026-12-03. Applies to every study: `airesearch` runs and side studies under `studies/`.

## Why
In the zero-cost loop (Q1-Q3, 2026-12-02) the author-AI froze specs without independent review. Two design flaws were found only after the results: Q1's family L rested on an unchecked premise (a near-linear net does not give a Gaussian logit difference, so H3 did not test Gaussian vs non-Gaussian), and Q2's benchmark had a ceiling (4 of 5 methods at AUROC 1.0, so it could not discriminate). The author's own forecasts were poorly calibrated (12 of 24 intervals covered). The earlier alignment-faking study had two independent skeptical reviews of its pre-registration (24 and 11 problems found) and did not show this kind of flaw. Executing a design is something the AI did reliably; judging whether a design can discriminate was not. A reviewer that cannot see the author's reasoning does not inherit the author's blind spots.

## The step
1. **Freeze v1 of the spec and code** (commit), after the discrimination check and the real-code sanity tests (`rules.md` steps 3-4); their outputs go into the packet. Nothing from the main run may exist.
2. **Build the review packet**: the frozen spec, the question and decision sentence (e.g. the relevant section of a loop plan), and the frozen code (harness, analysis, tests, pilot scripts). Nothing else: no chat, author notes, drafts, scratch outputs, results, deviation logs. Put the packet in a separate folder; the reviewer works only there.
3. **Run at least one fresh reviewer** with `agents/design-reviewer.md` as its prompt: a new session or subagent with no access to the author's context. Two independent reviewers are better (they catch different things; see `studies/zero-cost-loop/design-review-test/`). The reviewer may run small simulations and pilot checks, never the main experiment. A different model family as reviewer is better still when one is available at no cost.
4. **Log the review** in `design-review.md` next to the spec: date, reviewer (model, session, how it was made blind), files in the packet, the full review text or a link to it, and a table of problems with columns `id | severity | category | one-line summary | author response`. Report the counts by severity and by category. Counts are logged even when they are zero.
5. **Respond to every problem**: *fixed* (with the commit), *accepted as a stated limit* (added to the spec's limits), or *rejected* (with a reason a third party can check). A critical problem may not be rejected without a check that shows it does not hold (for example a pilot computation).
6. **Re-freeze and repeat.** If anything critical or major was fixed, a new fresh reviewer reviews the new version (it may see the previous review log, not the author's reasoning). Stop when a round finds no critical problem, or after 3 rounds; then the remaining problems become stated limits.
7. **Only then run the main experiment.** Results reports cite `design-review.md` and say what the review did not cover.

## What this does not do
- It is AI reviewing AI. Shared blind spots across instances of the same model are likely. The author does not review results, so reports say "not reviewed by a human expert" in their status line (`rules.md`).
- Its false-alarm rate on sound designs is not yet measured: all 6 reviews in the test said "redesign", and an aggressive reviewer prompt rejected 64% of sound plans in SoundnessBench (arXiv:2605.30329). The 3-round cap limits the cost; treat a "critical" without a computation behind it with care.
- A review of the spec cannot find bugs that only show in the data; that is what the results audit after the run is for (`results-audit.md`).
- Blinding is by instruction and by packet folder; a subagent with file tools could in principle read other files. Each reviewer lists the files it opened, and the author checks that list.
