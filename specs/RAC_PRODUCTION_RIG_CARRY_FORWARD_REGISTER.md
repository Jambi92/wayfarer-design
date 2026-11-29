# RAC — Production-rig carry-forward register

Items accepted at a topology / base freeze that belong to a **later** stage: production rigging, weighting, correctives or toe / finger articulation.
- They are **not topology-blocking**.
- They do not reopen any frozen base.
- Each item names its owning stage and where its evidence lives.

## MPFB family base (active base v005, `MPFB_FAMILY_BASE_v005_FREEZE.json`)

| ID | Configuration | Item | Class / owning stage | Evidence |
|---|---|---|---|---|
| MPFB-CF-1 | Marchfolk F (MF-F-R, configuration 2) | Toe extension 30°: **3** topology-attributable flipped faces in the toe-2 MTP crease (dorsal racetrack return strip / turn). Toe flexion 0. | Rig / weighting — toe-articulation stage | `reviews/rac-rp3-evidence/mpfb_family_base_final_toe2/deformation/MPFB_v005_flip_parentage.json` |
| MPFB-CF-2 | Skarn F (SKF208, configuration 2) | Toe extension 30°: **2** topology-attributable flipped faces in the toe-2 MTP crease. Toe flexion 0. | Rig / weighting — toe-articulation stage | same |

Context: male configurations (MF-M, SK-C1R) have 0. Accepted by order 78a109f §3.

**Known rig-class regions.** These are recorded for the rig stage; they are not exceptions.
- **Toe-extension MTP crease, single ball bone (LBS).** Frozen v003 already has 50–71 flipped faces against 12–20 native. 6 of the new v005 flips on MF-F and 6 on SK-F are parent-quad folds.
- **Hip-flex 90° groin crease.** LBS collapse; flips are concentrated in faces that already flipped on the parent.
- **Knee 140°, fist and shoulder flex 90°.** Inherited source-rig behaviour, identical across v003 / v004 / v005.

## Sagekin RP3 (frozen `SAGEKIN_RP3_FREEZE.json`, order d921903)

**No new ID.** Sagekin reproduces the family behaviour already registered above; it is recorded here only so the rig stage knows it applies.
- **SGF178 (configuration 2): MPFB-CF-1 class.** Toe extension 30°: 58 flips, a strict subset of MF-F v005's 60, including the same CF-1 toe-2 MTP crease faces (57776–57798). Toe flexion: 42, all shared with MF-F.
- **SG (configuration 1): known rig-class region.** Toe extension 30°: 71 flips (MF-M v005 70). 69 are shared with MF-M. The other 2 (faces 54413, 56501) are on unchanged v003-class rows, within 0.6 cm of flips in SG's own native hm08, and adjacent to MF-M flips: the single-ball-bone LBS crease, not topology.
- **Other poses:** at or below Marchfolk v005 (worst +2 flips).
- **Evidence:**
  - `reviews/rac-rp3-evidence/sagekin_rp3_freeze/SAGEKIN_toe_flip_overlap_vs_marchfolk_v005.json`;
  - `reviews/rac-rp3-evidence/sagekin_rp3_v001/SAGEKIN_RP3_deformation_comparison.json`.

## Fenn RP3 (FROZEN by record, order 6d2eadc; register opened bdcd6a6)

| ID | Configuration | Item | Class / owning stage | Evidence |
|---|---|---|---|---|
| FENN-CF-1 | Fenn configuration 2 (FNF181-CF2) | Generic diagnostic MPFB expression units, existing mouth-corner fold region. **Smile:** +6 self-intersection pairs against the pre-CF source, while flipped faces improve. **Sadness:** +10 self-intersection pairs and +12 flipped faces. Neutral / rest geometry is clean; topology and UFCA readiness pass; other expression metrics are equal or better. The source already folds there; CF strength scales the generic unit. | **FACIAL RIG / MOUTH-CORNER CORRECTIVE CARRY-FORWARD** — facial-rig stage. Not a source or topology blocker; CF2 geometry is not reopened for it. No production facial weights or correctives in RP3. | `reviews/rac-rp3-evidence/fenn_craniofacial_v001/CF_expression_sanity.json`; `reviews/claude-rac-rp3-fenn-craniofacial-source-gate.md` |

Final consolidation (order 6d2eadc, `reviews/claude-rac-rp3-fenn-final-freeze-report.md`):
- FENN-CF-1 is carried unchanged into the frozen bodies `FN_F_REF_RP3_v001` (and does not apply to `FN_M_REF_RP3_v001`).
- No new Fenn ID: the final Standard v1 deformation set adds 0 flips / 0 self-intersections / 0 folds over the CF2 family realization on every pose, and the ear head / neck readiness poses are 0 / 0 / 0.
- The accepted ear topology v002 T-4 residuals (root-band cells, aspect 6-10 quads, bridge-corner cells) are **topology-quality residuals accepted in 6d2eadc §2, not carry-forward items**.

## Vael RP3 (FROZEN by record 2026-10-29, `VAEL_RP3_FREEZE.json`; register opened by order `chatgpt-rac-rp3-vael-ear-prototype-order.md` §2)

Both items are carried into the final freeze (`reviews/chatgpt-rac-rp3-vael-final-author-acceptance-freeze-closure-order.md`) and are owned by production rigging. Neither reopens VF2, RI3 or `VAEL_EAR_BRANCH_TOPOLOGY_v002`.

| ID | Configuration | Item | Class / owning stage | Evidence |
|---|---|---|---|---|
| VAEL-CF-SHOULDER-1 | Vael configuration 1 (`VAL4-R1-VD2-VF2` → `VA_M_REF_RP3_bodyfam_v004` → final `VA_M_REF_RP3_v001`) | Shoulder flex 90° (left): **19** flipped faces vs Marchfolk v005 **13** (+6, one over the family +5 flag; VD2 was 16). The 3 faces above VD2 sit on the front of the shoulder. Native source flips are 5 vs 4. Ablation leaves the count at 19 with axilla A2 off, shaft gracility off, a smaller clavicle term (0.035) or a later upper-arm window, so the faces come from the clavicle-length route carried by the current MPFB weights / plain LBS, not from source anatomy. Configuration 2 is +2. Shoulder abduction 90° equals Marchfolk (25 / 25). **Carried into the final freeze unchanged** (final production body: 19 vs 13, c2 16 vs 14). | **RIG / WEIGHT / SHOULDER-CORRECTIVE CARRY-FORWARD**, production-rig stage (shoulder corrective / clavicle weighting). Not a source or topology blocker; VF2 anatomy is not reopened for it (author ruling). | `reviews/rac-rp3-evidence/vael_rp3_elf_frame/deform_ablation/VF_shoulder_flex_ablation.json`; `reviews/rac-rp3-evidence/vael_rp3_elf_frame/VAEL_deformation_comparison.json`; `reviews/claude-rac-rp3-vael-elf-frame-human-firewall-gate.md` §7 |
| VAEL-CF-EARROOT-1 | Vael configuration 1, final `VA_M_REF_RP3_v001` | Standard v1 `neck_rot45`: one new fold pair on two very small left ear-cuff quads at the lobe / root junction (faces 57125 / 57126; edges ~0.14–1.56 mm; dihedral ~112° at rest → ~155° posed, crossing the 120° fold diagnostic). 0 flips, 0 self-intersections / contacts, 0 root inversions; configuration 2 and the right ear clean; all 8 dedicated ear-readiness poses 0 / 0 / 0. Cause: the vertices inherit a ~1.0–1.6 % `neck_01` weight tail from the carried MPFB weights instead of moving rigidly with the skull. Diagnostic: with the ear branch bound 100 % to `head`, all 18 Standard v1 poses equal the family realization. | **RIG / WEIGHT / EAR-ROOT CORRECTIVE CARRY-FORWARD**, production-rig / skin-weighting stage. Required at final skinning: bind the Vael external-ear branch effectively rigidly to the head / skull, remove the inherited neck-weight tail from the external ear / root cuff, revalidate neck rotation, preserve the accepted RI3 root / concha geometry. Not a source or topology blocker (author ruling 2026-10-29). | `reviews/rac-rp3-evidence/vael_rp3_final/sheets/VA_FINAL_18b_c1_neck_rot45_fold.jpg`; `reviews/rac-rp3-evidence/vael_rp3_final/diagnostics/deform_VAL4-R1-VD2-VF2_rigid_head_ear_weights.json`; `reviews/claude-rac-rp3-vael-final-freeze-report.md` |

## Halvren RP3 ear family (frozen, `HALVREN_EAR_FAMILY_RP3_FREEZE.json`); whole character FROZEN by record 2026-10-30 (`HALVREN_RP3_FREEZE.json`)

Carried unchanged into the whole-character freeze (`reviews/chatgpt-rac-rp3-halvren-whole-character-final-author-acceptance-freeze-closure-order.md`), together with the ear-root rigid-skinning requirement and the MPFB expression-unit lid-closure / flip class (rig / expression stage). No new Halvren ID.

| ID | Configuration | Item | Class / owning stage | Evidence |
|---|---|---|---|---|
| HALVREN-CF-EAR-TRI-LOD-1 | HE1 HVEAR4 / HE2 HVEAR3 / HE3 HVEAR4, c1 (`HVC1-HB2HF2-HPB`) and c2 (`HVF178-HB2HF2-HPB`) | Production surface = baked TRI-HV1 triangles (per-quad diagonals incl. the step-5 crossing-resolution flips). Import normals / MikkTSpace tangents instead of letting the importer re-triangulate (a quad export would re-choose 10–242 flagged diagonals, up to 0.18 cm surface change). LODs with LOD-HV1 (root band protected, lobe zone weighted). One engine-side UE5 smoke test at first integration: exact imported triangle count / topology, no importer re-triangulation, normals / tangents intact, root seam intact, source / LOD silhouettes matching the approved evidence. | **ENGINE-INTEGRATION CARRY-FORWARD**, UE5 / rig integration stage. Not a geometry blocker; does not keep the family unfrozen (author ruling 2026-10-30). | `reviews/rac-rp3-evidence/halvren_rp3_final/HALVREN_EAR_FAMILY_RP3_FREEZE.json`; `reviews/claude-rac-rp3-halvren-ear-production-gate-report.md`; `reviews/rac-rp3-evidence/halvren_rp3_ear_production_gate/` |

## Saurin RP5 (FROZEN by record 2026-11-01, `SAURIN_RP5_FREEZE.json`)

No Saurin topology carry-forward ID: the 4-step deformation audit has 0 TOPOLOGY-classified poses and 0 topology-only flips (34 poses), and PD-2 has 0 cage-owned flips (19 states). Recorded for the rig / weighting stage (diagnostic scaffold, not exceptions):
- **WEIGHTING / SCAFFOLD class flips under the temporary LBS scaffold:** fist (2,241 / 1,607 improved-weight flips xpos / xneg), grasp (897 / 412), thumb opposition, shoulder abduction 90°, tail-root vertical bend 25° — owned by the production rig / correctives, not by the frozen cage.
- **Source-owned PD-2 flips:** high fat / high muscle / muscle + fat creator states fold the dense source (cage flips over source folds 98 / 25 / 169); owner = composition solver (SAURIN_V1 §267.5 PD-2).
- **Open production dependencies:** SAURIN_V1 §267.5 PD-1 … PD-4 (relief transport, PD-2 deep-crease composition, seed-realization slivers, auricular unit generation).
- Accepted non-blocking residuals (frozen evidence, not rig items): T-4 angle register 65 / 166; T-6 1.03 / 1.02 mm.
- Evidence: `reviews/rac-rp5-evidence/saurin/full_cage/final_consolidation/validation/SA_deformation_4step.json`, `.../SA_PD2_ownership.json`. Record: `reviews/rac-rp5-evidence/saurin/full_cage/final_consolidation/SAURIN_RP5_FREEZE.json`.

## Saurin RP6 (RIG PILOT / NOT FROZEN; bake standards decided 2026-11-20)

Adopted workflow: per-body offline bake (packaged blend v004 + K_body). The standard recipe, gates and acceptance are in `tools/rac/rp/saurin_rp6_v001/BAKE_STANDARD.md`, approved by `reviews/chatgpt-rac-rp6-saurin-offline-bake-standards-approval-order.md`. The closure is `reviews/claude-rac-rp6-saurin-offline-bake-standards-closure.md`.

**Retained artifacts** (evidence `reviews/rac-rp6-evidence/saurin/rig_pilot/offline_bake/`, commit `c74bbe5c`):
- BASE_c1 `BK_BASE_c1` json `8ba88348…c6b2b9`;
- BASE_c2 `BK_BASE_c2` json `acf789e3…19b84`.

Both have a 1/8 pose-key floor, accepted as an existing-artifact exception; the full hashes are in `BAKE_STANDARD.md` §6. END_FAHI and END_MUFAHI are regression controls only.

| ID | Item | Class / owning stage | Evidence |
|---|---|---|---|
| SAURIN-RP6-CF-ROSTER-1 | No author-designated shipping-preset roster; only the bases are baked. | **AUTHOR DECISION**, before production bakes | offline bake report §1, §9 |
| SAURIN-RP6-CF-MOTION-1 | Motion rule is provisional: a frame-excursion regression check at the full range in 1 s, 30 fps. It inherits the initialisation layer's motion, and says nothing about acceleration or other speeds. Acceptance also needs playback review of the worst cases. | **PROVISIONAL STANDARD**, review with more evidence | `BAKE_STANDARD.md` §3; closure §3 |
| SAURIN-RP6-CF-TAIL-1 | Tail criterion is provisional and scoped to the frozen tail topology (181 rings) and the sampled motions. A visible kink, collapse, tear or inversion is a defect even when it passes. | **PROVISIONAL STANDARD** | `BAKE_STANDARD.md` §4; closure §2 |
| SAURIN-RP6-CF-SLOPE-1 | Initialisation-layer (v004) corrective-speed steps at family driver samples. They are C¹ breaks, not positional jumps; the per-frame surface change steps several-fold within one frame at 30 fps, and the bake equals the blend at each: shoulder abduction ~45–48°; elbow ~90–95°; hip flexion `xpos` ~52–56° (FAHI, MUFAHI) and `xneg` ~17–21° / 35–37° (FAHI). It needs author viewing of the playback GIFs. | **AUTHOR REVIEW**; any change is an elbow / driver-family layer change (separate order) | offline bake report §5; closure §3 |
| SAURIN-RP6-DEF-SHOULDER-1 | Shoulder abduction pivots and bends in the wrong place, as seen by the author in playback 2026-11-20. The cap and deltoid stay fixed while the upper arm and armpit bend and crease; `clavicle` does not move. It is a rig / initialisation-layer property, so all bodies inherit it. | **CORRECTED in rig v002, AUTHOR REVIEW** (order 07a3f24c): GH pivot at the cap, girdle coupling 0.5·max(0, h−30°), axillary weights, base correctives v003 refit with fold align + fairing; before / after views and playback in `rig_v002/visual/`. Visual sign-off is the author's. | standards closure §3.6; `rig_v002/SA_RP6_shoulder_v002_record.json`; report `claude-rac-rp6-saurin-shoulder-elbow-refit-correction-report.md` |
| SAURIN-RP6-DEF-ELBOW-MUSCLE-1 | No muscle response to elbow flexion: no biceps contraction or bulge, no triceps stretch. Seen by the author 2026-11-20. | **ADDED in rig v002, AUTHOR REVIEW** (order 07a3f24c): elbow muscle layer (biceps contraction / bulge, triceps stretch) in base correctives v003 and every state layer; validation PASS on M, F, FAHI, MUFAHI, MUHI (`rig_v002/SA_RP6_muscle_validation_v002.json`); close-ups `rig_v002/visual/elbow_muscle/`. | standards closure §3.6 |
| SAURIN-RP6-CF-FIT-1 | The fit can alternate between neighbouring contact samples (END_MUFAHI pass 2). It was bypassed by the 1/4 floor rebake, not fixed in the solver. | **FIXED in the standard** (order 07a3f24c §3): local contact clearance BAKE_LOCAL_MARGIN 0.03 / BAKE_LOCAL_NEAR 0.02 (standard default); regression `rig_v002/convergence_regression/pingpong/`. The four v002 standard bakes converged within MAXIT 3. | offline bake report §3.4, §9; BAKE_STANDARD §8 |
| SAURIN-RP6-CF-FLEX90-1 | Shoulder flex beyond the gated range: flex90_xneg shows 9–12 folded quads on rig v002 base M / F (`rig_v002/visual/shoulder_before_after/stats_v002.json`); flex60 (gated) is clean. | **CARRY FORWARD**: extend the gate set / fit range only if the author wants flexion beyond 60° | report §1 |
| SAURIN-RP6-CF-FITREC-1 | A fit record can say converged while a later independent check fails: ORB+3 was recorded converged by the PC fit, but the PD-2 recheck found 1 rig flip at elbow_130_xneg; refit in the cloud, recheck clean (commit fed75e38). Since pass 7 every state also passes the independent PD-2 / protected-set / gate checks (`SA_RP6_state_checks_pass7_rigv002.json`). | **PROCESS**: keep the independent per-state checks after every layer fit | report §4 |
| SAURIN-RP6-CF-GATESAMPLE-1 | State layers / knots fitted on anatomical poses only kept stale family samples beyond the anatomical range (carried from rig v001) and folded the ankle / foot / jaw special gates on FAHI / MUFAHI (584 rig flips). Fixed by pass 7 (`sa6_gate_reset.py` + special gates in every layer / knot fit, `PD2_GATES=1`). | **FIXED**; a future state / knot fit must keep `PD2_GATES=1` | `rig_v002/pass7_gates/README.md` |
| SAURIN-RP6-CF-WD-1 | `sa6_pd2_fit.state_rig` reads weights from `RP6_WD` (default the old v001 weight copies): under rig v002 it must point at the v002 weights (cloud `base5`, PC bundle `data\`). All committed v002 results used the v002 weights; one exploratory render without it was discarded. | **TOOL HAZARD**: make the v002 default the package weights before a freeze | report §7 |
| SAURIN-RP6-CF-HIPMOTION-1 | Deep hip flexion (hip_flex70) on the heavy FAHI / MUFAHI states cannot meet the local motion rule `max(0.5, prod + 0.05)`: the belly / thigh contact correction (2.5–3.5 cm) must build up in the last ~15 frames on top of prod 0.35–0.62 cm/frame. END_FAHI (MAXIT 7, grids 1/3 and 0.5) and END_MUFAHI (dense allowance, 6 grids and 3 ramps) are **not accepted** on `b9f3b808`. Held-out c1-FAHI@0.625 and c1-MUFAHI@0.875 fail the same pose class. | **REVIEW DECISION** (order 07a3f24c): motion allowance for heavy-body contact corrections, or a carried exception | `rig_v002/standard_bakes/README.md`, `convergence_regression/local_motion_mufahi_u2/`, `local_motion_fahi_it6/`, `heldout_b9f3b808/` |
| SAURIN-RP6-CF-PLEATDENSE-1 | The bake pleat allowance was sampled at 4 fractions while the bake checks at 0.025 / 0.0025: the heavy belly fold that v001 also forms between those fractions failed, and the END_MUFAHI fit fought it. The dense allowance (every 0.0125, a superset) fixes this, but it lets one edge through that the per-pose audit counts (END_MUFAHI hip_flex70_xpos +1). It was applied to END_MUFAHI only; held-out and END_FAHI used the 4-fraction allowance. | **PROPOSAL, REVIEW** (order 07a3f24c) | `rig_v002/pleat_union_dense/README.md`, BAKE_STANDARD §8.1 |

## Cogling RP4 (FROZEN by record 2026-10-30, `COGLING_RP4_FREEZE.json`)

No Cogling carry-forward ID. The scoped toe-station validator exception (`PASS_COGLING_TOE_PROBE_GEOMETRY_EXCEPTION`) and the 76 cm T-7 small-body sampling exception (`PASS_COGLING_T7_SMALL_BODY_SAMPLING_EXCEPTION`) are frozen validator history, not rig items. Accepted non-blocking notes (author ruling): CGF91-NAT c2 narrower-core ratio residual; Cogling sex-related anatomy OPEN; same-class thumb-opposition strain differences report-only. Record: `reviews/rac-rp4-evidence/cogling/final/COGLING_RP4_FREEZE.json`.

## Pipkin RP4 (FROZEN by record 2026-10-30, `PIPKIN_RP4_FREEZE.json`)

No Pipkin carry-forward ID. The scoped toe-station validator exception (`PASS_PIPKIN_TOE_PROBE_GEOMETRY_EXCEPTION`) is frozen validator history, not a rig item. Accepted non-blocking notes (author ruling): subtle Pipkin / Durrim / Marchfolk / Cogling separation in neutral clay; PKF107-NAT technical c2 anchor only; c2 thumb-opposition extra pairs = same-class existing v005 contact (0 unmatched). Record: `reviews/rac-rp4-evidence/pipkin/final/PIPKIN_RP4_FREEZE.json`.

## Durrim RP4 (FROZEN by record 2026-10-30, `DURRIM_RP4_FREEZE.json`)

No Durrim carry-forward ID. Accepted non-blocking notes (author ruling, not rig items): two jaw–neck quads slightly outside the preferred T-4 angle range (deformation-clean); narrow but passing c2 thumb / hip diagnostic clearance in the R-6 stance; subtle 152 cm Durrim / Marchfolk visual distinction (source anatomy accepted). Record: `reviews/rac-rp4-evidence/durrim/v002/DURRIM_RP4_FREEZE.json`.

## Grask RP2 (frozen v003)

Kept separately. See `reviews/claude-rac-rp2-grask-final-closure.md` §2:
- elbow 60–120° H2 direction;
- 130° deep-flexion contact corrective;
- engineering volume measures;
- the remaining items listed there.
