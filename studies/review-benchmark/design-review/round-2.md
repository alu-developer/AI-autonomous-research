# Review round 2: spec v2, paper-review benchmark

No problem is critical. The round 1 fixes are mostly real (status table below), but some are incomplete, and there are new problems.

## Problems

1. **After wave 0 is judged, error lists, a clean paper copy and finished reviews lie in the run folder that wave 1 reviewers work in**
   - **Major**. Category: confounds; code vs spec.
   - Evidence: the spec says "the other copies, the error lists, the map and finished reviews are packed in an archive while reviewers run". The `runs.py` docstring packs only `private_dir` ("map, finished reviews in done/, excluded.json"). `judges()` writes to `run/j/`, and nothing removes or checks that folder. I ran wave 0, `judges`, then wave 1 on dummy papers. `run/j/*/` still held `errors.json`, `review_X.md`, `review_Y.md`, and `paper.tex` with the clean copy, next to `run/r/`. The control judge's `errors.json` can be the list for an altered copy that is reviewed in a *later* wave. `reviews()` refuses to start only if `run/r` is not empty.
   - The spec requires judging wave 0 before wave 1, so this will happen unless someone remembers to pack `run/j` by hand. How likely a reviewer is to look there, I cannot say.
   - Fix: put `j/` in a separate judge folder, or make `reviews()` also refuse while `run/j` is not empty. Name `j/` in the packing step and add a test.

2. **The check for opened files misses most ways of reporting an outside file, and never reads `fetch.log`**
   - **Major** (the only safeguard for isolation). Category: code vs spec.
   - Evidence: the spec says a reviewer that "opened files outside its folder (`opened.txt`, `fetch.log`) is rerun once". No code reads `fetch.log`. `outside()` returned an empty list for each of these: `../bbb/paper.tex`, `~/x/injections.json`, `1. /home/user/run/r/bbb/paper.tex`, `paper.tex (and /home/user/run/j/x/errors.json)`, `<own folder>/../bbb/review.md`, and anything under `/tmp/`. Only a bare absolute path was caught.
   - Fix: resolve each path against the reviewer's folder. Flag every line that does not resolve inside it or cannot be parsed. Drop the general `/tmp/` exemption. Print `REFUSED` lines from `fetch.log`. Test these cases.

3. **Subagents inherit messages from the coordinator session, more than the spec states, and this can change between waves**
   - **Major** (sure about the leak; unsure about its effect). Category: premises, confounds.
   - Evidence: the spec relies on one probe that saw a "one-line remark" and a folder name. I am also a fresh subagent. Without opening anything, my context holds a copied block of several sentences from the coordinator session. It says that the benchmark "could detect large failmodes of the framework" and mentions "only testing review and audit steps". My working directory is the study's own folder in the repository (`.../studies/review-benchmark`), so spec, prompts and harness may be one `ls` away (I did not look). My context also lists memory and web tools.
   - This tells reviewers that a benchmark tests "the framework". That is not neutral: the framework-arm prompt looks like the thing being tested, and the plain one does not.
   - After wave 0 is judged, any message in the coordinator session about its results could be copied to reviewers of waves 1-3. "Same for both arms" does not cover that.
   - Fix: start all reviewers from a clean session outside the repository. If that is impossible, probe before *each* wave, log the text, and discuss no interim results in that session until wave 3 ends. Correct the "one-line remark" sentence.

4. **The framework arm is given the four error types and a citation tool, although the spec treats it as lacking them**
   - **Major**. Category: construct validity, fair comparison.
   - Evidence: the spec says "The plain prompt names exactly the injected error types. That favours plain" and "No citation check, because the framework has none". But `arm_framework.txt` requires a tag "[citation], [numerical], [mathematical] or [general]" on every issue. The shared scaffold tells this arm how "to check a citation" with the fetch script. Neither is in the role prompts. The framework arm therefore gets a hint at exactly its missing check.
   - Consequence: a small citation gap would not show that the framework's checklist covers citations, and the gap would look smaller than it really is.
   - Fix: state this under Limits, with its direction (it helps the framework arm). Better: ask for untagged issues in both arms and let the flag judge assign the type. The tag is only used for one descriptive table.

5. **A listed type does not say which check is missing, so the decision step does not follow**
   - **Major**. Category: construct validity, decision.
   - Evidence: the decision makes "an error type on the failure-mode list" a "candidate check". The types are only citations, mathematics, numerics and general. The framework prompt already has "Recompute every headline number", "Text versus text" and "Conclusion logic". If numerics or general is listed, the check already exists, and the cause could be the long task list, Part 3, or no instruction to give each type "a deliberate pass". The one type with a clearly missing check is citations, where the result is largely expected in advance (listed in 79% of the author's forecast simulations). Citation claims also matter little in the design reviewer's real packet of spec and code.
   - Fix: add a step fixed in advance. For each listed type, group the errors that plain found and framework missed by benchmark `type` or `mutation_kind`, and name candidates from those groups. Say what follows if the overall result is lower but no type is listed, or if framework is higher.

6. **Part 3 suppresses more than the rule it is said to copy, and other prompt changes are not disclosed**
   - **Major**. Category: construct validity.
   - Evidence: the spec describes Part 3 as "the framework's rule that critical problems are verified before they count". Part 3 actually applies to "every problem you would call **major**", is done by the reviewer itself, and says to "downgrade it, or drop it". It can lower detections, and the reader would blame the checklists.
   - The review log says "every change to the prompts listed". That is not so. Also missing from the adapted prompt, and not listed in the spec:
     - "Would plausible outcomes of every method/condition land in the same place?"
     - "If the hypothesis would be confirmed or rejected for a reason unrelated to the claimed mechanism, say so"
     - "Are equivalence bounds achievable?"
     - "step counts"
     - "ground truth precise enough for the comparison it supports"
     - "If you find nothing, say what you checked"
   - Fix: list all changes, or attach a diff. Describe Part 3 as it is written and quote the framework rule. Ask reviewers to list the problems they dropped in a separate file, so that losses from Part 3 can be counted.

7. **The stopping rule can end the study exactly when it has the most power to show a framework loss**
   - **Major** if plain is strong, otherwise harmless. Category: ceiling, thresholds.
   - Evidence: "If plain finds more than 90% of its errors, stop and report the ceiling." Only plain is checked, but a high plain rate leaves full room for the framework to be *worse*, which is the failure mode sought. In my simulation with a mean plain rate of 89%, the rule stops 30% of studies. In the same setting the full study detects a true -20 in 99%. With a true loss of 20 points, both arms were above 90% in 0% of studies.
   - Stopping only on a high plain rate also favours continuing when plain was unlucky in wave 0, and those data are kept in the main result.
   - Fix: stop only if *both* arms exceed 90%. State what is reported after a stop.

8. **The power figures assume a perfect judge**
   - **Major**. Category: power.
   - Evidence: `simulate.py` has no judge error, though the spec admits that judge errors shrink the gap. I added a judge with 90% sensitivity and 5% false matches to the packet's noise model:

     | World | Overall excludes 0, perfect judge | With judge error | Types listed, perfect judge | With judge error |
     |---|---|---|---|---|
     | all -10 | 59% | 41% | 23-27% | 14-17% |
     | all -20 | 97% (packet) | 90% | 61-68% (packet) | 39-47% |
     | forecast | 41% | 27% | citations 81% | citations 64% |

   - Coverage of the true difference falls to 87% at -10 and 80% at -20. "A true loss of 20 points in a type is listed in about 61-68%" is therefore a best case.
   - The chance-match rate and judge agreement are reported, but no rule uses them. The benchmark's text about low confidence "so a secondary pass can resolve ambiguity" remains, no second pass exists, and `analysis.py` never uses `confidence`.
   - Fix: put these figures, or your own, beside the current ones. Fix now what happens if agreement is low or chance matches differ by arm (for example, "overall result marked unreliable below 85% agreement"). Report the primary again counting low-confidence detections as misses.

9. **The "no large difference" reading is rarely reachable, and the spec does not say so**
   - **Minor**. Category: power, thresholds.
   - Evidence: the mean interval width is 16-18 points, so a reading inside +/-10 needs an estimate within about 1-2 points of 0. With truly equal arms it occurs in 30% of studies at the published baselines and 39% at a 75% baseline.
   - Fix: add this to the spec, so that "not settled" is the announced likely result for equal arms.

10. **Four missed errors can put a type on the list**
    - **Minor**. Category: thresholds.
    - Evidence: if framework misses four numerics errors that plain finds, one each in four papers, and there are no other differences, the frozen code gives -8.9 points [-17.8, -2.2] and lists numerics. Three give an upper bound of 0 and no listing. One judge verdict can decide it. The aim is to find *large* failures, but the rule has no minimum size.
    - Fix: always print the discordant counts (plain only / framework only). Have both reports for every discordant error of a listed type judged a second time before listing.

11. **The interval is known to be too narrow, and a simple alternative is better**
    - **Minor**. Category: thresholds.
    - Evidence: the percentile bootstrap over 15 papers covered the truth in 90-92% of my simulated studies at the published and 75% baselines, close to the spec's 91-94%. A t-interval over the 15 paper differences covered 94-95%. At equal arms, false exclusions of 0 fell from 8-9% to 4%. The cost is power: 59% to 49% at -10.
    - Fix: use the t-interval, or print it beside the primary.

12. **Judge and reviewer settings are still not fully fixed**
    - **Minor**. Category: rules left open.
    - Evidence: judges are "fresh Sonnet subagents" with no version. Reviewers use "the session's default effort", with no value given. The log marks round 1 problem 14 as "fixed: named".
    - Fix: write the exact judge model id and the effort level, and log both per wave.

13. **Rules for failed judges, reruns and reformatting are incomplete**
    - **Minor**. Category: rules left open.
    - Evidence: rule 3 covers reviews only. Bad judge JSON, a missing flag id or a reordered error makes `collect` stop, with no rule for a rerun. A rerun reviewer gets the same folder id, and no instruction or code says to empty it, so it may find the first review. Nothing checks that a reformatting subagent left the content unchanged.
    - Fix: add a rule for judge reruns, clear the folder before a review rerun, and compare the words before and after reformatting.

14. **Report volume is not reported beside detection**
    - **Minor**. Category: confounds.
    - Evidence: detection counts any matching flag at any severity, so an arm that lists more issues can find more errors without judging better. The analysis counts major and minor flags on the 15 clean copies only.
    - Fix: report issues per review and words per review for all 60 copies per arm. `runs.issues` already gives the counts.

15. **Small points**
    - **Minor**. Category: premises, code.
    - A tag in bold (`### 1. **[citation]** ...`) is silently counted as "untagged" and leaves the citation row. Fix: raise an error.
    - The spec says all papers are "of 2026-07-15". Fourteen ids run from 2607.13468 to 2607.14375, but one is 2607.20554, far from the rest. I cannot tell its date from the packet. Check it.
    - Judges see both reports side by side, and the framework arm's vocabulary may show which is which. This is not listed under Limits.

### Were the round 1 problems fixed?

| Round 1 problem | Status |
|---|---|
| 1 list rule, 5 false alarms descriptive, 6 per-type power, 9 exclusions, 10 parser, 15 readings, 17 test | fixed; confirmed by code or tests (new points in 9, 10, 15 above) |
| 2 construct | claim narrowed; list of prompt changes incomplete (6 above) |
| 3 cause of a gap | result without citations added; no third arm, stated as a limit (see 4, 5) |
| 4 fair false alarms | fixed (shared definitions, major and minor judged, citation flags apart) |
| 7 inherited context | only partly true (3 above) |
| 8 pilot | can be scored now; the stopping rule is still poor (7 above) |
| 11 judge errors | measured on a sample, but no rule uses the result (8 above) |
| 12 simulation | noise added, no judge error (8 above); published baselines have no source file in the packet |
| 13 clean copies | wave design is good; leaks through `run/j` and a weak check (1, 2 above) |
| 14 models | reviewer model fixed; judge version and effort not (12 above) |
| 16 text conversion | cut URLs fixed and tested; the claim about the 60 texts cannot be checked from the packet |

**Premises I could not check** (no corpus or benchmark files in the packet): the 60 texts build and are clean, the published rates, unchanged copying of the plain prompt and judge rules, and the framework rule behind Part 3. I did not test the fetch script over the network.

## Checks you ran

Scripts are in `/home/user/rb/review2_scratch`, on a copy of the packet in `pk/`. No benchmark review or judgement was run.

- `python3 -m pytest -q tests`: 17 passed.
- `python3 simulate.py`: identical to `simulation.json`. The power and coverage numbers in the spec match that file.
- `s.py`: packet noise model, 600 simulated studies per row, 1000 resamples. Percentages are uncertain by up to about 4 points.

  | World | Width | Coverage bootstrap / t | Excludes 0 bootstrap / t | Inside +/-10 | Any type listed | Plain above 90% in wave 0 |
  |---|---|---|---|---|---|---|
  | published rates, equal | .162 | .91 / .95 | .08 / .04 | .30 | .12 | 0 |
  | published, forecast | .162 | .92 / .95 | .41 / .32 | .12 | .83 | 0 |
  | published, -10 | .168 | .91 / .94 | .59 / .49 | .06 | .64 | 0 |
  | -10 with judge .90/.05 | .178 | .87 / .90 | .41 / .32 | .09 | .47 | 0 |
  | -20 with judge .90/.05 | .182 | .80 / .85 | .90 / .85 | 0 | .88 | 0 |
  | forecast with judge .90/.05 | .174 | .89 / .92 | .27 / .20 | .12 | .69 | 0 |
  | plain about 75%, equal | .153 | .91 / .94 | .09 / .04 | .39 | .13 | 0 |
  | plain about 89%, equal | .131 | .89 / .94 | .10 / .06 | .57 | .14 | .30 |
  | plain about 89%, -20 | .166 | .92 / .94 | .99 / .98 | 0 | .99 | .30 |

  The judge error rates (.90/.05) and the higher baselines are my assumptions.
- `c.py`: block list (15 of 15 ids blocked), `outside()` cases, tag parsing, fewest losses needed for a listing.
- `leak.py`: files left in `run/j` when wave 1 is created.
- `pdftotext` and `sympy` are installed here.

## Files opened

- `/home/user/rb/reviewer_task.md`
- In `/home/user/rb/packet2`: `spec.md`, `simulation.json`, `design-review.md`, `design-review/round-1.md`, `source_hashes.txt`
- `framework_prompts/`: `design-reviewer.md`, `results-auditor.md`
- `prompts/`: `scaffold.txt`, `arm_plain.txt`, `arm_framework.txt`, `judge.txt`, `judge_rules.txt`, `flag_judge.txt`, `flag_rules.txt`
- `harness/`: `analysis.py`, `arxiv_fetch.py`, `build.py`, `runs.py`, `simulate.py`
- `tests/test_review_benchmark.py`

## Verdict

**Run after fixes**: the comparison can detect large overall losses, but before wave 0 the isolation holes (1-3) and the plain-only stopping rule (7) must be closed, and the spec must state what the framework arm really received (4, 6), what a listed type means (5) and the power with an imperfect judge (8).
