import json
import sys
from pathlib import Path
import sa6_blend as BL
import sa6_gates as GT

name, bodies, output = sys.argv[1:]
body = json.loads((Path(bodies) / 'bodies.json').read_text())['bodies'][name]
rig, _ = BL.rig_of(name, body, bodies)
anatomical = sorted(rig.suite('anat'))
special = list(GT.gate_poses(rig))
assert len(anatomical) == 34
assert len(special) == 56
out = Path(output)
out.mkdir(parents=True, exist_ok=True)
(out / 'full_suite_plan.json').write_text(json.dumps(dict(name=name, anatomical=anatomical, special=special, fractions=[.25,.5,.75,1.]), indent=2))
print('full suite plan', len(anatomical), 'anatomical +', len(special), 'special poses', flush=True)
