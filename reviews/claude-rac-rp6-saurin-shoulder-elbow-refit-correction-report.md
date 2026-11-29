# Saurin RP6 — shoulder / elbow refit correction report (order 07a3f24c)

**Status: RP6 RIG PILOT / NOT FROZEN.** This report answers `reviews/chatgpt-rac-rp6-saurin-shoulder-elbow-refit-correction-order.md`, and stops here for review.

- **Rig v002** is selected by `RP6_RIG=v002`.
- **Rig v001** and all its artifacts are unchanged; they are the comparison baseline.
- **Evidence:** `reviews/rac-rp6-evidence/saurin/rig_pilot/rig_v002/`.
- **Recipe:** the bake standard is `tools/rac/rp/saurin_rp6_v001/BAKE_STANDARD.md`; the v002 additions are in §8.

## Results at a glance

| Order item | Result |
|---|---|
| Shoulder (DEF-SHOULDER-1) | Fixed in rig v002: GH pivot at the cap, girdle coupling 2:1 above 30°, clavicle weight limit; base M / F clean on all poses and gates (§1) |
| Elbow muscle layer (DEF-ELBOW-MUSCLE-1) | Added; validation passes on 5 bodies, both arms (§2) |
| Convergence (§3) | Ping-pong and motion-feedback tear fixed in the standard (§3) |
| Rebuild: base, states, knots | Base v004; 19 states and 20 knots converged; PD-2, state checks and layer identity clean; pleat audits clean against v001 (§4.1–4.5) |
| Package | `b9f3b808` = base correctives v004 + creator layers v006 |
| Standard bakes | BASE_c1 and BASE_c2 **accepted**; END_FAHI and END_MUFAHI **not accepted**, with only deep hip-flexion local motion (and END_FAHI 4 sweep samples) left: **open decision** (§4.6, §7) |
| Held-out recheck | 16 / 18 clean; both failures are the same hip-flexion class on heavy states (§4.8) |
| Tail | Bake 1760 / 1760 PASS on all four final artifacts |
| Blender / portable | M / F blends read back in a fresh process; 0 flips, ≤ 0.0004 cm against the evaluator (§6) |
| Frozen sources / manifest | All 8 frozen RP5 files unchanged before and after; manifest of 496 files, 0 dependency failures |


## 1. Shoulder (SAURIN-RP6-DEF-SHOULDER-1)

The full record is `SA_RP6_shoulder_v002_record.json`.

**Diagnosis:**
- The rig v001 glenohumeral pivot was the RP5 "glenohumeral" landmark. That landmark is a shoulder-section centroid at armpit height, about 8.4 cm below the cap.
- So abduction and flexion bent the arm inside the armpit instead of rotating it at the top of the joint.
- `clavicle` never moved, and it carried about 0.43 mean weight over the whole upper chest.

**Rig v002:**
- **Pivot:** the GH centre now sits on the upper-arm centreline, moved up to where the tissue cover straight above it equals the lateral cover. That centres the joint under the shoulder cap. It is the mean of both sides, applied on each side's own centreline.
- **Girdle coupling:** the clavicle rotates about the same axis by g = 0.5 × max(0, humeral swing − 30°), with humeral + girdle = total arm angle. That gives a 2:1 glenohumeral : scapulothoracic rhythm above 30°.
- **Clavicle weight:** it is limited to 0.45 × upper-arm length from GH.
- **Armpit:** axillary transition weights were added.
- **Weight audit:** `SA_RP6_weight_audit_v002.json`.

**Base correctives v003:** refit on rig v002, as the M and F evaluations in `base_v003_eval/` show.
- All 34 anatomical poses and all special gates are clean on both configurations. That includes the new combined shoulder + elbow gates on both sides: abd90 + elbow90, flex60 + elbow130 and abd45 + elbow130.
- **Fold alignment** (`Solver.align`): a local L-BFGS pass on the remaining fold / tear quads. It cleared the smooth-sheet fold at abd90_xneg that the ARAP / Laplacian steps cycled on.
- **Fairing** (`FAIR`): a Laplacian low-pass of each clean solve, kept only when it stays clean with no worse volume. It removed the lumpy shoulder cap that no metric had flagged.
- **Corrective audit:** `base_v003_eval/SA_RP6_corrective_audit_v003.json`.

**Before / after visuals** (`visual/shoulder_before_after/`):
- M and F, rig v001 vs v002;
- abd45, abd90 xneg / xpos, flex60, flex90, and the two combined poses;
- flip counts and the clavicle / upper-arm split for each in `stats_v001.json` and `stats_v002.json`.

**Outside the gated range:** flex90 is beyond the gated flex60 and shows 9–12 flips on v002 (`stats_v002.json`). That is carried forward (§7), not fixed.

## 2. Elbow muscle layer (SAURIN-RP6-DEF-ELBOW-MUSCLE-1)

The record is `SA_RP6_muscle_validation_v002.json`, and it **passes**.

**What the layer is:** families tagged `layer: muscle` that ride on elbow flexion. They give biceps contraction and bulge, and triceps stretch. They are part of base correctives v003 and of every state layer.

**Checks, on M, F, FAHI, MUFAHI and MUHI, both arms:**
- neutral is 0;
- the effect stays local, with landmarks fixed;
- the size is bounded;
- the biceps rises monotonically and holds beyond 130°;
- it is independent of the shoulder pose;
- the volume change stays within 1 % of the upper arm (max 0.32 %).

**Close-ups** (`visual/elbow_muscle/`):
- elbow 0 / 45 / 90 / 130°, lateral and anterolateral views, with and without the layer, plus a heat map of the layer itself;
- a combined abd90 + elbow 0 / 90 / 130 strip;
- bodies: base M, base F, and the heavy FAHI and MUFAHI on their pass-7 state layers.

## 3. Convergence (order §3)

The details are in `convergence_regression/README.md`, using END_MUFAHI with the archived v001 inputs.

- **Ping-pong between neighbouring contact samples:** fixed by local contact clearance (`BAKE_LOCAL_MARGIN` 0.03 cm, `BAKE_LOCAL_NEAR` 0.02). The fit converged with MAXIT and thresholds unchanged.
- **Widening motion-feedback tear:** fixed by a motion-fed refit. The pose restarts from the initialisation layer and its keys and family samples are rebuilt on the step grid. The fit converged in 2 rounds, and the motion review passes.
- **Rejected variants:** grid keys on every pose, restart without keys, doubled-floor grid. Each one failed.

Both fixes are standard-recipe defaults (`BAKE_STANDARD.md` §8).

## 4. Rebuild (order §4)

### 4.1 Base protected set held on state and body rigs
The END_MUFAHI bake of an earlier package showed rigid-landmark drift.
- **Cause:** state layers moved base-rigid vertices (up to 0.141 cm, MUFAHI), because the state / body rigs had re-found landmarks on their own geometry.
- **Fix:** state and body rigs now also hold the **base** configuration's protected set by vertex id (`sa6_correctives.base_protect`).
- **Clean-up:** the drift was zeroed (`sa6_zero_protect.py`) and the layers refit (pass 6).
- **Result:** the protected-set displacement is 0 on all 19 states (`SA_RP6_state_layer_rigid_check_rigv002.json`).

### 4.2 Special gates in the state-layer / knot fits (pass 7)
The first v002 standard bakes found a regression (`pass7_gates/README.md`). On the pass-6 package, the unbaked END_FAHI / END_MUFAHI failed the special gates:
- 584 rig flips, plus contacts and tears;
- at the ankle dorsi / plantar, foot push-off / curl and jaw 32 gates;
- the v004 package gave 0 on the same bodies.

**Cause:**
- The state layers and knots were fitted on the anatomical poses only.
- Their family samples beyond the anatomical range had been carried over from the rig v001 state sets.
- Those samples differed from base v003 by up to 2.75 cm.

**Fix:**
- `sa6_gate_reset.py` resets exactly those samples to base v003.
- Pass 7 refits all 19 states and 20 knots **with the 56 special gates** (`PD2_GATES=1`), as the base fit already did.

**Results, all 19 states and 20 knots converged:**
- **PD-2 recheck:** 19/19 clean (`SA_RP6_pd2_recheck_pass7_rigv002.json`).
- **Protected-set displacement:** 0, with 0 rig-owned special-gate flips on all 19 (`SA_RP6_state_checks_pass7_rigv002.json`).
- **Layer identity:** exact on every state (`SA_RP6_layer_identity_rigv002.json`).

### 4.3 Package
- Creator layers v005 = `SA_RP6_creator_layers_v005.json` + `_part1 … _part8.npz`.
- Each part is under 25 MB, and `array_sha256` hashes each part.
- The runtime contract is in the PD-2 interface doc, in the rig v002 section.

### 4.4 Standard bakes (BASE_c1, BASE_c2, END_FAHI, END_MUFAHI)
The record is `standard_bakes/README.md`; the per-body `ACCEPT_*.json`, `FULL_*.json`, logs and the final-iteration records are next to it.

**Where and how:**
- They ran on the PC (TylersPC, 16 logical CPUs) with `portable/run_standard_v2.py`: standard recipe (`BAKE_PK_MINW=0.25`, `BAKE_DENSE=1`, `DENSE_STEP=0.0025`), 8 shards per stage, 1 thread per process, below-normal priority, MAXIT 3.
- Each run records the hash of every deployed tool and package file (`run_meta_*.json`). The tools were checked against the committed versions before each run.
- **Stages per iteration:** the 34 anatomical poses at 25 / 50 / 75 / 100 % plus neutral, the 56 special gates (the 50 named in the order, plus the 6 combined shoulder + elbow gates) at the same fractions, the full sweep, gate transitions, motion at the documented playback speed, and the dense audit. Then integrity (save, reopen, re-evaluate) and before / after.

| Body | Package | Accepted at | Unbaked failing samples | After | Dense audit (bake failing) | Wall | Peak memory per process |
|---|---|---|---|---|---|---|---|
| BASE_c1 | `7bf72d1d` | it1 | 1 (knee_90_xpos contact) | 0 | 4457 samples, 0 | 14.1 h | 3.57 GB |
| BASE_c2 | `7bf72d1d` | it1 | 8 (shoulder_abd90_xneg volume, knee contact) | 0 | 4474 samples, 0 | 14.9 h | 3.57 GB |
| END_FAHI | `248508ec` | it3 | 28 (shoulder abd45 / abd90, hip_flex70) | 0 | 4094 samples, 0 | 29.1 h | 3.60 GB |
| END_MUFAHI | `248508ec` | it3 | 18 | 0 | 0 | 29.5 h | 3.62 GB |

- Wall is the sum of the stage wall times. The two pairs ran in parallel.
- **Why BASE uses `7bf72d1d`:** a BASE body has every creator weight at 0, and zero influence reproduces the base exactly. So pass 7, which changed only the creator layers, does not change a BASE bake.
- **Motion review:** passes on all four. The worst case is END_MUFAHI shoulder_abd90_xpos at 0.93 cm/frame, where bake = prod.
- **Integrity:** clean on all four. Neutral is 0, and the rigid landmarks stay at 0.

**Interruptions:**
- The first END_FAHI and END_MUFAHI bakes ran on the pass-6 package. They were stopped when their unbaked special gates failed (§4.2), and then rebaked from scratch on the pass-7 package.
- No other stage was restarted: `attempt` is 0 on every stage of every `FULL_*.json`.

### 4.5 Hidden pleats: base v004, passes 8, 9 and 9b (creator layers v006)
The v002 tail review of the bakes above found a crease at the tail root. The cause, and further findings, are in `rig_v002/pleat_audit/README.md`.

**What no gate saw.** Two neighbouring quads folded into a near-vertical ridge, each just short of the flip test (relcos 0.13–0.86): a **pleat**. `sa6_pleat_audit.py` measures, for every quad edge, the change of its dihedral angle from rest on every anatomical pose and special gate at 0.25 / 0.5 / 0.75 / 1.0, and compares with the same measurement on the accepted rig v001. A pleat (> 90°) outside the corrected systems (clavicle / upperarm / forearm) that v001 does not have is a regression. Pleats on the corrected systems are listed for visual review; v002-only gates (the combined shoulder + elbow gates) count against zero.

**Base v003 → v004.** Base v003 had been faired everywhere (meant for the shoulder cap only). That weakened the unaffected systems and left pleats at the ankle, toes, tail root, pelvis and thumb. Base v004 (`sa6_base_merge.py`) = the corrected shoulder / elbow systems of v003 + every other system from the unfaired pass 4. M and F are clean at all four fractions.

**Pass 8** refit the 19 states and 20 knots on base v004 with fairing limited to the arm poses (`FAIR_SCOPE=arm`). Its audit found new pleats on BRD, B-T80 (toe flex, foot push-off, ankle plantar), LT90 (toe, jaw 32) and MUFAHI (lower axial flex) — created by the fit itself.

**Pass 9** added a pleat gate to the fit (`PLEAT_GATE=1`: an edge turned > 90° from rest is repaired like a tension tear). Two mismatches with the audit surfaced:
- It exempted every head / rostrum_cap edge as "mouth" (25k edges); LT90 then grew 10 new pleats under the jaw at gate:jaw_open_32. The exemption is now the slit proper: head / rostrum_cap edges that plain LBS pleats in a jaw pose (83 edges).
- It demanded zero pleats where v001 itself has them (knuckle creases) and on the corrected systems, where a deep skin fold forms (F-N shoulder_abd90: plain LBS 67–75° with 21 flips, layer ~100°; local smoothing only deepens it). F-N, DSP-LOW and LT90 cycled on the same 4 edges for 8 rounds.

**Pass 9b** gives the gate exactly the audit's scope: edges outside the corrected systems, less the edges the v001 state already turns > 88° at that pose (`sa6_pleat_allow.py`; 90° less 2° measurement tolerance). Each state started from its most advanced pass-9 result. MUFAHI and FAHI restarted from pass 8: the pass-9 strict gate had left corrective pleats and volume losses in their composition-masked belly / pelvis (MUFAHI hip_flex70_xpos 50 %: dV −1435 cm³) that the 9b refit could not remove.

**Results, pass 9b:** all 19 state layers converged; all 19 are clean against rig v001 at all four fractions (`SA_RP6_pleat_audit_state_*_pass9b.json`).

**Knots, pass 9b:** all 20 converged, with three further rules:
- per-knot-body v001 allowance;
- composition-zone pleats counted against plain LBS (`PLEAT_COMP_COUNT=1`): the heavy belly fold moves by an edge as it is corrected;
- a knot fade back to the creator blend around a pleat the knot key itself made.

Knot-body audit of the packaged blend v006: 20 / 20 clean against v001 (`SA_RP6_pleat_audit_knotbody_*_v006.json`). The first v006 package had M208-B@0.75 at jaw_open_20 with 10 pleats against v001's 7, because the fit's slit exemption and 88° allowance are wider than the audit's per-pose rule. Without the knot's jaw keys every jaw pose matches v001, and the refit from there converged in round 0 with no defect on any pose. The package was rebuilt (`b9f3b808` = sha8 of correctives v004 + layers v006).

**Arm pleats for visual review** (not regressions by the audit rule; renders in `rig_v002/pleat_audit/arm/`): MUHI shoulder_abd90_xneg 14 edges (plain LBS has pleats at the same armpit fold), F-N 4, FAHI 12; elbow_130 on NAR, ORB+3, RDG0.90, RDG1.30, FAHI 4–25, the range base v004 itself has at the elbow crease (14–25, v001 25–27). The pleat audits of the final `b9f3b808` artifacts (BASE_c1 it2, BASE_c2 it2, END_FAHI it7) show no arm regression; END_MUFAHI u2 it3 shows +1 edge at hip_flex70_xpos (§4.7). `pleat_audit/SA_RP6_pleat_audit_bake_*_b9f3b808_*.json`.

**Tail review** (`tail_review/b9f3b808/`): `sa6_tail_calib.py` was run on the final artifacts of all four bodies (BASE_c1 it2, BASE_c2 it2, END_FAHI it7, END_MUFAHI u2 it3), covering every tail special-gate pose at every 0.025. `sa6_tail_criterion.py` (`TC_CRIT.json`):
- bake: 1760 / 1760 PASS;
- prod: 1760 / 1760 PASS;
- plain LBS: 1758 PASS and 2 REVIEW.

The bake adds no tail kink. The earlier §4.4 tail review (`tail_review/TC_*.json`) is superseded.

**Playback** (`visual/playback/`):
- region and whole-body views, real-time and slow, forward / reverse, with stills at key angles;
- BASE_c1 and BASE_c2: shoulder_abd90_xneg, shoulder_flex60_xneg, elbow_130_xneg;
- END_FAHI and END_MUFAHI: their worst motion poses; these are the worst heavy-body cases.

The b9f3b808 set is in `visual/playback/b9f3b808/`:
- **BASE_c1 / BASE_c2 shoulder and elbow:** bake = blend to 0.003 cm/frame. Region max: abd90 0.66, flex60 0.13–0.16, elbow_130 0.35–0.36 cm/frame.
- **END_FAHI hip_flex70_xpos:** bake 0.637 against blend 0.618 at 70°, frame 30.
- **END_MUFAHI hip_flex70_xpos:** bake 0.646 against blend 0.358 at 49°, frames 21–22. That is a visible surge of the thigh / belly correction over two frames (`PB_END_MUFAHI_hip_flex70_xpos_sheet.png`). It is the open motion decision (§4.6).

### 4.6 Standard bakes on package `b9f3b808` (base v004 + creator layers v006)
The record is `standard_bakes/README.md`, with the per-body records in `standard_bakes/b9f3b808/`. These bakes supersede §4.4.

| Body | Run | Accepted | Unbaked failing | After | Remaining | Dense (bake failing) | Stage wall | Pleat audit of final artifact |
|---|---|---|---|---|---|---|---|---|
| BASE_c1 | standard, MAXIT 3 | **it2** | 3 | 0 | — | 4863 samples, 0 | 17.7 h | clean |
| BASE_c2 | standard, MAXIT 3 | **it2** | 10 | 0 | — | 4880 samples, 0 | 18.1 h | clean |
| END_FAHI | MAXIT 3 → 7 in resumes, hip motion grid 1/3 → 0.5 | **no** | 59 | 1 | hip_flex70_xpos: sweep 0.95–1.0 (4) + local motion +0.030 cm | not reached | 35.1 + 9.0 + 8.8 + 14.0 h | clean |
| END_MUFAHI | fresh, dense allowance (§4.7), MAXIT 3 | **no** | 59 | 0 | hip_flex70_xpos local motion +0.146 cm | not reached | 16.8 h | +1 edge at hip_flex70_xpos 0.5 / 0.75 / 1.0 |

- **Shared settings:** 8 shards per stage, 1 thread per process, below-normal priority. Peak memory is 3.58–3.59 GB per process (motion stage). `attempt` is 0 on every stage.
- **Tool records:** each run records its tool and package hashes in `run_meta_*.json`. Each resume writes `run_meta_resume_<time>.json` and keeps the original.
- **END_FAHI deviations from the standard**, all recorded in RECIPE / run_meta:
  - it4 and it5 refit hip_flex70_xpos on a 1/3 key grid (`BAKE_MOTION_GRID_POSE`). The standard step grid had missed the local motion rule by +0.044 cm at it3.
  - it6 and it7 used grid 0.5. It was the only grid that passed motion in a pose-only refit from it5 (`convergence_regression/local_motion_fahi_it6/`).
  - The full refit then traded the motion miss for sweep samples at 0.95–1.0, and it6 and it7 did not converge.
- **END_MUFAHI on the 4-fraction allowance (pass 9b) never converged** (K up to 6 cm). The cause is §4.7. The fresh bake on the dense allowance is clean except one rule:
  - **Failing rule:** the local motion rule at hip_flex70_xpos, 48–51°: bake 0.65 against prod 0.48 cm/frame, K 3.5 cm.
  - **Experiments:** six key grids and three key + family "ramps" all fail (`convergence_regression/local_motion_mufahi_u2/README.md`; the ramp option, `BAKE_MOTION_RAMP`, is off by default).
- **Open decision for review** (§7). On the heavy FAHI / MUFAHI states, the 70° hip-flexion belly / thigh contact needs a 2.5–3.5 cm correction over about the last 15 frames, on top of a prod excursion of 0.35–0.62 cm/frame. No key placement tried meets `max(0.5, prod + 0.05)` per vertex. **The standard was not loosened, and neither END body is accepted.**

### 4.7 Dense pleat allowance (pass 9c)
The bake's pleat gate allowance was the union of edges rig v001 pleats at 0.25 / 0.5 / 0.75 / 1.0. The sweep, motion and dense stages sample at 0.025, 1/30 and 0.0025.
- On END_MUFAHI the heavy belly fold moves across neighbouring edges between those four fractions, and v001 does the same. The unbaked v006 pleat counts equal v001's at every 0.025.
- So 17 sweep fractions failed on edges v001 also pleats nearby, and the fit fought a natural fold.
- `pleat_union_dense/` adds the per-edge maximum over every pose and fraction at a 0.0125 step (`sa6_pleat_audit.py`, `PLEAT_MAXONLY=1`). With it, 3 fractions are outside the allowance (1 edge each).
- It is a superset of the 4-fraction allowance, so every bake accepted under the old one also passes it.
- **Cost:** the per-pose audit (v001 at the same four fractions) finds 1 more edge than v001 on the END_MUFAHI bake at hip_flex70_xpos (17 / 22 / 54 against 16 / 21 / 53). That edge v001 pleats at a neighbouring fraction.
- END_FAHI kept the 4-fraction allowance: its dense allowance changed nothing that mattered (one v006-only edge, which the fit removes).


### 4.8 Held-out recheck (18 bodies, package `b9f3b808`)
The record is `heldout_b9f3b808/README.md`: `FULL_<body>.json`, `timings.jsonl` and the runner metas.
- **Runs:** two runners, fwd with 4 workers and rev with 10, using the standard recipe, MAXIT 3 and the 4-fraction allowance.
- **Result: 16 / 18 clean, with integrity clean.**
- **c1-FAHI@0.625:** hip_flex70_xpos 24, hip_flex70_xneg 7, trunk_twist_30 1. Integrity fails on neutral K 0.0033 cm.
- **c1-MUFAHI@0.875:** hip_flex70_xneg 1 sample (0.825).
- Both failures are the same deep-hip-flexion class on heavy FA / MU states as the END bodies.
- Stage wall per body: 17–71 h. Peak fit memory: 1.47–1.52 GB. No stage restarted.
- One mistaken launch of an old held-out launcher was closed within about 20 s, and it started no worker. It overwrote `run_meta_fwd.json`, which was rebuilt from the rev runner's meta; its own record is kept.


## 6. Packages and readback

**Blender** (`SA_M_REF_RP6_rigpilot_v002.blend.xz`, `SA_F_REF_RP6_rigpilot_v002.blend.xz`, rebuilt on base correctives v004 at `150797b0`; readback in `blender_readback/`):
- Each file was reopened in a fresh Blender process and read back against the npz data and the external evaluator.

| Check | M | F |
|---|---|---|
| Bones (deform), parents, head / tail error | 108 (107), match, 7.4e-6 cm | 108 (107), match, 7.4e-6 cm |
| Weights vs npz, max influences | 0.0, 4 | 0.0, 4 |
| Shape keys (expected), delta error vs npz | 206 (206), 1.5e-5 cm | 208 (208), 1.5e-5 cm |
| Drivers valid | 286 / 286 | 288 / 288 |
| Basis = frozen RP5 neutral; corrective values at rest | yes; 0 | yes; 0 |
| Posed geometry vs external evaluator, max error | 0.000394 cm | 0.000194 cm |
| Flips in the Blender evaluation | 0 | 0 |

- The girdle coupling is driver-owned in Blender: clavicle_l and clavicle_r follow the upper arm with ratio 0.5 from 30°.

**Portable package:**
- **The PC bundle** (`sa6_portable_v2.py`): tools, the frozen RP5 files the loaders need, the rig v002 skeleton, weights and joint placements, and the cage-level data. `bundle_manifest.json` lists SHA-256 for every file.
- **Readback of PC outputs:** every layer and knot the PC produced was checked in the cloud before packaging (the PD-2 recheck, state checks and layer identity in §4.2).

**Frozen sources:** `SA_RP6_frozen_rehash_v002.json`. The 8 frozen RP5 files were re-hashed before the work (2026-11-22) and after it (2026-11-29). Both match the RP6 start list (`frozen_rp5_hashes_start.txt`). Every bake's integrity stage also matched the frozen files.

**Manifest:** `SA_RP6_rig_manifest_v002.json` (`sa6_manifest_v002.py after`, evidence commit `dd600636`):
- SHA-256 and size of all 496 files under `rig_v002/`;
- the 71 tool hashes;
- the dependency graph, with 0 dependency failures.

It supersedes the v001 manifest, which is kept as the baseline.

## 7. Carry-forward and open decisions
Register: `specs/RAC_PRODUCTION_RIG_CARRY_FORWARD_REGISTER.md`, Saurin RP6 section.

**Open decisions for review:**
- **SAURIN-RP6-CF-HIPMOTION-1:** heavy-body deep hip flexion against the local motion rule (§4.6). The options are:
  - a per-vertex allowance that scales with the contact correction the body needs, for example `max(0.5, prod + 0.05, K_local / onset_frames)`;
  - or a carried exception for hip_flex70 on FA / MU-heavy states.

  END_FAHI, END_MUFAHI and two held-out bodies wait on it. The standard was not loosened.
- **SAURIN-RP6-CF-PLEATDENSE-1:** adopt the dense pleat allowance (§4.7) as the bake default, and decide how the per-pose audit should treat edges v001 pleats at a neighbouring fraction.

**Carried unchanged:** CF-ROSTER-1, CF-MOTION-1, CF-TAIL-1, CF-SLOPE-1, CF-FLEX90-1 (§1), CF-FITREC-1, CF-GATESAMPLE-1 (fixed in pass 7) and CF-WD-1.

**Deviations from the standard in this order (all recorded):**
- END_FAHI ran MAXIT 4–7 with a per-pose motion grid (1/3, then 0.5).
- END_MUFAHI was rebaked fresh on the dense allowance.
- PC experiments (`exp_*`) refit one pose only and are diagnostics, not bakes.

**Status: RP6 RIG PILOT / NOT FROZEN.** Stopped for review.

