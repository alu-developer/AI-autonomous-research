# Amendment 1 (2026-12-22, written after the frozen results were seen): clean-copy check for every error

**Why.** The blind results audit (problem 1) found that some detections credit a concern the same arm also raised about the unaltered paper, so they do not show the injected change was found. The auditor looked only at errors where the arms differed. Removing just those would be one-sided. The frozen control covers one of the three altered copies per paper.

**Rule, fixed before the extra judges ran.** Score every arm's clean-copy review against all 180 errors, with the frozen judge prompt and rules: the frozen control (60 errors) plus one new judge for each of the other 30 altered copies. A detection is *also earned on the clean copy* if the judge marks that error as detected in the same arm's clean-copy report. Report the estimates of `analysis.py` again with every such detection counted as not found, separately per arm (`harness/clean_check.py`). Judges that fail the format check are handled as in spec rule 3.

**Status.** Post hoc sensitivity analysis. The frozen numbers stay the preregistered result and are reported first. This check can be too strict: a reviewer can find an injected error and also have had a loosely related concern about the original sentence.
