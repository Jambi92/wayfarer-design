"""Experimental aggregate joint channel with actual coupled-driver coordinates.

Preserves original aggregate K at the knots. No native validation or acceptance
is implied. The original initialization layer is not changed.
"""
import json
import sys
from pathlib import Path
import numpy as np
import sa6_blend as BL
import sa6_correctives as CC

name, source, output, pose, bone = sys.argv[1:6]
fractions=list(map(float,sys.argv[6].split(','))) if len(sys.argv)>6 else [.25,.5,.75,1.]
pc=Path('E:/UnrealProjects/Wayfarer 5.8/RaceBodies/SaurinRP6_v2')
bodies=pc/('bodies' if (pc/'bodies'/(name+'.npz')).exists() else 'bodies_ho')
body=json.loads((bodies/'bodies.json').read_text())['bodies'][name]
rig,_=BL.rig_of(name,body,str(bodies))
original=CC.Correctives.load(rig,source)
candidate=CC.Correctives.load(rig,source)
families=[f for f in original.F.values() if f['bone']==bone]
assert len(families)==1, 'This diagnostic only supports one original family on the selected bone'
family=families[0]
removed=[]
for key,value in list(candidate.F.items()):
    if value['bone']==bone:del candidate.F[key];removed.append('family:'+key)
for key,value in list(candidate.PK.items()):
    if any(b==bone for b,_,_ in value['drivers']):del candidate.PK[key];removed.append(key)
channel=dict(bone=bone,axis=list(family['axis']),pivot=list(family['pivot']),samples=[],D=[])
spec=rig.suite('anat')[pose]
for fraction in fractions:
    transform=rig.pose(rig.scaled(spec,fraction))
    # Isolate exactly the removed bone channel, not unrelated active channels.
    delta=original.delta(transform)-candidate.delta(transform)
    ids=np.flatnonzero(np.abs(delta).max(1)>1e-10)
    channel['samples'].append(original.driver(transform,family))
    channel['D'].append((ids,delta[ids]))
assert np.all(np.diff(channel['samples'])>0), channel['samples']
candidate.F[CC.fam_key(bone,channel['axis'])]=channel
meta=json.loads(Path(source).read_text())
meta.update(converged=False,diagnostic_only=True,resampled_pose_experiment=dict(
    source=source,pose=pose,bone=bone,fractions=fractions,
    actual_driver_samples=channel['samples'],removed=removed))
out=Path(output);out.mkdir(parents=True,exist_ok=True)
candidate.save(str(out/('BK_'+name+'.json')),meta)
print(json.dumps(meta['resampled_pose_experiment']),flush=True)
