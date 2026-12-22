# Run log
- 2026-12-22: context probe (1 subagent, no study material) before the v2 freeze.
- 2026-12-22, wave 0: 30 of 30 reviews finished on the first try, format check passed for all, no file outside the folder reported, no refused fetch. Reviewer tokens about 54k-116k each (as reported by the tool). First 10 started before the other 20.
- Wave 0 judge folders: first call used a wrong path to the benchmark data and stopped; folders deleted and built again, no judge had run.
- Wave 0 scored by 21 judges (11 error, 2 second, 4 control, 4 flag; "sonnet" setting), all outputs valid on the first try. Stopping rule: both arms over 90%? No, so the run goes on. Only this yes/no was looked at; no rates or differences.
- Wave 1: 30 of 30 reviews finished on the first try, format check passed for all, nothing opened outside the folders reported. Not scored yet.
- Wave 2, first launch (13:21 UTC): all 30 reviewers stopped at once by the subscription's usage limit before writing anything. Counted as crashes, relaunched at 17:05 UTC in the same folders (still holding only the paper and the task).
