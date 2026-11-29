"""Certify exactly which earlier C1 checks remain applicable after a shoulder edit.

No passing overall verdict is inferred until fresh changed-pose checks finish.
"""
import hashlib
import json
import sys
from pathlib import Path
import numpy as np
import sa6_blend as BL
import sa6_correctives as CC
import sa6_layer_harness as H
from motion_fraction_grid import grid

name,bodies,baseline,candidate,output=sys.argv[1:]
base=Path(baseline).parent;out=Path(output)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def same(a,b):
    if isinstance(a,np.ndarray) or isinstance(b,np.ndarray):return np.array_equal(a,b)
    if isinstance(a,dict):return set(a)-{'name'}==set(b)-{'name'} and all(same(a[k],b[k]) for k in a if k!='name')
    if isinstance(a,(tuple,list)):return len(a)==len(b) and all(same(x,y) for x,y in zip(a,b))
    return a==b
body=json.loads((Path(bodies)/'bodies.json').read_text())['bodies'][name]
rig,_=BL.rig_of(name,body,bodies)
A=CC.Correctives.load(rig,baseline);B=CC.Correctives.load(rig,candidate)
changedF=set(A.F)^set(B.F)|{k for k in set(A.F)&set(B.F) if not same(A.F[k],B.F[k])}
changedPK=set(A.PK)^set(B.PK)|{k for k in set(A.PK)&set(B.PK) if not same(A.PK[k],B.PK[k])}
assert changedF and changedPK
families=[s.F[k] for s in (A,B) for k in changedF if k in s.F]
pose_keys=[s.PK[k] for s in (A,B) for k in changedPK if k in s.PK]
for f in families:assert f['bone']=='upperarm_r' and np.array_equal(f['axis'],[0,1,0])
for p in pose_keys:assert len(p['drivers'])==1 and p['drivers'][0][0]=='upperarm_r' and np.array_equal(p['drivers'][0][1],[0,1,0])
assert [k for k in A.F if k not in changedF]==[k for k in B.F if k not in changedF]
assert [k for k in A.PK if k not in changedPK]==[k for k in B.PK if k not in changedPK]
def inactive(spec,fraction):
    transform=rig.pose(rig.scaled(spec,fraction))
    assert all(not A.hat(f['samples'],A.driver(transform,f)) for f in families)
    assert all(A.pk_weight(transform,p)==0 for p in pose_keys)

initialization=H.Blend(H.load_base(rig,body['cfg']),[(w,H.load_state(rig,s)[0]) for s,w in body['w'].items()])
direct=['shoulder_abd45_xneg','shoulder_abd90_xneg'];motion={}
for pose,spec in sorted(rig.suite('anat').items()):
    if pose in direct:continue
    fractions=sorted(set(grid(rig,spec,A,initialization))|set(grid(rig,spec,B,initialization)))
    for fraction in fractions:inactive(spec,fraction)
    motion[pose]=dict(n_samples=len(fractions),edited_contributions_exactly_zero=True)
    print('retained motion',pose,len(fractions),flush=True)
assert len(motion)==32

response=out/'final_checks/response_comparison.json'
r=json.loads(response.read_text())
assert Path(r['original']).resolve()==Path(baseline).resolve()
assert Path(r['candidate']).resolve()==Path(candidate).resolve()
assert r['poses']==90 and {.25,.5,.75,1.}.issubset(r['fractions'])
changed=set(r['changed']);expected=set(direct)|{'gate:shoulder_abd90_elbow90_xneg','gate:shoulder_abd45_elbow130_xneg'}
assert changed==expected,changed
unchanged=[p for p,v in r['maxima_cm'].items() if v==0]
assert len(unchanged)==86

dense_paths=[Path('reference_repair_heldout_fahi/dense')/p/'dense_merged.json' for p in ('hip_flex70_xpos','hip_flex70_xneg')]
dense_paths.append(base/'dense/trunk_twist_30/dense_merged.json')
dense=[]
for path in dense_paths:
    d=json.loads(path.read_text());assert d['coverage_complete'] and d['clean']
    spec=rig.suite('anat')[d['pose']]
    fractions=sorted(set(map(float,d['poses'][d['pose']]))|{i/80 for i in range(81)})
    for fraction in fractions:inactive(spec,fraction)
    dense.append(dict(path=str(path),sha256=sha(path),pose=d['pose'],samples=d['n_samples'],edited_contributions_exactly_zero=True))

record=dict(name=name,scope='Exact unchanged-channel certificate; changed-pose native checks are separate',
    baseline=baseline,baseline_sha256=sha(baseline),candidate=candidate,candidate_sha256=sha(candidate),
    candidate_npz_sha256=sha(Path(candidate).with_suffix('.npz')),
    common_coefficients_and_evaluation_order_identical=True,changed_families=sorted(changedF),changed_pose_keys=sorted(changedPK),
    retained_motion=motion,direct_motion_required=direct,
    baseline_motion_coverage_sha256=sha(base/'motion_coverage.json'),
    response_comparison_sha256=sha(response),retained_quarter_poses=unchanged,changed_quarter_poses=sorted(changed),
    baseline_anatomical_sha256=sha(base/'anatomical/merged.json'),baseline_special_sha256=sha(base/('special_quarter/GT_'+name+'.json')),
    retained_dense=dense,baseline_hip_chain_certificate_sha256=sha(base/'hip_identity_certificate.json'),
    proof='Only a right-shoulder Y-axis channel changed. All common coefficients and evaluation order are identical. Edited channel contributions are exactly zero on every retained motion/dense sample; the full response arrays are exactly equal on every retained quarter-pose sample.',
    limits='This retains prior measurements; it does not claim fresh whole-suite native evaluations or continuous-time visual approval.')
(out/'unchanged_channel_certificate.json').write_text(json.dumps(record,indent=2))
print('certified',len(motion),'motion poses,',len(unchanged),'quarter poses,',sum(d['samples'] for d in dense),'retained dense samples',flush=True)
