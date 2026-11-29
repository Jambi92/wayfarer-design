"""Diagnostic aggregate hip K on a coarse angular grid; original values at knots."""
import json
import sys
from pathlib import Path
import numpy as np
import sa6_blend as BL
import sa6_correctives as CC

name,original_file,current_file,output,pn=sys.argv[1:6]
fractions=list(map(float,sys.argv[6].split(','))) if len(sys.argv)>6 else [.25,.5,.75,1.]
pc=Path('E:/UnrealProjects/Wayfarer 5.8/RaceBodies/SaurinRP6_v2'); BD=pc/'bodies_ho'
b=json.loads((BD/'bodies.json').read_text())['bodies'][name]; R,_=BL.rig_of(name,b,str(BD))
original=CC.Correctives.load(R,original_file); current=CC.Correctives.load(R,current_file)
spec=R.suite('anat')[pn]; bone,pivot,axis,full=spec[0]
removed=[]
for key,family in list(original.F.items()):
    if family['bone']==bone:
        del current.F[key]; removed.append('family:'+key)
for key,pk in original.PK.items():
    if any(bone==b for b,_,_ in pk['drivers']):
        del current.PK[key]; removed.append(key)
family=dict(bone=bone,axis=list(axis),pivot=list(pivot),samples=[],D=[])
for f in fractions:
    d=original.delta(R.pose(R.scaled(spec,f))); ids=np.flatnonzero(np.abs(d).max(1)>1e-10)
    family['samples'].append(full*f); family['D'].append((ids,d[ids]))
current.F[CC.fam_key(bone,axis)]=family
out=Path(output); out.mkdir(parents=True,exist_ok=True)
meta=json.loads(Path(current_file).read_text()); meta.update(converged=False,diagnostic_only=True,resampled_hip_experiment=dict(original=original_file,current=current_file,pose=pn,knots=fractions,removed=removed))
current.save(str(out/('BK_'+name+'.json')),meta); print(json.dumps(meta['resampled_hip_experiment']),flush=True)
