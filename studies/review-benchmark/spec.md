# Spec: can the framework's reviewer find errors in papers? (Skepthical benchmark, ML corpus)

Status: frozen before any review or judgement ran (see the freeze commit). **Scope: this tests only the review and audit steps of the framework (rules.md steps 6 and 9), used on finished papers. It says nothing about choosing questions, designing, running or reporting studies.**

## Question and decision
Does a reviewer using the framework's instructions find fewer or more of the errors injected into real papers than the same model with the benchmark's plain review prompt, and does it raise more false alarms? Decision: for any error type in the failure-mode list below, propose adding a check for it to `agents/design-reviewer.md` or `agents/results-auditor.md`.

## Material
- github.com/inigozubeldia/skepthical-benchmark, commit c82f204a4bbe580f80bb8b9f77cbb310385dbde6 (data CC-BY-4.0). ML corpus: 15 arXiv papers of 2026-07-15, each with a clean copy (v0) and three copies (v1-v3) with 4 errors each: 180 errors, 45 per type (citations, mathematics, numerics, general).
- Papers come from arXiv as LaTeX and are not stored in this repo; the source hashes are. `harness/build.py` applies the errors; every error must match its file exactly once and be visible in the text. All 15 papers (version v1, `source_hashes.txt`) passed on 2026-12-22, so none is excluded.
- Deviation from the paper's setup: reviewers read flattened LaTeX text with comments removed, not the PDF, and no figures. Same for both arms.

## Arms (same model, same tools, one fresh subagent per review; not told that errors were injected)
- **plain**: the benchmark's concise structured prompt, unchanged (`prompts/arm_plain.txt`). It names the four error types.
- **framework**: `prompts/arm_framework.txt`: the checklists of `agents/design-reviewer.md` and `agents/results-auditor.md` reworded from "study packet" to "paper", plus the rule that major problems are checked before they are reported. It does not name the four types as a to-do list; it has no citation check, because the framework has none.
- Both get `prompts/scaffold.txt` in front and use the same headings, so the scorer cannot tell the arms by format.

## Scoring
- Detection: per altered copy, one fresh judge (Sonnet) gets the 4 errors and both reports under random labels X/Y, with the benchmark's own matching rules (`_JUDGE_PROMPT_HEADER` in its verifier.py). One judge, not the paper's three-family panel, so rates are not comparable with the published ones.
- False alarms: every numbered item under "Major issues" in the reports on clean copies (taken out by script, `harness/runs.py`) is judged by one fresh Sonnet judge per paper, blind to arm, with the benchmark's rules (CONFIRMED_ISSUE / FP / AMBIGUOUS).

## Estimates (`harness/analysis.py`)
- **Primary**: detection rate framework minus plain, paired by error, all errors; 95% percentile interval, 10,000 resamples of whole papers, seed 20261222. `no_effect` = 0. Size reference fixed on 2026-12-20: 10 points.
- Secondary: the same per error type; false major flags per clean paper, difference.
- **Failure-mode list** (what the decision uses): error types where the interval lies wholly below 0, or where the framework finds under 50%.
- Forecast: overall difference -8 points [-20, +4]; citations -25, mathematics 0, numerics -5, general 0. Plain rate 75%.

## Stopping rule
1. Pilot: plain arm on v1-v3 of the first 3 papers of the corpus list (2607.13468, 2607.13475, 2607.13511). If plain finds more than 90% of the 36 errors, stop and report the ceiling. Otherwise the pilot reviews count as main data for the plain arm (same frozen prompt).
2. Main: every remaining review once. A review that crashes or gives no file is rerun, at most twice, and logged. No review is replaced because of its content.
3. Reports whose reviewer opened files outside its folder or the paper's original are excluded with their partner and listed.

## Discrimination check
`harness/simulate.py`, 300 simulated studies per true difference, plain rates from the published Claude Code run with the same prompt: interval covers the true value 90-94% of the time (slightly under 95%, 15 papers); mean width 15 points; it excludes 0 in 99.7% / 67% / 9% / 60% of studies at -20 / -10 / 0 / +10 points.

## Limits known now
- Reviewers, judges and author-AI are all Claude. One review per copy and arm.
- The plain prompt names exactly the error types that were injected; the framework prompt does not. That favours plain, and is the point: it shows what the framework's checklists leave out.
- The interval treats papers as the unit; per-type results rest on 45 errors.
- The papers are from July 2026 and the model states an October 2026 knowledge cutoff, so it may have seen the clean papers. That affects both arms.
