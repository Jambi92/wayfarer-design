import hashlib
import json
import sys
from pathlib import Path
import numpy as np
import sa6_blend as BL
import sa6_correctives as CC

name,source,output=sys.argv[1:4]; candidates=sys.argv[4:]
pc=Path('E:/UnrealProjects/Wayfarer 5.8/RaceBodies/SaurinRP6_v2'); BD=pc/'bodies_ho'
b=json.loads((BD/'bodies.json').read_text())['bodies'][name]
R,_=BL.rig_of(name,b,str(BD)); original=CC.Correctives.load(R,source); merged=CC.Correctives.load(R,source)
def same_set(a,b):
    assert set(a.F)==set(b.F)
    for k in a.F:
        x,y=a.F[k],b.F[k]
        assert x['samples']==y['samples']
        assert x['bone']==y['bone'] and x['axis']==y['axis']
        for (ix,dx),(iy,dy) in zip(x['D'],y['D']):
            assert np.array_equal(ix,iy) and np.array_equal(dx,dy)
    for k in a.PK:
        x,y=a.PK[k],b.PK[k]
        assert x['drivers']==y['drivers'] and x.get('width')==y.get('width')
        assert np.array_equal(x['idx'],y['idx']) and np.array_equal(x['d'],y['d'])
records=[]
for path in candidates:
    part=CC.Correctives.load(R,path); same_set(original,part)
    extra=sorted(set(part.PK)-set(original.PK))
    for key in extra:
        assert key not in merged.PK
        merged.PK[key]=part.PK[key]
    records.append(dict(source=path,sha256_json=hashlib.sha256(Path(path).read_bytes()).hexdigest(),sha256_npz=hashlib.sha256(Path(path).with_suffix('.npz').read_bytes()).hexdigest(),extra_keys=extra))
out=Path(output); out.mkdir(parents=True,exist_ok=True)
meta=json.loads(Path(source).read_text()); meta.update(converged=False,diagnostic_only=True,merge_records=records,requires_neutral_clipped_tents=True)
merged.save(str(out/('BK_'+name+'.json')),meta)
print(json.dumps(records),flush=True)
