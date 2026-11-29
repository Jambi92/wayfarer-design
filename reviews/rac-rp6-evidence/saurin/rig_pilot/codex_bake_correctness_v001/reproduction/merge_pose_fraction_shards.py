import json
import sys
from pathlib import Path
folder=Path(sys.argv[1]); shards=int(sys.argv[2])
expected=json.loads((folder/'dense_fractions.json').read_text()); rows={}; first=None; walls=[]
for i in range(shards):
    item=json.loads((folder/('dense_s%d.json'%i)).read_text()); first=first or item
    meta=item['fraction_shard']
    assert meta['index']==i and meta['count']==shards and meta['total_samples']==len(expected)
    assert meta['sampled_fractions']==expected[i::shards]
    assert item['name']==first['name'] and len(item['poses'])==1
    pn,part=next(iter(item['poses'].items()))
    assert pn==next(iter(first['poses']))
    assert {float(f) for f in part}==set(expected[i::shards])
    for f,row in part.items():
        if f in rows: raise RuntimeError(('duplicate fraction',f))
        rows[f]=row
    walls.append(item.get('wall_seconds',item.get('seconds')))
    assert walls[-1] is not None
assert {float(f) for f in rows}==set(expected), 'fraction coverage differs'
bad={f:r['bake'] for f,r in rows.items() if any(r['bake'][k] for k in ('rig_flips','rig_pen','rig_tears')) or not r['bake']['volume_ok'] or r['bake'].get('rigid_max_cm',0)>.05}
record={'scope':'One-pose dense diagnostic, not a complete RP6 PASS','name':first['name'],'pose':pn,'n_samples':len(rows),'coverage_complete':True,'failing_samples':bad,'clean':not bad,'max_rigid_cm':max(r['bake'].get('rigid_max_cm',0) for r in rows.values()),'max_abs_volume_cm3':max(abs(r['bake']['dV_cm3']) for r in rows.values()),'shard_wall_seconds':walls,'poses':{pn:rows}}
plan=json.loads((folder/'fraction_plan.json').read_text())
assert plan['pose']==pn and plan['n_samples']==len(rows)
record['fraction_plan']=plan
(folder/'dense_merged.json').write_text(json.dumps(record,indent=1))
print(json.dumps({k:v for k,v in record.items() if k!='poses'}),flush=True)
