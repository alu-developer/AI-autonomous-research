# Spec (frozen before data collection): Are there open questions that are checkable, important, and best done by AI?

Frozen 2026-12-02, before any source was sampled or any capability evidence was collected for this study. Changes after this commit go to `deviations.md` with a date and a reason. Author approval: chat 2026-12-02 ("yes, you can do that") for the plan written by the project's coordinator (two-front meta-study with a stop rule).

## Why
Searches on 2026-11-30 to 2026-12-02 (LOG.md) found about 20 candidate requests and none passed the gates G1-G5 of `research-question-criteria.md`. That could be bad luck or a real shortage. This study measures the shortage on a sample chosen by a rule, and joins it with evidence on what current models can do, so the project can stop searching blindly.

## Questions
- Q1 (capability): for each research task type below, how well do frontier models (released Dec 2025 or later where possible) perform relative to human experts, according to published evaluations?
- Q2 (supply): in published lists of open questions, what share is (a) checkable, (b) doable with public data and a small budget, (c) important, (d) publicly requested by a named person or organisation?
- Q3 (overlap): which questions pass all filters and need a task type where models are at least near expert level? Ranked, each with a reliability label.

## Part 1: capability map
Task types (fixed list): T1 computational reproduction from shipped code; T2 data extraction from papers; T3 literature search and synthesis; T4 new statistical analysis of public data; T5 software engineering; T6 ML research engineering (small experiments); T7 mathematics (research-level proofs); T8 forecasting; T9 error detection and peer review of papers; T10 spreadsheet and model auditing; T11 hypothesis generation and research ideation; T12 judgment and value questions.

Levels: **above** (beats the expert baseline), **near** (at least about 80% of expert performance, or inside the expert range), **partial** (about 50-80%), **below** (under about 50%), **unknown** (no qualifying evidence). Where a study reports a number, give it.

Evidence rule: models released December 2025 or later count as current. Models from mid-2025 may be used only when nothing newer exists, labelled "older". Nothing on models before 2025. Each level cites at least one source; benchmark results without a human-expert baseline can support only "partial" or "unknown" for the expert comparison. Where sources disagree, report the range.

## Part 2: sampling frame (fixed before looking at the items)
Take all items, or a seeded random sample of 15 if a source has more (Python `random.Random(20261202).sample`, items numbered in page order):
- S1 GiveWell, Alex Cohen, "Research I'd like to see" (EA Forum)
- S2 Open Philanthropy, 2024 list of social-science research questions
- S3 Anthropic Alignment Science, "Recommended directions" (2025)
- S4 Open Philanthropy / Coefficient Giving technical AI safety RFP research areas (2025)
- S5 Erdős problems database (open problems only)
- S6 The Unjournal pivotal questions
- S7 Founders Pledge 2026 open research questions
- S8 UK FCDO Areas of Research Interest (May 2026)
- S9 Future-work statements: the first 10 distinct 2026 papers returned by the fixed web search `"future work" 2026 arxiv preprint` that state a concrete next step; one item per paper
If a source cannot be reached, record it and do not replace it.

## Scoring (per item, one rater: Claude; rule and short reason recorded per item)
- TT: main task type it needs (T1-T12).
- CHK checkability: 3 machine-checkable (proof checker, recomputation, resolves against public data); 2 a resolution rule can be written in advance and the main computation is reproducible, with some interpretation; 1 evidence synthesis or judgment with partial checks only; 0 values or judgment only.
- DO doable here (gate G2): public data, no lab, field work, human subjects or private data, fits about 20 EUR per month and about two weeks of agent work. yes/no.
- IMP importance: 3 a named decision with large stakes (at least about 1M USD per year or policy for at least about 1M people); 2 an item in a named organisation's agenda with a plausible decision link; 1 academic interest only.
- REQ request: 2 a named organisation asks for this answer for a stated decision; 1 a named person or organisation lists it as wanted; 0 neither.
- HARM: pass/fail by gate G4 (dual-use, info hazards, autonomous AI self-improvement work).
- CAP: Part 1 level for TT.
- ANS (gate G5): checked only for items passing every other filter: 1-3 searches; answered / partly / open.

## Definition of a good candidate (fixed)
CHK >= 2 AND DO = yes AND IMP >= 2 AND REQ >= 1 AND HARM = pass AND CAP in {near, above} AND ANS != answered.

## Stop rule (fixed)
- Fewer than 5 good candidates: this direction ("find checkable, important open questions and answer them with AI") is dropped for this project; that is the finding, reported with the funnel.
- 5 or more: ranked target list (rank by IMP, then REQ, then CHK, then CAP), each with a reliability label from Part 1; recommend the top one for a slice-first run.

## Reliability label (what every result carries)
"Task type Tx; current models are <level> (source, number); our own checks: <verification level>." Where Part 1 says unknown, the label says unknown and does not guess.

## Known limits, stated before the data
- One rater (Claude) scores every item; no blinded second rater. The scores are judgments with stated reasons, tier C at best.
- Source choice is mine and leans towards EA, global-health and AI-safety agendas, where this project expects its readers; this is a sample of those agendas, not of all open questions.
- Pages are read through web search and fetch summaries, which can drop or misstate items.
- Budget: 0 EUR planned (web search only).

## Pre-mortem
Most likely failure: the frame is too narrow and every agenda item is broad by design (as the 2026-11-30 search suggests), so the study finds near zero and the zero mainly reflects the kind of source. Countermeasure: S5 and S9 are included as sources of narrow questions, and the funnel is reported per source.
