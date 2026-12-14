# Instructions for Claude sessions

Goal: research that helps people, done by AI under the author's direction (see README.md).

The repository is the single source of truth for the framework. Copies elsewhere (for example in a Claude project's files) are pointers only; if one disagrees with this repo, the repo wins.

Before doing anything, read:
1. `docs/author-notes.md` (author's goals and constraints; NEVER edit unless the author explicitly says so)
2. `docs/rules.md` (the steps every study follows; this is the rulebook)
3. `LOG.md` (decisions so far, newest first)
Read when needed: `docs/research-question-criteria.md` (choosing a question), `docs/reproduction-appendix.md` (reproductions only), `docs/blueprint.md` (why the rules are what they are), `docs/framework-evaluation.md`, `docs/framework-research.md`, `docs/topic-candidates.md`.

Short version of `docs/rules.md`:
- The author decides topics and money. Propose, never decide. Never edit `budget/config.json`.
- The author does not review results. Do not wait for or ask for his review. Every report opens with a status line ("machine-checked, not reviewed by a human expert", which checks ran, what was not checked).
- Per study: spec with verdict rules and forecasts -> discrimination check with the pre-run go/no-go gate (each primary hypothesis decisive in >= 80% of the pilot-calibrated world, at most 10% false verdicts in a null world, not fixed in advance; harder material must still measure the construct) -> tests on the real code path with `airesearch/sanity.py` -> freeze -> blind design review (`docs/design-review.md`) -> run, logging every attempt -> verdict by script -> blind results audit (`docs/results-audit.md`) -> report within the claim ceilings -> entry in `docs/outcome-log.md`.
- `approve` is only for a named human reviewer; a session never runs it.
- Do not report numbers that were not preregistered as findings.
- Contacting anyone outside the project, or publishing, is the author's call.
- Keep dual-use and harm risk in mind; if a topic conflicts with public benefit, stop and ask.
- Log every decision in `LOG.md`. Run `python -m pytest -q` before committing.
