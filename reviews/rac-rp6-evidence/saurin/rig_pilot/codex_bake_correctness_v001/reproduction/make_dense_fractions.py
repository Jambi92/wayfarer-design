"""Native 1/400 grid plus +/-0.25 degree at every relevant driver transition.

Include diagnostic keys by their drivers, rather than relying on their names.
"""
import json
import sys
from pathlib import Path
import numpy as np
import sa6_blend as BL
import sa6_correctives as CC
import sa6_layer_harness as H

name, bodies, artifact, folder, pose_names = sys.argv[1:]
body = json.loads((Path(bodies) / 'bodies.json').read_text())['bodies'][name]
rig, _ = BL.rig_of(name, body, bodies)
keys = CC.Correctives.load(rig, artifact)
initialization = H.Blend(H.load_base(rig, body['cfg']), [(w, H.load_state(rig, s)[0]) for s, w in body['w'].items()])
families = list(keys.F.values()) + [f for state in [initialization.B] + [s for _, s in initialization.S] for f in state.F.values()]
for pose_name in pose_names.split(','):
    spec = rig.suite('anat')[pose_name]
    bones = rig.bones_of(spec)
    fractions = set(np.round(np.arange(0, 1.0 + 1e-9, .0025), 5))
    for family in families:
        if family['bone'] not in bones:
            continue
        targets = [sample + epsilon for sample in family['samples'] for epsilon in (-.25, .25)]
        fractions.update(round(f, 5) for f in rig.fracs_at(spec, lambda t: keys.driver(t, family), targets, key=(family['bone'], tuple(family['axis']))))
    for key in keys.PK.values():
        widths = key.get('width') or [abs(s) for _, _, s in key['drivers']]
        for (bone, axis, sample), width in zip(key['drivers'], widths):
            if bone not in bones:
                continue
            driver = dict(bone=bone, axis=axis)
            targets = [c + epsilon for c in (sample - width, sample, sample + width) for epsilon in (-.25, .25)]
            fractions.update(round(f, 5) for f in rig.fracs_at(spec, lambda t: keys.driver(t, driver), targets, key=(bone, tuple(axis))))
    fractions = sorted(float(f) for f in fractions if 0 < f <= 1)
    output = Path(folder) / pose_name
    output.mkdir(parents=True, exist_ok=True)
    (output / 'dense_fractions.json').write_text(json.dumps(fractions))
    print(pose_name, len(fractions), flush=True)
