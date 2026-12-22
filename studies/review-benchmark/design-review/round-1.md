## Problems

1. **The failure-mode rule lists "citations" about 9 times in 10 even if the framework is exactly as good as the plain prompt**
   - **Critical** for the decision. Category: ceiling/floor, thresholds.
   - Evidence: the spec lists a type when "the interval lies wholly below 0, **or where the framework finds under 50%**" (`analysis.py` line 75). The packet's own baseline for the *plain* prompt on citations is 0.40 (`simulate.py`, `BASE`), already under 50%. I ran the packet's analysis on its own noise model with zero true difference in every type. Citations was listed in **91%** of studies, and at least one type was listed in 91%. In only 4% of studies was the citation interval below 0. Under the forecast (citations -25) it is listed 100% of the time. The key output therefore barely depends on the comparison.
   - The remedy does not follow either. The plain prompt already has an explicit citation check and is assumed to find only 40%. "Framework < 50%" may mean the errors are hard, not that a check is missing.
   - Fix: base the list on the paired difference only. Report absolute rates below 50% separately as "hard for both" when plain is also low. Propose a check only where plain, which has that check, is clearly better.

2. **The study does not test the framework's reviewer, but a new prompt written for this study**
   - **Critical** for the title and question as worded; **major** if reworded. Category: construct validity.
   - Evidence: the title asks "can the framework's reviewer find errors in papers?". The framework has two separate roles. The design reviewer gets a frozen spec and code *before data*. The auditor gets spec, code and *raw results*. `arm_framework.txt` differs from them in these ways:
     - It merges both roles into one pass on a paper with no code, raw data or preregistration.
     - It rewrites items. "Code vs spec" became "Text versus text", and the "searches, clamps or brackets" check was dropped.
     - It redefines severity.
     - It adds the four issue tags, and "formulas" to the opening sentence. Neither original has these.
     - It adds a whole "Part 3, verify before you report", whose rule to downgrade or drop unverified major problems is in neither original prompt (the spec does mention this addition).
   - A good or bad result could come from the merge, the added Part 3 or the missing inputs. A miss on papers does not show a miss in the role's real use, yet the decision edits `design-reviewer.md` and `results-auditor.md`.
   - Fix: rename the claim to "a paper-review prompt adapted from the framework's checklists". List every addition and removal in the spec. Treat a listed type as a candidate, to be tested on a study packet with planted errors before the role prompts change.

3. **The main result is largely settled by the prompts, and the cause cannot be isolated**
   - **Major**. Category: discrimination, confounds.
   - Evidence: plain names the four injected types; framework has "no citation check, because the framework has none". The author forecasts -25 on citations, which alone gives -6 of the forecast -8 overall. An overall interval below 0 could be entirely this known omission, but would read as "the framework finds fewer errors". The arms also differ in length, number of tasks, verification step, severity definitions and advice on uncertainty. Plain says to report unconfirmed suspicions; framework says to drop or downgrade.
   - Fix: preregister "overall without citations" (135 errors) beside the primary. Add a third arm, framework plus one citation check, which directly tests the change the decision would make. If that costs too much, state that the study cannot say which difference between the prompts caused a gap.

4. **False alarms are not compared fairly, and the count can be lowered simply by relabelling**
   - **Major**. Category: fair comparison, construct validity.
   - Evidence:
     - Detections count anywhere in the report, but false alarms count only under "Major issues".
     - The two "major" definitions differ. Plain: "changes how the results or conclusions should be read". Framework: "a conclusion or headline number is wrong, or a claim cannot be answered as designed".
     - Framework is also told to downgrade anything that does not hold. A wrong flag moved to Minor costs nothing and can still earn a detection.
     - The flag judge may open only its folder and must judge "only on the paper", so it cannot check a flag that a cited work does not support a claim. The citation pass is specific to plain.
     - Rule R3 ("If you cannot find such a passage, you cannot vote FP") pushes such flags towards CONFIRMED or AMBIGUOUS, so few FPs are likely. AMBIGUOUS is counted but no rule uses it.
   - Fix: give both arms the same severity definitions. Judge all Major and Minor items, or a fixed random sample of them. Report FP / all flags as well as FP per paper. Report citation flags separately or give the judge the cited texts. Fix now how AMBIGUOUS is reported.

5. **The false-alarm comparison has little power**
   - **Major**. Category: power.
   - Evidence: 15 clean papers, one report per arm. I simulated Poisson-like FP counts with the framework producing *twice* as many. The chance that the interval lies above 0 is 9% at 0.1 FP per plain report, 26% at 0.3 and 66% at 1.0. The spec's simulation does not cover this outcome, and no size reference is given for it.
   - Fix: run 2-3 reviews per arm on each clean paper, or mark the outcome as descriptive and state that an interval containing 0 is not evidence of equal false alarms.

6. **Per-type results, which drive the decision, were never simulated and are weak**
   - **Major**. Category: power, multiple comparisons.
   - Evidence: `simulate.py` tests only the overall estimate. With its own noise model, the mean per-type width is 0.19-0.34. The chance of a per-type interval below 0 is:

     | True loss | citations | mathematics | numerics | general |
     |---|---|---|---|---|
     | -10 | 28% | 23% | 26% | 21% |
     | -20 | 69% | 59% | 70% | 56% |
     | -30 | 93% | 87% | 93% | 89% |

   - So this finds only losses of about 30 points reliably. A type that is not listed will be read as fine. With all plain rates at 75% and no true difference, at least one type is still listed in 14% of studies, because there are four tests with no correction.
   - Fix: add this table to the spec. State "not listed does not mean no loss below about 30 points". Correct for four tests, or call the list exploratory. More reviews per copy would help more than more bootstrap resamples.

7. **The plain arm may have the framework in its context**
   - **Major** if it happens; I cannot verify it from the packet. Category: confounds.
   - Evidence: `scaffold.txt` tells reviewers to "ignore any project notes, memory, skills or CLAUDE.md you may have inherited". The author therefore expects subagents to inherit them. If those notes hold the framework's rules, the plain arm is not plain, and both arms may learn of this study. An instruction to ignore text does not remove it.
   - Fix: start reviewers in a clean environment outside the repository, with no CLAUDE.md, memory or skills. Check this with one probe run that lists what is in its context.

8. **The pilot cannot be scored with the frozen code, and its scoring is undefined**
   - **Major**. Category: rules left open, code vs spec.
   - Evidence: the stopping rule needs plain detections on 36 errors before any framework review exists, but the judge prompt and `runs.py judges` need both reports. Judging with only plain in the map gives `KeyError('framework')`. With the full map it gives `FileNotFoundError`. The spec does not say whether pilot copies are judged again with both reports, or which verdict counts. A one-report judge and a two-report judge are different measurements.
   - The >90% rule also covers only the pooled rate. It fires with probability <0.1% at a 66.5% true rate and 1% at 75% (binomial), and never reacts to numerics, where the assumed plain rate is already 91%.
   - Fix: write a one-report pilot judge. State that pilot verdicts are used only for stopping, and that all copies are judged fresh with both reports. Say what happens if one type is at its ceiling.

9. **Excluded or failed reviews break the analysis or bias it silently**
   - **Major**. Category: code vs spec, exclusions.
   - Evidence: the spec excludes a review "with their partner". No code does this, and a missing report crashes `judges`. If v0 reviews are dropped by hand, `false_flags` still takes its papers from the detection data and counts the missing ones as **zero** false alarms. In my test, 12 papers had 1 FP each and 3 were excluded; it returned 0.8 per paper instead of 1.0. The spec also does not say what happens after two failed reruns.
   - Fix: add an exclusion list to the pipeline, pass the scored clean papers to `false_flags`, and define the outcome after the last failed rerun.

10. **The parser for major issues miscounts, and format failures trigger reruns the spec does not mention**
    - **Major**. Category: code.
    - Evidence, from calls to `major_issues` / `check_review`:
      - Issue 1 with unindented steps 1, 2, 3, followed by issues 2 and 3, becomes three items: issue 1, "sd 4", and "t 5" with the real issues 2 and 3 swallowed.
      - A wrapped line starting "2.5 in Table 1" is cut into a new item, "5 in Table 1...".
      - An unnumbered bullet "No ablation is reported for the main claim" returns **zero** issues without an error.
      - `### Issue 1.`, `**M1.**`, `## Major issues (3)` and `## Major Issues:` are all rejected.
    - The framework prompt asks for recomputation, so numbered steps and leading decimals may be more common in that arm. `check_review` says a heading error "counts as a failed run", while the spec allows reruns only for "crashes or gives no file".
    - Fix: require a unique marker such as `### M1`, do not split on `\d+\.\d`, and accept the empty phrase only if it is the whole section. Compare item counts with a hand count on the pilot. Put the format rerun rule in the spec, and prefer reformatting to a new review.

11. **One judge, no measure of its errors, and no negative control**
    - **Major**. Category: construct validity.
    - Evidence: each copy gets one Sonnet judge, who sees both reports and the answer key. Rule (A) credits any challenge to the altered claim. Judge errors common to both arms shrink a real gap: at 90% sensitivity and 5% false matches, -10 looks like -8.5; at 80% and 10%, -7. The rules say to use low confidence "so a secondary pass can resolve ambiguity", but no second pass exists. Blinding covers headings only, since the framework's vocabulary ("silent no-op", "discrimination") can reveal the arm.
    - Fix: score the clean-copy reports against the same error lists to get the chance-match rate. Judge at least 20% of copies twice and report agreement. Send low-confidence verdicts to a second judge. Judge each report separately, or report results by X/Y position.

12. **The simulation supports less than the spec says**
    - **Major**. Category: premises, power.
    - Evidence:
      - I reproduced `simulation.json` exactly. It gives every type the *same* loss, which is not the forecast. Under the forecast (citations -25, numerics -5, others 0), the overall interval excludes 0 in only **48%** of studies.
      - It has no variation between papers in the arm difference. Adding an SD of 10 points raises the mean width from 14 to 17 and lowers power at -10 from 68% to 58%. It also has no variation from one review to the next, although all 4 errors in a copy share one review.
      - The comment "half of the noise is shared between arms" is wrong. Each arm draws separately, so both share it in 25% of cases (computed 0.249). This error is conservative.
      - The baselines average 66.5%, but the forecast says "Plain rate 75%", with no explanation. The packet has no source for the published rates.
      - The interval has about 90% coverage at zero difference, so its false-positive rate is about 9%, not 5%.
    - Fix: simulate the forecast and between-paper variation, correct the comment, and explain 75% against 66.5%. Consider a t-interval over paper differences, checked by the same simulation.

13. **Reviewers could reach the clean copies, and compliance is self-reported**
    - **Major** (unlikely, but it would void a review). Category: confounds.
    - Evidence: `runs.py` puts all 120 review folders side by side in `<run>/r/`, including the clean copy of the same paper, with `map.json` and the fetch script in `<run>`. The script's `BLOCKED` list and comments reveal that these are "benchmark papers" with a "clean original". Compliance rests on each reviewer's own list of opened files. The scaffold says the script refuses "closely matched ids", but it blocks exactly 15 ids; 2607.13469 is not blocked.
    - Fix: give each reviewer an isolated folder tree. Keep the map and block list elsewhere. Check opened files from tool-call logs. Remove or implement the "closely matched" claim.

14. **Model and settings are not fixed**
    - **Major**. Category: rules left open.
    - Evidence: the spec says "same model", but never names the reviewer model, version or effort level; the judge is only "Sonnet". Pilot plain reviews run before every framework review, so a model or setting change would affect one arm only.
    - Fix: freeze model ids and effort, log them per run, and run each pair of arms together. Record tokens or time per arm, since the prompts ask for very different amounts of work.

15. **The primary estimate has no reading rule**
    - **Minor**. Category: thresholds.
    - Evidence: "Size reference ... 10 points" is not used anywhere. With no true difference, the interval fits inside +/-10 points in only 51% of studies (24% with between-paper variation), so "no important difference" is often unreachable.
    - Fix: write the sentence to be used for each case: interval below 0, inside +/-10, or neither.

16. **Text conversion can create or reveal errors**
    - **Minor to major**, depending on the corpus, which I do not have. Category: premises.
    - Evidence, from calls to `build.py`: `\url{http://a.b/c%20d}, 2024. Next` is cut to `\url{http://a.b/c`. `\iffalse old \fi` text is kept, so authors' hidden old text can reach reviewers. `\input sec` without braces is not expanded. A swapped citation key missing from a shipped `.bbl` would show as an undefined reference, an easy clue that a PDF reader would see differently. "All 15 papers passed" does not test any of this.
    - Fix: search the 60 built files for cut URLs, `\iffalse`, unexpanded `\input` and undefined citation keys, and list the counts. List errors whose evidence is in a figure.

17. **One test depends on the folder it runs in**
    - **Minor**. Category: code.
    - Evidence: `test_full_round_trip` fails under the default temporary folder (12 of 13 pass), apparently because the paper is named `p` and `/tmp/` contains `p/`. All 13 pass with another base folder.
    - Fix: use a longer paper name in the test.

**Premises I could not check** because the packet has no corpus, hashes or benchmark repository: all 15 papers build, each error matches once, the published Claude Code rates, and whether the prompts and rules are copied unchanged. `source_hashes.txt` is cited but not in the packet.

## Checks you ran

All scripts are in `/home/user/rb/review1_scratch`, using a copy of the packet in `pk/`. No benchmark review or judgement was run.

- `python3 -m pytest -q tests`: 1 failed, 12 passed. With `--basetemp` outside `/tmp`: 13 passed.
- `python3 simulate.py`: identical to `simulation.json`.
- `pw2.py`: 300 simulated studies per row, 400 resamples, packet noise model and baselines (`pw.py` is a first version with more shared noise; its numbers are not used here).

  | Scenario | Overall excludes 0 | Mean width | Citations listed | Any type listed |
  |---|---|---|---|---|
  | equal arms | 0.08 | 0.141 | 0.91 | 0.91 |
  | equal arms, all plain rates 75% | 0.06 | 0.139 | 0.05 | 0.14 |
  | forecast | 0.48 | 0.141 | 1.00 | 1.00 |
  | all types -10 | 0.68 | 0.152 | 1.00 | 1.00 |
  | all types -20 | 0.99 | 0.158 | 1.00 | 1.00 |
  | equal arms, paper-by-arm SD 10 points | 0.09 | 0.169 | 0.90 | 0.91 |
  | all types -10, paper-by-arm SD 10 points | 0.58 | 0.176 | 1.00 | 1.00 |

- `code.py`: parser, heading, exclusion, pilot, text-conversion, shared-noise and false-alarm checks quoted above. It also showed that plain is labelled X in 25 of 45 copies, which is acceptable.
- Binomial chance of more than 90% of 36 errors found: 0.000 at a true rate of 66.5%, 0.011 at 75%, 0.052 at 80%, 0.509 at 90%.
- `neg.py`: arithmetic for judge errors shrinking a gap.

These figures depend on the packet's baselines and noise model, plus my assumed between-paper SD of 10 points. With 300 studies per row, percentages are uncertain by up to about 6 points.

## Files opened

- `/home/user/rb/reviewer_task.md`
- In `/home/user/rb/packet1`: `spec.md`, `simulation.json`
- `framework_prompts/`: `design-reviewer.md`, `results-auditor.md`
- `prompts/`: `scaffold.txt`, `arm_plain.txt`, `arm_framework.txt`, `judge.txt`, `judge_rules.txt`, `flag_judge.txt`, `flag_rules.txt`
- `harness/`: `analysis.py`, `arxiv_fetch.py`, `build.py`, `runs.py`, `simulate.py`
- `tests/test_review_benchmark.py`

## Verdict

**Run after fixes**: the paired comparison can detect large overall gaps, but as frozen the failure-mode list would name citations about 91% of the time with no real difference, the pilot cannot be scored, and the claim must be narrowed to an adapted paper-review prompt.
