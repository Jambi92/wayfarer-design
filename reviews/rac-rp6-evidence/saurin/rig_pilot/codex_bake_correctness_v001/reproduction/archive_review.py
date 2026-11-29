"""Copy bounded review evidence; never edit the approved E: inputs."""
import hashlib
import json
import os
import shutil
import subprocess
from datetime import datetime, timezone
from pathlib import Path

scratch = Path(__file__).resolve().parent
repo = scratch.parent / 'wayfarer-design'
dest = repo / 'reviews/rac-rp6-evidence/saurin/rig_pilot/codex_bake_correctness_v001'
if os.name == 'nt':
    dest = Path('//?/' + str(dest))
dest.mkdir(parents=True, exist_ok=True)

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

attributes=dest/'.gitattributes'
attributes.write_bytes(b'* -text\n')
copied = [attributes]
def copy(relative, target=None, required=True):
    source = scratch / relative
    if not source.exists():
        if required:
            raise FileNotFoundError(source)
        return
    target = dest / (target or relative)
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, target)
    copied.append(target)

for file in ('tests_final.log', 'tests_post_updates.log', 'skin_benchmark.json', 'gate_only_equivalence.json',
             'motion_details_consistency.json', 'input_package_verification.json', 'input_package_pre_updates.json',
             'neutral_validation/IN_c1-FAHI@0.625.json', 'analytic_jacobian_synthetic.json', 'all_frame_jacobian_synthetic.json',
             'baseline_artifact_verification.json', 'input_package_post_work.json', 'input_package_unchanged.json',
             'cached_solver_v001_provenance.json'):
    copy(file)
copy('review_evidence_README.md', 'README.md')
# Keep the actual held-out starting coefficients reviewable even where the
# corresponding E: archive has no byte-identical standalone blob in main.
baseline_records=json.loads((scratch/'baseline_artifact_verification.json').read_text())['records']
for record in baseline_records:
    if record['main_matches']:
        continue
    for source in (Path(record['source']),Path(record['source']).with_suffix('.npz')):
        target=dest/'baselines'/record['name']/source.name
        target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(source,target);copied.append(target)

cases = [('constrained_end_mufahi', 'END_MUFAHI'),
         ('interval_contact_heldout_mufahi', 'c1-MUFAHI@0.875'),
         ('reference_repair_heldout_fahi', 'c1-FAHI@0.625'),
         ('dense_trunk_repair_heldout_fahi', 'c1-FAHI@0.625'),
         ('outward_extended_heldout_mufahi', 'c1-MUFAHI@0.875'),
         ('feasible_end_fahi', 'END_FAHI'),
         ('negative_contact_probe_heldout_mufahi', 'c1-MUFAHI@0.875')]
for folder in ('joint_dense_end_mufahi', 'joint_min_end_mufahi', 'joint_analytic_end_mufahi', 'joint_least_squares_end_mufahi',
               'all_frame_end_mufahi', 'extended_basis_end_mufahi', 'refined_basis_end_mufahi',
               'coarse_shoulder_heldout_fahi', 'broad_shoulder_heldout_fahi', 'fold_fixed_shoulder_heldout_fahi',
               'dense_refit_shoulder_heldout_fahi', 'opposite_hip_end_mufahi', 'trunk_lsq_end_mufahi', 'completed_geometry_end_mufahi',
               'late_hip_lsq_end_mufahi','dense_trunk_lsq_end_mufahi','dense_completed_geometry_end_mufahi'):
    name = 'c1-FAHI@0.625' if 'shoulder' in folder else 'END_MUFAHI'
    if (scratch / folder / f'BK_{name}.json').exists():
        cases.append((folder, name))
for folder, name in cases:
    for extension in ('json', 'npz'):
        copy(f'{folder}/BK_{name}.{extension}')
    for source in sorted((scratch / folder).glob('optimizer_*.npz')):
        copy(str(source.relative_to(scratch)))
    for source in sorted((scratch / folder).rglob('*')):
        if source.is_file() and source.suffix in ('.json', '.log', '.txt') and not source.name.startswith('BK_'):
            copy(str(source.relative_to(scratch)))

# Preserve failed/limited experiments as such, never as accepted artifacts.
for folder in ('joint2_end_fahi', 'joint3_end_fahi', 'joint4_end_fahi', 'joint4_resumed_end_fahi', 'combined_heldout_fahi',
               'coarse_both_heldout_fahi', 'constrained_heldout_mufahi',
               'contact_constrained_heldout_mufahi', 'full_interval_contact_heldout_mufahi',
               'full_contact_resumed_heldout_mufahi', 'aggregate_hip_end_mufahi',
               'corrected_heldout_mufahi'):
    for source in sorted((scratch / folder).rglob('*.json')):
        if source.name.startswith('BK_'):
            continue
        copy(str(source.relative_to(scratch)), 'experiments/' + str(source.relative_to(scratch)))
    stop = scratch / folder / 'dense_stop_reason.txt'
    if stop.exists():
        copy(str(stop.relative_to(scratch)), 'experiments/' + str(stop.relative_to(scratch)))
    if folder in ('joint3_end_fahi', 'joint4_end_fahi', 'coarse_both_heldout_fahi', 'full_interval_contact_heldout_mufahi'):
        for artifact in sorted((scratch / folder).glob('BK_*')):
            copy(str(artifact.relative_to(scratch)), 'experiments/' + str(artifact.relative_to(scratch)))
    for state in sorted((scratch / folder).glob('optimizer_checkpoint.npz')):
        copy(str(state.relative_to(scratch)), 'experiments/' + str(state.relative_to(scratch)))
for folder in ('joint_dense_end_mufahi', 'joint_min_end_mufahi', 'joint_analytic_end_mufahi', 'joint_least_squares_end_mufahi',
               'all_frame_end_mufahi', 'extended_basis_end_mufahi', 'refined_basis_end_mufahi',
               'trunk_end_mufahi', 'trunk_model_end_mufahi', 'late_hip_model_end_mufahi', 'dense_trunk_model_end_mufahi'):
    if not (scratch / folder / 'BK_END_MUFAHI.json').exists():
        for path in sorted((scratch / folder).glob('*')):
            if path.is_file() and path.suffix in ('.json', '.npz', '.txt') and path.name != 'local_model.npz':
                copy(str(path.relative_to(scratch)), 'experiments/' + str(path.relative_to(scratch)))

for file in ('run_tool.py', 'run_tool_v001.py', 'validate_candidate.py', 'validate_fraction_shard.py',
             'merge_fraction_shards.py', 'compare_bake_response.py',
             'compare_local_pleats.py', 'final_body_checks.py', 'final_pleat_checks.py',
             'benchmark_skin.py', 'fit_constrained_key.py', 'fit_motion_keys.py',
             'fit_motion_direct.py', 'fit_motion_warm.py', 'fit_contact_interval.py', 'resample_hip_channel.py',
             'fit_contact_full_interval.py', 'fit_motion_resume.py', 'fit_contact_resume.py',
             'fit_contact_negative.py', 'fit_contact_outward_extended.py', 'emit_feasible_checkpoint.py', 'fit_reference_key.py',
             'check_saved_reference.py', 'check_contact_candidate.py',
             'make_dense_fractions.py', 'capture_inputs.py', 'compare_package_inputs.py', 'merge_extra_keys.py',
             'fit_dense_interval_key.py', 'fit_joint_dense_keys.py',
             'fit_joint_dense_keys_min.py', 'fit_joint_dense_keys_analytic.py', 'exact_min_jacobian.py',
             'fit_joint_dense_keys_least_squares.py',
             'collect_crease_targets.py', 'collect_crease_targets_v001.py', 'check_min_jacobian.py', 'resample_pose_channel.py',
             'drop_family_sample.py', 'cached_joint_model.py', 'cached_joint_model_v001.py', 'analyze_local_model.py',
             'all_frame_violation_jacobian.py', 'check_all_frame_jacobian.py',
             'fit_cached_all_frames.py', 'fit_cached_all_frames_v001.py', 'preserve_cached_solver_v001.py',
             'fit_cached_extended_basis.py', 'fit_cached_extended_basis_v001.py', 'refine_cached_candidate.py',
             'make_pose_fractions.py', 'motion_fraction_grid.py', 'certify_shoulder_channel.py', 'assemble_shoulder_case.py',
             'merge_pose_fraction_shards.py', 'validate_special_fraction_shard.py',
             'fit_dense_local_skin_key.py', 'fit_dense_local_skin_key_v001.py', 'reuse_driver_fraction_plans.py', 'verify_baseline_artifacts.py',
             'merge_pose_keys.py', 'certify_added_pose_keys.py', 'assemble_added_keys_case.py', 'combine_quality_audits.py',
             'scan_motion_identity.py', 'merge_motion_coverage.py', 'certify_inactive_addition.py',
             'prepare_full_suite.py', 'validate_anatomical_shard.py', 'merge_anatomical_shards.py', 'merge_special_quarter.py',
             'export_crease_preview.py', 'render_crease_preview.py', 'export_refined_crease_preview.py', 'render_refined_crease_preview.py', 'audit_fold_neighborhood.py',
             'archive_review.py', 'verify_review_packet.py', 'verify_staged_review.py'):
    copy(file, 'reproduction/' + file)
copy('heldout_fahi_target_edges.json', 'reproduction/heldout_fahi_target_edges.json')
copy('contact_outward_failed_history.jsonl', 'reproduction/contact_outward_failed_history.jsonl')
copy('full_contact_resumed_heldout_mufahi_stop_reason.txt', 'experiments/full_contact_resumed_heldout_mufahi_stop_reason.txt')
for folder in ('crease_preview','refined_crease_preview'):
    for path in sorted((scratch / folder).glob('*')):
        if path.is_file() and path.suffix in ('.json', '.npz', '.png'):
            copy(str(path.relative_to(scratch)))

for record in sorted((scratch / 'run_records').glob('*.json')):
    copy(str(record.relative_to(scratch)), str(record.relative_to(scratch)))

# Raw per-edge arrays are retained locally: 36-37 MB each. Record their hashes
# rather than making the Git review hundreds of megabytes larger.
local_arrays = []
for folder, _ in cases:
    for path in sorted((scratch / folder / 'final_checks').glob('pleats_*.npz')):
        local_arrays.append(dict(path=str(path), bytes=path.stat().st_size, sha256=sha(path)))
for path in sorted((scratch / 'coarse_both_heldout_fahi/final_checks').glob('pleats_*.npz')):
    local_arrays.append(dict(path=str(path), bytes=path.stat().st_size, sha256=sha(path)))
for path in sorted((scratch/'pleat_reference').glob('*.npz')):
    local_arrays.append(dict(path=str(path), bytes=path.stat().st_size, sha256=sha(path)))

case_status = {}
for folder, name in cases:
    root = scratch / folder
    def optional(relative):
        path = root / relative
        return json.loads(path.read_text()) if path.exists() else None
    dense = [json.loads(p.read_text()) for p in sorted(root.rglob('dense_merged.json'))]
    motion = optional(f'full_motion/MO_{name}.json') or optional(f'motion/MO_{name}.json')
    motion_coverage = optional('motion_coverage.json')
    certified = optional('certified_validation.json')
    integrity = optional(f'final_checks/IN_{name}.json')
    crease = optional('final_checks/local_pleats_vs_original_v002.json')
    quality = optional('quality_coverage.json')
    response = optional('final_checks/response_comparison.json')
    anatomy = optional('anatomical/merged.json')
    special = optional(f'special_quarter/GT_{name}.json') or optional(f'special/GT_{name}.json')
    expected_dense_poses = 7 if folder in ('fold_fixed_shoulder_heldout_fahi','dense_refit_shoulder_heldout_fahi') else 3 if folder in ('reference_repair_heldout_fahi', 'dense_trunk_repair_heldout_fahi','completed_geometry_end_mufahi','dense_completed_geometry_end_mufahi') else 1
    retained = []
    identity_certificate = optional('hip_identity_certificate.json')
    if identity_certificate:
        assert identity_certificate['common_coefficients_and_order_identical']
        for item in identity_certificate['records']:
            assert item['new_key_activation_exactly_zero']
            path = scratch / item['dense_result']
            assert sha(path) == item['dense_result_sha256']
            retained.append(json.loads(path.read_text()))
    channel_certificate = optional('unchanged_channel_certificate.json') or optional('added_keys_certificate.json')
    if channel_certificate:
        for item in channel_certificate['retained_dense']:
            path=Path(item['path'])
            if not path.is_absolute():path=scratch/path
            assert sha(path)==item['sha256']
            retained.append(json.loads(path.read_text()))
    all_dense = dense + retained
    record = dict(
        status='Experimental diagnostic candidate; no production acceptance',
        name=name, expected_dense_poses=expected_dense_poses,
        dense_complete=len(all_dense) == expected_dense_poses and all(r['coverage_complete'] for r in all_dense),
        dense_samples=sum(r['n_samples'] for r in all_dense),
        dense_direct_samples=sum(r['n_samples'] for r in dense),
        dense_retained_by_exact_identity_samples=sum(r['n_samples'] for r in retained),
        dense_failing_samples=sum(len(r['failing_samples']) for r in all_dense),
        dense_poses=[r['pose'] for r in all_dense],
        integrity_clean=integrity['clean'] if integrity else None,
        motion_poses=sorted(motion['poses']) if motion else None,
        motion_all_recorded_pass=all(r['pass'] for r in motion['poses'].values()) if motion else None,
        full_motion_coverage=motion_coverage,
        full_motion_complete=bool(motion_coverage and motion_coverage['coverage_complete']) or bool(motion and len(motion['poses'])==34),
        full_motion_clean=motion_coverage['clean'] if motion_coverage else motion['clean'] if motion and len(motion['poses'])==34 else None,
        extra_crease_angles_with_findings=quality['total_angles_with_findings'] if quality else len(crease['findings']) if crease else None,
        supplemental_quality_coverage=quality,
        response_poses=response['poses'] if response else None,
        response_changed_poses=sorted(response['changed']) if response else None,
        full_anatomical_result_present=anatomy is not None,
        full_anatomical_clean=anatomy['clean'] if anatomy else None,
        special_gate_poses=len(special['poses']) if special else None,
        special_gate_clean=special['clean'] if special else None,
        certified_validation=certified,
    )
    rejection = root / 'rejection_reason.txt'
    if rejection.exists():
        record.update(status='REJECTED after independent geometry audit', rejection_reason=rejection.read_text())
    case_status[folder] = record
(dest / 'CASE_STATUS.json').write_text(json.dumps(case_status, indent=2) + '\n')

manifest = dict(
    status='RP6 RIG PILOT / NOT FROZEN; experimental candidates, no acceptance',
    created_utc=datetime.now(timezone.utc).isoformat(),
    base_commit='619fa6022be4f5526a344b5f55530cb3056b9652',
    code_commit=subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=repo, text=True).strip(),
    working_tools={p.name: sha(p) for p in sorted((repo / 'tools/rac/rp/saurin_rp6_v001').glob('sa6_*.py'))},
    committed_tools={p.name: hashlib.sha256(subprocess.check_output(['git','show','HEAD:'+p.relative_to(repo).as_posix()],cwd=repo)).hexdigest()
                     for p in sorted((repo/'tools/rac/rp/saurin_rp6_v001').glob('sa6_*.py'))},
    source_byte_note='working_tools and run journals hash the actual Windows checkout bytes. committed_tools hashes the canonical source blobs at code_commit; core.autocrlf may distinguish these. This evidence subtree is -text so all recorded evidence bytes are preserved in Git.',
    files={str(p.relative_to(dest)).replace('\\', '/'): dict(bytes=p.stat().st_size, sha256=sha(p))
           for p in sorted(dest.rglob('*')) if p.is_file() and p.name != 'MANIFEST.json'},
    raw_crease_arrays_retained_locally=local_arrays,
    local_optimizer_models=[dict(path=str(p),bytes=p.stat().st_size,sha256=sha(p)) for p in
                            sorted(set(scratch.glob('joint_*_end_mufahi/local_model.npz')) |
                                   set(scratch.glob('*model_end_mufahi/local_model.npz')))],
    provenance_limits=[
        'Early constrained held-out MUFAHI fit predates entrypoint_sha256 journaling. Its exact first optimizer source was not retained. Saved artifact and native rechecks are independently hashed.',
        'Reproduction helpers preserve their actual scratch paths and E: source conventions. They are diagnostic research scripts, not a new standard bake recipe.',
        'Raw crease arrays are not committed; repeat the documented native measurements to reproduce the per-edge comparison.',
        'The earlier run_tool_v001 launcher did not record MOTION_, GATES_, DENSE_, SWEEP_ or PK_ environment prefixes. Earlier scopes are reconstructed from the actual command, shard filename and saved output; old journals were not retroactively rewritten. The newer launcher records those prefixes.',
    ],
)
(dest / 'MANIFEST.json').write_text(json.dumps(manifest, indent=2) + '\n')
print(json.dumps(dict(files=len(copied), total_bytes=sum(p.stat().st_size for p in copied), destination=str(dest)), indent=1))
