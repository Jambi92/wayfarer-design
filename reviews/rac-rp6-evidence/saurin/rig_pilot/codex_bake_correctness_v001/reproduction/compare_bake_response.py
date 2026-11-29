import json
import sys
from pathlib import Path
import numpy as np
import sa6_blend as BL
import sa6_correctives as CC
import sa6_gates as GT

name,body_dir,old,new,output=sys.argv[1:]
body=json.loads((Path(body_dir)/'bodies.json').read_text())['bodies'][name]
rig,_=BL.rig_of(name,body,body_dir)
A=CC.Correctives.load(rig,old); B=CC.Correctives.load(rig,new)
poses=dict(rig.suite('anat')); poses.update({'gate:'+n:s for n,s in GT.gate_poses(rig).items()})
fractions=[0,.125,.25,.375,.5,.625,.75,.875,1]
changed={}; maxima={}
for pn,spec in poses.items():
    row={}
    for f in fractions:
        T=rig.pose(rig.scaled(spec,f)); error=float(np.abs(B.delta(T)-A.delta(T)).max())
        if error: row[str(f)]=error
    maxima[pn]=max(row.values(),default=0.)
    if row: changed[pn]=row
record={'name':name,'original':old,'candidate':new,'poses':len(poses),'fractions':fractions,'changed':changed,'maxima_cm':maxima,'scope':'Corrective response comparison; unchanged geometry gates are historical evidence, not rerun here'}
Path(output).write_text(json.dumps(record,indent=1))
print('poses',len(poses),'samples',len(poses)*len(fractions),'changed',json.dumps({p:max(v.values()) for p,v in changed.items()}),flush=True)
