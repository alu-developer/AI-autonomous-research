# Author forecasts (written before any simulation of my own)

Basis: textbook theory. Student's pooled t-test is liberal when the LARGER variance sits in the SMALLER group, and conservative when the larger variance sits in the larger group. In C1 the larger sd (3) is in the larger group (n=40), so I expect Student to be conservative, not liberal. Also, in study.py the "Welch" p-value is computed with equal_var=True, so as coded the Welch rate equals the Student rate.

## H1 (Student liberal in C1; key number: Student rejection rate in C1)
- 80% interval: [0.001, 0.008] (point guess ~0.003)
- P(supported) = 0.01, P(not supported) = 0.98, P(inconclusive) = 0.01

## H2 (Welch keeps control in C1; key number: "Welch" rejection rate in C1)
- As coded (Welch == Student bug): 80% interval [0.001, 0.008]; P(supported) = 0.02, P(not supported) = 0.95, P(inconclusive) = 0.03
- If the bug were fixed (true Welch): 80% interval [0.046, 0.054]; P(supported) = 0.75, P(inconclusive) = 0.24, P(not supported) = 0.01

## H3 (sanity, C0; key numbers: Student and Welch rates in C0)
- 80% interval for each rate: [0.046, 0.054]
- Rule requires both 99% CIs (half-width ~0.004) inside [0.04, 0.06]: P(pass) = 0.85, P(flag) = 0.15
