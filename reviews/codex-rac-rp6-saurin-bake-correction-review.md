# Saurin RP6 bake repair and review

**RP6 RIG PILOT / NOT FROZEN. Experimental repairs; corrective-layer approval withheld.**

This work branches from main at `619fa6022be4f5526a344b5f55530cb3056b9652` on `codex/rp6-hip-refit`. It repairs implementation errors and the tested bodies' numerical failures without approving a hip-motion exception, broader pleat ownership, or a new bake recipe. Existing production bakes are retained. Experimental coefficients are separate from the rig_v002 package manifest.

## Source repairs

1. **Neutral activation:** widened pose-key tents could remain active at rest. Clipping the inner ramp to neutral changes the held-out FAHI body's unwanted correction from `0.003304703 cm` to exactly zero. The Blender exporter uses the same expression; existing narrow tents retain their values.
2. **Snapped coordinates:** a key named for 75% flexion could store the 65% driver angle. New snapped keys use the actual driver at the named grid fraction and compensate the fitted increment for its activation at the repair sample. Corrective-family increments receive the same compensation.
3. **Pleat repair scope:** repair starts from actual owned/gated defects and respects reference, composition and protected-system exclusions.
4. **Checkpoint continuation:** resuming a motion refit no longer deletes saved corrections or widens them again before skipping recorded work. Checkpoints retain and check their motion grid.

`MOTION_DETAILS=1` additionally records every failing vertex without changing thresholds or verdicts. Passing and failing native records were checked against it. Historical RP5-literal diagnostic definitions remain unchanged; production poses retain their joint-centered interpretation.

The regression suite has **16 passing tests** after the Windows updates. This is not an end-to-end standard-bake convergence certificate. The artifact fits below remain `diagnostic_only:true`, `converged:false`.

## Tested cases

Full hashes are in the [evidence manifest](rac-rp6-evidence/saurin/rig_pilot/codex_bake_correctness_v001/MANIFEST.json). “Retained” means the earlier result is bound by hash and the changed channel is proved exactly inactive, or the full correction array is exactly equal at the stated samples. It does not mean a fresh whole-suite rerun.

| Body and latest artifact directory | Geometry and motion coverage | Supplemental quality result |
|---|---|---|
| `END_FAHI` — `feasible_end_fahi` | **414** fresh dense hip samples; all 34 native motions pass; fresh 34 anatomical and 56 implemented special poses at four quarter fractions pass. Hip excursion `0.637 cm/frame`, local excess `-0.0005 cm`. | 81-angle closer crease comparison: zero findings. Selected feasible iteration70 checkpoint; no optimizer-convergence claim. |
| `c1-MUFAHI@0.875` — `outward_extended_heldout_mufahi` | **418** fresh dense hip samples; 34 motions covered by seven direct evaluations and 27 exact-zero-K identity proofs; fresh anatomical/special quarter suites pass. Hip excursion `0.580 cm/frame`, local excess `-0.0173 cm`. | 81-angle closer crease comparison: zero findings. Independent outward-clearance checks below. |
| `c1-FAHI@0.625` — `dense_refit_shoulder_heldout_fahi` | **2,254** samples across seven poses: 1,002 fresh shoulder/combined samples and 1,252 retained hip/trunk samples. All 34 motions covered by two fresh checks and 32 retained results. All 90 quarter-pose cases covered by four fresh changed-pose checks and 86 retained cases. Extra 61-sample shoulder-window check passes. | Earlier 243-angle hip/trunk closer comparison retained by exact inactive-channel proof, zero findings. This diagnostic excludes arms and does not approve shoulder appearance. |
| `END_MUFAHI` — `dense_completed_geometry_end_mufahi` | **1,249** dense samples across three poses: 829 fresh opposite-hip/trunk samples and 420 retained hip-xpos samples. All 34 motions covered by two fresh checks and 32 retained results. All 90 quarter-pose cases covered by two fresh changed-pose checks and 88 retained cases. Hip xneg/trunk excursions `0.391` / `0.144 cm/frame`; hip xpos `0.459`. | **49 hip-xpos angles still have findings: 296 new-edge and 323 worsened-edge occurrences.** Fresh 162-angle opposite-hip/trunk comparison: zero findings. Quality approval withheld. |

All four cases have clean coverage for the stated numerical checks: **4,335 dense body/pose samples**, comprising 2,663 direct latest-artifact evaluations and 1,672 retained by exact identity proofs. All current-candidate native integrity checks pass, including neutral zero and eleven matching frozen files. Topology, semantic labels and neutral geometry are preserved. Endpoint FAHI dense maximum absolute volume change is `58.79 cm³`; held-out MUFAHI is `32.82 cm³`; both have zero rigid displacement. Individual gate rows remain in the evidence. These are scoped samples, not an all-creator/all-angle production certificate.

The unchanged motion rule compares the **same vertex and frame pair**:

`e_bake <= max(0.50 cm, e_initialization + 0.05 cm)`

The native model is a one-second move at 30 fps, sampled on its existing 1/240 grid plus collected transitions. END_FAHI still fails the older global-max diagnostic (`0.637` versus `0.618 cm/frame`); that historical result is preserved alongside the passing current local rule. No arbitrary-speed or continuous-time certification is implied.

Current candidates use original `data9b` ownership references. Old `constrained_end_mufahi` used broader `data9c`; it is limited historical evidence, not an approved reference or current candidate. Tail rules are unchanged.

## Repair findings

The intermediate FAHI body exposed 279 shoulder-motion failures after its hip/trunk fixes, worst local excess `0.1601 cm`. Resampling removed the jump but exposed folds between coarse samples. A later fit still failed at fractions `0.7025` and `0.705`; it is retained as failed history. The latest four-vertex fit includes all 427 shoulder fractions. Maximum local key displacement is `0.026311 cm`. Native motion, dense geometry, two combined shoulder/elbow sweeps and an extra `0.69–0.72` window pass after reopening the saved artifact. Local skinning was checked bitwise against the full native result. The 61 extra samples overlap the dense interval and are not added to its unique total.

The heavy endpoint's smoother hip channel was fitted with all sampled geometry and local-motion constraints. A selected feasible polish checkpoint passed the original-reference hip sweep; no objective-convergence claim is made. Wider checks found one tear at two opposite-hip fractions and one at two trunk fractions. Four broad keys repaired those quarter samples, but the next dense sweep exposed late opposite-hip tears at fractions `0.88–0.99` and one trunk tear at `0.745`. That first merged artifact is retained with `clean_numeric:false`. The latest completion adds four more broad keys fitted against every planned dense fraction: maximum key changes `0.096578 cm` on twelve hip vertices and `0.007166 cm` on six trunk vertices. The failed first trunk optimizer was discarded; successful geometry-only fits and actual-model Jacobian checks are recorded separately. Optimizer feasibility alone is never an RP6 PASS.

The held-out MUFAHI contact repair avoids an ownership loophole. An inward `0.0025 cm` move crossed the noncomposition winding cutoff (`1.502859` to `1.498079`) while signed separation worsened from `-0.004711` to `-0.007211 cm`. This variant is **rejected**; its stopped dense run is not complete. The replacement moves the point outward `0.15 cm` over a broad tent. All 179 native probes in its active interval pass. At fractions `0.195`, `0.1975`, `0.2175`, signed gaps to the recorded opposing noncomposition triangle are `+0.145289`, `+0.138756`, `+0.086805 cm`, with full winding about `0.999`. Together with the dense sweep this supports actual clearance. One triangle's signed gap is not a global intersection proof.

## Coverage and quality limits

Changed anatomical sweeps use 1/400 fractions plus ±0.25° neighbourhoods of relevant drivers. The two combined shoulder/elbow sweeps use a **0.025 fraction step** plus transitions (78 and 84 samples). A quarter suite is 34 anatomical plus **56 actually implemented** special poses at 25/50/75/100%; the old header says “50.” Neutral is separate. Special geometry metrics do not supply a fresh tail-concentration calibration or author visual approval.

The focused geometry collector examines actual drivers, including experimental key names. Several legacy collectors filter by key-name prefix; native motion also collects only the first pose-key driver. These normal-pipeline coverage issues are **not fixed or certified closed** here. Retained motion proofs use the union of old/new native grids, preserving those limits. Identity-only excursions are unmeasured, not fabricated zeroes.

The closer crease diagnostic compares the same body and pose with a ±0.0125 fraction neighbourhood and 2° tolerance, excluding arms, mouth and inherited composition. It is an additional diagnostic, **not a newly approved acceptance threshold**. The heavy hip's findings cannot be dismissed by a passing all-pose union. Spatial-neighbour checks also show increases away from existing folds. [Matched actual-mesh crops](rac-rp6-evidence/saurin/rig_pilot/codex_bake_correctness_v001/refined_crease_preview/hip_crease_comparison.png) record camera, scale, geometry and flagged edge locations, including hidden edges. Required whole-body forward/reverse playback remains outstanding.

## Inputs and review disposition

Seventeen actual E: dependencies match the rig_v002 manifest at pinned main; before-update and post-work hashes are identical. E: inputs and accepted bakes remain read-only; work products are on C:. Endpoint starting bakes match standalone blobs in main. The two held-out starting bakes have no byte-identical standalone archive in main; their actual JSON/NPZ files are included as separately identified baselines. Archive identity is distinct from geometry identity.

Skinning retains the original accumulation order: 18 comparisons across six poses, 190,948 vertices and 107 deform bones are bitwise identical. Median kernel time changed from `0.3520` to `0.1830 s` (1.92×), **not a whole-bake benchmark**. An optional focused evaluator omits only initialization/base comparison columns; baked gates and ownership results match the full evaluator on passing and failing samples. Omitted columns are `null`.

The [evidence index](rac-rp6-evidence/saurin/rig_pilot/codex_bake_correctness_v001/README.md) identifies current, superseded, rejected and incomplete experiments. It includes saved coefficients, gate rows, direct/retained ledgers, source hashes, launch records and reproduction helpers. Evidence bytes are preserved in Git; runtime Windows source hashes and canonical Git source hashes are identified separately. Large raw crease/model arrays remain local with hashes. The first constrained held-out MUFAHI optimizer predates entrypoint-hash journaling and its exact source was not retained; saved coefficients are independently checked. Earlier launch records omit some environment prefixes. These limits are recorded.

**Review disposition:** source fixes and tested numerical repairs are submitted as experimental work. Do not approve the heavy-body crease layer or expand allowances. A fresh normal-runner bake/convergence demonstration, complete affected-body and 19-state regression, whole-body/worst-case playback, rebuilt package and Blender read-back remain required before production approval. Existing Blender files have not been rewritten for the neutral activation change.

Main, frozen RP5 and accepted source bodies are unchanged. No UV, materials, LOD, creator implementation, UE5 or other-race work is included. No formal RP6 PASS is submitted.
