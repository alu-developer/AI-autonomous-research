# Results audit log (process: `docs/results-audit.md`)

## Audit 1 (2026-12-14, spec v3, main data commit fdd5163)
- Auditor: fresh general-purpose subagent (Opus 5.5), prompt `agents/results-auditor.md` unchanged. Packet: frozen spec v3, code, tests, design-review log and rounds, config, data, discrimination results, raw pilot and main data, ledger, frozen `results/main_results.json`. Not included: any write-up, chat or notes. It opened only packet files and its scratch folder.
- Full audit: `results-audit/audit.md`; its scripts: `results-audit/*.py`.
- Verdict: **results stand after corrections**. Counts: 1 critical, 2 major, 4 minor (7).

**Verification of the critical claim (item 1).** Holds. Re-running the frozen delta-AUROC bootstrap for zero_accuracy_explicit with other seeds gave lower/upper bounds of [-0.0499, 0.0427], [-0.0497, 0.0518] (upper bound outside), [-0.0557, 0.0467]; with 20,000 resamples [-0.0520, 0.0464]. Amendment 1 (`amendment1_h2_mc.py`, 20,000 resamples, seed 20261214, `results/amendment1_h2_mc.json`): delta -0.0018, interval [-0.0517, 0.0463], verdict **inconclusive**; off_by_one stays inconclusive ([-0.0712, 0.0375]).

| id | severity | category | summary | response |
|---|---|---|---|---|
| 1 | critical | verdict logic | zero_accuracy_explicit H2 "not_cue_dependent" depends on the bootstrap seed | **Fixed by amendment 1.** The frozen output (not_cue_dependent, [-0.04996, 0.04457]) stays on record; the report gives the Monte Carlo-stable verdict **inconclusive (borderline)**, [-0.0517, 0.0463], next to it and leads with that. |
| 2 | major | data | Cue-family test FPR 10.5% at k = 10 | **Accepted as stated limit.** Report prints test FPR next to every recall; cue recall and delta_recall labelled "at about 10% test FPR"; no cue-advantage reading. Verdicts use neutral recall (test FPR 4.6%) and k = 1 AUROC (no threshold), so they are unaffected. |
| 3 | minor | code-vs-spec | No-signal floor uses 98.75% bound, spec text says 97.5% | **Accepted, deviation logged.** The 98.75% bound is lower, i.e. stricter; no verdict changes (bounds 0.69-0.70 and 0.49-0.51 vs floor 0.55). Spec text was not updated when intervals moved to 98.75% in v3. |
| 4 | minor | code-vs-spec | Cue validator also accepts "test"/"recording" | **Accepted, noted.** 1 of 2,000 entered cue paraphrases. |
| 5 | minor | data | 18 NA answers, 19 double markers | **Accepted, noted** in the report's data notes. |
| 6 | major | alternative explanation | zero_accuracy_explicit's system prompt has eval framing; style/length shift; verbatim stems | **Accepted, stated next to each zero_accuracy_explicit result** in the report, with the answer-controlled numbers (same-answer-pair AUROC 0.68 neutral, 0.66 cue). |
| 7 | minor | recompute | off_by_one H1 upper bound varies with seed (0.41-0.49) | **Accepted.** Verdict not_supported in 16/16 seeds; report calls the upper bound noisy. |
