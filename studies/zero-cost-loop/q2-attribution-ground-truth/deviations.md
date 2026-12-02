# Q2 deviations and my own errors (dated, appended as they happen)
- 2026-12-02 (before main run): checked only that training reaches 100% accuracy on seeds 900-902 for each type (not used in the main data); no attribution was looked at.
- 2026-12-02: I committed the Q2 specs while 4 tests failed (module name clash between the two harness files; pytest output was cut with tail and I did not check the exit). Fixed in the next commit; the failing tests were test-loading problems, not result problems.
