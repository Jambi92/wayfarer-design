# END_MUFAHI hip_flex70_xpos local motion: open decision for review — RP6 RIG PILOT / NOT FROZEN

## Status

**Not accepted.** The pass-9c fresh END_MUFAHI bake (`out_std_b9f3b808_u2`, dense pleat allowance, MAXIT 3) passes:
- EV and gates, 56 poses clean;
- the sweep, clean;
- integrity;
- before/after, with 59 failing samples before and 0 after.

Its only remaining failure is the **local motion rule on hip_flex70_xpos**:

| | |
|---|---|
| prod | 0.48 cm/frame |
| bake | 0.65 cm/frame |
| allowance | 0.5 cm/frame |
| local excess | +0.146 cm |
| where | vertex 21317 (hip), 48–51 deg |
| K | 3.5 cm |

## Experiments

All run on the PC from u2 it3, with the it4 sample list, refitting hip_flex70_xpos only and checking motion, sweep and dense on that pose.

| variant | converged | motion local excess (cm) | sweep failing | dense failing |
|---|---|---|---|---|
| u2 it3 (standard step grid) | yes | +0.146 | 0 | — |
| grid 1/6 | yes | +0.183 | 0 | 2 |
| grid 0.2 | yes | +0.816 | 7 | — |
| grid 1/3 | yes | +0.455 | 0 | — |
| grid 0.4 / 0.5 | no (stopped) | — | — | — |
| grid 0.25, ramp 0.5 (keys + thigh families) | yes | +0.213 | 1 | 8 |
| grid 0.25, ramp 0.8 | yes | +0.174 | 0 | 0 |
| grid 0.25, ramp 1.0 | yes | +0.295 | 1 | 8 |

The pass-9b run on the 4-fraction allowance had a larger excess: 1.09 cm/frame, K 6 cm, not converged (`pleat_union_dense/README.md`).

## Reading

- The heaviest body needs a 3–4 cm belly/thigh contact correction over roughly the last 15 frames of the 70-degree hip flexion.
- Production motion at that vertex is already 0.35–0.48 cm/frame.
- A linear key spread that adds 3–4 cm over about 15 frames cannot stay under the 0.5 cm/frame per-vertex cap: 3.5 cm / 15 frames ≈ 0.23 cm/frame on top of prod.
- Earlier key placement moves the excursion to earlier frames (the ramp variants) but does not lower it.

## Decision needed (not taken here)

Whether the per-vertex motion allowance should scale with the contact correction a body needs, for example `max(0.5, prod_local + 0.05, K_local / onset_frames)`, or whether this body/pose is carried forward as a known exception.

The bake standard was not loosened. END_MUFAHI is reported as not accepted with this evidence.
