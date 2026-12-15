# Spec: retro test of a pre-set "smallest effect that matters" (SESOI) rule

Frozen 2026-12-15, before any SESOI was set. Author's approval: "Make this the standard" (2026-12-15, on the proposal in the project's study-design literature report). Cost: 0 EUR. Framework test of one of its own steps; desk-plus-retro study.

## Question and decision
Should the framework replace the step 3 go/no-go gate's pilot-effect simulation with a SESOI per primary hypothesis, a four-outcome verdict against the band, and width-based sample size? Decision: apply to `docs/rules.md` only if all three pass criteria below hold; otherwise report and do not apply.

## Hypotheses in scope (19)
Every primary hypothesis of a finished study that has a frozen interval on a numeric quantity, latest valid version: alignment-faking H1, H3 (2 models each, corrected numbers); sandbagging H1, H2 (2 prompts each, amendment 1 interval for H2); Q1 amendment 2 H1a, H1b, H1c, H2, H3; Q3 rerun H1, H2, H3b (99.17% intervals) and the original 30-seed H3a (97.5%); review-setups D1, D5. Excluded: Q2 (verdicts fixed by proof and a ceiling, no estimate to read), GiveWell/Unjournal reproductions (no hypothesis interval), the stock-market model (no preregistered hypotheses).

## Procedure
1. `packet.md` (written by the author-AI, who knows the results; risk of leakage stated as a limit): question, decision, quantity and units, design. Results, pilot effects and the studies' own bands/thresholds are removed.
2. Two fresh general-purpose subagents (Opus 5.5), each given only the packet text inline, told not to open files or search. Each returns reference and SESOI per hypothesis. Outputs stored verbatim in `agents/`.
3. Script `analyse.py` computes everything below from the stored outputs and `intervals.json` (frozen intervals copied from each study's results files).

## Pass criteria (from the proposal, fixed now)
- **Agreement:** the two SESOIs are within a factor of 2 of each other for at least 80% of hypotheses (at least 16 of 19).
- **Usefulness:** at least one hypothesis whose original verdict was inconclusive becomes decisive under the four-outcome rule, with the SESOI used = the geometric mean of the two agents' SESOIs; also reported with each agent's own SESOI.
- **Safety:** for each hypothesis, a true effect of 1.5 x SESOI is planted and the frozen interval's sampling spread reused (normal approximation, SE = interval half-width / z of the interval level; sensitivity with t, 3 df); the rule says "no meaningful effect" in at most 5% of 20,000 simulated runs, for every hypothesis.
- Ceiling guard (reported, not a pass criterion): for RS-D1 and RS-D5 (ceiling), state what the rule would say and whether a ceiling check must come first.

## Also reported (author's second question, effect scale)
Share of the 19 hypotheses that ended decisive under (a) the original frozen rules, (b) the PR 12 gate (from `studies/pre-run-gate-retest/` and `studies/gate-rerun/`: hypotheses that became decisive because of the gate), (c) the SESOI rule on the same data, (d) the SESOI rule with width-based sample size (projected: the factor of more data each inconclusive hypothesis would need for a half-width below SESOI). Differences in proportion with paired intervals (Newcombe/Tango-type, 95%).

## Forecasts (written before the agents run)
- Agreement passes: 0.45 (these are subjective; units like orders of magnitude invite factor-2 disagreement).
- At least one inconclusive becomes decisive: 0.8 (likely AF-H1 or SB-H2, if SESOIs are >= 0.1).
- Safety passes: 0.95 (equivalence reading controls this by construction when the interval has nominal coverage).
