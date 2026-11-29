import json
import sys
from pathlib import Path
import sa6_blend as BL

pc=Path('E:/UnrealProjects/Wayfarer 5.8/RaceBodies/SaurinRP6_v2')
name, art, output, poses, fractions=sys.argv[1:6]
body_dir=pc/('bodies' if (pc/'bodies'/(name+'.npz')).exists() else 'bodies_ho')
body=json.loads((body_dir/'bodies.json').read_text())['bodies'][name]
output=Path(output); output.mkdir(exist_ok=True,parents=True)
for pn in poses.split(','):
    result=BL.evaluate(name,body,str(body_dir),tuple(map(float,fractions.split(','))),[pn],bake=art,gate_only=True)
    (output/(pn+'.json')).write_text(json.dumps(result,indent=1))
    failures={f:r['bake'] for f,r in result['poses'][pn].items() if any(r['bake'][x] for x in ('rig_flips','rig_pen','rig_tears')) or not r['bake']['volume_ok']}
    print(name,pn,'clean',result['clean'],json.dumps(result['totals']),'failures',json.dumps(failures),flush=True)
