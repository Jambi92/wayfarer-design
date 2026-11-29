"""Serialize a feasible research checkpoint for independent native checks.

This does not declare optimizer convergence or production acceptance.
"""
import hashlib
import json
import sys
from pathlib import Path
from types import SimpleNamespace
import numpy as np
import sa6_correctives as CC

folder, output = map(Path, sys.argv[1:])
info = json.loads((folder / 'optimizer_checkpoint.json').read_text())
assert info['minimum'] >= -1e-6, info
state = dict(np.load(folder / 'optimizer_checkpoint.npz'))
support = state['support']
centres = state['centres']
values = state['x'].reshape(len(centres), len(support), 3)
rig = SimpleNamespace(nv=190948)
base = CC.Correctives.load(rig, info['source'])
warm = CC.Correctives.load(rig, info['warm_start'])
for row, centre in enumerate(centres):
    key = 'interval_constrained_hip_flex70_xpos@%.4f' % centre
    base.PK[key] = dict(warm.PK[key], idx=support, d=values[row])
meta = json.loads(Path(info['source']).read_text())
record = dict(info, selection='feasible checkpoint selected for native verification; no optimizer-convergence claim',
              optimizer_success=False, native_validated=False,
              centres=centres.tolist(), width_fraction=.25, support=support.tolist(),
              max_delta_cm=float(np.linalg.norm(values, axis=2).max()),
              checkpoint_sha256=hashlib.sha256((folder / 'optimizer_checkpoint.npz').read_bytes()).hexdigest(),
              source_sha256=hashlib.sha256(Path(info['source']).read_bytes()).hexdigest(),
              warm_start_sha256=hashlib.sha256(Path(info['warm_start']).read_bytes()).hexdigest())
meta.update(converged=False, diagnostic_only=True, feasible_checkpoint_experiment=record)
output.mkdir(parents=True, exist_ok=True)
(output / 'checkpoint_selection.json').write_text(json.dumps(record, indent=2))
base.save(str(output / 'BK_END_FAHI.json'), meta)
print(json.dumps(record), flush=True)
