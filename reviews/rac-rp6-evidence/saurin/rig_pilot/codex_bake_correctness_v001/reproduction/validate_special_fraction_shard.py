"""Native special-gate evaluator on an explicitly planned fraction shard."""
import json
import os
import sys
from pathlib import Path

name,bodies,artifact_dir,pose,fraction_file,output,shard=sys.argv[1:]
index,count=map(int,shard.split('/'))
fractions=json.loads(Path(fraction_file).read_text());selected=fractions[index::count]
assert pose.startswith('gate:')
native_pose=pose[5:]
os.environ['GATES_ONLY']=native_pose
os.environ['GATES_FRACS']=','.join(map(str,selected))
os.environ['GATES_TRANSITIONS']='0'
os.environ.pop('GATES_SHARD',None);os.environ.pop('GATES_CKPT',None)
from sa6_bake_gates import run
result=run(name,bodies,artifact_dir)
assert set(result['poses'])=={native_pose}
result['poses']={pose:result['poses'][native_pose]}
result['fraction_shard']=dict(index=index,count=count,total_samples=len(fractions),sampled_fractions=selected)
result['scope']='Native special geometry/metrics on the provided fractions; no complete RP6 PASS'
Path(output).write_text(json.dumps(result,indent=1))
print(pose,shard,'samples',len(selected),'clean',result['clean'],flush=True)
