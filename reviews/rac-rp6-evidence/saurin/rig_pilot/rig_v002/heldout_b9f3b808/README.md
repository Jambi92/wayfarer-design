# Held-out recheck on package b9f3b808 (order 07a3f24c) — RP6 RIG PILOT / NOT FROZEN

**Runners.** Two `portable/run_heldout_v2.py` runners on the PC: fwd (4 workers, started 2026-11-25 07:24) and rev (10 workers, started 2026-11-26 05:23). They use repo9 / tools10, creator layers v006, base v004, `PLEAT_GATE=1` with the 4-fraction union (data9b), and the standard recipe with MAXIT 3.

`run_meta_fwd.json` is rebuilt; see its `reconstructed` note. The original was overwritten on 2026-11-28 by a mistaken START_HELDOUT_V2.bat launch, which was closed within about 20 s without starting a worker. That launch's record is `run_meta_fwd_mistaken_20261128_0749.json`.

Per-body record: `FULL_<body>.json` (iterations, stages with wall / rc / attempt, final). Timing log: `timings.jsonl`.

| Body | Unbaked failing | Final it | Clean | Remaining | Integrity | Stage wall (h) | Peak fit memory | Restarted stages |
|---|---|---|---|---|---|---|---|---|
| BK-X2a | 91 | it2 | yes | — | True | 47.6 | 1.50 GB | 0 |
| BK-X2b | 111 | it3 | yes | — | True | 53.1 | 1.51 GB | 0 |
| BK-X2c | 17 | it1 | yes | — | True | 31.3 | 1.49 GB | 0 |
| BK-X3 | 101 | it2 | yes | — | True | 47.3 | 1.52 GB | 0 |
| c1-FAHI@0.375 | 47 | it3 | yes | — | True | 50.1 | 1.49 GB | 0 |
| c1-FAHI@0.625 | 72 | it3 | **no** | hip_flex70_xpos 24, hip_flex70_xneg 7, trunk_twist_30 1 | False | 69.1 | 1.49 GB | 0 |
| c1-FAHI@0.9375 | 188 | it2 | yes | — | True | 39.4 | 1.49 GB | 0 |
| c1-M208-B@0.25 | 2 | it1 | yes | — | True | 27.0 | 1.47 GB | 0 |
| c1-M208-B@0.75 | 0 | it0 | yes | — | True | 17.3 | 1.48 GB | 0 |
| c1-MUFAHI@0.0625 | 23 | it0 | yes | — | True | 19.0 | 1.47 GB | 0 |
| c1-MUFAHI@0.375 | 169 | it3 | yes | — | True | 51.5 | 1.49 GB | 0 |
| c1-MUFAHI@0.625 | 115 | it3 | yes | — | True | 71.2 | 1.49 GB | 0 |
| c1-MUFAHI@0.875 | 146 | it3 | **no** | hip_flex70_xneg 1 | True | 50.9 | 1.49 GB | 0 |
| c1-MUHI@0.375 | 6 | it2 | yes | — | True | 37.5 | 1.48 GB | 0 |
| c1-MUHI@0.625 | 10 | it1 | yes | — | True | 25.0 | 1.47 GB | 0 |
| c1-T80@0.375 | 5 | it0 | yes | — | True | 18.4 | 1.47 GB | 0 |
| c2-F-N@0.25 | 8 | it1 | yes | — | True | 23.8 | 1.47 GB | 0 |
| c2-F-N@0.40 | 4 | it2 | yes | — | True | 32.1 | 1.47 GB | 0 |

**Result: 16 / 18 clean.** Both failures are deep hip flexion on the heavy FA / MU states. This is the same pose class as the END_FAHI / END_MUFAHI open decision (`standard_bakes/README.md`, `convergence_regression/local_motion_mufahi_u2/README.md`):
- **c1-FAHI@0.625:** hip_flex70_xpos 24 samples (0.82–1.0), hip_flex70_xneg 7, trunk_twist_30 1. Integrity was also false at the final iteration. Every other integrity check matched; the failure is the neutral check, where the baked K is not zero at rest (max 0.0033 cm, `c1-FAHI@0.625_it3/IN_c1-FAHI@0.625.json`). That is a symptom of the same unconverged hip refit.
- **c1-MUFAHI@0.875:** hip_flex70_xneg, 1 sample (0.825).

These runs used the 4-fraction pleat allowance. The pass-9c dense allowance (`pleat_union_dense/`) was built for END_MUFAHI and END_FAHI only, and it has not been rerun on the held-out bodies.
