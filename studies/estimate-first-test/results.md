# Results: does estimate-first reporting read more honestly than verdict reporting? (0 EUR)

Status: machine-checked, not reviewed by a human expert. Checks: spec, item builder and reader packets frozen in 1af5db7 before any reader ran; reader answers scored by `analyse.py` (`results/analysis.json`); mechanical audit of `verify.reading` by the same script; exploratory part checked by one blind AI checker and adjudicated by me against the frozen numbers. Skipped: discrimination check (the truth per item is fixed by the frozen interval), blind design review and results audit (internal 0-EUR test of a reporting step; minutes to compute). Not checked: how human readers read these texts; whether a session writing a full report from a whole study (not one paragraph per result) drops the same facts. All readers, writers and the checker are Anthropic models. Cost: 0 EUR (subagents inside the Claude subscription; no API key, no paid call).

## Short answer
- **Frozen test: no reading defect, but a ceiling.** Six blind readers answered 3 questions on each of 19 finished results, half in the old verdict format and half in the new script reading. They made **0 errors in 171 answers on the new readings and 0 in 171 on the old verdicts**; nobody read an inconclusive result as "no effect". Error rate per format: 0 of 171 (one-sided 95% upper bound 0.018 by the exact binomial rule). The difference between formats is 0, and the test cannot tell whether one format is clearer: both print the interval, and these readers read intervals perfectly. By the frozen decision rule there is no reading defect, so this part alone changes nothing.
- **Mechanical audit: one real bug.** All 19 readings contain the estimate and both bounds, use no verdict word, and say "no effect is unlikely" exactly when the interval excludes the no-effect value (19/19 each). But for a zero-width interval, which a bootstrap gives at a ceiling (every unit at the maximum), `reading` printed "most plausibly between 1 and 1", which reads as perfect precision. Fixed: it now warns that a zero-width interval usually means a ceiling or floor and is not precision (test added).
- **Exploratory (added after the frozen part hit its ceiling): report prose written from the readings loses facts the reading cannot carry.** Two fresh AI writers (Sonnet, Opus) wrote report text for all 19 results from the context and the script reading, under the rules' own text. A blind checker flagged problems; I checked each against the numbers. Held: the **ceiling** in the two review-setups results went unmentioned in 4 of 4 texts, and one writer blamed it on sample size ("with only 15 designs"), which points the next step the wrong way (more designs of the same difficulty cannot help). One minor overstatement in 38 texts ("at least 0.63" from a 97.5% lower bound). The script's phrase "fit no effect **as well as** values from X to Y" was copied into prose as "equally well", which wrongly suggests flat support across the interval; reworded to "compatible with". No text claimed "no effect" or a verdict the interval does not support.

## Framework changes (small; this branch)
1. `verify.reading`: zero-width intervals get a warning instead of a precision-sounding range (`tests/test_framework.py::test_zero_width_interval_is_not_read_as_precision`).
2. `verify.reading` and rules step 2: "compatible with no effect and with values from X to Y" instead of "fit no effect as well as".
3. Rules step 2: a result at a ceiling or floor is reported as that next to the estimate, with the counts.
4. Rules, known limits: records this test.
Not changed: the rule that a verdict is kept where the decision sentence names a bar. The exploratory texts lost the sandbagging study's recall-0.50 bar (4 of 4 texts), but only because this test gave the writers estimate claims for every result; under step 2 that study keeps its verdict rule.

## Frozen part: per question (`results/analysis.json`)
| Question | Old verdict format: errors | New script reading: errors | Difference (new - old) |
|---|---|---|---|
| q1 effect ruled out / no effect / not settled | 0 / 57 | 0 / 57 | 0 |
| q2 is a value inside the interval plausible? | 0 / 57 | 0 / 57 | 0 |
| q3 is a value well outside the interval plausible? | 0 / 57 | 0 / 57 | 0 |
| read as "no effect" (forced-verdict misread) | 0 / 57 | 0 / 57 | 0 |

The preregistered bootstrap interval for the difference is [0, 0]. That is the degenerate zero-width interval found in the audit above, so it is not read as precision; with 57 reads per format, an error rate up to about 5% per question (exact one-sided 95% bound, 3/57 rule) is still compatible with the data, for either format.

## Exploratory part: what the blind checker flagged, and whether it held
Texts: `exploratory/writer_A_sonnet.json`, `exploratory/writer_B_opus.json`; checker packet `exploratory/checker_packet.md` (it also got facts from the original studies that the writers did not have).
| Flag | Texts | Held? | Why |
|---|---|---|---|
| Ceiling (15/15 vs 15/15) not mentioned | RS-D1, RS-D5, both writers (4) | yes | The reading says only "compatible with no effect and with -3.06 to 3.06"; nothing tells the writer it is a ceiling. |
| "With only 15 designs, they do not settle..." | RS-D1, RS-D5, writer B (2) | yes | Implies more designs would settle it; at a ceiling they would not. |
| Decision bar 0.50 missing | SB-H1 both prompts, both writers (4) | yes, but a test artefact | The writers were not given the bar; under step 2 this study keeps its verdict rule. |
| "at least 0.63 points" | AF-H3 Gemini, writer B (1) | yes, minor | A 97.5% lower bound is not a floor; "probably at least" would be right. |
| "fits values from -0.318 to 0.14 equally well" | Q3-H3a, writer B (1) | yes, minor | Copied from the script's "as well as"; reworded in `verify`. |
| Control is a symmetry code check; prompt framing; seed-dependence | Q3-H3a, SB-H1-zae, SB-H2-zae | not counted | Facts the writers were not given; a writer with the whole study would have them. |
Nothing was flagged in 25 of the 38 texts. The checker always saw writer A as T1 and writer B as T2 (not counterbalanced); its flags were adjudicated against the numbers, so this affects only which problems it noticed.

## Forecasts vs outcome
| Forecast | Outcome |
|---|---|
| q1 error old 0.30, new 0.10 | 0 and 0 (surprise: readers at ceiling) |
| Forced-verdict misread old 0.15, new 0.03 | 0 and 0 |
| q2/q3 errors <= 0.10 in both | 0 and 0 |
| P(reading defect) 0.25, most likely at the ceiling items | No defect by the frozen rule; the ceiling items were exactly where the exploratory part found the real problem |

## What this does and does not show
- AI readers given both an interval and a verdict read the interval and ignore a misleading verdict word. Human skimmers may not; this test says nothing about them. A test with human readers would be free only if volunteers did it.
- The script reading is mechanically honest (19/19 on every check). Its risk is omission: it cannot know about ceilings, decision bars or study caveats, and a writer who leans on it leaves them out.
- The controlled original-vs-current framework comparison is not part of this; it could be done free only on finished material with AI arms, with the same ceiling risk as here.
