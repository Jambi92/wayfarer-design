"""Verify copied review evidence independently of the archive writer."""
import hashlib
import json
import os
from pathlib import Path

repo=Path(__file__).resolve().parents[1]/'wayfarer-design'
root=repo/'reviews/rac-rp6-evidence/saurin/rig_pilot/codex_bake_correctness_v001'
if os.name=='nt':root=Path('//?/'+str(root))
manifest=json.loads((root/'MANIFEST.json').read_text())
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
assert manifest['base_commit']=='619fa6022be4f5526a344b5f55530cb3056b9652'
for relative,record in manifest['files'].items():
    path=root/relative
    assert path.is_file() and path.stat().st_size==record['bytes'], relative
    assert sha(path)==record['sha256'], relative
actual={str(p.relative_to(root)).replace('\\','/') for p in root.rglob('*') if p.is_file() and p.name!='MANIFEST.json'}
assert actual==set(manifest['files']), 'Unmanifested or missing review files'

def read(path):return json.loads(Path(path).read_text())
def archived(path):
    """Map scratch-relative provenance paths to their committed copies."""
    value=Path(str(path).replace('\\','/'))
    if value.is_absolute():value=value.relative_to(Path(__file__).resolve().parent)
    return root/value

input_check=read(root/'input_package_unchanged.json')
assert input_check['unchanged'] and input_check['n_inputs']==17
for record in input_check['records']:
    assert sha(root/record['path'])==record['sha256']
    data=read(root/record['path'])
    assert data['main_manifest_all_match'] and len(data['inputs'])==17
for record in read(root/'baseline_artifact_verification.json')['records']:
    if not record['main_matches']:
        for extension in ('.json','.npz'):
            source=Path(record['source']).with_suffix(extension)
            path=root/'baselines'/record['name']/source.name
            assert sha(path)==sha(source)
checked=[]
for folder,status in json.loads((root/'CASE_STATUS.json').read_text()).items():
    name=status['name'];directory=root/folder
    artifact=directory/('BK_'+name+'.json')
    integrity=directory/'final_checks'/('IN_'+name+'.json')
    if integrity.exists():
        data=json.loads(integrity.read_text())
        assert data['artifact_sha256']==sha(artifact)
        assert data['artifact_npz_sha256']==sha(artifact.with_suffix('.npz'))
        assert len(data['frozen_files'])==11 and all(v=='match' for v in data['frozen_files'].values())
    certificate=directory/'hip_identity_certificate.json'
    if certificate.exists():
        data=json.loads(certificate.read_text())
        assert data['candidate_sha256']==sha(artifact)
        previous=root/'reference_repair_heldout_fahi'/('BK_'+name+'.json')
        assert data['previous_sha256']==sha(previous)
        for record in data['records']:
            path=root/record['dense_result'].replace('\\','/')
            assert sha(path)==record['dense_result_sha256']
    for file in ('unchanged_channel_certificate.json','added_keys_certificate.json'):
        certificate=directory/file
        if not certificate.exists():continue
        data=read(certificate)
        assert data['common_coefficients_and_evaluation_order_identical']
        assert data['candidate_sha256']==sha(artifact)
        assert data['candidate_npz_sha256']==sha(artifact.with_suffix('.npz'))
        previous=archived(data['baseline'])
        assert data['baseline_sha256']==sha(previous)
        for key,relative in (('baseline_motion_coverage_sha256','motion_coverage.json'),
                             ('baseline_anatomical_sha256','anatomical/merged.json'),
                             ('baseline_special_sha256','special_quarter/GT_'+name+'.json')):
            assert data[key]==sha(previous.parent/relative)
        for record in data['retained_dense']:
            path=archived(record['path'])
            assert sha(path)==record['sha256']
            assert read(path)['pose']==record['pose']
            assert record.get('edited_contributions_exactly_zero',record.get('new_contributions_exactly_zero',False))
        for record in data['retained_motion'].values():
            assert record.get('edited_contributions_exactly_zero',record.get('new_contributions_exactly_zero',False))
    motion=directory/'motion_coverage.json'
    if motion.exists():
        data=json.loads(motion.read_text())
        assert len(data['poses'])==34 and data['coverage_complete']
        assert data['artifact_sha256']==sha(artifact)
        assert data['artifact_npz_sha256']==sha(artifact.with_suffix('.npz'))
        assert data['clean']==all(r.get('pass_by_identity',r.get('pass_native',r.get('pass_retained',False))) for r in data['poses'].values())
    anatomy=directory/'anatomical/merged.json'
    if anatomy.exists():
        data=json.loads(anatomy.read_text())
        assert data['coverage_complete'] and data['n_poses']==34 and data['n_samples']==136
        assert data['artifact_sha256']==sha(artifact)
    special=directory/'special_quarter/coverage.json'
    if special.exists():
        data=json.loads(special.read_text())
        assert data['coverage_complete'] and data['n_poses']==56 and data['n_samples']==224
        assert data['artifact_sha256']==sha(artifact)
        assert data['artifact_npz_sha256']==sha(artifact.with_suffix('.npz'))
    certified=directory/'certified_validation.json'
    if certified.exists():
        data=read(certified)
        assert data['artifact_sha256']==sha(artifact)
        assert data['artifact_npz_sha256']==sha(artifact.with_suffix('.npz'))
        assert data['dense_total_samples']==status['dense_samples']
        assert data['dense_direct_samples']==status['dense_direct_samples']
        assert data['dense_retained_samples']==status['dense_retained_by_exact_identity_samples']
        assert data['dense_all_clean']==(status['dense_failing_samples']==0 and status['dense_complete'])
        quarter=read(directory/'quarter_suite_coverage.json')
        assert quarter['artifact_sha256']==sha(artifact) and quarter['n_poses']==90 and quarter['n_samples']==360
        assert quarter['coverage_complete'] and len(quarter['poses'])==90
        assert data['full_quarter_geometry_clean']==quarter['clean']
    quality=directory/'quality_coverage.json'
    if quality.exists():
        data=read(quality)
        assert data['candidate_sha256']==sha(artifact)
        assert not data['quality_layer_approved']
        totals=[]
        for source in ('retained','fresh'):
            record=data[source];path=archived(record['path'])
            assert record['sha256']==sha(path)
            totals.append(len(read(path)['findings']))
        assert data['total_angles_with_findings']==sum(totals)==status['extra_crease_angles_with_findings']
    checked.append(folder)
primary={
    'feasible_end_fahi':(414,1),
    'outward_extended_heldout_mufahi':(418,1),
    'dense_refit_shoulder_heldout_fahi':(2254,7),
    'dense_completed_geometry_end_mufahi':(1249,3),
}
statuses=read(root/'CASE_STATUS.json')
for folder,(samples,poses) in primary.items():
    status=statuses[folder]
    assert status['dense_complete'] and status['dense_samples']==samples and len(status['dense_poses'])==poses
    assert status['dense_failing_samples']==0 and status['integrity_clean']
    assert status['full_motion_complete'] and status['full_motion_clean']
    if status['certified_validation']:
        assert status['certified_validation']['clean_numeric']
    else:
        assert status['full_anatomical_clean'] and status['special_gate_clean'] and status['special_gate_poses']==56
assert statuses['dense_completed_geometry_end_mufahi']['extra_crease_angles_with_findings']==49
for index in (0,1):
    file='MO_END_MUFAHI.s%dof2.json'%index
    latest=root/'dense_completed_geometry_end_mufahi'
    assert sha(latest/'motion'/file)==sha(latest/'motion_verified'/file)
print(json.dumps(dict(files_verified=len(manifest['files']),candidate_folders_verified=checked,clean=True),indent=1))
