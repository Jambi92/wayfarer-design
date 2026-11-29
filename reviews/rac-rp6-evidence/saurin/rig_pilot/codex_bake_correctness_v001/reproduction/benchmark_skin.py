import json
import time
from pathlib import Path
import numpy as np
import sa6_blend as BL

def old_skin(rig,T,P):
    out=np.zeros_like(P)
    for i,b in enumerate(rig.DB):
        m=rig.W[:,i]>0
        if not m.any(): continue
        rotation,translation=T[b]
        out[m]+=rig.W[m,i:i+1]*(P[m]@rotation.T+translation)
    return out

pc=Path('E:/UnrealProjects/Wayfarer 5.8/RaceBodies/SaurinRP6_v2')
body=json.loads((pc/'bodies/bodies.json').read_text())['bodies']['END_MUFAHI']
R,_=BL.rig_of('END_MUFAHI',body,str(pc/'bodies'))
suite=R.suite('anat'); poses=[[],suite['hip_flex70_xpos'],R.scaled(suite['hip_flex70_xpos'],.8),suite['hip_flex70_xneg'],suite['shoulder_abd90_xneg'],suite['elbow_130_xneg']]
rng=np.random.default_rng(4206); points=R.V+rng.normal(0,.1,R.V.shape)
records=[]
for index,spec in enumerate(poses):
    T=R.pose(spec); before=[]; after=[]
    for _ in range(3):
        t=time.perf_counter(); A=old_skin(R,T,points); before.append(time.perf_counter()-t)
        t=time.perf_counter(); B=R.skin(T,points); after.append(time.perf_counter()-t)
        if not np.array_equal(A,B): raise RuntimeError(('skinning differs',np.abs(A-B).max()))
    records.append(dict(pose=index,old_s=float(np.median(before)),new_s=float(np.median(after)),bitwise_equal=True))
record=dict(vertices=R.nv,bones=len(R.DB),poses=records,old_median_s=float(np.median([r['old_s'] for r in records])),new_median_s=float(np.median([r['new_s'] for r in records])),scope='Skinning kernel benchmark on real body/weights during concurrent audits; not a whole-bake timing')
record['speedup']=record['old_median_s']/record['new_median_s']
Path('skin_benchmark.json').write_text(json.dumps(record,indent=2)); print(json.dumps(record),flush=True)
