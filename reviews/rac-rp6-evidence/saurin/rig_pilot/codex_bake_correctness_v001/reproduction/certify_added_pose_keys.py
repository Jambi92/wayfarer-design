"""Exact inactive-addition proof for unchanged RP6 numerical case checks."""
import hashlib
import json
import sys
from pathlib import Path
import numpy as np
import sa6_blend as BL
import sa6_correctives as CC
import sa6_layer_harness as H
from motion_fraction_grid import grid

name,bodies,baseline,candidate,output,changed_csv=sys.argv[1:]
base=Path(baseline).parent;out=Path(output);changed=set(changed_csv.split(','))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def same(a,b):
    if isinstance(a,np.ndarray) or isinstance(b,np.ndarray):return np.array_equal(a,b)
    if isinstance(a,dict):return set(a)-{'name'}==set(b)-{'name'} and all(same(a[k],b[k]) for k in a if k!='name')
    if isinstance(a,(tuple,list)):return len(a)==len(b) and all(same(x,y) for x,y in zip(a,b))
    return a==b
body=json.loads((Path(bodies)/'bodies.json').read_text())['bodies'][name]
rig,_=BL.rig_of(name,body,bodies)
A=CC.Correctives.load(rig,baseline);B=CC.Correctives.load(rig,candidate)
assert same(A.F,B.F) and list(A.F)==list(B.F)
assert set(A.PK).issubset(B.PK)
assert all(same(A.PK[k],B.PK[k]) for k in A.PK)
assert list(A.PK)==[k for k in B.PK if k in A.PK]
extra=[B.PK[k] for k in B.PK if k not in A.PK];assert extra
def inactive(spec,fraction):
    transform=rig.pose(rig.scaled(spec,fraction))
    assert all(B.pk_weight(transform,key)==0 for key in extra)
initial=H.Blend(H.load_base(rig,body['cfg']),[(w,H.load_state(rig,s)[0]) for s,w in body['w'].items()])
motion={}
for pose,spec in sorted(rig.suite('anat').items()):
    if pose in changed:continue
    fractions=sorted(set(grid(rig,spec,A,initial))|set(grid(rig,spec,B,initial)))
    for fraction in fractions:inactive(spec,fraction)
    motion[pose]=dict(n_samples=len(fractions),new_contributions_exactly_zero=True)
assert len(motion)==34-len(changed)
response=out/'final_checks/response_comparison.json';r=json.loads(response.read_text())
assert Path(r['original']).resolve()==Path(baseline).resolve() and Path(r['candidate']).resolve()==Path(candidate).resolve()
assert r['poses']==90 and set(r['changed'])==changed and {.25,.5,.75,1.}.issubset(r['fractions'])
retained=[p for p,v in r['maxima_cm'].items() if v==0];assert len(retained)==90-len(changed)
dense=[]
path=base/'dense/hip_flex70_xpos/dense_merged.json';d=json.loads(path.read_text())
assert d['clean'] and d['coverage_complete']
fractions=set(map(float,d['poses'][d['pose']]))|{i/80 for i in range(81)}
for fraction in fractions:inactive(rig.suite('anat')[d['pose']],fraction)
dense.append(dict(path=str(path),sha256=sha(path),pose=d['pose'],samples=d['n_samples'],new_contributions_exactly_zero=True))
record=dict(name=name,scope='Exact unchanged-coefficient and inactive-added-key certificate; new affected-pose native checks are separate',
    baseline=baseline,baseline_sha256=sha(baseline),candidate=candidate,candidate_sha256=sha(candidate),candidate_npz_sha256=sha(Path(candidate).with_suffix('.npz')),
    common_coefficients_and_evaluation_order_identical=True,extra_keys=[k for k in B.PK if k not in A.PK],
    retained_motion=motion,direct_motion_required=sorted(changed),
    baseline_motion_coverage_sha256=sha(base/'motion_coverage.json'),
    response_comparison_sha256=sha(response),retained_quarter_poses=retained,changed_quarter_poses=sorted(changed),
    baseline_anatomical_sha256=sha(base/'anatomical/merged.json'),baseline_special_sha256=sha(base/('special_quarter/GT_'+name+'.json')),
    retained_dense=dense,proof='All previous coefficients and their evaluation order are unchanged. New keys are exactly inactive on every retained native motion/dense sample; full correction arrays are exactly equal at every retained quarter sample.',
    limits='Retained measurements are not described as fresh native evaluations; quality/visual and complete production-package validation remain separate.')
(out/'added_keys_certificate.json').write_text(json.dumps(record,indent=2))
print('certified added-key inactivity',len(motion),'motion poses,',len(retained),'quarter poses',flush=True)
