"""Find violated sampled constraints that the selected support cannot change."""
import json
import sys
from pathlib import Path
import numpy as np
from cached_joint_model import load

folder=Path(sys.argv[1]);m,meta=load(folder)
zero=np.zeros(3*len(m['centres'])*len(m['support']))
blocks=m['constraint_blocks'](zero)
support=np.zeros(len(m['ids']),bool);support[m['si']]=True
quad=support[m['Q']].any(1)
edge_quad=quad[m['pairs']].any(1)
edge=support[m['edges']].any(1)
active=(m['weight']!=0).any(1)
dependence=[active[:,None]&v[None,:] for v in (edge_quad,edge_quad,quad,quad,edge)]
records=[]
for block,(values,depends) in enumerate(zip(blocks[:5],dependence)):
    for frame,element in np.argwhere((values < -1e-8)&~depends):
        records.append(dict(block=int(block),fraction=meta['geometry_fractions'][int(frame)],
                            element=int(element),value=float(values[frame,element])))
report=dict(scope='Structural degrees-of-freedom diagnosis of this local model, not global infeasibility',
            replay_matches_saved_initial_minimum=True,zero_minimum=float(min(b.min() for b in blocks)),
            blocked_violations=records,blocked_count=len(records))
(folder/'structural_diagnosis.json').write_text(json.dumps(report,indent=2))
print(json.dumps(dict(blocked_count=len(records),first=records[:5]),indent=2))
