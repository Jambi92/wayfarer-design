"""Check the native motion grid; exact zero K proves bake == initialization.

No excursion value is fabricated for identity cases. Nonzero cases still need
the original native motion evaluator.
"""
import hashlib
import json
import sys
from pathlib import Path
import numpy as np
import sa6_blend as BL
import sa6_correctives as CC
import sa6_layer_harness as H

name,bodies,artifact,output=sys.argv[1:]
body=json.loads((Path(bodies)/'bodies.json').read_text())['bodies'][name]
rig,_=BL.rig_of(name,body,bodies)
keys=CC.Correctives.load(rig,artifact)
initialization=H.Blend(H.load_base(rig,body['cfg']),[(w,H.load_state(rig,s)[0]) for s,w in body['w'].items()])
families=list(keys.F.values())+[f for st in [initialization.B]+[s for _,s in initialization.S] for f in getattr(st,'F',{}).values()]
records={}
for pose,spec in sorted(rig.suite('anat').items()):
    fractions=set(np.round(np.arange(0,1+1e-9,1/240),6))
    for family in families:
        if family['bone'] not in rig.bones_of(spec):continue
        fractions.update(round(f,6) for f in rig.fracs_at(spec,lambda t:keys.driver(t,family),list(family['samples']),key=(family['bone'],tuple(family['axis']))))
    for key in keys.PK.values():
        bone,axis,sample=key['drivers'][0];width=(key.get('width') or [abs(sample)])[0]
        driver=dict(bone=bone,axis=axis)
        if bone in rig.bones_of(spec):
            fractions.update(round(f,6) for f in rig.fracs_at(spec,lambda t:keys.driver(t,driver),[sample-width,sample,sample+width],key=(bone,tuple(axis))))
    fractions=sorted(float(f) for f in fractions if 0<=f<=1)
    maximum=0.
    for fraction in fractions:
        delta=keys.delta(rig.pose(rig.scaled(spec,fraction)))
        maximum=max(maximum,float(np.abs(delta).max()))
    assert np.isfinite(maximum)
    zero=maximum==0
    records[pose]=dict(n_samples=len(fractions),max_absolute_K_cm=maximum,
                       exact_zero=zero,pass_by_identity=True if zero else None,
                       local_excess_upper_bound_cm=-.05 if zero else None,
                       initialization_excursion_cm=None,bake_excursion_cm=None)
    print(pose,'zero K' if zero else 'native evaluation required','samples',len(fractions),flush=True)
out=Path(output);out.parent.mkdir(parents=True,exist_ok=True)
record=dict(scope='Same sample construction as native sa6_bake_motion; nonzero cases are not certified by this scan',
            name=name,artifact=artifact,artifact_sha256=hashlib.sha256(Path(artifact).read_bytes()).hexdigest(),
            arrays_sha256=hashlib.sha256(Path(artifact).with_suffix('.npz').read_bytes()).hexdigest(),
            proof='At each sampled fraction K is exactly zero, so posed bake equals posed initialization. Every frame-pair excursion is equal and satisfies bake <= max(.50, initialization+.05). Actual excursions on these poses remain unmeasured.',
            poses=records,zero_poses=[p for p,r in records.items() if r['exact_zero']],
            native_required=[p for p,r in records.items() if not r['exact_zero']])
out.write_text(json.dumps(record,indent=2))
print('identity',len(record['zero_poses']),'native required',len(record['native_required']),flush=True)
