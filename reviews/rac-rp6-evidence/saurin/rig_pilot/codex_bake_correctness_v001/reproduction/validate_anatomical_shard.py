import json
import sys
from pathlib import Path
import sa6_blend as BL
import sa6_common as C

name, bodies, artifact, plan_file, output, shard = sys.argv[1:]
index, count = map(int, shard.split('/'))
plan = json.loads(Path(plan_file).read_text())
body = json.loads((Path(bodies) / 'bodies.json').read_text())['bodies'][name]
names = plan['anatomical']
result = BL.evaluate(name, body, bodies, tuple(plan['fractions']), names[index::count], bake=artifact, gate_only=True)
result['anatomical_shard'] = dict(index=index, count=count, all_poses=names, fractions=plan['fractions'], artifact_sha256=C.sha(artifact))
Path(output).parent.mkdir(parents=True, exist_ok=True)
Path(output).write_text(json.dumps(result, indent=1))
print(name, 'anatomical', shard, 'clean', result['clean'], 'poses', len(result['poses']), flush=True)
