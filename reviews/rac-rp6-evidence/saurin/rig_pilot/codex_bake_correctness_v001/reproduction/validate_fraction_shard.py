import json
import sys
import time
from pathlib import Path
import sa6_blend as BL

start=time.monotonic()
name,artifact,body_dir,pose,fraction_file,output,shard=sys.argv[1:]
index,count=map(int,shard.split('/'))
all_fractions=json.loads(Path(fraction_file).read_text())
fractions=all_fractions[index::count]
body=json.loads((Path(body_dir)/'bodies.json').read_text())['bodies'][name]
result=BL.evaluate(name,body,body_dir,tuple(fractions),[pose],bake=artifact,gate_only=True)
result['fraction_shard']={'index':index,'count':count,'total_samples':len(all_fractions),'sampled_fractions':fractions}
result['scope']='DIAGNOSTIC ONLY: one pose, one fraction shard; not an RP6 PASS'
result['wall_seconds']=round(time.monotonic()-start,1)
Path(output).write_text(json.dumps(result,indent=1))
bad={f:r['bake'] for f,r in result['poses'][pose].items() if any(r['bake'][k] for k in ('rig_flips','rig_pen','rig_tears')) or not r['bake']['volume_ok']}
print(name,pose,shard,len(fractions),'clean',result['clean'],'seconds',result['wall_seconds'],'bad',json.dumps(bad),flush=True)
