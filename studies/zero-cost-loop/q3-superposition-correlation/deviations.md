# Q3 deviations and my own errors (dated, appended as they happen)
- 2026-12-02 (before main run): checked training on seed 900 in all six settings (loss and column norms only). In the first draft of the Adam update for the bias I had written a needless `0.999 ** t * 0` term in the bias correction; the result was numerically correct but unreadable; cleaned before the freeze.
