# Codex RP6 repair review evidence

**RP6 RIG PILOT / NOT FROZEN. Experimental coefficients; no corrective-layer or production-package approval.**

Read [the review report](../../../../codex-rac-rp6-saurin-bake-correction-review.md), `CASE_STATUS.json` and each candidate's coverage ledger. This directory is separate from the retained rig_v002 manifest.

## Current candidates

| Directory | Body | Evidence scope |
|---|---|---|
| `feasible_end_fahi/` | `END_FAHI` | Selected feasible checkpoint, fresh dense/anatomical/special/motion checks. No objective-convergence claim. |
| `outward_extended_heldout_mufahi/` | `c1-MUFAHI@0.875` | Outward contact repair, signed-gap diagnostics and native gates; motion identity proofs labeled separately. |
| `dense_refit_shoulder_heldout_fahi/` | `c1-FAHI@0.625` | Latest shoulder repair; 1,002 fresh and 1,252 retained samples across seven poses. See `certified_validation.json`, `unchanged_channel_certificate.json` and `quarter_suite_coverage.json`. |
| `dense_completed_geometry_end_mufahi/` | `END_MUFAHI` | Latest opposite-hip/trunk completion. Read final dense verdicts and `certified_validation.json`. `quality_coverage.json` explicitly retains the 49 unresolved hip-xpos crease findings. |

`completed_geometry_end_mufahi/` is superseded: quarter geometry and motion passed, but dense checks found late opposite-hip tears and one trunk sample. `fold_fixed_shoulder_heldout_fahi/` likewise passed coarse checks but failed shoulder fractions 0.7025 and 0.705. Neither is a clean final candidate.

`dense_trunk_repair_heldout_fahi/` is the intermediate body's earlier hip/trunk baseline, with an unresolved shoulder-motion failure. `reference_repair_heldout_fahi/` predates the trunk repair. `constrained_end_mufahi/` is an old limited comparison using broader data9c, not an approved reference. `negative_contact_probe_heldout_mufahi/` is **rejected** for crossing an ownership cutoff while worsening signed separation. Interrupted runs are not complete coverage.

Local key fits and partial merges remain diagnostic. `converged:false` and `diagnostic_only:true` are intentional.

## Reading the evidence

- Dense merges require all planned fractions exactly once. Direct and retained samples are counted separately; overlapping extra-window probes are not added to unique totals.
- Anatomical quarter checks cover 34 poses; special quarter checks cover **56 actually implemented** poses at 25/50/75/100%. Neutral is checked separately. Supplemental special metrics do not supply a new tail-concentration calibration.
- `motion_coverage.json` distinguishes fresh native results, retained earlier results and exact-zero-K identity proofs on native samples. Identity-only excursions are unmeasured. Retained proofs use the union of old/new native grids.
- Added/channel certificates bind candidate and baseline hashes, unchanged coefficient order, inactive edited contributions and earlier result files. Quarter retention requires exact equality of the full correction array at each quarter.
- `final_checks/` includes native integrity, 810-sample correction-response comparisons and supplemental closer-crease audits. A response comparison is not a geometry gate. Arm/mouth/inherited-composition exclusions limit the closer diagnostic.
- `quality_coverage.json` combines fresh opposite-hip/trunk quality measurements with retained hip-xpos findings; zero findings in the fresh subset must not hide the retained 49 angles.
- `refined_crease_preview/` holds matched actual-mesh crops, camera/geometry provenance and flagged edges. Red overlays include hidden edges. These are diagnostic stills, not whole-body playback.
- `baselines/` preserves the actual two E: held-out starting bakes that have no byte-identical standalone archive in main. Endpoint baselines match main blobs; see `baseline_artifact_verification.json`.
- `experiments/` and superseded candidate directories retain failed, interrupted or limited work. Optimizer feasibility is not native acceptance.
- `run_records/` contains actual arguments, selected environment and source hashes. Some early records lack entrypoint hashes; the older launcher omitted MOTION_, GATES_, DENSE_, SWEEP_ and PK_ environment prefixes. Actual saved outputs and commands establish those older scopes.
- `reproduction/` contains the diagnostic helpers. Versioned copies preserve earlier applied code. The earlier cached solver was reconstructed by reversing only its later key-name/overwrite-guard edit, then byte-verified against its recorded entrypoint hash (`cached_solver_v001_provenance.json`).
- `MANIFEST.json` hashes every evidence file, the actual Windows core-tool bytes and the canonical Git source blobs separately. The local `.gitattributes` preserves evidence bytes across platforms; `verify_staged_review.py` checks every indexed evidence blob against the actual saved bytes. Large raw crease arrays and optimizer models remain local with hashes. `input_package_unchanged.json` binds three checks of the 17 actual E: dependencies; all match pinned main. Native integrity checks eleven frozen files.

The exact first constrained held-out MUFAHI optimizer predates entrypoint journaling and was not retained. Its saved coefficients are independently checked. No later helper is represented as that original source.

## Rechecking on Tyler's PC

Keep E: inputs read-only and use fresh C: output directories. Numeric workers used below-normal priority and one numeric thread. The original scratch helpers expect a sibling checkout named `wayfarer-design` and their recorded scratch-relative files. They are research helpers, not a replacement standard recipe or a portable production launcher.

From the repository root, use these input settings:

```powershell
$rp6Tools = Join-Path (Get-Location).Path 'tools/rac/rp/saurin_rp6_v001'
$rp6Python = 'E:/UnrealProjects/Wayfarer 5.8/RaceBodies/SaurinRP6_fits/venv/Scripts/python.exe'
$rp6PC = 'E:/UnrealProjects/Wayfarer 5.8/RaceBodies/SaurinRP6_v2'
$env:RP6_RIG = 'v002'
$env:RP6_REPO = "$rp6PC/repo9"
$env:SA_W = "$rp6PC/data"
$env:RP6_WD = "$rp6PC/data"
$env:RP6_LAYERS = 'SA_RP6_creator_layers_v006.json'
$env:RP6_BASE_CORR = 'SA_RP6_correctives_v004.json'
$env:OMP_NUM_THREADS = '1'
$env:OPENBLAS_NUM_THREADS = '1'
$env:MKL_NUM_THREADS = '1'
$env:PYTHONPATH = $rp6Tools
$env:PLEAT_GATE = '1'
```

Use `bodies` for endpoints and `bodies_ho` for held-outs. Set `PLEAT_ALLOW_UNION` to `data9b/union/pleat_union_NAME.npz`. data9c is only the explicitly limited historical comparison.

Native commands reopen the artifact JSON/NPZ:

```text
sa6_bake_integrity.py NAME BODYDIR CANDIDATE_DIR NEW_OUTPUT_DIR
sa6_bake_motion.py NAME BODYDIR CANDIDATE_DIR NEW_OUTPUT_DIR
sa6_bake_gates.py NAME BODYDIR CANDIDATE_DIR NEW_OUTPUT_DIR
```

Set `MOTION_DETAILS=1`; leave `MOTION_ONLY` empty for 34 poses. Motion sharding is the **MOTION_SHARD environment variable**, not an extra positional argument. Motion resumes existing files, so changed artifacts/sources require a fresh output directory. Superseded positional-argument runs in the final heavy case are explicitly excluded; its accepted motion rows come from `motion_verified/`.

Set `GATES_FRACS=1,.75,.5,.25`, `GATES_TRANSITIONS=0` for special quarter checks. Use `make_pose_fractions.py NAME BODYDIR CANDIDATE_JSON OUTPUT_DIR POSE_CSV` for geometry fractions. Default `RP6_FRACTION_STEP=.0025`; combined shoulder/elbow runs used `.025`. Plans record actual driver transitions and artifact hashes. Run `validate_fraction_shard.py NAME CANDIDATE_JSON BODYDIR POSE FRACTION_FILE OUTPUT_JSON i/N` for every shard, then `merge_pose_fraction_shards.py RESULT_DIR N`. Combined special poses use `validate_special_fraction_shard.py`. Keep plans and exact fraction files beside each merge.

Legacy collectors may filter keys by names; native motion collects only the first pose-key driver. These coverage limitations remain open. The focused geometry collector includes all relevant actual drivers. Comparison-only columns omitted by focused evaluation are null.

For closer creases, use `sa6_pleat_audit.py measure body NAME BODYDIR OUTPUT.npz` with `BAKE_ART`, `PLEAT_ONLY`, and `PLEAT_FRACS=0,0.0125,...,1`, then `compare_local_pleats.py REFERENCE.npz CANDIDATE.npz OUTPUT.json BODY.npz`. It preserves the ±0.0125 neighbourhood and 2° diagnostic tolerance. It is not a new acceptance allowance.

Complete normal-runner convergence, affected-body/19-state regression, whole-body playback, rebuilt package and Blender read-back remain separate requirements. Historical RP5-literal definitions and provisional motion/tail rules are unchanged.
