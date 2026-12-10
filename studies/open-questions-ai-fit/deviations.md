# Deviations from the frozen spec

1. **S9 (future-work statements) mostly failed.** The fixed search returned 1 usable 2026 paper (CEUR Vol-4293 paper 29); the rest were a 2025 paper, a paper with no future-work text on the fetched page, a code repository's docs, and arXiv listing pages whose abstracts state no next step. Per the spec it was recorded, not replaced. S9 contributes 1 item.
2. **S3 granularity.** The Anthropic page has 6 categories and 14 subsections. I used the finest distinct directions (categories without subsections plus all subsections) = 15 items, so no sampling was needed.
3. **S8 numbering.** The FCDO page does not number its bullets; numbers x.y.z were assigned in bullet order by the fetch step. The seeded sample used positions 1-184 in that order.
4. **S1 granularity.** Items 1 and 4 have sub-items (1a-f, 4a-d); scored at top level (12 items).
5. **G5 (already answered) checked at the level of a research direction.** Agenda items S3/S4 are directions, not single questions; a direction is never fully answered, so every one came out "partly" (active 2025-26 literature found for each, see report). This makes G5 weaker than intended.
6. **T1 human reference.** For reproduction I treated the published, I4R-verified numbers as the expert output being matched; strictly read, the spec's "no human baseline -> at most partial" rule could cap T1 at partial. T1 does not affect the final count (no candidate needs T1).
