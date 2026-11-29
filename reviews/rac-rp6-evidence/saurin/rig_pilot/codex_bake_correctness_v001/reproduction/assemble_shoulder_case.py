"""Join fresh changed-pose checks and exact unchanged-channel evidence.

Labels direct evaluations and retained measurements explicitly.
"""
import hashlib
import json
import sys
from pathlib import Path

root=Path(sys.argv[1]);name='c1-FAHI@0.625';baseline=Path('dense_trunk_repair_heldout_fahi')
def read(p):return json.loads(Path(p).read_text())
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def passed(r):return r.get('pass_by_identity',r.get('pass_native',r.get('pass_retained',False)))
certificate=read(root/'unchanged_channel_certificate.json')
artifact=root/('BK_'+name+'.json')
assert sha(artifact)==certificate['candidate_sha256']
assert sha(artifact.with_suffix('.npz'))==certificate['candidate_npz_sha256']
old_motion=read(baseline/'motion_coverage.json')
assert sha(baseline/'motion_coverage.json')==certificate['baseline_motion_coverage_sha256']
motion={p:dict(method='Retained by exact inactive-shoulder-channel certificate',pass_retained=passed(old_motion['poses'][p]),
                baseline_record=old_motion['poses'][p]) for p in certificate['retained_motion']}
for path in sorted((root/'motion').glob('MO_*.s*of*.json')):
    for pose,result in read(path)['poses'].items():
        assert pose in certificate['direct_motion_required'] and pose not in motion
        motion[pose]=dict(method='Fresh native sa6_bake_motion',pass_native=result['pass'],result=result,source=str(path),source_sha256=sha(path))
assert len(motion)==34
motion_record=dict(name=name,scope='34-pose motion coverage: two fresh direct and 32 retained by exact inactive-channel proof',
    artifact_sha256=sha(artifact),artifact_npz_sha256=sha(artifact.with_suffix('.npz')),
    coverage_complete=True,clean=all(passed(r) for r in motion.values()),fresh_direct_count=2,retained_count=32,
    poses=motion,certificate_sha256=sha(root/'unchanged_channel_certificate.json'))
(root/'motion_coverage.json').write_text(json.dumps(motion_record,indent=2))

assert sha(baseline/'anatomical/merged.json')==certificate['baseline_anatomical_sha256']
assert sha(baseline/('special_quarter/GT_'+name+'.json'))==certificate['baseline_special_sha256']
old_quarter=read(baseline/'anatomical/merged.json')['poses']
old_quarter.update({'gate:'+p:r for p,r in read(baseline/('special_quarter/GT_'+name+'.json'))['poses'].items()})
assert len(old_quarter)==90
fresh_dense={}
for path in sorted((root/'dense').glob('*/dense_merged.json')):
    data=read(path);assert data['coverage_complete'] and data['fraction_plan']['artifact_sha256']==sha(artifact)
    fresh_dense[data['pose']]=(path,data)
assert set(fresh_dense)==set(certificate['changed_quarter_poses'])
quarter={}
for pose,rows in old_quarter.items():
    if pose in certificate['retained_quarter_poses']:
        source='Retained baseline quarter result; exact full correction-array equality'
    else:
        path,data=fresh_dense[pose];rows=data['poses'][pose];source=str(path)
    selected={str(f):next(row for key,row in rows.items() if float(key)==f) for f in (.25,.5,.75,1.)}
    quarter[pose]=dict(source=source,rows=selected)
def row_pass(r):
    g=r['bake']
    return not any(g[k] for k in ('rig_flips','rig_pen','rig_tears')) and g['volume_ok'] and g.get('rigid_max_cm',0)<=.05
quarter_clean=all(row_pass(r) for p in quarter.values() for r in p['rows'].values())
quarter_record=dict(scope='90-pose geometry coverage: four poses directly checked densely; 86 retained by exact correction-array equality at all quarters',
    coverage_complete=True,n_poses=90,n_samples=360,fresh_pose_count=4,retained_pose_count=86,
    artifact_sha256=sha(artifact),clean=quarter_clean,poses=quarter)
(root/'quarter_suite_coverage.json').write_text(json.dumps(quarter_record,indent=1))
retained_dense=[read(d['path']) for d in certificate['retained_dense']]
all_dense=list(d for _,d in fresh_dense.values())+retained_dense
assert len(all_dense)==7
integrity=read(root/('final_checks/IN_'+name+'.json'))
assert integrity['artifact_sha256']==sha(artifact) and integrity['artifact_npz_sha256']==sha(artifact.with_suffix('.npz'))
critical_path=root/'critical_interval/shoulder_abd90_xneg.json'
critical=read(critical_path) if critical_path.exists() else None
if root.name=='dense_refit_shoulder_heldout_fahi':
    assert critical and len(critical['poses']['shoulder_abd90_xneg'])==61
record=dict(name=name,status='Experimental numerical case coverage; not production acceptance',
    artifact_sha256=sha(artifact),artifact_npz_sha256=sha(artifact.with_suffix('.npz')),
    full_quarter_geometry_complete=True,full_quarter_geometry_clean=quarter_clean,
    full_motion_complete=True,full_motion_clean=motion_record['clean'],
    dense_poses=7,dense_direct_samples=sum(d['n_samples'] for _,d in fresh_dense.values()),
    dense_retained_samples=sum(d['n_samples'] for d in retained_dense),
    dense_total_samples=sum(d['n_samples'] for d in all_dense),dense_all_clean=all(d['clean'] for d in all_dense),
    critical_interval_samples=len(critical['poses']['shoulder_abd90_xneg']) if critical else 0,
    critical_interval_clean=critical['clean'] if critical else None,
    integrity_clean=integrity['clean'],
    clean_numeric=quarter_clean and motion_record['clean'] and integrity['clean'] and all(d['clean'] for d in all_dense) and (critical is None or critical['clean']),
    limits=['Fresh and retained checks are distinguished; this is not a fresh complete native suite rerun.',
            'Whole-body and worst-case visual playback, normal-runner convergence and rebuilt Blender/package verification are separate requirements.'])
(root/'certified_validation.json').write_text(json.dumps(record,indent=2))
print(json.dumps(record,indent=1))
