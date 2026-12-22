# Spec v2: does a paper-review prompt built from the framework's checklists find errors in papers? (Skepthical benchmark, ML corpus)

Status: frozen before any review or judgement ran (see the freeze commits; v2 answers round 1 of `design-review.md`).
**Scope: this tests a paper-review prompt adapted from the framework's review and audit checklists (rules.md steps 6 and 9), on finished papers. It does not test the two role prompts in their real use (a frozen spec with code, or raw results), and says nothing about choosing questions, designing, running or reporting studies.**

## Question and decision
Compared with the benchmark's plain review prompt, same model, does the adapted framework prompt find fewer or more of the errors injected into real papers, and how do its flags on clean papers hold up? Decision: an error type on the failure-mode list becomes a *candidate* check for `agents/design-reviewer.md` or `agents/results-auditor.md`; it is added only after a test on a study packet with planted errors of that type.

## Material
- github.com/inigozubeldia/skepthical-benchmark, commit c82f204a4bbe580f80bb8b9f77cbb310385dbde6 (data CC-BY-4.0). ML corpus: 15 arXiv papers of 2026-07-15, each with a clean copy (v0) and three copies (v1-v3) with 4 errors each: 180 errors, 45 per type (citations, mathematics, numerics, general).
- Papers come from arXiv (version v1, `source_hashes.txt`) and are not stored here. `harness/build.py` applies the errors; every error must match its file exactly once and be visible in the text. All 15 papers passed on 2026-12-22. Checked on the 60 texts: no URL cut at a `%`, no `\iffalse` blocks, no unexpanded `\input name`, no citation key without an entry.
- Reviewers read flattened LaTeX text with comments removed, not the PDF, and no figures. Same for both arms.

## Arms (one fresh subagent per review, model claude-opus-5-6 at the session's default effort; not told that errors were injected)
- **plain**: the benchmark's concise structured prompt, unchanged (`prompts/arm_plain.txt`). It names the four error types.
- **framework**: `prompts/arm_framework.txt`. Differences from the two role prompts: both roles merged into one pass; "study packet" and "spec/code" items reworded to papers ("code vs spec" became "text versus text", the check of searches and clamps at bounds was dropped, "formulas" added to the opening); added Part 3, the framework's rule that critical problems are verified before they count; the benchmark's headings and four issue tags added so that scoring is blind. No citation check, because the framework has none.
- Both get `prompts/scaffold.txt`: same tools, same severity definitions (the benchmark's), same issue format.
- Known leftover context: a probe subagent (2026-12-22) saw no framework rules, CLAUDE.md or memory contents, but did see the author's one-line remark that a benchmark of "review and audit steps" runs, and the working-directory name. Same for both arms.
- **Isolation**: four waves of 30 reviews; a wave holds one copy per paper, both arms. The other copies, the error lists, the map and finished reviews are packed in an archive while reviewers run. Both arms of a copy run in the same wave.

## Scoring (judges: fresh Sonnet subagents, blind to arm)
- Detection: per altered copy, one judge gets the 4 errors and both reports as X/Y in random order, with the benchmark's matching rules (`prompts/judge_rules.txt`, copied from its verifier.py). One judge, not the paper's three-family panel, so rates are not comparable with the published ones.
- Judge checks: 20% of altered copies (9) are judged a second time by an independent judge (agreement reported; the first verdict counts). The clean-copy reports are scored against errors that were not in them (chance-match rate).
- Clean copies: every major and minor issue is judged CONFIRMED_ISSUE / FP / AMBIGUOUS by one judge per paper with the benchmark's rules.

## Estimates (`harness/analysis.py`)
- **Primary**: detection rate framework minus plain, paired by error, all errors; 95% percentile interval, 10,000 resamples of whole papers, seed 20261222. `no_effect` = 0.
- Beside it, always in the same sentence: the same without citations (135 errors), because the known missing citation check alone can move the primary.
- Secondary: per error type.
- Reading, printed by the script: interval below 0 / above 0; inside -10 to +10 points; or not settled.
- **Failure-mode list**: types whose paired interval lies wholly below 0. Uncorrected for four tests: with no true difference, about 15% of simulated studies list at least one type. **Not listed does not mean no loss**: a true loss of 10 / 20 / 30 points in a type is listed in about 23-29% / 61-68% / 91-96% of simulated studies. Types both arms find under 50% are named separately as hard for both.
- Descriptive only (15 papers, little power): false flags per clean paper, flag verdicts by severity and for citation flags; the judge sees only the paper, so citation flags it cannot settle are AMBIGUOUS. AMBIGUOUS is reported as its own count.
- Forecast: overall -8 points [-20, +4]; citations -25, mathematics 0, numerics -5, general 0. Plain rate 75% (above the 67% published for Claude Code with this prompt, because the model is newer).

## Stopping and exclusion
1. Wave 0 runs both arms on one copy of each of the 15 papers (11 altered, 44 errors; 4 clean). It is judged before wave 1. If plain finds more than 90% of its errors, stop and report the ceiling. Otherwise its reviews and verdicts count as main data. A single type at a ceiling does not stop the run; it is reported with its counts.
2. Every other review runs once. No review is replaced because of its content.
3. `runs.py check` tests the format. A crash or missing file: rerun, at most twice. A wrong format: a new subagent reformats the text without changing content. A reviewer that opened files outside its folder (`opened.txt`, `fetch.log`) is rerun once. Still failing: that copy is dropped for both arms and named.
4. Everything is logged in `run-log.md`, with tokens per review where the tool reports them.

## Discrimination check
`harness/simulate.py` (200 simulated studies per world, `simulation.json`; noise between papers, between papers in the arm difference, and per review): the overall interval covers the true value 91-94% of the time (nominal 95%, so slightly too narrow); mean width 16-18 points; it excludes 0 in 97% / 61% / 8% / 50% of studies at -20 / -10 / 0 / +10 points, and in 41% under the forecast.

## Limits known now
- The arms differ in many ways (length, named error types, verification step, advice on uncertainty). A gap cannot be pinned on one of them.
- The plain prompt names exactly the injected error types. That favours plain.
- Reviewers, judges and author-AI are all Claude. One review per copy and arm. Judge errors common to both arms shrink a real gap.
- Files opened are self-reported; subagent tool logs are not available here.
- The papers are from July 2026 and the model states an October 2026 knowledge cutoff, so it may have seen the clean papers. That affects both arms.
